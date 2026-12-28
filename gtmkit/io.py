from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Iterable

from .models import Account


def read_accounts_csv(path: str | Path) -> list[Account]:
    accounts: list[Account] = []
    with Path(path).open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            accounts.append(
                Account(
                    company=row.get("company", "").strip(),
                    website=row.get("website", "").strip(),
                    segment=row.get("segment", "").strip(),
                    persona=row.get("persona", "").strip(),
                    public_signal=row.get("public_signal", "").strip(),
                    signal_url=row.get("signal_url", "").strip(),
                    signal_date=row.get("signal_date", "").strip(),
                    notes=row.get("notes", "").strip(),
                )
            )
    return accounts


def read_accounts_json(path: str | Path) -> list[Account]:
    with Path(path).open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if isinstance(data, dict):
        data = data.get("accounts", [])
    accounts: list[Account] = []
    for item in data:
        accounts.append(Account(**{field: item.get(field, "") for field in Account.__dataclass_fields__}))
    return accounts


def read_accounts(path: str | Path) -> list[Account]:
    suffix = Path(path).suffix.lower()
    if suffix == ".json":
        return read_accounts_json(path)
    return read_accounts_csv(path)


def slugify(value: str) -> str:
    safe = "".join(char.lower() if char.isalnum() else "-" for char in value)
    while "--" in safe:
        safe = safe.replace("--", "-")
    return safe.strip("-") or "account"


def write_csv(path: str | Path, rows: Iterable[dict], fieldnames: list[str]) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def write_text(path: str | Path, content: str) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")