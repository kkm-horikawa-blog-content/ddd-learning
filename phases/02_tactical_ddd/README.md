# Phase 2: 戦術 DDD - Building Blocks

DDD の戦術設計（Tactical Design）の中核。Phase 1 のアンチパターンを 1 つずつ解消する道具立てを揃える。

## このフェーズで学ぶ 8 つの構成要素

| Step | 概念 | 解決するアンチパターン |
|---|---|---|
| 2.1 | **Entity** | Anemic Domain / Feature Envy |
| 2.2 | **Value Object** | Primitive Obsession |
| 2.3 | **Domain Service** | (Entityに置けないルールの居場所) |
| 2.4 | **Aggregate** ★最重要 | Shotgun Surgery / 不変条件の散逸 |
| 2.5 | **Aggregate Root** | (集約への入口統制) |
| 2.6 | **Domain Event** | (副作用の分離・疎結合化) |
| 2.7 | **Factory** | (生成時不変条件の保証) |
| 2.8 | **Specification** | (ルールの再利用と合成) |

## 進め方

1. `notes.md` で各 Step の概念と「なぜ必要か」を読む
2. `python/src/library/` のコードで Python 実装を確認
3. `go/library/` のコードで Go 実装を確認
4. テストを実行
5. **Phase 1 の同じ操作（BorrowBook 等）が、どう変わったか**を見比べる

## 実行

```bash
cd python && uv run pytest -v
cd ../go && go test -v ./...
```

## 完了条件

- [ ] Entity と Value Object の違いを 30 秒で説明できる
- [ ] 「Aggregate とは何か」を「不変条件」「トランザクション境界」を使って説明できる
- [ ] Aggregate 間の参照が ID 経由である理由を説明できる
- [ ] Domain Event の命名規則（過去形）と使い所を説明できる
- [ ] Phase 1 の `borrow_book` が Phase 2 でどう変わったか比較できる
