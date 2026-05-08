"""ドメイン例外。Domain 層に閉じる。
インフラ例外（DB エラー等）は infrastructure 層で別途定義する。
"""

from __future__ import annotations


class DomainError(Exception):
    """全ドメイン例外の基底。"""


class CannotBorrowError(DomainError):
    """会員側の理由で貸出できない（延滞中、上限到達など）。"""


class BookNotAvailableError(DomainError):
    """本側の理由で貸出できない（既に貸出中など）。"""


class CannotReturnError(DomainError):
    """返却できない（既に返却済みなど）。"""
