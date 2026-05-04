"""Environment variable configuration for Gemini API and Gmail SMTP."""

import os

from dotenv import load_dotenv

load_dotenv()


def _require(key: str) -> str:
    """Get required environment variable or raise EnvironmentError.

    Args:
        key: The environment variable name.

    Returns:
        The value of the environment variable.

    Raises:
        EnvironmentError: If the variable is not set or is empty.

    Example:
        >>> api_key = _require("GEMINI_API_KEY")
    """
    val = os.getenv(key)
    if not val:
        raise EnvironmentError(f"Missing required environment variable: {key}")
    return val


GEMINI_API_KEY = _require("GEMINI_API_KEY")
GMAIL_USER = _require("GMAIL_USER")
GMAIL_APP_PASSWORD = _require("GMAIL_APP_PASSWORD")
