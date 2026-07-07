from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
import time

from app.guardrails.output_schema import AnswerResponse, validate_answer
from app.guardrails.refusal_policy import check_confidence

router = APIRouter()


class QueryRequest(BaseModel):
    question: str
    filters: Optional[dict] = None
    top_k: int = Field(default=5, ge=1, le=50)


class AgentRequest(BaseModel):
    question: str


class SQLRequest(BaseModel):
    question: str


class CompareRequest(BaseModel):
    document_a: str
    document_b: str


class DocumentUploadResponse(BaseModel):
    document_id: str
    status: str
    chunks_created: int
    ingestion_time_ms: float


@router.get("/health")
def health():
    from app.config import get_settings
    settings = get_settings()
    return {
        "status": "healthy",
        "service": "enterprise-risk-copilot",
        "version": "1.0.0",
    }


@router.get("/metrics")
def metrics():
    from prometheus_client import generate_latest, REGISTRY
    from fastapi.responses import Response
    return Response(content=generate_latest(REGISTRY), media_type="text/plain")


@router.post("/query", response_model=AnswerResponse)
def query_endpoint(request: QueryRequest):
    from app.rag.retriever import retrieve
    from app.rag.generator import generate

    start = time.perf_counter()
    try:
        chunks = retrieve(request.question, request.top_k, request.filters)
        answer = generate(request.question, chunks)
        validated = validate_answer(answer)
        refusal = check_confidence(validated)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    latency_ms = round((time.perf_counter() - start) * 1000, 2)
    if refusal.refused:
        return AnswerResponse(
            question=request.question,
            answer=None,
            confidence=0.0,
            sources=[],
            risk_categories=[],
            recommended_action=None,
            latency_ms=latency_ms,
            cost_usd=0.0,
            refused=True,
            reason=refusal.reason,
        )
    validated.latency_ms = latency_ms
    return validated


@router.post("/agent")
def agent_endpoint(request: AgentRequest):
    from app.agents.router import route_query
    result = route_query(request.question)
    return result


@router.post("/sql")
def sql_endpoint(request: SQLRequest):
    from app.agents.tools import sql_tool
    from app.guardrails.sql_validator import validate_sql
    result = sql_tool(request.question)
    validated = validate_sql(result.get("generated_sql", ""))
    if not validated["valid"]:
        raise HTTPException(status_code=422, detail=validated["reason"])
    return result


@router.post("/compare")
def compare_endpoint(request: CompareRequest):
    from app.agents.tools import compare_tool
    result = compare_tool(request.document_a, request.document_b)
    return result


@router.post("/documents", response_model=DocumentUploadResponse)
def upload_document():
    raise HTTPException(status_code=501, detail="Document upload not yet implemented. Use ingestion pipeline.")
