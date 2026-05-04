"""Click CLI for email generation, template listing, and test sending."""

import os
import re
import smtplib
from email.mime.text import MIMEText

import click
import httpx
from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from .templates import TEMPLATES, render_template
from .writer import TONES, generate_email

console = Console()


@click.group()
def cli() -> None:
    """AI-powered email writer CLI for generating and sending personalized sales outreach emails."""
    pass


@cli.command()
@click.option("--name", required=True, help="Recipient's full name")
@click.option("--company", required=True, help="Recipient's company")
@click.option("--interest", required=True, help="What the lead is interested in")
@click.option(
    "--tone",
    default="professional",
    show_default=True,
    type=click.Choice(TONES),
    help="Email tone",
)
def generate(name: str, company: str, interest: str, tone: str) -> None:
    """Generate a personalized sales email using the Gemini API.

    Args:
        name: Recipient's full name.
        company: Recipient's company.
        interest: What the lead is interested in.
        tone: Email tone ('professional', 'casual', or 'urgent').

    Returns:
        None. Displays the generated email in a formatted panel.

    Example:
        >>> generate("Jane", "Acme Corp", "automation", "professional")
    """
    try:
        with console.status("[bold green]Generating email with Gemini..."):
            email = generate_email(name, company, interest, tone)

        console.print(
            Panel(
                f"[bold]Subject:[/bold] {email['subject']}\n\n{email['body']}",
                title=f"[bold]Generated Email[/bold] — [cyan]{tone}[/cyan]",
                border_style="green",
            )
        )
    except RuntimeError as e:
        console.print(f"[red]Error: {e}[/red]")


@cli.command()
def templates() -> None:
    """Display all available email templates with their subject previews and use cases."""
    table = Table(title="Email Templates", box=box.ROUNDED)
    table.add_column("Name", style="cyan")
    table.add_column("Subject Preview")
    table.add_column("Use Case")

    descriptions = {
        "intro": "First contact with a new lead",
        "follow_up": "For leads who haven't responded",
        "nurture": "Long-term relationship building",
    }

    for name, tmpl in TEMPLATES.items():
        table.add_row(name, tmpl["subject"], descriptions.get(name, ""))

    console.print(table)


@cli.command("send-test")
@click.option("--to", "to_email", required=True, help="Recipient email address")
@click.option(
    "--template",
    "template_name",
    required=True,
    type=click.Choice(list(TEMPLATES)),
    help="Template to use",
)
@click.option("--name", required=True, help="Recipient's full name")
@click.option("--company", required=True, help="Recipient's company")
@click.option("--interest", required=True, help="What the lead is interested in")
def send_test(
    to_email: str, template_name: str, name: str, company: str, interest: str
) -> None:
    """Render a template with recipient details and send via Gmail SMTP.

    Args:
        to_email: Email address of the recipient.
        template_name: Name of the template to use ('intro', 'follow_up', or 'nurture').
        name: Recipient's full name.
        company: Recipient's company.
        interest: What the lead is interested in.

    Returns:
        None. Prints success or error message to console.

    Example:
        >>> send_test("jane@co.com", "intro", "Jane", "Acme Corp", "automation")
    """
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", to_email):
        console.print(f"[red]Error: '{to_email}' is not a valid email address[/red]")
        return

    gmail_user = os.getenv("GMAIL_USER", "")
    gmail_password = os.getenv("GMAIL_APP_PASSWORD", "")
    if not gmail_user or not gmail_password:
        console.print(
            "[red]Error: GMAIL_USER and GMAIL_APP_PASSWORD must be set in .env[/red]"
        )
        return

    try:
        email = render_template(template_name, name, company, interest)

        msg = MIMEText(email["body"])
        msg["Subject"] = email["subject"]
        msg["From"] = gmail_user
        msg["To"] = to_email

        with console.status(f"[bold green]Sending via Gmail to {to_email}..."):
            with smtplib.SMTP("smtp.gmail.com", 587) as server:
                server.starttls()
                server.login(gmail_user, gmail_password)
                server.sendmail(gmail_user, to_email, msg.as_string())

        console.print(
            Panel(
                f"[bold]To:[/bold]      {to_email}\n"
                f"[bold]Template:[/bold] {template_name}\n"
                f"[bold]Subject:[/bold] {email['subject']}",
                title="[bold green]Email Sent[/bold green]",
                border_style="green",
            )
        )
    except RuntimeError as e:
        console.print(f"[red]Error: {e}[/red]")
    except smtplib.SMTPException as e:
        console.print(f"[red]SMTP error: {e}[/red]")


@cli.command()
@click.option("--to", "to_email", required=True, help="Recipient email address")
@click.option("--name", required=True, help="Recipient's full name")
@click.option("--company", required=True, help="Recipient's company")
@click.option("--interest", required=True, help="What the lead is interested in")
@click.option(
    "--tone",
    default="professional",
    show_default=True,
    type=click.Choice(TONES),
    help="Email tone",
)
def send(to_email: str, name: str, company: str, interest: str, tone: str) -> None:
    """Generate a personalized email with Gemini and send it via Gmail SMTP.

    Args:
        to_email: Recipient email address.
        name: Recipient's full name.
        company: Recipient's company.
        interest: What the lead is interested in.
        tone: Email tone ('professional', 'casual', or 'urgent').

    Returns:
        None. Displays the sent email and logs to Supabase if configured.

    Example:
        >>> send("jane@co.com", "Jane", "Acme Corp", "automation", "professional")
    """
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", to_email):
        console.print(f"[red]Error: '{to_email}' is not a valid email address[/red]")
        return

    gmail_user = os.getenv("GMAIL_USER", "")
    gmail_password = os.getenv("GMAIL_APP_PASSWORD", "")
    if not gmail_user or not gmail_password:
        console.print(
            "[red]Error: GMAIL_USER and GMAIL_APP_PASSWORD must be set in .env[/red]"
        )
        return

    try:
        with console.status("[bold green]Generating email with Gemini..."):
            email = generate_email(name, company, interest, tone)

        msg = MIMEText(email["body"])
        msg["Subject"] = email["subject"]
        msg["From"] = gmail_user
        msg["To"] = to_email

        with console.status(f"[bold green]Sending to {to_email}..."):
            with smtplib.SMTP("smtp.gmail.com", 587) as server:
                server.starttls()
                server.login(gmail_user, gmail_password)
                server.sendmail(gmail_user, to_email, msg.as_string())

        console.print(
            Panel(
                f"[bold]To:[/bold]      {to_email}\n"
                f"[bold]Subject:[/bold] {email['subject']}\n\n"
                f"{email['body']}",
                title=f"[bold green]Email Sent[/bold green] — [cyan]{tone}[/cyan]",
                border_style="green",
            )
        )

        supabase_url = os.getenv("SUPABASE_URL")
        supabase_key = os.getenv("SUPABASE_KEY")
        if supabase_url and supabase_key:
            try:
                httpx.post(
                    f"{supabase_url}/rest/v1/activity_log",
                    headers={
                        "apikey": supabase_key,
                        "Authorization": f"Bearer {supabase_key}",
                        "Content-Type": "application/json",
                        "Prefer": "return=minimal",
                    },
                    json={
                        "action": "email_sent",
                        "details": f"to={to_email} company={company} tone={tone} subject={email['subject']}",
                    },
                    timeout=10,
                )
            except Exception:
                pass

    except RuntimeError as e:
        console.print(f"[red]Error: {e}[/red]")
    except smtplib.SMTPException as e:
        console.print(f"[red]SMTP error: {e}[/red]")


if __name__ == "__main__":
    cli()
