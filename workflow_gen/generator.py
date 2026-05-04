"""Gemini API integration for generating n8n workflow JSON from plain English descriptions."""

import json
import re

import httpx

from .config import GEMINI_API_KEY

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"

_EXAMPLE_WEBHOOK_EMAIL = {
    "name": "Webhook to Email Notification",
    "nodes": [
        {
            "id": "1",
            "name": "Webhook",
            "type": "n8n-nodes-base.webhook",
            "position": [250, 300],
            "parameters": {"path": "notify", "httpMethod": "POST"},
        },
        {
            "id": "2",
            "name": "Send Email",
            "type": "n8n-nodes-base.emailSend",
            "position": [500, 300],
            "parameters": {
                "toEmail": "team@example.com",
                "subject": "New notification received",
                "text": "={{ $json.message }}",
            },
        },
    ],
    "connections": {
        "Webhook": {"main": [[{"node": "Send Email", "type": "main", "index": 0}]]}
    },
    "active": False,
    "settings": {},
}

_EXAMPLE_SCHEDULE_SLACK = {
    "name": "Daily Report to Slack",
    "nodes": [
        {
            "id": "1",
            "name": "Schedule Trigger",
            "type": "n8n-nodes-base.scheduleTrigger",
            "position": [250, 300],
            "parameters": {
                "rule": {"interval": [{"field": "days", "daysInterval": 1}]}
            },
        },
        {
            "id": "2",
            "name": "Fetch Report Data",
            "type": "n8n-nodes-base.httpRequest",
            "position": [500, 300],
            "parameters": {"url": "https://api.example.com/report", "method": "GET"},
        },
        {
            "id": "3",
            "name": "Slack",
            "type": "n8n-nodes-base.slack",
            "position": [750, 300],
            "parameters": {
                "operation": "postMessage",
                "channel": "#reports",
                "text": "Daily report: {{ $json.summary }}",
            },
        },
    ],
    "connections": {
        "Schedule Trigger": {
            "main": [[{"node": "Fetch Report Data", "type": "main", "index": 0}]]
        },
        "Fetch Report Data": {
            "main": [[{"node": "Slack", "type": "main", "index": 0}]]
        },
    },
    "active": False,
    "settings": {},
}


def _sanitize(value: str, max_length: int) -> str:
    """Strip whitespace, remove control characters, and truncate to max_length.

    Args:
        value: The string to sanitize.
        max_length: Maximum allowed length after sanitization.

    Returns:
        Sanitized string with whitespace trimmed, newlines replaced, and control characters removed.

    Example:
        >>> _sanitize("  hello\\nworld\\x00  ", 20)
        'hello world '
    """
    value = value.strip().replace("\n", " ").replace("\r", " ")
    return re.sub(r"[\x00-\x1f\x7f]", " ", value)[:max_length]


def generate_workflow(description: str) -> dict:
    """Generate an n8n workflow JSON from a plain English description.

    Args:
        description: Plain English description of the automation to build.

    Returns:
        Dict representing a valid n8n workflow that can be imported directly.

    Raises:
        RuntimeError: If the Gemini API call fails or the response cannot be parsed.

    Example:
        >>> wf = generate_workflow("Send a Slack message when a webhook is received")
        >>> print(wf["name"])
    """
    description = _sanitize(description, 1000)

    prompt = (
        "You are an n8n workflow expert. Generate a valid n8n workflow JSON for the following automation.\n\n"
        "Here are two reference examples of valid n8n workflow JSON:\n\n"
        f"Example 1:\n{json.dumps(_EXAMPLE_WEBHOOK_EMAIL, indent=2)}\n\n"
        f"Example 2:\n{json.dumps(_EXAMPLE_SCHEDULE_SLACK, indent=2)}\n\n"
        "Rules:\n"
        "- Every node must have: id (unique string), name, type, position ([x, y] array), parameters (object)\n"
        "- connections maps source node name to its output edges\n"
        "- Use realistic n8n node types (e.g. n8n-nodes-base.webhook, n8n-nodes-base.httpRequest,\n"
        "  n8n-nodes-base.slack, n8n-nodes-base.emailSend, n8n-nodes-base.scheduleTrigger,\n"
        "  n8n-nodes-base.set, n8n-nodes-base.if, n8n-nodes-base.code)\n"
        "- Space nodes horizontally by 250px starting at x=250, y=300\n"
        "- Set active to false\n"
        "- Give the workflow a clear, descriptive name\n\n"
        f"Automation to build: {description}\n\n"
        "Respond with the workflow JSON only — no markdown, no explanation."
    )

    try:
        resp = httpx.post(
            GEMINI_URL,
            headers={"x-goog-api-key": GEMINI_API_KEY},
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=60,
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
        raise RuntimeError("Failed to parse Gemini response as workflow JSON") from e
