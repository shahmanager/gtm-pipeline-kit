from pathlib import Path

from gtmkit.io import read_accounts
from gtmkit.render import render_account
from gtmkit.scoring import score_account
from gtmkit.signals import build_hook, discovery_question, first_sentence, why_now
from gtmkit.templates import render_emails


def test_first_sentence_keeps_decimal_numbers():
    text = "Reported 2.2x growth. Another sentence follows."
    assert first_sentence(text) == "Reported 2.2x growth."
    accounts = read_accounts("data/accounts.csv")
    hook = build_hook(accounts[0]).text
    assert "live.." not in hook
    assert "2.2x" in hook


def test_render_contains_required_sections():
    accounts = read_accounts("data/accounts.csv")
    account = accounts[0]
    score = score_account(account)
    hook = build_hook(account)
    emails = render_emails(account)
    text = render_account(account, score, hook, why_now(account), discovery_question(account), emails)
    for section in ("Fit score", "Why now", "Evidence backed hook", "Discovery question", "3 touch sequence"):
        assert section in text
    assert "Subject:" in text
    assert "initial" in text.lower()
    assert "bump" in text.lower()
    assert "breakup" in text.lower()


def test_rendered_citation_present():
    accounts = read_accounts("data/accounts.csv")
    account = accounts[1]
    score = score_account(account)
    hook = build_hook(account)
    emails = render_emails(account)
    text = render_account(account, score, hook, why_now(account), discovery_question(account), emails)
    assert account.signal_url in text
    assert account.signal_date in text


def test_cli_generate_creates_files(tmp_path):
    from gtmkit.cli import cmd_generate
    import argparse

    args = argparse.Namespace(input="data/accounts.csv", output=str(tmp_path / "out"), as_of=None)
    result = cmd_generate(args)
    assert result == 0
    assert (tmp_path / "out" / "index.md").exists()
    assert (tmp_path / "out" / "accounts.csv").exists()
    assert (tmp_path / "out" / "pipeline_board.csv").exists()
    assert (tmp_path / "out" / "tracker_schema.md").exists()
    markdown_files = list((tmp_path / "out").glob("*.md"))
    assert len(markdown_files) >= 12