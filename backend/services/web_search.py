"""Web search service using Serper API."""

import httpx
from typing import Optional
from backend.config import settings


class WebSearchService:
    """Service for searching the web using Serper API."""

    BASE_URL = "https://google.serper.dev/search"

    def __init__(self):
        self.api_key = settings.serper_api_key
        self.demo_mode = not bool(self.api_key)

    def _get_demo_results(self, query: str) -> dict:
        """Return demo search results."""
        return {
            "organic": [
                {
                    "title": f"Demo Result 1 for: {query[:30]}",
                    "snippet": "This is a demo search result. Configure SERPER_API_KEY for real web search results.",
                    "link": "https://example.com/demo1"
                },
                {
                    "title": f"Demo Result 2 for: {query[:30]}",
                    "snippet": "Another demo result showing how the search would work with real API keys.",
                    "link": "https://example.com/demo2"
                },
                {
                    "title": "Sample Startup in This Space",
                    "snippet": "A fictional company that represents what you might find in a real search.",
                    "link": "https://example.com/demo3"
                },
            ]
        }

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
        if self.demo_mode:
            raise RuntimeError(
                "SERPER_API_KEY is not set or invalid. Set it in .env and ensure it works. "
                "Call GET /api/verify to see exact status."
            )

        headers = {
            "X-API-KEY": self.api_key,
            "Content-Type": "application/json"
        }

        payload = {
            "q": query,
            "num": num_results
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.BASE_URL,
                    headers=headers,
                    json=payload,
                    timeout=30.0
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            raise RuntimeError(f"SERPER_API_KEY call failed: {e}") from e

    async def search_companies(self, idea: str, industry: Optional[str] = None) -> dict:
        """Search for companies related to an idea."""
        query_parts = [idea, "startups", "companies"]
        if industry:
            query_parts.append(industry)
        query = " ".join(query_parts)
        return await self.search(query, num_results=15)

    async def search_products(self, idea: str) -> dict:
        """Search for existing products similar to the idea."""
        query = f"{idea} products tools software"
        return await self.search(query, num_results=10)

    async def search_market(self, idea: str) -> dict:
        """Search for market information about the idea space."""
        query = f"{idea} market size trends 2024 2025"
        return await self.search(query, num_results=5)


# Singleton instance
web_search_service = WebSearchService()
