# ADR 0001: Fail closed when the policy engine cannot answer

## Status
Accepted

## Context
Every request is checked against an OPA policy before a model is called. The policy
engine is a separate service, so it can be down, slow, or return something we do not
understand. The gateway has to decide what to do in those cases.

## Decision
Any failure to obtain a clear decision refuses the request with HTTP 503
(`policy_unavailable`). This covers connection errors, timeouts, non-2xx responses,
unparseable bodies and responses missing an `allow` value. The policy itself also
defaults to deny, and treats missing or unrecognised input (tenant, classification,
provider type) as a denial. An `allow` that arrives together with deny reasons is
treated as a denial.

## Consequences
- A policy outage becomes an availability problem, not a data-leak risk.
- Policy-engine reliability becomes an SLO of its own (planned for Phase 12).
- The prompt text is never sent to OPA, only identifiers and categories.
- Verified by unit tests with simulated failures, and by stopping a real OPA container:
  the gateway returned 503, then 200 again after OPA restarted.
