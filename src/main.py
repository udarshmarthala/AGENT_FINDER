"""JobMatch CLI — parse a resume, fetch live jobs, rank by fit."""

from __future__ import annotations

import argparse
import logging
import sys

from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

from . import job_sources
from .matcher import score_jobs
from .rank import rank
from .resume_parser import parse

load_dotenv()
console = Console()


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="jobmatch",
        description="Rank live job postings against your resume.",
    )
    p.add_argument("--resume", required=True, help="Path to PDF resume")
    p.add_argument("--role", default="software engineer", help="Job role / search query")
    p.add_argument("--location", default="remote", help="Location filter (default: remote)")
    p.add_argument("--top", type=int, default=20, help="Number of results to show")
    p.add_argument("--verbose", action="store_true", help="Show debug logging")
    return p


def _print_results(ranked: list, top_n: int) -> None:
    table = Table(title=f"Top {min(top_n, len(ranked))} job matches", show_lines=True)
    table.add_column("#", style="dim", width=3)
    table.add_column("Title", min_width=24)
    table.add_column("Company", min_width=16)
    table.add_column("Skill", justify="right", width=7)
    table.add_column("Role", justify="right", width=7)
    table.add_column("Level", justify="right", width=7)
    table.add_column("Total", justify="right", width=7, style="bold green")
    table.add_column("Source", width=10, style="dim")
    table.add_column("URL", overflow="fold", min_width=20)

    for i, s in enumerate(ranked, 1):
        j = s.job
        table.add_row(
            str(i),
            j["title"][:50],
            j["company"][:22],
            f"{s.skill_overlap:.0%}",
            f"{s.role_similarity:.0%}",
            f"{s.seniority_fit:.0%}",
            f"{s.total:.0%}",
            j["source"],
            j["url"],
        )

    console.print(table)
    console.print(
        "[dim]Scores are estimated fit, not a guarantee of interview or hire.[/dim]"
    )


def main(argv: list[str] | None = None) -> None:
    args = _build_parser().parse_args(argv)

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.WARNING,
        format="%(levelname)s %(name)s: %(message)s",
    )

    with console.status("[bold blue]Parsing resume…"):
        try:
            resume = parse(args.resume)
        except FileNotFoundError:
            console.print(f"[red]Resume not found:[/red] {args.resume}")
            sys.exit(1)

    console.print(
        f"[green]✓[/green] Parsed resume — "
        f"skills: {len(resume['skills'])}, "
        f"seniority: {resume['seniority']}, "
        f"years: {resume['years_experience'] or '?'}"
    )

    with console.status("[bold blue]Fetching live jobs…"):
        jobs = job_sources.fetch_all(args.role, args.location)

    if not jobs:
        console.print("[red]No jobs returned from any source. Check your query or network.[/red]")
        sys.exit(1)

    console.print(f"[green]✓[/green] Fetched {len(jobs)} jobs across all sources")

    with console.status("[bold blue]Scoring and ranking…"):
        scores = score_jobs(resume, jobs)
        ranked = rank(scores, top_n=args.top)

    _print_results(ranked, args.top)


if __name__ == "__main__":
    main()
