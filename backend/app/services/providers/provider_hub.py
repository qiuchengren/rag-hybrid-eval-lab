from __future__ import annotations

from app.services.providers.ollama_provider import OllamaProvider
from app.services.providers.openai_provider import OpenAIProvider
from app.services.runtime_config import runtime_config


class ProviderHub:
    def __init__(self) -> None:
        self.ollama = OllamaProvider()
        self.openai = OpenAIProvider()

    def _active(self):
        cfg = runtime_config.get()
        return self.openai if cfg['llm_provider'] == 'openai' else self.ollama

    async def complete(self, prompt: str, context: str) -> str:
        return await self._active().complete(prompt, context)

    async def embed(self, texts: list[str]) -> list[list[float]]:
        return await self._active().embed(texts)


provider_hub = ProviderHub()
