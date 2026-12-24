"""Collect public X account posts and public_metrics."""

from __future__ import annotations

import httpx

from intel.config import http_timeout, x_bearer_token
from intel.evidence import load_evidence, save_evidence
from intel.schema import envelope, missing_field, utc_now
from intel.snapshots import due_reaction_window, merge_audience_snapshots, merge_posts

API = "https://api.x.com/2"


def collect_x_account(handle: str, max_posts: int = 50) -> dict:
    username = handle.lstrip("@").strip()
    token = x_bearer_token()
    if not token:
        return envelope(
            ok=False,
            found=False,
            source_url=f"https://x.com/{username}",
            missing=[missing_field("X_BEARER_TOKEN", "credentials_missing")],
            error="credentials_missing",
        )
    headers = {"Authorization": f"Bearer {token}"}
    try:
        user_resp = httpx.get(
            f"{API}/users/by/username/{username}",
            params={"user.fields": "created_at,description,public_metrics"},
            headers=headers,
            timeout=http_timeout(),
        )
    except httpx.HTTPError as exc:
        return envelope(ok=False, found=False, error=str(exc), missing=[missing_field("user", "request_failed")])
    if user_resp.status_code == 404:
        return envelope(ok=True, found=False, source_url=f"https://x.com/{username}", missing=[missing_field("user", "not_found")])
    if user_resp.status_code >= 400:
        return envelope(
            ok=False,
            found=False,
            source_url=f"https://x.com/{username}",
            missing=[missing_field("user", f"http_{user_resp.status_code}")],
            error="http_error",
        )
    user = (user_resp.json() or {}).get("data")
    if not user:
        return envelope(ok=True, found=False, source_url=f"https://x.com/{username}", missing=[missing_field("user", "not_found")])

    evidence_id = f"x_{username.lower()}"
    previous = load_evidence(evidence_id) or {}
    previous_posts = ((previous.get("data") or {}).get("posts")) or []
    stored_ids = {str(post.get("id")) for post in previous_posts if post.get("id") is not None}
    collected_at = utc_now()
    posts: list[dict] = []
    pagination = None
    remaining = max(1, min(max_posts, 100))
    while remaining > 0:
        params = {
            "max_results": min(100, max(5, remaining)),
            "tweet.fields": "created_at,public_metrics,entities",
            "exclude": "retweets",
        }
        if pagination:
            params["pagination_token"] = pagination
        timeline = httpx.get(
            f"{API}/users/{user['id']}/tweets",
            params=params,
            headers=headers,
            timeout=http_timeout(),
        )
        if timeline.status_code >= 400:
            break
        body = timeline.json() or {}
        for item in body.get("data") or []:
            metrics = item.get("public_metrics") or {}
            post_id = str(item.get("id"))
            stored = next((post for post in previous_posts if str(post.get("id")) == post_id), None)
            recorded = [snap.get("window_hours") for snap in (stored or {}).get("reaction_snapshots") or [] if snap.get("window_hours") is not None]
            refresh_due = stored is None or due_reaction_window(item.get("created_at"), collected_at, recorded) is not None
            if stored is not None and not refresh_due:
                posts.append(stored)
                continue
            posts.append(
                {
                    "id": item.get("id"),
                    "text": item.get("text"),
                    "created_at": item.get("created_at"),
                    "views": metrics.get("impression_count"),
                    "likes": metrics.get("like_count"),
                    "replies": metrics.get("reply_count"),
                    "reposts": metrics.get("retweet_count"),
                    "quotes": metrics.get("quote_count"),
                    "bookmarks": metrics.get("bookmark_count"),
                    "link_clicks": None,
                }
            )
        remaining = max_posts - len(posts)
        pagination = (body.get("meta") or {}).get("next_token")
        if not pagination:
            break

    public_metrics = user.get("public_metrics") or {}
    previous_data = previous.get("data") or {}
    data = {
        "handle": username,
        "followers": public_metrics.get("followers_count"),
        "following": public_metrics.get("following_count"),
        "post_count": public_metrics.get("tweet_count"),
        "description": user.get("description"),
        "posts": merge_posts(previous_posts, posts, collected_at, published_key="created_at"),
        "audience_snapshots": merge_audience_snapshots(
            previous_data.get("audience_snapshots"),
            collected_at,
            public_metrics.get("followers_count"),
        ),
        "skipped_stored_posts": len(stored_ids),
    }
    missing = [
        missing_field("link_clicks", "owner_only"),
        missing_field("profile_clicks", "owner_only"),
        missing_field("revenue", "not_public"),
        missing_field("ftd", "not_public"),
    ]
    save_evidence(
        evidence_id,
        {
            "kind": "x",
            "source_url": f"https://x.com/{username}",
            "collected_at": collected_at,
            "data": data,
            "missing": missing,
        },
    )
    return envelope(
        ok=True,
        found=True,
        source_url=f"https://x.com/{username}",
        evidence_id=evidence_id,
        data={k: v for k, v in data.items() if k != "posts"} | {"posts_collected": len(posts)},
        missing=missing,
    )
