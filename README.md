# Competitor research agents

Research-only system for competitor sales signals. The agent finds official social URLs. Scripts collect and calculate. Agents interpret collected evidence.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Fill `.env` with one block per Telegram account:

```text
ACC1_SESSION_NAME=account1
ACC1_API_ID=0
ACC1_API_HASH=
ACC1_PHONE=
```

Telethon stores `sessions/<ACC1_SESSION_NAME>.session` and `sessions/<ACC1_SESSION_NAME>.session-journal`. Add `ACC2_*` for another account. Optionally set `X_BEARER_TOKEN` and `YOUTUBE_API_KEY`.

Create Telegram sessions once:

```powershell
python scripts/telegram_login.py
```

## MCP

Run Research-Lead in this local folder. A cloud Project attached to another repository cannot see these collectors, `.env`, or Telegram sessions.

Point the agent host at the venv interpreter and the absolute server path. Some hosts start MCP from a different working directory, so a relative `mcp/server.py` path will fail.

This is a local stdio server. It has no account sign-in. If Cursor shows Connect or Sign in, enable or approve `competitor-intel` instead.

```text
C:\Users\Pirate\AppData\Local\Python\pythoncore-3.14-64\python.exe -u E:\1.workspace\1Mine\marketing\mcp\server.py
```

Read `AGENTS.md` before running the research lead.

## Smoke run

The smoke run uses fixture evidence. It does not need live credentials.

```powershell
python scripts/smoke_run.py
pytest
```

## Rules

- Do not invent revenue, FTD, or missing metrics.
- Prefer views, reactions, forwards, and growth over post counts.
- Use web search only to find official channel URLs. Collect metrics with the scripts.
- Keep `.env` and `sessions/` out of git.
