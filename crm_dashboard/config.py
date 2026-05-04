"""Environment variable configuration for Supabase."""

import os

from dotenv import load_dotenv

load_dotenv()


def _require(key: str) -> str:
    """Retrieve an environment variable or raise an error if missing.

    Args:
        key: The name of the environment variable to retrieve.

    Returns:
        The value of the environment variable.

    Raises:
        EnvironmentError: If the environment variable is not set.

    Example:
        >>> supabase_url = _require("SUPABASE_URL")
    """
    val = os.getenv(key)
    if not val:
        raise EnvironmentError(f"Missing required environment variable: {key}")
    return val


SUPABASE_URL = _require("SUPABASE_URL")
SUPABASE_KEY = _require("SUPABASE_KEY")
