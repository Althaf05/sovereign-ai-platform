import time
import uuid
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from sovereign_ai.routing.providers import ChatMessage, ChatRequest, ChatResponse


class ChatCompletionRequest(BaseModel):
    """OpenAI-style request. Unknown fields (temperature, etc.) are accepted and ignored."""

    model_config = ConfigDict(extra="ignore")

    model: str
    messages: list[ChatMessage] = Field(min_length=1)
    max_tokens: int | None = Field(default=None, ge=1, le=4096)
    stream: bool = False

    def to_provider_request(self) -> ChatRequest:
        return ChatRequest(
            model=self.model,
            messages=self.messages,
            max_tokens=self.max_tokens or 256,
        )


class ResponseMessage(BaseModel):
    role: Literal["assistant"] = "assistant"
    content: str


class Choice(BaseModel):
    index: int = 0
    message: ResponseMessage
    finish_reason: str


class CompletionUsage(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class ChatCompletion(BaseModel):
    id: str
    object: Literal["chat.completion"] = "chat.completion"
    created: int
    model: str
    choices: list[Choice]
    usage: CompletionUsage


def new_completion_id() -> str:
    return f"chatcmpl-{uuid.uuid4().hex}"


def build_completion(response: ChatResponse) -> ChatCompletion:
    usage = response.usage
    return ChatCompletion(
        id=new_completion_id(),
        created=int(time.time()),
        model=response.model,
        choices=[
            Choice(
                message=ResponseMessage(content=response.content),
                finish_reason=response.finish_reason,
            )
        ],
        usage=CompletionUsage(
            prompt_tokens=usage.input_tokens,
            completion_tokens=usage.output_tokens,
            total_tokens=usage.input_tokens + usage.output_tokens,
        ),
    )
