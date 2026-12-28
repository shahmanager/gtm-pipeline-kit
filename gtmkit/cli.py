from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from .io import read_accounts, slugify, write_csv, write_text
from .models import Account
from .pipeline import (
    STAGES,
    funnel_metrics,
    log_stage,
    read_events,
    render_metrics,
    seed_demo_log,
)
from .render import render_account, render_index
from .scoring import score_account
from .signals import build_hook, discovery_question, why_now
from .templates import render_emails


def _write_outreach(output_dir: Path, accounts: list[Account], as_of: date | None = None) -> None:
    rows: list[dict] = []
    for account in accounts:
        score = score_account(account, as_of=as_of)
        hook = build_hook(account)
        question = discovery_question(account)
        emails = render_emails(account)
        text = render_account(account, score, hook, why_now(account), question, emails)
        filename = slugify(account.company) + ".md"
        write_text(output_dir / filename, text)
        rows.append(
            {
                "company": account.company,
                "fit_score": score.total,
                "stage": "drafted",
                "signal_date": account.signal_date,
                "signal_url": account.signal_url,
            }
        )
    write_text(output_dir / "index.md", render_index(rows))
    write_csv(
        output_dir / "accounts.csv",
        [account.to_dict() for account in accounts],
        list(Account.__dataclass_fields__.keys()),
    )
    write_csv(
        output_dir / "pipeline_board.csv",
        rows,
        ["company", "fit_score", "stage", "signal_date", "signal_url"],
    )
    tracker_schema = """# Tracker schema

| Field | Type | Notes |
|---|---|---|
| company | text | Target account name |
| website | text | Public website or source page |
| persona | text | Buyer or hiring persona |
| stage | enum | drafted, approved, sent, replied, meeting, won, lost |
| fit_score | integer | 0 to 100 from the scoring rubric |
| signal_url | url | Cited public signal |
| signal_date | date | YYYY-MM-DD |
| last_touch_date | date | Last outreach or reply date |
| next_action | text | Next concrete step |
| owner | text | Person responsible |
| notes | text | Evidence and context |
"""
    write_text(output_dir / "tracker_schema.md", tracker_schema)


def cmd_generate(args: argparse.Namespace) -> int:
    accounts = read_accounts(args.input)
    output_dir = Path(args.output)
    as_of = date.fromisoformat(args.as_of) if args.as_of else None
    _write_outreach(output_dir, accounts, as_of=as_of)
    print(f"Generated {len(accounts)} outreach kits in {output_dir}")
    return 0


def cmd_stage(args: argparse.Namespace) -> int:
    event = log_stage(
        args.log,
        args.company,
        args.to,
        from_stage=args.from_stage,
        note=args.note or "",
        demo=args.demo,
    )
    print(json.dumps(event.to_dict(), indent=2))
    return 0


def cmd_metrics(args: argparse.Namespace) -> int:
    events = read_events(args.log)
    metrics = funnel_metrics(events)
    demo = args.demo or any(event.demo for event in events)
    rendered = render_metrics(metrics, demo=demo)
    if args.output:
        write_text(args.output, rendered)
    print(rendered)
    return 0


def cmd_seed_demo(args: argparse.Namespace) -> int:
    accounts = read_accounts(args.accounts)
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    log_path = output_dir / "demo_pipeline_log.jsonl"
    if log_path.exists():
        log_path.unlink()
    companies = [account.company for account in accounts]
    seed_demo_log(log_path, companies)
    metrics = funnel_metrics(read_events(log_path))
    write_text(output_dir / "funnel_metrics.md", render_metrics(metrics, demo=True))
    print(f"Seeded demo pipeline log at {log_path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="gtmkit", description="Local GTM pipeline tool")
    subparsers = parser.add_subparsers(dest="command", required=True)

    generate = subparsers.add_parser("generate", help="Generate an outreach kit from an account list")
    generate.add_argument("--input", required=True, help="CSV or JSON account list")
    generate.add_argument("--output", required=True, help="Output directory")
    generate.add_argument("--as-of", dest="as_of", help="Scoring date in YYYY-MM-DD")
    generate.set_defaults(func=cmd_generate)

    stage = subparsers.add_parser("stage", help="Append a stage change to a local JSONL log")
    stage.add_argument("--log", required=True, help="JSONL log path")
    stage.add_argument("--company", required=True, help="Account name")
    stage.add_argument("--to", required=True, choices=STAGES, help="New stage")
    stage.add_argument("--from-stage", dest="from_stage", choices=STAGES, help="Previous stage")
    stage.add_argument("--note", default="", help="Short note")
    stage.add_argument("--demo", action="store_true", help="Mark the event as demo data")
    stage.set_defaults(func=cmd_stage)

    metrics = subparsers.add_parser("metrics", help="Compute funnel metrics from a stage log")
    metrics.add_argument("--log", required=True, help="JSONL log path")
    metrics.add_argument("--output", help="Optional markdown output path")
    metrics.add_argument("--demo", action="store_true", help="Label the report as demo data")
    metrics.set_defaults(func=cmd_metrics)

    seed_demo = subparsers.add_parser("seed-demo", help="Create a clearly labeled demo stage log")
    seed_demo.add_argument("--accounts", required=True, help="CSV or JSON account list")
    seed_demo.add_argument("--output", required=True, help="Output directory")
    seed_demo.set_defaults(func=cmd_seed_demo)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())