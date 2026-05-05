"""Verification service: check env file and API keys before running clarify/search."""

import os
import httpx
# --- Claude API key check commented out for now; search uses Serper only ---
# import asyncio
# import anthropic
from typing import TypedDict
from backend.config import settings


class ServiceStatus(TypedDict):
    configured: bool
    working: bool
    error: str | None


class ReadinessResult(TypedDict):
    ready: bool
    message: str
    env_file_loaded: bool
    env_file_path: str
    services: dict[str, ServiceStatus]


def _env_file_info() -> tuple[bool, str]:
    """Check if .env file exists. Returns (loaded, path)."""
    for path in (".env", "backend/.env"):
        if os.path.isfile(path):
            return True, path
    return False, ".env"


async def check_readiness() -> ReadinessResult:
    """
    Verify that required config is loaded and API keys work.
    For now only Serper is required; Claude/Anthropic is commented out.
    """
    env_loaded, env_path = _env_file_info()
    results: dict[str, ServiceStatus] = {
        # "anthropic": {"configured": False, "working": False, "error": None},  # commented out
        "serper": {"configured": False, "working": False, "error": None},
    }

    failures: list[str] = []

    if not env_loaded:
        failures.append(f"Env file not found at {env_path} (copy .env.example to .env and add your keys)")

    # --- Claude/Anthropic API key: commented out for now (search is Serper-only) ---
    # key_anthropic = getattr(settings, "anthropic_api_key", None) or ""
    # if not key_anthropic or not key_anthropic.strip():
    #     results["anthropic"]["error"] = "ANTHROPIC_API_KEY not set (add to .env or environment)"
    #     ...
    # else:
    #     results["anthropic"]["configured"] = True
    #     try:
    #         def _anthropic_check(): ...
    #         message = await asyncio.to_thread(_anthropic_check)
    #         ...

    # --- Serper ---
    key_serper = getattr(settings, "serper_api_key", None) or ""
    if not key_serper or not key_serper.strip():
        results["serper"]["error"] = "SERPER_API_KEY not set (add to .env or environment)"
        if env_loaded:
            failures.append("SERPER_API_KEY is missing or empty in .env")
        else:
            failures.append("SERPER_API_KEY not set (no .env or key not in .env)")
    else:
        results["serper"]["configured"] = True
        try:
            async with httpx.AsyncClient() as client:
                r = await client.post(
                    "https://google.serper.dev/search",
                    headers={
                        "X-API-KEY": key_serper.strip(),
                        "Content-Type": "application/json",
                    },
                    json={"q": "test", "num": 1},
                    timeout=10.0,
                )
                if r.status_code == 200:
                    results["serper"]["working"] = True
                else:
                    results["serper"]["error"] = f"HTTP {r.status_code}"
                    failures.append(f"SERPER_API_KEY failed: HTTP {r.status_code}")
        except Exception as e:
            err = str(e).strip()[:200]
            results["serper"]["error"] = err
            failures.append(f"SERPER_API_KEY failed: {err}")

    all_working = results["serper"]["working"]  # Only Serper required for now
    if all_working:
        message = "All APIs working"
    else:
        message = " — ".join(failures) if failures else "Configuration incomplete"

    return {
        "ready": all_working,
        "message": message,
        "env_file_loaded": env_loaded,
        "env_file_path": env_path,
        "services": results,
    }
