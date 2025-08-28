import os
import chromadb
from chromadb.utils import embedding_functions
from typing import List, Tuple
from src.config import settings
from .data_loader import parse_book_summaries, make_documents

def get_or_create_collection():
    client = chromadb.PersistentClient(path=settings.chroma_dir)
    ef = embedding_functions.OpenAIEmbeddingFunction(
        api_key=settings.openai_api_key,
        model_name=settings.embed_model
    )
    coll = client.get_or_create_collection(settings.collection_name, embedding_function=ef)
    return coll

def ensure_loaded():
    coll = get_or_create_collection()
    if coll.count() > 0:
        return coll
    # Load from md
    book_map = parse_book_summaries()
    ids, docs, metas = make_documents(book_map)
    coll.add(ids=ids, documents=docs, metadatas=metas)
    return coll

def retrieve(query: str, top_k: int = None) -> List[Tuple[str, str]]:
    top_k = top_k or settings.top_k
    coll = ensure_loaded()
    out = coll.query(query_texts=[query], n_results=top_k)
    results = []
    for doc, meta in zip(out["documents"][0], out["metadatas"][0]):
        title = meta.get("title", "Unknown")
        results.append((title, doc))
    return results
