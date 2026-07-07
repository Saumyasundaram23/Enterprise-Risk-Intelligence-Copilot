import sys
import os
import json
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.rag.parser import parse_file
from app.rag.chunker import chunk_document
from app.guardrails.sql_validator import validate_sql
from app.guardrails.refusal_policy import check_confidence
from app.guardrails.output_schema import AnswerResponse, validate_answer
from app.rag.generator import GeneratedAnswer
from app.agents.router import _classify_intent


client = TestClient(app)


@pytest.fixture
def sample_policy_content():
    return """# Test Policy\n\n## Section 1\nThis is test content for section one.\n\n## Section 2\nThis is test content for section two with risk information about vendor SLAs and technology controls."""


@pytest.fixture
def sample_md_file(sample_policy_content):
    with tempfile.NamedTemporaryFile(mode="w", suffix="_policy.md", delete=False, encoding="utf-8") as f:
        f.write(sample_policy_content)
        path = f.name
    yield Path(path)
    os.unlink(path)


class TestHealthEndpoint:
    def test_health_returns_200(self):
        resp = client.get("/v1/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "healthy"
        assert data["version"] == "1.0.0"

    def test_root_endpoint(self):
        resp = client.get("/")
        assert resp.status_code == 200
        assert "service" in resp.json()

    def test_metrics_endpoint(self):
        resp = client.get("/v1/metrics")
        assert resp.status_code == 200


class TestParser:
    def test_parse_markdown(self, sample_md_file, sample_policy_content):
        doc = parse_file(sample_md_file)
        assert doc is not None
        assert doc.content == sample_policy_content
        assert doc.doc_type == "policy"

    def test_parse_nonexistent_file(self):
        doc = parse_file(Path("/nonexistent/file.pdf"))
        assert doc is None

    def test_infer_doc_type(self):
        from app.rag.parser import _infer_doc_type
        assert _infer_doc_type("vendor_risk_policy.pdf") == "policy"
        assert _infer_doc_type("etra_q1_2026.pdf") == "risk_report"
        assert _infer_doc_type("risk_register.csv") == "risk_register"
        assert _infer_doc_type("vendor_sla_exceptions.csv") == "vendor_sla"


class TestChunker:
    def test_chunk_policy_document(self, sample_md_file, sample_policy_content):
        from app.rag.parser import _parse_markdown
        doc = _parse_markdown(sample_md_file)
        chunks = chunk_document(doc)
        assert len(chunks) > 0
        for chunk in chunks:
            assert chunk.chunk_id
            assert chunk.content
            assert chunk.doc_type == "policy"

    def test_chunk_metadata(self, sample_md_file):
        from app.rag.parser import _parse_markdown
        doc = _parse_markdown(sample_md_file)
        chunks = chunk_document(doc)
        for chunk in chunks:
            meta = chunk.to_metadata()
            assert "chunk_id" in meta
            assert "document" in meta
            assert "doc_type" in meta


class TestSQLValidator:
    def test_valid_select(self):
        result = validate_sql("SELECT * FROM risk_register WHERE risk_rating = 'High'")
        assert result["valid"]
        assert "LIMIT 500" in result["sanitized_sql"]

    def test_blocked_delete(self):
        result = validate_sql("DELETE FROM risk_register WHERE risk_id = 1")
        assert not result["valid"]

    def test_blocked_drop(self):
        result = validate_sql("DROP TABLE risk_register")
        assert not result["valid"]

    def test_blocked_insert(self):
        result = validate_sql("INSERT INTO risk_register VALUES (1, 'test')")
        assert not result["valid"]

    def test_blocked_update(self):
        result = validate_sql("UPDATE risk_register SET status = 'Closed'")
        assert not result["valid"]

    def test_select_with_limit(self):
        result = validate_sql("SELECT * FROM vendor_sla_exceptions LIMIT 10")
        assert result["valid"]

    def test_generate_safe_sql(self):
        from app.guardrails.sql_validator import generate_safe_sql
        result = generate_safe_sql("Show high-risk vendors with overdue controls")
        assert "SELECT" in result["generated_sql"]
        assert result["validated"]


class TestRefusalPolicy:
    def test_refuse_no_sources(self):
        answer = AnswerResponse(
            question="test",
            answer="some answer",
            confidence=0.9,
            sources=[],
        )
        decision = check_confidence(answer)
        assert decision.refused

    def test_refuse_low_confidence(self):
        answer = AnswerResponse(
            question="test",
            answer="some answer",
            confidence=0.3,
            sources=[{"document": "test.pdf", "section": "s1"}],
        )
        decision = check_confidence(answer)
        assert decision.refused

    def test_accept_high_confidence(self):
        answer = AnswerResponse(
            question="test",
            answer="some answer",
            confidence=0.9,
            sources=[{"document": "test.pdf", "section": "s1", "score": 0.9}],
        )
        decision = check_confidence(answer)
        assert not decision.refused

    def test_refuse_null_answer(self):
        answer = AnswerResponse(
            question="test",
            answer=None,
            confidence=0.9,
            sources=[{"document": "test.pdf"}],
        )
        decision = check_confidence(answer)
        assert decision.refused


class TestRouter:
    def test_classify_rag_query(self):
        assert _classify_intent("What does the Vendor Risk Policy say about SLA breaches?") == "rag"

    def test_classify_sql_query(self):
        assert _classify_intent("Show me all high-risk vendors from the database") == "sql"

    def test_classify_compare_query(self):
        assert _classify_intent("Compare ETRA Q1 vs Q2 2026") == "compare"

    def test_classify_report_query(self):
        assert _classify_intent("Give me an executive summary of risk posture") == "report"

    def test_classify_default_to_rag(self):
        assert _classify_intent("Tell me about the weather") == "rag"
