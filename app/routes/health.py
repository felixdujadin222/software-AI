"""Liveness probe."""
from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict[str, str]:
    """Return a static OK payload; used for health checks and smoke tests."""
    return {"status": "ok"}
