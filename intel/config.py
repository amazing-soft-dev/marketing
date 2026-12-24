"""Environment loading. Secrets stay in .env and are never written to evidence."""

from __future__ import annotations

import os
import re
from typing import Any

from dotenv import load_dotenv

from intel.paths import ROOT, SESSIONS_DIR

load_dotenv(ROOT / ".env")

ACCOUNT_PREFIX_RE = re.compile(r"^ACC(\d+)_SESSION_NAME$")
SESSION_NAME_RE = re.compile(r"^[A-Za-z0-9._-]+$")


def http_timeout() -> float:
    raw = os.getenv("HTTP_TIMEOUT_SECONDS", "20")
    try:
        return float(raw)
    except ValueError:
        return 20.0


def x_bearer_token() -> str | None:
    token = os.getenv("X_BEARER_TOKEN", "").strip()
    return token or None


def youtube_api_key() -> str | None:
    key = os.getenv("YOUTUBE_API_KEY", "").strip()
    return key or None


def normalize_phone(phone: str) -> str:
    return re.sub(r"[^\d+]", "", phone.strip())


def session_stem(session_name: str) -> str:
    name = session_name.strip()
    if name.endswith(".session-journal"):
        name = name[: -len(".session-journal")]
    elif name.endswith(".session"):
        name = name[: -len(".session")]
    if not name or not SESSION_NAME_RE.fullmatch(name):
        raise ValueError("invalid_session_name")
    return name


def session_path_for(session_name: str) -> str:
    """Return the Telethon session path without the .session suffix.

    Telethon writes sessions/<name>.session and sessions/<name>.session-journal.
    """
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
    return str((SESSIONS_DIR / session_stem(session_name)).resolve())


def _account_indexes() -> list[int]:
    indexes: set[int] = set()
    for key in os.environ:
        match = ACCOUNT_PREFIX_RE.match(key)
        if match:
            indexes.add(int(match.group(1)))
    return sorted(indexes)


def telegram_accounts() -> list[dict[str, Any]]:
    accounts: list[dict[str, Any]] = []
    for index in _account_indexes():
        prefix = f"ACC{index}_"
        session_name = os.getenv(f"{prefix}SESSION_NAME", "").strip()
        api_id_raw = os.getenv(f"{prefix}API_ID", "").strip()
        api_hash = os.getenv(f"{prefix}API_HASH", "").strip()
        phone = normalize_phone(os.getenv(f"{prefix}PHONE", ""))
        if not session_name or not api_id_raw or not api_hash:
            continue
        try:
            api_id = int(api_id_raw)
            session = session_path_for(session_name)
        except ValueError:
            continue
        accounts.append(
            {
                "name": session_stem(session_name),
                "api_id": api_id,
                "api_hash": api_hash,
                "phone": phone,
                "session": session,
            }
        )
    return accounts
