import hashlib
import uuid
import datetime
from pathlib import Path
from typing import List

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.config import get_settings
from app.rag.parser import parse_file, ParsedDocument
from app.rag.chunker import chunk_document, Chunk
from app.rag.embedder import embed_chunks


def ingest_file(file_path: Path) -> dict:
    parsed = parse_file(file_path)
    if parsed is None:
        return {"status": "error", "reason": f"Unsupported file type: {file_path.suffix}"}

    chunks = chunk_document(parsed)
    ingested_at = datetime.datetime.utcnow().isoformat() + "Z"

    for chunk in chunks:
        chunk.ingested_at = ingested_at
        chunk.checksum = _compute_checksum(chunk.content)

    chunks = embed_chunks(chunks)
    _store_in_chroma(chunks)

    return {
        "status": "ingested",
        "document": file_path.name,
        "doc_type": parsed.doc_type,
        "chunks_created": len(chunks),
        "ingested_at": ingested_at,
    }


def _store_in_chroma(chunks: List[Chunk]):
    settings = get_settings()
    client = chromadb.PersistentClient(
        path=settings.chroma_persist_dir,
        settings=ChromaSettings(anonymized_telemetry=False),
    )
    collection = client.get_or_create_collection(
        name="risk_documents",
        metadata={"hnsw:space": "cosine"},
    )

    ids = []
    documents = []
    embeddings = []
    metadatas = []
    for chunk in chunks:
        ids.append(chunk.chunk_id)
        documents.append(chunk.content)
        embeddings.append(chunk.embedding)
        metadatas.append(chunk.to_metadata())

    collection.add(ids=ids, documents=documents, embeddings=embeddings, metadatas=metadatas)


def get_ingestion_status(chunk_id: str) -> dict:
    settings = get_settings()
    client = chromadb.PersistentClient(
        path=settings.chroma_persist_dir,
        settings=ChromaSettings(anonymized_telemetry=False),
    )
    collection = client.get_collection("risk_documents")
    result = collection.get(ids=[chunk_id])
    if result and result["ids"]:
        return {"chunk_id": chunk_id, "status": "found", "metadata": result["metadatas"][0]}
    return {"chunk_id": chunk_id, "status": "not_found"}


def _compute_checksum(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()
