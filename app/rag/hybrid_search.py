from typing import List
from collections import defaultdict

from app.config import get_settings
from app.rag.retriever import retrieve as dense_retrieve
from app.rag.reranker import rerank
from app.rag.chunker import Chunk


def hybrid_search(query: str, top_k: int = 5, filters: dict = None) -> List[Chunk]:
    settings = get_settings()
    dense_chunks = dense_retrieve(query, top_k=settings.retrieval_top_k, filters=filters)
    fused = reciprocal_rank_fusion(dense_chunks, [], k=settings.retrieval_top_k)
    reranked = rerank(query, fused, top_k=min(top_k, settings.rerank_top_k))
    return reranked


def reciprocal_rank_fusion(dense_results: List[Chunk], sparse_results: List[Chunk], k: int = 60) -> List[Chunk]:
    scores = defaultdict(float)
    chunk_map = {}

    for rank, chunk in enumerate(dense_results):
        scores[chunk.chunk_id] += 1.0 / (k + rank + 1)
        chunk_map[chunk.chunk_id] = chunk

    for rank, chunk in enumerate(sparse_results):
        scores[chunk.chunk_id] += 1.0 / (k + rank + 1)
        chunk_map[chunk.chunk_id] = chunk

    sorted_ids = sorted(scores, key=scores.get, reverse=True)
    return [chunk_map[cid] for cid in sorted_ids if cid in chunk_map]
