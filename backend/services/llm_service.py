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
        self.api_key = settings.anthropic_api_key
        self.demo_mode = not bool(self.api_key)
        self.client = None
        self.model = "claude-sonnet-4-20250514"

        if not self.demo_mode:
            try:
                self.client = anthropic.Anthropic(api_key=self.api_key)
            except Exception:
                self.demo_mode = True

    def _get_demo_clarifying_questions(self, idea: str) -> list[ClarifyingQuestion]:
        """Return demo clarifying questions."""
        return [
            ClarifyingQuestion(
                id="q1",
                question="What industry or market is this targeting?",
                options=["B2B SaaS", "Consumer", "Enterprise", "Healthcare", "FinTech", "Web3", "Other"],
                type="select"
            ),
            ClarifyingQuestion(
                id="q2",
                question="Who is your primary target user?",
                options=["Developers", "Business Users", "Consumers", "Enterprises", "Startups"],
                type="select"
            ),
            ClarifyingQuestion(
                id="q3",
                question="What makes your approach unique compared to existing solutions?",
                type="text"
            ),
        ]

    def _get_demo_search_queries(self, idea: str) -> list[str]:
        """Return demo search queries."""
        words = idea.lower().split()[:3]
        base = " ".join(words)
        return [
            f"{base} startups companies",
            f"{base} software tools",
            f"{base} competitors alternatives",
        ]

    def _get_demo_analysis(self, idea: str, clarifications: dict) -> dict:
        """Return demo analysis results."""
        return {
            "companies": [
                {
                    "name": "Demo Competitor 1",
                    "description": "A similar solution in this space (demo data)",
                    "url": "https://example.com",
                    "similarity_score": 45,
                    "category": "Related Product"
                },
                {
                    "name": "Demo Competitor 2",
                    "description": "Another player in the market (demo data)",
                    "url": "https://example.com",
                    "similarity_score": 30,
                    "category": "Indirect Competitor"
                },
            ],
            "related_concepts": [
                {"name": "AI/ML", "relevance": "Core technology"},
                {"name": "Web3", "relevance": "Blockchain integration"},
            ],
            "max_similarity": 45,
            "analysis_summary": "[DEMO MODE] This is sample data. Configure your ANTHROPIC_API_KEY and SERPER_API_KEY in .env for real results.",
            "refined_idea": idea
        }

    async def generate_clarifying_questions(
        self,
        idea: str,
        previous_answers: Optional[dict] = None
    ) -> list[ClarifyingQuestion]:
        """Generate clarifying questions to better understand the idea."""

        # When no Claude key, return static questions (Claude API key commented out for now)
        if self.demo_mode:
            return self._get_demo_clarifying_questions(idea)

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

        try:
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
        except Exception as e:
            raise RuntimeError(f"ANTHROPIC_API_KEY call failed: {e}") from e

    async def generate_search_queries(
        self,
        idea: str,
        clarifications: dict
    ) -> list[str]:
        """Generate optimized search queries based on the idea and clarifications."""

        if self.demo_mode:
            raise RuntimeError(
                "ANTHROPIC_API_KEY is not set or invalid. Set it in .env and ensure it works. "
                "Call GET /api/verify to see exact status."
            )

        prompt = f"""Based on this idea and context, generate 3-5 search queries to find:
1. Existing companies in the same space
2. Similar products or solutions
3. Competitors or alternatives

Idea: "{idea}"
Context: {json.dumps(clarifications, indent=2)}

Return as JSON array of strings, e.g.:
["query 1", "query 2", "query 3"]

Only return valid JSON, no other text."""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=512,
                messages=[{"role": "user", "content": prompt}]
            )
            response_text = message.content[0].text
            return json.loads(response_text)
        except Exception as e:
            raise RuntimeError(f"ANTHROPIC_API_KEY call failed: {e}") from e

    async def analyze_search_results(
        self,
        idea: str,
        clarifications: dict,
        search_results: list[dict]
    ) -> dict:
        """Analyze search results to extract companies, calculate similarity."""

        if self.demo_mode:
            raise RuntimeError(
                "ANTHROPIC_API_KEY is not set or invalid. Set it in .env and ensure it works. "
                "Call GET /api/verify to see exact status."
            )

        # Flatten search results into a readable format
        results_text = ""
        for i, result in enumerate(search_results[:20]):
            title = result.get("title", "")
            snippet = result.get("snippet", "")
            link = result.get("link", "")
            results_text += f"\n{i+1}. {title}\n   {snippet}\n   URL: {link}\n"

        prompt = f"""You are given raw web search results. Your job is to shift through them and output ONLY actual companies or products—not articles, listicles, or generic pages.

Rules:
- Include only entries that are clearly a specific company, product, or service (with a name and what they do).
- Exclude: news articles, "top 10" lists, blog posts, Wikipedia, dictionary pages, or any result that is not about a single company/product.
- For each company: extract the real company/product name, a short description, the URL, and how similar it is to the user's idea (0-100).
- If a result is about a company, use that company's name and describe what they do; do not use the article title as the company name.

USER'S IDEA: "{idea}"
CONTEXT: {json.dumps(clarifications, indent=2)}

RAW SEARCH RESULTS:
{results_text}

Return JSON with:
1. "companies": List of actual companies/products only (name, description, url, similarity_score, category). No generic search hits.
2. "related_concepts": Related technologies or market concepts.
3. "max_similarity": Highest similarity score among the companies (0-100).
4. "analysis_summary": Brief competitive landscape summary.
5. "refined_idea": A clearer one-line version of the user's idea.

Format:
{{
  "companies": [
    {{"name": "Company Name", "description": "What they do", "url": "https://...", "similarity_score": 85, "category": "Direct Competitor"}}
  ],
  "related_concepts": [{{"name": "Concept", "relevance": "How it relates"}}],
  "max_similarity": 85,
  "analysis_summary": "Summary here...",
  "refined_idea": "Refined idea"
}}

Similarity: 90-100 nearly identical, 70-89 direct competitor, 50-69 related, 30-49 tangential, 0-29 different space.
Only return valid JSON, no other text."""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=2048,
                messages=[{"role": "user", "content": prompt}]
            )
            response_text = message.content[0].text
            return json.loads(response_text)
        except Exception as e:
            raise RuntimeError(f"ANTHROPIC_API_KEY call failed: {e}") from e


# Singleton instance
llm_service = LLMService()
