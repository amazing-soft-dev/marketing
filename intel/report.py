"""Build a factual competitor report draft from stored evidence."""

from __future__ import annotations

from typing import Any

from intel.compare import compare_competitors
from intel.evidence import list_evidence_ids, load_evidence
from intel.paths import REPORTS_DIR
from intel.registry import _read
from intel.schema import envelope, utc_now

SECTIONS = (
    "## 1. Channel map",
    "## 2. Website",
    "## 3. Telegram",
    "## 4. X",
    "## 5. Kick",
    "## 6. YouTube",
    "## 7. Instagram / TikTok",
    "## 8. Discord and bots",
    "## 9. Offers",
    "## 10. Airdrop / points",
    "## 11. Acquisition strategy",
    "## 12. Cross-marketing",
    "## 13. Cadence comparison",
    "## 14. Gaps",
    "## 15. Result",
)


def _handles(values: Any) -> str:
    items = [str(item) for item in (values or []) if item]
    return ", ".join(items) if items else "not_found"


def _cite(evidence_id: str | None) -> str:
    return f" evidence_id={evidence_id}" if evidence_id else ""


def _metrics_line(label: str, metrics: dict[str, Any] | None, metrics_id: str | None) -> str:
    if not metrics:
        return f"- {label}: metrics missing"
    return (
        f"- {label}: avg_views={metrics.get('avg_views')} reaction_rate={metrics.get('reaction_rate')} "
        f"forward_rate={metrics.get('forward_rate')} growth_7d={metrics.get('growth_7d')} "
        f"posts_per_calendar_day={metrics.get('posts_per_calendar_day')} "
        f"media_type_counts={metrics.get('media_type_counts')}{_cite(metrics_id)}"
    )


