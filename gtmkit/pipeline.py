from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from .models import StageEvent

STAGES = ("drafted", "approved", "sent", "replied", "meeting", "won", "lost")
STAGE_ORDER = STAGES


def validate_stage(stage: str) -> str:
    if stage not in STAGES:
        raise ValueError(f"Unknown stage: {stage}. Expected one of {', '.join(STAGES)}")
    return stage


def log_stage(
    path: str | Path,
    company: str,
    to_stage: str,
    from_stage: str | None = None,
    note: str = "",
    demo: bool = False,
) -> StageEvent:
    validate_stage(to_stage)
    if from_stage is not None:
        validate_stage(from_stage)
    event = StageEvent(
        timestamp=datetime.now(timezone.utc).isoformat(),
        company=company.strip(),
        from_stage=from_stage,
        to_stage=to_stage,
        note=note.strip(),
        demo=demo,
    )
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event.to_dict()) + "\n")
    return event


def read_events(path: str | Path) -> list[StageEvent]:
    target = Path(path)
    if not target.exists():
        return []
    events: list[StageEvent] = []
    with target.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            events.append(StageEvent.from_dict(json.loads(line)))
    return events


def latest_stage_by_company(events: Iterable[StageEvent]) -> dict[str, str]:
    latest: dict[str, str] = {}
    for event in events:
        latest[event.company] = event.to_stage
    return latest


def funnel_metrics(events: list[StageEvent]) -> dict:
    latest = latest_stage_by_company(events)
    reached: dict[str, set[str]] = {stage: set() for stage in STAGES}
    transitions: dict[str, int] = {stage: 0 for stage in STAGES}
    for event in events:
        reached[event.to_stage].add(event.company)
        if event.from_stage:
            reached[event.from_stage].add(event.company)
        transitions[event.to_stage] += 1

    latest_counts = {stage: 0 for stage in STAGES}
    for stage in latest.values():
        latest_counts[stage] += 1

    sent_count = len(reached["sent"])
    replied_count = len(reached["replied"])
    meeting_count = len(reached["meeting"])
    won_count = len(reached["won"])

    def rate(numerator: int, denominator: int) -> float:
        if denominator == 0:
            return 0.0
        return round((numerator / denominator) * 100, 1)

    return {
        "total_events": len(events),
        "unique_accounts": len({event.company for event in events}),
        "demo_events": sum(1 for event in events if event.demo),
        "latest_counts": latest_counts,
        "reached_counts": {stage: len(reached[stage]) for stage in STAGES},
        "transition_counts": transitions,
        "reply_rate": rate(replied_count, sent_count),
        "meeting_rate": rate(meeting_count, replied_count),
        "win_rate": rate(won_count, meeting_count),
        "sent_count": sent_count,
        "replied_count": replied_count,
        "meeting_count": meeting_count,
        "won_count": won_count,
    }


def render_metrics(metrics: dict, demo: bool = False) -> str:
    label = "DEMO DATA: " if demo or metrics["demo_events"] else ""
    lines = [
        f"# {label}Funnel metrics",
        "",
        f"Total stage events: {metrics['total_events']}",
        f"Unique accounts: {metrics['unique_accounts']}",
        f"Demo labeled events: {metrics['demo_events']}",
        "",
        "## Latest stage counts",
    ]
    for stage in STAGES:
        lines.append(f"- {stage}: {metrics['latest_counts'][stage]}")
    lines.append("")
    lines.append("## Reached stage counts")
    for stage in STAGES:
        lines.append(f"- {stage}: {metrics['reached_counts'][stage]}")
    lines.append("")
    lines.append("## Conversion rates")
    lines.append(f"- Reply rate: {metrics['reply_rate']} percent ({metrics['replied_count']}/{metrics['sent_count']})")
    lines.append(f"- Meeting rate: {metrics['meeting_rate']} percent ({metrics['meeting_count']}/{metrics['replied_count']})")
    lines.append(f"- Win rate: {metrics['win_rate']} percent ({metrics['won_count']}/{metrics['meeting_count']})")
    lines.append("")
    return "\n".join(lines)


def seed_demo_log(path: str | Path, companies: list[str]) -> list[StageEvent]:
    events: list[StageEvent] = []
    for company in companies:
        events.append(log_stage(path, company, "drafted", note="Demo seed event", demo=True))
    for company in companies[:6]:
        events.append(log_stage(path, company, "approved", from_stage="drafted", note="Demo seed event", demo=True))
    for company in companies[:4]:
        events.append(log_stage(path, company, "sent", from_stage="approved", note="Demo seed event", demo=True))
    for company in companies[:2]:
        events.append(log_stage(path, company, "replied", from_stage="sent", note="Demo seed event", demo=True))
    if companies:
        events.append(log_stage(path, companies[0], "meeting", from_stage="replied", note="Demo seed event", demo=True))
    if len(companies) > 1:
        events.append(log_stage(path, companies[1], "lost", from_stage="sent", note="Demo seed event", demo=True))
    return events