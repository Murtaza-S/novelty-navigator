"""Configuration for Novelty Navigator backend.

All keys and settings are loaded from the project's .env file (project root).
Services use this single `settings` instance; no other env loading.
"""

from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Optional

# Project root: directory containing .env (parent of backend/, or CWD)
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
_ENV_FILE = _PROJECT_ROOT / ".env"


class Settings(BaseSettings):
    """Application settings loaded from .env at project root."""

    # API Keys (from .env)
    anthropic_api_key: str = ""
    serper_api_key: str = ""

    # Feature Flags
    enable_vector_search: bool = False  # Toggle for Zilliz integration (Phase 2)

    # Zilliz Settings (Phase 2)
    zilliz_uri: Optional[str] = None
    zilliz_token: Optional[str] = None

    # Neo Blockchain Settings
    neo_network: str = "testnet"  # testnet or mainnet
    neo_rpc_url: str = "https://testnet1.neo.coz.io:443"

    # Novelty Settings
    novelty_threshold: int = 70  # Minimum score to suggest NFT minting

    # App Settings
    app_name: str = "Novelty Navigator"
    debug: bool = True

    class Config:
        env_file: str = str(_ENV_FILE)
        env_file_encoding: str = "utf-8"


settings = Settings()
