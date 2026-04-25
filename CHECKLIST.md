# Delivery Checklist

## Core Parity
- [x] Chat API with SSE response at `/api/chat/`
- [x] Document upload + indexing at `/api/documents/upload`
- [x] Retrieval API + analysis endpoint at `/api/retrieval` and `/api/retrieval/analyze`
- [x] Runtime settings endpoint at `/api/settings/runtime`
- [x] Health endpoints at `/health/` and `/health/readiness`

## Enhancements
- [x] Multi-provider abstraction (Ollama + OpenAI compatible)
- [x] Adaptive retrieval router with decision explanation
- [x] Confidence score + grounding warnings in chat response
- [x] Provider timeout/retry with deterministic fallback path
- [x] Request-level metrics endpoint at `/health/metrics`
- [x] Qdrant-backed vector search path in external storage mode
- [x] Neo4j relation persistence and graph-aware retrieval scoring

## Engineering
- [x] Fullstack project structure in `2026/rag/`
- [x] Docker compose and per-service Dockerfiles
- [x] Integration tests for upload/retrieve/chat/settings
- [x] Architecture and setup documentation
- [x] Lightweight eval script (`scripts/eval_rag.py`)
- [x] CI workflow template for backend tests (`.github/workflows/backend-tests.yml`)
- [x] Benchmark dataset and report generator (`eval/benchmark_questions.json`, `scripts/benchmark_eval.py`)
- [x] Memory vs external comparison report generator (`scripts/compare_before_after.py`)

## Suggested KPI targets (to validate in real infra)
- P95 API latency for retrieval < 800ms on cached embeddings
- > 90% request success rate under 100 concurrent chat requests
- < 5% low-confidence answers for curated benchmark set
