"""Collect a public Telegram bot or Mini App landing page. Do not scrape the Mini App UI."""

from __future__ import annotations

import re
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup

from intel.config import http_timeout
from intel.evidence import save_evidence
from intel.schema import envelope, missing_field, utc_now

MONTHLY_RE = re.compile(r"([\d\s\u00a0,]+)\s+monthly users", re.I)
DAILY_RE = re.compile(r"([\d\s\u00a0,]+)\s+(?:users per day|daily users)", re.I)
SUBSCRIBER_RE = re.compile(r"([\d\s\u00a0,]+)\s+subscribers", re.I)


def _handle(value: str) -> str:
    text = (value or "").strip()
    if "t.me/" in text or "telegram.me/" in text:
        parsed = urlparse(text if "://" in text else f"https://{text}")
        parts = [part for part in parsed.path.split("/") if part]
        text = parts[0] if parts else ""
    return text.lstrip("@").strip().lower()


def _parse_count(match: re.Match[str] | None) -> int | None:
    if match is None:
        return None
    digits = re.sub(r"[^\d]", "", match.group(1))
    if not digits:
        return None
    return int(digits)


def collect_telegram_bot(handle: str) -> dict:
    bot = _handle(handle)
    if not bot:
        return envelope(
            ok=False,
            found=False,
            missing=[missing_field("handle", "invalid")],
            error="invalid_handle",
        )
    url = f"https://t.me/{bot}"
    try:
        response = httpx.get(
            url,
            timeout=http_timeout(),
            follow_redirects=True,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9",
            },
        )
    except httpx.HTTPError as exc:
        return envelope(
            ok=False,
            found=False,
            source_url=url,
            missing=[missing_field("page", "request_failed")],
            error=str(exc),
        )
    if response.status_code >= 400:
        return envelope(
            ok=False,
            found=False,
            source_url=url,
            missing=[missing_field("page", f"http_{response.status_code}")],
            error="http_error",
        )

    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    title = soup.title.get_text(" ", strip=True) if soup.title else None
    extra_node = soup.select_one(".tgme_page_extra")
    extra = extra_node.get_text(" ", strip=True) if extra_node else ""
    text = soup.get_text("\n", strip=True)
    monthly_users = _parse_count(MONTHLY_RE.search(extra) or MONTHLY_RE.search(text))
    users_per_day = _parse_count(DAILY_RE.search(extra) or DAILY_RE.search(text))
    subscribers = _parse_count(SUBSCRIBER_RE.search(extra) or SUBSCRIBER_RE.search(text))
    evidence_id = f"tgbot_{bot}"
    missing = []
    if monthly_users is None:
        missing.append(missing_field("monthly_users", "not_public"))
    if users_per_day is None:
        missing.append(missing_field("users_per_day", "not_public"))
    data = {
        "handle": bot,
        "url": str(response.url),
        "title": title,
        "page_extra": extra,
        "text": text[:20000],
        "monthly_users": monthly_users,
        "users_per_day": users_per_day,
        "subscribers": subscribers,
        "posts": [],
    }
    save_evidence(
        evidence_id,
        {
            "kind": "telegram_bot",
            "source_url": str(response.url),
            "collected_at": utc_now(),
            "data": data,
            "missing": missing,
        },
    )
    return envelope(
        ok=True,
        found=True,
        source_url=str(response.url),
        evidence_id=evidence_id,
        data={key: value for key, value in data.items() if key != "text"},
        missing=missing,
    )
