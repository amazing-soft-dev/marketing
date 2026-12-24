from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

from collectors.social import collect_social_profile
from collectors.telegram import collect_telegram_channel
from intel.evidence import load_evidence, save_evidence
from intel.snapshots import merge_posts
from intel.tools import TOOLS, call_tool
from tests.conftest import FakeResponse, assert_envelope

ROOT = Path(__file__).resolve().parent.parent
ACCOUNT = {
    "name": "account1",
    "api_id": 1,
    "api_hash": "hash",
    "phone": "+10000000000",
    "session": "sessions/account1",
}


class FakeTelegramClient:
    def __init__(self, messages, downloads=None):
        self.messages = messages
        self.downloads = downloads if downloads is not None else {}

    async def connect(self):
        return None

    async def disconnect(self):
        return None

    async def is_user_authorized(self):
        return True

    async def get_entity(self, channel):
        return SimpleNamespace(username=channel, title="YEET", participants_count=10)

    async def __call__(self, request):
        return SimpleNamespace(full_chat=SimpleNamespace(participants_count=10, about=""))

    async def iter_messages(self, entity, limit=200):
        for message in self.messages[:limit]:
            yield message

    async def get_messages(self, entity, ids=None):
        wanted = {int(ids)} if not isinstance(ids, list) else {int(item) for item in ids}
        for message in self.messages:
            if message.id in wanted:
                return message
        return None

    async def download_media(self, message, file=None, thumb=None):
        payload = self.downloads.get((message.id, "thumb" if thumb is not None else "file"), b"media-bytes")
        path = Path(file)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
        return str(path)


def _message(message_id, text="", photo=None, video=None, views=10):
    return SimpleNamespace(
        id=message_id,
        message=text,
        date=datetime(2026, 12, 20, tzinfo=timezone.utc),
        views=views,
        forwards=0,
        reactions=None,
        replies=None,
        photo=photo,
        video=video,
        gif=None,
        document=None,
        grouped_id=None,
        fwd_from=None,
        media=photo or video,
    )


def _install_telegram(monkeypatch, messages, downloads=None):
    client = FakeTelegramClient(messages, downloads=downloads)
    monkeypatch.setattr("collectors.telegram.telegram_accounts", lambda: [ACCOUNT])
    monkeypatch.setattr("collectors.telegram.TelegramClient", lambda *args, **kwargs: client, raising=False)
    monkeypatch.setattr("telethon.TelegramClient", lambda *args, **kwargs: client)
    return client


def test_T51_telegram_text_post_stores_media_type_text(store, monkeypatch):
    _install_telegram(monkeypatch, [_message(1, text="hello channel")])
    result = collect_telegram_channel("yeetcasino")
    assert_envelope(result)
    stored = load_evidence("tg_yeetcasino")
    post = stored["data"]["posts"][0]
    assert post["media_type"] == "text"
    assert post["post_url"] == "https://t.me/yeetcasino/1"
    media_root = store["evidence"] / "media"
    assert not media_root.exists() or list(media_root.rglob("*")) == []


def test_T52_telegram_photo_post_stores_caption_and_url(store, monkeypatch):
    _install_telegram(monkeypatch, [_message(2, text="bonus banner", photo=object())])
    collect_telegram_channel("yeetcasino")
    post = load_evidence("tg_yeetcasino")["data"]["posts"][0]
    assert post["media_type"] == "photo"
    assert post["text"] == "bonus banner"
    assert post["post_url"] == "https://t.me/yeetcasino/2"


def test_T53_telegram_video_post_stores_duration_and_url(store, monkeypatch):
    video = SimpleNamespace(duration=12)
    _install_telegram(monkeypatch, [_message(3, text="table clip", video=video)])
    collect_telegram_channel("yeetcasino")
    post = load_evidence("tg_yeetcasino")["data"]["posts"][0]
    assert post["media_type"] == "video"
    assert post["duration_seconds"] == 12
    assert post["post_url"] == "https://t.me/yeetcasino/3"


def test_T54_saved_x_photo_post_keeps_preview_url(store):
    save_evidence(
        "x_yeet",
        {
            "kind": "x",
            "data": {
                "handle": "yeet",
                "posts": [
                    {
                        "id": "11",
                        "text": "photo post",
                        "media_type": "photo",
                        "preview_url": "https://pbs.example/photo.jpg",
                    }
                ],
            },
        },
    )
    post = load_evidence("x_yeet")["data"]["posts"][0]
    assert post["media_type"] == "photo"
    assert post["preview_url"] == "https://pbs.example/photo.jpg"


