"""Compare stored competitor metrics. Missing values stay missing."""

from __future__ import annotations

from typing import Any

from intel.evidence import list_evidence_ids, load_evidence, save_evidence
from intel.registry import _read
from intel.schema import envelope, utc_now


def compare_competitors() -> dict[str, Any]:
    registry = _read()
    rows = []
    for competitor in registry.get("competitors", []):
        row = {
            "id": competitor.get("id"),
            "name": competitor.get("name"),
            "channels": {},
        }
        handles = {
            "telegram": competitor.get("telegram") or [],
            "x": competitor.get("x") or [],
            "youtube": competitor.get("youtube") or [],
            "kick": competitor.get("kick") or [],
        }
        for platform, values in handles.items():
            for handle in values:
                prefix = {"telegram": "metrics_tg_", "x": "metrics_x_", "youtube": "metrics_yt_", "kick": "metrics_kick_"}[platform]
                evidence_id = f"{prefix}{str(handle).lstrip('@').lower()}"
                record = load_evidence(evidence_id)
                row["channels"][f"{platform}:{handle}"] = {
                    "metrics_evidence_id": evidence_id if record else None,
                    "metrics": (record or {}).get("data"),
                    "missing": None if record else "metrics_not_found",
                }
        rows.append(row)
    evidence_id = "compare_latest"
    payload = {"kind": "compare", "collected_at": utc_now(), "data": {"rows": rows, "evidence_ids": list_evidence_ids()}}
    save_evidence(evidence_id, payload)
    return envelope(ok=True, found=True, evidence_id=evidence_id, data=payload["data"])