def build_competitor_report() -> dict[str, Any]:
    compare = compare_competitors()
    registry = _read()
    evidence_ids = list_evidence_ids()
    competitors = registry.get("competitors", [])
    lines = [
        "# Competitor sales-signal report",
        "",
        f"Generated at: {utc_now()}",
        "",
        SECTIONS[0],
        "",
    ]
    for competitor in competitors:
        lines.append(f"### {competitor.get('name')}")
        lines.append(f"- Website: {competitor.get('website') or 'not_found'}")
        lines.append(f"- Telegram: {_handles(competitor.get('telegram'))}")
        lines.append(f"- X: {_handles(competitor.get('x'))}")
        lines.append(f"- YouTube: {_handles(competitor.get('youtube'))}")
        lines.append(f"- Kick: {_handles(competitor.get('kick'))}")
        lines.append(f"- Instagram: {_handles(competitor.get('instagram'))}")
        lines.append(f"- TikTok: {_handles(competitor.get('tiktok'))}")
        if competitor.get("notes"):
            lines.append(f"- Notes: {competitor.get('notes')}")
        lines.append("")

    lines.extend([SECTIONS[1], ""])
    website_ids = [item for item in evidence_ids if item.startswith("web_")]
    if not website_ids:
        lines.append("- No website evidence stored.")
    for evidence_id in website_ids:
        record = load_evidence(evidence_id) or {}
        data = record.get("data") or {}
        lines.append(
            f"- `{evidence_id}` title={data.get('title')} url={data.get('url')} "
            f"ctas={data.get('ctas')} evidence_id={evidence_id}"
        )
    lines.append("")

    lines.extend([SECTIONS[2], ""])
    bot_ids = [item for item in evidence_ids if item.startswith("tgbot_")]
    for competitor in competitors:
        lines.append(f"### {competitor.get('name')}")
        telegram_handles = competitor.get("telegram") or []
        if not telegram_handles:
            lines.append("- Telegram channel: not_found")
        for handle in telegram_handles:
            evidence_id = f"tg_{str(handle).lstrip('@').lower()}"
            record = load_evidence(evidence_id)
            metrics_id = f"metrics_{evidence_id}"
            metrics = (load_evidence(metrics_id) or {}).get("data")
            if record is None:
                lines.append(f"- Telegram {handle}: not collected")
                continue
            data = record.get("data") or {}
            lines.append(
                f"- Telegram {handle}: subscribers={data.get('subscribers')} "
                f"posts={len(data.get('posts') or [])} evidence_id={evidence_id}"
            )
            if metrics:
                lines.append(_metrics_line(f"telegram:{handle}", metrics, metrics_id))
        if bot_ids:
            for bot_id in bot_ids:
                record = load_evidence(bot_id) or {}
                data = record.get("data") or {}
                missing = {(item.get("field"), item.get("reason")) for item in record.get("missing") or []}
                monthly_reason = "not_public" if ("monthly_users", "not_public") in missing else None
                daily_reason = "not_public" if ("users_per_day", "not_public") in missing else None
                lines.append(
                    f"- Mini App {bot_id} url={data.get('url')} monthly_users={data.get('monthly_users')} "
                    f"users_per_day={data.get('users_per_day')} monthly_users_reason={monthly_reason} "
                    f"users_per_day_reason={daily_reason} evidence_id={bot_id}"
                )
        else:
            lines.append("- Mini App URL: not_found")
            lines.append("- Mini App monthly_users: null")
            lines.append("- Mini App users_per_day: null (not_public unless a collected public page states it)")
        lines.append("")

    lines.extend([SECTIONS[3], ""])
    x_ids = [item for item in evidence_ids if item.startswith("x_")]
    if not x_ids:
        lines.append("- No agent-saved X evidence stored.")
    for evidence_id in x_ids:
        record = load_evidence(evidence_id) or {}
        data = record.get("data") or {}
        metrics_id = f"metrics_{evidence_id}"
        metrics = (load_evidence(metrics_id) or {}).get("data")
        lines.append(
            f"- `{evidence_id}` followers={data.get('followers')} posts={len(data.get('posts') or [])} "
            f"evidence_id={evidence_id}"
        )
        if metrics:
            lines.append(_metrics_line(evidence_id, metrics, metrics_id))
            lines.append(
                f"- `{evidence_id}` top_by_likes={metrics.get('top_by_likes')} "
                f"top_by_reposts={metrics.get('top_by_reposts')} evidence_id={metrics_id}"
            )
    lines.append("")

    lines.extend([SECTIONS[4], ""])
    kick_ids = [item for item in evidence_ids if item.startswith("kick_")]
    if not kick_ids:
        lines.append("- No Kick evidence stored.")
    for evidence_id in kick_ids:
        record = load_evidence(evidence_id) or {}
        data = record.get("data") or {}
        lines.append(
            f"- `{evidence_id}` followers={data.get('followers')} live={data.get('live')} evidence_id={evidence_id}"
        )
    lines.append("")

    lines.extend([SECTIONS[5], ""])
    yt_ids = [item for item in evidence_ids if item.startswith("yt_")]
    if not yt_ids:
        lines.append("- No YouTube evidence stored.")
    for evidence_id in yt_ids:
        record = load_evidence(evidence_id) or {}
        data = record.get("data") or {}
        lines.append(
            f"- `{evidence_id}` subscribers={data.get('subscribers')} posts={len(data.get('posts') or [])} "
            f"evidence_id={evidence_id}"
        )
    lines.append("")

    lines.extend([SECTIONS[6], ""])
    for competitor in competitors:
        lines.append(
            f"- {competitor.get('name')}: Instagram={_handles(competitor.get('instagram'))} "
            f"TikTok={_handles(competitor.get('tiktok'))}"
        )
    lines.append("- Instagram and TikTok metrics: not_available")
    lines.append("")

    lines.extend([SECTIONS[7], ""])
    for competitor in competitors:
        notes = competitor.get("notes") or ""
        lines.append(f"- {competitor.get('name')} notes: {notes or 'none recorded'}")
    if bot_ids:
        for bot_id in bot_ids:
            lines.append(f"- Bot evidence {bot_id} evidence_id={bot_id}")
    else:
        lines.append("- Telegram bot or Mini App evidence: not collected")
    lines.append("- Discord has no collector. Record official Discord URLs in registry notes.")
    lines.append("")

    lines.extend([SECTIONS[8], ""])
    offer_ids = [item for item in evidence_ids if item.startswith("offers_")]
    if not offer_ids:
        lines.append("- No offer evidence stored.")
    for offer_id in offer_ids:
        record = load_evidence(offer_id) or {}
        data = record.get("data") or {}
        lines.append(
            f"- `{offer_id}` codes={data.get('promo_codes')} bonuses={data.get('bonus_mentions')} "
            f"payments={data.get('payment_mentions')} evidence_id={offer_id}"
        )
    lines.append("")

    lines.extend(
        [
            SECTIONS[9],
            "",
            "- Fill airdrop and points mechanics only from stored evidence. Cite evidence_id.",
            "",
            SECTIONS[10],
            "",
            "- Interpretation belongs to the research agent and must cite evidence_id.",
            "",
            SECTIONS[11],
            "",
            "- Record partners, streamers, and shared campaigns only from stored evidence.",
            "",
            SECTIONS[12],
            "",
        ]
    )
    for row in (compare.get("data") or {}).get("rows") or []:
        lines.append(f"### {row.get('name')}")
        for channel, payload in (row.get("channels") or {}).items():
            lines.append(_metrics_line(channel, payload.get("metrics"), payload.get("metrics_evidence_id")))
        lines.append("")

    lines.extend(
        [
            SECTIONS[13],
            "",
            "- revenue: not_public",
            "- ftd: not_public",
            "- link_clicks on X: owner_only",
            "- Mini App users_per_day: not_public unless a collected public page states it",
            "- Record collector failures and channels searched and not found.",
            "",
            SECTIONS[14],
            "",
            "- Write Result from online research about how the company gets marketing value. Save each web source with save_evidence as webres_<slug>, then cite that evidence_id.",
            "- Result may include third-party hooks, deposit, funding, founder, and influencer claims when each claim cites saved web evidence.",
            "- Result is not a recap of script metrics and is not a campaign plan.",
            "",
            "## Evidence list",
            "",
        ]
    )
    for evidence_id in evidence_ids:
        lines.append(f"- `{evidence_id}`")
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    stamp = utc_now().replace(":", "").replace("-", "")
    path = REPORTS_DIR / f"competitor_report_{stamp}.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return envelope(
        ok=True,
        found=True,
        evidence_id="compare_latest",
        data={"report_path": str(path), "evidence_ids": evidence_ids},
    )
