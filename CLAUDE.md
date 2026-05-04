# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project
Collection of AI-powered CLI tools for sales and marketing automation. Built with Python 3.11, Click, Rich, Supabase (via httpx), and the Gemini API.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env  # fill in real values
```

## Running Tools

```bash
# lead_scorer (only fully-built tool so far)
python -m lead_scorer.cli score --name "Jane" --email "j@co.com" --company "Co" --source "linkedin" --interest "automation"
python -m lead_scorer.cli list
python -m lead_scorer.cli list --score hot
python -m lead_scorer.cli stats
```

## Architecture

Each tool is a self-contained Python package with this internal structure:
- `config.py` — loads `.env` via `python-dotenv`; module-level constants fail fast with `EnvironmentError` if a var is missing
- `database.py` — all Supabase I/O via `httpx`; no Supabase SDK
- `scorer.py` (or equivalent AI module) — calls Gemini API, parses JSON from response with `re.search`
- `cli.py` — Click group with commands; all output via Rich; catches `RuntimeError` from lower layers

**Data flow:** `cli.py` → `scorer.py` (Gemini) + `database.py` (Supabase) ← `config.py`

### Supabase (PostgREST) patterns

```python
# Write — always include Prefer header to get the inserted row back
httpx.post(f"{_BASE}/leads", headers={**_HEADERS, "Prefer": "return=representation"}, json={...})

# Read with filter
httpx.get(f"{_BASE}/leads", headers=_HEADERS, params={"score": "eq.hot"})

# Read ordered + limited
httpx.get(f"{_BASE}/activity_log", headers=_HEADERS, params={"order": "created_at.desc", "limit": 5})
```

`_HEADERS` must always include `apikey` and `Authorization: Bearer <key>`.

### Gemini API pattern

POST to `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent` with header `x-goog-api-key: {GEMINI_API_KEY}` and body `{"contents": [{"parts": [{"text": prompt}]}]}`. Extract JSON from the response text with `re.search(r"\{.*\}", text, re.DOTALL)` — Gemini may wrap the JSON in markdown fences. Always sanitize user inputs before embedding in prompts: strip whitespace, remove control characters (`re.sub(r"[\x00-\x1f\x7f]", " ", value.strip())`), and truncate to safe lengths.

## Supabase Schema

- `leads`: id, name, email, company, source, interest, score (hot/warm/cold), status, created_at
- `activity_log`: id, lead_id, action, details, created_at

## Naming Convention

Tool folder names must use underscores (`lead_scorer/`), not hyphens, to be importable as Python packages. `email-writer/`, `workflow-gen/`, and `crm-dashboard/` are stubs that still need to be renamed and built out following the `lead_scorer` pattern.

## Coding Standards

- Type hints on all functions
- Docstrings on all functions and classes
- Rich for all terminal output; score colors: hot=red, warm=yellow, cold=blue
- Raise `RuntimeError` from `database.py` and AI modules; catch only in `cli.py`

## Hooks (configured in `.claude/settings.json`)

- **PostToolUse**: black auto-formats any `.py` file after every Edit or Write — no need to run black manually.
- **PreToolUse**: edits to `.env` are blocked by policy; update `.env` manually in the terminal instead.
