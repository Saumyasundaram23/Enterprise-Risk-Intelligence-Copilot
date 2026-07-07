from typing import List, Optional
from collections import defaultdict

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.config import get_settings
from app.rag.embedder import embed_query
from app.rag.chunker import Chunk


def retrieve(query: str, top_k: int = 5, filters: Optional[dict] = None) -> List[Chunk]:
    settings = get_settings()
    query_embedding = embed_query(query)

    where_filter = _build_where_filter(filters) if filters else None

    client = chromadb.PersistentClient(
        path=settings.chroma_persist_dir,
        settings=ChromaSettings(anonymized_telemetry=False),
    )

    try:
        collection = client.get_collection("risk_documents")
    except Exception:
        return []

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=settings.retrieval_top_k,
        where=where_filter,
        include=["documents", "metadatas", "distances"],
    )

    return _results_to_chunks(results)


def _build_where_filter(filters: dict) -> Optional[dict]:
    if not filters:
        return None

    conditions = []
    for key, value in filters.items():
        if isinstance(value, str):
            conditions.append({key: {"$eq": value}})
        elif isinstance(value, list):
            conditions.append({key: {"$in": value}})

    if len(conditions) == 1:
        return conditions[0]
    elif len(conditions) > 1:
        return {"$and": conditions}

    return None


def _results_to_chunks(results: dict) -> List[Chunk]:
    chunks = []
    ids = results.get("ids", [[]])[0]
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    for i, chunk_id in enumerate(ids):
        meta = metadatas[i] if i < len(metadatas) else {}
        distance = distances[i] if i < len(distances) else 0.0
        chunks.append(Chunk(
            chunk_id=chunk_id,
            document=meta.get("document", ""),
            doc_type=meta.get("doc_type", ""),
            content=documents[i] if i < len(documents) else "",
            section=meta.get("section", ""),
            page=meta.get("page", 0),
            business_unit=meta.get("business_unit", ""),
            quarter=meta.get("quarter", ""),
            embedding_model=meta.get("embedding_model", ""),
        ))
    return chunks
