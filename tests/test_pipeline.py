import json
from pathlib import Path

from gtmkit.pipeline import (
    funnel_metrics,
    log_stage,
    read_events,
    render_metrics,
    seed_demo_log,
)


def test_stage_log_append_and_read(tmp_path):
    log_path = tmp_path / "stages.jsonl"
    event = log_stage(log_path, "Acme", "drafted", note="first draft", demo=True)
    assert event.to_stage == "drafted"
    events = read_events(log_path)
    assert len(events) == 1
    assert events[0].company == "Acme"
    assert events[0].demo is True
    raw = log_path.read_text(encoding="utf-8").strip().splitlines()
    assert len(raw) == 1
    assert json.loads(raw[0])["to_stage"] == "drafted"


def test_invalid_stage_rejected(tmp_path):
    try:
        log_stage(tmp_path / "stages.jsonl", "Acme", "invented")
    except ValueError:
        return
    raise AssertionError("invalid stage was accepted")


def test_funnel_math_from_actual_logs(tmp_path):
    log_path = tmp_path / "stages.jsonl"
    log_stage(log_path, "A", "drafted")
    log_stage(log_path, "A", "approved", from_stage="drafted")
    log_stage(log_path, "A", "sent", from_stage="approved")
    log_stage(log_path, "B", "drafted")
    log_stage(log_path, "B", "sent", from_stage="drafted")
    log_stage(log_path, "B", "replied", from_stage="sent")

    events = read_events(log_path)
    metrics = funnel_metrics(events)
    assert metrics["total_events"] == 6
    assert metrics["unique_accounts"] == 2
    assert metrics["sent_count"] == 2
    assert metrics["replied_count"] == 1
    assert metrics["reply_rate"] == 50.0
    assert metrics["reached_counts"]["drafted"] == 2
    assert metrics["latest_counts"]["sent"] == 1
    assert metrics["latest_counts"]["replied"] == 1

    rendered = render_metrics(metrics)
    assert "Funnel metrics" in rendered
    assert "Reply rate: 50.0 percent" in rendered


def test_seed_demo_log_is_labeled_and_computable(tmp_path):
    companies = ["A", "B", "C", "D"]
    log_path = tmp_path / "demo.jsonl"
    seed_demo_log(log_path, companies)
    events = read_events(log_path)
    assert all(event.demo for event in events)
    metrics = funnel_metrics(events)
    assert metrics["demo_events"] == len(events)
    assert metrics["unique_accounts"] == 4
    rendered = render_metrics(metrics, demo=True)
    assert rendered.startswith("# DEMO DATA: Funnel metrics")