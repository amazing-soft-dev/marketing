"""Build a factual competitor report draft from stored evidence."""

from __future__ import annotations

from typing import Any

from intel.compare import compare_competitors
from intel.evidence import list_evidence_ids, load_evidence
from intel.paths import REPORTS_DIR
from intel.registry import _read
from intel.schema import envelope, utc_now


def build_competitor_report() -> dict[str, Any]:
    compare = compare_competitors()
    registry = _read()
    evidence_ids = list_evidence_ids()
    lines = [
        "# Competitor sales-signal report",
        "",
        f"Generated at: {utc_now()}",
        "",
        "## 1. Targets and collection time",
        "",
    ]
    for competitor in registry.get("competitors", []):
        lines.append(f"- {competitor.get('name')} (id: {competitor.get('id')})")
    lines.extend(["", "## 2. Public channel map", ""])
    for competitor in registry.get("competitors", []):
        lines.append(f"### {competitor.get('name')}")
        lines.append(f"- Website: {competitor.get('website')}")
        lines.append(f"- Telegram: {', '.join(competitor.get('telegram') or []) or 'none'}")
        lines.append(f"- X: {', '.join(competitor.get('x') or []) or 'none'}")
        lines.append("")
    lines.extend(["## 3. Offer comparison", ""])
    offer_ids = [item for item in evidence_ids if item.startswith("offers_")]
    if not offer_ids:
        lines.append("- No offer evidence stored.")
    for offer_id in offer_ids:
        record = load_evidence(offer_id) or {}
        data = record.get("data") or {}
        lines.append(f"- `{offer_id}` codes={data.get('promo_codes')} bonuses={data.get('bonus_mentions')} payments={data.get('payment_mentions')}")
    lines.extend(["", "## 4. Views, reactions, forwards, and growth", ""])
    for row in (compare.get("data") or {}).get("rows") or []:
        lines.append(f"### {row.get('name')}")
        for channel, payload in (row.get("channels") or {}).items():
            metrics = payload.get("metrics")
            metrics_id = payload.get("metrics_evidence_id")
            if not metrics:
                lines.append(f"- {channel}: metrics missing")
                continue
            lines.append(
                f"- {channel}: avg_views={metrics.get('avg_views')} reaction_rate={metrics.get('reaction_rate')} "
                f"forward_rate={metrics.get('forward_rate')} growth_7d={metrics.get('growth_7d')} evidence_id={metrics_id}"
            )
        lines.append("")
    lines.extend(
        [
            "## 5. Shared hooks in top-reacted posts",
            "",
            "- Interpretation belongs to the research agent and must cite evidence_id.",
            "",
            "## 6. Repeated questions and forward network",
            "",
            "- Fill only from stored post text and fwd_from fields.",
            "",
            "## 7. Gaps versus our current presence",
            "",
            "- Compare against context/our-brand.md after observations are complete.",
            "",
            "## 8. Unobservable items",
            "",
            "- revenue: not_public",
            "- ftd: not_public",
            "- link_clicks on X: owner_only",
            "",
            "## 9. Evidence list",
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
