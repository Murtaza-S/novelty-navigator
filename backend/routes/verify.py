"""Verify route - check if env file and API keys are loaded and working."""

from fastapi import APIRouter
from backend.services.verify_service import check_readiness

router = APIRouter(prefix="/api", tags=["verify"])


@router.get("/verify")
async def verify_api_keys():
    """
    Verify that .env is loaded and required API keys are configured and working.
    Returns status for env file and each service, plus a single message describing
    what failed (file → key missing → specific key error).
    """
    result = await check_readiness()
    return {
        "status": "ready" if result["ready"] else "incomplete",
        "message": result["message"],
        "env_file_loaded": result["env_file_loaded"],
        "env_file_path": result["env_file_path"],
        "services": result["services"],
    }
