"""Turns a calendar event into a post and checks it before publishing."""
from __future__ import annotations

import html
import re
from dataclasses import dataclass, field

from . import ai

IMAGE_KEYS = ("image:", "img:", "photo:", "ছবি:")
LINK_KEYS = ("link:", "url:", "লিংক:", "লিঙ্ক:")
URL_RE = re.compile(r"https?://\S+")


@dataclass
class Post:
    message: str
    image_url: str | None = None
    link: str | None = None


@dataclass
class Review:
    approved: bool
    reasons: list[str] = field(default_factory=list)


def _plain(text: str) -> str:
    """Google Calendar sometimes stores descriptions as HTML."""
    text = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</li>", "\n", text)
    text = re.sub(r"(?i)<a\s[^>]*href=\"([^\"]+)\"[^>]*>.*?</a>", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def build_post(summary: str, description: str, prefix: str) -> Post:
    title = summary.strip()
    if prefix and title.lower().startswith(prefix.strip().lower()):
        title = title[len(prefix.strip()):].strip(" :-–")
    image = link = None
    body_lines = []
    for line in _plain(description).split("\n"):
        low = line.strip().lower()
        key = next((k for k in IMAGE_KEYS if low.startswith(k)), None)
        if key and URL_RE.search(line):
            image = URL_RE.search(line).group(0)
            continue
        key = next((k for k in LINK_KEYS if low.startswith(k)), None)
        if key and URL_RE.search(line):
            link = URL_RE.search(line).group(0)
            continue
        body_lines.append(line.rstrip())
    body = "\n".join(body_lines).strip()
    # The title becomes the first line unless the body already starts with it.
    message = body if (not title or body.startswith(title)) else f"{title}\n\n{body}".strip()
    return Post(message=message, image_url=image, link=link)


def rule_review(post: Post, rules: dict) -> Review:
    reasons = []
    text = post.message
    if len(text) < rules.get("min_length", 0):
        reasons.append(f"লেখা খুব ছোট ({len(text)} অক্ষর, কমপক্ষে {rules['min_length']} দরকার)")
    if len(text) > rules.get("max_length", 63206):
        reasons.append(f"লেখা খুব বড় ({len(text)} অক্ষর, সর্বোচ্চ {rules['max_length']})")
    low = text.lower()
    for word in rules.get("banned_words", []):
        if word.lower() in low:
            reasons.append(f"নিষিদ্ধ শব্দ আছে: \"{word}\"")
    for word in rules.get("required_words", []):
        if word.lower() not in low:
            reasons.append(f"এই শব্দটা থাকা দরকার কিন্তু নেই: \"{word}\"")
    if rules.get("max_hashtags") is not None and text.count("#") > rules["max_hashtags"]:
        reasons.append(f"হ্যাশট্যাগ বেশি ({text.count('#')}টি, সর্বোচ্চ {rules['max_hashtags']})")
    if "{{" in text or "TODO" in text:
        reasons.append("লেখায় অসমাপ্ত অংশ আছে ({{...}} বা TODO)")
    return Review(approved=not reasons, reasons=reasons)


def ai_review(post: Post, settings: dict) -> Review:
    system = (
        "You review Facebook posts for a small computer business before they are published. "
        f"Business: {settings.get('brand_name')}. {settings.get('business_description', '')} "
        "Reject a post only for a real problem: false or misleading claims, offensive or "
        "political content, gambling or betting promotion, wrong brand name, personal data, "
        "or text that is clearly broken or unfinished. Bangla and English are both fine. "
        'Answer with JSON only: {"approved": true|false, "reason": "<short reason in Bangla>"}'
    )
    answer = ai.ask(system, f"Post text:\n{post.message}\n\nImage: {post.image_url or 'none'}", 200)
    data = ai.parse_json(answer)
    approved = bool(data.get("approved"))
    return Review(approved=approved, reasons=[] if approved else [f"AI: {data.get('reason', '')}"])


def review_post(post: Post, rules: dict, settings: dict) -> Review:
    result = rule_review(post, rules)
    if not result.approved or not rules.get("use_ai_review", True) or not ai.enabled():
        return result
    try:
        return ai_review(post, settings)
    except Exception as exc:  # AI trouble must not block the schedule
        print(f"  ! AI review skipped: {exc}")
        return result
