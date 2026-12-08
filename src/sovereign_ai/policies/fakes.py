from typing import Any

from sovereign_ai.policies.client import PolicyDecision, PolicyUnavailable


class StaticPolicyClient:
    """Test double: fixed answer, records every input it receives."""

    def __init__(
        self,
        allowed: bool = True,
        reasons: tuple[str, ...] = (),
        unavailable: bool = False,
    ) -> None:
        self.allowed = allowed
        self.reasons = reasons
        self.unavailable = unavailable
        self.inputs: list[dict[str, Any]] = []

    async def decide(self, policy_input: dict[str, Any]) -> PolicyDecision:
        self.inputs.append(policy_input)
        if self.unavailable:
            raise PolicyUnavailable("static policy client: simulated outage")
        return PolicyDecision(allowed=self.allowed, reasons=self.reasons)
