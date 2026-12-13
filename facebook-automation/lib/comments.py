"""Chooses an answer for a customer comment."""
from __future__ import annotations

from . import ai


def faq_answer(text: str, faq: dict) -> str | None:
    low = (text or "").lower()
    for item in faq.get("answers", []):
        if any(k.lower() in low for k in item.get("keywords", [])):
            return item["reply"]
    return None


def ai_answer(text: str, post_text: str, settings: dict, faq: dict) -> str | None:
    facts = "\n".join(f"- {i['reply']}" for i in faq.get("answers", []))
    system = (
        f"You answer Facebook comments for {settings.get('brand_name')}, "
        f"{settings.get('business_description', '')} Phone: {settings.get('phone')}. "
        f"Address: {settings.get('address')}.\n"
        f"Known facts you may use:\n{facts}\n"
        "Rules: reply in the commenter's language (Bangla or English), at most 2 short sentences, "
        "friendly and polite. Never invent prices, stock or promises; for those, ask them to "
        "message the page or call. If the comment is spam, abusive, or needs no answer, "
        'reply with exactly SKIP. Answer with JSON only: {"reply": "<text or SKIP>"}'
    )
    user = f"Post: {post_text[:500]}\nComment: {text}"
    reply = str(ai.parse_json(ai.ask(system, user, 200)).get("reply", "")).strip()
    return None if not reply or reply.upper() == "SKIP" else reply


def choose_reply(text: str, post_text: str, settings: dict, faq: dict) -> str | None:
    """FAQ first (free and predictable), then Claude if enabled, then the default reply."""
    if not (text or "").strip():
        return None  # sticker/photo-only comment
    answer = faq_answer(text, faq)
    if answer:
        return answer
    if ai.enabled() and faq.get("use_ai_replies", True):
        try:
            return ai_answer(text, post_text, settings, faq)
        except Exception as exc:
            print(f"  ! AI reply skipped: {exc}")
    return faq.get("default_reply") or None
