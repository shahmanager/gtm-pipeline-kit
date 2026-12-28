from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import date, datetime
from typing import Optional


REQUIRED_FIELDS = (
    "company",
    "website",
    "segment",
    "persona",
    "public_signal",
    "signal_url",
    "signal_date",
    "notes",
)


@dataclass
class Account:
    company: str
    website: str = ""
    segment: str = ""
    persona: str = ""
    public_signal: str = ""
    signal_url: str = ""
    signal_date: str = ""
    notes: str = ""

    def validate(self) -> list[str]:
        errors: list[str] = []
        if not self.company.strip():
            errors.append("company is required")
        if self.signal_url and not self.signal_url.startswith(("http://", "https://")):
            errors.append("signal_url must be an http or https URL")
        if self.signal_date:
            try:
                date.fromisoformat(self.signal_date)
            except ValueError:
                errors.append("signal_date must use YYYY-MM-DD")
        return errors

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class FitScore:
    total: int
    breakdown: dict[str, int]
    reasons: list[str]


@dataclass
class Hook:
    text: str
    verified: bool
    source_url: Optional[str]
    source_date: Optional[str]


@dataclass
class StageEvent:
    timestamp: str
    company: str
    from_stage: Optional[str]
    to_stage: str
    note: str = ""
    demo: bool = False

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "StageEvent":
        return cls(
            timestamp=data["timestamp"],
            company=data["company"],
            from_stage=data.get("from_stage"),
            to_stage=data["to_stage"],
            note=data.get("note", ""),
            demo=bool(data.get("demo", False)),
        )