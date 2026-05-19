# カリキュラム全 45 ステップ

各 Step は `phases/<NN>_<name>/notes.md` 内の対応セクションで詳説。

## Phase 0: 土台

| Step | テーマ | 成果物 |
|---|---|---|
| 0.1 | パターンの歴史と動機 | `phases/00_foundations/notes.md` |
| 0.2 | The Dependency Rule（Clean Architecture の核） | 同上 |
| 0.3 | プロジェクト初期化（uv / go mod / pytest / go test） | `phases/00_foundations/python/` `go/` |
| 0.4 | Pythonist のための Go 文法ツアー | 同上 |

## Phase 1: 悪い実装ベースライン

| Step | テーマ |
|---|---|
| 1.1 | 図書貸出を「全部 1 関数」で Python 実装 |
| 1.2 | 同じものを Go で実装 |
| 1.3 | 設計の臭いを言語化（God function / Primitive Obsession / Feature Envy / Shotgun Surgery） |

## Phase 2: 戦術 DDD - Building Blocks

| Step | 概念 | キー学習 |
|---|---|---|
| 2.1 | **Entity** | 同一性 vs 等価性、ライフサイクル |
| 2.2 | **Value Object** | 不変性、副作用なし、等価性=値 |
| 2.3 | **Domain Service** | エンティティに置けないルール、Stateless |
| 2.4 | **Aggregate** ★最重要 | 一貫性境界、不変条件、トランザクション境界 |
| 2.5 | **Aggregate Root** | 唯一の入口、ID による集約間参照 |
| 2.6 | **Domain Event** | 過去形、不変、event-carried state transfer |
| 2.7 | **Factory** | 複雑な生成、不変条件を生成時に保証 |
| 2.8 | **Specification** | ルールを値として持ち回る、合成可能 |

## Phase 3: アプリケーション層

| Step | 概念 |
|---|---|
| 3.1 | Use Case / Interactor — 1 ユースケース 1 クラス |
| 3.2 | Repository（Port） — Collection-like API、Aggregate ごとに 1 つ |
| 3.3 | Unit of Work — トランザクション境界、複数 Repository の atomic コミット |
| 3.4 | Application Service vs Domain Service — 判断軸 |
| 3.5 | DTO と Boundary — Entity を境界の外に漏らさない |
| 3.6 | Composition Root / DI — Python 手動 / Go 手動 / wire |

## Phase 4: インフラ層

| Step | 内容 |
|---|---|
| 4.1 | In-Memory Repository |
| 4.2 | SQL Repository（SQLAlchemy Core / database/sql + sqlx） |
| 4.3 | ORM Model と Domain Entity の分離戦略（Mapper パターン） |
| 4.4 | Event Publishing（In-process EventBus） |
| 4.5 | Outbox Pattern — イベント配信の信頼性 |
| 4.6 | Anti-Corruption Layer — レガシー / 外部 API との境界 |

## Phase 5: インターフェース層

| Step | 内容 |
|---|---|
| 5.1 | HTTP Adapter — FastAPI / chi |
| 5.2 | CLI Adapter — typer / cobra |
| 5.3 | Worker Adapter — Celery / NATS Consumer |
| 5.4 | Presenter Pattern — レスポンス整形を Use Case から分離 |

## Phase 6: 戦略 DDD

| Step | 内容 |
|---|---|
| 6.1 | Ubiquitous Language — 用語集、命名規則 |
| 6.2 | Subdomain — Core / Supporting / Generic、投資判断 |
| 6.3 | Bounded Context — モデルの一貫性境界 |
| 6.4 | Context Map — Shared Kernel / Customer-Supplier / Conformist / ACL / OHS / Published Language / Separate Ways |
| 6.5 | Event Storming — ドメイン発見ワークショップ |

## Phase 7: 高度なパターン

| Step | 内容 |
|---|---|
| 7.1 | CQRS — Read/Write モデル分離 |
| 7.2 | Event Sourcing 入門 |
| 7.3 | Saga / Process Manager — 長期トランザクション |
| 7.4 | Eventual Consistency — 補償トランザクション |
| 7.5 | Idempotency — 重複実行に耐える設計 |

## Phase 8: 品質とアーキテクチャ・フィットネス

| Step | 内容 |
|---|---|
| 8.1 | Architecture Test — import-linter / depguard |
| 8.2 | Property-based Test — Hypothesis / gopter |
| 8.3 | Mutation Test — mutmut / go-mutesting |
| 8.4 | Test Pyramid for Clean Arch |
| 8.5 | C4 model diagram — Mermaid で記録 |

## Phase 9: 実プロジェクト適用

| Step | 内容 |
|---|---|
| 9.1 | アンチパターン図鑑 — Anemic Domain / Repository as DAO / Service-oriented hell / Smart UI |
| 9.2 | Strangler Fig パターン — レガシー Django を段階置換 |
| 9.3 | 自分が関わっている実プロジェクトのコードを段階的にリファクタリング（実地演習） |
| 9.4 | Modular Monolith — Clean Arch を全社全部適用しない現実解 |
| 9.5 | 判断フローチャート — このコードに DDD を適用すべきか？ |

## Phase 10: 次のステップ

| Step | 内容 |
|---|---|
| 10.1 | 読書ガイド — Blue Book / IDDD / Clean Architecture / Learning DDD / cosmic-python |
| 10.2 | OSS 実装の読み解き — cosmic-python / go-clean-arch / ardanlabs/service |
| 10.3 | 自分のスタイル確立 |

---

## 学習目標（完遂時）

- [ ] DDD の戦術パターン（Entity, VO, Aggregate, Repository, Domain Event, Service, Factory, Specification）を即答で説明・実装できる
- [ ] Clean Architecture の依存ルールを言語問わず維持できる
- [ ] Aggregate 境界とトランザクション境界の関係を説明できる
- [ ] レガシー Django プロジェクトに段階的にこれらを適用する戦略を立てられる
- [ ] CQRS / Event Sourcing / Saga が必要な場面と避けるべき場面を見極められる
- [ ] Python・Go 双方で同じ設計を表現できる
- [ ] 同僚に DDD/Clean Architecture を教えられる
