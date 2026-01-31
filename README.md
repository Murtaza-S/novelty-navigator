# Novelty Navigator

Discover if your idea is novel and mint proof of originality on the blockchain.

## Overview

Novelty Navigator helps innovators and entrepreneurs:
1. **Explore** - Enter your idea and answer clarifying questions
2. **Discover** - Find similar companies, products, and concepts via semantic search
3. **Validate** - Get a novelty score based on market similarity
4. **Timestamp** - Mint an NFT proof of originality for novel ideas (70%+ novelty)

## Architecture

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Web UI     │────▶│   Backend    │────▶│   Zilliz     │
│  (Next.js)   │     │   (FastAPI)  │     │  (Phase 2)   │
└──────────────┘     └──────────────┘     └──────────────┘
                            │
              ┌─────────────┼─────────────┐
              ▼             ▼             ▼
        ┌──────────┐  ┌──────────┐  ┌──────────┐
        │  Serper  │  │  Claude  │  │   Neo    │
        │(Web Data)│  │(Analysis)│  │ Testnet  │
        └──────────┘  └──────────┘  └──────────┘
```

## Quick Start

### Backend

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys

# Run the server
uvicorn backend.main:app --reload
```

### API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/clarify` | POST | Get clarifying questions for an idea |
| `/api/search` | POST | Search for similar ideas/companies |
| `/api/results/{id}` | GET | Retrieve search results |
| `/api/mint` | POST | Mint NFT proof of idea |

## Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `ANTHROPIC_API_KEY` | Claude API key | Required |
| `SERPER_API_KEY` | Serper web search API key | Required |
| `NOVELTY_THRESHOLD` | Minimum score for NFT minting | 70 |
| `NEO_NETWORK` | Neo network (testnet/mainnet) | testnet |
| `ENABLE_VECTOR_SEARCH` | Enable Zilliz integration | false |

## Tech Stack

- **Backend**: Python FastAPI
- **LLM**: Claude (Anthropic)
- **Web Search**: Serper API
- **Blockchain**: Neo N3 Testnet
- **Vector DB**: Zilliz (Phase 2)
- **Frontend**: Next.js (coming soon)

## Hackathon

Built for **Scoop AI Hackathon Tokyo Bowl 2026** (Neo × SpoonOS × IFSTAGE)

Theme: AI × Web3

## License

MIT
