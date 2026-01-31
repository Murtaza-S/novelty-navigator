"""Pydantic models for API requests and responses."""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# === Request Models ===

class IdeaInput(BaseModel):
    """Initial idea input from user."""
    idea: str = Field(..., description="The user's idea or concept to analyze")
    context: Optional[str] = Field(None, description="Additional context provided by user")


class ClarifyRequest(BaseModel):
    """Request for clarifying questions."""
    idea: str = Field(..., description="The user's idea")
    answers: Optional[dict] = Field(None, description="Previous answers to clarifying questions")


class SearchRequest(BaseModel):
    """Request to perform semantic search."""
    idea: str = Field(..., description="The refined idea after clarification")
    clarifications: dict = Field(default_factory=dict, description="Answers to clarifying questions")


class MintRequest(BaseModel):
    """Request to mint NFT proof of idea."""
    idea: str = Field(..., description="The idea to mint")
    novelty_score: float = Field(..., ge=0, le=100, description="Calculated novelty score")
    search_results_hash: str = Field(..., description="Hash of the search results")
    wallet_address: str = Field(..., description="User's Neo wallet address")


# === Response Models ===

class ClarifyingQuestion(BaseModel):
    """A single clarifying question."""
    id: str
    question: str
    options: Optional[list[str]] = None  # If multiple choice
    type: str = "text"  # text, select, multiselect


class ClarifyResponse(BaseModel):
    """Response with clarifying questions."""
    questions: list[ClarifyingQuestion]
    refined_idea: Optional[str] = None


class CompanyMatch(BaseModel):
    """A matching company/product found in search."""
    name: str
    description: str
    url: Optional[str] = None
    similarity_score: float = Field(..., ge=0, le=100)
    category: Optional[str] = None


class RelatedConcept(BaseModel):
    """A related concept or technology."""
    name: str
    relevance: str  # How it relates to the idea


class SearchResult(BaseModel):
    """Complete search results."""
    id: str
    original_idea: str
    refined_idea: str
    companies: list[CompanyMatch]
    related_concepts: list[RelatedConcept]
    novelty_score: float = Field(..., ge=0, le=100)
    is_novel: bool  # True if novelty_score >= threshold
    analysis_summary: str
    searched_at: datetime


class MintResponse(BaseModel):
    """Response after minting NFT."""
    success: bool
    transaction_hash: Optional[str] = None
    nft_id: Optional[str] = None
    explorer_url: Optional[str] = None
    error: Optional[str] = None


class NFTMetadata(BaseModel):
    """Metadata stored with the NFT."""
    name: str
    description: str
    timestamp: datetime
    novelty_score: float
    search_results_hash: str
    creator: str
    idea_hash: str
