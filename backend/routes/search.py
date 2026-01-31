"""Search route - performs semantic search for similar ideas/companies."""

import uuid
from datetime import datetime
from fastapi import APIRouter, HTTPException
from backend.config import settings
from backend.models.schemas import (
    SearchRequest,
    SearchResult,
    CompanyMatch,
    RelatedConcept,
)
from backend.services.web_search import web_search_service
from backend.services.llm_service import llm_service

router = APIRouter(prefix="/api", tags=["search"])

# In-memory storage for results (replace with DB in production)
_results_store: dict[str, SearchResult] = {}


@router.post("/search", response_model=SearchResult)
async def search_for_similar(request: SearchRequest) -> SearchResult:
    """
    Search for companies and concepts similar to the user's idea.

    This performs:
    1. Web search using Serper API
    2. Analysis using Claude to extract companies and calculate similarity
    3. Novelty score calculation
    """
    try:
        # Step 1: Generate optimized search queries
        search_queries = await llm_service.generate_search_queries(
            idea=request.idea,
            clarifications=request.clarifications
        )

        # Step 2: Execute web searches
        all_results = []
        for query in search_queries[:3]:  # Limit to 3 queries
            results = await web_search_service.search(query, num_results=10)
            organic_results = results.get("organic", [])
            all_results.extend(organic_results)

        # Step 3: Analyze results with Claude
        analysis = await llm_service.analyze_search_results(
            idea=request.idea,
            clarifications=request.clarifications,
            search_results=all_results
        )

        # Step 4: Calculate novelty score
        max_similarity = analysis.get("max_similarity", 0)
        novelty_score = 100 - max_similarity
        is_novel = novelty_score >= settings.novelty_threshold

        # Step 5: Build response
        companies = [
            CompanyMatch(
                name=c["name"],
                description=c["description"],
                url=c.get("url"),
                similarity_score=c["similarity_score"],
                category=c.get("category")
            )
            for c in analysis.get("companies", [])
        ]

        concepts = [
            RelatedConcept(
                name=c["name"],
                relevance=c["relevance"]
            )
            for c in analysis.get("related_concepts", [])
        ]

        result = SearchResult(
            id=str(uuid.uuid4()),
            original_idea=request.idea,
            refined_idea=analysis.get("refined_idea", request.idea),
            companies=companies,
            related_concepts=concepts,
            novelty_score=novelty_score,
            is_novel=is_novel,
            analysis_summary=analysis.get("analysis_summary", ""),
            searched_at=datetime.utcnow()
        )

        # Store result for later retrieval
        _results_store[result.id] = result

        return result

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )


@router.get("/results/{result_id}", response_model=SearchResult)
async def get_result(result_id: str) -> SearchResult:
    """Retrieve a previously generated search result."""
    if result_id not in _results_store:
        raise HTTPException(
            status_code=404,
            detail=f"Result {result_id} not found"
        )
    return _results_store[result_id]
