# DDD / Clean Architecture 学習リポジトリ

10年 Python × Django 専業のエンジニアが、**ドメイン駆動設計とクリーンアーキテクチャを国内上位 5% の水準で扱える**ようになることを目標にした、自学自習型の教材リポジトリ。

題材は **図書貸出システム** という最小ドメインを使い、Phase 1 の「悪い実装」から Phase 9 の「実プロジェクト適用」まで、同じドメインを段階的に進化させながら学ぶ。

各 Phase で **Python 実装 → Go 実装** の順に書くことで、DDD/Clean Architecture の概念を 2 つの言語で確認しつつ、Go 言語自体も並行して習得する。

## 対象読者

- **DDD / Clean Architecture を本格的に身につけたいエンジニア**
- **Python を実務で使っていて、Go も触ってみたい人** (元々の主対象)
- **Python 自体を学習中で、実用的なコードベースで使い方を見たい人**
    - `.py` ファイルには `@dataclass(frozen=True)`、`Protocol`、`__post_init__`、`__enter__/__exit__` (context manager)、`TypeVar`、`@classmethod`、例外階層の作り方など、DDD で頻出する Python 機能の解説コメントを付けている。Python の標準機能を「実際の設計の中でどう使うか」の参考にもなる。

## 全体構造

```
ddd-learning/
├── README.md              ← このファイル
├── CURRICULUM.md          ← 全 45 ステップの index
├── PROGRESS.md            ← 進捗管理（完了したステップを記録）
├── HOW_TO_RESUME.md       ← 別セッションで再開する手順
└── phases/
    ├── 00_foundations/
    ├── 01_baseline/
    ├── 02_tactical_ddd/
    ├── 03_application/
    ├── 04_infrastructure/
    ├── 05_interface/
    ├── 06_strategic_ddd/
    ├── 07_advanced_patterns/
    ├── 08_fitness/
    ├── 09_real_world/
    └── 10_next_steps/
```

各 Phase 配下は基本的にこの形：

```
phases/NN_<name>/
├── README.md           ← Phase 概要
├── notes.md            ← 概念解説（読み物のメイン）
├── python/             ← uv で初期化された runnable なプロジェクト
│   ├── pyproject.toml
│   ├── src/...
│   └── tests/...
└── go/                 ← go module で初期化された runnable なプロジェクト
    ├── go.mod
    └── ...
```

**各 Phase は前後の Phase から独立して動く**。`cd phases/02_tactical_ddd/python && uv run pytest` だけで実行可能。

## 使い方

### 初めて読むとき

1. `CURRICULUM.md` で全体地図を把握
2. `phases/00_foundations/` から順に読む
3. 各 Phase で `notes.md` → `python/` のコード → `go/` のコード の順
4. テストを **自分で実行** して動きを確認（読むだけでは身に付かない）
5. `PROGRESS.md` に完了日を記録

### 別セッションで再開するとき

`HOW_TO_RESUME.md` を参照。

## 前提環境

- Python 3.12+ （3.14 で動作確認）
- Go 1.22+ （1.26 で動作確認）
- uv 0.10+
- Make （任意、各 Phase の `make test` で実行）

## ライセンス

MIT 相当（個人学習・自由再配布可）。

## 注記

このリポジトリは個人が DDD / Clean Architecture を学ぶための教材であり、本番運用される図書館システムではない。記述には誤りが含まれる可能性がある。Issue / PR は歓迎する。
