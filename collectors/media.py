"""Download a stored post thumbnail or video into evidence. Agents call this through MCP."""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

import httpx

import intel.evidence as evidence_store
from intel.config import http_timeout, telegram_accounts
from intel.schema import envelope, missing_field, utc_now


def _safe_post_id(post_id: str) -> str:
    cleaned = "".join(ch if ch.isalnum() or ch in {"-", "_"} else "_" for ch in str(post_id))
    return cleaned or "post"


def media_evidence_id(evidence_id: str, post_id: str, asset: str) -> str:
    base = f"media_{evidence_id}_{_safe_post_id(post_id)}"
    if asset == "video":
        return f"{base}_video"
    return base


def thumbnail_evidence_id(evidence_id: str, post_id: str) -> str:
    return media_evidence_id(evidence_id, post_id, "thumbnail")


def _media_dir(evidence_id: str, post_id: str) -> Path:
    path = evidence_store.EVIDENCE_DIR / "media" / evidence_id / _safe_post_id(post_id)
    path.mkdir(parents=True, exist_ok=True)
    return path


def _find_post(record: dict[str, Any], post_id: str) -> dict[str, Any] | None:
    posts = ((record.get("data") or {}).get("posts")) or []
    for post in posts:
        if str(post.get("id")) == str(post_id):
            return post
    return None


def _thumbnail_ready(evidence_id: str, post_id: str) -> bool:
    record = evidence_store.load_evidence(thumbnail_evidence_id(evidence_id, post_id))
    if not record:
        return False
    path = ((record.get("data") or {}).get("path"))
    return bool(path) and Path(path).exists()


def _write_bytes(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)


def _download_http(url: str) -> bytes:
    response = httpx.get(url, timeout=http_timeout(), follow_redirects=True)
    if response.status_code >= 400:
        raise RuntimeError(f"http_{response.status_code}")
    content = getattr(response, "content", None)
    if content:
        return content
    text = getattr(response, "text", "") or ""
    return text.encode("utf-8")


def _save_media_record(
    *,
    evidence_id: str,
    post_id: str,
    asset: str,
    path: Path,
    media_type: str | None,
    source_url: str | None,
) -> dict[str, Any]:
    media_id = media_evidence_id(evidence_id, post_id, asset)
    payload = {
        "kind": "media",
        "source_evidence_id": evidence_id,
        "source_url": source_url,
        "collected_at": utc_now(),
        "data": {
            "post_id": str(post_id),
            "asset": asset,
            "path": str(path),
            "media_type": media_type,
        },
        "missing": [],
    }
    evidence_store.save_evidence(media_id, payload)
    return envelope(
        ok=True,
        found=True,
        source_url=source_url,
        evidence_id=media_id,
        data=payload["data"],
    )


async def _telegram_download(channel: str, post_id: str, dest: Path, thumbnail: bool) -> None:
    from telethon import TelegramClient

    accounts = telegram_accounts()
    if not accounts:
        raise RuntimeError("credentials_missing")
    last_error: Exception | None = None
    for account in accounts:
        client = TelegramClient(account["session"], account["api_id"], account["api_hash"])
        await client.connect()
        try:
            if not await client.is_user_authorized():
                last_error = RuntimeError("telegram_session_not_authorized")
                continue
            entity = await client.get_entity(channel)
            message = await client.get_messages(entity, ids=int(post_id))
            if message is None:
                raise RuntimeError("not_found")
            await client.download_media(message, file=str(dest), thumb=-1 if thumbnail else None)
            if not dest.exists():
                raise RuntimeError("download_failed")
            return
        except Exception as exc:
            last_error = exc
        finally:
            await client.disconnect()
    raise last_error or RuntimeError("download_failed")


def _x_video_url(post: dict[str, Any]) -> str | None:
    if post.get("video_url"):
        return str(post["video_url"])
    return None


def collect_post_media(evidence_id: str, post_id: str, asset: str = "thumbnail") -> dict[str, Any]:
    asset_name = (asset or "thumbnail").strip().lower()
    if asset_name not in {"thumbnail", "video"}:
        return envelope(
            ok=False,
            found=False,
            evidence_id=evidence_id,
            missing=[missing_field("asset", "unsupported")],
            error="unsupported_asset",
        )
    record = evidence_store.load_evidence(evidence_id)
    if record is None:
        return envelope(
            ok=False,
            found=False,
            evidence_id=evidence_id,
            missing=[missing_field("evidence", "not_found")],
            error="evidence_not_found",
        )
    post = _find_post(record, str(post_id))
    if post is None:
        return envelope(
            ok=False,
            found=False,
            evidence_id=evidence_id,
            missing=[missing_field("post", "not_found")],
            error="post_not_found",
        )
    kind = record.get("kind")
    media_type = post.get("media_type")
    source_url = post.get("post_url") or record.get("source_url")
    if asset_name == "video" and not _thumbnail_ready(evidence_id, str(post_id)):
        return envelope(
            ok=False,
            found=True,
            evidence_id=evidence_id,
            source_url=source_url,
            missing=[missing_field("thumbnail", "thumbnail_required")],
            error="thumbnail_required",
        )
    if kind == "youtube" and asset_name == "video":
        return envelope(
            ok=False,
            found=True,
            evidence_id=evidence_id,
            source_url=source_url,
            missing=[missing_field("video", "not_available_via_api")],
            error="not_available_via_api",
        )

    dest_dir = _media_dir(evidence_id, str(post_id))
    try:
        if kind == "telegram":
            channel = ((record.get("data") or {}).get("channel")) or ""
            suffix = ".jpg" if asset_name == "thumbnail" else ".mp4"
            dest = dest_dir / f"{asset_name}{suffix}"
            asyncio.run(_telegram_download(channel, str(post_id), dest, thumbnail=asset_name == "thumbnail"))
        elif kind == "x":
            if asset_name == "thumbnail":
                url = post.get("preview_url")
                if not url:
                    return envelope(
                        ok=False,
                        found=True,
                        evidence_id=evidence_id,
                        missing=[missing_field("preview_url", "not_available")],
                        error="not_available",
                    )
                dest = dest_dir / "thumbnail.jpg"
                _write_bytes(dest, _download_http(str(url)))
            else:
                url = _x_video_url(post)
                if not url:
                    return envelope(
                        ok=False,
                        found=True,
                        evidence_id=evidence_id,
                        missing=[missing_field("video", "not_available")],
                        error="not_available",
                    )
                dest = dest_dir / "video.mp4"
                _write_bytes(dest, _download_http(url))
        elif kind == "youtube":
            url = post.get("preview_url")
            if not url:
                return envelope(
                    ok=False,
                    found=True,
                    evidence_id=evidence_id,
                    missing=[missing_field("preview_url", "not_available")],
                    error="not_available",
                )
            dest = dest_dir / "thumbnail.jpg"
            _write_bytes(dest, _download_http(str(url)))
        else:
            return envelope(
                ok=False,
                found=True,
                evidence_id=evidence_id,
                missing=[missing_field("media", "unsupported_kind")],
                error="unsupported_kind",
            )
    except Exception as exc:
        reason = str(exc) or "download_failed"
        return envelope(
            ok=False,
            found=True,
            evidence_id=evidence_id,
            source_url=source_url,
            missing=[missing_field(asset_name, reason)],
            error="download_failed",
        )

    return _save_media_record(
        evidence_id=evidence_id,
        post_id=str(post_id),
        asset=asset_name,
        path=dest,
        media_type=media_type,
        source_url=source_url,
    )
