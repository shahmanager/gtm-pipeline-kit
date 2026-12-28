from __future__ import annotations

from datetime import date, timedelta
from typing import Optional

from .models import Account, FitScore

ICP_KEYWORDS = ("ai", "saas", "fintech", "automation", "b2b", "startup", "agent")
PERSONA_KEYWORDS = ("founder", "head", "director", "manager", "lead", "chief", "vp")
WEDGE_KEYWORDS = (
    "ai",
    "agent",
    "automation",
    "integration",
    "gtm",
    "sales",
    "fintech",
    "bfsi",
    "voice",
    "data",
    "evaluation",
    "growth",
)


def _as_of(value: Optional[date]) -> date:
    return value or date.today()


def _recency_points(signal_date: str, as_of_date: date) -> tuple[int, str]:
    if not signal_date:
        return 0, "No signal date, so recency could not be scored."
    try:
        parsed = date.fromisoformat(signal_date)
    except ValueError:
        return 0, "Signal date is not valid ISO, so recency could not be scored."
    age = (as_of_date - parsed).days
    if age < 0:
        return 5, "Signal date is in the future, so it was treated as unverified recency."
    if age <= 90:
        return 20, "Signal is recent, at most 90 days old."
    if age <= 180:
        return 10, "Signal is 91 to 180 days old."
    return 5, "Signal is older than 180 days."


def score_account(account: Account, as_of: Optional[date] = None) -> FitScore:
    as_of_date = _as_of(as_of)
    breakdown: dict[str, int] = {}
    reasons: list[str] = []

    icp_text = " ".join([account.segment, account.notes, account.public_signal]).lower()
    if account.segment.strip() and account.company.strip() and account.website.strip():
        if any(keyword in icp_text for keyword in ICP_KEYWORDS):
            breakdown["icp_fit"] = 20
            reasons.append("Segment and company match the target ICP and include AI or automation terms.")
        else:
            breakdown["icp_fit"] = 10
            reasons.append("Company and segment are present, but the ICP keywords are weak.")
    elif account.segment.strip() or account.company.strip():
        breakdown["icp_fit"] = 10
        reasons.append("Partial ICP data is present.")
    else:
        breakdown["icp_fit"] = 0
        reasons.append("ICP data is missing.")

    recency, recency_reason = _recency_points(account.signal_date, as_of_date)
    breakdown["signal_recency"] = recency
    reasons.append(recency_reason)

    persona_text = account.persona.lower()
    if account.persona.strip():
        if any(keyword in persona_text for keyword in PERSONA_KEYWORDS):
            breakdown["persona_clarity"] = 20
            reasons.append("Persona names a decision maker or team lead.")
        else:
            breakdown["persona_clarity"] = 10
            reasons.append("Persona is present but not clearly a decision maker.")
    else:
        breakdown["persona_clarity"] = 0
        reasons.append("Persona is missing.")

    if account.signal_url.startswith(("http://", "https://")) and account.public_signal.strip():
        breakdown["evidence_quality"] = 20
        reasons.append("Public signal and source URL are both present.")
    elif account.signal_url or account.public_signal:
        breakdown["evidence_quality"] = 10
        reasons.append("Only one of signal text or source URL is present.")
    else:
        breakdown["evidence_quality"] = 0
        reasons.append("No public signal or source URL is present.")

    wedge_text = " ".join([account.public_signal, account.notes, account.segment]).lower()
    wedge_hits = {keyword for keyword in WEDGE_KEYWORDS if keyword in wedge_text}
    breakdown["wedge_fit"] = min(20, len(wedge_hits) * 4)
    if wedge_hits:
        reasons.append("Wedge keywords found: " + ", ".join(sorted(wedge_hits)) + ".")
    else:
        reasons.append("No wedge keywords found.")

    total = sum(breakdown.values())
    return FitScore(total=total, breakdown=breakdown, reasons=reasons)