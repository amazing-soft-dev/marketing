"""Collect public Kick channel status. Kick has no official public API."""

from __future__ import annotations

import httpx

from intel.config import http_timeout
from intel.evidence import load_evidence, save_evidence
from intel.schema import envelope, missing_field, utc_now
from intel.snapshots import merge_audience_snapshots


def collect_kick(slug: str) -> dict:
    channel = slug.strip().lstrip("@")
    url = f"https://kick.com/api/v2/channels/{channel}"
    try:
        response = httpx.get(url, timeout=http_timeout(), headers={"User-Agent": "competitor-intel/1.0", "Accept": "application/json"})
    except httpx.HTTPError as exc:
        return envelope(ok=False, found=False, source_url=f"https://kick.com/{channel}", error=str(exc), missing=[missing_field("channel", "request_failed")])
    if response.status_code == 404:
        return envelope(ok=True, found=False, source_url=f"https://kick.com/{channel}", missing=[missing_field("channel", "not_found")])
    if response.status_code >= 400:
        return envelope(
            ok=False,
            found=False,
            source_url=f"https://kick.com/{channel}",
            missing=[missing_field("channel", f"http_{response.status_code}")],
            warnings=["kick_public_endpoint_unavailable"],
            error="http_error",
        )
    body = response.json() or {}
    livestream = body.get("livestream") or {}
    evidence_id = f"kick_{channel.lower()}"
    collected_at = utc_now()
    previous_data = (load_evidence(evidence_id) or {}).get("data") or {}
    followers = body.get("followers_count") or body.get("followersCount")
    data = {
        "slug": channel,
        "followers": followers,
        "live": bool(livestream),
        "viewers": livestream.get("viewer_count") if livestream else None,
        "title": livestream.get("session_title") if livestream else None,
        "posts": [],
        "audience_snapshots": merge_audience_snapshots(previous_data.get("audience_snapshots"), collected_at, followers),
    }
    missing = [
        missing_field("post_history", "not_available"),
        missing_field("revenue", "not_public"),
        missing_field("ftd", "not_public"),
    ]
    save_evidence(evidence_id, {"kind": "kick", "source_url": f"https://kick.com/{channel}", "collected_at": collected_at, "data": data, "missing": missing})
    return envelope(ok=True, found=True, source_url=f"https://kick.com/{channel}", evidence_id=evidence_id, data=data, missing=missing)
