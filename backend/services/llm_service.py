"""LLM service using Claude API for analysis."""

import json
import anthropic
from typing import Optional
from backend.config import settings
from backend.models.schemas import (
    ClarifyingQuestion,
    CompanyMatch,
    RelatedConcept,
)


class LLMService:
    """Service for LLM-powered analysis using Claude."""

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = "claude-sonnet-4-20250514"

    async def generate_clarifying_questions(
        self,
        idea: str,
        previous_answers: Optional[dict] = None
    ) -> list[ClarifyingQuestion]:
        """
        Generate clarifying questions to better understand the idea.

        Args:
            idea: The user's initial idea
            previous_answers: Any previous Q&A to build upon

        Returns:
            List of clarifying questions
        """
        context = ""
        if previous_answers:
            context = f"\n\nPrevious answers:\n{json.dumps(previous_answers, indent=2)}"

        prompt = f"""You are helping analyze an idea for novelty and market fit.

The user's idea: "{idea}"{context}

Generate 2-3 clarifying questions to better understand:
1. The target market/industry
2. The unique value proposition
3. The problem being solved

Return as JSON array with this format:
[
  {{
    "id": "q1",
    "question": "What industry or market is this targeting?",
    "options": ["B2B SaaS", "Consumer", "Enterprise", "Healthcare", "FinTech", "Other"],
    "type": "select"
  }},
  {{
    "id": "q2",
    "question": "What specific problem does this solve?",
    "type": "text"
  }}
]

Only return valid JSON, no other text."""

        message = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )

        response_text = message.content[0].text
        questions_data = json.loads(response_text)

        return [
            ClarifyingQuestion(
                id=q["id"],
                question=q["question"],
                options=q.get("options"),
                type=q.get("type", "text")
            )
            for q in questions_data
        ]

    async def generate_search_queries(
        self,
        idea: str,
        clarifications: dict
    ) -> list[str]:
        """
        Generate optimized search queries based on the idea and clarifications.

        Args:
            idea: The user's idea
            clarifications: Answers to clarifying questions

        Returns:
            List of search queries to execute
        """
        prompt = f"""Based on this idea and context, generate 3-5 search queries to find:
1. Existing companies in the same space
2. Similar products or solutions
3. Competitors or alternatives

Idea: "{idea}"
Context: {json.dumps(clarifications, indent=2)}

Return as JSON array of strings, e.g.:
["query 1", "query 2", "query 3"]

Only return valid JSON, no other text."""

        message = self.client.messages.create(
            model=self.model,
            max_tokens=512,
            messages=[{"role": "user", "content": prompt}]
        )

        response_text = message.content[0].text
        return json.loads(response_text)

    async def analyze_search_results(
        self,
        idea: str,
        clarifications: dict,
        search_results: list[dict]
    ) -> dict:
        """
        Analyze search results to extract companies, calculate similarity.

        Args:
            idea: The user's idea
            clarifications: Context from clarifying questions
            search_results: Raw search results from web search

        Returns:
            Analyzed results with companies, concepts, and scores
        """
        # Flatten search results into a readable format
        results_text = ""
        for i, result in enumerate(search_results[:20]):  # Limit to 20 results
            title = result.get("title", "")
            snippet = result.get("snippet", "")
            link = result.get("link", "")
            results_text += f"\n{i+1}. {title}\n   {snippet}\n   URL: {link}\n"

        prompt = f"""Analyze these search results to find companies/products similar to the user's idea.

USER'S IDEA: "{idea}"
CONTEXT: {json.dumps(clarifications, indent=2)}

SEARCH RESULTS:
{results_text}

Analyze and return JSON with:
1. "companies": List of relevant companies/products found, with similarity scores (0-100)
2. "related_concepts": Related technologies or concepts
3. "max_similarity": The highest similarity score found (0-100)
4. "analysis_summary": Brief analysis of the competitive landscape
5. "refined_idea": A clearer version of the user's idea based on context

Format:
{{
  "companies": [
    {{"name": "Company Name", "description": "What they do", "url": "https://...", "similarity_score": 85, "category": "Direct Competitor"}},
  ],
  "related_concepts": [
    {{"name": "Concept", "relevance": "How it relates"}}
  ],
  "max_similarity": 85,
  "analysis_summary": "Analysis text here...",
  "refined_idea": "Refined version of the idea"
}}

Be accurate with similarity scores:
- 90-100: Nearly identical solution exists
- 70-89: Very similar, direct competitor
- 50-69: Related but different approach
- 30-49: Tangentially related
- 0-29: Different space

Only return valid JSON, no other text."""

        message = self.client.messages.create(
            model=self.model,
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}]
        )

        response_text = message.content[0].text
        return json.loads(response_text)


# Singleton instance
llm_service = LLMService()
