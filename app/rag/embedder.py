from typing import List, Optional

from app.config import get_settings
from app.rag.chunker import Chunk


_embedding_model = None
_sentence_transformer_available = None


def _check_availability() -> bool:
    global _sentence_transformer_available
    if _sentence_transformer_available is None:
        try:
            import sentence_transformers
            _sentence_transformer_available = True
        except ImportError:
            _sentence_transformer_available = False
    return _sentence_transformer_available


def _get_model():
    global _embedding_model
    if not _check_availability():
        return None
    if _embedding_model is None:
        from sentence_transformers import SentenceTransformer
        settings = get_settings()
        _embedding_model = SentenceTransformer(settings.embedding_model)
    return _embedding_model


def embed_chunks(chunks: List[Chunk], batch_size: int = 32) -> List[Chunk]:
    model = _get_model()
    if model is None:
        for chunk in chunks:
            chunk.embedding = _fallback_embedding(chunk.content)
            chunk.embedding_model = "fallback-hash"
        return chunks
    texts = [chunk.content for chunk in chunks]
    embeddings = model.encode(texts, batch_size=batch_size, show_progress_bar=False)
    for chunk, embedding in zip(chunks, embeddings):
        chunk.embedding = embedding.tolist()
        chunk.embedding_model = get_settings().embedding_model
    return chunks


def embed_query(query: str) -> List[float]:
    model = _get_model()
    if model is None:
        return _fallback_embedding(query)
    return model.encode([query])[0].tolist()


def _fallback_embedding(text: str, dim: int = None) -> List[float]:
    import hashlib
    if dim is None:
        dim = get_settings().embedding_dim
    text_lower = text.lower()
    h = hashlib.sha256(text_lower.encode()).digest()
    embedding = []
    for i in range(dim):
        byte_idx = i % len(h)
        embedding.append((h[byte_idx] - 127.5) / 127.5)
    norm = (sum(x * x for x in embedding)) ** 0.5
    if norm > 0:
        embedding = [x / norm for x in embedding]
    return embedding
