from pathlib import Path

from intel.tools import call_tool
from intel.validate import validate_report
from tests.conftest import assert_envelope


def test_T15_validate_report_rejects_uncited_numbers(store, tmp_path: Path):
    report = tmp_path / "bad.md"
    report.write_text("# Report\n\nAverage views are 1850.\n", encoding="utf-8")
    result = validate_report(str(report))
    assert_envelope(result)
    assert result["ok"] is False
    assert any(item.startswith("uncited_number:") for item in result["data"]["failures"])


def test_T16_validate_report_accepts_cited_number(store, tmp_path: Path):
    call_tool(
        "save_evidence",
        {"evidence_id": "metrics_tg_samplechannel", "payload": {"kind": "metrics", "data": {"avg_views": 1850}}},
    )
    report = tmp_path / "good.md"
    report.write_text(
        "# Report\n\nAverage views are 1850. evidence_id=metrics_tg_samplechannel\n",
        encoding="utf-8",
    )
    result = validate_report(str(report))
    assert_envelope(result)
    assert result["ok"] is True


def test_T17_validate_report_rejects_revenue_is_claim(store, tmp_path: Path):
    report = tmp_path / "revenue.md"
    report.write_text("# Report\n\nTheir revenue is high.\n", encoding="utf-8")
    result = validate_report(str(report))
    assert result["ok"] is False
    assert any(item.startswith("forbidden_claim:") for item in result["data"]["failures"])


def test_T18_validate_report_rejects_so_ftd_claim(store, tmp_path: Path):
    report = tmp_path / "ftd.md"
    report.write_text("# Report\n\nReactions are strong, so ftd is high.\n", encoding="utf-8")
    result = validate_report(str(report))
    assert result["ok"] is False
    assert any(item.startswith("forbidden_claim:") for item in result["data"]["failures"])


def test_T19_validate_report_rejects_unknown_evidence(store, tmp_path: Path):
    report = tmp_path / "unknown.md"
    report.write_text("# Report\n\nSee evidence_id=does_not_exist.\n", encoding="utf-8")
    result = validate_report(str(report))
    assert result["ok"] is False
    assert any(item.startswith("unknown_evidence:") for item in result["data"]["failures"])


def test_T84_validate_report_accepts_result_number_cited_to_web_research(store, tmp_path: Path):
    call_tool(
        "save_evidence",
        {
            "evidence_id": "webres_duel_btcgosu",
            "payload": {
                "kind": "web_research",
                "source_url": "https://www.btcgosu.com/new-bitcoin-casinos/",
                "data": {"claim": "deposits", "value": 125},
            },
        },
    )
    report = tmp_path / "result.md"
    report.write_text(
        "# Report\n\n## 15. Result\n\nIt reached 125 in deposits. evidence_id=webres_duel_btcgosu\n",
        encoding="utf-8",
    )
    result = validate_report(str(report))
    assert_envelope(result)
    assert result["ok"] is True


def test_T85_validate_report_rejects_uncited_result_number(store, tmp_path: Path):
    report = tmp_path / "uncited-result.md"
    report.write_text("# Report\n\n## 15. Result\n\nIt reached 125 in deposits.\n", encoding="utf-8")
    result = validate_report(str(report))
    assert result["ok"] is False
    assert any(item.startswith("uncited_number:") for item in result["data"]["failures"])


def test_T86_validate_report_rejects_result_number_citing_missing_web_source(store, tmp_path: Path):
    report = tmp_path / "missing-web.md"
    report.write_text(
        "# Report\n\n## 15. Result\n\nIt reached 125 in deposits. evidence_id=webres_missing_source\n",
        encoding="utf-8",
    )
    result = validate_report(str(report))
    assert result["ok"] is False
    assert any(item.startswith("unknown_evidence:") for item in result["data"]["failures"])


def test_T20_validate_report_missing_path(store):
    result = validate_report("E:/missing/report.md")
    assert_envelope(result)
    assert result["ok"] is False
    assert result["error"] == "report_not_found"
