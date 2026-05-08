# Phase 0: 土台 — 詳説

---

## Step 0.1 パターンの歴史と動機

### なぜこの 2 つは「セット」で語られるのか

DDD（Domain-Driven Design）と Clean Architecture は **別の人が別の動機で作った別の概念**だが、現代の実務ではほぼセットで語られる。歴史を押さえると、なぜそうなったかが分かる。

### 年表

| 年 | 出来事 | キーパーソン |
|---|---|---|
| 1992 | Object-Oriented Software Construction 第2版 | Bertrand Meyer |
| 2003 | **DDD 原典（Blue Book）** "Domain-Driven Design" | **Eric Evans** |
| 2005 | Hexagonal Architecture (Ports and Adapters) | Alistair Cockburn |
| 2008 | Onion Architecture | Jeffrey Palermo |
| 2012 | **Clean Architecture** ブログ記事 | **Robert C. Martin (Uncle Bob)** |
| 2013 | **IDDD（Implementing Domain-Driven Design）** | **Vaughn Vernon** |
| 2017 | Clean Architecture 書籍 | Robert C. Martin |
| 2019 | Architecture Patterns with Python (cosmic-python) | Harry Percival, Bob Gregory |
| 2021 | Learning Domain-Driven Design | Vlad Khononov |

### Eric Evans が解いた問題（2003）

90 年代後半、エンタープライズ Java の世界では「**業務知識を持つ専門家とコードを書くエンジニアの間に超えられない谷**」があった。

- 業務専門家は Excel やフローチャートで仕様を書く
- エンジニアはそれを読んで、自分なりにテーブル設計してコードを書く
- 数ヶ月後、「これは私たちが言ったものと違う」と業務専門家が言う
- エンジニアは「いや、仕様書通りに作った」と返す
- 業務ルールが暗黙的にコードに散らばり、誰も全体を把握できなくなる

Evans は「**コードと業務語彙を一致させろ**」と言った。これが Ubiquitous Language。
そして「**業務概念をそのままクラスにしろ**」と言った。これが Entity / Value Object / Aggregate。

つまり DDD は **「業務をモデル化する技法」**。アーキテクチャの話ではない。

### Robert C. Martin が解いた問題（2012）

別の文脈で、エンタープライズ Java は別の病に侵されていた。

- Spring / EJB / Hibernate にロックインされた業務ロジック
- 「フレームワークが変わったらコード全部書き直し」
- 「DB を Oracle から Postgres にしたら巨大改修」
- 「単体テストするのに必ず DB と Web サーバーが必要」

Martin は Hexagonal（Cockburn 2005）と Onion（Palermo 2008）の流れを汲み、「**業務ロジックをフレームワークと DB から独立させろ**」と言った。これが Clean Architecture。

つまり Clean Architecture は **「依存方向を制御する技法」**。業務ルールの中身は問わない。

### なぜセットで語られるか

- DDD は「**何を**モデル化するか」を教える
- Clean Architecture は「**どこに**それを置くか」を教える

両方やると、業務概念が中心にあって、それを汚さずにフレームワーク・DB・UI を取り替え可能にできる。**補完関係**。

### 図解

```
        DDD（Evansが提案）
        │
        │  業務概念 → Entity / VO / Aggregate
        │  業務ルール → Domain Service
        │  業務イベント → Domain Event
        ▼
   ┌─────────────┐
   │   Domain    │ ← ここが業務の中心
   └──────┬──────┘
          │
   Clean Architecture（Martinが提案）
   ↓ Domain を中心に置き、外側ほど技術詳細
   ┌──────────────────────┐
   │ Application (UseCase)│
   │  ┌────────────────┐  │
   │  │   Domain       │  │
   │  └────────────────┘  │
   └──────────────────────┘
   ┌──────────────────────┐
   │ Infrastructure       │ DB, 外部API
   └──────────────────────┘
   ┌──────────────────────┐
   │ Interface (HTTP/CLI) │
   └──────────────────────┘
```

### この 2 つを学ぶ前に知っておくべき思想

- **思想1: ソフトウェアの本質は業務である**
  Web サーバーは業務じゃない。DB も業務じゃない。「貸出期間が 14 日で、延滞中は新規貸出できない」が業務。これが消えれば仕事じゃなくなる。

