"""Minimal reader for a Google Calendar "secret address in iCal format".

Only the standard library is used, so the automation needs no `pip install`.
Recurring events (RRULE) are not expanded: create one calendar event per post.
"""
from __future__ import annotations

import urllib.request
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo


@dataclass
class CalendarEvent:
    uid: str
    start: datetime          # always timezone-aware (UTC)
    summary: str
    description: str = ""
    recurring: bool = False
    raw: dict = field(default_factory=dict)

    @property
    def key(self) -> str:
        """Unique id for one scheduled post (event id + its start time)."""
        return f"{self.uid}@{self.start.strftime('%Y%m%dT%H%M%SZ')}"


def fetch_ics(url: str, timeout: int = 30) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "cyberden-fb-automation/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def _unfold(text: str) -> list[str]:
    """RFC 5545: a line starting with a space or tab continues the previous one."""
    lines: list[str] = []
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line[:1] in (" ", "\t") and lines:
            lines[-1] += line[1:]
        else:
            lines.append(line)
    return lines


def _unescape(value: str) -> str:
    out, i = [], 0
    while i < len(value):
        ch = value[i]
        if ch == "\\" and i + 1 < len(value):
            nxt = value[i + 1]
            out.append("\n" if nxt in "nN" else nxt)
            i += 2
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def _parse_dt(params: dict, value: str, default_tz: str) -> datetime:
    value = value.strip()
    if params.get("VALUE") == "DATE" or (len(value) == 8 and value.isdigit()):
        d = date(int(value[0:4]), int(value[4:6]), int(value[6:8]))
        # An all-day event is posted at 09:00 local time.
        local = datetime(d.year, d.month, d.day, 9, 0, tzinfo=ZoneInfo(default_tz))
        return local.astimezone(timezone.utc)
    utc = value.endswith("Z")
    value = value.rstrip("Z")
    dt = datetime.strptime(value, "%Y%m%dT%H%M%S")
    if utc:
        return dt.replace(tzinfo=timezone.utc)
    tz = ZoneInfo(params.get("TZID", default_tz))
    return dt.replace(tzinfo=tz).astimezone(timezone.utc)


def parse_ics(text: str, default_tz: str = "Asia/Dhaka") -> list[CalendarEvent]:
    events: list[CalendarEvent] = []
    current: dict | None = None
    for line in _unfold(text):
        if line == "BEGIN:VEVENT":
            current = {}
            continue
        if line == "END:VEVENT":
            if current is not None and "DTSTART" in current and current.get("STATUS", "") != "CANCELLED":
                params, value = current["DTSTART"]
                try:
                    start = _parse_dt(params, value, default_tz)
                except ValueError:
                    current = None
                    continue
                events.append(CalendarEvent(
                    uid=current.get("UID", ("", ""))[1] or value,
                    start=start,
                    summary=_unescape(current.get("SUMMARY", ({}, ""))[1]),
                    description=_unescape(current.get("DESCRIPTION", ({}, ""))[1]),
                    recurring="RRULE" in current,
                    raw={k: v[1] for k, v in current.items()},
                ))
            current = None
            continue
        if current is None or ":" not in line:
            continue
        head, value = line.split(":", 1)
        parts = head.split(";")
        name = parts[0].upper()
        params = {}
        for p in parts[1:]:
            if "=" in p:
                k, v = p.split("=", 1)
                params[k.upper()] = v.strip('"')
        if name == "STATUS":
            current[name] = value.strip().upper()
        else:
            current[name] = (params, value)
    return events


def due_events(events: list[CalendarEvent], now: datetime, prefix: str,
               lookback: timedelta) -> list[CalendarEvent]:
    """Events whose start time has arrived (within the look-back window)
    and whose title starts with the prefix, oldest first."""
    prefix_l = prefix.strip().lower()
    out = [e for e in events
           if (not prefix_l or e.summary.strip().lower().startswith(prefix_l))
           and now - lookback <= e.start <= now]
    return sorted(out, key=lambda e: e.start)
