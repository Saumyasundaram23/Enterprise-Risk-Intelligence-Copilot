
<p align="center">
  <h1 align="center">Enterprise Risk Intelligence Copilot</h1>
  <p align="center">
    <strong>RAG + Agentic AI Platform for Risk, Policy & Reporting Automation</strong>
  </p>
  <p align="center">
    <img src="https://img.shields.io/badge/python-3.11+-blue" alt="Python"/>
    <img src="https://img.shields.io/badge/fastapi-0.115+-009688" alt="FastAPI"/>
    <img src="https://img.shields.io/badge/chromadb-0.5+-green" alt="ChromaDB"/>
    <img src="https://img.shields.io/badge/license-MIT-lightgrey" alt="License"/>
    <img src="https://img.shields.io/badge/tests-24%2F24%20passing-success" alt="Tests"/>
  </p>
</p>

---

## Overview

A production-styled **Retrieval-Augmented Generation (RAG) + Agentic AI** system that answers questions over internal risk, policy, and control documents, generates safe SQL against a risk database, compares reports across time periods, and produces executive-ready summaries — every answer grounded in a cited source, or refused if evidence is insufficient.

**Core design principle:** *No source &rarr; no answer.* Every generative step is grounded, logged, and evaluated.

## Architecture

```
┌───────────────┬───────────────┬───────────────┬─────────────────────┐
│ M1  Ingestion  │ M2  Retrieval │ M3  Generation│ M4  Agent & Tools   │
│ Parse→Chunk→   │ Vector DB +   │ LLM answer +  │ Tool router, SQL    │
│ Embed→Store    │ Reranker      │ citation      │ tool, compare tool  │
├───────────────┼───────────────┼───────────────┼─────────────────────┤
│ M5  Guardrails & Governance    │ M6  Platform (API, UI, Eval, Ops)   │
│ Schema validation, SQL safety, │ FastAPI, Streamlit, RAGAS eval,     │
│ PII checks, refusal logic      │ Prometheus, Docker/K8s, CI/CD       │
└───────────────┴───────────────┴───────────────┴─────────────────────┘
```

### Module Map

| Module | Responsibility | Key Components |
|--------|---------------|----------------|
| **M1 — Ingestion** | Parse raw documents (PDF/XLSX/CSV/MD) into searchable, metadata-tagged chunks | `parser.py`, `chunker.py`, `embedder.py`, `loader.py` |
| **M2 — Retrieval** | Given a query, return the most relevant, ranked chunks via hybrid search + reranking | `retriever.py`, `reranker.py`, `hybrid_search.py` |
| **M3 — Generation** | Turn retrieved chunks + query into a grounded, cited answer | `generator.py`, `prompt_templates.py`, `citation_builder.py` |
| **M4 — Agent & Tools** | Intent router that chooses between RAG, SQL, compare, and report-generation tools | `risk_agent.py`, `tools.py`, `router.py` |
| **M5 — Guardrails** | Enforce safety, structure, and refusal rules on every I/O boundary | `sql_validator.py`, `output_schema.py`, `pii_filter.py`, `refusal_policy.py` |
| **M6 — Platform** | Expose everything as a service; measure and observe it | `routes.py`, `streamlit_app.py`, `rag_eval.py`, `tracing.py` |

## Quick Start

### Prerequisites

- Python 3.11+
- [DeepSeek API key](https://platform.deepseek.com/) (or any OpenAI-compatible LLM)

### Setup

```bash
# Clone and enter the project
cd enterprise-risk-ai-copilot

# Create virtual environment
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your DEEPSEEK_API_KEY

# Generate synthetic data (9 documents: policies, reports, CSVs)
python data/generate_synthetic_data.py

# Start the API server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API is now running at **http://localhost:8000** with interactive docs at **http://localhost:8000/docs**.

### Streamlit Frontend

```bash
streamlit run frontend/streamlit_app.py
```

Opens at **http://localhost:8501** with four tabs: RAG Query, SQL Generation, Report Compare, and Evaluation Dashboard.

## API Reference

| Method | Route | Purpose |
|--------|-------|---------|
| `GET` | `/v1/health` | Liveness/readiness probe |
| `GET` | `/v1/metrics` | Prometheus metrics endpoint |
| `POST` | `/v1/query` | Ask a RAG question with optional metadata filters |
| `POST` | `/v1/agent` | Full agentic run with automatic tool routing |
| `POST` | `/v1/sql` | Natural language → validated, read-only SQL |
| `POST` | `/v1/compare` | Compare two risk reports side-by-side |
| `POST` | `/v1/documents` | Upload and ingest a new document |

### Example: RAG Query

```bash
curl -X POST http://localhost:8000/v1/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What are the top technology risks in Q2 2026?",
    "filters": {"quarter": "2026-Q2", "business_unit": "Technology"},
    "top_k": 5
  }'
```

**Response:**
```json
{
  "question": "What are the top technology risks in Q2 2026?",
  "answer": "The top technology risks are API gateway vulnerability, excessive privileged access, and end-of-life database server...",
  "confidence": 0.86,
  "sources": [
    { "document": "etra_q2_2026.md", "page": 0, "section": "Technology Risk Summary", "score": 0.0 }
  ],
  "risk_categories": ["Application Security", "Access Management", "Technology Risk"],
  "recommended_action": "Immediately patch API gateway vulnerability and continue Oracle migration.",
  "latency_ms": 842,
  "cost_usd": 0.0031
}
```

### Example: Safe SQL Generation

```bash
curl -X POST http://localhost:8000/v1/sql \
  -H "Content-Type: application/json" \
  -d '{"question": "Show high-risk vendors with overdue controls"}'
