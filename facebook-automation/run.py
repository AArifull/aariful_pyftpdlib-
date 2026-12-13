#!/usr/bin/env python3
"""Eagle Eye Tech (Cyber Den) - Facebook Page automation.

  python run.py posts      publish due posts from Google Calendar (after review)
  python run.py comments   answer new customer comments
  python run.py all        both
  add --dry-run            show what would happen, change nothing

Secrets come from environment variables (GitHub Actions secrets):
  FB_PAGE_ID, FB_PAGE_TOKEN, GCAL_ICS_URL, optional ANTHROPIC_API_KEY
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from lib import ical
from lib.comments import choose_reply
from lib.graph import Graph, GraphError
from lib.review import build_post, review_post

HERE = Path(__file__).resolve().parent
CONFIG = HERE / "config"
STATE_FILE = HERE / "state" / "fb_state.json"
KEEP_STATE = 2000  # remembered ids per list


def load_json(path: Path, default=None):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default if default is not None else {}


def save_state(state: dict) -> None:
    for key in ("posted", "rejected", "replied"):
        state[key] = state.get(key, [])[-KEEP_STATE:]
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def env(name: str, required: bool = True) -> str:
    value = os.environ.get(name, "").strip()
    if required and not value:
        sys.exit(f"Missing secret/env: {name}  (see facebook-automation/README.md)")
    return value


def summary(line: str) -> None:
    """Write to the GitHub Actions run summary (and the log)."""
    print(line)
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")


def open_issue(title: str, body: str) -> None:
    """Notify the owner with a GitHub issue (GitHub emails it)."""
    token, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not token or not repo:
        return
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/issues", method="POST",
        data=json.dumps({"title": title, "body": body, "labels": ["facebook-automation"]}).encode(),
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
    try:
        urllib.request.urlopen(req, timeout=30).read()
    except Exception as exc:
        print(f"  ! could not open issue: {exc}")


# --------------------------------------------------------------------------
def run_posts(graph: Graph | None, settings: dict, rules: dict, state: dict, dry: bool) -> int:
    prefix = settings.get("calendar_title_prefix", "FB:")
    now = datetime.now(timezone.utc)
    events = ical.parse_ics(ical.fetch_ics(env("GCAL_ICS_URL")), settings.get("timezone", "Asia/Dhaka"))
    due = ical.due_events(events, now, prefix, timedelta(hours=settings.get("lookback_hours", 6)))
    done = set(state.get("posted", [])) | set(state.get("rejected", []))
    due = [e for e in due if e.key not in done]
    summary(f"### পোস্ট: ক্যালেন্ডারে {len(events)}টি ইভেন্ট, এখন পোস্ট করার মতো {len(due)}টি")
    failures = 0
    for event in due[: settings.get("max_posts_per_run", 3)]:
        post = build_post(event.summary, event.description, prefix)
        result = review_post(post, rules, settings)
        label = f"'{event.summary}' ({event.start:%Y-%m-%d %H:%M} UTC)"
        if not result.approved:
            summary(f"- ❌ বাতিল: {label}: " + "; ".join(result.reasons))
            if not dry:
                state.setdefault("rejected", []).append(event.key)
                open_issue(f"পোস্ট বাতিল হয়েছে: {event.summary}",
                           "রিভিউতে এই পোস্টটা পাস করেনি, তাই Facebook-এ যায়নি।\n\n"
                           + "\n".join(f"- {r}" for r in result.reasons)
                           + "\n\nঠিক করতে: ক্যালেন্ডারে লেখা বদলান, তারপর ইভেন্টটা নতুন সময়ে সরিয়ে দিন।\n\n"
                           f"---\n{post.message}")
            continue
        if dry:
            summary(f"- 🧪 (dry-run) পোস্ট হতো: {label}" + (" + ছবি" if post.image_url else ""))
            continue
        try:
            post_id = graph.publish(post.message, post.image_url, post.link)
            state.setdefault("posted", []).append(event.key)
            summary(f"- ✅ পোস্ট হয়েছে: {label} → {post_id}")
        except GraphError as exc:
            failures += 1
            summary(f"- ⚠️ পোস্ট ব্যর্থ: {label}: {exc}")
    return failures


def run_comments(graph: Graph, settings: dict, faq: dict, state: dict, dry: bool) -> int:
    now = datetime.now(timezone.utc)
    max_age = timedelta(hours=faq.get("max_comment_age_hours", 48))
    replied = set(state.get("replied", []))
    budget = faq.get("max_replies_per_run", 15)
    count = 0
    for post in graph.recent_posts(faq.get("posts_to_check", 10)):
        for c in graph.comments(post["id"]):
            if budget <= 0:
                break
            cid = c["id"]
            created = datetime.strptime(c["created_time"], "%Y-%m-%dT%H:%M:%S%z")
            if cid in replied or now - created > max_age:
                continue
            if c.get("from", {}).get("id") == graph.page_id:
                continue
            # Already answered by hand? Then just remember it.
            if c.get("comment_count") and any(r.get("from", {}).get("id") == graph.page_id
                                              for r in graph.replies(cid)):
                state.setdefault("replied", []).append(cid)
                continue
            answer = choose_reply(c.get("message", ""), post.get("message", ""), settings, faq)
            if not answer:
                state.setdefault("replied", []).append(cid)  # nothing to say; don't re-check
                continue
            budget -= 1
            count += 1
            short = (c.get("message") or "")[:60].replace("\n", " ")
            if dry:
                summary(f"- 🧪 (dry-run) \"{short}\" → \"{answer}\"")
                continue
            try:
                graph.reply(cid, answer)
                state.setdefault("replied", []).append(cid)
                summary(f"- 💬 উত্তর দিয়েছি: \"{short}\"")
            except GraphError as exc:
                summary(f"- ⚠️ উত্তর ব্যর্থ: \"{short}\": {exc}")
                return 1
    summary(f"### কমেন্ট: {count}টি নতুন কমেন্টের উত্তর")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("task", choices=["posts", "comments", "all"])
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    dry = args.dry_run or os.environ.get("DRY_RUN", "").lower() in ("1", "true", "yes")

    settings = load_json(CONFIG / "settings.json")
    rules = load_json(CONFIG / "review_rules.json")
    faq = load_json(CONFIG / "faq.json")
    state = load_json(STATE_FILE, {"posted": [], "rejected": [], "replied": []})

    needs_fb = not dry or args.task != "posts"
    graph = Graph(env("FB_PAGE_ID"), env("FB_PAGE_TOKEN"),
                  os.environ.get("GRAPH_API_VERSION", "v23.0")) if needs_fb else None
    if dry:
        summary("> 🧪 **Dry-run:** কিছুই পোস্ট বা উত্তর করা হবে না, শুধু দেখানো হবে।")

    failures = 0
    if args.task in ("posts", "all"):
        failures += run_posts(graph, settings, rules, state, dry)
    if args.task in ("comments", "all"):
        if settings.get("auto_reply_comments", True):
            failures += run_comments(graph, settings, faq, state, dry)
        else:
            summary("### কমেন্ট: অটো-উত্তর বন্ধ আছে (settings.json)")
    if not dry:
        save_state(state)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
