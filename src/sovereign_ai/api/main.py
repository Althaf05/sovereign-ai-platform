from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from sovereign_ai import __version__
from sovereign_ai.config import get_settings
from sovereign_ai.gateway.errors import GatewayError
from sovereign_ai.gateway.routes import router as openai_router
from sovereign_ai.policies.client import OpaClient, PolicyClient
from sovereign_ai.routing.providers import (
    ProviderError,
    ProviderRateLimited,
    ProviderTimeout,
    ProviderUnavailable,
)
from sovereign_ai.tenants.store import InMemoryTenantStore, TenantStore

_ERROR_MAP: dict[type[ProviderError], tuple[int, str]] = {
    ProviderRateLimited: (429, "rate_limit_error"),
    ProviderUnavailable: (503, "provider_unavailable"),
    ProviderTimeout: (504, "provider_timeout"),
}


def _seed_demo_tenants(store: InMemoryTenantStore) -> None:
    print("\n[DEV ONLY] Demo tenants created. Keys change on every restart:", flush=True)
    for name in ("demo-a", "demo-b"):
        tenant, key = store.add_tenant(name, {"mock-small"})
        print(f"  {name} ({tenant.id}): {key}", flush=True)
    print(flush=True)


def create_app(
    tenant_store: TenantStore | None = None,
    policy_client: PolicyClient | None = None,
) -> FastAPI:
    settings = get_settings()
    seed_demo = tenant_store is None and settings.environment == "dev"
    store = tenant_store if tenant_store is not None else InMemoryTenantStore()

    default_opa: OpaClient | None = None
    if policy_client is None:
        default_opa = OpaClient(settings.opa_url, settings.opa_timeout_seconds)
        policy_client = default_opa

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        if seed_demo:
            _seed_demo_tenants(store)  # type: ignore[arg-type]
        yield
        if default_opa is not None:
            await default_opa.aclose()

    app = FastAPI(title="SovereignAI", version=__version__, lifespan=lifespan)
    app.state.tenant_store = store
    app.state.policy_client = policy_client

    @app.get("/health", tags=["ops"])
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "sovereignai", "version": __version__}

    @app.exception_handler(GatewayError)
    async def gateway_error_handler(_: Request, exc: GatewayError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"message": exc.message, "type": exc.error_type}},
            headers=exc.headers,
        )

    @app.exception_handler(ProviderError)
    async def provider_error_handler(_: Request, exc: ProviderError) -> JSONResponse:
        status, error_type = _ERROR_MAP.get(type(exc), (502, "provider_error"))
        return JSONResponse(
            status_code=status,
            content={"error": {"message": str(exc), "type": error_type}},
        )

    app.include_router(openai_router)
    return app


app = create_app()
