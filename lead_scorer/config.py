"""Environment variable configuration for Supabase and Gemini API."""
import os
from dotenv import load_dotenv

load_dotenv()


def _require(key: str) -> str:
    """Return env var value or raise a clear error if missing."""
    val = os.getenv(key)
    if not val:
        raise EnvironmentError(f"Missing required environment variable: {key}")
    return val


SUPABASE_URL = _require("SUPABASE_URL")
SUPABASE_KEY = _require("SUPABASE_KEY")
GEMINI_API_KEY = _require("GEMINI_API_KEY")