- **思想2: 技術は時間とともに変わる、業務は変わらない（より遅い）**
  Django は 5 年後に別のフレームワークかもしれない。Postgres も別の DB かもしれない。だが「会員」「貸出」「延滞」は 50 年後もそのまま存在する。**寿命が長いものを中心に置く**のが工学的な正解。

- **思想3: 複雑さは必ずどこかに現れる**
  Clean Architecture は「複雑さを消す」のではなく「**複雑さを制御可能な場所に集める**」技法。Domain 層が複雑になる代わりに、Infrastructure 層は単純な入出力に保たれる。

---

## Step 0.2 The Dependency Rule

### 一文要約

> **依存は常に内側（ドメイン）に向く。逆向きの矢印は禁止。**

これだけ。本当にこれだけ。あとは応用。

### 4 つの同心円

Robert C. Martin のオリジナル図：

```
   ┌─────────────────────────────────────────┐
   │  Frameworks & Drivers                   │  ← Web, DB, External Interfaces
   │  ┌───────────────────────────────────┐  │
   │  │  Interface Adapters               │  │  ← Controllers, Presenters, Gateways
   │  │  ┌─────────────────────────────┐  │  │
   │  │  │  Application Business Rules │  │  │  ← Use Cases
   │  │  │  ┌───────────────────────┐  │  │  │
   │  │  │  │  Enterprise Business  │  │  │  │  ← Entities (= Domain)
   │  │  │  │  Rules                │  │  │  │
   │  │  │  └───────────────────────┘  │  │  │
   │  │  └─────────────────────────────┘  │  │
   │  └───────────────────────────────────┘  │
   └─────────────────────────────────────────┘

   依存の向き： 外 ──────▶ 内
                   ＊逆は絶対禁止
```

### 「依存」とは具体的に何か

3 種類ある：

1. **import / use 依存**
   - `from infrastructure.django_orm import JobModel` のような import
   - これが内→外を向いていたらアウト
   - Domain が Django を import していたら設計失敗

2. **データ構造依存**
   - 戻り値や引数の型が外側のものになっている
   - 例: Domain メソッドが `QuerySet` を返す → ドメインが ORM を知っている

3. **概念依存**
   - 内側の語彙に外側の概念が混じっている
   - 例: `Member.notify_via_email()` … 「email」は技術詳細。Domain には `Member.notify()` だけあるべきで、email かどうかは Infrastructure が決める

### なぜ「内向き」が正解なのか

**理由1: 依存される側は安定していなければならない**

「A が B に依存している」とき、B が変わると A も変わる。だから B は A より変わりにくい必要がある。

ドメイン（業務）はフレームワーク（技術）より変わりにくい。だから **フレームワーク → ドメイン**の依存が正解、逆だと業務概念がフレームワークの都合で振り回される。

**理由2: テスト可能性**

依存が内向きなら、Domain は単独でテストできる（外側を import していないから）。逆向きだと Domain のテストに DB と HTTP サーバーが必要になる。

**理由3: 置換可能性**

「Postgres から DynamoDB に変えたい」「FastAPI から gRPC に変えたい」が可能になる。Infrastructure / Interface が Domain に依存しているだけなので、置き換えても Domain は無傷。

### じゃあ Domain は外側を知らずに、外側からどうやって呼ぶの？

**Dependency Inversion Principle**（DIP, SOLID の D）を使う。

「外側が必要なら、Domain 側で **抽象（Protocol / interface）** だけ宣言しておく。実装は外側が用意する」

```python
# domain 層に置く（抽象だけ）
class MemberRepository(Protocol):
    def find_by_id(self, id: MemberId) -> Member: ...

# infrastructure 層に置く（実装）
class SqlMemberRepository(MemberRepository):
    def find_by_id(self, id: MemberId) -> Member:
        row = db.execute(...)
        return Member(...)
```

この時点で Domain 層は「Member を id で取れる何か」が必要だ、と宣言しているだけ。実装（SQL かどうか）は Infrastructure 層が用意する。

依存の向きは：

```
Infrastructure  ──実装する──▶  Domain（抽象）
        ↑                       │
        │                       │
        └──────依存はここだけ────┘
```

これが Dependency Inversion。「依存の向きを反転させる」=「具体ではなく抽象に依存する」。

### このルール、本当に守れる？

機械的にチェックできる。

- Python: `import-linter` で `domain` パッケージから `infrastructure` への import を禁止できる
- Go: `depguard` linter で同じことができる

Phase 8 で実際に設定する。

### Step 0.2 まとめ

