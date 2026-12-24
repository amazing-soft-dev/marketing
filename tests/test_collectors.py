import json

from collectors.social import collect_social_profile
from collectors.telegram import collect_telegram_channel
from collectors.website import collect_website
from intel.evidence import load_evidence
from intel.tools import TOOLS
from tests.conftest import FakeResponse, assert_envelope

WEBSITE_HTML = """
<html>
  <head><title>Example Casino</title></head>
  <body>
    <a href="https://t.me/example">Telegram</a>
    <a href="/join">Join now</a>
    <p>Welcome bonus 100% code WELCOME100 pay with USDT</p>
  </body>
</html>
"""


def test_T21_invalid_website_url_writes_no_evidence(store):
    result = collect_website("not-a-url")
    assert_envelope(result)
    assert result["ok"] is False
    assert result["error"] == "invalid_url"
    assert list(store["evidence"].glob("*.json")) == []


def test_T22_mocked_website_collect_stores_snapshot(store, monkeypatch):
    monkeypatch.setattr(
        "collectors.website.httpx.get",
        lambda *args, **kwargs: FakeResponse(200, text=WEBSITE_HTML, url="https://example.com"),
    )
    result = collect_website("https://example.com")
    assert_envelope(result)
    assert result["ok"] is True
    assert result["found"] is True
    assert result["evidence_id"] == "web_example_com"
    stored = load_evidence("web_example_com")
    assert stored is not None
    assert "https://t.me/example" in stored["data"]["links"]


def test_T23_website_http_500_records_failure(store, monkeypatch):
    monkeypatch.setattr(
        "collectors.website.httpx.get",
        lambda *args, **kwargs: FakeResponse(500, text="error", url="https://example.com"),
    )
    result = collect_website("https://example.com")
    assert_envelope(result)
    assert result["ok"] is False
    assert result["error"] == "http_error"
    assert any(item["reason"] == "http_500" for item in result["missing"])


def test_T24_x_api_collector_is_removed():
    assert "collect_x_account" not in TOOLS


def test_T25_youtube_missing_key_returns_credentials_missing(monkeypatch):
    monkeypatch.setattr("collectors.youtube.youtube_api_key", lambda: None)
    result = collect_social_profile("youtube", "yeet")
    assert_envelope(result)
    assert result["ok"] is False
    assert result["error"] == "credentials_missing"
    assert any(item["field"] == "YOUTUBE_API_KEY" for item in result["missing"])


def test_T26_telegram_missing_accounts_returns_credentials_missing(monkeypatch):
    monkeypatch.setattr("collectors.telegram.telegram_accounts", lambda: [])
    result = collect_telegram_channel("yeetcasino")
    assert_envelope(result)
    assert result["ok"] is False
    assert result["error"] == "credentials_missing"


def test_T27_x_api_module_is_removed():
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent
    assert not (root / "collectors" / "x.py").exists()
    source = (root / "mcp" / "server.py").read_text(encoding="utf-8")
    assert "collect_x_account" not in source
    assert "api.x.com" not in source


def test_T28_mocked_kick_collect_stores_followers(store, monkeypatch):
    monkeypatch.setattr(
        "collectors.kick.httpx.get",
        lambda *args, **kwargs: FakeResponse(200, {"followers_count": 1234, "livestream": None}),
    )
    result = collect_social_profile("kick", "yeetcasino")
    assert_envelope(result)
    assert result["ok"] is True
    assert result["evidence_id"] == "kick_yeetcasino"
    assert result["data"]["followers"] == 1234
    assert result["data"]["live"] is False


def test_T29_kick_404_returns_not_found(store, monkeypatch):
    monkeypatch.setattr(
        "collectors.kick.httpx.get",
        lambda *args, **kwargs: FakeResponse(404, {}),
    )
    result = collect_social_profile("kick", "missingchannel")
    assert_envelope(result)
    assert result["ok"] is True
    assert result["found"] is False
    assert any(item["reason"] == "not_found" for item in result["missing"])


def test_T30_instagram_metrics_not_available():
    result = collect_social_profile("instagram", "yeetcasino")
    assert_envelope(result)
    assert result["ok"] is True
    assert result["found"] is False
    assert any(item["field"] == "metrics" and item["reason"] == "not_available" for item in result["missing"])
    assert "official_competitor_api_restricted" in result["warnings"]


def test_T31_tiktok_metrics_not_available():
    result = collect_social_profile("tiktok", "yeetcasino")
    assert_envelope(result)
    assert result["ok"] is True
    assert result["found"] is False
    assert any(item["field"] == "metrics" and item["reason"] == "not_available" for item in result["missing"])


def test_T32_unsupported_platform_returns_error():
    result = collect_social_profile("linkedin", "yeet")
    assert_envelope(result)
    assert result["ok"] is False
    assert result["error"] == "unsupported_platform"


