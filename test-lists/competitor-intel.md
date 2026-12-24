# Test list: competitor-intel pipeline

- Feature: A research agent registers official competitor URLs, collects public channel evidence through competitor-intel tools, computes metrics, and writes a cited sales-signal report.
- Sources: README.md, AGENTS.md, context/report-rules.md, .cursor/skills/collect-competitor/SKILL.md, .cursor/skills/analyze-channel/SKILL.md, .cursor/skills/write-report/SKILL.md, scripts/smoke_run.py
- Platform: cli
- Status: draft
- Approved by: pending user review of this list

## Rules

- R1: Collection and metrics go through competitor-intel tools. An unknown tool name returns `unknown_tool`.
- R2: Missing fields stay empty and carry a reason. Revenue and FTD are `not_public`. Estimates are forbidden.
- R3: A report fails validation when it contains an uncited number, an unknown evidence id, or a forbidden revenue/FTD claim.
- R4: A collector records the failure reason. It does not invent views, followers, growth, revenue, or FTD.
- R5: Telegram, X, and YouTube refuse collection when the matching credentials are missing.
- R6: Instagram and TikTok collection returns `found=false` and `metrics` reason `not_available`.
- R7: Growth is computed only from two audience snapshots at least 7 or 30 days apart.
- R8: Registry add requires `id` and `name`. The research sequence skips placeholder `sample_competitor`.
- R9: Evidence ids are sanitized to letters, digits, hyphen, and underscore. A missing id returns `evidence_not_found`.
- R10: Secrets from `.env` never appear in evidence files or tool responses.
- R11: Every tool result is a JSON envelope with `ok`, `found`, `data`, `missing`, and `warnings`.
- R12: Offer extraction reads promo codes, bonus mentions, and payment mentions from stored text. Unstated wagering stays `not_stated`.

## Cases

