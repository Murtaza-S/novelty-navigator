"""Routes package."""

from .clarify import router as clarify_router
from .search import router as search_router
from .mint import router as mint_router

__all__ = [
    "clarify_router",
    "search_router",
    "mint_router",
]
