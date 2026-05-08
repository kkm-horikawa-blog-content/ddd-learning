# 学習進捗

各 Step を読み終え、コードを動かし、自分の言葉で説明できると確信したら ✅ を付ける。
完了日も記録する。

## 凡例
- ⬜ 未着手
- 🟡 着手中
- ✅ 完了（読了 + コード実行 + 自分で説明できる）

## Phase 0: 土台

- [ ] 0.1 パターンの歴史と動機
- [ ] 0.2 The Dependency Rule
- [ ] 0.3 プロジェクト初期化
- [ ] 0.4 Pythonist のための Go 文法ツアー

## Phase 1: 悪い実装ベースライン

- [ ] 1.1 Python の手続き型実装
- [ ] 1.2 Go の手続き型実装
- [ ] 1.3 設計の臭いを言語化

## Phase 2: 戦術 DDD

- [ ] 2.1 Entity
- [ ] 2.2 Value Object
- [ ] 2.3 Domain Service
- [ ] 2.4 Aggregate ★
- [ ] 2.5 Aggregate Root
- [ ] 2.6 Domain Event
- [ ] 2.7 Factory
- [ ] 2.8 Specification

## Phase 3: アプリケーション層

- [ ] 3.1 Use Case / Interactor
- [ ] 3.2 Repository (Port)
- [ ] 3.3 Unit of Work
- [ ] 3.4 Application Service vs Domain Service
- [ ] 3.5 DTO と Boundary
- [ ] 3.6 Composition Root / DI

## Phase 4: インフラ層

- [ ] 4.1 In-Memory Repository
- [ ] 4.2 SQL Repository
- [ ] 4.3 ORM Model と Domain Entity の分離（Mapper）
- [ ] 4.4 Event Publishing
- [ ] 4.5 Outbox Pattern
- [ ] 4.6 Anti-Corruption Layer

## Phase 5: インターフェース層

- [ ] 5.1 HTTP Adapter
- [ ] 5.2 CLI Adapter
- [ ] 5.3 Worker Adapter
- [ ] 5.4 Presenter Pattern

## Phase 6: 戦略 DDD

- [ ] 6.1 Ubiquitous Language
- [ ] 6.2 Subdomain
- [ ] 6.3 Bounded Context
- [ ] 6.4 Context Map
- [ ] 6.5 Event Storming

## Phase 7: 高度なパターン

- [ ] 7.1 CQRS
- [ ] 7.2 Event Sourcing 入門
- [ ] 7.3 Saga / Process Manager
- [ ] 7.4 Eventual Consistency
- [ ] 7.5 Idempotency

## Phase 8: 品質とアーキテクチャ・フィットネス

- [ ] 8.1 Architecture Test
- [ ] 8.2 Property-based Test
- [ ] 8.3 Mutation Test
- [ ] 8.4 Test Pyramid for Clean Arch
- [ ] 8.5 C4 model diagram

## Phase 9: 実プロジェクト適用

- [ ] 9.1 アンチパターン図鑑
- [ ] 9.2 Strangler Fig
- [ ] 9.3 yorozu Review/Agent リファクタ演習
- [ ] 9.4 Modular Monolith
- [ ] 9.5 判断フローチャート

## Phase 10: 次のステップ

- [ ] 10.1 読書ガイド
- [ ] 10.2 OSS 実装の読み解き
- [ ] 10.3 自分のスタイル確立

---

## 教材作成進捗（Claude による）

教材自体の作成完了状況。学習者の進捗とは別。

- [x] インフラ整備（README / CURRICULUM / PROGRESS / HOW_TO_RESUME）
- [x] Phase 0 — notes.md / python/tour.py + tour_test.py (6 tests pass) / go/tour/tour.go + tour_test.go (7 tests pass)
- [x] Phase 1 — notes.md (4アンチパターン解説) / python (6 tests pass) / go (6 tests pass)
- [x] Phase 2 — notes.md (8 building blocks) / python (55 tests pass) / go (~50 subtests pass)
- [x] Phase 3 — notes.md (UseCase/Repository/UoW/DTO/CompositionRoot) / python integration (5 tests pass) / go integration (5 tests pass) / 3 層構造の確立
- [ ] Phase 4
- [ ] Phase 2
- [ ] Phase 3
- [ ] Phase 4
- [ ] Phase 5
- [ ] Phase 6
- [ ] Phase 7
- [ ] Phase 8
- [ ] Phase 9
- [ ] Phase 10
