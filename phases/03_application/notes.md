# Phase 3: アプリケーション層 — 詳説

---

## Step 3.1 Use Case / Interactor

### 定義

> **「アプリケーションが提供する 1 つの操作」を、1 つのクラス（または関数）として表現したもの**

別名: Interactor（Robert C. Martin の Clean Architecture 用語）。

### 「1 ユースケース 1 クラス」の利点

Phase 1 では `borrow_book(member_id, book_id, today)` という関数が 9 つのことをやっていた。
Phase 3 では：

```python
class BorrowBookUseCase:
    def execute(self, command: BorrowBookCommand) -> BorrowBookResult: ...

class ReturnBookUseCase:
    def execute(self, command: ReturnBookCommand) -> ReturnBookResult: ...

class RegisterMemberUseCase:
    def execute(self, command: RegisterMemberCommand) -> RegisterMemberResult: ...
```

各 Use Case は：

- **1 つの責務**だけを持つ
- **依存をコンストラクタで明示**（Repository, UnitOfWork, Clock, EventBus など）
- **入力は Command DTO、出力は Result DTO**（Entity を直接外に出さない）
- **Domain ロジックを呼び出すだけ、自分では業務ルールを判断しない**

### Use Case の構造（典型）

```python
class BorrowBookUseCase:
    def __init__(
        self,
        members: MemberRepository,
        books: BookRepository,
        loans: LoanRepository,
        uow: UnitOfWork,
        clock: Clock,
        events: EventBus,
    ) -> None:
        ...

    def execute(self, cmd: BorrowBookCommand) -> BorrowBookResult:
        with self._uow:
            # 1. 必要な Aggregate をロード
            member = self._members.get(cmd.member_id)
            book = self._books.get(cmd.book_id)

            # 2. Domain ロジックを実行（不変条件は Aggregate 内で守られる）
            loan = Loan.issue(member.id, book.id, today=self._clock.now())
            event = member.borrow(book.id, loan.id, today=self._clock.now())
            book.lend_to(member.id)

            # 3. 永続化
            self._members.save(member)
            self._books.save(book)
            self._loans.save(loan)

            # 4. イベント発行（コミット後）
            self._uow.commit()
            self._events.publish_all([event])

            return BorrowBookResult(loan_id=loan.id, due_at=loan.window.due_at)
```

ポイント：

- **Use Case の中にビジネスルール（if 文での判定）を書かない**。判定は Domain（Aggregate のメソッド）に任せる
- **Use Case は手続きを記述する**だけ。「ロード → ドメイン操作 → 保存 → 通知」のシナリオ
- **Use Case は副作用を持つ**（ここが Domain Service との大きな違い）

### Step 3.1 まとめ

- 1 ユースケース 1 クラス
- ビジネスルールは Domain、手続きは Use Case
- 依存はコンストラクタで明示
- 入出力は DTO

---

## Step 3.2 Repository（ポート）

### 定義

> **永続化を、Collection-like な抽象として表現するインターフェース**

- 「DB のラッパー」ではない
- 「Aggregate を取り出す/保存する」という業務的な操作を抽象化したもの
- **Aggregate Root ごとに 1 つだけ**

### Port としての Repository

`Repository` という名前だが、実体は **Port（Hexagonal Architecture の用語）**。

```python
class MemberRepository(Protocol):
    def get(self, member_id: MemberId) -> Member: ...
    def save(self, member: Member) -> None: ...
```

Application 層が「私はこういう機能が外に必要」と宣言する。
Infrastructure 層がそれを実装する（SQL でも In-Memory でも JSON ファイルでも）。

### Collection 風 vs DAO 風

- **Collection 風**（DDD 推奨）: `find_by_id`, `save`, `remove` のようなコレクション操作
- **DAO 風**（避ける）: `update_loan_count`, `set_book_available` のような **テーブル操作**寄り

DAO 風は Anemic Domain Model を生む（業務ルールが SQL 側に散る）。

### Aggregate Root ごとに 1 つ

このフェーズだと：
- `MemberRepository`
- `BookRepository`
- `LoanRepository`

の 3 つだけ。`MemberLoanRepository` のような切り口は作らない。
**Aggregate Root と Repository は 1 対 1**。

### Step 3.2 まとめ

- Repository は Port（抽象）
- Application 層に置く（Domain でも可、流派による）
- Aggregate Root ごとに 1 つ
- Collection 風 API、DAO 風は避ける

### このフェーズでの実装

In-Memory 実装のみ提供（Phase 4 で SQL 実装に置き換える）。

---

## Step 3.3 Unit of Work（UoW）

### 定義

> **複数の Repository 操作を 1 つのトランザクションとして束ねる境界**

### なぜ必要か

「貸出する」操作は：
1. Member.borrow() を呼ぶ
2. Book.lend_to() を呼ぶ
3. Loan を新規作成
4. すべてを永続化

