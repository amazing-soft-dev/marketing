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

Telethon stores `sessions/<ACC1_SESSION_NAME>.session` and `sessions/<ACC1_SESSION_NAME>.session-journal`. Add `ACC2_*` for another account. Optionally set `YOUTUBE_API_KEY`. X has no collector. The agent browses official X pages and saves visible facts with `save_evidence`. Telegram collection needs the research account to already be in the channel or group. After that join, collection uses `ACC1_API_ID`, `ACC1_API_HASH`, `ACC1_PHONE`, and the local session. Collectors do not join chats. Do not open Telegram links in the browser.

Create Telegram sessions once:

```powershell
python scripts/telegram_login.py
```

## MCP

`competitor-intel` is a local stdio server. This server has no account sign-in and no website login.

Local Cursor and self-hosted workers load it from the global Cursor MCP file `C:\Users\Pirate\.cursor\mcp.json`. Copy `mcp/cursor-global.example.json` into that file, then reload Cursor. Do not register a second copy in this workspace. Two copies make Cursor load the same server twice.

Hosted Cloud Agents do not read `C:\Users\Pirate\.cursor\mcp.json`. A check of that C-drive file does not prove a hosted cloud agent can see the tools. Add the stdio server in the Cloud Agents MCP dropdown from `mcp/cursor-cloud.example.json`. That example uses `python3` and repo-relative `mcp/server.py`. Telegram collection that needs this machine's sessions should run on a local or self-hosted agent.

Never call `mcp_auth`. If Cursor shows Sign in or Skip, tool discovery failed. Skip is not a declined login. Reload the MCP that this surface actually uses instead of signing in.

```text
python -u mcp/server.py
```

Cloud collection still needs `.env` secrets in the Cloud Agents dashboard. Telegram sessions are local files and are not in git.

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
- Use web search to find official channel URLs, partner names, event names, and bot or Mini App URLs. Collect Telegram, website, Kick, and YouTube metrics with the scripts.
- Write Result from online research about marketing value. Save each web source with `save_evidence` as `webres_<slug>`, then cite that `evidence_id`.
- Research has two steps. Step 1 shows the website and non-Telegram social URLs, names Telegram channels as handles in the join prompt, and waits for the human to join. Step 2 collects after those joins.
- X has no collector. Browse official X pages and save visible facts with `save_evidence`.
- Collect public Telegram bot or Mini App pages with `collect_telegram_bot`. Do not scrape Mini App UI. Users per day stay `not_public` unless a collected public page states that number.
- Channel collectors store media metadata. Use `collect_post_media` for a top post thumbnail, then for the video only when caption plus thumbnail cannot classify a high-signal post.
- Keep `.env` and `sessions/` out of git.
