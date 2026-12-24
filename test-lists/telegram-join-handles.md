# Test list: Telegram join prompt uses handles, not app links

- Feature: Step 1 asks the human to join named Telegram channels. Agents do not open Telegram app links, and collection uses the research-account session.
- Sources: user request 2026-12-24 after a `tg://resolve?domain=duelcasinorus` dialog; AGENTS.md; collect-competitor skills; collectors/telegram.py; `.env.example`
- Platform: cli
- Status: approved
- Approved by: user, 2026-12-24, via "Fix the issue" after the Telegram open dialog

## Rules

- R37: Agents must not open `t.me`, `telegram.me`, or `tg://` links in the browser. Those pages can launch the Telegram app.
- R38: The human join prompt names Telegram channels and groups as handles such as `@duelcasinorus`. It does not show a Telegram URL.
- R39: After the human confirms the join, Telegram collection uses the research-account session from `ACC*_API_ID`, `ACC*_API_HASH`, `ACC*_PHONE`, and `scripts/telegram_login.py`.
- R40: Live user-level research skills match the repo skills for the handle-only join rule.

## Cases

| ID | Rule | Given | When | Then | Technique | Level | Priority | Status |
|----|------|-------|------|------|-----------|-------|----------|--------|
| T102 | R37 | AGENTS.md, research-lead rule, research-lead skill, and collect-competitor skills | read the Telegram discovery rule | each file forbids opening `t.me` or `tg://` in the browser | guard | unit | high | green |
| T103 | R38 | the same research docs | read the Step 1 join prompt rule | each file says the join prompt uses handles such as `@channel` and does not show a Telegram URL | guard | unit | high | green |
| T104 | R39 | README, AGENTS.md, and collect-competitor skills | read the Telegram collection rule | each file says collection uses the research-account API id, hash, phone, and local session after the join | guard | unit | high | green |
| T105 | R40 | user-level Cursor skills and repo skills | compare research skill files | user-level copies match the repo copies | guard | unit | high | green |

## Open questions

- Q1: Should the registry still store Telegram handles internally? Answer: Yes. Collectors need the handle. Only the human join prompt hides the URL.

## Out of scope

- Joining a Telegram channel from code.
- Changing Telethon collector behavior.
- Writing the Duel report in this change.

## Discovered while coding

- none
