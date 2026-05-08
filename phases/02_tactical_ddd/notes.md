# Phase 2: 戦術 DDD — 詳説

このフェーズは DDD の中核。読みごたえがあるので時間を取って読むこと。

---

## Step 2.1 Entity（エンティティ）

### 定義

> **同一性（identity）で識別される、ライフサイクルを持つドメインオブジェクト**

会員（Member）、本（Book）、貸出（Loan）はすべて Entity。
それぞれ「ID」を持ち、ID が同じなら**フィールドが違っても同じもの**として扱う。

### 同一性 vs 等価性

DDD で最も重要な区別の一つ。

```python
m1 = Member(id="m-001", name="Alice", age=30)
m2 = Member(id="m-001", name="Alice (改名後)", age=31)

# 名前も年齢も違うが、ID が同じなので同じ Member
assert m1 == m2  # True であるべき
```

ID で比較する。フィールドが違っても、ID が同じなら同じエンティティ。
これが Entity の本質。

```python
v1 = Money(yen=1000)
v2 = Money(yen=1000)
# 値が同じなら同じ。ID という概念がない。
assert v1 == v2  # True であるべき
```

これが Value Object（Step 2.2）。値が等しければ等価。同一性はない。

### Entity の責務

Entity は **データ + 振る舞い** を持つ。Phase 1 の dict と違って、自分自身の状態を変える操作を持つ。

Phase 1 では：
```python
if member["loans_count"] >= 3:  # データを取り出して外で判断 (Feature Envy)
    raise ValueError(...)
member["loans_count"] += 1  # 外から書き換え
```

Phase 2 では：
```python
if not member.can_borrow():  # 命令する (Tell, Don't Ask)
    raise CannotBorrowError()
member.record_borrow(loan)  # 自分自身に変更させる
```

**振る舞いを Entity の中に置く**。これが Anemic Domain Model からの脱却。

### Entity の同一性の実装

#### Python

```python
@dataclass
class Member:
    id: MemberId  # Value Object (Step 2.2 で導入)
    name: str

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Member):
            return NotImplemented
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)
```

- `eq=False` を `@dataclass` に指定する手もあるが、明示が分かりやすい
- ID で比較し、ID で hash する

#### Go

```go
type Member struct {
    ID   MemberID
    Name string
}

func (m Member) Equals(other Member) bool {
    return m.ID == other.ID
}
```

- Go には `__eq__` オーバーロードがない → `Equals` メソッドを定義する慣用句
- struct の == 演算子はフィールド全比較するので、Entity には使ってはいけない

### Entity のライフサイクル

Entity は時間とともに状態が変わる。

```
Member 新規作成 → 入会 → 貸出する → 延滞する → 返却する → 退会
```

各遷移は Entity のメソッド呼び出しで起きる。**外から直接フィールドを書き換える操作は禁止**（カプセル化）。

#### Python での「外から書けない」工夫

```python
@dataclass
class Member:
    id: MemberId
    _active_loans: int = 0  # _ プレフィックスで「触らないで」と表現（弱い）

    @property
    def active_loans(self) -> int:  # 読み取り専用 property
        return self._active_loans

    def record_borrow(self) -> None:
        self._active_loans += 1
```

Python は強制力が弱いので、**規律で守る**しかない。

#### Go での「外から書けない」工夫

```go
type Member struct {
    id          MemberID  // 小文字 = パッケージ外から見えない
    activeLoans int
}

func (m *Member) ID() MemberID { return m.id }
func (m *Member) ActiveLoans() int { return m.activeLoans }

func (m *Member) RecordBorrow() {
    m.activeLoans++
}
```

Go は **小文字始まりのフィールドを外部から触れない**ことをコンパイラが強制する。
これが Go と DDD の相性が良い理由の一つ。

### Step 2.1 まとめ

- Entity = ID で識別、ライフサイクル持ち
- Entity 同士の比較は ID で
- 振る舞いは Entity の中に置く（Tell, Don't Ask）
- Python は規律で、Go は型システムでカプセル化を守る

---

## Step 2.2 Value Object（値オブジェクト）

### 定義

> **属性の値で識別される、不変（immutable）なドメインオブジェクト**

`Money(1000)`, `MemberId("m-001")`, `LoanPeriod(14, "days")` はすべて Value Object（VO）。

### 4 つの特性