def test_T55_saved_x_video_post_keeps_duration_seconds(store):
    save_evidence(
        "x_yeet",
        {
            "kind": "x",
            "data": {
                "handle": "yeet",
                "posts": [
                    {
                        "id": "12",
                        "text": "video post",
                        "media_type": "video",
                        "duration_seconds": 15,
                        "preview_url": "https://pbs.example/preview.jpg",
                    }
                ],
            },
        },
    )
    post = load_evidence("x_yeet")["data"]["posts"][0]
    assert post["media_type"] == "video"
    assert post["duration_seconds"] == 15


def test_T56_saved_x_unknown_media_keeps_missing_reason(store):
    save_evidence(
        "x_yeet",
        {
            "kind": "x",
            "data": {
                "handle": "yeet",
                "posts": [
                    {
                        "id": "13",
                        "text": "maybe media",
                        "media_type": "unknown",
                        "media_missing": "not_visible",
                    }
                ],
            },
        },
    )
    post = load_evidence("x_yeet")["data"]["posts"][0]
    assert post["media_type"] == "unknown"
    assert post.get("media_missing")


def test_T57_youtube_video_stores_description_thumbnail_and_duration(store, monkeypatch):
    monkeypatch.setattr("collectors.youtube.youtube_api_key", lambda: "secret-yt-key")

    def fake_get(url, **kwargs):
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
                        "snippet": {
                            "title": "Clip",
                            "description": "table gameplay",
                            "publishedAt": "2026-12-20T00:00:00Z",
                            "thumbnails": {"high": {"url": "https://i.ytimg.com/vi/vid1/hqdefault.jpg"}},
                        },
                        "statistics": {"viewCount": "9", "likeCount": "1", "commentCount": "0"},
                        "contentDetails": {"duration": "PT12S"},
                    }
                ]
            },
        )

    monkeypatch.setattr("collectors.youtube.httpx.get", fake_get)
    collect_social_profile("youtube", "yeet")
    stored = load_evidence("yt_yeet")
    post = stored["data"]["posts"][0]
    assert post["text"] == "Clip"
    assert post["description"] == "table gameplay"
    assert post["preview_url"] == "https://i.ytimg.com/vi/vid1/hqdefault.jpg"
    assert post["duration_seconds"] == 12
    assert post["post_url"] == "https://www.youtube.com/watch?v=vid1"


def test_T58_merge_posts_backfills_media_type_when_window_not_due():
    previous = [
        {
            "id": 1,
            "date": "2026-12-23T10:00:00Z",
            "views": 100,
            "reaction_snapshots": [{"window_hours": 1, "views": 100}],
        }
    ]
    fresh = [{"id": 1, "date": "2026-12-23T10:00:00Z", "views": 180, "media_type": "photo"}]
    merged = merge_posts(previous, fresh, "2026-12-23T12:00:00Z")
    assert merged[0]["views"] == 100
    assert merged[0]["media_type"] == "photo"


def _seed_telegram_photo(store):
    save_evidence(
        "tg_yeetcasino",
        {
            "kind": "telegram",
            "source_url": "https://t.me/yeetcasino",
            "data": {
                "channel": "yeetcasino",
                "posts": [
                    {
                        "id": 2,
                        "text": "bonus banner",
                        "media_type": "photo",
                        "post_url": "https://t.me/yeetcasino/2",
                    }
                ],
            },
        },
    )


def _seed_telegram_video(store):
    save_evidence(
        "tg_yeetcasino",
        {
            "kind": "telegram",
            "source_url": "https://t.me/yeetcasino",
            "data": {
                "channel": "yeetcasino",
                "posts": [
                    {
                        "id": 3,
                        "text": "table clip",
                        "media_type": "video",
                        "duration_seconds": 12,
                        "post_url": "https://t.me/yeetcasino/3",
                    }
                ],
            },
        },
    )


