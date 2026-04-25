from __future__ import annotations

import asyncio


def deterministic_vector(text: str) -> list[float]:
    seed = float((sum(ord(c) for c in text) % 23) + 1)
    return [seed, seed / 2.0, seed / 3.0]


async def run_with_retries(coro_factory, max_retries: int):
    last_error: Exception | None = None
    for attempt in range(max_retries + 1):
        try:
            return await coro_factory()
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            if attempt >= max_retries:
                break
            await asyncio.sleep(0.15 * (attempt + 1))
    if last_error is not None:
        raise last_error
    raise RuntimeError('Unexpected retry flow.')
