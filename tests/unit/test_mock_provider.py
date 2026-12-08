import pytest
from pydantic import ValidationError

from sovereign_ai.routing.providers import (
    ChatMessage,
    ChatRequest,
    MockLLM,
    MockMode,
    ProviderRateLimited,
    ProviderUnavailable,
)


def make_request(text: str = "What is the leave policy?", max_tokens: int = 256) -> ChatRequest:
    return ChatRequest(
        model="mock-small",
        messages=[ChatMessage(role="user", content=text)],
        max_tokens=max_tokens,
    )


@pytest.mark.anyio
async def test_complete_is_deterministic():
    provider = MockLLM()
    first = await provider.complete(make_request())
    second = await provider.complete(make_request())
    assert first.content == second.content
    assert first.provider == "mock"


@pytest.mark.anyio
async def test_usage_is_counted_and_marked_estimated():
    response = await MockLLM().complete(make_request())
    assert response.usage.input_tokens > 0
    assert response.usage.output_tokens > 0
    assert response.usage.estimated is True


@pytest.mark.anyio
async def test_max_tokens_truncates():
    response = await MockLLM().complete(make_request("one two three four five six", max_tokens=3))
    assert response.finish_reason == "length"
    assert response.usage.output_tokens == 3


@pytest.mark.anyio
async def test_stream_matches_complete():
    provider = MockLLM()
    chunks = [chunk async for chunk in provider.stream(make_request())]
    assert len(chunks) > 1
    assert "".join(chunks) == (await provider.complete(make_request())).content


@pytest.mark.anyio
async def test_rate_limited_mode_raises_retryable_error():
    with pytest.raises(ProviderRateLimited) as excinfo:
        await MockLLM(MockMode.RATE_LIMITED).complete(make_request())
    assert excinfo.value.retryable is True


@pytest.mark.anyio
async def test_unavailable_mode_fails_streaming_too():
    with pytest.raises(ProviderUnavailable):
        async for _ in MockLLM(MockMode.UNAVAILABLE).stream(make_request()):
            pass


def test_empty_messages_are_rejected():
    with pytest.raises(ValidationError):
        ChatRequest(model="mock-small", messages=[])