- 依存は外→内の一方向のみ
- 内側ほど業務に近く、変わりにくい
- 外側が必要なら DIP で抽象を Domain 側に宣言
- 機械的に検証可能

---

## Step 0.3 プロジェクト初期化

### Python: uv

このフェーズの `python/` ディレクトリは以下のコマンドで初期化済み：

```bash
cd phases/00_foundations/python
uv init --bare
uv add --dev pytest
```

確認：

```bash
uv run pytest -v
```

これで Phase 0 のサンプルテストが走る（後ほど追加する `tour_test.py` 等）。

### Go: go mod

```bash
cd phases/00_foundations/go
go mod init github.com/m-horikawa/ddd-learning/phase00
go get github.com/stretchr/testify@latest
```

確認：

```bash
go test -v ./...
```

### 各 Phase の構造（再掲）

```
phases/NN_<name>/
├── README.md
├── notes.md
├── python/
│   ├── pyproject.toml
│   ├── src/library/...    （Phase 1 以降）
│   └── tests/...
└── go/
    ├── go.mod
    └── library/...        （Phase 1 以降）
```

Phase 0 は概念解説と Go 文法ツアーが中心なので、`src/` 構造はまだ作らない。`tour.py` と `tour_test.py` だけ置く。

---

## Step 0.4 Pythonist のための Go 文法ツアー

10 年 Python やってきたなら、Go の構文だけならすぐ読める。だが **思想と慣用句**は Python と違う。ここでは「Python ならこう書く」「Go ならこう書く、なぜなら…」を対応させる。

### 0.4.1 ファイル・パッケージ・モジュール

| Python | Go |
|---|---|
| `mymodule.py` | `mymodule.go` |
| `__init__.py` でパッケージ化 | 同じディレクトリ内のファイルが自動的に同一パッケージ |
| `from mypkg.sub import foo` | `import "github.com/owner/repo/mypkg/sub"` してから `sub.Foo` |
| パッケージ名 = ディレクトリ名 (慣習) | パッケージ名 = ディレクトリ名 (強制) |
| 公開/非公開は `_` プレフィックス（慣習） | 公開/非公開は **大文字始まりかどうか**（強制） |

**重要な違い**: Go は `Foo` が公開、`foo` が非公開。これは慣習ではなく**コンパイラが強制**する。
だから DDD で `type Member struct` と書くと外部公開、`type memberId struct` だとパッケージ内部のみ。
**カプセル化が型レベルで強制される**のは Go の隠れた強みで、DDD の Aggregate Root の「外から触れる入口は AR だけ」を機械的に守れる。

### 0.4.2 型と struct

```python
# Python
from dataclasses import dataclass

@dataclass
class Member:
    id: str
    name: str
    age: int
```

```go
// Go
package library

type Member struct {
    ID   string
    Name string
    Age  int
}
```

- Go の struct は dataclass に近い
- フィールド名は `Foo` で公開、`foo` で非公開
- タグは struct field の後ろに backtick で書ける（JSON マーシャリング等）：
  ```go
  type Member struct {
      ID   string `json:"id"`
      Name string `json:"name"`
  }
  ```

### 0.4.3 メソッドとレシーバ

```python
# Python
class Member:
    def __init__(self, id: str, name: str):
        self.id = id
        self.name = name

    def greet(self) -> str:
        return f"Hello, {self.name}"
```

```go
// Go
type Member struct {
    ID   string
    Name string
}

// "値レシーバ" — m はコピーされる、変更しても呼び出し側に反映されない
func (m Member) Greet() string {
    return "Hello, " + m.Name
}

// "ポインタレシーバ" — m はポインタ、変更が呼び出し側に反映される
func (m *Member) Rename(newName string) {
    m.Name = newName
}
```

**Python の `self` ≒ Go の `m`（任意の名前）。** `self` を強制されない。

**重大な違い**: Go では「値レシーバ」と「ポインタレシーバ」を選ぶ必要がある。
- **読むだけ・小さい struct** → 値レシーバ（コピーされるが安全）
- **書き換える・大きい struct** → ポインタレシーバ
- DDD では Entity を変更するメソッド（`Member.Borrow()` 等）は基本ポインタレシーバになる

### 0.4.4 インターフェース（Go の最重要概念）

これが Python と一番違う。**DDD/Clean Architecture との相性は Go の方が圧倒的に良い**。

