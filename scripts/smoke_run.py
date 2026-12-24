"""Run collect, metrics, report, and validation on fixture evidence."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from intel.evidence import save_evidence
from intel.schema import utc_now
from intel.tools import call_tool


def seed_fixture() -> str:
    evidence_id = "tg_samplechannel"
    save_evidence(
        evidence_id,
        {
            "kind": "telegram",
            "source_url": "https://t.me/samplechannel",
            "collected_at": utc_now(),
            "data": {
                "channel": "samplechannel",
                "subscribers": 10000,
                "posts": [
                    {
                        "id": 1,
                        "text": "Welcome bonus 100% code WELCOME100 https://example.com",
                        "views": 2000,
                        "forwards": 40,
                        "reactions_total": 80,
                        "replies": 10,
                        "promo_codes": ["WELCOME100"],
                        "content_type": "promo",
                    },
                    {
                        "id": 2,
                        "text": "Night session highlights",
                        "views": 1500,
                        "forwards": 12,
                        "reactions_total": 30,
                        "replies": 4,
                        "promo_codes": [],
                        "content_type": "gameplay",
                    },
                ],
                "audience_snapshots": [
                    {"collected_at": "2026-12-16T00:00:00Z", "audience": 9800},
                    {"collected_at": "2026-12-23T00:00:00Z", "audience": 10000},
                ],
            },
            "missing": [{"field": "revenue", "reason": "not_public"}],
        },
    )
    return evidence_id


def main() -> None:
    evidence_id = seed_fixture()
    offers = call_tool("extract_offers", {"evidence_id": evidence_id})
    metrics = call_tool("compute_channel_metrics", {"evidence_id": evidence_id})
    report = call_tool("build_competitor_report")
    report_path = (report.get("data") or {}).get("report_path")
    validation = call_tool("validate_report", {"report_path": report_path})
    result = {
        "offers_ok": offers.get("ok"),
        "metrics_ok": metrics.get("ok"),
        "metrics": metrics.get("data"),
        "report_path": report_path,
        "validation_ok": validation.get("ok"),
        "validation": validation.get("data"),
    }
    print(json.dumps(result, indent=2))
    if not (offers.get("ok") and metrics.get("ok") and report.get("ok") and validation.get("ok")):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
