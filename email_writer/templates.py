"""Pre-built email templates with {name}, {company}, {interest} placeholders."""

TEMPLATES: dict[str, dict[str, str]] = {
    "intro": {
        "subject": "Quick question about {company}'s approach to {interest}",
        "body": (
            "Hi {name},\n\n"
            "I came across {company} and wanted to reach out directly.\n\n"
            "We help teams like yours accelerate {interest} through marketing automation — "
            "cutting manual effort and driving measurable pipeline growth.\n\n"
            "Would you be open to a 20-minute call this week to explore whether there's a fit?\n\n"
            "Best,\n"
            "The Team at AutoFlow"
        ),
    },
    "follow_up": {
        "subject": "Re: {interest} at {company} — still interested?",
        "body": (
            "Hi {name},\n\n"
            "I wanted to follow up on my earlier note. I know things get busy.\n\n"
            "We're still helping companies like {company} get better results from {interest} "
            "without adding headcount — and I'd love to show you how in a quick demo.\n\n"
            "Is this week any good for a brief chat?\n\n"
            "Best,\n"
            "The Team at AutoFlow"
        ),
    },
    "nurture": {
        "subject": "A resource for {company} on {interest}",
        "body": (
            "Hi {name},\n\n"
            "I've been thinking about {company}'s work in {interest} and wanted to share "
            "something useful — no pitch, just value.\n\n"
            "We recently published a short guide on scaling {interest} with automation. "
            "Happy to send it over if it sounds relevant.\n\n"
            "Either way, I'm here if questions ever come up.\n\n"
            "Warmly,\n"
            "The Team at AutoFlow"
        ),
    },
}


def render_template(template_name: str, name: str, company: str, interest: str) -> dict:
    """Render an email template by filling placeholders with provided values.

    Args:
        template_name: Name of the template ('intro', 'follow_up', or 'nurture').
        name: Recipient's full name.
        company: Recipient's company.
        interest: What the lead is interested in.

    Returns:
        Dict with 'subject' and 'body' keys containing the rendered email.

    Raises:
        RuntimeError: If template_name is not found.

    Example:
        >>> email = render_template("intro", "Jane", "Acme Corp", "automation")
        >>> print(email['subject'])
    """
    if template_name not in TEMPLATES:
        raise RuntimeError(
            f"Unknown template '{template_name}'. Choose from: {', '.join(TEMPLATES)}"
        )
    tmpl = TEMPLATES[template_name]
    safe = {
        k: v.replace("{", "{{").replace("}", "}}")
        for k, v in {"name": name, "company": company, "interest": interest}.items()
    }
    return {
        "subject": tmpl["subject"].format(**safe),
        "body": tmpl["body"].format(**safe),
    }
