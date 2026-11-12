"""One FastAPI process serving the API and compiled React assets."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from starlette.exceptions import HTTPException

from .api import router
from .config import Settings

logger = logging.getLogger(__name__)


def error_response(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse({"error": {"code": code, "message": message}}, status_code=status)


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    static_dir = settings.frontend_directory().resolve()

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        if settings.app_env == "production" and not (static_dir / "index.html").is_file():
            raise RuntimeError("Production frontend missing; build assets before starting")
        yield

    app = FastAPI(
        title="AquaCompute",
        version="0.1.0",
        docs_url="/api/docs",
        openapi_url="/api/openapi.json",
        redoc_url=None,
        lifespan=lifespan,
    )
    app.include_router(router)

    @app.exception_handler(HTTPException)
    async def http_error(_: Request, exc: HTTPException):
        messages = {404: "Route or file not found", 405: "Method not allowed"}
        response = error_response(exc.status_code, f"http_{exc.status_code}", messages.get(exc.status_code, "Request failed"))
        if exc.headers:
            response.headers.update(exc.headers)
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid_request(_: Request, __: RequestValidationError):
        return error_response(422, "invalid_request", "Request validation failed")

    @app.exception_handler(Exception)
    async def unexpected_error(_: Request, exc: Exception):
        logger.error("Unhandled server error", exc_info=exc)
        return error_response(500, "internal_error", "Unexpected server error")

    # Register last: API and real assets must never become a successful SPA page.
    @app.api_route(
        "/{path:path}",
        methods=["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        include_in_schema=False,
    )
    async def frontend(request: Request, path: str):
        if path == "api" or path.startswith("api/"):
            raise HTTPException(404)
        if request.method not in {"GET", "HEAD"}:
            raise HTTPException(405, headers={"Allow": "GET, HEAD"})
        candidate = (static_dir / path).resolve()
        if not candidate.is_relative_to(static_dir):
            raise HTTPException(404)
        if candidate.is_file():
            return FileResponse(candidate)
        if path == "assets" or path.startswith("assets/") or "." in path.rsplit("/", 1)[-1]:
            raise HTTPException(404)
        index = static_dir / "index.html"
        if not index.is_file():
            return error_response(503, "frontend_not_built", "Build the frontend or use the Vite development server")
        return FileResponse(index, headers={"Cache-Control": "no-cache"})

    return app


app = create_app()
