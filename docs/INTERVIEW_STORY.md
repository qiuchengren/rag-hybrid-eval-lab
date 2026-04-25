# Interview Story (STAR)

## Situation
A mature open-source RAG project existed, but the initial local rebuild was only a functional demo and lacked production-grade evidence for hiring interviews.

## Task
Turn the project into a resume-ready system by preserving feature parity and adding measurable engineering improvements: reliability, observability, hybrid retrieval quality, and benchmark artifacts.

## Actions
- Rebuilt fullstack architecture under `2026/rag/` with FastAPI + Next.js.
- Implemented provider abstraction with Ollama/OpenAI-compatible endpoints, plus timeout/retry/fallback controls.
- Added adaptive hybrid retrieval (vector + keyword + graph) with decision explanation and confidence/grounding outputs.
- Added external storage mode with MongoDB + Qdrant + Neo4j support and memory fallback.
- Added request metrics endpoint (`/health/metrics`) and request logging middleware.
- Added evaluation scripts and benchmark datasets:
  - `scripts/eval_rag.py`
  - `scripts/benchmark_eval.py`
  - `scripts/compare_before_after.py`
- Added CI test workflow template and integration/unit tests.

## Result
- End-to-end RAG workflow is reproducible and demonstrable.
- Retrieval design is explainable and includes graph signal integration.
- Project now has quantifiable outputs for interviews (`eval/*.md`, `eval/*.json`) instead of only screenshots.
- Current automated tests pass (`pytest -q`).

## Trade-offs and Next Steps
- Current embedding dimensionality is intentionally lightweight for local iteration; production should use full vectors and schema migrations.
- Future improvements: async DB clients, richer benchmark labels, and load-test dashboards (P95/P99 + cost metrics).