```python
# Python (3.8+)
from typing import Protocol

class MemberRepository(Protocol):
    def find_by_id(self, id: str) -> Member: ...

class SqlMemberRepository:
    def find_by_id(self, id: str) -> Member:
        # SQL 実装
        ...

# Python の Protocol は「duck typing を型システムで表現」
# SqlMemberRepository は MemberRepository を inherit していなくても、
# 同じシグネチャのメソッドを持っていれば構造的部分型として OK
```

```go
// Go
type MemberRepository interface {
    FindByID(id string) (Member, error)
}

type SqlMemberRepository struct {
    db *sql.DB
}

func (r *SqlMemberRepository) FindByID(id string) (Member, error) {
    // SQL 実装
}

// Go では SqlMemberRepository は自動的に MemberRepository を満たす
// 「implements MemberRepository」と書く必要がない
// メソッドシグネチャが一致すれば自動。これを "structural typing" / "duck typing" と呼ぶ
```

**Go の interface は「使う側」が定義する**のが慣用句。

```go
// 悪い例: infrastructure 側が interface を定義
package infrastructure

type MemberRepository interface { ... }
type SqlMemberRepository struct { ... }
```

```go
// 良い例: domain/usecase 側が「私はこれが必要」と宣言、infrastructure はそれを満たすだけ
package usecase

type MemberRepository interface { ... }  // 抽象は使う側に置く

// --- 別パッケージ ---
package infrastructure

type SqlMemberRepository struct { ... }
// implements 宣言不要、シグネチャが合えば自動的に usecase.MemberRepository
```

これにより：
- Domain / UseCase 層が「外に何を求めるか」を**自分で宣言**する
- Infrastructure 層は単に「実装する」だけ、Domain を import しない（依存方向は infra → domain ではなく **infra → domain で interface を満たす関係性**だけ）

実は Go の方が Clean Architecture に向いている、と言われる最大の理由がこれ。

### 0.4.5 エラーハンドリング

Python と Go で**根本的に思想が違う**。

```python
# Python: 例外
def find_member(id: str) -> Member:
    row = db.execute("SELECT ...")
    if not row:
        raise MemberNotFoundError(id)
    return Member(...)

# 呼び出し側
try:
    m = find_member("abc")
except MemberNotFoundError:
    return 404
```

```go
// Go: エラーは値として返す
func FindMember(id string) (Member, error) {
    row := db.QueryRow("SELECT ...")
    if errors.Is(row.Err(), sql.ErrNoRows) {
        return Member{}, ErrMemberNotFound
    }
    return Member{...}, nil
}

// 呼び出し側
m, err := FindMember("abc")
if err != nil {
    if errors.Is(err, ErrMemberNotFound) {
        return 404
    }
    return 500
}
```

| 観点 | Python | Go |
|---|---|---|
| 仕組み | 例外（throw / try / except） | 戻り値の 2 つ目に error |
| 強制力 | 弱い（try なくても動く、Linter で警告止まり） | 強い（`err` を `_` に捨てない限り無視できない） |
| 行数 | 短い（happy path に集中できる） | 長い（毎回 `if err != nil` を書く） |
| デバッグ | スタックトレース自動 | 自分で wrap (`fmt.Errorf("doing X: %w", err)`) |
| 哲学 | 「異常は例外的」 | 「エラーは普通の戻り値、処理を強制」 |

**DDD 的な含意**:
- Python: ドメイン例外（`MemberNotFoundError`）を定義して raise
- Go: ドメインエラー（`var ErrMemberNotFound = errors.New("...")`）を定義して return

両者とも「エラーは Domain 層の語彙で定義する」のは同じ。表現方法が違うだけ。

### 0.4.6 ゼロ値（Go 特有）

```go
var m Member  // m は { ID: "", Name: "", Age: 0 }、nil ではない
```

Python の `None` に相当する空値は、Go では struct なら**全フィールドがゼロ値で埋まったインスタンス**。`nil` ではない（pointer や slice や map は nil になり得る）。

DDD 的注意: **不正な状態の Member（ID 空）を作れてしまう**ということ。だから Phase 2 で Factory パターンを学ぶとき、Go では「ゼロ値で構築させない」工夫が重要になる。

### 0.4.7 スライスとマップ

```python
# Python
xs = [1, 2, 3]
xs.append(4)
m = {"a": 1, "b": 2}
m["c"] = 3
```