1. **値による等価性**: フィールドが全て同じなら等しい
2. **不変性**: 一度作ったら変更しない（変更したい時は新しいインスタンスを作る）
3. **副作用なし**: メソッドが状態を変えない（pure）
4. **置換可能**: 同じ値の VO は完全に置き換え可能

### なぜ VO を導入するのか

Phase 1 の Primitive Obsession を解消するため。

```python
# Phase 1: str だらけ
def borrow(member_id: str, book_id: str): ...
borrow(book_id, member_id)  # 取り違えても型エラーにならない

# Phase 2: VO で型安全
def borrow(member_id: MemberId, book_id: BookId): ...
borrow(book_id, member_id)  # 型エラー！
```

加えて、**バリデーションを VO のコンストラクタに集約できる**：

```python
@dataclass(frozen=True)
class MemberId:
    value: str

    def __post_init__(self) -> None:
        if not self.value.startswith("m-"):
            raise ValueError(f"member id must start with 'm-': {self.value}")
        if len(self.value) != 7:
            raise ValueError(f"member id must be 7 chars: {self.value}")
```

VO を作った瞬間に不正な値を弾ける（Fail Fast）。

### Python での VO 実装

```python
from dataclasses import dataclass

@dataclass(frozen=True)  # frozen=True で不変、__eq__/__hash__ も自動生成
class Money:
    yen: int

    def __post_init__(self) -> None:
        if self.yen < 0:
            raise ValueError(f"money cannot be negative: {self.yen}")

    def add(self, other: "Money") -> "Money":
        # 既存を変更せず新しいインスタンスを返す
        return Money(yen=self.yen + other.yen)
```

`frozen=True` がポイント。`m.yen = 9999` を試みるとエラー。

### Go での VO 実装

```go
type Money struct {
    yen int
}

func NewMoney(yen int) (Money, error) {
    if yen < 0 {
        return Money{}, fmt.Errorf("money cannot be negative: %d", yen)
    }
    return Money{yen: yen}, nil
}

func (m Money) Yen() int { return m.yen }

func (m Money) Add(other Money) Money {
    return Money{yen: m.yen + other.yen}
}
```

ポイント：
- `yen` は小文字（package private）→ 外から書き換え不可
- コンストラクタ関数 `NewMoney` を経由しないと作れない（バリデーション必須）
- 値レシーバ `(m Money)` で書く → `m` はコピーなので元の値は変わらない
- 戻り値は新しい `Money`

### VO の典型例

DDD ではよく出てくる VO：

| VO | 表現するもの |
|---|---|
| `Money` | 金額 + 通貨 |
| `Email` | メールアドレス（形式バリデーション込み） |
| `PhoneNumber` | 電話番号 |
| `DateRange` / `TimeRange` | 期間 |
| `Address` | 住所 |
| `Url` | URL |
| `Quantity` | 数量（負数禁止など） |
| `<X>Id` | 各 Entity の ID（取り違え防止） |

このフェーズの図書貸出では：

| VO | 表現するもの |
|---|---|
| `MemberId`, `BookId`, `LoanId` | 各 Entity の ID |
| `LoanPeriod` | 貸出期間（14 日固定だが将来変動を許容） |
| `Money` | 延滞料金 |
| `LoanWindow` | 貸出日 + 返却期限の組み |

### VO の合成

VO は副作用がなく不変なので、自由に組み合わせられる。

```python
fine_per_day = Money(yen=100)
days_overdue = 5
total_fine = Money(yen=fine_per_day.yen * days_overdue)
```

組み合わせて新しい意味を作るのも自然。

### Step 2.2 まとめ

- VO = 値で等価、不変、副作用なし
- Primitive Obsession の解消手段
- バリデーションをコンストラクタに集約
- Python は `frozen=True` dataclass、Go は private field + constructor 関数

---

## Step 2.3 Domain Service（ドメインサービス）

### 定義

> **ドメインのルールだが、特定の Entity / VO に置くと不自然なもの**を表すクラス

判断基準：

- **特定の Entity の状態に依存する** → Entity のメソッド
- **特定の VO で完結する** → VO のメソッド
- **複数の Entity / VO を巻き込み、どれの責務でもない** → Domain Service

### 図書貸出での例

「会員が本を借りられるか？」という判定は：
- `Member.can_borrow()` で済む（会員の状態だけで判断できる）→ **Entity のメソッド**

