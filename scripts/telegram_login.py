"""Create Telegram user sessions for each configured account."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from telethon import TelegramClient

from intel.config import telegram_accounts


async def login_all() -> None:
    accounts = telegram_accounts()
    if not accounts:
        raise SystemExit("No ACC*_SESSION_NAME / ACC*_API_ID / ACC*_API_HASH values found in .env")
    for account in accounts:
        session_path = account["session"]
        Path(session_path).parent.mkdir(parents=True, exist_ok=True)
        client = TelegramClient(session_path, account["api_id"], account["api_hash"])
        print(f"Logging in {account['name']} ({account['phone']})")
        await client.start(phone=account["phone"] or None)
        me = await client.get_me()
        print(f"Authorized {account['name']} as {getattr(me, 'username', None) or me.id}")
        await client.disconnect()


if __name__ == "__main__":
    asyncio.run(login_all())
