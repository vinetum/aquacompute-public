"""Bounded public errors; never include raw request values or tracebacks."""

from fastapi.responses import JSONResponse


def error_response(status: int, code: str, message: str, details=None) -> JSONResponse:
    error = {"code": code, "message": message}
    if details:
        error["details"] = details[:8]
    return JSONResponse({"error": error}, status_code=status)
