# Test list: Global competitor-intel MCP, no sign-in

- Feature: Cursor loads one global `competitor-intel` server. Research agents never ask the user to sign in to that local stdio server.
- Sources: user request 2026-12-24 to remove the sign-in option, keep one global MCP, and stop the repeated Duel block; README.md; AGENTS.md; `.cursor/mcp.json`; `C:\Users\Pirate\.cursor\mcp.json`
- Platform: cli
- Status: approved
- Approved by: user, 2026-12-24, via "Fix issues now" with global MCP and no sign-in

## Rules

- R25: The marketing repo does not register a second `competitor-intel` MCP server. The live server is the global user MCP.
- R26: `competitor-intel` is a local stdio server. It has no website sign-in, OAuth URL, or `mcp_auth` step.
- R27: If Cursor shows Sign in or Skip, that is a failed tool discovery fallback. Skip is not a declined login. Agents must not call `mcp_auth`.
- R28: Docs and research skills tell the agent to stop when tools are missing, and to ask for a global MCP reload instead of sign-in.
- R29: Live user-level research skills match the repo skills for the no-sign-in rule.
- R30: On this machine, the global user MCP config registers `competitor-intel` as a local stdio command.

## Cases

| ID | Rule | Given | When | Then | Technique | Level | Priority | Status |
|----|------|-------|------|------|-----------|-------|----------|--------|
| T90 | R25 | marketing repo | read `.cursor/mcp.json` | the file is absent, so Cursor cannot load a project `competitor-intel` beside the global one | example | unit | high | green |
| T91 | R26 | README MCP section | read the MCP instructions | README names `C:\Users\Pirate\.cursor\mcp.json` as the only live config, says there is no sign-in, and does not tell the user to approve a project server | guard | unit | high | green |
| T92 | R27 | AGENTS.md, research-lead rule, and research-lead skill | read the missing-tools rule | each file says never call `mcp_auth`, and that Skip is not a declined login | guard | unit | high | green |
| T93 | R28 | collect-competitor skill copies | read the missing-tools rule | each copy says stop, do not call `mcp_auth`, and ask to reload the global MCP | guard | unit | high | green |
| T94 | R29 | user-level Cursor skills and repo skills | compare research skill files | user-level copies contain the same `mcp_auth` ban | guard | unit | high | green |
| T95 | R30 | this machine's `~/.cursor/mcp.json` | read the global config | `competitor-intel` is a stdio command with no `url`, `auth`, or `oauth` | guard | unit | high | green |
| T96 | R26 | repo example global MCP config | read `mcp/cursor-global.example.json` | the example registers `competitor-intel` as stdio with no `url`, `auth`, or `oauth` | guard | unit | high | green |

## Open questions

- Q1: Should the project `.cursor/mcp.json` stay for hosted Cloud Agents? Answer: No. The user asked for one global MCP that can be used anywhere on this Cursor setup.

## Out of scope

- Changing Cursor's own Sign in dialog chrome. Agents can refuse `mcp_auth`; they cannot delete Cursor UI.
- Writing the Duel report in this change.
- Killing or restarting the live MCP process from the agent.

## Discovered while coding

- none
