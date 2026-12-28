from __future__ import annotations

from .models import Account
from .signals import first_sentence, signal_status


def _short_signal(account: Account) -> str:
    signal = first_sentence(account.public_signal).rstrip(".!?")
    if not signal:
        return "your public hiring signal"
    if len(signal) <= 220:
        return signal
    return signal[:220].rsplit(" ", 1)[0] + "..."


def _topic(account: Account) -> str:
    text = (account.public_signal + " " + account.notes).lower()
    if "integration" in text:
        return "integration"
    if "gtm" in text or "growth" in text:
        return "GTM"
    if "voice" in text:
        return "voice automation"
    if "data" in text or "evaluation" in text:
        return "data pipeline"
    return "AI rollout"


def render_emails(account: Account) -> dict[str, dict[str, str]]:
    status, url, signal_date = signal_status(account)
    persona = account.persona.strip() or "there"
    company = account.company.strip()
    signal_line = _short_signal(account)
    topic = _topic(account)
    citation = f"Source: {url} ({signal_date})" if status == "verified" else "Source: unverified"

    initial_subject = f"Idea for {company} {topic} rollout"
    initial_body = (
        f"Hi {persona},\n\n"
        f"I saw {company}'s public signal: {signal_line}. {citation}.\n\n"
        "I am Arya Shah, a computer engineering student at NMIMS Mumbai graduating in 2027. "
        "I build AI workflows that have to work in the field.\n\n"
        "My proof points: CardDesk captured 500 plus leads across two live exhibitions, "
        "and QueryScope answered 18 held out text to SQL questions with deterministic SQL.\n\n"
        "I am looking for a forward deployed or GTM engineering role where I can sit with customers, "
        "ship integrations, and feed field learning back into product.\n\n"
        "Would a 15 minute conversation make sense next week?\n\n"
        "Arya\n"
        "https://aryashah.pages.dev"
    )

    bump_subject = f"Re: {initial_subject}"
    bump_body = (
        f"Hi {persona},\n\n"
        "Following up on my note below. If timing is tight, I can send a one page pilot plan: "
        "scope, integration list, success metric, and a two week build estimate.\n\n"
        "Open to that?\n\n"
        "Arya"
    )

    breakup_subject = f"Closing the loop for {company}"
    breakup_body = (
        f"Hi {persona},\n\n"
        "I will close the loop here. If timing changes, the offer stands: a scoped two week pilot "
        "with a measurable outcome.\n\n"
        f"Wishing the {company} team a good quarter.\n\n"
        "Arya"
    )

    return {
        "initial": {"subject": initial_subject, "body": initial_body},
        "bump": {"subject": bump_subject, "body": bump_body},
        "breakup": {"subject": breakup_subject, "body": breakup_body},
    }