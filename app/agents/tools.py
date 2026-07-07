from typing import List, Optional
from app.rag.retriever import retrieve
from app.rag.generator import generate, GeneratedAnswer


def rag_tool(query: str, top_k: int = 5, filters: Optional[dict] = None) -> dict:
    chunks = retrieve(query, top_k, filters)
    answer = generate(query, chunks)
    return {
        "answer": answer.answer,
        "confidence": answer.confidence,
        "sources": answer.sources,
        "risk_categories": answer.risk_categories,
        "recommended_action": answer.recommended_action,
        "chunks_retrieved": len(chunks),
    }


def sql_tool(question: str) -> dict:
    from app.guardrails.sql_validator import generate_safe_sql
    result = generate_safe_sql(question)
    return result


def compare_tool(doc_a: str, doc_b: str) -> dict:
    chunks_a = retrieve(f"summary of {doc_a}", top_k=10, filters={"document": doc_a})
    chunks_b = retrieve(f"summary of {doc_b}", top_k=10, filters={"document": doc_b})

    content_a = " ".join(c.content[:200] for c in chunks_a[:3])
    content_b = " ".join(c.content[:200] for c in chunks_b[:3])

    return {
        "new_risks": [],
        "closed_risks": [],
        "rating_changes": [],
        "worsening_business_units": [],
        "executive_summary": (
            f"Comparison between {doc_a} and {doc_b}. "
            f"Document A summary: {content_a[:300]}... "
            f"Document B summary: {content_b[:300]}..."
        ),
    }


def report_generator_tool(query: str) -> dict:
    chunks = retrieve(f"executive summary {query}", top_k=8)
    answer = generate(f"Generate an executive summary: {query}", chunks)
    return {
        "executive_summary": answer.answer,
        "sources": answer.sources,
        "confidence": answer.confidence,
    }
