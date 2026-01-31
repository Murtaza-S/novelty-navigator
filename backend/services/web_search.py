"""Web search service using Serper API."""

import httpx
from typing import Optional
from backend.config import settings


class WebSearchService:
    """Service for searching the web using Serper API."""

    BASE_URL = "https://google.serper.dev/search"

    def __init__(self):
        self.api_key = settings.serper_api_key

    async def search(
        self,
        query: str,
        num_results: int = 10,
        search_type: str = "search"
    ) -> dict:
        """
        Perform a web search using Serper API.

        Args:
            query: The search query
            num_results: Number of results to return
            search_type: Type of search (search, news, images)

        Returns:
            Raw search results from Serper API
        """
        if not self.api_key:
            raise ValueError("SERPER_API_KEY not configured")

        headers = {
            "X-API-KEY": self.api_key,
            "Content-Type": "application/json"
        }

        payload = {
            "q": query,
            "num": num_results
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.BASE_URL,
                headers=headers,
                json=payload,
                timeout=30.0
            )
            response.raise_for_status()
            return response.json()

    async def search_companies(self, idea: str, industry: Optional[str] = None) -> dict:
        """
        Search for companies related to an idea.

        Args:
            idea: The idea/concept to search for
            industry: Optional industry filter

        Returns:
            Search results focused on companies
        """
        # Build search query optimized for finding companies
        query_parts = [idea, "startups", "companies"]
        if industry:
            query_parts.append(industry)

        query = " ".join(query_parts)
        return await self.search(query, num_results=15)

    async def search_products(self, idea: str) -> dict:
        """
        Search for existing products similar to the idea.

        Args:
            idea: The idea/concept to search for

        Returns:
            Search results focused on products
        """
        query = f"{idea} products tools software"
        return await self.search(query, num_results=10)

    async def search_market(self, idea: str) -> dict:
        """
        Search for market information about the idea space.

        Args:
            idea: The idea/concept to search for

        Returns:
            Search results about market size, trends
        """
        query = f"{idea} market size trends 2024 2025"
        return await self.search(query, num_results=5)


# Singleton instance
web_search_service = WebSearchService()
