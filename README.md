# SovereignAI

A sovereignty-aware, multi-tenant LLMOps platform for GCC use cases: a private
English and Arabic RAG service behind a secure AI gateway.

> **Status:** Work in progress (Phase 0, setup).

## What it demonstrates
- Multi-tenant isolation, authentication and budgets
- Policy-based routing with OPA (country, classification, provider)
- PII masking, guardrails and hash-chained audit logs
- RAG with citations and measured quality
- Docker, Kubernetes, Terraform, CI/CD, GitOps and observability
- Cost control (FinOps) per tenant

## Honest limits
- This is a **portfolio project**, not a production system and not a certified
  compliance solution.
- All data is **synthetic**.
- GCC provider endpoints are **simulated**. Deployment to AWS Mumbai
  (`ap-south-1`) does **not** provide GCC data residency.
- PII detection and prompt-injection defences are measured and have documented
  limitations. They are not perfect.

## Licence
MIT. See [LICENSE](LICENSE).
