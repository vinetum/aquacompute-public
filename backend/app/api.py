import asyncio

import anyio
from fastapi import APIRouter, HTTPException, Request, Response

from . import service
from .errors import error_response
from .limits import ComputeBudgetExceeded, ResponseBudgetExceeded
from .schemas import (
    CompareRequest,
    CompareResponse,
    ErrorEnvelope,
    HealthResponse,
    MetadataResponse,
)

router = APIRouter(prefix="/api")


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Cheap process health, without running a simulation."""
    return HealthResponse()


@router.get("/metadata", response_model=MetadataResponse)
async def metadata(request: Request) -> MetadataResponse:
    return service.metadata(request.app.state.api_limits)


@router.post(
    "/compare",
    response_model=CompareResponse,
    responses={
        code: {"model": ErrorEnvelope, "description": description}
        # Keep the published API v1 descriptions stable across Python versions.
        for code, description in {
            400: "Bad Request",
            408: "Request Timeout",
            413: "Request Entity Too Large",
            415: "Unsupported Media Type",
            422: "Unprocessable Entity",
            429: "Too Many Requests",
            500: "Internal Server Error",
            503: "Service Unavailable",
        }.items()
    },
)
async def compare(body: CompareRequest, request: Request):
    limits = request.app.state.api_limits
    if "job_count" not in body.model_fields_set and body.job_count > limits.max_jobs:
        body = body.model_copy(update={"job_count": limits.max_jobs})
    if body.job_count > limits.max_jobs:
        raise HTTPException(
            422, detail="job_count exceeds this service's configured maximum"
        )
    gate = request.app.state.comparison_gate
    if not gate.acquire(blocking=False):
        response = error_response(
            429, "comparison_busy", "One comparison is already running; retry shortly"
        )
        response.headers["Retry-After"] = "1"
        return response

    async def execute():
        try:
            return await anyio.to_thread.run_sync(
                lambda: service.execute_comparison(body, limits),
                abandon_on_cancel=False,
            )
        finally:
            gate.release()

    # A caller cancellation must not release the gate while its thread is alive.
    # Keep a strong task reference until the bounded computation finishes.
    task = asyncio.create_task(execute())
    request.app.state.active_comparison = task

    def finished(done):
        if request.app.state.active_comparison is done:
            request.app.state.active_comparison = None
        if not done.cancelled():
            done.exception()  # Retrieve errors even if the HTTP caller went away.

    task.add_done_callback(finished)
    try:
        encoded = await asyncio.shield(task)
        return Response(encoded, media_type="application/json")
    except ComputeBudgetExceeded:
        return error_response(
            503,
            "compute_budget_exceeded",
            "Comparison exceeded its compute budget; try fewer jobs",
        )
    except ResponseBudgetExceeded:
        return error_response(
            503,
            "response_too_large",
            "Result exceeds the response budget; reduce job_count or decision_limit",
        )
