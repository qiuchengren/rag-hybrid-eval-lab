# RAG Enhanced (Replica + Innovations)

This project recreates the core capabilities of `advanced-rag-main` and extends it with a modernized fullstack architecture under `2026/rag/`.

## Why this rebuild
- Reproduce the original core RAG flow (document ingestion, retrieval, chat).
- Keep the same ecosystem (FastAPI + Next.js + vector search pattern).
- Upgrade DX and extensibility with provider abstraction and retrieval quality signals.

## Open-source attribution
- Source inspiration: `advanced-rag-main` (for learning and secondary innovation only).
- Keep original project license terms when reusing ideas or interfaces.

## Stack comparison
| Area | Original | This Project |
|---|---|---|
| Backend | FastAPI + Python | FastAPI (latest stable used in requirements) + Python 3.11 |
| LLM | Ollama-centric | Ollama + OpenAI-compatible provider hub |
| Retrieval | Hybrid retrieval | Adaptive hybrid router with decision explanation |
| Response quality | Source snippets | Source snippets + confidence + grounding warnings |
| Frontend | Next.js web | Next.js fullstack UI with chat/docs pages |

## Features
- Chat endpoint with SSE events (`/api/chat/`).
- Document upload/index endpoint (`/api/documents/upload`).
- Retrieval and analyze endpoints (`/api/retrieval`, `/api/retrieval/analyze`).
- Runtime model/provider switch endpoint (`/api/settings/runtime`).
- Innovation #1: Adaptive retrieval router with transparent weighting decision.
- Innovation #2: Grounding-aware confidence and warning signals.
- Observability: request logging middleware + `/health/metrics` error/traffic counters.
- Reliability: provider timeout + retry with graceful fallback behavior.

## Project layout
- `backend/`: API, service layer, provider abstraction.
- `frontend/`: Next.js UI.
- `docs/ARCHITECTURE.md`: architecture and data flow.
- `tests/`: integration tests.
- `CHECKLIST.md`: parity and enhancement checklist.

## Quick start (Docker)
1. Copy `.env.example` to `.env`.
2. Run:
   - `docker compose up --build`
3. Access:
   - Frontend: `http://localhost:3000`
   - Backend: `http://localhost:8000`

## Quick start (Local)
### Backend
1. `cd backend`
2. `python -m venv .venv`
3. Activate venv and install: `pip install -r requirements.txt`
4. `uvicorn app.main:app --reload --port 8000`

### Frontend
1. `cd frontend`
2. `npm install`
3. `npm run dev`

## Configuration
See `.env.example` for:
- Provider switch (`LLM_PROVIDER`, `EMBEDDING_PROVIDER`)
- Ollama/OpenAI-compatible model configuration
- Data service connection placeholders
- Reliability knobs (`REQUEST_TIMEOUT_SECONDS`, `PROVIDER_MAX_RETRIES`)
- Storage mode switch (`STORAGE_BACKEND=memory|external`)

## Testing
From `2026/rag/` root:
- `pytest -q tests/integration/test_api_flow.py`

## Evaluation
- Run lightweight quality/performance probe:
  - `python scripts/eval_rag.py --base-url http://localhost:8000`
- Run benchmark set and generate report:
  - `python scripts/benchmark_eval.py`
  - Output: `eval/benchmark_report.md`
- Run memory vs external comparison report:
  - `python scripts/compare_before_after.py`
  - Outputs: `eval/compare_before_after.json`, `eval/compare_before_after.md`
- Optional: load demo docs quickly before evaluation:
  - `python scripts/load_demo_data.py`
- Frontend dashboard for comparison:
  - Open `/eval` after running the comparison script

## Resume-ready highlights
- Real vector retrieval path with Qdrant in `STORAGE_BACKEND=external` mode.
- Graph relation persistence and graph-aware scoring with Neo4j in external mode.
- Provider reliability controls (timeout + retry + fallback).
- Basic observable metrics for traffic/error rate at `/health/metrics`.
- Quantified benchmark artifacts under `eval/` for interview discussion.
- Interview narrative template in `docs/INTERVIEW_STORY.md`.

## Main API examples
- `GET /health/`
- `POST /api/documents/upload`
- `POST /api/retrieval/`
- `POST /api/chat/`
- `GET/POST /api/settings/runtime`
