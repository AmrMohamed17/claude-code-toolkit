"""Environment variable configuration for Gemini API."""

import os

from dotenv import load_dotenv

load_dotenv()


def _require(key: str) -> str:
    """Return env var value or raise a clear error if missing."""
    val = os.getenv(key)
    if not val:
        raise EnvironmentError(f"Missing required environment variable: {key}")
    return val


GEMINI_API_KEY = _require("GEMINI_API_KEY")
