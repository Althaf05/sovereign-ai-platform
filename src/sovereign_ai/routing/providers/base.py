from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from typing import Literal

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    model: str
    messages: list[ChatMessage] = Field(min_length=1)
    max_tokens: int = Field(default=256, ge=1, le=4096)


class Usage(BaseModel):
    input_tokens: int
    output_tokens: int
    estimated: bool = True


class ChatResponse(BaseModel):
    model: str
    provider: str
    content: str
    usage: Usage
    finish_reason: Literal["stop", "length"] = "stop"


class ProviderError(Exception):
    """Base error. `retryable` tells the resilience layer whether a retry may help."""

    retryable: bool = False


class ProviderRateLimited(ProviderError):
    retryable = True


class ProviderUnavailable(ProviderError):
    retryable = True


class ProviderTimeout(ProviderError):
    retryable = True


class Provider(ABC):
    name: str
    provider_type: Literal["mock", "local", "external"]

    @abstractmethod
    async def complete(self, request: ChatRequest) -> ChatResponse: ...

    @abstractmethod
    def stream(self, request: ChatRequest) -> AsyncIterator[str]: ...
