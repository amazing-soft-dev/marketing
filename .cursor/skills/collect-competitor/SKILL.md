---
name: collect-competitor
description: Finds official competitor social URLs, waits for the human Telegram join, then collects websites, Telegram channels, public bot pages, and other public social profiles through competitor-intel MCP tools. Use when Research-Lead or the user asks to collect competitor channels or run /collect-competitor.
---

# Collect competitor

If `competitor-intel` tools are missing, stop. This local stdio server loads from the global Cursor MCP config on local Cursor and self-hosted workers. Hosted Cloud Agents do not read that global MCP file. Never call `mcp_auth`. If Cursor shows Sign in or Skip, ask to reload the MCP that this surface actually uses. Skip is not a declined login.

Do not open `t.me`, `telegram.me`, or `tg://` links in the browser. Those pages can launch the Telegram app. Discover Telegram handles with web search or a public preview fetch. After the human confirms the join, `collect_telegram_channel` uses the research-account session from `ACC*_API_ID`, `ACC*_API_HASH`, `ACC*_PHONE`, and `python scripts/telegram_login.py`.

## Step 1. Find links, then wait

1. Call `registry_list_competitors`.
2. If the user named a company, search the web for its official website and social URLs. Look for Telegram channel, Telegram group, Telegram bot, Mini App, X, Instagram, Kick, YouTube, TikTok, and Discord. Do this even if a website is already known. Some official URLs are not linked on the homepage.
3. Call `registry_add_competitor` with the official website and every handle found. Record discovery sources, Telegram bots, Mini Apps, and Discord URLs in `notes`. Skip placeholder records such as `sample_competitor`.
4. Show the human the website and non-Telegram social URLs. The Telegram join prompt names each channel or group as a handle such as `@channel`. Do not show a Telegram URL in that join prompt.
5. Mark which Telegram channels and groups the human must join with the research account.
6. Stop and wait. Do not collect Telegram posts yet. Code, MCP, and the agent must not join a Telegram channel or group, and must not import an invite link.

## Step 2. Collect after the human confirms the joins

1. Start only after the human confirms the Telegram joins.
2. Call `collect_website` if a website is present.
3. Call `get_evidence` on the website `evidence_id`. If stored links contain extra official handles, add them with `registry_add_competitor`.
4. Call `collect_telegram_channel` for each Telegram channel or group handle. Do not treat a Telegram bot as a channel. If collection returns `private_or_not_member`, stop and ask the human to join.
5. Call `collect_telegram_bot` for each official bot or Mini App URL. Do not scrape Mini App UI. If the page has no user count, keep `monthly_users` and `users_per_day` null with reason `not_public`. Never copy channel subscribers into Mini App user fields.
6. Call `collect_social_profile` for YouTube, Kick, Instagram, and TikTok handles.
7. For each official X handle, browse the official profile and recent public posts. Save one evidence record such as `x_<handle>` with `save_evidence`. Store only visible fields: followers, bio, post id, text, time, media type, likes, replies, reposts, and views if shown. If a count is not visible, store null and the reason. Do not fill X numbers from search snippets.
8. If step 2 finds a new Telegram channel or group, stop again and ask the human to join before collecting it. Register any new official URL.
9. Channel collect stores media metadata on each post. Do not download thumbnails or videos in this skill. Media files are collected later with `collect_post_media`.
10. Return the list of `evidence_id` values. Do not summarize numbers that tools did not return.
11. If a collector fails, keep the failure reason. Do not replace missing metrics with a web search.
12. If a platform search finds no official URL, record `not_found` for that platform. Do not write `none` unless the search was done.
