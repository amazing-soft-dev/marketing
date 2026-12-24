"""Reject reports that invent metrics or omit evidence citations."""

from __future__ import annotations

import re
from pathlib import Path

from intel.evidence import list_evidence_ids
from intel.schema import envelope

EVIDENCE_RE = re.compile(r"evidence_id=([A-Za-z0-9_\-]+)|`([A-Za-z0-9_\-]+)`")
NUMBER_RE = re.compile(r"\b\d+(?:\.\d+)?\b")
FORBIDDEN = [
    re.compile(r"\brevenue is\b", re.I),
    re.compile(r"\bftd is\b", re.I),
    re.compile(r"\bso revenue\b", re.I),
    re.compile(r"\bso ftd\b", re.I),
]


def validate_report(report_path: str) -> dict:
    path = Path(report_path)
    if not path.exists():
        return envelope(ok=False, found=False, error="report_not_found")
    text = path.read_text(encoding="utf-8")
    known = set(list_evidence_ids())
    failures: list[str] = []
    for pattern in FORBIDDEN:
        if pattern.search(text):
            failures.append(f"forbidden_claim:{pattern.pattern}")
    cited = set()
    for match in EVIDENCE_RE.finditer(text):
        cited.add(match.group(1) or match.group(2))
    unknown = sorted(item for item in cited if item not in known)
    # Numbered headings and ISO-like stamps are allowed without citations.
    for line in text.splitlines():
        if line.startswith("#") or line.startswith("Generated at:"):
            continue
        if not NUMBER_RE.search(line):
            continue
        if "evidence_id=" in line or any(f"`{item}`" in line for item in known):
            continue
        if line.strip().startswith("- revenue:") or line.strip().startswith("- ftd:") or line.strip().startswith("- link_clicks"):
            continue
        failures.append(f"uncited_number:{line.strip()}")
    if unknown:
        failures.append("unknown_evidence:" + ",".join(unknown))
    ok = not failures
    return envelope(ok=ok, found=True, data={"report_path": str(path), "failures": failures, "cited": sorted(cited)})
