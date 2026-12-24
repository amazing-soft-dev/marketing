"""Normalize public post media metadata. No file downloads."""

from __future__ import annotations

import re
from typing import Any

ISO_DURATION_RE = re.compile(r"^PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$")


def parse_iso_duration(value: str | None) -> int | None:
    if not value:
        return None
    match = ISO_DURATION_RE.fullmatch(value.strip())
    if not match:
        return None
    hours = int(match.group(1) or 0)
    minutes = int(match.group(2) or 0)
    seconds = int(match.group(3) or 0)
    return hours * 3600 + minutes * 60 + seconds


def telegram_media_fields(message: Any, username: str) -> dict[str, Any]:
    media_type = "text"
    duration = None
    if getattr(message, "grouped_id", None):
        media_type = "album"
    elif getattr(message, "gif", None):
        media_type = "gif"
    elif getattr(message, "video", None):
        media_type = "video"
        duration = getattr(message.video, "duration", None)
    elif getattr(message, "photo", None):
        media_type = "photo"
    elif getattr(message, "document", None):
        media_type = "unknown"
    return {
        "media_type": media_type,
        "duration_seconds": int(duration) if duration is not None else None,
        "preview_url": None,
        "post_url": f"https://t.me/{username}/{message.id}",
        "media_missing": None,
        "video_url": None,
    }


def _best_mp4(variants: list[dict[str, Any]] | None) -> str | None:
    mp4s = [
        item
        for item in (variants or [])
        if item.get("content_type") == "video/mp4" and item.get("url")
    ]
    if not mp4s:
        return None
    mp4s.sort(key=lambda item: int(item.get("bit_rate") or 0), reverse=True)
    return str(mp4s[0]["url"])


def x_media_fields(item: dict[str, Any], includes: dict[str, Any] | None, username: str) -> dict[str, Any]:
    post_id = item.get("id")
    post_url = f"https://x.com/{username}/status/{post_id}"
    keys = ((item.get("attachments") or {}).get("media_keys")) or []
    if not keys:
        return {
            "media_type": "text",
            "duration_seconds": None,
            "preview_url": None,
            "post_url": post_url,
            "media_missing": None,
            "video_url": None,
        }
    media_by_key = {
        media.get("media_key"): media
        for media in ((includes or {}).get("media") or [])
        if media.get("media_key")
    }
    matched = [media_by_key[key] for key in keys if key in media_by_key]
    if not matched:
        return {
            "media_type": "unknown",
            "duration_seconds": None,
            "preview_url": None,
            "post_url": post_url,
            "media_missing": "expansion_missing",
            "video_url": None,
        }
    media = matched[0]
    raw_type = media.get("type")
    if raw_type == "animated_gif":
        media_type = "gif"
    elif raw_type in {"photo", "video"}:
        media_type = raw_type
    else:
        media_type = "unknown"
    duration_ms = media.get("duration_ms")
    duration = int(duration_ms / 1000) if duration_ms is not None else None
    preview = media.get("url") or media.get("preview_image_url")
    return {
        "media_type": media_type,
        "duration_seconds": duration,
        "preview_url": preview,
        "post_url": post_url,
        "media_missing": None if media_type != "unknown" else "unsupported_media_type",
        "video_url": _best_mp4(media.get("variants")),
    }


def youtube_media_fields(video: dict[str, Any]) -> dict[str, Any]:
    snippet = video.get("snippet") or {}
    thumbs = snippet.get("thumbnails") or {}
    preview = None
    for size in ("maxres", "standard", "high", "medium", "default"):
        candidate = (thumbs.get(size) or {}).get("url")
        if candidate:
            preview = candidate
            break
    video_id = video.get("id")
    return {
        "media_type": "video",
        "description": snippet.get("description"),
        "duration_seconds": parse_iso_duration((video.get("contentDetails") or {}).get("duration")),
        "preview_url": preview,
        "post_url": f"https://www.youtube.com/watch?v={video_id}",
        "media_missing": None,
        "video_url": None,
    }
