"""CLI entry point using Click + Rich."""

from __future__ import annotations

import click
from rich.console import Console
from rich.table import Table

from app.utils.logging import setup_logging

console = Console()


@click.group()
@click.option("--verbose", "-v", is_flag=True, help="Enable debug logging")
def main(verbose: bool):
    """My App CLI."""
    setup_logging("DEBUG" if verbose else "INFO")


@main.command()
@click.option("--rows", "-n", default=500, help="Number of rows to generate")
def pipeline(rows: int):
    """Run the data pipeline."""
    from app.services.data_pipeline import run_pipeline

    summary = run_pipeline(n_rows=rows)

    table = Table(title="Pipeline Results")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")
    for key, val in summary.items():
        table.add_row(key, str(val))
    console.print(table)


@main.command()
def info():
    """Show app configuration."""
    from app.config import settings

    table = Table(title="Settings")
    table.add_column("Key", style="cyan")
    table.add_column("Value", style="green")
    table.add_row("Environment", settings.app_env)
    table.add_row("Debug", str(settings.debug))
    table.add_row("Data dir", str(settings.data_dir))
    table.add_row("Database", settings.database_url)
    table.add_row("API key set", "Yes" if settings.api_key else "No")
    console.print(table)


if __name__ == "__main__":
    main()
