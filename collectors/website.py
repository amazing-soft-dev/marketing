"""Collect a public website snapshot."""

from __future__ import annotations

from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup

from intel.config import http_timeout
from intel.evidence import save_evidence
from intel.offers import extract_from_text
from intel.schema import envelope, missing_field, utc_now


def collect_website(url: str) -> dict:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return envelope(
            ok=False,
            found=False,
            source_url=url,
            missing=[missing_field("url", "invalid")],
            error="invalid_url",
        )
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
    text = soup.get_text("\n", strip=True)
    links = sorted({a.get("href") for a in soup.find_all("a") if a.get("href")})
    ctas = []
    for node in soup.find_all(["a", "button"]):
        label = node.get_text(" ", strip=True)
        if label and any(token in label.lower() for token in ("sign", "join", "play", "deposit", "bonus", "register")):
            ctas.append(label)
    extracted = extract_from_text(text)
    host = parsed.netloc.replace(".", "_")
    evidence_id = f"web_{host}"
    data = {
        "url": str(response.url),
        "status_code": response.status_code,
        "title": title,
        "text": text[:20000],
        "links": links[:200],
        "ctas": ctas[:50],
        "offers": extracted,
        "posts": [],
    }
    missing = [
        missing_field("traffic", "not_public"),
        missing_field("revenue", "not_public"),
        missing_field("ftd", "not_public"),
    ]
    save_evidence(
        evidence_id,
        {
            "kind": "website",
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
        data={k: v for k, v in data.items() if k != "text"},
        missing=missing,
    )
