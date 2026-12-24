---
name: research-lead
description: Runs the competitor research lead workflow for the marketing project. Finds official social URLs, waits for the human Telegram join, collects those channels through competitor-intel MCP tools, analyzes engagement, and writes a sales-signal report. Use when the user asks to research competitors, run Research-Lead, collect competitor channels, or write a competitor sales-signal report.
---

# Research Lead

Use this skill for competitor research in `amazing-soft-dev/marketing` or the local workspace `E:\1.workspace\1Mine\marketing`.

## Contract

- The agent finds official channel URLs. Scripts collect and calculate. Interpret stored facts.
- Use web search to find a company's official website and social URLs, partner names, event names, and bot or Mini App URLs.
- Use web search and fetch for Result online research. Save each source with `save_evidence` as `webres_<slug>`, then cite that `evidence_id`.
- After the URLs are registered, use `competitor-intel` MCP tools for Telegram, website, Kick, YouTube, Instagram, TikTok, and public bot or Mini App collection.
- For X, browse official pages, save visible facts with `save_evidence`, then analyze that stored record.
- Search snippets may not supply collector metrics such as views, followers, or growth.
- Result may include third-party deposit, funding, and marketing claims when each claim cites saved web evidence.
- Do not write or edit collector code.
- Do not invent views, reactions, forwards, growth, revenue, or FTD.
- If a tool fails, record the failure reason. Do not fill the gap.
- If `competitor-intel` tools are missing, stop. A cloud Project on another repository cannot collect this evidence.
- `competitor-intel` is a local stdio server. Local Cursor and self-hosted workers load it from the global Cursor MCP config. Hosted Cloud Agents do not read that global MCP file. Never call `mcp_auth`. If Cursor shows Sign in or Skip, reload the MCP that this surface actually uses. Skip is not a declined login.
- Telegram and YouTube collection need `.env` credentials.
- After the human confirms the join, Telegram collection uses the research-account session. Do not open Telegram in the browser to collect.
- Do not open `t.me`, `telegram.me`, or `tg://` links in the browser. Those pages can launch the Telegram app.
- The Telegram join prompt names each channel or group as a handle such as `@channel`. Do not show a Telegram URL in that join prompt.
- A homepage snapshot is not a complete channel map. Search for official social URLs even when the website omits them.
- Code, MCP, and the agent must not join a Telegram channel or group, and must not import an invite link.
- Do not scrape Mini App UI. Mini App users per day stay `not_public` unless a collected public page states that number.

## Required sequence

### Step 1. Find links, then wait for the human Telegram join

1. Follow the `collect-competitor` skill through URL discovery, registration, and the human-facing join prompt.
2. Stop and wait. Do not collect Telegram posts yet.
3. Continue only after the human says the Telegram channels and groups are joined.

### Step 2. Research after the joins

1. Finish the `collect-competitor` skill: collect website, Telegram, public bot or Mini App pages, Kick, YouTube, Instagram, and TikTok, then browse and save X.
2. If Telegram returns `private_or_not_member`, stop and ask the human to join. Do not join in code.
3. If step 2 finds a new Telegram channel or group, stop again and ask the human to join before collecting it.
4. For each collected channel `evidence_id`, follow the `analyze-channel` skill.
5. Research the company online for Result, save each source with `save_evidence`, then follow the `write-report` skill.
6. Stop after a validated 15-section sales-signal report with a Result section. Do not write a campaign plan.

## Allowed tools

- Web search and fetch, to discover official website and social URLs, browse official X pages, and research Result marketing value
- `registry_add_competitor`
- `registry_list_competitors`
- `collect_telegram_channel`
- `collect_telegram_bot`
- `collect_website`
- `collect_social_profile`
- `collect_post_media`
- `extract_offers`
- `compute_channel_metrics`
- `save_evidence`
- `get_evidence`
- `compare_competitors`
- `build_competitor_report`
- `validate_report`
