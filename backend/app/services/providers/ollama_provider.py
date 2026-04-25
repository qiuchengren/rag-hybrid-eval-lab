from __future__ import annotations

import httpx

from app.core.settings import settings
from app.services.providers.provider_utils import deterministic_vector, run_with_retries


class OllamaProvider:
    async def complete(self, prompt: str, context: str) -> str:
        async def _call():
            payload = {
                'model': settings.llm_model,
                'prompt': f'{prompt}\n\nContext:\n{context}',
                'stream': False,
            }
            async with httpx.AsyncClient(timeout=settings.request_timeout_seconds) as client:
                resp = await client.post(f'{settings.ollama_base_url}/api/generate', json=payload)
                resp.raise_for_status()
                return resp.json().get('response', '')

        try:
            return await run_with_retries(_call, settings.provider_max_retries)
        except Exception:
            return f'[ollama-fallback] {prompt}\n\nContext:\n{context[:600]}'

    async def embed(self, texts: list[str]) -> list[list[float]]:
        async def _embed_one(text: str) -> list[float]:
            payload = {'model': settings.embedding_model, 'prompt': text}
            async with httpx.AsyncClient(timeout=settings.request_timeout_seconds) as client:
                resp = await client.post(f'{settings.ollama_base_url}/api/embeddings', json=payload)
                resp.raise_for_status()
                vector = resp.json().get('embedding')
                if isinstance(vector, list) and vector:
                    return [float(x) for x in vector[:3]]
                return deterministic_vector(text)

        vectors: list[list[float]] = []
        for text in texts:
            try:
                vectors.append(await run_with_retries(lambda: _embed_one(text), settings.provider_max_retries))
            except Exception:
                vectors.append(deterministic_vector(text))
        return vectors