def test_T38_x_bearer_token_is_removed_from_config_and_env_example():
    from pathlib import Path

    from intel import config

    root = Path(__file__).resolve().parent.parent
    assert not hasattr(config, "x_bearer_token")
    example = (root / ".env.example").read_text(encoding="utf-8")
    readme = (root / "README.md").read_text(encoding="utf-8")
    assert "X_BEARER_TOKEN" not in example
    assert "X_BEARER_TOKEN" not in readme


def _youtube_success(url, **kwargs):
    target = str(url)
    if target.endswith("/channels"):
        return FakeResponse(
            200,
            {
                "items": [
                    {
                        "id": "UCabcdefghijk",
                        "snippet": {"title": "Yeet", "customUrl": "@yeet"},
                        "statistics": {"subscriberCount": "50"},
                    }
                ]
            },
        )
    if target.endswith("/search"):
        return FakeResponse(200, {"items": [{"id": {"videoId": "vid1"}}]})
    return FakeResponse(
        200,
        {
            "items": [
                {
                    "id": "vid1",
                    "snippet": {"title": "Clip", "publishedAt": "2026-12-20T00:00:00Z"},
                    "statistics": {"viewCount": "9", "likeCount": "1", "commentCount": "0"},
                }
            ]
        },
    )


BOT_HTML_NO_COUNT = """
<html>
  <head><title>Sample Bot</title></head>
  <body>
    <div class="tgme_page_title">Sample Bot</div>
    <div class="tgme_page_extra">bot</div>
    <p>Play in the Mini App</p>
  </body>
</html>
"""

BOT_HTML_MONTHLY = """
<html>
  <head><title>Sample Bot</title></head>
  <body>
    <div class="tgme_page_extra">12 345 monthly users</div>
    <p>Play now</p>
  </body>
</html>
"""

BOT_HTML_SUBSCRIBERS = """
<html>
  <head><title>Sample Channel</title></head>
  <body>
    <div class="tgme_page_extra">10 000 subscribers</div>
  </body>
</html>
"""


def test_T77_telegram_bot_without_user_count_is_not_public(store, monkeypatch):
    from collectors.telegram_bot import collect_telegram_bot

    monkeypatch.setattr(
        "collectors.telegram_bot.httpx.get",
        lambda *args, **kwargs: FakeResponse(200, text=BOT_HTML_NO_COUNT, url="https://t.me/samplebot"),
    )
    result = collect_telegram_bot("samplebot")
    assert_envelope(result)
    assert result["ok"] is True
    assert result["evidence_id"] == "tgbot_samplebot"
    stored = load_evidence("tgbot_samplebot")
    assert stored["data"]["monthly_users"] is None
    assert stored["data"]["users_per_day"] is None
    reasons = {(item["field"], item["reason"]) for item in stored["missing"]}
    assert ("monthly_users", "not_public") in reasons
    assert ("users_per_day", "not_public") in reasons


def test_T78_telegram_bot_stores_visible_monthly_users(store, monkeypatch):
    from collectors.telegram_bot import collect_telegram_bot

    monkeypatch.setattr(
        "collectors.telegram_bot.httpx.get",
        lambda *args, **kwargs: FakeResponse(200, text=BOT_HTML_MONTHLY, url="https://t.me/samplebot"),
    )
    result = collect_telegram_bot("https://t.me/samplebot")
    assert result["ok"] is True
    stored = load_evidence("tgbot_samplebot")
    assert stored["data"]["monthly_users"] == 12345
    assert stored["data"]["users_per_day"] is None


def test_T79_telegram_bot_does_not_copy_subscribers_into_user_counts(store, monkeypatch):
    from collectors.telegram_bot import collect_telegram_bot

    monkeypatch.setattr(
        "collectors.telegram_bot.httpx.get",
        lambda *args, **kwargs: FakeResponse(200, text=BOT_HTML_SUBSCRIBERS, url="https://t.me/samplebot"),
    )
    collect_telegram_bot("samplebot")
    stored = load_evidence("tgbot_samplebot")
    assert stored["data"]["monthly_users"] is None
    assert stored["data"]["users_per_day"] is None
    assert stored["data"].get("subscribers") in (None, 10000)


def test_T39_youtube_key_absent_from_evidence_and_result(store, monkeypatch):
    key = "secret-yt-key"
    monkeypatch.setattr("collectors.youtube.youtube_api_key", lambda: key)
    monkeypatch.setattr("collectors.youtube.httpx.get", _youtube_success)
    result = collect_social_profile("youtube", "yeet")
    assert result["ok"] is True
    files = list(store["evidence"].glob("yt_*.json"))
    assert files
    stored = files[0].read_text(encoding="utf-8")
    dumped = json.dumps(result)
    assert key not in stored
    assert key not in dumped
