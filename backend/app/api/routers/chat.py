from __future__ import annotations

import json

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.models.schemas import ChatRequest
from app.services.rag.pipeline import answer_with_rag

router = APIRouter()


@router.post('/')
async def chat(payload: ChatRequest):
    result = await answer_with_rag(payload.query, enable_rag=payload.enable_rag)

    async def event_stream():
        yield f"data: {json.dumps({'type': 'message_start'})}\n\n"
        yield f"data: {json.dumps({'type': 'answer', 'content': result['answer']})}\n\n"
        yield f"data: {json.dumps({'type': 'sources', 'content': result['sources']})}\n\n"
        yield f"data: {json.dumps({'type': 'quality', 'content': {'confidence': result['confidence'], 'grounding_warnings': result['grounding_warnings'], 'decision': result['decision']}})}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_stream(), media_type='text/event-stream')
