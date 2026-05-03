# lead_scorer

AI-powered CLI tool for scoring sales leads using the Gemini API and storing results in Supabase.

## Overview

`lead_scorer` is a self-contained Python package that automates lead scoring. It integrates with the Gemini API to intelligently classify leads as hot, warm, or cold, and persists all data to Supabase with activity tracking.

**Key Features:**
- Score leads using Gemini 2.5-flash AI model
- List and filter leads by score
- View lead statistics and recent activity
- Automatic activity logging for audit trails
- Input sanitization and error handling

## Installation

```bash
pip install -r requirements.txt
cp .env.example .env
# Fill in SUPABASE_URL, SUPABASE_KEY, GEMINI_API_KEY
```

## Quick Start

### Score a single lead
```bash
python -m lead_scorer.cli score \
  --name "Jane Doe" \
  --email "jane@example.com" \
  --company "Acme Corp" \
  --source "linkedin" \
  --interest "workflow automation"
```

### List all leads
```bash
python -m lead_scorer.cli list
```

### Filter by score
```bash
python -m lead_scorer.cli list --score hot
```

### View statistics
```bash
python -m lead_scorer.cli stats
```

## Module Structure

### `config.py`
Loads environment variables with fail-fast validation.

**Functions:**
- `_require(key: str) -> str`: Fetch an env var or raise `EnvironmentError` if missing.

**Module-level constants:**
- `SUPABASE_URL`, `SUPABASE_KEY`, `GEMINI_API_KEY`: Loaded from `.env` on import.

### `database.py`
Handles all Supabase I/O via httpx. Follows PostgREST conventions and includes proper headers for authentication.

**Functions:**

- `save_lead(name: str, email: str, company: str, source: str, interest: str, score: str, status: str) -> dict`
  - Inserts a lead into the `leads` table and returns the inserted row.
  - Args: Lead attributes (name, email, company, source, interest), score (hot/warm/cold), status.
  - Returns: Dict with full lead record including id and timestamps.
  - Raises: `RuntimeError` on HTTP failure.

- `log_activity(lead_id: str, action: str, details: str) -> None`
  - Inserts a row into the `activity_log` table for audit trails.
  - Args: lead_id, action (e.g., "scored"), details (human-readable context).
  - Raises: `RuntimeError` on HTTP failure.

- `get_leads(score_filter: str | None = None) -> list[dict]`
  - Fetches all leads, optionally filtered by score.
  - Args: score_filter (optional: "hot", "warm", or "cold").
  - Returns: List of lead dicts.
  - Raises: `RuntimeError` on HTTP failure.

- `get_recent_activity(limit: int = 5) -> list[dict]`
  - Fetches the most recent activity_log entries.
  - Args: limit (default 5).
  - Returns: List of activity dicts sorted by created_at descending.
  - Raises: `RuntimeError` on HTTP failure.

### `scorer.py`
Integrates with the Gemini API to score leads. Parses JSON responses and sanitizes all inputs.

**Functions:**

- `_sanitize(value: str, max_length: int) -> str`
  - Helper: strips whitespace, removes control characters, and truncates to max_length.
  - Args: value (string to clean), max_length (character limit).
  - Returns: Sanitized string.

- `score_lead(name: str, email: str, company: str, source: str, interest: str) -> dict`
  - Sends a prompt to Gemini 2.5-flash and returns a score and reason.
  - Args: Lead attributes (all strings, auto-sanitized internally).
  - Returns: Dict with keys `score` (str: "hot"/"warm"/"cold") and `reason` (str: brief explanation).
  - Raises: `RuntimeError` on Gemini API failure or JSON parse error.

### `cli.py`
Click CLI group with three commands. Catches `RuntimeError` from lower layers and displays formatted output via Rich.

**Commands:**

- `score --name TEXT --email TEXT --company TEXT --source TEXT --interest TEXT`
  - Scores a lead with Gemini, saves to Supabase, logs activity, and displays the result in a colored panel.

- `list [--score TEXT]`
  - Displays all leads (or filtered by score) in a formatted table with ID, name, company, source, score (color-coded), status, and created date.

- `stats`
  - Shows three tables: leads grouped by score (hot/warm/cold), leads grouped by source, and 5 recent activity log entries.

## Database Schema

The `leads` table has these columns:
- `id`: UUID (primary key)
- `name`, `email`, `company`, `source`, `interest`: Text fields
- `score`: Enum (hot, warm, cold)
- `status`: Text (e.g., "new", "contacted", "qualified")
- `created_at`: Timestamp

The `activity_log` table has:
- `id`: UUID (primary key)
- `lead_id`: Foreign key to `leads.id`
- `action`: Text (e.g., "scored", "contacted")
- `details`: Text
- `created_at`: Timestamp

## Error Handling

All database and API errors are caught in lower layers and re-raised as `RuntimeError` with a user-friendly message. The CLI layer catches these and displays them in red.

## Color Codes

Score colors in output:
- `hot` → red
- `warm` → yellow
- `cold` → blue

## Example Workflow

```bash
# Score a new inbound lead from LinkedIn
python -m lead_scorer.cli score \
  --name "John Smith" \
  --email "john@techcorp.io" \
  --company "TechCorp" \
  --source "linkedin" \
  --interest "Sales pipeline automation for enterprise teams"

# List all hot leads
python -m lead_scorer.cli list --score hot

# View overview of all leads and recent activity
python -m lead_scorer.cli stats
```
