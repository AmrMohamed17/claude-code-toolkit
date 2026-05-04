# email_writer

AI-powered email writer for generating and sending personalized sales outreach emails using Gemini API and Gmail.

## Modules

### config.py
Loads environment variables for Gemini API and Gmail SMTP credentials.
- `GEMINI_API_KEY`: Gemini API key for generating emails
- `GMAIL_USER`: Gmail account address
- `GMAIL_APP_PASSWORD`: Gmail app password for SMTP authentication

### writer.py
Integrates with the Gemini 2.5-flash API to generate personalized sales emails.

**Functions:**
- `generate_email(name, company, interest, tone)` — Generate a personalized email via Gemini. Sanitizes inputs and supports three tones: 'professional', 'casual', 'urgent'.
- `_sanitize(value, max_length)` — Strip whitespace, remove control characters, and truncate input.

### templates.py
Pre-built email templates with placeholder interpolation.

**Templates:**
- `intro` — First contact with a new lead
- `follow_up` — For leads who haven't responded
- `nurture` — Long-term relationship building

**Functions:**
- `render_template(template_name, name, company, interest)` — Fill template placeholders with recipient details.

### cli.py
Click-based command-line interface with Rich formatting.

**Commands:**
- `generate` — Generate a personalized email with Gemini
- `templates` — List all available templates with descriptions
- `send-test` — Render a template and send via Gmail SMTP

## Usage

```bash
# Generate an email with Gemini
python -m email_writer.cli generate --name "Jane" --company "Acme Corp" --interest "automation" --tone professional

# List available templates
python -m email_writer.cli templates

# Send a test email using a template
python -m email_writer.cli send-test \
  --to "jane@acme.com" \
  --template "intro" \
  --name "Jane" \
  --company "Acme Corp" \
  --interest "automation"
```

## Environment Variables

Required in `.env`:
- `GEMINI_API_KEY` — API key for Gemini API
- `GMAIL_USER` — Gmail account for sending test emails
- `GMAIL_APP_PASSWORD` — Gmail app password (not your regular password)
