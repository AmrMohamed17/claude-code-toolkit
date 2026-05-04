"""Click CLI for n8n workflow generation, validation, and template listing."""

import json
from pathlib import Path

import click
from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich.table import Table

from .generator import generate_workflow
from .validator import validate_workflow

console = Console()

_TEMPLATES = {
    "lead-notification": {
        "description": "Receive a webhook when a new lead is created and send an email alert",
        "hint": 'Try: generate "webhook triggers email when new lead arrives"',
    },
    "daily-report": {
        "description": "Schedule a daily job that fetches data from an API and posts a summary to Slack",
        "hint": 'Try: generate "every day at 9am fetch sales data and post to Slack"',
    },
    "crm-sync": {
        "description": "Sync contact data between two CRMs via HTTP requests on a schedule",
        "hint": 'Try: generate "every hour pull contacts from HubSpot and upsert into Salesforce"',
    },
    "form-to-sheet": {
        "description": "Capture form submissions via webhook and append rows to a Google Sheet",
        "hint": 'Try: generate "webhook receives form data and appends a row to Google Sheets"',
    },
    "conditional-alert": {
        "description": "Poll an API, check a condition with an IF node, and route to Slack or email",
        "hint": 'Try: generate "every 15 minutes check API status, if down alert Slack else log ok"',
    },
}


@click.group()
def cli() -> None:
    """Generate, validate, and explore n8n automation workflows with AI.

    Returns:
        None.
    """
    pass


@cli.command()
@click.argument("description")
@click.option(
    "--output",
    "-o",
    default=None,
    help="Output file path (default: workflow_<slug>.json)",
)
def generate(description: str, output: str | None) -> None:
    """Generate an n8n workflow JSON from a plain English DESCRIPTION.

    Args:
        description: Plain English description of the automation to build.
        output: Optional output file path. If None, auto-generates filename from description.

    Returns:
        None. Saves the workflow JSON to a file and previews it in the console.

    Raises:
        RuntimeError: If the Gemini API call fails.

    Example:
        >>> generate("Send Slack message when webhook fires")
    """
    try:
        with console.status("[bold green]Generating workflow with Gemini..."):
            workflow = generate_workflow(description)

        result = validate_workflow(workflow)
        if not result["valid"]:
            console.print(
                "[yellow]Warning: generated workflow has validation issues:[/yellow]"
            )
            for err in result["errors"]:
                console.print(f"  [yellow]• {err}[/yellow]")

        if output is None:
            slug = description[:40].lower()
            slug = "".join(c if c.isalnum() else "_" for c in slug).strip("_")
            output = f"workflow_{slug}.json"

        Path(output).write_text(json.dumps(workflow, indent=2))

        workflow_json_str = json.dumps(workflow, indent=2)
        preview_lines = workflow_json_str.splitlines()
        preview = "\n".join(preview_lines[:40])
        if len(preview_lines) > 40:
            preview += f"\n... ({len(preview_lines) - 40} more lines)"

        console.print(
            Panel(
                Syntax(preview, "json", theme="monokai", line_numbers=False),
                title=f"[bold green]{workflow.get('name', 'Workflow')}[/bold green]",
                border_style="green",
            )
        )
        console.print(f"[dim]Saved to:[/dim] [bold]{output}[/bold]")

    except RuntimeError as e:
        console.print(f"[red]Error: {e}[/red]")


@cli.command()
@click.argument("file", type=click.Path(exists=True, dir_okay=False))
def validate(file: str) -> None:
    """Validate an n8n workflow JSON FILE.

    Args:
        file: Path to a JSON file containing an n8n workflow.

    Returns:
        None. Prints validation results to the console.

    Raises:
        No exceptions raised; errors are displayed via console output.

    Example:
        >>> validate("workflow_send_slack.json")
    """
    try:
        workflow = json.loads(Path(file).read_text())
    except json.JSONDecodeError as e:
        console.print(f"[red]Invalid JSON: {e}[/red]")
        return

    result = validate_workflow(workflow)

    if result["valid"]:
        node_count = len(workflow.get("nodes", []))
        console.print(
            Panel(
                f"[bold]File:[/bold]  {file}\n"
                f"[bold]Nodes:[/bold] {node_count}\n"
                f"[bold]Name:[/bold]  {workflow.get('name', '(unnamed)')}",
                title="[bold green]Valid Workflow[/bold green]",
                border_style="green",
            )
        )
    else:
        error_lines = "\n".join(f"• {e}" for e in result["errors"])
        console.print(
            Panel(
                f"[bold]File:[/bold] {file}\n\n[red]{error_lines}[/red]",
                title="[bold red]Invalid Workflow[/bold red]",
                border_style="red",
            )
        )


@cli.command()
def templates() -> None:
    """List available workflow patterns with usage hints.

    Returns:
        None. Prints a table of workflow templates to the console.

    Example:
        >>> templates()
    """
    table = Table(title="Workflow Templates", box=box.ROUNDED)
    table.add_column("Name", style="cyan", no_wrap=True)
    table.add_column("Description")
    table.add_column("Usage Hint", style="dim")

    for name, meta in _TEMPLATES.items():
        table.add_row(name, meta["description"], meta["hint"])

    console.print(table)


if __name__ == "__main__":
    cli()