def test_T59_collect_post_media_thumbnail_writes_evidence_and_file(store, monkeypatch):
    from collectors.media import collect_post_media

    _seed_telegram_photo(store)
    video = None
    _install_telegram(
        monkeypatch,
        [_message(2, text="bonus banner", photo=object())],
        downloads={(2, "thumb"): b"thumb-bytes"},
    )
    result = collect_post_media("tg_yeetcasino", "2", "thumbnail")
    assert_envelope(result)
    assert result["ok"] is True
    assert result["evidence_id"] == "media_tg_yeetcasino_2"
    stored = load_evidence("media_tg_yeetcasino_2")
    path = Path(stored["data"]["path"])
    assert path.exists()
    assert path.read_bytes() == b"thumb-bytes"
    assert video is None


def test_T60_collect_post_media_video_requires_thumbnail(store, monkeypatch):
    from collectors.media import collect_post_media

    _seed_telegram_video(store)
    _install_telegram(monkeypatch, [_message(3, text="table clip", video=SimpleNamespace(duration=12))])
    result = collect_post_media("tg_yeetcasino", "3", "video")
    assert_envelope(result)
    assert result["ok"] is False
    reasons = {item["reason"] for item in result["missing"]}
    assert "thumbnail_required" in reasons or result.get("error") == "thumbnail_required"
    media_root = store["evidence"] / "media"
    video_files = list(media_root.rglob("*.mp4")) if media_root.exists() else []
    assert video_files == []


def test_T61_collect_post_media_video_after_thumbnail_writes_file(store, monkeypatch):
    from collectors.media import collect_post_media

    _seed_telegram_video(store)
    _install_telegram(
        monkeypatch,
        [_message(3, text="table clip", video=SimpleNamespace(duration=12))],
        downloads={(3, "thumb"): b"thumb-bytes", (3, "file"): b"video-bytes"},
    )
    thumb = collect_post_media("tg_yeetcasino", "3", "thumbnail")
    assert thumb["ok"] is True
    result = collect_post_media("tg_yeetcasino", "3", "video")
    assert_envelope(result)
    assert result["ok"] is True
    stored = load_evidence(result["evidence_id"])
    path = Path(stored["data"]["path"])
    assert path.exists()
    assert path.read_bytes() == b"video-bytes"


def test_T62_youtube_video_asset_is_not_available_via_api(store, monkeypatch):
    from collectors.media import collect_post_media

    save_evidence(
        "yt_yeet",
        {
            "kind": "youtube",
            "data": {
                "posts": [
                    {
                        "id": "vid1",
                        "text": "Clip",
                        "media_type": "video",
                        "preview_url": "https://i.ytimg.com/vi/vid1/hqdefault.jpg",
                        "post_url": "https://www.youtube.com/watch?v=vid1",
                    }
                ]
            },
        },
    )
    save_evidence(
        "media_yt_yeet_vid1",
        {
            "kind": "media",
            "source_evidence_id": "yt_yeet",
            "data": {"post_id": "vid1", "asset": "thumbnail", "path": str(store["evidence"] / "thumb.jpg")},
        },
    )
    (store["evidence"] / "thumb.jpg").write_bytes(b"thumb")
    result = collect_post_media("yt_yeet", "vid1", "video")
    assert_envelope(result)
    reasons = {item["reason"] for item in result["missing"]}
    assert "not_available_via_api" in reasons or result.get("error") == "not_available_via_api"
    media_root = store["evidence"] / "media"
    video_files = [path for path in media_root.rglob("*") if path.suffix.lower() in {".mp4", ".webm", ".mkv"}] if media_root.exists() else []
    assert video_files == []


def test_T63_collect_post_media_missing_evidence(store):
    from collectors.media import collect_post_media

    result = collect_post_media("missing_channel", "1", "thumbnail")
    assert_envelope(result)
    assert result["ok"] is False
    assert result["error"] == "evidence_not_found"


