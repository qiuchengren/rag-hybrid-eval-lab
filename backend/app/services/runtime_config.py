from __future__ import annotations

from threading import Lock

from app.core.settings import settings


class RuntimeConfig:
    def __init__(self) -> None:
        self._lock = Lock()
        self._state = {
            'llm_provider': settings.llm_provider,
            'llm_model': settings.llm_model,
            'embedding_provider': settings.embedding_provider,
            'embedding_model': settings.embedding_model,
            'provider_max_retries': settings.provider_max_retries,
            'request_timeout_seconds': settings.request_timeout_seconds,
            'storage_backend': settings.storage_backend,
            'qdrant_collection': settings.qdrant_collection,
        }

    def get(self) -> dict:
        with self._lock:
            return dict(self._state)

    def set(self, data: dict) -> None:
        with self._lock:
            self._state.update(data)


runtime_config = RuntimeConfig()