```go
// Go
xs := []int{1, 2, 3}
xs = append(xs, 4)         // append は新しいスライスを返す（重要）

m := map[string]int{"a": 1, "b": 2}
m["c"] = 3
```

**Go の落とし穴**: `append` は新しいスライスを返すので、`xs.append(4)` のような感覚で書くと値が消える。

### 0.4.8 ジェネリクス（Go 1.18+）

```python
# Python
from typing import TypeVar, Generic

T = TypeVar("T")

class Repository(Generic[T]):
    def get(self, id: str) -> T: ...
```

```go
// Go
type Repository[T any] interface {
    Get(id string) (T, error)
}
```

DDD では `Repository[Member]`, `Repository[Loan]` のように使える。
ただし Go の慣用句では「**ジェネリクスは控えめに**」が主流。Aggregate ごとに専用 Repository interface を書く方が読みやすいことが多い。

### 0.4.9 並行処理（goroutine / channel）

```python
# Python (asyncio)
async def main():
    result = await fetch_data()

# threading
import threading
t = threading.Thread(target=fetch_data)
t.start()
```

```go
// Go
go fetchData()  // 別 goroutine で実行、戻り値は捨てられる

// channel で結果を受け取る
ch := make(chan string)
go func() {
    ch <- fetchData()
}()
result := <-ch
```

Phase 7（Saga / Event）で使う可能性あり。今は概念だけ知っておけば OK。

### 0.4.10 context.Context（Go の慣用句）

```go
import "context"

func DoSomething(ctx context.Context, id string) (Result, error) {
    if err := ctx.Err(); err != nil {
        return Result{}, err  // キャンセルされたか確認
    }
    // ...
}
```

DDD/Clean Architecture では UseCase の第一引数に `ctx` を渡す慣習がある（リクエストスコープ・タイムアウト・トレース）。Phase 3 で導入する。

### 0.4.11 defer / panic / recover

```go
func ReadFile(name string) ([]byte, error) {
    f, err := os.Open(name)
    if err != nil {
        return nil, err
    }
    defer f.Close()  // 関数を抜けるとき必ず実行される（Python の with 相当）

    return io.ReadAll(f)
}
```

`defer` ≒ Python の `try/finally` の `finally` ブロック。

`panic` / `recover` は Python の `Exception` に近いが、**Go では panic は最終手段**。普通のエラーに使ってはいけない。

### 0.4.12 Pythonist が混乱しがちな違い まとめ

| Python の感覚 | Go ではこう |
|---|---|
| `if x in xs:` | `slices.Contains(xs, x)` か手で `for` ループ |
| `xs[1:3]` | `xs[1:3]`（同じ） |
| `len(xs)` | `len(xs)`（同じ） |
| `enumerate(xs)` | `for i, x := range xs` |
| `dict.get("key", default)` | `if v, ok := m["key"]; ok { ... } else { default }` |
| 三項演算子 `a if cond else b` | **存在しない**。`if/else` で書く |
| f-string `f"{x}"` | `fmt.Sprintf("%d", x)` |
| `**kwargs` | **存在しない**。option pattern や struct 引数で代替 |
| `class A(B):` 継承 | **継承なし**。embedding（type の中に type を埋め込む）で似たことが可能 |
| `@decorator` | **構文糖衣としては存在しない**。高階関数で書く |
| `__str__` | `String() string` メソッドを実装すると fmt.Println で使われる |
| `self` | レシーバ変数（任意の名前、慣習で 1 文字） |

---

### 動作確認

このフェーズの `python/tour.py` と `python/tour_test.py`、`go/tour/tour.go` と `go/tour/tour_test.go` に、上記概念を試せる最小サンプルを置いた。

```bash
cd python && uv run pytest -v
cd ../go && go test -v ./...
```

両方緑になれば Phase 0 完了。

---

## Phase 0 の総まとめ

1. **DDD は「業務をモデル化する技法」、Clean Architecture は「依存方向を制御する技法」**。両者は補完関係
2. **依存は内向きの一方向**。これだけ守れば 70% 完成
3. **Go の interface は使う側で定義する**慣習が、Clean Architecture と相性抜群
4. **Go の大文字/小文字による公開/非公開は型レベルのカプセル化**で、DDD の Aggregate Root に効く
5. **エラーハンドリングは Python = 例外、Go = 戻り値**、ただしドメインエラー定義は両者必須

次は Phase 1：「全部入りの悪い実装」を 2 言語で書いて、何が悪いのかを言語化する。
