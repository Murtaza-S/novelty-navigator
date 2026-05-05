"""Clarify route - generates clarifying questions for an idea."""

from fastapi import APIRouter, HTTPException
from backend.models.schemas import ClarifyRequest, ClarifyResponse
from backend.services.llm_service import llm_service
from backend.services.verify_service import check_readiness

router = APIRouter(prefix="/api", tags=["clarify"])


@router.post("/clarify", response_model=ClarifyResponse)
async def get_clarifying_questions(request: ClarifyRequest) -> ClarifyResponse:
    """
    Generate clarifying questions to better understand the user's idea.
    Fails with exact message if env file or API keys are not loaded or working.
    """
    readiness = await check_readiness()
    if not readiness["ready"]:
        raise HTTPException(
            status_code=503,
            detail={
                "message": readiness["message"],
                "env_file_loaded": readiness["env_file_loaded"],
                "env_file_path": readiness["env_file_path"],
                "services": readiness["services"],
            },
        )
    try:
        questions = await llm_service.generate_clarifying_questions(
            idea=request.idea,
            previous_answers=request.answers
        )

        return ClarifyResponse(
            questions=questions,
            refined_idea=None  # Will be set after questions are answered
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate clarifying questions: {str(e)}"
        )
