import json

from intel.evidence import save_evidence
from intel.tools import TOOLS, call_tool
from tests.conftest import assert_envelope


def test_T1_unknown_tool_returns_unknown_tool():
    result = call_tool("not_a_tool")
    assert_envelope(result)
    assert result["ok"] is False
    assert result["error"] == "unknown_tool"


def test_T2_list_competitors_on_empty_registry(store):
    result = call_tool("registry_list_competitors")
    assert_envelope(result)
    assert result["ok"] is True
    assert result["data"]["competitors"] == []


def test_T3_each_mcp_tool_returns_json_envelope(store, monkeypatch, tmp_path):
    save_evidence(
        "tg_samplechannel",
        {
            "kind": "telegram",
            "data": {
                "channel": "samplechannel",
                "subscribers": 10000,
                "posts": [
                    {
                        "id": 1,
                        "text": "Welcome bonus 100% code WELCOME100",
                        "views": 2000,
                        "forwards": 40,
                        "reactions_total": 80,
                        "replies": 10,
                    }
                ],
                "audience_snapshots": [
                    {"collected_at": "2026-12-16T00:00:00Z", "audience": 9800},
                    {"collected_at": "2026-12-23T00:00:00Z", "audience": 10000},
                ],
            },
        },
    )
    report = tmp_path / "report.md"
    report.write_text("# Report\n\n- `tg_samplechannel`\n", encoding="utf-8")

    from tests.conftest import FakeResponse

    monkeypatch.setattr(
        "collectors.website.httpx.get",
        lambda *args, **kwargs: FakeResponse(
            200,
            text="<html><head><title>Example</title></head><body><a href='https://t.me/example'>Telegram</a></body></html>",
            url="https://example.com",
        ),
    )
    monkeypatch.setattr("collectors.youtube.youtube_api_key", lambda: None)
    monkeypatch.setattr("collectors.telegram.telegram_accounts", lambda: [])
    monkeypatch.setattr(
        "collectors.telegram_bot.httpx.get",
        lambda *args, **kwargs: FakeResponse(
            200,
            text="<html><head><title>Bot</title></head><body><div class='tgme_page_extra'>bot</div></body></html>",
            url="https://t.me/yeet",
        ),
    )
    monkeypatch.setattr(
        "collectors.kick.httpx.get",
        lambda *args, **kwargs: FakeResponse(200, {"followers_count": 10, "livestream": None}),
    )

    calls = {
        "registry_list_competitors": {},
        "registry_add_competitor": {"record": {"id": "yeet", "name": "Yeet"}},
        "collect_telegram_channel": {"channel": "yeetcasino"},
        "collect_telegram_bot": {"handle": "yeet"},
        "collect_website": {"url": "https://example.com"},
        "collect_social_profile": {"platform": "kick", "handle": "yeetcasino"},
        "collect_post_media": {"evidence_id": "missing_channel", "post_id": "1", "asset": "thumbnail"},
        "extract_offers": {"evidence_id": "tg_samplechannel"},
        "compute_channel_metrics": {"evidence_id": "tg_samplechannel"},
        "save_evidence": {"evidence_id": "class_tg_samplechannel", "payload": {"kind": "classification", "source_evidence_id": "tg_samplechannel"}},
        "get_evidence": {"evidence_id": "tg_samplechannel"},
        "compare_competitors": {},
        "build_competitor_report": {},
        "validate_report": {"report_path": str(report)},
    }
    assert set(calls) == set(TOOLS)
    for name, arguments in calls.items():
        result = call_tool(name, arguments)
        assert_envelope(result)
        json.dumps(result)
