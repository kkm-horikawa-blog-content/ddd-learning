# 別セッションで教材作成を再開する手順

このリポジトリは **複数 Claude セッションにまたがって教材を完成させる**前提で設計されている。
新しい端末・新しい Claude セッションでも、ここを読めば即座に再開できる。

## 学習者として再開する場合

```bash
cd ~/work/ddd-learning
cat PROGRESS.md   # どこまで読んだか確認
cat CURRICULUM.md # 全体地図
```

次に取り組む Phase の `phases/NN_xxx/notes.md` から再開。

## 教材を作成する Claude セッションを再開する場合

新しい Claude セッションを開いたら、以下のプロンプトをそのまま貼る：

```
~/work/ddd-learning/ で DDD/Clean Architecture の教材を作成中です。
README.md, CURRICULUM.md, PROGRESS.md, HOW_TO_RESUME.md を読んで、
PROGRESS.md の「教材作成進捗」セクションで未完の Phase を見つけ、
そこから教材作成を続けてください。

各 Phase の作成方針：
- phases/NN_<name>/notes.md … 概念解説（メイン読み物、日本語）
- phases/NN_<name>/python/  … uv プロジェクト、runnable、pytest 緑
- phases/NN_<name>/go/      … go module、runnable、go test 緑
- 図書貸出システムを題材に、前 Phase からの差分を強調
- Python → Go の順、最後に「Python と Go で何が違ったか」を notes.md に追記

完了したら PROGRESS.md の「教材作成進捗」を更新してコミット。
```

## 設計上の前提（教材作成 Claude 向け）

1. **各 Phase は独立して動く** — 前 Phase をコピーして改造する形 OK。grep で前後関係を辿れる必要なし
2. **Python 3.12+ / Go 1.22+** を前提
3. **依存は最小限** — Phase 0-3 は標準ライブラリ + pytest + testify のみ。Phase 4 から SQLAlchemy / sqlx、Phase 5 から FastAPI / chi
4. **テストは緑で commit** — 動かない教材は教材ではない
5. **notes.md は読んで分かる** — コードを見なくても概念が伝わるように書く
6. **Python と Go の差分を意識** — 同じ概念がどう違って表現されるかを毎回明記
7. **学習者は 10 年 Python × Django 専業、Go 初学者** — 既知の Python 概念は省略可、Go 構文は丁寧に
8. **コミットメッセージ** — `phase NN.M: <内容>` 形式、日本語
9. **絵文字禁止**（学習者が拒否のため、グローバル CLAUDE.md より）

## ファイル命名規則

- Phase ディレクトリ: `phases/NN_<snake_case_name>/`
- Step は `notes.md` 内のセクション見出しで区切る（`## Step 2.3 Domain Service`）
- Python パッケージ: `library`（全 Phase 共通）
- Go モジュール: `github.com/m-horikawa/ddd-learning/phaseNN`

## 技術スタック決定

| Phase | Python 追加依存 | Go 追加依存 |
|---|---|---|
| 0 | pytest | testify |
| 1-2 | （上記のみ） | （上記のみ） |
| 3 | dependency-injector（任意） | （標準で） |
| 4 | sqlalchemy[asyncio] | jmoiron/sqlx, mattn/go-sqlite3 |
| 5 | fastapi, typer, uvicorn | go-chi/chi, spf13/cobra |
| 7 | （標準で） | （標準で） |
| 8 | hypothesis, mutmut, import-linter | rapid, depguard |

## トラブルシューティング

### `uv run pytest` が失敗する
```bash
cd phases/NN_<name>/python
uv sync
uv run pytest -v
```

### `go test` が失敗する
```bash
cd phases/NN_<name>/go
go mod tidy
go test ./...
```

### Phase が壊れた（git で戻したい）
各 Phase 完成時にコミットしているので：
```bash
git log --oneline -- phases/NN_<name>/
git checkout <commit_sha> -- phases/NN_<name>/
```