「延滞料を計算する」は：
- 期日 + 返却日 + 1 日あたりの料金 が必要 → 引数で受け取れば VO/関数で済む

「ある会員にどの本が推薦されるか」は：
- 会員の貸出履歴 + 全書籍 + ランキングロジック → どれの責務でもない → **Domain Service**

```python
class RecommendationService:
    def recommend_for(
        self,
        member: Member,
        all_books: list[Book],
        history: list[Loan],
    ) -> list[Book]:
        # ランキングロジック
        ...
```

### Stateless が原則

Domain Service は **状態を持たない**。引数で受け取って戻り値を返すだけ。
状態を持ち始めたら、それは Entity か Aggregate にすべき。

### Application Service との違い

紛らわしいが別物。

| | Domain Service | Application Service |
|---|---|---|
| 何をする | ドメインルールを表現 | ユースケースを表現 |
| 例 | `RecommendationService` | `BorrowBookUseCase` |
| 副作用 | なし（pure） | あり（DB 保存、イベント発行など） |
| 依存 | Entity / VO のみ | Repository / EventBus / etc. |
| 層 | Domain | Application |

Phase 3 で Application Service（Use Case）を扱うので、混同しないこと。

### このフェーズでの Domain Service

「**返却時の延滞料計算**」を Domain Service で書く。
これは Loan Entity の中に書いてもよいが、料金体系の変更（割引、会員ランク別など）を見越して外に出す例として導入する。

### Step 2.3 まとめ

- 「どの Entity/VO の責務でもない」ルールの居場所
- Stateless が原則
- Application Service とは違う層

---

## Step 2.4 Aggregate（アグリゲート）— ★ DDD の最重要概念

### 定義

> **強い不変条件で結ばれた、Entity と VO の固まり。1 つのトランザクション境界として扱う**

これが DDD で **最も理解の得失差が大きい概念**。これが分かれば設計の質が一段上がる。

### 用語の整理

- **Aggregate**: 不変条件で結ばれた Entity / VO の固まり
- **Aggregate Root**: その固まりの「外から触れる唯一の入口」となる Entity
- **不変条件 (invariant)**: 「この固まりの中で常に成り立っていなければならないルール」

### 図書貸出での Aggregate 設計

候補1: **Member Aggregate**
- Aggregate Root: `Member`
- 含む: `Member` + `ActiveLoanIds`（その会員が今借りている貸出 ID の集合）
- 不変条件: 「同時貸出は 3 冊まで」「延滞中は新規貸出不可」

候補2: **Loan Aggregate**
- Aggregate Root: `Loan`
- 含む: `Loan` 1 つ
- 不変条件: 「返却日は貸出日より後」「ReturnedAt が設定されていれば DueAt から延滞日数を計算できる」

候補3: **Book Aggregate**
- Aggregate Root: `Book`
- 含む: `Book` + `IsBorrowedBy: MemberId | None`
- 不変条件: 「同時に 1 人しか借りられない」

このフェーズではこの 3 つの Aggregate に分割する。

### なぜ Aggregate という単位を作るのか

#### 理由 1: 不変条件の局所化

「会員の貸出は 3 冊まで」というルールは、Member Aggregate の中で**閉じて守られる**。
外から `member._active_loans = 5` のような書き換えを禁止し、`member.borrow(loan_id)` という入口だけを用意する。

```python
class Member:
    def borrow(self, loan_id: LoanId) -> None:
        if len(self._active_loan_ids) >= MAX_ACTIVE_LOANS:
            raise CannotBorrowError("max loans reached")
        if self._is_overdue:
            raise CannotBorrowError("member is overdue")
        self._active_loan_ids.add(loan_id)
```

不変条件を守るロジックは Aggregate の中に集約。
**「ルールがどこにある？」と探したら Aggregate Root のメソッドを読めばいい**。

#### 理由 2: トランザクション境界

> **1 つのトランザクションでは 1 つの Aggregate しか変更しない**

これが Vaughn Vernon が IDDD で強調するルール。理由：

- 1 トランザクションで複数 Aggregate を変更すると、ロック範囲が広がる
- 結果整合性で済むなら、それぞれの Aggregate を別トランザクションで更新し、Domain Event で繋ぐ

実例：「貸出する」操作は本来：
1. Member の active_loans を増やす
2. Book を borrowed 状態にする
3. Loan を新規作成

