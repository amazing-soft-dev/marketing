from pathlib import Path

from intel.tools import call_tool
from tests.conftest import assert_envelope
from tests.test_offers_metrics import FIXTURE


def test_T76_report_prints_miniapp_fields_from_bot_evidence(store):
    call_tool(
        "registry_add_competitor",
        {
            "record": {
                "id": "samplechannel",
                "name": "Sample",
                "telegram": ["samplechannel"],
                "notes": "Telegram bot https://t.me/samplebot",
            }
        },
    )
    call_tool(
        "save_evidence",
        {
            "evidence_id": "tgbot_samplebot",
            "payload": {
                "kind": "telegram_bot",
                "source_url": "https://t.me/samplebot",
                "data": {
                    "handle": "samplebot",
                    "url": "https://t.me/samplebot",
                    "monthly_users": None,
                    "users_per_day": None,
                },
                "missing": [
                    {"field": "monthly_users", "reason": "not_public"},
                    {"field": "users_per_day", "reason": "not_public"},
                ],
            },
        },
    )
    report = call_tool("build_competitor_report")
    report_path = (report.get("data") or {}).get("report_path")
    text = Path(report_path).read_text(encoding="utf-8")
    assert "tgbot_samplebot" in text
    assert "users_per_day" in text
    assert "not_public" in text
    validation = call_tool("validate_report", {"report_path": report_path})
    assert validation["ok"] is True


def test_T41_fixture_journey_builds_and_validates_report(store):
    call_tool(
        "registry_add_competitor",
        {
            "record": {
                "id": "samplechannel",
                "name": "Sample",
                "telegram": ["samplechannel"],
                "notes": "",
            }
        },
    )
    saved = call_tool("save_evidence", {"evidence_id": "tg_samplechannel", "payload": FIXTURE})
    offers = call_tool("extract_offers", {"evidence_id": "tg_samplechannel"})
    metrics = call_tool("compute_channel_metrics", {"evidence_id": "tg_samplechannel"})
    report = call_tool("build_competitor_report")
    report_path = (report.get("data") or {}).get("report_path")
    validation = call_tool("validate_report", {"report_path": report_path})
    for result in (saved, offers, metrics, report, validation):
        assert_envelope(result)
        assert result["ok"] is True
    assert validation["data"]["failures"] == []
    report_text = Path(report_path).read_text(encoding="utf-8")
    for heading in (
        "## 1. Channel map",
        "## 2. Website",
        "## 3. Telegram",
        "## 4. X",
        "## 5. Kick",
        "## 6. YouTube",
        "## 7. Instagram / TikTok",
        "## 8. Discord and bots",
        "## 9. Offers",
        "## 10. Airdrop / points",
        "## 11. Acquisition strategy",
        "## 12. Cross-marketing",
        "## 13. Cadence comparison",
        "## 14. Gaps",
        "## 15. Result",
    ):
        assert heading in report_text
    assert "Mini App" in report_text
    assert "users_per_day" in report_text


def test_T83_result_placeholder_asks_for_online_research_marketing_value(store):
    call_tool(
        "registry_add_competitor",
        {
            "record": {
                "id": "samplechannel",
                "name": "Sample",
                "telegram": ["samplechannel"],
                "notes": "",
            }
        },
    )
    call_tool("save_evidence", {"evidence_id": "tg_samplechannel", "payload": FIXTURE})
    call_tool("extract_offers", {"evidence_id": "tg_samplechannel"})
    call_tool("compute_channel_metrics", {"evidence_id": "tg_samplechannel"})
    report = call_tool("build_competitor_report")
    report_path = (report.get("data") or {}).get("report_path")
    report_text = Path(report_path).read_text(encoding="utf-8")
    result_section = report_text.split("## 15. Result", 1)[1]
    lowered = result_section.lower()
    assert "## 15. Result" in report_text
    assert "online research" in lowered
    assert "marketing value" in lowered
    assert "webres_" in lowered or "saved web" in lowered
    assert "summary of earlier sections" not in lowered
