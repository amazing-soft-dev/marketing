from __future__ import annotations

import json
from pathlib import Path

import pytest

ENVELOPE_KEYS = ("ok", "found", "data", "missing", "warnings")


class FakeResponse:
    def __init__(self, status_code: int, payload=None, text: str = "", url: str = "https://example.com"):
        self.status_code = status_code
        self._payload = payload if payload is not None else {}
        self.text = text
        self.url = url

    def json(self):
        return self._payload


@pytest.fixture
def store(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    evidence = tmp_path / "evidence"
    reports = tmp_path / "reports"
    context = tmp_path / "context"
    evidence.mkdir()
    reports.mkdir()
    context.mkdir()
    competitors = context / "competitors.json"
    competitors.write_text(json.dumps({"competitors": [], "partner_candidates": []}), encoding="utf-8")
    monkeypatch.setattr("intel.evidence.EVIDENCE_DIR", evidence)
    monkeypatch.setattr("intel.report.REPORTS_DIR", reports)
    monkeypatch.setattr("intel.registry.COMPETITORS_PATH", competitors)
    return {"evidence": evidence, "reports": reports, "competitors": competitors, "root": tmp_path}


def assert_envelope(result: dict) -> None:
    assert isinstance(result, dict)
    for key in ENVELOPE_KEYS:
        assert key in result
    json.dumps(result)
    assert isinstance(result["data"], dict)
    assert isinstance(result["missing"], list)
    assert isinstance(result["warnings"], list)
