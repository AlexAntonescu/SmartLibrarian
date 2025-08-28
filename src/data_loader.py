import os, re
from typing import Dict, List, Tuple
from .config import settings

BOOKS_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "book_summaries.md")

def parse_book_summaries(md_path: str = BOOKS_PATH) -> Dict[str, str]:
    if not os.path.exists(md_path):
        raise FileNotFoundError(f"Nu există fișierul cu rezumate: {md_path}")
    with open(md_path, "r", encoding="utf-8") as f:
        text = f.read()
    blocks = [b.strip() for b in text.split("## Title:") if b.strip()]
    data = {}
    for b in blocks:
        lines = b.strip().splitlines()
        title = lines[0].strip()
        summary = "\n".join(lines[1:]).strip()
        data[title] = summary
    return data

def make_documents(book_map: Dict[str, str]) -> Tuple[List[str], List[str], List[Dict]]:
    ids, docs, metas = [], [], []
    for i, (title, summary) in enumerate(book_map.items(), start=1):
        ids.append(f"doc-{i}")
        docs.append(f"Titlu: {title}\nRezumat: {summary}")
        metas.append({"title": title})
    return ids, docs, metas
