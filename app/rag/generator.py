import json
import re
import uuid
from typing import List, Optional
from dataclasses import dataclass, field

from app.config import get_settings
from app.rag.chunker import Chunk
from app.rag.prompt_templates import RISK_ANALYST_SYSTEM


@dataclass
class GeneratedAnswer:
    question: str
    answer: Optional[str] = None
    confidence: float = 0.0
    sources: List[dict] = field(default_factory=list)
    risk_categories: List[str] = field(default_factory=list)
    recommended_action: Optional[str] = None
    cost_usd: float = 0.0
    refused: bool = False
    reason: Optional[str] = None


def generate(question: str, chunks: List[Chunk], llm_client=None) -> GeneratedAnswer:
    if not chunks:
        return GeneratedAnswer(
            question=question,
            answer=None,
            confidence=0.0,
            refused=True,
            reason="No relevant documents found in the knowledge base.",
        )

    context = _format_context(chunks)
    prompt = RISK_ANALYST_SYSTEM.format(context=context, question=question)

    if llm_client is not None:
        return _llm_generate(llm_client, prompt, question, chunks)

    return _local_generate(question, chunks)


def _format_context(chunks: List[Chunk]) -> str:
    parts = []
    for i, chunk in enumerate(chunks):
        source_info = f"Section: {chunk.section or 'N/A'}, "
        source_info += f"Document: {chunk.document}, "
        source_info += f"Page: {chunk.page or 'N/A'}"
        parts.append(f"[Chunk {i}] {source_info}\n{chunk.content}")
    return "\n\n---\n\n".join(parts)


def _local_generate(question: str, chunks: List[Chunk]) -> GeneratedAnswer:
    keywords = set(question.lower().split())
    best_chunks = []
    for chunk in chunks:
        chunk_words = set(chunk.content.lower().split())
        overlap = len(keywords & chunk_words)
        if overlap > 0:
            best_chunks.append(chunk)

    if not best_chunks:
        return GeneratedAnswer(
            question=question,
            answer=None,
            confidence=0.0,
            refused=True,
            reason="No supporting source found in indexed documents for this question.",
        )

    snippets = []
    sources = []
    categories = set()

    for chunk in best_chunks[:3]:
        snippet = chunk.content[:300].strip()
        if snippet:
            snippets.append(snippet)
        sources.append({
            "document": chunk.document,
            "page": chunk.page or 0,
            "section": chunk.section or "",
            "score": 0.0,
        })
        cat = _classify_category(chunk.content)
        if cat:
            categories.add(cat)

    answer = "Based on the indexed documents:\n\n"
    for i, s in enumerate(snippets):
        answer += f"[Source {i+1}] {s}\n\n"

    return GeneratedAnswer(
        question=question,
        answer=answer.strip(),
        confidence=min(0.85, 0.5 + 0.1 * len(best_chunks)),
        sources=sources,
        risk_categories=list(categories)[:5],
        recommended_action="Review the cited sources for detailed guidance.",
        cost_usd=0.0,
    )


def _llm_generate(client, prompt: str, question: str, chunks: List[Chunk]) -> GeneratedAnswer:
    settings = get_settings()
    try:
        response = client.chat.completions.create(
            model=settings.deepseek_model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=settings.max_query_tokens,
            temperature=0.1,
        )
        content = response.choices[0].message.content
        parsed = _parse_llm_json(content)
        return GeneratedAnswer(
            question=question,
            answer=parsed.get("answer"),
            confidence=parsed.get("confidence", 0.0),
            sources=parsed.get("sources", []),
            risk_categories=parsed.get("risk_categories", []),
            recommended_action=parsed.get("recommended_action"),
            cost_usd=_estimate_cost(response.usage),
        )
    except Exception as e:
        return GeneratedAnswer(
            question=question,
            answer=None,
            confidence=0.0,
            refused=True,
            reason=f"Generation failed: {str(e)}",
        )


def _parse_llm_json(content: str) -> dict:
    content = content.strip()
    if content.startswith("```"):
        content = re.sub(r"^```\w*\n?", "", content)
        content = re.sub(r"\n?```$", "", content)
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {"answer": content, "confidence": 0.5, "sources": [], "risk_categories": []}


def _estimate_cost(usage) -> float:
    if usage is None:
        return 0.0
    return (usage.prompt_tokens * 0.0000014 + usage.completion_tokens * 0.0000028)


def _classify_category(text: str) -> Optional[str]:
    lower = text.lower()
    if any(kw in lower for kw in ["vendor", "third-party", "sla", "outsource"]):
        return "Third Party Risk"
    if any(kw in lower for kw in ["access", "authentication", "authorization", "privilege"]):
        return "Access Management"
    if any(kw in lower for kw in ["incident", "breach", "response", "recovery", "disaster"]):
        return "Business Continuity"
    if any(kw in lower for kw in ["technology", "cloud", "infrastructure", "system"]):
        return "Technology Risk"
    if any(kw in lower for kw in ["compliance", "regulatory", "gdpr", "sox"]):
        return "Compliance Risk"
    return None
