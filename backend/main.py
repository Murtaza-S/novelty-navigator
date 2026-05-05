"""Main FastAPI application for Novelty Navigator."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from backend.config import settings
from backend.routes import clarify_router, search_router, mint_router, verify_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler for startup/shutdown events."""
    # Startup
    print(f"Starting {settings.app_name}...")
    print(f"Debug mode: {settings.debug}")
    print(f"Vector search enabled: {settings.enable_vector_search}")
    print(f"Neo network: {settings.neo_network}")

    yield

    # Shutdown
    print("Shutting down...")


app = FastAPI(
    title=settings.app_name,
    description="Discover if your idea is novel and mint proof of originality",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(verify_router)
app.include_router(clarify_router)
app.include_router(search_router)
app.include_router(mint_router)


@app.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "name": settings.app_name,
        "version": "0.1.0",
        "endpoints": {
            "verify": "GET /api/verify - Check env file and API keys",
            "clarify": "POST /api/clarify - Get clarifying questions for an idea",
            "search": "POST /api/search - Search for similar ideas/companies",
            "results": "GET /api/results/{id} - Get search results by ID",
            "mint": "POST /api/mint - Mint NFT proof of idea",
        },
        "config": {
            "novelty_threshold": settings.novelty_threshold,
            "neo_network": settings.neo_network,
            "vector_search_enabled": settings.enable_vector_search,
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