これを 1 トランザクションで実行する必要がある。途中で失敗したら全部ロールバック。

```python
class UnitOfWork(Protocol):
    def __enter__(self) -> "UnitOfWork": ...
    def __exit__(self, *args) -> None: ...  # 例外なら rollback、なければ何もしない
    def commit(self) -> None: ...
    def rollback(self) -> None: ...
```

### Aggregate との関係（重要）

**「1 トランザクションでは 1 つの Aggregate しか変更しない」**（Vaughn Vernon）

これは厳密にはトランザクション境界を Aggregate 境界と一致させるべき、というガイドラインだが、
このフェーズの図書貸出ではあえて 3 Aggregate（Member / Book / Loan）を 1 UoW で更新する。

理由：
- 貸出は「3 つの Aggregate を同時に整合させる必要がある」操作
- 結果整合性で済むかもしれないが、設計判断としては「強整合性が要件」と置く

Phase 7 でこれを「結果整合性 + Saga」で書き直す比較演習をする。

### Python: contextmanager として実装

```python
with self._uow:
    member = self._members.get(...)
    member.borrow(...)
    self._members.save(member)
    self._uow.commit()
# with を抜ける時に exception があれば rollback
```

### Go: Transaction 関数として実装

Go には with 文がないので、関数を渡す形が慣用：

```go
err := uow.Run(ctx, func(ctx context.Context) error {
    member, _ := members.Get(ctx, memberID)
    member.Borrow(...)
    members.Save(ctx, member)
    return nil
})
```

クロージャの中で起きた error を受けて自動で rollback。

### Step 3.3 まとめ

- UoW = 複数 Repository の atomic 境界
- このフェーズでは In-Memory なので形だけだが、Phase 4 の SQL で本領発揮する
- 1 UoW = 1 Aggregate が原則だが、強整合性が要件なら例外あり

---

## Step 3.4 Application Service vs Domain Service

### 紛らわしいので整理

| | Domain Service | Application Service (= Use Case) |
|---|---|---|
| 何をする | ドメインルールを表現 | ユースケースを実行 |
| 例 | `OverdueFineCalculator` | `BorrowBookUseCase` |
| 副作用 | なし（pure） | あり（DB 保存、イベント発行） |
| 依存 | Entity / VO のみ | Repository, UoW, Clock, EventBus |
| 層 | Domain | Application |
| トランザクション | 知らない | 開始・コミットする |
| 命名 | `<XxxCalculator>`, `<XxxResolver>` | `<XxxUseCase>`, `<DoXxxInteractor>` |

### 判断フロー

「これ、Application Service？ Domain Service？」と迷ったとき：

```
このサービスは、DB / 外部API / 時刻 / 乱数 のどれかに依存するか？
├── Yes → Application Service
└── No → Domain Service
```

### このフェーズでの例

- `OverdueFineCalculator`: Money と日数だけで完結 → Domain Service
- `BorrowBookUseCase`: Repository（DB） + Clock（時刻）に依存 → Application Service

### Step 3.4 まとめ

- 副作用 / 外部依存があれば Application Service
- 純粋に Entity/VO だけなら Domain Service
- 命名で区別（`Calculator` vs `UseCase`）

---

## Step 3.5 DTO と Boundary（境界）

### Entity を境界の外に出さない

Use Case の入出力には **DTO（Data Transfer Object）** を使う。
Entity を直接返すと：

- HTTP レイヤや UI レイヤが Domain の構造に依存してしまう
- Entity の振る舞いが外で呼ばれて不変条件が壊れる
- Entity を変更すると外部 API のスキーマが壊れる

```python
# Bad: Entity を返す
def execute(self, ...) -> Member: ...

# Good: DTO を返す
@dataclass(frozen=True)
class BorrowBookResult:
    loan_id: str
    due_at: date
    member_active_loans: int
```

### Command / Query という分け方

入力 DTO の典型的な命名規則：

- 状態を変える操作の入力 → `<XxxCommand>`
- 状態を変えない問い合わせの入力 → `<XxxQuery>`

```python
@dataclass(frozen=True)
class BorrowBookCommand:
    member_id: str
    book_id: str
```

### 出力 DTO

- `<XxxResult>` （Use Case の戻り値）
- `<XxxView>` / `<XxxRow>` （Read 系の戻り値）

### このフェーズの DTO

- `BorrowBookCommand` / `BorrowBookResult`
- `ReturnBookCommand` / `ReturnBookResult`
- `RegisterMemberCommand` / `RegisterMemberResult`
- `RegisterBookCommand` / `RegisterBookResult`

### Step 3.5 まとめ

- Use Case の入出力は DTO で
- Entity / Aggregate を境界の外に漏らさない
- Command（書き換え系）/ Query（読み取り系）/ Result / View

### Pythonist 注意

