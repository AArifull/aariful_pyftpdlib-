"""Offline tests: run with  python -m unittest discover -s tests  (from facebook-automation/)."""
import os
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.pop("ANTHROPIC_API_KEY", None)  # tests must never call the API

from lib import ical  # noqa: E402
from lib.comments import choose_reply, faq_answer  # noqa: E402
from lib.review import build_post, rule_review  # noqa: E402

ICS = (
    "BEGIN:VCALENDAR\r\nVERSION:2.0\r\n"
    "BEGIN:VEVENT\r\nUID:abc123@google.com\r\nDTSTART:20261215T030000Z\r\n"
    "SUMMARY:FB: নতুন গেমিং পিসি এসেছে\r\n"
    "DESCRIPTION:Ryzen 5 গেমিং পিসি এখন স্টকে।\\nদাম জানতে মেসেজ দিন।\\nimage: https://exa\r\n"
    " mple.com/pc.jpg\r\nEND:VEVENT\r\n"
    "BEGIN:VEVENT\r\nUID:local1\r\nDTSTART;TZID=Asia/Dhaka:20261215T150000\r\n"
    "SUMMARY:FB: বিকেলের অফার\r\nDESCRIPTION:<b>আজ</b> সব কিবোর্ডে ছাড়!<br>link: https://example.com/offer\r\n"
    "END:VEVENT\r\n"
    "BEGIN:VEVENT\r\nUID:meeting\r\nDTSTART:20261215T040000Z\r\nSUMMARY:Dentist\r\nEND:VEVENT\r\n"
    "BEGIN:VEVENT\r\nUID:allday\r\nDTSTART;VALUE=DATE:20261216\r\nSUMMARY:FB: বিজয় দিবসের শুভেচ্ছা\r\nEND:VEVENT\r\n"
    "BEGIN:VEVENT\r\nUID:gone\r\nDTSTART:20261215T030000Z\r\nSUMMARY:FB: cancelled\r\nSTATUS:CANCELLED\r\nEND:VEVENT\r\n"
    "END:VCALENDAR\r\n"
)


class IcalTests(unittest.TestCase):
    def setUp(self):
        self.events = {e.uid: e for e in ical.parse_ics(ICS)}

    def test_parses_utc_tzid_allday_and_skips_cancelled(self):
        self.assertEqual(set(self.events), {"abc123@google.com", "local1", "meeting", "allday"})
        self.assertEqual(self.events["abc123@google.com"].start, datetime(2026, 12, 15, 3, 0, tzinfo=timezone.utc))
        # 15:00 Dhaka (UTC+6) = 09:00 UTC
        self.assertEqual(self.events["local1"].start, datetime(2026, 12, 15, 9, 0, tzinfo=timezone.utc))
        # all-day -> 09:00 Dhaka = 03:00 UTC
        self.assertEqual(self.events["allday"].start, datetime(2026, 12, 16, 3, 0, tzinfo=timezone.utc))

    def test_unfold_and_unescape(self):
        desc = self.events["abc123@google.com"].description
        self.assertIn("\n", desc)
        self.assertIn("https://example.com/pc.jpg", desc)

    def test_due_only_prefixed_and_in_window(self):
        now = datetime(2026, 12, 15, 9, 10, tzinfo=timezone.utc)
        due = ical.due_events(list(self.events.values()), now, "FB:", timedelta(hours=7))
        self.assertEqual([e.uid for e in due], ["abc123@google.com", "local1"])
        early = ical.due_events(list(self.events.values()), now - timedelta(hours=7), "FB:", timedelta(hours=6))
        self.assertEqual(early, [])


class ReviewTests(unittest.TestCase):
    rules = {"min_length": 20, "max_length": 3000, "max_hashtags": 3,
             "banned_words": ["casino", "জুয়া"], "required_words": []}

    def test_build_post_extracts_image_and_title(self):
        e = ical.parse_ics(ICS)[0]
        post = build_post(e.summary, e.description, "FB:")
        self.assertEqual(post.image_url, "https://example.com/pc.jpg")
        self.assertTrue(post.message.startswith("নতুন গেমিং পিসি এসেছে"))
        self.assertNotIn("image:", post.message)

    def test_build_post_strips_html_and_link(self):
        e = [x for x in ical.parse_ics(ICS) if x.uid == "local1"][0]
        post = build_post(e.summary, e.description, "FB:")
        self.assertEqual(post.link, "https://example.com/offer")
        self.assertNotIn("<b>", post.message)

    def test_rules(self):
        from lib.review import Post
        self.assertTrue(rule_review(Post("এটা একটা সাধারণ ভালো পোস্ট, সবাইকে ধন্যবাদ।"), self.rules).approved)
        self.assertFalse(rule_review(Post("ছোট"), self.rules).approved)
        bad = rule_review(Post("আজ casino খেলুন আর জিতুন অনেক টাকা ভাই"), self.rules)
        self.assertFalse(bad.approved)
        self.assertTrue(any("casino" in r for r in bad.reasons))
        self.assertFalse(rule_review(Post("অনেক হ্যাশট্যাগ #a #b #c #d দিয়ে লেখা পোস্ট"), self.rules).approved)


class CommentTests(unittest.TestCase):
    faq = {"default_reply": "ধন্যবাদ!", "use_ai_replies": True,
           "answers": [{"keywords": ["দাম", "price"], "reply": "মেসেজ দিন"}]}

    def test_faq_then_default(self):
        self.assertEqual(faq_answer("ভাই দাম কত?", self.faq), "মেসেজ দিন")
        self.assertEqual(choose_reply("Price?", "", {}, self.faq), "মেসেজ দিন")
        self.assertEqual(choose_reply("অসাধারণ!", "", {}, self.faq), "ধন্যবাদ!")
        self.assertIsNone(choose_reply("", "", {}, self.faq))


if __name__ == "__main__":
    unittest.main()
