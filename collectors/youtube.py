"""Collect public YouTube channel and video counts."""

from __future__ import annotations

import httpx

from collectors.media_meta import youtube_media_fields
from intel.config import http_timeout, youtube_api_key
from intel.evidence import load_evidence, save_evidence
from intel.schema import envelope, missing_field, utc_now
from intel.snapshots import merge_audience_snapshots, merge_posts

API = "https://www.googleapis.com/youtube/v3"


def collect_youtube(handle_or_id: str, max_videos: int = 20) -> dict:
    key = youtube_api_key()
    target = handle_or_id.strip()
    if not key:
        return envelope(
            ok=False,
            found=False,
            missing=[missing_field("YOUTUBE_API_KEY", "credentials_missing")],
            error="credentials_missing",
        )
    params: dict[str, str | int] = {"part": "snippet,statistics", "key": key}
    if target.startswith("UC") and len(target) > 10:
        params["id"] = target
    else:
        params["forHandle"] = target.lstrip("@")
    try:
        channel_resp = httpx.get(f"{API}/channels", params=params, timeout=http_timeout())
    except httpx.HTTPError as exc:
        return envelope(ok=False, found=False, error=str(exc), missing=[missing_field("channel", "request_failed")])
    if channel_resp.status_code >= 400:
        return envelope(
            ok=False,
            found=False,
            missing=[missing_field("channel", f"http_{channel_resp.status_code}")],
            error="http_error",
        )
    items = (channel_resp.json() or {}).get("items") or []
    if not items:
        return envelope(ok=True, found=False, missing=[missing_field("channel", "not_found")])
    channel = items[0]
    stats = channel.get("statistics") or {}
    search_resp = httpx.get(
        f"{API}/search",
        params={
            "part": "id",
            "channelId": channel["id"],
            "maxResults": min(max_videos, 50),
            "order": "date",
            "type": "video",
            "key": key,
        },
        timeout=http_timeout(),
    )
    video_ids = []
    if search_resp.status_code < 400:
        for item in (search_resp.json() or {}).get("items") or []:
            video_id = ((item.get("id") or {}).get("videoId"))
            if video_id:
                video_ids.append(video_id)
    posts = []
    if video_ids:
        videos_resp = httpx.get(
            f"{API}/videos",
            params={"part": "snippet,statistics,contentDetails", "id": ",".join(video_ids), "key": key},
            timeout=http_timeout(),
        )
        if videos_resp.status_code < 400:
            for video in (videos_resp.json() or {}).get("items") or []:
                vstats = video.get("statistics") or {}
                snippet = video.get("snippet") or {}
                post = {
                    "id": video.get("id"),
                    "text": snippet.get("title"),
                    "created_at": snippet.get("publishedAt"),
                    "views": int(vstats["viewCount"]) if vstats.get("viewCount") else None,
                    "likes": int(vstats["likeCount"]) if vstats.get("likeCount") else None,
                    "comments": int(vstats["commentCount"]) if vstats.get("commentCount") else None,
                }
                post.update(youtube_media_fields(video))
                posts.append(post)
    handle = (channel.get("snippet") or {}).get("customUrl") or target
    evidence_id = f"yt_{str(handle).lstrip('@').lower()}"
    collected_at = utc_now()
    previous_data = (load_evidence(evidence_id) or {}).get("data") or {}
    subscribers = int(stats["subscriberCount"]) if stats.get("subscriberCount") else None
    data = {
        "channel_id": channel.get("id"),
        "title": (channel.get("snippet") or {}).get("title"),
        "subscribers": subscribers,
        "posts": merge_posts(previous_data.get("posts"), posts, collected_at, published_key="created_at"),
        "audience_snapshots": merge_audience_snapshots(previous_data.get("audience_snapshots"), collected_at, subscribers),
    }
    missing = [
        missing_field("shares", "not_public"),
        missing_field("watch_time", "owner_only"),
        missing_field("revenue", "not_public"),
        missing_field("ftd", "not_public"),
    ]
    save_evidence(
        evidence_id,
        {"kind": "youtube", "collected_at": collected_at, "data": data, "missing": missing},
    )
    return envelope(ok=True, found=True, evidence_id=evidence_id, data={k: v for k, v in data.items() if k != "posts"} | {"posts_collected": len(posts)}, missing=missing)
