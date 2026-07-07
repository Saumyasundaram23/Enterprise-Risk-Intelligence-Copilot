from typing import List
from app.rag.chunker import Chunk
from app.rag.generator import GeneratedAnswer


def build_citations(answer: GeneratedAnswer, chunks: List[Chunk]) -> List[dict]:
    citations = []
    for source in answer.sources:
        doc = source.get("document", "")
        page = source.get("page", 0)
        section = source.get("section", "")

        enriched = {
            "document": doc,
            "page": page,
            "section": section,
            "score": source.get("score", 0.0),
            "excerpt": "",
        }

        for chunk in chunks:
            if chunk.document == doc and chunk.section == section:
                enriched["excerpt"] = chunk.content[:200] + "..."
                enriched["chunk_id"] = chunk.chunk_id
                break

        citations.append(enriched)

    return citations
