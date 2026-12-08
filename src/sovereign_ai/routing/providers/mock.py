import asyncio
from collections.abc import AsyncIterator
from enum import StrEnum

from sovereign_ai.routing.providers.base import (
    ChatRequest,
    ChatResponse,
    Provider,
    ProviderRateLimited,
    ProviderTimeout,
    ProviderUnavailable,
    Usage,
)


class MockMode(StrEnum):
    OK = "ok"
    RATE_LIMITED = "rate_limited"
    UNAVAILABLE = "unavailable"
    TIMEOUT = "timeout"


def _count_tokens(text: str) -> int:
    """Rough estimate: one token per whitespace-separated word. Not a real tokenizer."""
    return len(text.split())


class MockLLM(Provider):
    """Deterministic fake provider with simulated failures. No model, no network."""

    name = "mock"
    provider_type = "mock"

    def __init__(self, mode: MockMode = MockMode.OK, delay_seconds: float = 0.0) -> None:
        self.mode = mode
        self.delay_seconds = delay_seconds

    async def _prepare(self) -> None:
        if self.delay_seconds:
            await asyncio.sleep(self.delay_seconds)
        if self.mode is MockMode.RATE_LIMITED:
            raise ProviderRateLimited("mock provider: 429 rate limited")
        if self.mode is MockMode.UNAVAILABLE:
            raise ProviderUnavailable("mock provider: 503 unavailable")
        if self.mode is MockMode.TIMEOUT:
            raise ProviderTimeout("mock provider: timed out")

    @staticmethod
    def _answer(request: ChatRequest) -> tuple[str, bool]:
        user_texts = [m.content for m in request.messages if m.role == "user"]
        question = user_texts[-1] if user_texts else ""
        words = f"Mock answer ({request.model}): {question}".split()
        truncated = len(words) > request.max_tokens
        return " ".join(words[: request.max_tokens]), truncated

    async def complete(self, request: ChatRequest) -> ChatResponse:
        await self._prepare()
        content, truncated = self._answer(request)
        input_tokens = sum(_count_tokens(m.content) for m in request.messages)
        return ChatResponse(
            model=request.model,
            provider=self.name,
            content=content,
            usage=Usage(input_tokens=input_tokens, output_tokens=_count_tokens(content)),
            finish_reason="length" if truncated else "stop",
        )

    async def stream(self, request: ChatRequest) -> AsyncIterator[str]:
        await self._prepare()
        content, _ = self._answer(request)
        for index, word in enumerate(content.split()):
            yield word if index == 0 else f" {word}"
