"""Vector search service using Zilliz (Phase 2 - configurable)."""

from typing import Optional
from backend.config import settings


class VectorSearchService:
    """
    Service for semantic vector search using Zilliz.

    This is Phase 2 functionality - currently disabled by default.
    Enable via ENABLE_VECTOR_SEARCH=true in config.
    """

    def __init__(self):
        self.enabled = settings.enable_vector_search
        self.uri = settings.zilliz_uri
        self.token = settings.zilliz_token
        self._client = None

    @property
    def is_configured(self) -> bool:
        """Check if Zilliz is properly configured."""
        return bool(self.enabled and self.uri and self.token)

    async def initialize(self):
        """Initialize Zilliz connection if enabled."""
        if not self.is_configured:
            return

        # TODO: Phase 2 - Initialize Zilliz client
        # from pymilvus import MilvusClient
        # self._client = MilvusClient(uri=self.uri, token=self.token)
        pass

    async def search_similar(
        self,
        query_embedding: list[float],
        limit: int = 10
    ) -> list[dict]:
        """
        Search for similar ideas in the vector database.

        Args:
            query_embedding: The embedding vector to search with
            limit: Maximum number of results

        Returns:
            List of similar ideas with scores
        """
        if not self.is_configured:
            return []

        # TODO: Phase 2 - Implement vector search
        # results = self._client.search(
        #     collection_name="ideas",
        #     data=[query_embedding],
        #     limit=limit,
        #     output_fields=["idea", "metadata"]
        # )
        return []

    async def store_idea(
        self,
        idea: str,
        embedding: list[float],
        metadata: Optional[dict] = None
    ) -> str:
        """
        Store a new idea in the vector database.

        Args:
            idea: The idea text
            embedding: The embedding vector
            metadata: Optional metadata

        Returns:
            The stored idea's ID
        """
        if not self.is_configured:
            return ""

        # TODO: Phase 2 - Implement idea storage
        return ""


# Singleton instance
vector_search_service = VectorSearchService()
