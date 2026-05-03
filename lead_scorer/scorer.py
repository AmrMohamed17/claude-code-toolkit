import json
import re

import httpx

from .config import GEMINI_API_KEY

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"


def score_lead(name: str, email: str, company: str, source: str, interest: str) -> dict:
    """Score a lead as hot/warm/cold using Gemini. Returns dict with score and reason."""
    prompt = (
        "Score this sales lead as hot, warm, or cold.\n\n"
        f"Name: {name}\nEmail: {email}\nCompany: {company}\n"
        f"Source: {source}\nInterest: {interest}\n\n"
        'Respond with JSON only: {"score": "hot|warm|cold", "reason": "brief reason under 20 words"}'
    )
    try:
        resp = httpx.post(
            GEMINI_URL,
            params={"key": GEMINI_API_KEY},
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=30,
        )
        resp.raise_for_status()
        text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            raise ValueError("No JSON found in Gemini response")
        return json.loads(match.group())
    except httpx.HTTPStatusError as e:
        raise RuntimeError(f"Gemini API error {e.response.status_code}") from e
    except (KeyError, json.JSONDecodeError, ValueError) as e:
        raise RuntimeError(f"Failed to parse Gemini response: {e}") from e
