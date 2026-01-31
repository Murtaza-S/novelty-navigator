"""Configuration for Novelty Navigator backend."""

import os
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # API Keys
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
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