を全部やる必要があるが、これを **1 トランザクションでまとめる** vs **Member 更新 + イベント → Book 更新 + Loan 作成** のどちらにするか、は Aggregate 境界の引き方次第。

このフェーズではまず **1 トランザクション内で 3 Aggregate を更新する**シンプルな設計で書く。
Phase 7（高度なパターン）で結果整合性版を検討する。

#### 理由 3: 集約間は ID で参照

```python
# 良い: ID で参照
class Loan:
    member_id: MemberId
    book_id: BookId

# 悪い: 直接参照
class Loan:
    member: Member  # Member Aggregate を Loan の中に持つ → 二重編集の元
    book: Book
```

ID 参照にすることで：
- 各 Aggregate を独立にロード・保存できる
- Aggregate 間の結合度が下がる
- 永続化の責務が明確（Member Repository / Loan Repository が独立）

### Aggregate のサイズの選び方

- **小さく作るのが原則**（Vaughn Vernon の "Effective Aggregate Design"）
- 同一トランザクションでの整合性が必要な範囲だけを Aggregate にする
- 「これも一緒に変更されるべき？」と聞いて「いや、結果整合で OK」なら別 Aggregate

### このフェーズでの「同時貸出 3 冊」ルールはどこに置く？

候補：
- A. Member Aggregate に置く: `Member.borrow(loan_id)` で 3 冊チェック
- B. Loan Aggregate に置く: 不可能（Loan は 1 つの貸出を表すので、合計を知らない）
- C. Domain Service に置く: 可能だが Member の不変条件が外に出てしまう

→ **A が正解**。Member の不変条件は Member Aggregate 内に。

### Step 2.4 まとめ

- Aggregate = 不変条件で結ばれた Entity/VO の固まり
- トランザクション境界 = Aggregate 境界
- 集約間は ID で参照
- 小さく作る
- このフェーズでは Member / Book / Loan の 3 Aggregate に分割

---

## Step 2.5 Aggregate Root（アグリゲートルート）

### 定義

> Aggregate の **唯一の外部入口** となる Entity

ルールは 2 つ：

1. **外から触れるのは Aggregate Root だけ**
2. **Aggregate 内の他の Entity / VO は、AR 経由でしかアクセスできない**

### 例

仮に注文（Order）Aggregate があり、内部に注文明細（OrderLine）が複数ある場合：

```python
# 良い: Order を経由
order = order_repository.find_by_id(order_id)
order.add_line(product_id, quantity)  # AR 経由で OrderLine を追加
order.remove_line(line_id)

# 悪い: OrderLine を直接いじる
line = order_line_repository.find_by_id(line_id)  # OrderLine 専用 Repo はそもそも作らない
line.quantity = 5  # AR の不変条件を回避できてしまう
```

OrderLine 専用の Repository を作らない、という規律も Aggregate Root の帰結。

### このフェーズでは

- `Member` Aggregate の Root は `Member` 自身（内部に LoanId の集合を持つ）
- `Book` Aggregate の Root は `Book` 自身
- `Loan` Aggregate の Root は `Loan` 自身

各 Aggregate のサイズが小さいので Root = Aggregate = 1 Entity になっている。

### Repository は Aggregate Root ごとに 1 つ

DDD のルール：

> **Repository は Aggregate Root ごとに 1 つだけ作る**

このフェーズだと：
- `MemberRepository`
- `BookRepository`
- `LoanRepository`

の 3 つ。`MemberLoanCountRepository` のような切り口は作らない。

### Step 2.5 まとめ

- AR は Aggregate の唯一の外部入口
- Aggregate 内の他オブジェクトは AR 経由でしかアクセス不可
- Repository は AR ごとに 1 つ

---

## Step 2.6 Domain Event（ドメインイベント）

### 定義

> **ドメインで起きた、ビジネス的に意味のある「事実」を表す不変な値オブジェクト**

命名規則は **過去形**（`BookBorrowed`, `LoanReturned`, `MemberOverdue`）。

### なぜ必要か

Phase 1 では `borrow_book` の中で本の在庫更新、会員の貸出数更新、Slack 通知…と全部同居していた。
これを：

1. **「貸出が起きた」という事実 (BookBorrowed イベント) を発生させる**
2. **その事実に応じて何をするかは別の場所で決める**

と分離すると、副作用を Domain から切り離せる。

