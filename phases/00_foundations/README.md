# Phase 0: 土台

DDD/Clean Architecture を学ぶ前に必要な、思考のフレームワークと環境セットアップ。

## このフェーズで学ぶこと

| Step | テーマ | 所要時間目安 |
|---|---|---|
| 0.1 | パターンの歴史と動機（なぜ DDD/Clean Arch が生まれたか） | 20 分（読み物） |
| 0.2 | The Dependency Rule（依存は内側に向く、たった1つの原理） | 15 分 |
| 0.3 | プロジェクト初期化（uv / go mod / pytest / go test の動作確認） | 10 分（手を動かす） |
| 0.4 | Pythonist のための Go 文法ツアー | 60 分（手を動かす） |

## 進め方

1. `notes.md` を読む（メイン）
2. `python/` と `go/` のサンプルを実際に動かす
3. `python/` と `go/` の **同じことを違う書き方で表現している箇所**を見比べる
4. 自分の言葉で「依存ルール」を 30 秒で説明できれば次へ

## 実行

```bash
# Python
cd python
uv run pytest -v

# Go
cd go
go test -v ./...
```

## 完了条件

- [ ] 「Clean Architecture を一文で要約しろ」と言われて即答できる
- [ ] Go の struct / interface / メソッドレシーバを Python と対比して説明できる
- [ ] 両方のサンプルが手元で緑になる
