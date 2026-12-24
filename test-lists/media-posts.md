# Test list: media post analysis

- Feature: Collectors store media metadata on public posts, `collect_post_media` saves thumbnails and selective videos as evidence, and the research agent classifies high-engagement image and video posts from that stored evidence.
- Sources: approved media post analysis plan, AGENTS.md, collectors/telegram.py, collectors/youtube.py, intel/snapshots.py, .cursor/skills/analyze-channel/SKILL.md
- Platform: cli
- Status: done
- Approved by: user, 2026-12-24, via approved media post analysis plan and implement instruction

## Rules

- R13: Channel collectors store `media_type` and post URL for every post. Missing media stays null with a reason.
- R14: `collect_post_media` is the only media download path. It writes evidence JSON plus a local file path.
- R15: Thumbnail is collected for a requested top media post. Video is collected only when `asset=video`.
- R16: If a platform cannot provide the asset, the tool records the reason and does not invent a file.
- R17: Secrets never appear in media evidence.
- R18: Agent docs and MCP dispatch include `collect_post_media`. Classification cites media `evidence_id` when a thumbnail or video was used.

## Cases

| ID | Rule | Given | When | Then | Technique | Level | Priority | Status |
|----|------|-------|------|------|-----------|-------|----------|--------|
| T51 | R13 | mocked Telegram channel with one text-only message id 1 | collect_telegram_channel `yeetcasino` | stored post `media_type` is `text`, `post_url` is `https://t.me/yeetcasino/1`, and no file exists under `evidence/media/` | zombies-zero | integration | high | green |
| T52 | R13 | mocked Telegram photo message id 2 with caption `bonus banner` | collect_telegram_channel `yeetcasino` | stored post `media_type` is `photo`, `text` is `bonus banner`, `post_url` is `https://t.me/yeetcasino/2` | zombies-one | integration | high | green |
| T53 | R13 | mocked Telegram video message id 3 with duration 12 seconds | collect_telegram_channel `yeetcasino` | stored post `media_type` is `video`, `duration_seconds` is 12, `post_url` is `https://t.me/yeetcasino/3` | partition | integration | high | green |
| T54 | R13 | agent-saved X photo post with preview URL `https://pbs.example/photo.jpg` | save_evidence `x_yeet` | stored post `media_type` is `photo` and `preview_url` is `https://pbs.example/photo.jpg` | partition | integration | high | green |
| T55 | R13 | agent-saved X video post with duration 15 seconds | save_evidence `x_yeet` | stored post `media_type` is `video` and `duration_seconds` is 15 | partition | integration | high | green |
| T56 | R13 | agent-saved X post with unknown media | save_evidence `x_yeet` | stored post `media_type` is `unknown` and `media_missing` reason is present | error | integration | high | green |
| T57 | R13 | mocked YouTube video `vid1` with title `Clip`, description `table gameplay`, thumbnail `https://i.ytimg.com/vi/vid1/hqdefault.jpg`, duration `PT12S` | collect_social_profile youtube `yeet` | stored post `text` is `Clip`, `description` is `table gameplay`, `preview_url` is the thumbnail, `duration_seconds` is 12, `post_url` is `https://www.youtube.com/watch?v=vid1` | example | integration | high | green |
| T58 | R13 | stored post id 1 with views 100, reaction window 1 already recorded, and no `media_type`; fresh post id 1 with `media_type=photo` | merge_posts at a time when no new reaction window is due | merged post keeps views 100 and gains `media_type=photo` | state-transition | unit | high | green |
| T59 | R14, R15 | stored Telegram photo evidence `tg_yeetcasino` post 2 and a mocked thumbnail download | collect_post_media evidence_id `tg_yeetcasino` post_id `2` asset `thumbnail` | result `ok` is true, evidence_id is `media_tg_yeetcasino_2`, stored payload has a local file path, and that file exists | zombies-one | integration | high | green |
| T60 | R15 | stored Telegram video evidence `tg_yeetcasino` post 3 with no thumbnail evidence | collect_post_media evidence_id `tg_yeetcasino` post_id `3` asset `video` | result `ok` is false, missing or error reason is `thumbnail_required`, and no video file is written | state-transition | integration | high | green |
| T61 | R15 | thumbnail evidence already stored for Telegram video post 3 and a mocked video download | collect_post_media evidence_id `tg_yeetcasino` post_id `3` asset `video` | result `ok` is true, stored payload has a local video path, and that file exists | state-transition | integration | high | green |
| T62 | R16 | stored YouTube evidence `yt_yeet` post `vid1` with thumbnail already collected | collect_post_media evidence_id `yt_yeet` post_id `vid1` asset `video` | result records reason `not_available_via_api` and no video file is written | degraded | integration | high | green |
| T63 | R14, R16 | no evidence id `missing_channel` | collect_post_media evidence_id `missing_channel` post_id `1` asset `thumbnail` | result `ok` is false and `error` is `evidence_not_found` | error | integration | high | green |
| T64 | R17 | X bearer token `secret-x-token` and stored X photo post | collect_post_media for that X post asset `thumbnail` | token string is absent from media evidence JSON, media file bytes, and tool result JSON | security | integration | high | green |
| T65 | R18 | dispatch table and MCP server source | compare tool names | `collect_post_media` is in `TOOLS` and MCP function names, and the T3 call map still equals `TOOLS` | guard | contract | high | green |
| T66 | R18 | AGENTS.md and analyze-channel skill files | read allowed tools and analyze sequence | both name `collect_post_media` and the thumbnail-then-video sequence | guard | unit | high | green |
| T67 | R14, R16 | stored Telegram evidence `tg_yeetcasino` with posts 1 and 2 only | collect_post_media evidence_id `tg_yeetcasino` post_id `99` asset `thumbnail` | result `ok` is false and missing reason is `not_found` | error | integration | high | green |
| T68 | R13 | agent-saved X text post id 14 | save_evidence `x_yeet` | stored post `media_type` is `text` | partition | integration | medium | green |
| T69 | R16 | stored X video post whose media object has no mp4 variant, thumbnail already collected | collect_post_media asset `video` | result records a missing reason and no video file is written | degraded | integration | high | green |
| T70 | R17 | YouTube API key `secret-yt-key` and stored YouTube post | collect_post_media for that YouTube post asset `thumbnail` | key string is absent from media evidence JSON and tool result JSON | security | integration | high | green |

## Open questions

- Q1: How far should media collection go? Answer: Store media metadata on every post, save thumbnails for top posts, and download the full video only when caption plus thumbnail cannot classify the post and the video is important to the sales signal.
- Q2: How should the research agent reach media? Answer: Keep `collect_*` for channel metrics, and add `collect_post_media` so thumbnails and videos are stored as evidence.

## Out of scope

- Instagram and TikTok media collection.
- Kick VODs.
- Downloading every channel video.
- Browser viewing or search snippets as a media substitute.
- Revenue or FTD inference from high likes on a video.
- Campaign plans.

## Discovered while coding

- None.
