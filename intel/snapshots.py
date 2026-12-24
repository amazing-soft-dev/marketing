"""Merge dated snapshots and decide when stored posts may be re-read."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

REACTION_WINDOWS_HOURS = (1, 24, 72)
MEDIA_BACKFILL_KEYS = (
    "media_type",
    "duration_seconds",
    "preview_url",
    "post_url",
    "media_missing",
    "description",
    "video_url",
)


def _backfill_media(existing: dict[str, Any], fresh: dict[str, Any]) -> dict[str, Any]:
    updated = dict(existing)
    for key in MEDIA_BACKFILL_KEYS:
        if key in fresh:
            updated[key] = fresh[key]
    return updated


def parse_time(value: str | None) -> datetime | None:
    if not value:
        return None
    text = value.replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def merge_audience_snapshots(previous: list[dict[str, Any]] | None, collected_at: str, audience: Any) -> list[dict[str, Any]]:
    snapshots = list(previous or [])
    snapshots.append({"collected_at": collected_at, "audience": audience})
    deduped: dict[str, dict[str, Any]] = {}
    for item in snapshots:
        key = str(item.get("collected_at") or "")
        if key:
            deduped[key] = item
    return [deduped[key] for key in sorted(deduped)]


def post_age_hours(published_at: str | None, collected_at: str | None) -> float | None:
    published = parse_time(published_at)
    collected = parse_time(collected_at)
    if published is None or collected is None:
        return None
    return max(0.0, (collected - published).total_seconds() / 3600.0)


def due_reaction_window(published_at: str | None, collected_at: str, recorded_windows: list[int] | None) -> int | None:
    age = post_age_hours(published_at, collected_at)
    if age is None:
        return None
    recorded = set(recorded_windows or [])
    due = None
    for window in REACTION_WINDOWS_HOURS:
        if age >= window and window not in recorded:
            due = window
    return due


def merge_posts(
    previous_posts: list[dict[str, Any]] | None,
    fresh_posts: list[dict[str, Any]],
    collected_at: str,
    id_key: str = "id",
    published_key: str = "date",
) -> list[dict[str, Any]]:
    previous_by_id = {str(post.get(id_key)): post for post in (previous_posts or []) if post.get(id_key) is not None}
    merged: dict[str, dict[str, Any]] = dict(previous_by_id)
    for fresh in fresh_posts:
        post_id = str(fresh.get(id_key))
        existing = previous_by_id.get(post_id)
        published_at = fresh.get(published_key) or fresh.get("created_at") or (existing or {}).get(published_key) or (existing or {}).get("created_at")
        if existing is None:
            record = dict(fresh)
            window = due_reaction_window(published_at, collected_at, [])
            record["reaction_snapshots"] = [
                {
                    "collected_at": collected_at,
                    "window_hours": window,
                    "views": fresh.get("views"),
                    "reactions_total": fresh.get("reactions_total"),
                    "likes": fresh.get("likes"),
                    "forwards": fresh.get("forwards"),
                    "reposts": fresh.get("reposts"),
                }
            ]
            merged[post_id] = record
            continue
        recorded = [item.get("window_hours") for item in existing.get("reaction_snapshots") or [] if item.get("window_hours") is not None]
        window = due_reaction_window(published_at, collected_at, recorded)
        if window is None:
            merged[post_id] = _backfill_media(existing, fresh)
            continue
        updated = dict(existing)
        updated.update(fresh)
        snapshots = list(existing.get("reaction_snapshots") or [])
        snapshots.append(
            {
                "collected_at": collected_at,
                "window_hours": window,
                "views": fresh.get("views"),
                "reactions_total": fresh.get("reactions_total"),
                "likes": fresh.get("likes"),
                "forwards": fresh.get("forwards"),
                "reposts": fresh.get("reposts"),
            }
        )
        updated["reaction_snapshots"] = snapshots
        merged[post_id] = updated
    return list(merged.values())
