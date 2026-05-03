# Claude Code AI Agent Toolkit

## Project
Collection of AI-powered CLI tools for sales and marketing automation.

## Tech Stack
- Python 3.11
- Supabase
- Gemini API
- Click
- Rich

## Tools
- `lead-scorer` — score and prioritize sales leads
- `email-writer` — generate personalized marketing emails
- `workflow-gen` — generate automation workflows
- `crm-dashboard` — display CRM metrics in the terminal

## Coding Standards
- Type hints on all functions
- Docstrings on all functions and classes
- Use Rich for all terminal output
- Secrets via `.env` only — never hardcode credentials

## Git Workflow
- Descriptive commit messages
- One feature per commit

## Supabase Config
- Project URL and key are in .env
- Tables: leads (id, name, email, company, source, interest, score, status, created_at), activity_log (id, lead_id, action, details, created_at)
- Use httpx for all Supabase API calls, not the supabase SDK
- Always include apikey and Authorization headers

## Error Handling
- Wrap all API calls in try/except
- Show user-friendly error messages with Rich console.print("[red]Error: ...[/red]")
- Never expose API keys in error messages

## Project Structure
- Each tool is a self-contained folder with its own cli.py, README.md
- Shared config loading from root .env
- Entry point for each tool: python -m lead_scorer.cli (etc.)
