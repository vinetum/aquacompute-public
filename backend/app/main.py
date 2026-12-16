"""One FastAPI process serving the API and compiled React assets."""

import logging
import stat
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse
from starlette.exceptions import HTTPException

from .api import router
from .config import Settings
from .errors import error_response
from .limits import ApiLimits, CompareBodyLimit

logger = logging.getLogger(__name__)


def create_app(
    settings: Settings | None = None, limits: ApiLimits | None = None
) -> FastAPI:
    settings = settings or Settings.from_env()
    static_dir = settings.frontend_directory().resolve()

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        if (
            settings.app_env == "production"
            and not (static_dir / "index.html").is_file()
        ):
            raise RuntimeError(
                "Production frontend missing; build assets before starting"
            )
        yield

    app = FastAPI(
        title="AquaCompute",
        version="0.1.0",
        docs_url="/api/docs",
        openapi_url="/api/openapi.json",
        redoc_url=None,
        swagger_ui_oauth2_redirect_url="/api/docs/oauth2-redirect",
        lifespan=lifespan,
    )
    app.include_router(router)
    app.state.api_limits = limits or ApiLimits()
    app.state.comparison_gate = threading.Lock()
    app.state.active_comparison = None
    app.add_middleware(CompareBodyLimit, limits=app.state.api_limits)

    def static_target(path: str):
        # Malformed URL paths and mispackaged symlinks are misses, not server
        # failures. Apply the same containment check to the SPA index fallback.
        try:
            target = (static_dir / path).resolve()
            if target.is_relative_to(static_dir):
                # Python 3.14+ is_file() hides all OSError values. Only a
                # missing path may fall back to the SPA; ELOOP/ENAMETOOLONG
                # must remain 404s on every supported runtime.
                try:
                    return target, stat.S_ISREG(target.stat().st_mode)
                except FileNotFoundError:
                    return target, False
        except (OSError, ValueError, RuntimeError):
            pass
        raise HTTPException(404)

    @app.exception_handler(HTTPException)
    async def http_error(_: Request, exc: HTTPException):
        messages = {
            404: "Route or file not found",
            405: "Method not allowed",
            422: "job_count exceeds this service's configured maximum",
        }
        response = error_response(
            exc.status_code,
            f"http_{exc.status_code}",
            messages.get(exc.status_code, "Request failed"),
        )
        if exc.headers:
            response.headers.update(exc.headers)
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid_request(_: Request, exc: RequestValidationError):
        details = [
            {
                "field": ".".join(str(part) for part in error["loc"] if part != "body")[
                    :64
                ]
                or "body",
                "message": error["msg"][:128],
            }
            for error in exc.errors()[:8]
        ]
        return error_response(
            422, "invalid_request", "Request validation failed", details
        )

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
            allowed = sorted(
                {
                    method
                    for route in (*app.routes, *router.routes)
                    if getattr(route, "path", None) == "/" + path
                    for method in getattr(route, "methods", ())
                }
            )
            if allowed and request.method not in allowed:
                raise HTTPException(405, headers={"Allow": ", ".join(allowed)})
            raise HTTPException(404)
        if request.method not in {"GET", "HEAD"}:
            raise HTTPException(405, headers={"Allow": "GET, HEAD"})
        candidate, exists = static_target(path)
        if exists:
            return FileResponse(candidate)
        if (
            path == "assets"
            or path.startswith("assets/")
            or "." in path.rsplit("/", 1)[-1]
        ):
            raise HTTPException(404)
        index, exists = static_target("index.html")
        if not exists:
            return error_response(
                503,
                "frontend_not_built",
                "Build the frontend or use the Vite development server",
            )
        return FileResponse(index, headers={"Cache-Control": "no-cache"})

    return app


app = create_app()
