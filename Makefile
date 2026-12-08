.RECIPEPREFIX = >
.DEFAULT_GOAL := help
.PHONY: help install run test lint format

help: ## Show available commands
> @echo "SovereignAI make targets:"
> @echo "  make install  Install dependencies from the lockfile"
> @echo "  make run      Run the API locally on port 8000 (auto-reload)"
> @echo "  make test     Run unit tests"
> @echo "  make lint     Check code style and common errors"
> @echo "  make test-policy  Run OPA policy tests (Docker)"
> @echo "  make build    Build the gateway Docker image"
> @echo "  make up       Start gateway + OPA in Docker (profile core)"
> @echo "  make stop     Stop and remove the Docker stack"
> @echo "  make logs     Follow gateway logs"
> @echo "  make format   Auto-format code"

install:
> uv sync --locked

run:
> uv run uvicorn sovereign_ai.api.main:app --reload --port 8000

test:
> uv run pytest -q

lint:
> uv run ruff check .

format:
> uv run ruff format .

OPA_IMAGE ?= openpolicyagent/opa:1.23.0

.PHONY: test-policy
test-policy:
> docker run --rm -v "$(CURDIR)/policies:/policies:ro" $(OPA_IMAGE) test /policies -v

.PHONY: opa-up opa-down
opa-up:
> docker run -d --rm --name sovereignai-opa -p 127.0.0.1:8181:8181 -v "$(CURDIR)/policies/rego:/policies:ro" $(OPA_IMAGE) run --server --addr 0.0.0.0:8181 /policies

opa-down:
> docker stop sovereignai-opa

.PHONY: build
build:
> docker build -t sovereignai/gateway:dev .

.PHONY: up stop logs
up:
> docker compose --profile core up -d --build

stop:
> docker compose --profile core down

logs:
> docker compose --profile core logs -f gateway
