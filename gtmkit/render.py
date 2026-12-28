from __future__ import annotations

from .models import Account, FitScore, Hook
from .signals import signal_status


def render_account(
    account: Account,
    score: FitScore,
    hook: Hook,
    why_now_text: str,
    question: str,
    emails: dict,
) -> str:
    status, url, signal_date = signal_status(account)
    citation = f"{url} ({signal_date})" if status == "verified" else "Unverified"
    labels = {
        "icp_fit": "ICP fit",
        "signal_recency": "Signal recency",
        "persona_clarity": "Persona clarity",
        "evidence_quality": "Evidence quality",
        "wedge_fit": "Wedge fit",
    }
    breakdown_lines = "\n".join(
        f"- {labels.get(name, name.replace('_', ' ').title())}: {value}/20"
        for name, value in score.breakdown.items()
    )
    reasons = "\n".join(f"- {reason}" for reason in score.reasons)

    email_blocks = []
    for touch in ("initial", "bump", "breakup"):
        email = emails[touch]
        email_blocks.append(
            f"### {touch.title()}\n\n"
            f"Subject: {email['subject']}\n\n"
            f"{email['body']}\n"
        )

    return f"""# {account.company} outreach kit

## Fit score

**{score.total}/100**

{breakdown_lines}

Reasons:

{reasons}

## Why now

{why_now_text}

## Evidence backed hook

{hook.text}

Citation: {citation}

Hook verified: {"yes" if hook.verified else "no"}

## Discovery question

{question}

## 3 touch sequence

{"".join(email_blocks)}

## Source fields

- Company: {account.company}
- Website: {account.website}
- Segment: {account.segment}
- Persona: {account.persona}
- Public signal: {account.public_signal}
- Signal URL: {account.signal_url}
- Signal date: {account.signal_date}
- Notes: {account.notes}
"""


def render_index(rows: list[dict]) -> str:
    lines = [
        "# GTM pipeline board",
        "",
        "| Company | Fit score | Stage | Signal date | Source |",
        "|---|---:|---|---|---|",
    ]
    for row in rows:
        lines.append(
            f"| {row['company']} | {row['fit_score']} | {row['stage']} | {row['signal_date']} | {row['signal_url']} |"
        )
    lines.append("")
    return "\n".join(lines)