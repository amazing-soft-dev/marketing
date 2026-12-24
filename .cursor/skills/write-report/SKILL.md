---
name: write-report
description: Builds, interprets, and validates the competitor sales-signal report from stored evidence. Use when Research-Lead or the user asks to write the competitor report or run /write-report.
---

# Write report

1. Call `compare_competitors`.
2. Call `build_competitor_report`.
3. Fill the 15 sections: Channel map, Website, Telegram including Mini App, X, Kick, YouTube, Instagram / TikTok, Discord and bots, Offers, Airdrop / points, Acquisition strategy, Cross-marketing, Cadence comparison, Gaps, Result.
4. Add interpretation sentences only. Every sentence with a number must cite an `evidence_id`. If a top post was classified from a thumbnail or video, cite the media `evidence_id` as well as the channel `evidence_id`. Result numbers cite saved `webres_*` evidence.
5. In the channel map, list discovered official URLs. If a platform was searched and no official URL was found, write `not_found`. If a collector failed, write the failure reason. Do not write `none` for a channel that was never searched or never collected.
6. In Telegram, include Mini App URL, public user counts, and missing reasons from stored `tgbot_` evidence. Keep users per day `not_public` unless a collected public page states it.
7. In X, use only agent-saved `x_<handle>` evidence.
8. Research the company online for Result. Save each web source with `save_evidence` as `webres_<slug>`. Write Result from that online research about marketing value. Include hooks, cited deposit or funding figures, and cautions about founders, funding, or influencers. Result is not a recap of script metrics and is not a campaign plan.
9. Call `validate_report`.
10. If validation fails, fix only the failing sentences and validate again.
11. Do not write a campaign plan in this skill.
