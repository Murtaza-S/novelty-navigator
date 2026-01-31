"""Blockchain service for Neo NFT minting (Phase 3)."""

import hashlib
from datetime import datetime
from typing import Optional
from backend.config import settings
from backend.models.schemas import NFTMetadata, MintResponse


class BlockchainService:
    """
    Service for interacting with Neo blockchain.

    Phase 3 functionality - NFT minting on Neo Testnet.
    """

    def __init__(self):
        self.network = settings.neo_network
        self.rpc_url = settings.neo_rpc_url

    def hash_idea(self, idea: str) -> str:
        """Create a hash of the idea for on-chain storage."""
        return hashlib.sha256(idea.encode()).hexdigest()

    def hash_results(self, results: dict) -> str:
        """Create a hash of search results for verification."""
        import json
        results_str = json.dumps(results, sort_keys=True)
        return hashlib.sha256(results_str.encode()).hexdigest()

    async def mint_proof_of_idea(
        self,
        idea: str,
        novelty_score: float,
        search_results_hash: str,
        wallet_address: str
    ) -> MintResponse:
        """
        Mint an NFT as proof of the idea's originality.

        Args:
            idea: The idea description
            novelty_score: Calculated novelty score
            search_results_hash: Hash of search results at time of minting
            wallet_address: User's Neo wallet address

        Returns:
            MintResponse with transaction details
        """
        # Create NFT metadata
        metadata = NFTMetadata(
            name=f"Proof of Idea #{self._generate_id()}",
            description=idea[:200],  # Truncate for on-chain storage
            timestamp=datetime.utcnow(),
            novelty_score=novelty_score,
            search_results_hash=search_results_hash,
            creator=wallet_address,
            idea_hash=self.hash_idea(idea)
        )

        # TODO: Phase 3 - Implement actual Neo minting
        # This will use SpoonOS skills or neo3-boa
        #
        # Steps:
        # 1. Connect to Neo testnet
        # 2. Call NFT contract mint function
        # 3. Pass metadata to contract
        # 4. Return transaction hash

        # For now, return mock response
        return MintResponse(
            success=True,
            transaction_hash="0x" + "0" * 64,  # Placeholder
            nft_id=metadata.name,
            explorer_url=f"https://testnet.neotube.io/transaction/{'0' * 64}",
            error=None
        )

    def _generate_id(self) -> str:
        """Generate a unique ID for the NFT."""
        import uuid
        return str(uuid.uuid4())[:8].upper()

    def get_explorer_url(self, tx_hash: str) -> str:
        """Get the block explorer URL for a transaction."""
        if self.network == "testnet":
            return f"https://testnet.neotube.io/transaction/{tx_hash}"
        return f"https://neotube.io/transaction/{tx_hash}"


# Singleton instance
blockchain_service = BlockchainService()
