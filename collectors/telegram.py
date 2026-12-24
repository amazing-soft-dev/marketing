"""Collect public Telegram channel history through user-account MTProto sessions."""

from __future__ import annotations

import asyncio
from typing import Any

from collectors.media_meta import telegram_media_fields
from intel.config import telegram_accounts
from intel.evidence import load_evidence, save_evidence
from intel.offers import extract_from_text
from intel.schema import envelope, missing_field, utc_now
from intel.snapshots import merge_audience_snapshots, merge_posts

ACCOUNT_DELAY_SECONDS = 1.0
_account_index = 0


def _next_account(accounts: list[dict[str, Any]]) -> dict[str, Any]:
    global _account_index
    account = accounts[_account_index % len(accounts)]
    _account_index += 1
    return account


def _reaction_total(message: Any) -> int | None:
    reactions = getattr(message, "reactions", None)
    results = getattr(reactions, "results", None) if reactions else None
    if not results:
        return 0 if reactions is not None else None
    total = 0
    for item in results:
        total += int(getattr(item, "count", 0) or 0)
    return total


async def _collect_with_account(account: dict[str, Any], channel: str, limit: int) -> dict[str, Any]:
    from telethon import TelegramClient
    from telethon.errors import ChannelPrivateError, UsernameInvalidError, UsernameNotOccupiedError
    from telethon.tl.functions.channels import GetFullChannelRequest

    session_path = account["session"]
    client = TelegramClient(session_path, account["api_id"], account["api_hash"])
    await client.connect()
    try:
        if not await client.is_user_authorized():
            return envelope(
                ok=False,
                found=False,
                source_url=f"https://t.me/{channel}",
                missing=[missing_field("session", "not_authorized")],
                error="telegram_session_not_authorized",
                warnings=[f"account={account['name']}"],
            )
        try:
            entity = await client.get_entity(channel)
        except (UsernameInvalidError, UsernameNotOccupiedError, ValueError):
            return envelope(
                ok=True,
                found=False,
                source_url=f"https://t.me/{channel}",
                missing=[missing_field("channel", "not_found")],
            )
        except ChannelPrivateError:
            return envelope(
                ok=True,
                found=False,
                source_url=f"https://t.me/{channel}",
                missing=[missing_field("channel", "private_or_not_member")],
            )

        subscribers = None
        about = None
        try:
            full = await client(GetFullChannelRequest(entity))
            subscribers = getattr(full.full_chat, "participants_count", None)
            about = getattr(full.full_chat, "about", None)
        except Exception:
            subscribers = getattr(entity, "participants_count", None)

        username = getattr(entity, "username", None) or channel
        posts: list[dict[str, Any]] = []
        async for message in client.iter_messages(entity, limit=limit):
            text = message.message or ""
            extracted = extract_from_text(text)
            post = {
                "id": message.id,
                "date": message.date.replace(microsecond=0).isoformat() if message.date else None,
                "text": text,
                "views": getattr(message, "views", None),
                "forwards": getattr(message, "forwards", None),
                "reactions_total": _reaction_total(message),
                "replies": getattr(getattr(message, "replies", None), "replies", None),
                "links": extracted["urls"],
                "promo_codes": extracted["promo_codes"],
                "fwd_from": str(getattr(getattr(message, "fwd_from", None), "from_name", None) or "") or None,
            }
            post.update(telegram_media_fields(message, str(username)))
            posts.append(post)
        evidence_id = f"tg_{str(username).lower()}"
        collected_at = utc_now()
        previous = load_evidence(evidence_id) or {}
        previous_data = previous.get("data") or {}
        data = {
            "channel": username,
            "title": getattr(entity, "title", None),
            "about": about,
            "subscribers": subscribers,
            "posts": merge_posts(previous_data.get("posts"), posts, collected_at, published_key="date"),
            "account_used": account["name"],
            "audience_snapshots": merge_audience_snapshots(previous_data.get("audience_snapshots"), collected_at, subscribers),
        }
        missing = [
            missing_field("subscriber_sources", "admin_only"),
            missing_field("revenue", "not_public"),
            missing_field("ftd", "not_public"),
        ]
        save_evidence(
            evidence_id,
            {
                "kind": "telegram",
                "source_url": f"https://t.me/{username}",
                "collected_at": collected_at,
                "data": data,
                "missing": missing,
            },
        )
        return envelope(
            ok=True,
            found=True,
            source_url=f"https://t.me/{username}",
            evidence_id=evidence_id,
            data={
                "channel": username,
                "subscribers": subscribers,
                "posts_collected": len(posts),
                "account_used": account["name"],
            },
            missing=missing,
        )
    finally:
        await client.disconnect()


async def collect_telegram_channel_async(channel: str, limit: int = 200) -> dict[str, Any]:
    handle = channel.lstrip("@").strip()
    accounts = telegram_accounts()
    if not accounts:
        return envelope(
            ok=False,
            found=False,
            source_url=f"https://t.me/{handle}",
            missing=[missing_field("ACC1_API_ID", "credentials_missing")],
            error="credentials_missing",
        )
    last_error: dict[str, Any] | None = None
    for _ in accounts:
        account = _next_account(accounts)
        try:
            result = await _collect_with_account(account, handle, limit)
        except Exception as exc:
            last_error = envelope(
                ok=False,
                found=False,
                source_url=f"https://t.me/{handle}",
                missing=[missing_field("channel", "collect_failed")],
                error=str(exc),
                warnings=[f"account={account['name']}"],
            )
            await asyncio.sleep(ACCOUNT_DELAY_SECONDS)
            continue
        if result.get("ok") and result.get("found"):
            return result
        if result.get("error") == "telegram_session_not_authorized":
            last_error = result
            await asyncio.sleep(ACCOUNT_DELAY_SECONDS)
            continue
        return result
    return last_error or envelope(
        ok=False,
        found=False,
        source_url=f"https://t.me/{handle}",
        error="all_accounts_failed",
    )


def collect_telegram_channel(channel: str, limit: int = 200) -> dict[str, Any]:
    return asyncio.run(collect_telegram_channel_async(channel, limit))
