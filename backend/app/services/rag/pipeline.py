from __future__ import annotations

from app.models.schemas import RetrievalResponse
from app.services.providers.provider_hub import provider_hub
from app.services.rag.retriever import adaptive_retriever


def evaluate_grounding(answer: str, evidence: str) -> tuple[float, list[str]]:
    answer_tokens = set(answer.lower().split())
    evidence_tokens = set(evidence.lower().split())
    if not answer_tokens:
        return 0.0, ['Empty answer generated.']
    overlap = len(answer_tokens & evidence_tokens) / max(1, len(answer_tokens))
    warnings: list[str] = []
    if overlap < 0.3:
        warnings.append('Low grounding overlap between answer and evidence.')
    if len(evidence.strip()) < 30:
        warnings.append('Insufficient evidence length.')
    confidence = min(0.99, max(0.1, overlap + 0.2))
    return confidence, warnings


async def run_retrieval(query: str, top_k: int = 5) -> RetrievalResponse:
    vec = (await provider_hub.embed([query]))[0]
    docs, decision = adaptive_retriever.retrieve(query, vec, top_k=top_k)
    return RetrievalResponse(documents=docs, decision=decision)


async def answer_with_rag(query: str, enable_rag: bool = True) -> dict:
    retrieval = await run_retrieval(query, top_k=5) if enable_rag else RetrievalResponse(documents=[], decision={})
    evidence = '\n\n'.join(doc.text for doc in retrieval.documents)
    answer = await provider_hub.complete(query, evidence)
    confidence, warnings = evaluate_grounding(answer, evidence)
    return {
        'answer': answer,
        'sources': [doc.model_dump() for doc in retrieval.documents],
        'decision': retrieval.decision,
        'confidence': confidence,
        'grounding_warnings': warnings,
    }