```

**Response:**
```json
{
  "generated_sql": "SELECT vendor_name, risk_rating, overdue_days FROM vendor_sla_exceptions WHERE risk_rating = 'High' AND overdue_days > 0 LIMIT 500;",
  "validated": true,
  "row_count": 14,
  "summary": "14 high-risk vendors currently have overdue control remediation..."
}
```

## Synthetic Data

The project ships with **9 synthetic documents** (no real confidential data):

| File | Type | Purpose |
|------|------|---------|
| `technology_risk_policy.md` | Policy | Technology risk management framework |
| `vendor_risk_policy.md` | Policy | Vendor SLA and third-party risk |
| `access_control_policy.md` | Policy | Access management and RBAC |
| `incident_management_policy.md` | Policy | Incident response lifecycle |
| `etra_q1_2026.md` | Report | Q1 2026 risk assessment results |
| `etra_q2_2026.md` | Report | Q2 2026 risk assessment results |
| `risk_register.csv` | Structured | 13 risk entries with full metadata |
| `control_testing_results.csv` | Structured | 12 control test results |
| `vendor_sla_exceptions.csv` | Structured | 10 vendor SLA breach records |

Generate with:
```bash
python data/generate_synthetic_data.py
```

## Guardrails & Safety

| Risk | Control | Enforcement |
|------|---------|-------------|
| Hallucinated answer | "No source → no answer" refusal | M3 + M5 |
| Malicious SQL | AST keyword blocklist + read-only enforcement | M5 SQL Validator |
| PII leakage | SSN/CCN/email/phone redaction | M5 PII Filter |
| Unparseable LLM output | Pydantic schema validation + repair retry | M5 Output Schema |
| Low-confidence answer | Threshold gating with user-facing warning | M3 + Refusal Policy |

## Evaluation

Run the built-in evaluation harness against 6 test questions covering factual lookup, SQL generation, report comparison, out-of-scope detection, and executive summarization:

```bash
python -c "
from app.evaluation.rag_eval import run_evaluation
report = run_evaluation()
print(f'Faithfulness: {report.aggregate[\"avg_faithfulness\"]:.2f}')
print(f'Pass Rate: {report.aggregate[\"pass_rate\"]:.1%}')
"
```

For full RAGAS-based evaluation (`pip install ragas`), use the evaluation harness with your LLM provider.

## Running Tests

```bash
pytest tests/ -v
```

Current: **24/24 passing** — covering health endpoints, document parsing, chunker, SQL validation (injection blocking), refusal policy, and intent router.

## Deployment

### Docker

```bash
docker build -f docker/Dockerfile -t risk-copilot:latest .
docker run -p 8000:8000 --env-file .env risk-copilot:latest
```

### Kubernetes

```bash
kubectl apply -f kubernetes/service.yaml
kubectl apply -f kubernetes/deployment.yaml
kubectl create secret generic risk-copilot-secrets \
  --from-literal=DEEPSEEK_API_KEY=your-key
```

### CI/CD

The GitHub Actions pipeline (`.github/workflows/ci_cd.yml`) runs linting, tests, RAG evaluation gating, and Docker builds on PRs to `main`.

## Configuration

All settings via environment variables or `.env` file:

| Variable | Default | Description |
|----------|---------|-------------|
| `DEEPSEEK_API_KEY` | — | DeepSeek API key (required for LLM) |
| `DEEPSEEK_BASE_URL` | `https://api.deepseek.com` | API base URL |
| `DEEPSEEK_MODEL` | `deepseek-chat` | Model name |
| `EMBEDDING_MODEL` | `sentence-transformers/all-MiniLM-L6-v2` | Local embedding model |
| `CHROMA_PERSIST_DIR` | `./data/chroma_db` | ChromaDB storage path |
| `CHUNK_SIZE` | `512` | Tokens per chunk |
| `CHUNK_OVERLAP` | `64` | Overlap between chunks |
| `RETRIEVAL_TOP_K` | `25` | Chunks retrieved before reranking |
| `CONFIDENCE_THRESHOLD` | `0.6` | Minimum confidence to accept answer |
| `SQL_ROW_LIMIT` | `500` | Max rows per SQL query |

## Project Structure

```
enterprise-risk-ai-copilot/
├── app/
│   ├── api/routes.py           # FastAPI endpoints
│   ├── agents/                 # M4 — LangGraph-compatible agent + tools
│   ├── rag/                    # M1-M3 — Ingestion, retrieval, generation
│   ├── guardrails/             # M5 — Validators, schemas, refusal
│   ├── evaluation/rag_eval.py  # RAG evaluation harness
│   ├── monitoring/tracing.py   # Prometheus metrics + logging
│   ├── config.py               # pydantic-settings configuration
│   └── main.py                 # FastAPI application entrypoint
├── data/
│   ├── sample_policies/        # 4 synthetic policy documents
│   ├── sample_risk_reports/    # 2 ETRA quarterly reports
│   ├── sample_structured/      # CSV risk register + control data
│   └── generate_synthetic_data.py
├── frontend/streamlit_app.py   # Streamlit UI
├── tests/test_core.py          # 24 unit/integration tests
├── docker/Dockerfile
├── kubernetes/
├── .github/workflows/ci_cd.yml
├── requirements.txt
└── .env.example
```

## Roadmap

| Phase | Description | Status |
|-------|-------------|--------|
| P0 | Setup & Synthetic Data | Complete |
| P1 | Ingestion Pipeline | Complete |
| P2 | Retrieval + Generation | Complete |
| P3 | Citations + Guardrails v1 | Complete |
| P4 | Agent + Tool Router | Complete |
| P5 | SQL Tool + Safety Layer | Complete |
| P6 | Evaluation Framework | Complete |
| P7 | Deploy + Observability | Complete |

## License

MIT

# Enterprise-Risk-Intelligence-Copilot
