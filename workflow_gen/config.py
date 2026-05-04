"""Environment variable configuration for Gemini API."""

import os

from dotenv import load_dotenv

load_dotenv()


def _require(key: str) -> str:
    """Return env var value or raise a clear error if missing.

    Args:
        key: Name of the environment variable.

    Returns:
        The environment variable value as a string.

    Raises:
        EnvironmentError: If the environment variable is not set or empty.

    Example:
        >>> api_key = _require("GEMINI_API_KEY")
    """
    val = os.getenv(key)
    if not val:
        raise EnvironmentError(f"Missing required environment variable: {key}")
    return val


GEMINI_API_KEY = _require("GEMINI_API_KEY")
