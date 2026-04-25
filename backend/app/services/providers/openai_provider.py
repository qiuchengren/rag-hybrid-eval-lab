from __future__ import annotations

import httpx

from app.core.settings import settings
from app.services.providers.provider_utils import deterministic_vector, run_with_retries


class OpenAIProvider:
    async def complete(self, prompt: str, context: str) -> str:
        async def _call():
            payload = {
                'model': settings.openai_chat_model,
                'messages': [
                    {'role': 'system', 'content': 'You are a grounded RAG assistant.'},
                    {'role': 'user', 'content': f'{prompt}\n\nContext:\n{context}'},
                ],
                'temperature': 0.2,
            }
            headers = {'Authorization': f'Bearer {settings.openai_api_key}'} if settings.openai_api_key else {}
            async with httpx.AsyncClient(timeout=settings.request_timeout_seconds) as client:
                resp = await client.post(f'{settings.openai_base_url}/chat/completions', json=payload, headers=headers)
                resp.raise_for_status()
                data = resp.json()
                return data['choices'][0]['message']['content']

        try:
            return await run_with_retries(_call, settings.provider_max_retries)
        except Exception:
            return f'[openai-fallback] {prompt}\n\nContext:\n{context[:600]}'

    async def embed(self, texts: list[str]) -> list[list[float]]:
        async def _embed_one(text: str) -> list[float]:
            payload = {'model': settings.openai_embedding_model, 'input': text}
            headers = {'Authorization': f'Bearer {settings.openai_api_key}'} if settings.openai_api_key else {}
            async with httpx.AsyncClient(timeout=settings.request_timeout_seconds) as client:
                resp = await client.post(f'{settings.openai_base_url}/embeddings', json=payload, headers=headers)
                resp.raise_for_status()
                emb = resp.json().get('data', [{}])[0].get('embedding', [])
                if isinstance(emb, list) and emb:
                    return [float(x) for x in emb[:3]]
                return deterministic_vector(text)

        vectors: list[list[float]] = []
        for text in texts:
            try:
                vectors.append(await run_with_retries(lambda: _embed_one(text), settings.provider_max_retries))
            except Exception:
                vectors.append(deterministic_vector(text))
        return vectors