```python
class Member:
    def borrow(self, book_id: BookId, today: date) -> "BookBorrowed":
        # ... バリデーション + 状態変更
        return BookBorrowed(
            member_id=self.id,
            book_id=book_id,
            borrowed_at=today,
        )
```

呼び出し側は：

```python
event = member.borrow(book_id, today)
event_bus.publish(event)
```

`event_bus` の購読側で：
- Slack に通知
- メール送信
- 統計更新
- 別 Aggregate の更新

を独立に実行する。**Member は誰が購読しているか知らない**。

### Domain Event の特性

1. **過去形命名**: イベントは「すでに起きたこと」を表す
2. **不変**: 一度発生したイベントは書き換えない（過去は変わらない）
3. **値オブジェクト**: ID を持たない（ただし冪等性のために event_id を持つこともある）
4. **十分な情報を含む**: 後から DB を引かなくても処理できるよう、必要な情報を全部詰める（event-carried state transfer）

### Python での実装

```python
@dataclass(frozen=True)
class BookBorrowed:
    member_id: MemberId
    book_id: BookId
    loan_id: LoanId
    borrowed_at: date
    due_at: date
```

`frozen=True` で不変。

### Go での実装

```go
type BookBorrowed struct {
    MemberID   MemberID
    BookID     BookID
    LoanID     LoanID
    BorrowedAt time.Time
    DueAt      time.Time
}
```

公開フィールドだが、新しい struct を返すパターンで不変を維持する。

### このフェーズでは Event を「集めるだけ」

Phase 2 では Aggregate の操作が Event を返すようにする。配信（EventBus）は Phase 4 で扱う。

```python
class Member:
    def __init__(self, ...):
        self._pending_events: list[object] = []

    def borrow(self, ...) -> None:
        # ... 状態変更
        self._pending_events.append(BookBorrowed(...))

    def pull_events(self) -> list[object]:
        events = self._pending_events
        self._pending_events = []
        return events
```

Aggregate が「自分の中で起きたイベント」を貯めておき、外部（Use Case）が pull する形。

### Step 2.6 まとめ

- Domain Event = 過去形、不変、ビジネス的事実を表す値
- 副作用を Aggregate から切り離す手段
- このフェーズでは Aggregate 内に貯めて外部から pull
- 配信は Phase 4

---

## Step 2.7 Factory（ファクトリ）

### 定義

> **複雑な Aggregate / Entity の生成ロジックを集約する関数 or クラス**

何のために必要か：
- コンストラクタが複雑になりすぎる
- 生成時に **不変条件を保証** したい（部分的に組み立てて壊れた状態を作らせない）
- 外部から Entity を構築する際の入口を統制したい

### 例: Loan を作る

`Loan` を作るには：
- 一意な `LoanId` を発番
- `MemberId` / `BookId` を受け取る
- `BorrowedAt` は今日、`DueAt` は今日 + 14 日

これを単純な `Loan(...)` コンストラクタに任せると、呼び出し側が DueAt を計算する責任を持ってしまう。

```python
class LoanFactory:
    def create(
        self,
        member_id: MemberId,
        book_id: BookId,
        today: date,
    ) -> Loan:
        return Loan(
            id=LoanId.new(),  # uuid 等で一意発番
            member_id=member_id,
            book_id=book_id,
            borrowed_at=today,
            due_at=today + timedelta(days=LoanPeriod.default().days),
            returned_at=None,
        )
```

### このフェーズでの使い所

`LoanFactory` を導入し、`Loan` の生成は Factory 経由にする。
Member や Book は単純なので Factory なしで OK。

### Static method としての Factory

クラスメソッドで書くこともある：

```python
class Loan:
    @classmethod
    def issue(cls, member_id: MemberId, book_id: BookId, today: date) -> "Loan":
        return cls(
            id=LoanId.new(),
            ...
        )
```

このフェーズでは static method 形式を採用する（小規模なため）。

### Step 2.7 まとめ

- Factory = 複雑な生成ロジックを集約
- 生成時の不変条件を保証
- このフェーズでは `Loan.issue(...)` という class method として実装

---

## Step 2.8 Specification（仕様）

### 定義

> **ドメインルール（条件）をオブジェクトとして表現したもの**

`x > 10 and y < 5` のような条件を、関数や if 文ではなく **値として持ち回れるオブジェクト**にする。

