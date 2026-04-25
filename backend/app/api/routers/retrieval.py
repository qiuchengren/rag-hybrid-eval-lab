from __future__ import annotations

from fastapi import APIRouter

from app.models.schemas import RetrievalRequest, RetrievalResponse
from app.services.rag.pipeline import run_retrieval

router = APIRouter()


@router.post('/', response_model=RetrievalResponse)
async def retrieve(payload: RetrievalRequest) -> RetrievalResponse:
    return await run_retrieval(payload.query, top_k=payload.top_k)


@router.post('/analyze')
async def analyze(payload: RetrievalRequest) -> dict:
    should_retrieve = len(payload.query.strip()) > 5
    return {'should_retrieve': should_retrieve, 'reason': 'Query length and intent heuristic'}
