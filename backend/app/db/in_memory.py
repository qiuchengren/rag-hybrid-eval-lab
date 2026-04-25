from __future__ import annotations

from app.models.entities import StoredDocument


class InMemoryStore:
    def __init__(self) -> None:
        self.documents: dict[str, StoredDocument] = {}
        self.vectors: dict[str, list[float]] = {}
        self.relations: dict[str, list[tuple[str, str]]] = {}


store = InMemoryStore()
