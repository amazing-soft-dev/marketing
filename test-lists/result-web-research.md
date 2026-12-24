# Test list: Result web research

- Feature: The research agent writes section 15 Result from saved online sources about how a company gets marketing value, while sections 1-14 stay collector-based.
- Sources: approved Result web research plan, AGENTS.md, context/report-rules.md, .cursor/skills/write-report/SKILL.md, intel/report.py, intel/validate.py
- Platform: cli
- Status: approved
- Approved by: user, 2026-12-24, via approved Result web research plan and implement instruction

## Rules

- R19: Section 15 Result is online research about marketing value. It is not a recap of script metrics.
- R20: A Result number is valid only when the line cites a stored evidence id, including a saved `webres_*` source.
- R21: An uncited Result number fails validation. A Result number that cites a missing evidence id fails validation.
- R22: Docs and skill copies require web search for Result, `save_evidence` for each source, and `evidence_id` citations.
- R23: Live Cursor user-level research skills match the repo skills for Result, X browse-and-save, and `collect_telegram_bot`.
- R24: MCP tool names still match `intel.tools.TOOLS`.

## Cases

| ID | Rule | Given | When | Then | Technique | Level | Priority | Status |
|----|------|-------|------|------|-----------|-------|----------|--------|
| T83 | R19 | fixture journey report | build_competitor_report | report contains `## 15. Result` and the Result placeholder names online research, marketing value, and saved web sources | example | e2e | high | green |
| T84 | R20 | saved evidence `webres_duel_btcgosu` with deposit figure 125 | validate_report on a Result line `It reached 125 in deposits. evidence_id=webres_duel_btcgosu` | result `ok` is true | example | integration | high | green |
| T85 | R21 | no citation on the Result line | validate_report on `It reached 125 in deposits.` | result `ok` is false and a failure starts with `uncited_number:` | error | unit | high | green |
| T86 | R21 | no stored `webres_missing_source` | validate_report on `It reached 125 in deposits. evidence_id=webres_missing_source` | result `ok` is false and a failure starts with `unknown_evidence:` | error | integration | high | green |
| T87 | R22 | AGENTS.md and both write-report skill copies | read Result instructions | each file names web search or online research, `save_evidence`, and `evidence_id` for Result | guard | unit | high | green |
| T88 | R23 | user-level Cursor skills and repo skills | compare research skill files | user-level skills contain `collect_telegram_bot`, omit `collect_x_account`, and name online research for Result | guard | unit | high | green |
| T89 | R24 | MCP server tool functions | compare with `intel.tools.TOOLS` keys | the two name sets are equal | guard | contract | high | green |

## Open questions

- Q1: Can Result use third-party deposit, funding, and marketing claims? Answer: Yes, when each claim cites saved web evidence.
- Q2: How are web facts stored? Answer: Save each source with `save_evidence`, then cite that `evidence_id`.

## Out of scope

- Replacing collector metrics in sections 1-14 with web research.
- Taking Telegram, X, Kick, or YouTube views or followers from search snippets.
- Auto-joining Telegram.
- Writing the Duel report in this change.

## Discovered while coding

- None.
