"""Single dispatch table used by MCP and the smoke runner."""

from __future__ import annotations

from typing import Any, Callable

from collectors.media import collect_post_media
from collectors.social import collect_social_profile
from collectors.telegram import collect_telegram_channel
from collectors.telegram_bot import collect_telegram_bot
from collectors.website import collect_website
from intel.compare import compare_competitors
from intel.evidence import get_evidence, save_evidence
from intel.metrics import compute_channel_metrics
from intel.offers import extract_offers
from intel.registry import add_competitor, list_competitors
from intel.report import build_competitor_report
from intel.validate import validate_report


def _save_evidence_tool(evidence_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    return save_evidence(evidence_id, payload)


TOOLS: dict[str, Callable[..., dict[str, Any]]] = {
    "registry_add_competitor": add_competitor,
    "registry_list_competitors": list_competitors,
    "collect_telegram_channel": collect_telegram_channel,
    "collect_telegram_bot": collect_telegram_bot,
    "collect_website": collect_website,
    "collect_social_profile": collect_social_profile,
    "collect_post_media": collect_post_media,
    "extract_offers": extract_offers,
    "compute_channel_metrics": compute_channel_metrics,
    "save_evidence": _save_evidence_tool,
    "get_evidence": get_evidence,
    "compare_competitors": compare_competitors,
    "build_competitor_report": build_competitor_report,
    "validate_report": validate_report,
}


def call_tool(name: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
    if name not in TOOLS:
        return {"ok": False, "found": False, "error": "unknown_tool", "data": {}, "missing": [], "warnings": []}
    return TOOLS[name](**(arguments or {}))
