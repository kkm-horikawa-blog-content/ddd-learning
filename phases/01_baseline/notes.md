# Phase 1: 悪い実装ベースライン — 詳説

## このフェーズの読み方

1. まず `python/library.py` と `go/library/library.go` を読む
2. テストが緑になることを確認する
3. **戻ってきて、ここの「臭い」セクションを読む**
4. 各臭いを実コードのどこに見つけられるか自分で指摘してみる

## Step 1.1 / 1.2 — コードの全体像

### 設計判断（わざと悪くした点）

- データはモジュールレベルの `dict` / `map` にベタ置き（DB のつもり）
- 全ロジックを `borrow_book()` / `return_book()` という大きな関数に詰め込む
- 引数は全て `str` / `int`（Primitive Obsession）
- ルールチェックは関数の中に if 文で羅列
- 副作用（在庫減らす、貸出記録、延滞料計算、通知）が同じ関数に同居

これは Django プロジェクトでよく見る「views.py に全部書いてある」状態の縮図。
さらに言うと、views.py すら無くて関数 1 つに全部詰め込まれた **「ファットコントローラ」の極端版**。

## Step 1.3 — 4 つのアンチパターンを言語化する

### 臭い 1: God Function（神関数）

> 1 つの関数が複数の責務を持ちすぎている

`borrow_book()` の中身を数えてみよう：

1. 会員の存在チェック
2. 会員の延滞状態チェック
3. 会員の貸出冊数チェック（3 冊上限）
4. 本の存在チェック
5. 本の貸出可能性チェック
6. 貸出期限の計算（今日 + 14 日）
7. 在庫の更新
8. 貸出記録の追加
9. （実装すれば）通知送信

**1 つの関数で 9 つのことをやっている**。これが God Function（または God Method）。

#### 何が困るか

- **テストが組合せ爆発する**: 9 つの分岐を全部カバーする入力を作る必要がある
- **理由が混ざる**: 「会員上限を 5 冊に変えたい」と「貸出期間を 7 日にしたい」が同じ関数を編集する
- **読めない**: 新人が「貸出のルールを知りたい」とこの関数を開くと、SQL も日付計算も通知も同居していて何が「ルール」か分からない

#### Phase 2 以降での解消

- 業務ルールは Entity / Aggregate のメソッドに分散
- 副作用は Use Case 層に分離
- データアクセスは Repository に分離

### 臭い 2: Primitive Obsession（プリミティブ強迫症）

> ドメイン概念を `str` / `int` / `dict` といったプリミティブ型のまま扱う

このコードでは：

- 会員 ID は `str`
- 本 ID は `str`
- 貸出期間 14 日は `int`
- 延滞料金は `int`
- 日付は `date`

**全部生の値**。型システムが嘘をつき放題：

```python
# どっちも str なので、型チェックでは違いが分からない
def borrow(member_id: str, book_id: str): ...

borrow(book_id, member_id)  # 引数を逆にしても型エラーにならない
```

これは Go でも同じ：

```go
func Borrow(memberID string, bookID string) error
Borrow(bookID, memberID)  // バグるが string 同士なのでコンパイル通る
```

#### 何が困るか

- **意味の取り違え**: 上記のように引数を逆にしても気付けない
- **バリデーションが散る**: 「会員 ID は M で始まる 8 桁」を確認するコードがあちこちに重複
- **ドメイン言語が貧しい**: コードを読むと `str, str, int, date` ばかりで、業務概念が見えない

#### Phase 2 で解消

`MemberId`, `BookId`, `LoanPeriod`, `Money`, `DueDate` といった **Value Object** を導入する。
そうすると：

```python
def borrow(member_id: MemberId, book_id: BookId): ...

borrow(book_id, member_id)  # 型エラー！ 取り違えが防げる
```

### 臭い 3: Feature Envy（よそ者の嫉妬）

