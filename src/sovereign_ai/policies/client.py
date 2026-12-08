from typing import Any, Protocol

import httpx
from pydantic import BaseModel, ConfigDict


class PolicyUnavailable(Exception):
    """The policy engine could not give a trustworthy answer. Callers must fail closed."""


class PolicyDecision(BaseModel):
    model_config = ConfigDict(frozen=True)

    allowed: bool
    reasons: tuple[str, ...] = ()


class PolicyClient(Protocol):
    async def decide(self, policy_input: dict[str, Any]) -> PolicyDecision: ...


class OpaClient:
    """Asks an OPA server for a routing decision. Any doubt becomes PolicyUnavailable."""

    def __init__(
        self,
        base_url: str,
        timeout_seconds: float = 0.5,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._client = httpx.AsyncClient(
            base_url=base_url, timeout=timeout_seconds, transport=transport
        )

    async def decide(self, policy_input: dict[str, Any]) -> PolicyDecision:
        try:
            response = await self._client.post(
                "/v1/data/sovereignai/routing", json={"input": policy_input}
            )
            response.raise_for_status()
            result = response.json().get("result")
        except (httpx.HTTPError, ValueError, AttributeError) as exc:
            raise PolicyUnavailable(f"policy engine error: {type(exc).__name__}") from exc

        if not isinstance(result, dict) or not isinstance(result.get("allow"), bool):
            raise PolicyUnavailable("policy engine returned an unexpected response")

        reasons = tuple(sorted(str(r) for r in result.get("deny", [])))
        # Defensive: allow only if OPA says allow AND lists no deny reasons.
        return PolicyDecision(allowed=result["allow"] and not reasons, reasons=reasons)

    async def aclose(self) -> None:
        await self._client.aclose()
