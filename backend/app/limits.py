"""Bounded ingress and cooperative compute limits, independent of science."""

import json
import math
import time
from dataclasses import dataclass

import anyio

from .errors import error_response

MAX_REQUEST_BYTES = 16 * 1024
MAX_RESPONSE_BYTES = 4 * 1024 * 1024
MAX_DECISIONS = 50


@dataclass(frozen=True)
class ApiLimits:
    max_jobs: int = 2000
    request_bytes: int = MAX_REQUEST_BYTES
    response_bytes: int = MAX_RESPONSE_BYTES
    compute_seconds: float = 10
    body_seconds: float = 5

    def __post_init__(self):
        for name, low, high in [
            ("max_jobs", 50, 2000),
            ("request_bytes", 1, MAX_REQUEST_BYTES),
            ("response_bytes", 1, MAX_RESPONSE_BYTES),
        ]:
            value = getattr(self, name)
            if type(value) is not int or not low <= value <= high:
                raise ValueError(f"Invalid {name} limit")
        for name, high in [("compute_seconds", 10), ("body_seconds", 5)]:
            value = getattr(self, name)
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
                or not 0 < value <= high
            ):
                raise ValueError(f"Invalid {name} limit")


class ComputeBudgetExceeded(Exception):
    pass


class ResponseBudgetExceeded(Exception):
    pass


class ComputeBudget:
    def __init__(self, seconds: float):
        self.deadline = time.monotonic() + seconds

    def check(self):
        if time.monotonic() >= self.deadline:
            raise ComputeBudgetExceeded()


def _constant_rejected(value):
    raise ValueError("Nonstandard JSON numeric constant")


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


class CompareBodyLimit:
    """Check actual streamed bytes before FastAPI parses/validates the body."""

    def __init__(self, app, limits: ApiLimits):
        self.app, self.limits = app, limits

    async def __call__(self, scope, receive, send):
        if (
            scope["type"] != "http"
            or scope["method"] != "POST"
            or scope["path"].rstrip("/") != "/api/compare"
        ):
            return await self.app(scope, receive, send)
        headers = {key.lower(): value for key, value in scope.get("headers", [])}
        length = None
        try:
            if b"content-length" in headers:
                raw_length = headers[b"content-length"]
                if not raw_length.isdigit():
                    raise ValueError()
                length = int(raw_length)
                if length > self.limits.request_bytes:
                    return await error_response(
                        413,
                        "request_too_large",
                        "Comparison request exceeds the byte limit",
                    )(scope, receive, send)
        except ValueError:
            return await error_response(
                400, "invalid_content_length", "Invalid Content-Length"
            )(scope, receive, send)
        if headers.get(b"content-encoding", b"identity").lower() != b"identity":
            return await error_response(
                415,
                "unsupported_encoding",
                "Compressed request bodies are not supported",
            )(scope, receive, send)
        media_type = headers.get(b"content-type", b"").split(b";", 1)[0].strip().lower()
        if media_type != b"application/json":
            return await error_response(
                415, "unsupported_media_type", "Use Content-Type: application/json"
            )(scope, receive, send)
        body = bytearray()
        try:
            with anyio.fail_after(self.limits.body_seconds):
                while True:
                    message = await receive()
                    if message["type"] == "http.disconnect":
                        return
                    chunk = message.get("body", b"")
                    if len(body) + len(chunk) > self.limits.request_bytes:
                        return await error_response(
                            413,
                            "request_too_large",
                            "Comparison request exceeds the byte limit",
                        )(scope, receive, send)
                    body.extend(chunk)
                    if not message.get("more_body", False):
                        break
        except TimeoutError:
            return await error_response(
                408, "request_timeout", "Request body timed out"
            )(scope, receive, send)
        if length is not None and length != len(body):
            return await error_response(
                400,
                "content_length_mismatch",
                "Content-Length does not match request body",
            )(scope, receive, send)
        try:
            json.loads(
                body.decode("utf-8"),
                parse_constant=_constant_rejected,
                object_pairs_hook=_unique_object,
            )
        except (ValueError, RecursionError):
            return await error_response(
                422,
                "invalid_json",
                "Use valid UTF-8 JSON with unique keys and finite numeric values",
            )(scope, receive, send)
        replayed = False

        async def replay():
            nonlocal replayed
            if not replayed:
                replayed = True
                return {"type": "http.request", "body": bytes(body), "more_body": False}
            return await receive()

        return await self.app(scope, replay, send)
