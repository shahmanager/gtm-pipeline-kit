from __future__ import annotations

import json
import os
import urllib.request
from typing import Optional


def api_key() -> Optional[str]:
    return os.getenv("OPENROUTER_API_KEY")


def draft_with_openrouter(prompt: str) -> Optional[str]:
    key = api_key()
    if not key:
        return None
    model = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
    }
    request = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.loads(response.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"]
    except Exception:
        return None