from pydantic import BaseModel, Field
from typing import List, Optional
from app.rag.generator import GeneratedAnswer


class SourceDoc(BaseModel):
    document: str
    page: Optional[int] = 0
    section: Optional[str] = ""
    score: Optional[float] = 0.0


class AnswerResponse(BaseModel):
    question: str
    answer: Optional[str] = None
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    sources: List[SourceDoc] = Field(default_factory=list)
    risk_categories: List[str] = Field(default_factory=list)
    recommended_action: Optional[str] = None
    latency_ms: Optional[float] = None
    cost_usd: float = Field(default=0.0, ge=0.0)
    refused: bool = False
    reason: Optional[str] = None


def validate_answer(answer: GeneratedAnswer) -> AnswerResponse:
    if answer.refused:
        return AnswerResponse(
            question=answer.question,
            answer=None,
            confidence=0.0,
            refused=True,
            reason=answer.reason or "Answer refused: insufficient evidence.",
        )

    return AnswerResponse(
        question=answer.question,
        answer=answer.answer,
        confidence=min(max(answer.confidence, 0.0), 1.0),
        sources=[
            SourceDoc(
                document=s.get("document", ""),
                page=s.get("page", 0),
                section=s.get("section", ""),
                score=s.get("score", 0.0),
            )
            for s in answer.sources
        ],
        risk_categories=answer.risk_categories,
        recommended_action=answer.recommended_action,
        cost_usd=answer.cost_usd,
    )
