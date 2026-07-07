from typing import List

from app.rag.chunker import Chunk


def rerank(query: str, chunks: List[Chunk], top_k: int = 5) -> List[Chunk]:
    if len(chunks) <= top_k:
        return chunks

    query_words = set(query.lower().split())

    for chunk in chunks:
        chunk_words = set(chunk.content.lower().split())
        term_overlap = len(query_words & chunk_words) / max(len(query_words), 1)
        chunk._rerank_score = term_overlap

    scored = sorted(chunks, key=lambda c: getattr(c, "_rerank_score", 0), reverse=True)
    return scored[:top_k]
