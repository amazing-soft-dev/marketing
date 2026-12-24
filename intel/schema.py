"""Shared tool response envelope."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def envelope(
    *,
    ok: bool,
    found: bool,
    source_url: str | None = None,
    evidence_id: str | None = None,
    data: dict[str, Any] | None = None,
    missing: list[dict[str, str]] | None = None,
    warnings: list[str] | None = None,
    error: str | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "ok": ok,
        "found": found,
        "source_url": source_url,
        "collected_at": utc_now(),
        "evidence_id": evidence_id,
        "data": data if data is not None else {},
        "missing": missing if missing is not None else [],
        "warnings": warnings if warnings is not None else [],
    }
    if error:
        payload["error"] = error
    return payload


def missing_field(field: str, reason: str) -> dict[str, str]:
    return {"field": field, "reason": reason}
