"""Gemini API integration for lead scoring with JSON response parsing."""
import json
import re

import httpx

from .config import GEMINI_API_KEY

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"


def _sanitize(value: str, max_length: int) -> str:
    """Strip whitespace, remove control characters, and truncate to max_length."""
    return re.sub(r"[\x00-\x1f\x7f]", " ", value.strip())[:max_length]


def score_lead(name: str, email: str, company: str, source: str, interest: str) -> dict:
    """Score a lead as hot/warm/cold using Gemini. Returns dict with score and reason."""
    name = _sanitize(name, 100)
    email = _sanitize(email, 254)
    company = _sanitize(company, 100)
    source = _sanitize(source, 50)
    interest = _sanitize(interest, 500)

    prompt = (
        "Score this sales lead as hot, warm, or cold.\n\n"
        f"Name: {name}\nEmail: {email}\nCompany: {company}\n"
        f"Source: {source}\nInterest: {interest}\n\n"
        'Respond with JSON only: {"score": "hot|warm|cold", "reason": "brief reason under 20 words"}'
    )
    try:
        resp = httpx.post(
            GEMINI_URL,
            headers={"x-goog-api-key": GEMINI_API_KEY},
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
        raise RuntimeError(f"Gemini API error (HTTP {e.response.status_code})") from e
    except (KeyError, json.JSONDecodeError, ValueError) as e:
        raise RuntimeError("Failed to parse Gemini response") from e
