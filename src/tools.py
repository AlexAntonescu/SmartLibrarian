from typing import Dict
from .data_loader import parse_book_summaries

# Local in-memory dictionary for tool calls
_BOOKS = None

def _ensure_books():
    global _BOOKS
    if _BOOKS is None:
        _BOOKS = parse_book_summaries()
    return _BOOKS

def get_summary_by_title(title: str) -> str:
    books = _ensure_books()
    return books.get(title, "")
