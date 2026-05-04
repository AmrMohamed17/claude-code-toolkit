"""Gemini API integration for generating personalized sales emails."""

import json
import re

import httpx

from .config import GEMINI_API_KEY

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"

TONES = ("professional", "casual", "urgent")


def _sanitize(value: str, max_length: int) -> str:
    """Sanitize user input by stripping, removing control chars, and truncating.

    Args:
        value: The string to sanitize.
        max_length: Maximum length of the output.

    Returns:
        Sanitized string.

    Example:
        >>> _sanitize("Hello\\x00World", 5)
        'Hello'
    """
    value = value.strip().replace("\n", " ").replace("\r", " ")
    return re.sub(r"[\x00-\x1f\x7f]", " ", value)[:max_length]


def generate_email(name: str, company: str, interest: str, tone: str) -> dict:
    """Generate a personalized sales email via Gemini API.

    Args:
        name: Recipient's full name.
        company: Recipient's company.
        interest: What the lead is interested in.
        tone: Email tone ('professional', 'casual', or 'urgent'). Defaults to 'professional'.

    Returns:
        Dict with 'subject' and 'body' keys containing the generated email.

    Raises:
        RuntimeError: If Gemini API call fails or response cannot be parsed.

    Example:
        >>> email = generate_email("Jane", "Acme Corp", "automation", "professional")
        >>> print(email['subject'])
    """
    name = _sanitize(name, 100)
    company = _sanitize(company, 100)
    interest = _sanitize(interest, 500)
    tone = tone if tone in TONES else "professional"

    tone_guidance = {
        "professional": "formal and polished, suitable for enterprise decision-makers",
        "casual": "friendly and conversational, like a warm peer-to-peer message",
        "urgent": "direct and time-sensitive, highlighting immediate value and a clear call to action",
    }[tone]

    prompt = (
        "You are a copywriter at a marketing automation agency. Write a personalized outbound sales email.\n\n"
        f"Recipient name: {name}\n"
        f"Recipient company: {company}\n"
        f"Their specific interest: {interest}\n"
        f"Tone: {tone_guidance}\n\n"
        "Requirements:\n"
        "- Reference the recipient's specific interest naturally in the body\n"
        "- Keep the body under 150 words\n"
        "- Do not use placeholder text like [Your Name] — sign off as 'The Team at AutoFlow'\n"
        'Respond with JSON only: {"subject": "...", "body": "..."}'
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
