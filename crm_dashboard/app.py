"""Flask web app for the Lead Nurture CRM Dashboard."""

from collections import Counter

import httpx
from flask import Flask, render_template

from .config import SUPABASE_KEY, SUPABASE_URL

app = Flask(__name__)

_BASE = f"{SUPABASE_URL}/rest/v1"
_HEADERS = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
}


def _fetch_leads() -> list[dict]:
    """Fetch all leads from Supabase ordered by creation date descending.

    Returns:
        A list of lead dictionaries from the Supabase leads table.

    Raises:
        httpx.HTTPStatusError: If the HTTP request returns an error status.
        httpx.RequestError: If the HTTP request fails.

    Example:
        >>> leads = _fetch_leads()
        >>> print(leads[0]['name'])
    """
    resp = httpx.get(
        f"{_BASE}/leads",
        headers=_HEADERS,
        params={"order": "created_at.desc"},
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()


def _fetch_activity(limit: int = 10) -> list[dict]:
    """Fetch the most recent activity log entries from Supabase.

    Args:
        limit: Maximum number of activity log entries to return. Defaults to 10.

    Returns:
        A list of activity log dictionaries ordered by creation date descending.

    Raises:
        httpx.HTTPStatusError: If the HTTP request returns an error status.
        httpx.RequestError: If the HTTP request fails.

    Example:
        >>> activity = _fetch_activity(limit=5)
        >>> print(activity[0]['action'])
    """
    resp = httpx.get(
        f"{_BASE}/activity_log",
        headers=_HEADERS,
        params={"order": "created_at.desc", "limit": limit},
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()


@app.route("/")
def dashboard() -> str:
    """Render the CRM dashboard with leads, activity, and aggregated stats.

    Fetches leads and activity log from Supabase, aggregates lead counts by
    score and source, and renders the dashboard template with all data.

    Returns:
        Rendered HTML string for the dashboard page.

    Example:
        >>> response = dashboard()
        >>> 'hot_count' in str(response)
        True
    """
    try:
        leads = _fetch_leads()
        activity = _fetch_activity()
    except httpx.HTTPStatusError as e:
        leads, activity = [], []
        app.logger.error("Supabase error: HTTP %s", e.response.status_code)
    except httpx.RequestError as e:
        leads, activity = [], []
        app.logger.error("Supabase request failed: %s", e)

    score_counts = Counter(lead.get("score") for lead in leads)
    source_counts = Counter(lead.get("source") for lead in leads if lead.get("source"))

    return render_template(
        "dashboard.html",
        leads=leads,
        activity=activity,
        hot_count=score_counts.get("hot", 0),
        warm_count=score_counts.get("warm", 0),
        cold_count=score_counts.get("cold", 0),
        total_count=len(leads),
        source_labels=list(source_counts.keys()),
        source_data=list(source_counts.values()),
    )


if __name__ == "__main__":
    app.run(host="localhost", port=8080, debug=True)
