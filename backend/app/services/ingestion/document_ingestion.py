from __future__ import annotations

import re
from uuid import uuid4

from app.db.repositories.storage_gateway import storage_gateway
from app.models.entities import StoredDocument


def split_chunks(content: str, size: int = 500, overlap: int = 80) -> list[str]:
    normalized = re.sub(r'\s+', ' ', content).strip()
    if not normalized:
        return []
    chunks: list[str] = []
    start = 0
    while start < len(normalized):
        end = min(len(normalized), start + size)
        chunks.append(normalized[start:end])
        if end == len(normalized):
            break
        start = max(0, end - overlap)
    return chunks


async def ingest_document(filename: str, content: str, vectors: list[list[float]]) -> str:
    chunks = split_chunks(content)
    doc_id = str(uuid4())
    doc = StoredDocument(id=doc_id, filename=filename, content=content, chunks=chunks)
    storage_gateway.save_document(doc, vectors[0] if vectors else None)
    storage_gateway.save_relations(doc_id, extract_relations(content))
    return doc_id


def extract_relations(content: str) -> list[tuple[str, str]]:
    relations: list[tuple[str, str]] = []
    normalized = re.sub(r'\s+', ' ', content).strip()
    arrow_matches = re.findall(r'([A-Za-z][A-Za-z0-9_-]{1,32})\s*->\s*([A-Za-z][A-Za-z0-9_-]{1,32})', normalized)
    relations.extend((left.lower(), right.lower()) for left, right in arrow_matches)

    simple = re.findall(
        r'([A-Za-z][A-Za-z0-9_-]{1,32})\s+(?:relates to|depends on|affects|connects to)\s+([A-Za-z][A-Za-z0-9_-]{1,32})',
        normalized,
        flags=re.IGNORECASE,
    )
    relations.extend((left.lower(), right.lower()) for left, right in simple)

    unique: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for pair in relations:
        if pair not in seen:
            seen.add(pair)
            unique.append(pair)
    return unique[:50]
