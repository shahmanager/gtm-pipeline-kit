from __future__ import annotations

import re
from datetime import date

from .models import Account, Hook


def first_sentence(text: str) -> str:
    cleaned = " ".join(text.strip().split())
    if not cleaned:
        return ""
    return re.split(r"(?<=[.!?])\s+", cleaned, maxsplit=1)[0].strip()

SENDER_PROOF = (
    "CardDesk captured 500 plus leads across two live exhibitions, "
    "and QueryScope answered 18 held out text to SQL questions with deterministic SQL."
)


def signal_status(account: Account) -> tuple[str, str | None, str | None]:
    if not account.signal_url or not account.signal_date:
        return "unverified", None, None
    try:
        date.fromisoformat(account.signal_date)
    except ValueError:
        return "unverified", None, None
    if not account.signal_url.startswith(("http://", "https://")):
        return "unverified", None, None
    return "verified", account.signal_url, account.signal_date


def why_now(account: Account) -> str:
    status, url, signal_date = signal_status(account)
    if status != "verified":
        return "Why now is unverified because the public signal has no valid URL and date."
    return (
        f"{account.company} posted a public signal on {signal_date}. "
        f"That is the reason to start the conversation now. Source: {url}"
    )


def build_hook(account: Account) -> Hook:
    status, url, signal_date = signal_status(account)
    if status != "verified":
        return Hook(
            text="Unverified: no cited public signal with a valid URL and date. No hook was built on this account.",
            verified=False,
            source_url=None,
            source_date=None,
        )
    signal = first_sentence(account.public_signal).rstrip(".!?")
    text = (
        f"{account.company}'s public signal points to a delivery gap: {signal}. "
        f"A useful first conversation can test whether the team needs a builder who can sit with customers, "
        f"ship integrations, and feed field learning back into product. "
        f"Arya's relevant proof: {SENDER_PROOF}"
    )
    return Hook(text=text, verified=True, source_url=url, source_date=signal_date)


def discovery_question(account: Account) -> str:
    text = (account.public_signal + " " + account.notes).lower()
    if "integration" in text or "sap" in text or "salesforce" in text:
        return "Which customer system is the first integration that blocks a pilot from going live?"
    if "gtm" in text or "growth" in text or "pipeline" in text:
        return "What is the first metric that would make a 30 day pilot worth expanding?"
    if "voice" in text or "conversation" in text:
        return "Which conversation type has the highest volume and the clearest success metric?"
    return "What is the one workflow that, if automated this quarter, would change a customer revenue or time number?"