---
name: collect-competitor
description: Finds official competitor social URLs, registers them, then collects websites, Telegram channels, X accounts, and other public social profiles through competitor-intel MCP tools. Use when Research-Lead or the user asks to collect competitor channels or run /collect-competitor.
---

# Collect competitor

1. Call `registry_list_competitors`.
2. If the user named a company, search the web for its official website and social URLs. Look for Telegram channel, Telegram bot, X, Instagram, Kick, YouTube, TikTok, and Discord. Do this even if a website is already known. Some official URLs are not linked on the homepage.
3. Call `registry_add_competitor` with the official website and every handle found. Record discovery sources and non-collectable URLs in `notes`. Skip placeholder records such as `sample_competitor`.
4. Call `collect_website` if a website is present.
5. Call `get_evidence` on the website `evidence_id`. If stored links contain extra official handles, add them with `registry_add_competitor`.
6. Call `collect_telegram_channel` for each Telegram channel handle. Do not treat a Telegram bot as a channel.
7. Call `collect_x_account` for each X handle.
8. Call `collect_social_profile` for YouTube, Kick, Instagram, and TikTok handles.
9. Return the list of `evidence_id` values. Do not summarize numbers that tools did not return.
10. If a collector fails, keep the failure reason. Do not replace missing metrics with a web search.
11. If a platform search finds no official URL, record `not_found` for that platform. Do not write `none` unless the search was done.
