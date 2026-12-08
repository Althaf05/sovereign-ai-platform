import json
import logging
import time
from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse

from sovereign_ai.gateway.errors import GatewayError
from sovereign_ai.gateway.schemas import (
    ChatCompletion,
    ChatCompletionRequest,
    build_completion,
    new_completion_id,
)
from sovereign_ai.identity.auth import current_tenant
from sovereign_ai.policies.client import PolicyClient, PolicyUnavailable
from sovereign_ai.policies.input import build_routing_input
from sovereign_ai.routing.providers import MockLLM, Provider
from sovereign_ai.tenants.models import Tenant

logger = logging.getLogger("sovereignai.gateway")

router = APIRouter(prefix="/v1", tags=["openai-compatible"])


def get_provider() -> Provider:
    return MockLLM()


def get_policy_client(request: Request) -> PolicyClient:
    return request.app.state.policy_client


async def _sse(stream: AsyncIterator[str], first: str | None, model: str) -> AsyncIterator[str]:
    completion_id = new_completion_id()
    created = int(time.time())

    def chunk(delta: dict, finish_reason: str | None = None) -> str:
        payload = {
            "id": completion_id,
            "object": "chat.completion.chunk",
            "created": created,
            "model": model,
            "choices": [{"index": 0, "delta": delta, "finish_reason": finish_reason}],
        }
        return f"data: {json.dumps(payload)}\n\n"

    yield chunk({"role": "assistant"})
    if first is not None:
        yield chunk({"content": first})
        async for piece in stream:
            yield chunk({"content": piece})
    yield chunk({}, "stop")
    yield "data: [DONE]\n\n"


async def _enforce_policy(policy: PolicyClient, tenant: Tenant, provider: Provider) -> None:
    try:
        decision = await policy.decide(build_routing_input(tenant, provider))
    except PolicyUnavailable as exc:
        logger.error("policy_unavailable tenant=%s", tenant.id)
        raise GatewayError(
            503, "policy_unavailable", "Policy engine unavailable. Request refused (fail closed)."
        ) from exc
    if not decision.allowed:
        reasons = ", ".join(decision.reasons) or "no reason given"
        logger.warning("policy_denied tenant=%s reasons=%s", tenant.id, reasons)
        raise GatewayError(403, "policy_denied", f"Request denied by policy: {reasons}.")


@router.post("/chat/completions", response_model=None)
async def chat_completions(
    body: ChatCompletionRequest,
    tenant: Annotated[Tenant, Depends(current_tenant)],
    provider: Annotated[Provider, Depends(get_provider)],
    policy: Annotated[PolicyClient, Depends(get_policy_client)],
) -> ChatCompletion | StreamingResponse:
    if body.model not in tenant.allowed_models:
        raise GatewayError(
            403, "model_not_permitted", f"Model '{body.model}' is not permitted for this tenant."
        )

    await _enforce_policy(policy, tenant, provider)

    request = body.to_provider_request()
    if not body.stream:
        return build_completion(await provider.complete(request))

    stream = provider.stream(request)
    # Fetch the first piece before replying, so a provider failure becomes a real
    # HTTP error status instead of a broken 200 stream.
    first = await anext(stream, None)
    return StreamingResponse(_sse(stream, first, body.model), media_type="text/event-stream")
