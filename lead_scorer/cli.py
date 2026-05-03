"""Click CLI group with commands for lead scoring, listing, and stats."""

from collections import Counter

import click
from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from .database import get_leads, get_recent_activity, log_activity, save_lead
from .scorer import score_lead

console = Console()

_SCORE_COLOR = {"hot": "red", "warm": "yellow", "cold": "blue"}


@click.group()
def cli() -> None:
    """AI-powered lead scoring tool."""
    pass


@cli.command()
@click.option("--name", required=True, help="Lead's full name")
@click.option("--email", required=True, help="Lead's email address")
@click.option("--company", required=True, help="Lead's company")
@click.option("--source", required=True, help="Lead source (e.g. linkedin, referral)")
@click.option("--interest", required=True, help="What the lead is interested in")
def score(name: str, email: str, company: str, source: str, interest: str) -> None:
    """Score a lead with Gemini and save to Supabase."""
    try:
        with console.status("[bold green]Scoring lead with Gemini..."):
            result = score_lead(name, email, company, source, interest)

        color = _SCORE_COLOR.get(result["score"], "white")
        lead = save_lead(name, email, company, source, interest, result["score"], "new")
        log_activity(lead["id"], "scored", f"{result['score']} — {result['reason']}")

        console.print(
            Panel(
                f"[bold]Name:[/bold]    {name}\n"
                f"[bold]Company:[/bold] {company}\n"
                f"[bold]Score:[/bold]   [{color}]{result['score'].upper()}[/{color}]\n"
                f"[bold]Reason:[/bold]  {result['reason']}",
                title="[bold]Lead Scored[/bold]",
                border_style=color,
            )
        )
    except RuntimeError as e:
        console.print(f"[red]Error: {e}[/red]")


@cli.command(name="list")
@click.option(
    "--score", "score_filter", default=None, help="Filter by score: hot, warm, or cold"
)
def list_leads(score_filter: str | None) -> None:
    """List all leads in a table."""
    try:
        leads = get_leads(score_filter)
        if not leads:
            console.print("[yellow]No leads found.[/yellow]")
            return

        title = f"Leads ({len(leads)})" + (f" — {score_filter}" if score_filter else "")
        table = Table(title=title, box=box.ROUNDED)
        table.add_column("ID", style="dim", max_width=8)
        table.add_column("Name")
        table.add_column("Company")
        table.add_column("Source")
        table.add_column("Score")
        table.add_column("Status")
        table.add_column("Created", style="dim")

        for lead in leads:
            color = _SCORE_COLOR.get(lead.get("score", ""), "white")
            table.add_row(
                str(lead.get("id", ""))[:8],
                lead.get("name", ""),
                lead.get("company", ""),
                lead.get("source", ""),
                f"[{color}]{lead.get('score', '')}[/{color}]",
                lead.get("status", ""),
                (lead.get("created_at") or "")[:10],
            )
        console.print(table)
    except RuntimeError as e:
        console.print(f"[red]Error: {e}[/red]")


@cli.command()
def stats() -> None:
    """Show lead counts by score, by source, and recent activity."""
    try:
        leads = get_leads()
        activity = get_recent_activity()

        score_counts = Counter(lead.get("score") for lead in leads)
        source_counts = Counter(lead.get("source") for lead in leads)

        score_table = Table(title="By Score", box=box.SIMPLE)
        score_table.add_column("Score")
        score_table.add_column("Count", justify="right")
        for s in ["hot", "warm", "cold"]:
            score_table.add_row(
                f"[{_SCORE_COLOR[s]}]{s}[/{_SCORE_COLOR[s]}]",
                str(score_counts.get(s, 0)),
            )
        console.print(score_table)

        source_table = Table(title="By Source", box=box.SIMPLE)
        source_table.add_column("Source")
        source_table.add_column("Count", justify="right")
        for src, count in source_counts.most_common():
            source_table.add_row(src or "unknown", str(count))
        console.print(source_table)

        if activity:
            act_table = Table(title="Recent Activity", box=box.SIMPLE)
            act_table.add_column("Lead ID", style="dim", max_width=8)
            act_table.add_column("Action")
            act_table.add_column("Details")
            act_table.add_column("Time", style="dim")
            for a in activity:
                act_table.add_row(
                    str(a.get("lead_id", ""))[:8],
                    a.get("action", ""),
                    a.get("details", ""),
                    (a.get("created_at") or "")[:16],
                )
            console.print(act_table)
    except RuntimeError as e:
        console.print(f"[red]Error: {e}[/red]")


if __name__ == "__main__":
    cli()
