# SovereignAI

![CI](https://github.com/Althaf05/sovereign-ai-platform/actions/workflows/ci.yml/badge.svg)

A sovereignty-aware, multi-tenant LLMOps platform for GCC use cases: a private
English and Arabic RAG service behind a secure AI gateway.

> **Status:** work in progress. Phase 1 (gateway foundation) is in progress.
> See the status table below for what exists today.

## What it demonstrates
- An OpenAI-compatible gateway with streaming and tenant API-key authentication
- Policy-based routing with OPA, **failing closed** when the policy engine is unavailable
- Multi-tenant isolation, PII masking, guardrails and hash-chained audit logs (planned)
- RAG with citations and measured quality (planned)
- Docker, Kubernetes, Terraform, CI/CD, GitOps and observability (planned)
- Cost control (FinOps) per tenant (planned)

## What works today
- `POST /v1/chat/completions` (OpenAI-style, streaming and non-streaming) backed by a
  deterministic **MockLLM** that can simulate rate limits, outages and timeouts
- Tenant API keys (stored as SHA-256 hashes), suspended tenants, per-tenant model permissions
- OPA routing policy checked before every provider call: deny reasons returned to the
  client, `503` if OPA cannot answer
- Multi-stage, non-root Docker image with a health check
- Docker Compose stack (gateway + OPA) behind an opt-in `core` profile
- 36 unit tests and 6 policy tests

## Quick start
Requirements: WSL2 Ubuntu (or Linux), Docker, [uv](https://docs.astral.sh/uv/), make.

```bash
make install        # install pinned dependencies
make test           # unit tests
make lint           # code style checks
make test-policy    # OPA policy tests (runs OPA in Docker)
make up             # start gateway + OPA in Docker (profile "core")
```

In dev mode the gateway prints two demo tenant keys when it starts
(they change on every restart; storage is in memory for now):

```bash
docker compose --profile core logs gateway | grep demo
curl -s localhost:8000/v1/chat/completions \
  -H "Authorization: Bearer <demo-a key>" \
  -H "Content-Type: application/json" \
  -d '{"model":"mock-small","messages":[{"role":"user","content":"Hello there"}]}' | jq
make stop           # stop and remove the stack
```

`make help` lists every command. Nothing starts by default: services only run when
you ask for a profile.

## Measured so far
Idle memory with the `core` stack running, one measurement on an 8 GB laptop with
WSL2 capped at 4 GB: gateway about 40 MiB, OPA about 11 MiB.

## Roadmap
| Phase | Topic | Status |
|---|---|---|
| 0 | Machine setup, repo skeleton | Done |
| 1 | Gateway foundation, MockLLM, tenant auth, basic OPA, Docker | In progress |
| 2 | Model and embedding selection | Planned |
| 3 | RAG with citations | Planned |
| 4 | Tenant management and isolation | Planned |
| 5 | Sovereignty policies and country routing | Planned |
| 6 | PII, guardrails, prompt injection, audit | Planned |
| 7 | Resilience, cache, metering, FinOps | Planned |
| 8 | Evaluation and quality gate | Planned |
| 9 | CI and supply-chain security | Planned |
| 10 | Terraform and AWS | Planned |
| 11 | Kubernetes, Helm, GitOps | Planned |
| 12 | Observability, SLOs, failure and performance tests | Planned |
| 13 | DR, documentation, demo | Planned |

## Design decisions
See [docs/adr](docs/adr).

## Honest limits
- This is a **portfolio project**, not a production system and not a certified
  compliance solution.
- All data is **synthetic**.
- GCC provider endpoints are **simulated**. Deployment to AWS Mumbai
  (`ap-south-1`) does **not** provide GCC data residency.
- PII detection and prompt-injection defences will be measured and have documented
  limitations. They are not perfect.
- Today the data classification sent to OPA is a fixed placeholder, and tenants and
  keys live in memory. Both are replaced in later phases.

## Licence
MIT. See [LICENSE](LICENSE).
