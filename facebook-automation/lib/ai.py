"""Optional Claude helper. Used only when the ANTHROPIC_API_KEY secret is set;
without it the automation works with fixed rules and FAQ replies."""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

API_URL = "https://api.anthropic.com/v1/messages"


def enabled() -> bool:
    return bool(os.environ.get("ANTHROPIC_API_KEY"))


def ask(system: str, user: str, max_tokens: int = 400) -> str:
    key = os.environ["ANTHROPIC_API_KEY"]
    body = json.dumps({
        "model": os.environ.get("ANTHROPIC_MODEL", "claude-haiku-5-5"),
        "max_tokens": max_tokens,
        "system": system,
        "messages": [{"role": "user", "content": user}],
    }).encode()
    req = urllib.request.Request(API_URL, data=body, method="POST", headers={
        "x-api-key": key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    })
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"Claude API error {exc.code}: {exc.read().decode(errors='replace')[:300]}") from None
    return "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text").strip()


def parse_json(text: str) -> dict:
    """Pull the first {...} object out of a model answer."""
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end <= start:
        raise ValueError("no JSON object in answer")
    return json.loads(text[start:end + 1])
