"""Deterministic engagement metrics. No revenue inference."""

from __future__ import annotations

from collections import Counter
from statistics import mean
from typing import Any

from intel.evidence import load_evidence, save_evidence
from intel.schema import envelope, missing_field, utc_now
from intel.snapshots import parse_time


def _num(value: Any) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _safe_div(numerator: float | None, denominator: float | None) -> float | None:
    if numerator is None or denominator is None or denominator == 0:
        return None
    return numerator / denominator


def _post_reactions(post: dict[str, Any]) -> float:
    total = 0.0
    for key in ("likes", "reactions_total", "replies", "comments", "reposts", "quotes", "forwards"):
        value = _num(post.get(key))
        if value is not None:
            total += value
    return total


def compute_from_posts(posts: list[dict[str, Any]], audience: float | None) -> dict[str, Any]:
    views = [_num(post.get("views")) for post in posts]
    views_present = [value for value in views if value is not None]
    reactions = [_post_reactions(post) for post in posts]
    forwards = [_num(post.get("forwards")) or 0.0 for post in posts]
    promo_posts = [post for post in posts if post.get("content_type") == "promo" or post.get("promo_codes")]
    ordinary_posts = [post for post in posts if post not in promo_posts]

    avg_views = mean(views_present) if views_present else None
    avg_reactions = mean(reactions) if reactions else None
    view_rate = _safe_div(avg_views, audience)
    reaction_rate = _safe_div(avg_reactions, avg_views if avg_views else audience)
    forward_rate = _safe_div(mean(forwards) if forwards else None, avg_views if avg_views else audience)

    def _avg_reaction_rate(subset: list[dict[str, Any]]) -> float | None:
        if not subset:
            return None
        rates = []
        for post in subset:
            post_views = _num(post.get("views"))
            rates.append(_safe_div(_post_reactions(post), post_views if post_views else audience) or 0.0)
        return mean(rates)

    anomalies: list[str] = []
    if audience and avg_views is not None and audience >= 1000 and avg_views / audience < 0.02:
        anomalies.append("views_low_versus_audience")
    if avg_views and avg_views > 0 and avg_reactions is not None and avg_reactions / avg_views < 0.001:
        anomalies.append("views_high_reactions_low")

    return {
        "post_count": len(posts),
        "audience": audience,
        "avg_views": avg_views,
        "avg_reactions": avg_reactions,
        "view_rate": view_rate,
        "reaction_rate": reaction_rate,
        "forward_rate": forward_rate,
        "promo_reaction_rate": _avg_reaction_rate(promo_posts),
        "ordinary_reaction_rate": _avg_reaction_rate(ordinary_posts),
        "anomalies": anomalies,
    }


def growth_from_snapshots(snapshots: list[dict[str, Any]], days: int) -> float | None:
    if len(snapshots) < 2:
        return None
    ordered = sorted(snapshots, key=lambda item: str(item.get("collected_at") or ""))
    latest_item = ordered[-1]
    latest = _num(latest_item.get("audience"))
    latest_time = parse_time(str(latest_item.get("collected_at") or ""))
    if latest is None or latest_time is None:
        return None
    earlier = None
    for item in reversed(ordered[:-1]):
        item_time = parse_time(str(item.get("collected_at") or ""))
        audience = _num(item.get("audience"))
        if item_time is None or audience is None:
            continue
        age_days = (latest_time - item_time).total_seconds() / 86400.0
        if age_days >= days:
            earlier = audience
            break
    if earlier is None or earlier == 0:
        return None
    return (latest - earlier) / earlier


def _post_time(post: dict[str, Any]):
    return parse_time(str(post.get("date") or post.get("created_at") or post.get("published_at") or ""))


def cadence_from_posts(posts: list[dict[str, Any]]) -> dict[str, Any]:
    times = [stamp for stamp in (_post_time(post) for post in posts) if stamp is not None]
    empty = {
        "posts_per_calendar_day": None,
        "posts_per_posting_day": None,
        "posting_days": None,
        "first_post_at": None,
        "last_post_at": None,
    }
    if not times:
        return empty
    ordered = sorted(times)
    posting_days = {stamp.date() for stamp in ordered}
    span_days = (ordered[-1].date() - ordered[0].date()).days + 1
    return {
        "posts_per_calendar_day": (len(times) / span_days) if span_days else None,
        "posts_per_posting_day": (len(times) / len(posting_days)) if posting_days else None,
        "posting_days": len(posting_days),
        "first_post_at": ordered[0].isoformat(),
        "last_post_at": ordered[-1].isoformat(),
    }


def media_type_counts(posts: list[dict[str, Any]]) -> dict[str, int]:
    counts: Counter[str] = Counter()
    for post in posts:
        counts[str(post.get("media_type") or "unknown")] += 1
    return dict(counts)


def top_posts(posts: list[dict[str, Any]], field: str, limit: int = 5) -> list[dict[str, Any]]:
    ranked = []
    for post in posts:
        value = _num(post.get(field))
        if value is None:
            continue
        ranked.append({"id": post.get("id"), field: value})
    ranked.sort(key=lambda item: item[field], reverse=True)
    return ranked[:limit]


def compute_channel_metrics(evidence_id: str) -> dict[str, Any]:
    record = load_evidence(evidence_id)
    if record is None:
        return envelope(
            ok=False,
            found=False,
            evidence_id=evidence_id,
            missing=[missing_field("evidence", "not_found")],
            error="evidence_not_found",
        )
    data = record.get("data") or {}
    posts = data.get("posts") or []
    audience = _num(data.get("subscribers") or data.get("followers") or data.get("audience"))
    metrics = compute_from_posts(posts, audience)
    snapshots = data.get("audience_snapshots") or []
    metrics["growth_7d"] = growth_from_snapshots(snapshots, 7)
    metrics["growth_30d"] = growth_from_snapshots(snapshots, 30)
    cadence = cadence_from_posts(posts)
    metrics.update(cadence)
    metrics["media_type_counts"] = media_type_counts(posts)
    metrics["top_by_views"] = top_posts(posts, "views")
    metrics["top_by_reactions"] = top_posts(posts, "reactions_total")
    metrics["top_by_forwards"] = top_posts(posts, "forwards")
    metrics["top_by_likes"] = top_posts(posts, "likes")
    metrics["top_by_reposts"] = top_posts(posts, "reposts")
    missing = []
    if metrics["avg_views"] is None:
        missing.append(missing_field("avg_views", "not_available"))
    if metrics["posts_per_calendar_day"] is None:
        missing.append(missing_field("posts_per_calendar_day", "not_available"))
    if metrics["growth_7d"] is None:
        missing.append(missing_field("growth_7d", "insufficient_snapshots"))
    if metrics["growth_30d"] is None:
        missing.append(missing_field("growth_30d", "insufficient_snapshots"))
    missing.extend(
        [
            missing_field("revenue", "not_public"),
            missing_field("ftd", "not_public"),
        ]
    )
    metrics_id = f"metrics_{evidence_id}"
    save_evidence(
        metrics_id,
        {
            "kind": "metrics",
            "source_evidence_id": evidence_id,
            "collected_at": utc_now(),
            "data": metrics,
            "missing": missing,
        },
    )
    return envelope(ok=True, found=True, evidence_id=metrics_id, data=metrics, missing=missing)
