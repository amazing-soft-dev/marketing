from intel.evidence import evidence_path, load_evidence
from intel.tools import call_tool
from tests.conftest import assert_envelope


def test_T33_registry_add_requires_id_and_name(store):
    result = call_tool("registry_add_competitor", {"record": {"id": "", "name": "Yeet"}})
    assert_envelope(result)
    assert result["ok"] is False
    assert result["error"] == "invalid_competitor"


def test_T34_registry_add_then_list_contains_id(store):
    added = call_tool(
        "registry_add_competitor",
        {"record": {"id": "yeet", "name": "Yeet", "website": "https://yeet.com"}},
    )
    listed = call_tool("registry_list_competitors")
    assert added["ok"] is True
    assert any(item["id"] == "yeet" for item in listed["data"]["competitors"])


def test_T36_evidence_id_is_sanitized(store):
    saved = call_tool(
        "save_evidence",
        {"evidence_id": "web/yeet.com", "payload": {"kind": "website", "data": {"url": "https://yeet.com"}}},
    )
    loaded = call_tool("get_evidence", {"evidence_id": "web/yeet.com"})
    assert saved["ok"] is True
    assert evidence_path("web/yeet.com").name == "web_yeet_com.json"
    assert loaded["ok"] is True
    assert loaded["data"]["data"]["url"] == "https://yeet.com"
    assert load_evidence("web/yeet.com")["kind"] == "website"


def test_T37_get_evidence_missing_id(store):
    result = call_tool("get_evidence", {"evidence_id": "no_such_evidence"})
    assert_envelope(result)
    assert result["ok"] is False
    assert result["error"] == "evidence_not_found"
