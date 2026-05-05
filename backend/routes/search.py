"""Search route - Serper for search; Claude (when key set) filters results to companies only."""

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
from backend.services.verify_service import check_readiness

router = APIRouter(prefix="/api", tags=["search"])

# In-memory storage for results (replace with DB in production)
_results_store: dict[str, SearchResult] = {}


def _build_search_queries(idea: str, clarifications: dict) -> list[str]:
    """Build search queries from idea and clarifications (no Claude)."""
    words = idea.lower().split()[:4]
    base = " ".join(words)
    queries = [
        f"{base} startups companies",
        f"{base} software tools",
        f"{base} competitors alternatives",
    ]
    if clarifications:
        extra = " ".join(str(v) for v in clarifications.values() if v)[:50]
        if extra:
            queries.append(f"{base} {extra}")
    return queries[:3]


def _raw_results_to_response(
    all_results: list[dict], idea: str, novelty_threshold: int
) -> tuple[list, list, int, bool, str, str]:
    """Map raw Serper organic results to companies list (no Claude). Returns companies, concepts, novelty_score, is_novel, refined_idea, analysis_summary."""
    seen_links = set()
    companies = []
    for item in all_results:
        link = item.get("link") or ""
        if link in seen_links:
            continue
        seen_links.add(link)
        companies.append(
            CompanyMatch(
                name=item.get("title", "Unknown")[:200],
                description=(item.get("snippet") or "")[:500],
                url=link or None,
                similarity_score=0,
                category="Search result",
            )
        )
        if len(companies) >= 15:
            break
    concepts = [
        RelatedConcept(name="Web search results", relevance="Serper only; add ANTHROPIC_API_KEY for company filtering"),
    ]
    novelty_score = 50
    is_novel = novelty_score >= novelty_threshold
    summary = "Raw search results. Add ANTHROPIC_API_KEY for Claude to filter to companies only."
    return companies, concepts, novelty_score, is_novel, idea, summary


@router.post("/search", response_model=SearchResult)
async def search_for_similar(request: SearchRequest) -> SearchResult:
    """
    Search for companies and concepts similar to the user's idea (Serper only).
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
        # Step 1: Build search queries (no Claude)
        search_queries = _build_search_queries(
            idea=request.idea,
            clarifications=request.clarifications or {},
        )

        # Step 2: Execute web searches (Serper)
        all_results = []
        for query in search_queries:
            results = await web_search_service.search(query, num_results=10)
            organic_results = results.get("organic", [])
            all_results.extend(organic_results)

        # Step 3: When Claude is available, have it filter search results to companies only
        if not llm_service.demo_mode:
            try:
                analysis = await llm_service.analyze_search_results(
                    idea=request.idea,
                    clarifications=request.clarifications or {},
                    search_results=all_results,
                )
                companies = [
                    CompanyMatch(
                        name=c.get("name", "Unknown")[:200],
                        description=(c.get("description") or "")[:500],
                        url=c.get("url"),
                        similarity_score=c.get("similarity_score", 0),
                        category=c.get("category"),
                    )
                    for c in analysis.get("companies", [])
                ]
                concepts = [
                    RelatedConcept(name=c["name"], relevance=c.get("relevance", ""))
                    for c in analysis.get("related_concepts", [])
                ]
                max_similarity = analysis.get("max_similarity", 0)
                novelty_score = 100 - max_similarity
                is_novel = novelty_score >= settings.novelty_threshold
                refined_idea = analysis.get("refined_idea") or request.idea
                analysis_summary = analysis.get("analysis_summary") or ""
            except Exception as e:
                # Fall back to raw list if Claude fails
                companies, concepts, novelty_score, is_novel, refined_idea, analysis_summary = _raw_results_to_response(
                    all_results, request.idea, settings.novelty_threshold
                )
                analysis_summary = f"Claude analysis failed ({e}); showing raw search results. " + analysis_summary
        else:
            # No Claude key: show raw search list (no company filtering)
            companies, concepts, novelty_score, is_novel, refined_idea, analysis_summary = _raw_results_to_response(
                all_results, request.idea, settings.novelty_threshold
            )

        result = SearchResult(
            id=str(uuid.uuid4()),
            original_idea=request.idea,
            refined_idea=refined_idea,
            companies=companies,
            related_concepts=concepts,
            novelty_score=novelty_score,
            is_novel=is_novel,
            analysis_summary=analysis_summary,
            searched_at=datetime.utcnow(),
        )

        _results_store[result.id] = result
        return result

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}",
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
