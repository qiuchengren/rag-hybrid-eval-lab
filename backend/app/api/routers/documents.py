from __future__ import annotations

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.models.schemas import DocumentUploadResponse
from app.services.ingestion.document_ingestion import ingest_document
from app.services.providers.provider_hub import provider_hub

router = APIRouter()


@router.post('/upload', response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...)) -> DocumentUploadResponse:
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail='Uploaded file is empty.')

    text = raw.decode('utf-8', errors='ignore')
    chunks = [text[:1000]]
    vectors = await provider_hub.embed(chunks)
    doc_id = await ingest_document(file.filename, text, vectors)
    return DocumentUploadResponse(document_id=doc_id, status='indexed')
