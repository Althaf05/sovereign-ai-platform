.RECIPEPREFIX = >
.DEFAULT_GOAL := help
.PHONY: help install run test lint format

help: ## Show available commands
> @echo "SovereignAI make targets:"
> @echo "  make install  Install dependencies from the lockfile"
> @echo "  make run      Run the API locally on port 8000 (auto-reload)"
> @echo "  make test     Run unit tests"
> @echo "  make lint     Check code style and common errors"
> @echo "  make format   Auto-format code"

install:
> uv sync

run:
> uv run uvicorn sovereign_ai.api.main:app --reload --port 8000

test:
> uv run pytest -q

lint:
> uv run ruff check .

format:
> uv run ruff format .
