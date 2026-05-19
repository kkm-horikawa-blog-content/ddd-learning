"""ドメイン例外。Domain 層に閉じる。
インフラ例外 (DB エラー等) は infrastructure 層で別途定義する。

Python 学習者向けメモ — 例外階層の作り方:
- Exception を直接継承するのではなく、まず Domain 専用の基底 (DomainError) を作る
- 個別のドメイン例外はその基底を継承する
- こうしておくと、上位レイヤで「ドメイン例外だけ捕まえたい」が
  `except DomainError:` で書ける (`except (CannotBorrowError, ...)` を列挙せずに済む)
- 例外クラスの body が空 (pass や docstring だけ) でも問題ない。
  クラス本体は省略形として `class X(Base): ...` と書ける (今回は docstring だけある)
"""

from __future__ import annotations


class DomainError(Exception):
    """全ドメイン例外の基底。
    `except DomainError:` でこの図書館ドメインの例外を一括捕捉できるようにする。
    """


class CannotBorrowError(DomainError):
    """会員側の理由で貸出できない (延滞中、上限到達など)。"""


class BookNotAvailableError(DomainError):
    """本側の理由で貸出できない (既に貸出中など)。"""


class CannotReturnError(DomainError):
    """返却できない (既に返却済みなど)。"""