def test_T64_x_thumbnail_uses_stored_preview_url_without_api(store, monkeypatch):
    from collectors.media import collect_post_media

    save_evidence(
        "x_yeet",
        {
            "kind": "x",
            "data": {
                "handle": "yeet",
                "posts": [
                    {
                        "id": "11",
                        "text": "photo post",
                        "media_type": "photo",
                        "preview_url": "https://pbs.example/photo.jpg",
                        "post_url": "https://x.com/yeet/status/11",
                    }
                ],
            },
        },
    )

    def fake_get(url, **kwargs):
        assert "api.x.com" not in str(url)
        response = FakeResponse(200, {})
        response.content = b"image-bytes"
        return response

    monkeypatch.setattr("collectors.media.httpx.get", fake_get, raising=False)
    monkeypatch.setattr("httpx.get", fake_get)
    result = collect_post_media("x_yeet", "11", "thumbnail")
    assert_envelope(result)
    assert result["ok"] is True
    stored = (store["evidence"] / "media_x_yeet_11.json").read_text(encoding="utf-8")
    assert "api.x.com" not in stored


def test_T65_collect_post_media_is_registered():
    assert "collect_post_media" in TOOLS
    source = (ROOT / "mcp" / "server.py").read_text(encoding="utf-8")
    assert "def collect_post_media" in source


def test_T66_agent_docs_name_collect_post_media_and_sequence():
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    skill = (ROOT / ".cursor" / "skills" / "analyze-channel" / "SKILL.md").read_text(encoding="utf-8")
    assert "collect_post_media" in agents
    assert "collect_post_media" in skill
    assert "thumbnail" in skill
    assert "video" in skill


def test_T67_collect_post_media_unknown_post_id(store):
    from collectors.media import collect_post_media

    _seed_telegram_photo(store)
    result = collect_post_media("tg_yeetcasino", "99", "thumbnail")
    assert_envelope(result)
    assert result["ok"] is False
    assert any(item["reason"] == "not_found" for item in result["missing"])


def test_T68_saved_x_text_post_keeps_media_type_text(store):
    save_evidence(
        "x_yeet",
        {
            "kind": "x",
            "data": {
                "handle": "yeet",
                "posts": [{"id": "14", "text": "hello", "media_type": "text"}],
            },
        },
    )
    post = load_evidence("x_yeet")["data"]["posts"][0]
    assert post["media_type"] == "text"


def test_T69_x_video_without_stored_video_url_records_missing(store):
    from collectors.media import collect_post_media

    save_evidence(
        "x_yeet",
        {
            "kind": "x",
            "data": {
                "handle": "yeet",
                "posts": [
                    {
                        "id": "12",
                        "text": "video post",
                        "media_type": "video",
                        "preview_url": "https://pbs.example/preview.jpg",
                        "post_url": "https://x.com/yeet/status/12",
                    }
                ],
            },
        },
    )
    save_evidence(
        "media_x_yeet_12",
        {
            "kind": "media",
            "source_evidence_id": "x_yeet",
            "data": {"post_id": "12", "asset": "thumbnail", "path": str(store["evidence"] / "thumb.jpg")},
        },
    )
    (store["evidence"] / "thumb.jpg").write_bytes(b"thumb")
    result = collect_post_media("x_yeet", "12", "video")
    assert_envelope(result)
    assert result["ok"] is False
    assert any(item["field"] == "video" and item["reason"] == "not_available" for item in result["missing"])
    media_root = store["evidence"] / "media"
    video_files = list(media_root.rglob("*.mp4")) if media_root.exists() else []
    assert video_files == []


def test_T70_youtube_key_absent_from_media_evidence(store, monkeypatch):
    from collectors.media import collect_post_media

    key = "secret-yt-key"
    monkeypatch.setattr("collectors.youtube.youtube_api_key", lambda: key)
    monkeypatch.setattr("collectors.media.youtube_api_key", lambda: key, raising=False)
    save_evidence(
        "yt_yeet",
        {
            "kind": "youtube",
            "data": {
                "posts": [
                    {
                        "id": "vid1",
                        "text": "Clip",
                        "media_type": "video",
                        "preview_url": "https://i.ytimg.com/vi/vid1/hqdefault.jpg",
                    }
                ]
            },
        },
    )

    def fake_get(url, **kwargs):
        response = FakeResponse(200, {})
        response.content = b"yt-thumb"
        return response

    monkeypatch.setattr("collectors.media.httpx.get", fake_get, raising=False)
    result = collect_post_media("yt_yeet", "vid1", "thumbnail")
    stored_path = store["evidence"] / "media_yt_yeet_vid1.json"
    stored = stored_path.read_text(encoding="utf-8") if stored_path.exists() else ""
    dumped = json.dumps(result)
    assert key not in stored
    assert key not in dumped