`dataclass(frozen=True)` で十分。`pydantic.BaseModel` は HTTP 層（Phase 5）のシリアライズで使うが、Application 層では不要（フレームワーク依存を Application に持ち込まない）。

---

## Step 3.6 Composition Root / DI

### Composition Root とは

> **アプリケーションの起動時、すべての依存を解決して Use Case を組み立てる単一の場所**

Robert C. Martin の用語で、**Use Case を作るためのコードはここ 1 箇所だけに置く**べき、というルール。

### 例（手動 DI）

```python
def build_borrow_book_use_case() -> BorrowBookUseCase:
    members = InMemoryMemberRepository()
    books = InMemoryBookRepository()
    loans = InMemoryLoanRepository()
    clock = SystemClock()
    events = InProcessEventBus()
    uow = InMemoryUnitOfWork(members, books, loans)
    return BorrowBookUseCase(
        members=members,
        books=books,
        loans=loans,
        uow=uow,
        clock=clock,
        events=events,
    )
```

これを **Composition Root** と呼ぶ。`main()` 関数の中、または Phase 5 で使う FastAPI の `Depends()` の中、など、**起動経路に 1 箇所**だけある。

### DI Container を使う？

選択肢は 3 つ：

1. **手動 DI**（このフェーズで採用）: シンプル、最も推奨
2. **DI ライブラリ**（`dependency-injector`, `wired` など）: 複雑なグラフで便利、ただし学習コスト
3. **Service Locator**（`Container.get(ServiceName)`）: 反パターン気味、避ける

**「手動 DI で困るまでは手動 DI」** が現代の標準的なスタンス（10年前は DI Container が必須と思われていた）。

### Go: wire / 手動 / fx

Go の場合：

- **手動 DI**（このフェーズで採用）: 関数で組み立てる
- **wire**（Google 製）: コード生成で配線、コンパイル時検証
- **fx**（Uber 製）: 実行時 DI、複雑なアプリ向け

中規模までは手動 DI で十分。

### Step 3.6 まとめ

- Composition Root に依存解決を集約
- 手動 DI を第一選択
- アプリ全体の依存グラフを 1 箇所で見渡せる

---

## Phase 3 全体の図

```
                     ┌──────────────────────────┐
                     │  Composition Root        │
                     │  (main / build_xxx)      │
                     └────────┬─────────────────┘
                              │ 注入
                              ▼
              ┌───────────────────────────────┐
              │  Application Layer            │
              │  ┌─────────────────────────┐  │
              │  │  BorrowBookUseCase      │  │
              │  │  (Use Case = 手続き)    │  │
              │  └────┬────────────────────┘  │
              │       │ depends on (Port)     │
              │  ┌────▼─────┬─────┬────────┐  │
              │  │ Repo     │ UoW │ Clock  │  │
              │  │ Protocol │ ... │ ...    │  │  ← 抽象（Port）
              │  └──────────┴─────┴────────┘  │
              └────────────┬──────────────────┘
                           │ uses
                           ▼
              ┌───────────────────────────────┐
              │  Domain Layer (Phase 2)       │
              │  Member / Book / Loan         │
              │  + VO + Domain Event          │
              └───────────────────────────────┘
                           ▲
                           │ implements
              ┌────────────┴──────────────────┐
              │  Infrastructure Layer         │
              │  InMemoryMemberRepository     │  ← Port を実装
              │  InMemoryUnitOfWork           │
              │  SystemClock                  │
              │  InProcessEventBus            │
              └───────────────────────────────┘
```

依存方向：
- Application → Domain
- Infrastructure → Application（Port を実装）+ Domain（Entity を扱う）
- Composition Root → Application + Infrastructure（組み立てる）
- **Domain → 何にも依存しない**（純粋）

---

## Python と Go の差分（このフェーズ時点）

| 観点 | Python | Go |
|---|---|---|
| Repository 抽象 | `class MemberRepository(Protocol)` | `type MemberRepository interface { ... }` |
| Use Case の DI | コンストラクタで注入 | 構造体フィールド + コンストラクタ関数 |
| UnitOfWork | `with self._uow:` (context manager) | `uow.Run(ctx, func)` (高階関数) |
| Composition Root | factory 関数 | factory 関数 |
| エラー伝搬 | 例外で抜ける | error を return、毎レイヤで wrap |
| トランザクション | `with` ブロックで自動 rollback | defer + 関数戻り値での判定 |

Go の方が「トランザクション境界が明示的」だが、コード量は増える。Python の方が記述量は少ないが、`with` を忘れる事故余地がある。

---

## このフェーズの一文要約

> **Use Case はビジネスルールを判断しない。Use Case は手続きを記述するだけ。判断は Aggregate に問い合わせる。**

これさえ守れば、Application 層は薄くシンプルなままで、Domain 層に業務知識が集積していく。
