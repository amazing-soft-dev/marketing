"""Competitor registry. Agents may inspect only registered targets."""

from __future__ import annotations

import json
from typing import Any

from intel.paths import COMPETITORS_PATH
from intel.schema import envelope, missing_field


def _read() -> dict[str, Any]:
    if not COMPETITORS_PATH.exists():
        return {"competitors": [], "partner_candidates": []}
    return json.loads(COMPETITORS_PATH.read_text(encoding="utf-8"))


def _write(payload: dict[str, Any]) -> None:
    COMPETITORS_PATH.parent.mkdir(parents=True, exist_ok=True)
    COMPETITORS_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=True), encoding="utf-8")


def list_competitors() -> dict[str, Any]:
    data = _read()
    return envelope(ok=True, found=True, data=data)


def add_competitor(record: dict[str, Any]) -> dict[str, Any]:
    competitor_id = str(record.get("id") or "").strip()
    name = str(record.get("name") or "").strip()
    if not competitor_id or not name:
        return envelope(
            ok=False,
            found=False,
            missing=[missing_field("id_or_name", "required")],
            error="invalid_competitor",
        )
    data = _read()
    role = str(record.get("role") or "competitor")
    bucket = "partner_candidates" if role == "partner_candidate" else "competitors"
    existing = [item for item in data.get(bucket, []) if item.get("id") != competitor_id]
    normalized = {
        "id": competitor_id,
        "name": name,
        "role": role,
        "website": record.get("website"),
        "telegram": record.get("telegram") or [],
        "x": record.get("x") or [],
        "youtube": record.get("youtube") or [],
        "kick": record.get("kick") or [],
        "instagram": record.get("instagram") or [],
        "tiktok": record.get("tiktok") or [],
        "notes": record.get("notes") or "",
    }
    existing.append(normalized)
    data[bucket] = existing
    _write(data)
    return envelope(ok=True, found=True, data=normalized)
