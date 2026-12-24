---
name: write-report
description: Builds, interprets, and validates the competitor sales-signal report from stored evidence. Use when Research-Lead or the user asks to write the competitor report or run /write-report.
---

# Write report

1. Call `compare_competitors`.
2. Call `build_competitor_report`.
3. Add interpretation sentences only. Every sentence with a number must cite an `evidence_id`.
4. In the channel map, list discovered official URLs. If a platform was searched and no official URL was found, write `not_found`. If a collector failed, write the failure reason. Do not write `none` for a channel that was never searched or never collected.
5. Call `validate_report`.
6. If validation fails, fix only the failing sentences and validate again.
7. Do not write a campaign plan in this skill.
