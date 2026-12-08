from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from sovereign_ai import __version__
from sovereign_ai.gateway.routes import router as openai_router
from sovereign_ai.routing.providers import (
    ProviderError,
    ProviderRateLimited,
    ProviderTimeout,
    ProviderUnavailable,
)

_ERROR_MAP: dict[type[ProviderError], tuple[int, str]] = {
    ProviderRateLimited: (429, "rate_limit_error"),
    ProviderUnavailable: (503, "provider_unavailable"),
    ProviderTimeout: (504, "provider_timeout"),
}


def create_app() -> FastAPI:
    app = FastAPI(title="SovereignAI", version=__version__)

    @app.get("/health", tags=["ops"])
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "sovereignai", "version": __version__}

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
