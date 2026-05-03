"""Supabase I/O via httpx for leads and activity_log tables."""
import httpx

from .config import SUPABASE_KEY, SUPABASE_URL

_BASE = f"{SUPABASE_URL}/rest/v1"
_HEADERS = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type": "application/json",
}


def save_lead(
    name: str,
    email: str,
    company: str,
    source: str,
    interest: str,
    score: str,
    status: str,
) -> dict:
    """Insert a lead and return the inserted row."""
    try:
        resp = httpx.post(
            f"{_BASE}/leads",
            headers={**_HEADERS, "Prefer": "return=representation"},
            json={
                "name": name,
                "email": email,
                "company": company,
                "source": source,
                "interest": interest,
                "score": score,
                "status": status,
            },
        )
        resp.raise_for_status()
        return resp.json()[0]
    except httpx.HTTPStatusError as e:
        raise RuntimeError(f"Database operation failed (HTTP {e.response.status_code})") from e


def log_activity(lead_id: str, action: str, details: str) -> None:
    """Insert a row into activity_log."""
    try:
        resp = httpx.post(
            f"{_BASE}/activity_log",
            headers={**_HEADERS, "Prefer": "return=representation"},
            json={"lead_id": lead_id, "action": action, "details": details},
        )
        resp.raise_for_status()
    except httpx.HTTPStatusError as e:
        raise RuntimeError(f"Database operation failed (HTTP {e.response.status_code})") from e


def get_leads(score_filter: str | None = None) -> list[dict]:
    """Fetch leads, optionally filtered by score (hot/warm/cold)."""
    params = {}
    if score_filter:
        params["score"] = f"eq.{score_filter}"
    try:
        resp = httpx.get(f"{_BASE}/leads", headers=_HEADERS, params=params)
        resp.raise_for_status()
        return resp.json()
    except httpx.HTTPStatusError as e:
        raise RuntimeError(f"Database operation failed (HTTP {e.response.status_code})") from e


def get_recent_activity(limit: int = 5) -> list[dict]:
    """Fetch the most recent activity_log entries."""
    try:
        resp = httpx.get(
            f"{_BASE}/activity_log",
            headers=_HEADERS,
            params={"order": "created_at.desc", "limit": limit},
        )
        resp.raise_for_status()
        return resp.json()
    except httpx.HTTPStatusError as e:
        raise RuntimeError(f"Database operation failed (HTTP {e.response.status_code})") from e
