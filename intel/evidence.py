"""Evidence store. Agents read facts only through MCP tools."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from intel.paths import EVIDENCE_DIR
from intel.schema import envelope, missing_field, utc_now


def _safe_id(evidence_id: str) -> str:
    cleaned = "".join(ch if ch.isalnum() or ch in {"-", "_"} else "_" for ch in evidence_id)
    if not cleaned:
        raise ValueError("evidence_id is empty")
    return cleaned


def evidence_path(evidence_id: str) -> Path:
    return EVIDENCE_DIR / f"{_safe_id(evidence_id)}.json"


def save_evidence(evidence_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    record = dict(payload)
    record["evidence_id"] = evidence_id
    record.setdefault("saved_at", utc_now())
    path = evidence_path(evidence_id)
    path.write_text(json.dumps(record, indent=2, ensure_ascii=True), encoding="utf-8")
    return envelope(
        ok=True,
        found=True,
        evidence_id=evidence_id,
        data={"path": str(path), "keys": sorted(record.keys())},
    )


def load_evidence(evidence_id: str) -> dict[str, Any] | None:
    path = evidence_path(evidence_id)
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def get_evidence(evidence_id: str) -> dict[str, Any]:
    record = load_evidence(evidence_id)
    if record is None:
        return envelope(
            ok=False,
            found=False,
            evidence_id=evidence_id,
            missing=[missing_field("evidence", "not_found")],
            error="evidence_not_found",
        )
    return envelope(ok=True, found=True, evidence_id=evidence_id, data=record)


def list_evidence_ids() -> list[str]:
    if not EVIDENCE_DIR.exists():
        return []
    return sorted(path.stem for path in EVIDENCE_DIR.glob("*.json"))
