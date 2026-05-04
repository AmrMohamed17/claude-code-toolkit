# Claude Code Toolkit

AI-powered CLI toolkit for sales and marketing automation — built entirely with [Claude Code](https://claude.ai/code).

---

## What This Is

A collection of four production-ready Python tools that automate common sales and marketing workflows using the Gemini API and Supabase. Every line of code — architecture, implementation, tests, docs, and Git history — was written by Claude Code through a series of natural language conversations.

### The Four Tools

| Tool | Type | What It Does |
|------|------|--------------|
| `lead_scorer` | CLI | Scores inbound leads as hot/warm/cold using Gemini AI; saves leads and activity to Supabase |
| `email_writer` | CLI | Generates personalized sales emails with Gemini; sends via Gmail SMTP with three built-in tone modes |
| `workflow_gen` | CLI | Converts plain English automation descriptions into valid n8n workflow JSON; includes a validator |
| `crm_dashboard` | Web app | Flask dashboard showing live lead data, KPI cards, activity feed, and a source breakdown chart |

All four tools share the same Supabase database (`leads` + `activity_log` tables), so scoring a lead, sending them an email, and viewing them in the dashboard are all connected in real time.

---

## How It Was Built — Claude Code Features Used

This project was used as a hands-on exercise in Claude Code's full feature set. Here's what was used and why:

### CLAUDE.md
A `CLAUDE.md` file at the repo root gives Claude persistent project context — architecture conventions, Supabase patterns, naming rules, coding standards, and the Gemini API contract. Every new conversation starts with Claude already knowing the codebase shape, so no re-explaining is needed.

### Subagents
Complex, multi-step tasks (like building a full tool from scratch) were delegated to subagents — parallel Claude instances that handle research, implementation, and validation independently, then report back. This kept the main conversation clean and let multiple parts of a tool be built simultaneously.

### Hooks
Two hooks are configured in `.claude/settings.json`:

- **PostToolUse hook** — runs `black` automatically on every `.py` file after any Edit or Write. Code is always formatted; no need to run black manually.
- **PreToolUse hook** — blocks any edits to `.env` by policy, preventing accidental credential exposure. Env changes must be made manually in the terminal.

### Skills
Built-in Claude Code skills were invoked during development:
- `/security-review` — audited all tools for prompt injection, API key exposure, and input sanitization before finalizing
- `/simplify` — reviewed changed code for unnecessary complexity after each tool was built
- `/fewer-permission-prompts` — scanned transcripts and added tool allowlists to reduce repetitive permission prompts

### MCP (Model Context Protocol)
The GitHub MCP server was used to manage the repository entirely from within Claude Code — creating the repo, pushing code, and managing history without leaving the terminal.

---

## Setup

```bash
git clone https://github.com/AmrMohamed17/claude-code-toolkit.git
cd claude-code-toolkit
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` with your credentials:

```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_supabase_anon_key
GEMINI_API_KEY=your_gemini_api_key
GMAIL_USER=you@gmail.com
GMAIL_APP_PASSWORD=your_gmail_app_password   # email_writer only
```

### Supabase Schema

Run this once in your Supabase SQL editor:

```sql
create table leads (
  id         uuid primary key default gen_random_uuid(),
  name       text,
  email      text,
  company    text,
  source     text,
  interest   text,
  score      text,        -- hot | warm | cold
  status     text,
  created_at timestamptz default now()
);

create table activity_log (
  id         uuid primary key default gen_random_uuid(),
  lead_id    uuid references leads(id),
  action     text,
  details    text,
  created_at timestamptz default now()
);
```

---

## Usage

### lead_scorer

Score a new lead — Gemini evaluates the inputs and returns `hot`, `warm`, or `cold` with a reason:

```bash
python -m lead_scorer.cli score \
  --name "Jane Doe" --email "jane@acme.com" \
  --company "Acme Corp" --source "linkedin" \
  --interest "workflow automation"
```

View all leads (optionally filter by score):

```bash
python -m lead_scorer.cli list --score hot
```

See aggregated stats by score and source:

```bash
python -m lead_scorer.cli stats
```

---

### email_writer

Generate a personalized email with Gemini (choose tone: `professional`, `casual`, or `urgent`):

```bash
python -m email_writer.cli generate \
  --name "Jane" --company "Acme Corp" \
  --interest "marketing automation" --tone professional
```

Send a Gemini-generated email via Gmail:

```bash
python -m email_writer.cli send \
  --to "jane@acme.com" --name "Jane" \
  --company "Acme Corp" --interest "automation" --tone casual
```

Send a built-in template (`intro`, `follow_up`, or `nurture`) without calling Gemini:

```bash
python -m email_writer.cli send-test \
  --to "jane@acme.com" --template intro \
  --name "Jane" --company "Acme Corp" --interest "automation"
```

---

### workflow_gen

Generate an n8n workflow JSON from a plain English description:

```bash
python -m workflow_gen.cli generate "Every hour check Stripe for failed payments and alert Slack"
```

Validate an existing workflow file:

```bash
python -m workflow_gen.cli validate my_workflow.json
```

Browse built-in workflow pattern templates:

```bash
python -m workflow_gen.cli templates
```

---

### crm_dashboard

Start the web dashboard — opens at `http://localhost:8080`:

```bash
python -m crm_dashboard.app
```

Displays live data from Supabase: KPI score cards, a full leads table, a recent activity feed, and a Chart.js bar chart of leads by source.

---

## Architecture

Every tool is a self-contained Python package with the same internal structure:

```
config.py        loads .env via python-dotenv; fails fast with EnvironmentError
database.py      all Supabase I/O via raw httpx (no SDK); raises RuntimeError on failure
scorer.py /
writer.py /
generator.py     calls Gemini 2.5 Flash; extracts JSON from response; raises RuntimeError on failure
cli.py           Click command group; all output via Rich; catches RuntimeError from lower layers
```

The data flow is: `cli.py` → AI module (Gemini) + `database.py` (Supabase) ← `config.py`.

All four tools read from and write to the **same Supabase project**. A lead scored by `lead_scorer`, emailed by `email_writer`, and visible in `crm_dashboard` are all the same database row.

```
lead_scorer  ──┐
email_writer ──┼──► Supabase (leads + activity_log) ◄── crm_dashboard
workflow_gen ──┘
```

### Design Decisions

- **No Supabase SDK** — raw `httpx` against the PostgREST API keeps the dependency footprint minimal
- **Gemini 2.5 Flash** — fast and cost-effective for all three AI tasks (scoring, writing, generating)
- **JSON extraction via regex** — Gemini sometimes wraps responses in markdown fences; `re.search(r"\{.*\}", text, re.DOTALL)` handles both cases
- **Input sanitization** — every user input is stripped, control-character-cleaned, and truncated before going into a prompt
- **RuntimeError boundary** — lower layers raise, only `cli.py` catches; keeps error handling in one place per tool

---

## Project Structure

```
claude-code-toolkit/
├── lead_scorer/
│   ├── cli.py          # score, list, stats
│   ├── scorer.py       # Gemini integration
│   ├── database.py     # Supabase I/O
│   └── config.py
├── email_writer/
│   ├── cli.py          # generate, templates, send-test, send
│   ├── writer.py       # Gemini integration
│   ├── templates.py    # intro / follow_up / nurture
│   └── config.py
├── workflow_gen/
│   ├── cli.py          # generate, validate, templates
│   ├── generator.py    # Gemini integration
│   ├── validator.py    # n8n JSON validation
│   └── config.py
├── crm_dashboard/
│   ├── app.py          # Flask app (single route)
│   ├── config.py
│   └── templates/
│       └── dashboard.html
├── requirements.txt
├── .env.example
└── CLAUDE.md           # Claude Code project instructions
```

---

Built entirely with [Claude Code](https://claude.ai/code).