> 関数 A が、自分の所属するクラスではなく、他のオブジェクトのデータばかり触っている

このコードでは `borrow_book` 関数が `members[member_id]` の中の `loans_count` を見て、`books[book_id]` の中の `available` を見て…と、データを取り出して外で判断している。

**「データを聞いて、外で処理する」** = Feature Envy。

DDD では **Tell, Don't Ask** という原則がある：「データを聞くな、命令しろ」。

```python
# 悪い (Feature Envy)
if member["loans_count"] >= 3:
    raise ValueError("貸出上限")

# 良い (Tell, Don't Ask)
if not member.can_borrow():  # member 自身に判断させる
    raise CannotBorrowError()
```

#### 何が困るか

- **ロジックがオブジェクトの外に漏れる**: 同じ判定が 5 箇所で書かれる（Shotgun Surgery につながる）
- **オブジェクトが「ただのデータ袋」になる**: クラスではなくただの dict と変わらない（**Anemic Domain Model**）

#### Phase 2 で解消

`Member` に `can_borrow()`, `borrow_loan()` などの振る舞いを持たせる。
データを外に出さず、メソッドで命令する。

### 臭い 4: Shotgun Surgery（散弾銃手術）

> 1 つの仕様変更で、複数の遠く離れた箇所を同時に編集しなければならない

「貸出上限を 3 冊から 5 冊に変えたい」と言われたら、このコードでは：

- `borrow_book()` の中の `loans_count >= 3` を変える
- 上限を表示する UI（あれば）を変える
- バリデーションエラーメッセージ「3 冊まで」を変える
- ドキュメント・テストコードを変える

**変更箇所が散らばっている**。これが Shotgun Surgery。

定数化すれば多少マシだが、根本的には「ルールが 1 箇所に集まっていない」のが原因。

#### Phase 2 で解消

`Member` クラスに `MAX_ACTIVE_LOANS = 3` を持たせ、`can_borrow()` がそれを参照する。
変更は **Member クラス 1 箇所** で済む。

---

## アンチパターン総まとめ

| アンチパターン | 兆候 | 解消策（後の Phase） |
|---|---|---|
| God Function | 1 関数で 5 つ以上のことをやっている | Phase 2-3: Entity / UseCase に分離 |
| Primitive Obsession | str / int だらけ、ドメイン概念が見えない | Phase 2.2: Value Object |
| Feature Envy | データを取り出して外で判断 | Phase 2.1: Entity に振る舞いを持たせる |
| Shotgun Surgery | 1 つの変更が複数箇所に波及 | Phase 2.4: Aggregate にルールを集約 |

おまけ：

| アンチパターン | 兆候 |
|---|---|
| **Anemic Domain Model** | クラスがただのデータ袋（getter/setter のみ）でロジックが Service にある |
| **Smart UI** | View / Controller にビジネスロジックが書いてある |
| **Repository as DAO** | Repository がただの SQL ラッパー、Aggregate という単位がない |

これらは Phase 9.1「アンチパターン図鑑」でまとめて扱う。

---

## Python と Go の差分（このフェーズ時点）

| 観点 | Python | Go |
|---|---|---|
| データストア | モジュールレベル `dict` | パッケージレベル `map` |
| エラー | `raise ValueError(...)` | `return ..., errors.New(...)` |
| 日付 | `datetime.date.today()` | `time.Now()` |
| テスト | pytest + raises | testify + ErrorIs |
| 行数 | ほぼ同じ | やや多い（`if err != nil` の分） |

**この時点ではどちらの言語も同じくらい悪く書ける**。設計が悪いと言語の良さは活きない。

---

## このフェーズの一文要約

> **動くだけのコードは「動くだけ」。設計の良し悪しはテストが緑か赤かでは判定できない。**

このコードは緑になる。だがメンテナンス・拡張・理解の全てが破綻している。
これを次の Phase 2 から、**1 ステップずつ良くしていく**。
