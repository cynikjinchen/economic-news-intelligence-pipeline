from __future__ import annotations

import re
from datetime import date, datetime
from typing import Any
from zoneinfo import ZoneInfo

from .utils import parse_datetime


def parse_entry_published_datetime(
    entry: Any,
    link: str,
    title: str,
    summary: str,
    source_timezone: str,
) -> tuple[datetime | None, str | None, set[str]]:
    candidates = [
        ("published", entry.get("published")),
        ("pubDate", entry.get("pubDate")),
        ("updated", entry.get("updated")),
        ("dc_date", entry.get("dc_date") or entry.get("dc:date")),
    ]
    fields: set[str] = set()
    for field, value in candidates:
        if not value:
            continue
        parsed = parse_datetime(value, source_timezone)
        if parsed:
            fields.add(field)
            return parsed, value, fields

    fallback_date = parse_date_from_text(f"{link} {title} {summary}")
    if fallback_date:
        fields.add("url_date")
        return datetime.combine(fallback_date, datetime.min.time(), tzinfo=ZoneInfo(source_timezone)), None, fields
    return None, None, fields


def parse_date_from_text(text: str) -> date | None:
    patterns = [
        r"\[?((?:19|20)\d{2})[-/]([01]?\d)[-/]([0-3]?\d)\]?",
        r"((?:19|20)\d{2})年([01]?\d)月([0-3]?\d)日",
        r"((?:19|20)\d{2})([01]\d)([0-3]\d)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if not match:
            continue
        year, month, day = (int(part) for part in match.groups())
        try:
            return date(year, month, day)
        except ValueError:
            continue
    return None


def item_dates(
    published: datetime | None,
    source_timezone: str,
    target_timezone: str,
) -> tuple[date | None, date | None]:
    if not published:
        return None, None
    source_dt = published.astimezone(ZoneInfo(source_timezone))
    target_dt = published.astimezone(ZoneInfo(target_timezone))
    return source_dt.date(), target_dt.date()


def possible_republished_old_story(
    url: str,
    title: str,
    summary: str,
    published_date: date | None,
) -> bool:
    if not published_date:
        return False
    embedded_date = parse_date_from_text(f"{url} {title}")
    if not embedded_date:
        return False
    return (published_date - embedded_date).days > 2