### なぜ必要か

- ルールを引数として渡せる（「この仕様を満たす本を全部出して」）
- ルールを合成できる（`and`, `or`, `not`）
- ルールに名前が付くので語彙が増える
- テストしやすい

### 例

```python
class CanBorrowSpec:
    """「この会員はこの本を借りられるか」の仕様"""

    def is_satisfied_by(self, member: Member, book: Book) -> bool:
        return (
            not member.is_overdue
            and member.active_loans_count < MAX_ACTIVE_LOANS
            and book.is_available
        )
```

呼び出し側：
```python
if not CanBorrowSpec().is_satisfied_by(member, book):
    raise CannotBorrowError()
```

### 合成

```python
class AndSpec:
    def __init__(self, left, right):
        self.left = left
        self.right = right

    def is_satisfied_by(self, x):
        return self.left.is_satisfied_by(x) and self.right.is_satisfied_by(x)
```

```python
spec = ActiveBookSpec().and_(NotBorrowedSpec()).and_(NotReservedSpec())
available_books = [b for b in books if spec.is_satisfied_by(b)]
```

### このフェーズでの使い方

`CanBorrowSpec` を Domain Service の延長として導入し、Aggregate のメソッドから呼ぶ形を見せる。
ただし「全例に Specification を使う」のは過剰なので、複雑なルールに絞る。

### Specification と Entity メソッドの選び分け

- **単純な「自分の状態だけで判断できる」ルール** → Entity のメソッド (`member.can_borrow()`)
- **「複数のオブジェクトを巻き込む」「再利用したい」「合成したい」** → Specification

### Step 2.8 まとめ

- Specification = ルールを値として持ち回るオブジェクト
- 合成可能（and, or, not）
- 過剰使用に注意、複雑/再利用が必要なルールに限定

---

## Phase 2 全体まとめ

| 構成要素 | 解決する問題 | 実装の鍵 |
|---|---|---|
| Entity | Anemic Domain / Feature Envy | ID で識別、振る舞いを内に持つ |
| Value Object | Primitive Obsession | 値で等価、不変、コンストラクタでバリデーション |
| Domain Service | Entity に置けないルール | Stateless、引数で受け取って戻り値で返す |
| Aggregate | 不変条件の散逸 | 一貫性境界、トランザクション境界 |
| Aggregate Root | カプセル化破壊 | 唯一の入口、Repository も AR ごと |
| Domain Event | 副作用の同居 | 過去形、不変、Aggregate 内に貯めて pull |
| Factory | 生成時不変条件 | 複雑な生成を集約、static method でも OK |
| Specification | ルールの再利用 | 値として合成可能、複雑なルールに限定 |

### Phase 1 から何が変わったか（コードを見比べる）

- `borrow_book(member_id: str, book_id: str)` → `member.borrow(book_id: BookId, ...)` (Entity に振る舞い + VO で型安全)
- `if member["loans_count"] >= 3` → `if not member.can_borrow()` (Tell, Don't Ask)
- 在庫更新・貸出記録追加・延滞料計算が同居 → Member / Book / Loan の各 Aggregate に分離
- `members[id] = {...}` → `MemberRepository.find_by_id(MemberId)` ※ Repository 自体は Phase 3
- 副作用を返り値で持ち帰る → `Member.borrow(...)` が `BookBorrowed` イベントを生成

---

## Python と Go の差分（このフェーズ時点）

| 観点 | Python | Go |
|---|---|---|
| Entity の同一性 | `__eq__` / `__hash__` を ID ベースで | `Equals` メソッド + `==` は使わない |
| VO の不変性 | `@dataclass(frozen=True)` | private field + constructor 関数 + 値レシーバ |
| カプセル化 | `_` プレフィックス（規律） | 小文字 = package private（コンパイラ強制）|
| Domain Event | `@dataclass(frozen=True)` の純粋データ | struct + 公開フィールド、新規生成のみ許す慣用 |
| Aggregate のメソッド | `self` でフィールド更新 | ポインタレシーバ `*Member` で更新 |
| Specification の合成 | クラス + 演算子オーバーロード | interface + 関数合成 |

**全体として Go の方がカプセル化を強制できるので Aggregate Root の規律を守りやすい。**
Python は規律で守る部分が多いが、`@dataclass(frozen=True)` で VO に関しては Go と同じくらい強い。