| ID | Rule | Given | When | Then | Technique | Level | Priority | Status |
|----|------|-------|------|------|-----------|-------|----------|--------|
| T1 | R1, R11 | dispatch table loaded | call_tool with name `not_a_tool` | result `ok` is false, `error` is `unknown_tool`, envelope keys present | error | unit | high | green |
| T2 | R1, R11 | empty isolated registry | call_tool `registry_list_competitors` | result `ok` is true and `data.competitors` is a list | zombies-zero | integration | high | green |
| T3 | R11 | isolated store | call each name in the MCP tool set with valid fixture args | each result JSON-loads and contains `ok`, `found`, `data`, `missing`, `warnings` | guard | contract | high | green |
| T4 | R12 | text `Welcome bonus 100% code WELCOME100 pay with USDT` | extract_from_text | promo_codes contains `WELCOME100`, bonus_mentions is non-empty, payment_mentions contains `usdt`, wagering is null, wagering_status is `not_stated` | example | unit | high | green |
| T5 | R12 | stored evidence with that promo text | extract_offers | result `ok` is true, evidence_id starts with `offers_`, missing includes wagering and revenue | zombies-one | integration | high | green |
| T6 | R12, R9 | no stored evidence for `missing_channel` | extract_offers | result `ok` is false, `error` is `evidence_not_found` | error | integration | high | green |
| T7 | R2 | post list is empty, audience 10000 | compute_from_posts | post_count is 0 and avg_views is null | zombies-zero | unit | high | green |
| T8 | R2 | two posts with views 2000 and 1000, audience 10000 | compute_from_posts | avg_views is 1500 and view_rate is 0.15 | example | unit | high | green |
| T9 | R2 | one post with views 100, audience 0 | compute_from_posts | view_rate is null | boundary | unit | high | green |
| T10 | R7 | one audience snapshot | growth_from_snapshots for 7 days | result is null | zombies-zero | unit | high | green |
| T11 | R7 | snapshots 7 days apart, audience 100 then 110 | growth_from_snapshots for 7 days | result is 0.1 | boundary | unit | high | green |
| T12 | R7 | snapshots 1 day apart | growth_from_snapshots for 7 days | result is null | boundary | unit | high | green |
| T13 | R2, R7 | stored telegram fixture with two posts and two snapshots 7 days apart | compute_channel_metrics | result `ok` is true, growth_7d is a number, missing includes revenue `not_public` and ftd `not_public` | zombies-one | integration | high | green |
| T14 | R9 | no stored evidence for `missing_channel` | compute_channel_metrics | result `ok` is false, `error` is `evidence_not_found` | error | integration | high | green |
| T15 | R3 | report line `Average views are 1850.` and no evidence citation | validate_report | result `ok` is false and a failure starts with `uncited_number:` | error | unit | high | green |
| T16 | R3 | report line `Average views are 1850. evidence_id=metrics_tg_samplechannel` and that evidence exists | validate_report | result `ok` is true | example | integration | high | green |
| T17 | R3 | report line `Their revenue is high.` | validate_report | result `ok` is false and a failure starts with `forbidden_claim:` | error | unit | high | green |
| T18 | R3 | report line `Reactions are strong, so ftd is high.` | validate_report | result `ok` is false and a failure starts with `forbidden_claim:` | error | unit | high | green |
| T19 | R3 | report cites `evidence_id=does_not_exist` | validate_report | result `ok` is false and a failure starts with `unknown_evidence:` | error | integration | high | green |
| T20 | R3 | report path does not exist | validate_report | result `ok` is false, `error` is `report_not_found` | error | unit | high | green |
| T21 | R4 | url `not-a-url` | collect_website | result `ok` is false, `error` is `invalid_url`, no evidence file written | error | unit | high | green |
| T22 | R4, R11 | mocked HTTP 200 HTML with title, Telegram link, Join CTA, and promo text | collect_website for `https://example.com` | result `ok` is true, `found` is true, evidence_id is `web_example_com`, stored links include the Telegram URL | example | integration | high | green |
| T23 | R4 | mocked HTTP 500 | collect_website for `https://example.com` | result `ok` is false, `error` is `http_error`, missing reason is `http_500` | error | integration | high | green |
| T24 | R5 | dispatch table loaded | inspect TOOLS | `collect_x_account` is absent | guard | unit | high | green |
| T25 | R5 | YouTube API key absent | collect_social_profile `youtube` `yeet` | result `ok` is false, `error` is `credentials_missing`, missing field is `YOUTUBE_API_KEY` | degraded | unit | high | green |
| T26 | R5 | telegram account list empty | collect_telegram_channel `yeetcasino` | result `ok` is false, `error` is `credentials_missing` | degraded | unit | high | green |
| T27 | R4 | collectors and MCP server | read files | `collectors/x.py` is absent and MCP source has no `collect_x_account` or `api.x.com` | guard | unit | high | green |
| T28 | R4, R11 | mocked Kick JSON with followers_count 1234 and no livestream | collect_social_profile `kick` `yeetcasino` | result `ok` is true, evidence_id is `kick_yeetcasino`, data.followers is 1234, data.live is false | example | integration | high | green |
| T29 | R4 | mocked Kick HTTP 404 | collect_social_profile `kick` `missingchannel` | result `ok` is true, `found` is false, missing reason is `not_found` | partition | integration | medium | green |
| T30 | R6 | platform Instagram, handle `yeetcasino` | collect_social_profile | result `ok` is true, `found` is false, missing metrics reason is `not_available`, warning `official_competitor_api_restricted` | partition | unit | high | green |
| T31 | R6 | platform TikTok, handle `yeetcasino` | collect_social_profile | result `ok` is true, `found` is false, missing metrics reason is `not_available` | partition | unit | high | green |
| T32 | R6 | platform `linkedin`, handle `yeet` | collect_social_profile | result `ok` is false, `error` is `unsupported_platform` | error | unit | medium | green |
| T33 | R8 | record with empty id and name `Yeet` | registry_add_competitor | result `ok` is false, `error` is `invalid_competitor` | error | integration | high | green |
| T34 | R8 | record id `yeet`, name `Yeet`, website `https://yeet.com` | registry_add_competitor | result `ok` is true and list contains id `yeet` | zombies-one | integration | high | green |
| T35 | R8 | registry contains `sample_competitor` and `yeet` | research sequence filter | collected targets exclude `sample_competitor` | partition | manual | medium | todo |
| T36 | R9 | evidence id `web/yeet.com` | save_evidence then get_evidence | stored file stem uses underscores, get returns the same payload | partition | integration | high | green |
| T37 | R9 | no file for `no_such_evidence` | get_evidence | result `ok` is false, `error` is `evidence_not_found` | error | integration | high | green |
| T38 | R10 | config, `.env.example`, and README | inspect files | `x_bearer_token` and `X_BEARER_TOKEN` are absent | security | unit | high | green |
| T39 | R10 | mocked YouTube collect with key `secret-yt-key` | collect_social_profile youtube then read evidence and result JSON | key string is absent from both | security | integration | high | green |
| T40 | R2 | website snapshot stored | compute_channel_metrics on website evidence with no posts | avg_views is null, missing includes revenue `not_public` | zombies-zero | integration | medium | green |
| T41 | R3, R11 | isolated fixture telegram evidence, empty notes | extract_offers, compute_channel_metrics, build_competitor_report, validate_report | each step `ok` is true and validation failures list is empty | zombies-one | e2e | high | green |
| T42 | R4, R11 | live website `https://yeet.com` reachable | collect_website | envelope received; on success evidence_id is loadable; on failure `error` or missing reason is present | example | e2e | high | green |
| T43 | R4, R11 | live Kick `yeetcasino` reachable | collect_social_profile kick | envelope received; on success followers is a number or null with missing reason; on failure reason recorded | example | e2e | high | green |
| T44 | R5, R11 | Telegram credentials and session present | collect_telegram_channel `yeetcasino` | result JSON contains `ok`, `found`, `data`, `missing`, `warnings`; live `evidence_id` is loadable when `found` is true; fixture `tg_samplechannel` is used only after `credentials_missing` or session failure | degraded | e2e | high | green |
| T45 | R5, R11 | official X handle registered | agent browse-and-save | X facts are saved with `save_evidence`; no X API collector is called | degraded | e2e | high | todo |
| T46 | R5, R11 | YouTube API key present | collect_social_profile youtube for a registered handle, or skip live when registry youtube list is empty | envelope received; `not_found` recorded when no official handle exists | degraded | e2e | medium | green |
| T47 | R10 | README names `ACC1_SESSION_NAME`, `YOUTUBE_API_KEY` | read `.env.example` | each named key is present in `.env.example` | guard | unit | medium | green |
| T48 | R1 | MCP server tool functions | compare with `intel.tools.TOOLS` keys | the two name sets are equal | guard | contract | high | green |
| T49 | R3 | documented smoke fixture plus current registry notes containing dates and `http_402` | scripts/smoke_run.py | offers_ok, metrics_ok, report written; validation result recorded, including any `uncited_number` failure | regression | e2e | high | green |
| T50 | R2 | phone `+1 628 800 7728` | normalize_phone | result is `+16288007728` | example | unit | medium | green |
| T71 | R2 | three stored posts on 2026-12-20 and 2026-12-22 | cadence_from_posts | posts_per_calendar_day is 1.0, posting_days is 2, posts_per_posting_day is 1.5 | example | unit | high | green |
| T72 | R2 | empty post list | cadence_from_posts | cadence fields are null | zombies-zero | unit | high | green |
| T73 | R2 | stored posts with photo, video, text and mixed counts | media_type_counts and top_posts | media counts and top ids match stored fields | example | unit | high | green |
| T74 | R2 | stored telegram posts with timestamps | compute_channel_metrics | stored metrics include cadence, media_type_counts, and top posts | zombies-one | integration | high | green |
| T75 | R3 | fixture journey report | build_competitor_report | report contains 15 section headings, Mini App, users_per_day, and Result, and still validates | example | e2e | high | green |
| T76 | R2 | stored `tgbot_samplebot` with null user counts | build_competitor_report | report cites `tgbot_samplebot`, prints users_per_day, and keeps not_public | example | integration | high | green |
| T77 | R2 | mocked bot page with no user count | collect_telegram_bot | monthly_users and users_per_day are null with reason not_public | zombies-zero | integration | high | green |
| T78 | R2 | mocked bot page with `12 345 monthly users` | collect_telegram_bot | monthly_users is 12345 and users_per_day is null | example | integration | high | green |
| T79 | R2 | mocked page with `10 000 subscribers` | collect_telegram_bot | monthly_users and users_per_day stay null | partition | integration | high | green |
| T80 | R4 | collectors and skills | read files | no JoinChannelRequest or invite import; AGENTS.md says the agent must not join | guard | unit | high | green |
| T81 | R1 | AGENTS.md and research-lead skill | read sequence | step 1 and step 2 are present and step 1 waits for the human join | guard | unit | high | green |
| T82 | R1 | AGENTS.md and collect-competitor skill | read allowed tools | collect_x_account is absent, save_evidence is used for X, collect_telegram_bot is named | guard | unit | high | green |

## Open questions

- Q1: When a live collector can run and returns a real API failure, should e2e keep that failure or replace it with mock data? Answer: Keep the live failure reason. Use mock or fixture data only when the key, session, or network cannot run.
- Q2: Should isolated pytest write into the real `evidence/` and `context/competitors.json` files? Answer: No. Point those paths at a temporary directory.

## Out of scope

- Writing or editing collector implementation.
- Campaign plans.
- Taking views, followers, growth, revenue, or FTD from web search snippets.
- Automating the agent's web-search URL discovery step (T35 stays manual).
- Changing production report text so the current Yeet notes pass validation. That failure is recorded, not patched, in this test pass.

## Discovered while coding

- None.
