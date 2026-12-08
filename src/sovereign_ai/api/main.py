from fastapi import FastAPI

from sovereign_ai import __version__


def create_app() -> FastAPI:
    app = FastAPI(title="SovereignAI", version=__version__)

    @app.get("/health", tags=["ops"])
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "sovereignai", "version": __version__}

    return app


app = create_app()
