from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from providers.base import ProviderError
from tts.adapters.registry import UnavailableTTSError

from .api import router
from .dependencies import AppServices, create_services


def create_app(service_override: AppServices | None = None) -> FastAPI:
    app = FastAPI(title="TELUGUVOICE-X Control Center", version="0.2.1")
    app.state.services = service_override or create_services()
    app.include_router(router)

    @app.exception_handler(KeyError)
    async def key_error(request: Request, error: KeyError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(error)})

    @app.exception_handler(ValueError)
    async def value_error(request: Request, error: ValueError) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(error)})

    @app.exception_handler(PermissionError)
    async def permission_error(request: Request, error: PermissionError) -> JSONResponse:
        return JSONResponse(status_code=403, content={"detail": str(error)})

    @app.exception_handler(UnavailableTTSError)
    async def tts_unavailable(request: Request, error: UnavailableTTSError) -> JSONResponse:
        return JSONResponse(status_code=503, content={"detail": str(error)})

    @app.exception_handler(ProviderError)
    async def provider_error(request: Request, error: ProviderError) -> JSONResponse:
        return JSONResponse(status_code=503, content={"detail": error.message})

    @app.exception_handler(RuntimeError)
    async def runtime_error(request: Request, error: RuntimeError) -> JSONResponse:
        return JSONResponse(status_code=503, content={"detail": str(error)})

    return app


app = create_app()
