# Phase 3: アプリケーション層

Phase 2 の Domain ビルディングブロックを土台に、**ユースケース駆動**のアプリケーション層を組み上げる。
ここで Clean Architecture のレイヤ構造（Domain / Application / Infrastructure）が初めて明示的に現れる。

## このフェーズで学ぶこと

| Step | 概念 |
|---|---|
| 3.1 | **Use Case / Interactor** — 1 ユースケース 1 クラス |
| 3.2 | **Repository（Port）** — Aggregate Root ごとに 1 つの抽象 |
| 3.3 | **Unit of Work** — 複数 Repository を atomic に commit する境界 |
| 3.4 | **Application Service vs Domain Service** — 判断軸 |
| 3.5 | **DTO と Boundary** — Entity を境界の外に漏らさない |
| 3.6 | **Composition Root / DI** — 手動配線 |

## 構造

Phase 2 までフラットだったコードを、明示的な 3 レイヤに再編成する：

```
python/src/library/
├── domain/                ← Phase 2 と同等、ただしサブパッケージ化
│   ├── value_objects.py
│   ├── events.py
│   ├── errors.py
│   ├── member.py
│   ├── book.py
│   ├── loan.py
│   └── services.py
├── application/           ← Phase 3 で追加
│   ├── ports.py           ← Repository / UnitOfWork / Clock / EventBus の Protocol
│   ├── dto.py             ← Command / Result
│   └── use_cases/
│       ├── register_member.py
│       ├── register_book.py
│       ├── borrow_book.py
│       └── return_book.py
└── infrastructure/        ← Phase 3 では In-Memory のみ
    └── memory/
        ├── member_repository.py
        ├── book_repository.py
        ├── loan_repository.py
        ├── unit_of_work.py
        ├── clock.py
        └── event_bus.py

tests/
├── unit/                  ← Domain のテスト（Phase 2 から再録）
└── integration/           ← Use Case + In-Memory Repo の契約テスト
```

Go 側は同じ思想で `internal/` 配下にパッケージを切る。

## 依存方向（コンパイラで検証可能になっている）

```
infrastructure ──▶ application ──▶ domain
       │                  │
       └──────────────────┴──▶ domain には誰でも依存可
       application は infrastructure を import 禁止
       domain は誰も import しない（純粋）
```

## 実行

```bash
cd python && uv run pytest -v
cd ../go && go test -v ./...
```

## 完了条件

- [ ] Use Case が「Aggregate を 2 つ以上巻き込む手続き」であることを説明できる
- [ ] Repository が抽象（Port）であり、infrastructure は実装でしかない理由を説明できる
- [ ] Unit of Work がなぜ必要かを「複数 Aggregate のトランザクション」の文脈で説明できる
- [ ] Application Service と Domain Service の違いを 30 秒で説明できる
- [ ] Phase 1 の `borrow_book` 関数 と Phase 3 の `BorrowBookUseCase.execute()` を見比べて、責務がどう分散したか説明できる
