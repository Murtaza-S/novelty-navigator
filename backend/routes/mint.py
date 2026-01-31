"""Mint route - NFT minting for proof of idea."""

from fastapi import APIRouter, HTTPException
from backend.config import settings
from backend.models.schemas import MintRequest, MintResponse
from backend.services.blockchain import blockchain_service

router = APIRouter(prefix="/api", tags=["mint"])


@router.post("/mint", response_model=MintResponse)
async def mint_proof_of_idea(request: MintRequest) -> MintResponse:
    """
    Mint an NFT as proof of idea originality.

    Requirements:
    - Novelty score must be >= threshold (default 70%)
    - Valid Neo wallet address required
    """
    # Validate novelty threshold
    if request.novelty_score < settings.novelty_threshold:
        raise HTTPException(
            status_code=400,
            detail=f"Novelty score {request.novelty_score}% is below threshold of {settings.novelty_threshold}%"
        )

    # Validate wallet address (basic check)
    if not request.wallet_address or len(request.wallet_address) < 10:
        raise HTTPException(
            status_code=400,
            detail="Invalid wallet address"
        )

    try:
        result = await blockchain_service.mint_proof_of_idea(
            idea=request.idea,
            novelty_score=request.novelty_score,
            search_results_hash=request.search_results_hash,
            wallet_address=request.wallet_address
        )
        return result

    except Exception as e:
        return MintResponse(
            success=False,
            error=f"Minting failed: {str(e)}"
        )


@router.get("/mint/status/{tx_hash}")
async def get_mint_status(tx_hash: str) -> dict:
    """Check the status of a minting transaction."""
    # TODO: Implement transaction status check
    return {
        "tx_hash": tx_hash,
        "status": "confirmed",  # pending, confirmed, failed
        "explorer_url": blockchain_service.get_explorer_url(tx_hash)
    }
