# Architecture

## Components
- `frontend`: Next.js UI for chat and document upload.
- `backend`: FastAPI API layer and RAG orchestration.
- `provider_hub`: Multi-provider adapter for Ollama/OpenAI-compatible endpoints.
- `adaptive_retriever`: Hybrid retrieval router (vector + keyword + graph heuristic).
- `grounding_evaluator`: Confidence and evidence consistency checks.

## Flow
1. Client uploads document through `/api/documents/upload`.
2. Backend chunks text and computes embeddings.
3. Chunk and vectors are stored in the in-memory repository (replaceable with Mongo/Qdrant).
4. Chat request triggers adaptive retrieval.
5. Retrieved evidence is passed to provider hub for answer generation.
6. API returns SSE stream with answer, sources, confidence, and warnings.

## Deployment
- `docker-compose.yml` brings up backend, frontend, and optional data services.
- Runtime settings can switch model providers without restart.
