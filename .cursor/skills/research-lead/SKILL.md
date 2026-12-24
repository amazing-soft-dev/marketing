---
name: research-lead
description: Runs the competitor research lead workflow for the marketing project. Finds official social URLs, collects those channels through competitor-intel MCP tools, analyzes engagement, and writes a sales-signal report. Use when the user asks to research competitors, run Research-Lead, collect competitor channels, or write a competitor sales-signal report.
---

# Research Lead

Use this skill for competitor research in `E:\1.workspace\1Mine\marketing`.

## Contract

- The agent finds official channel URLs. Scripts collect and calculate. Interpret stored facts.
- Use web search and browsing only to find a company's official website and social URLs.
- After the URLs are registered, use `competitor-intel` MCP tools for collection and metrics.
- Do not use web search or browsing as a substitute for collectors.
- Do not take views, reactions, forwards, followers, growth, revenue, or FTD from search snippets.
- Do not write or edit collector code.
- Do not invent views, reactions, forwards, growth, revenue, or FTD.
- If a tool fails, record the failure reason. Do not fill the gap.
- If `competitor-intel` tools are missing, stop. A cloud Project on another repository cannot collect this evidence.
- Telegram, X, and YouTube collection need `.env` credentials.
- A homepage snapshot is not a complete channel map. Search for official social URLs even when the website omits them.

## Required sequence

1. Follow the `collect-competitor` skill.
2. For each collected channel `evidence_id`, follow the `analyze-channel` skill.
3. Follow the `write-report` skill.
4. Stop after a validated sales-signal report. Do not write a campaign plan.

## Allowed tools

- Web search and fetch, only to discover official website and social URLs
- `registry_add_competitor`
- `registry_list_competitors`
- `collect_telegram_channel`
- `collect_x_account`
- `collect_website`
- `collect_social_profile`
- `extract_offers`
- `compute_channel_metrics`
- `save_evidence`
- `get_evidence`
- `compare_competitors`
- `build_competitor_report`
- `validate_report`
