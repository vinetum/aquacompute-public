from fastapi import APIRouter

from .schemas import HealthResponse

router = APIRouter(prefix="/api")


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Cheap process health; it makes no claim of simulation readiness."""
    return HealthResponse()
