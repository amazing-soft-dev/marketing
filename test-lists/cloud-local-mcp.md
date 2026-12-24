# Test list: Local global MCP versus hosted Cloud Agent MCP

- Feature: competitor-intel stays one local stdio server. Docs tell agents which Cursor surface can load it.
- Sources: user request 2026-12-24 that the project runs in the cloud while the C-drive MCP was checked locally; Cursor MCP docs; My Machines MCP docs; README.md; AGENTS.md
- Platform: cli
- Status: approved
- Approved by: user, 2026-12-24, via "then fix issues" after the cloud versus local MCP diagnosis

## Rules

- R31: This workspace still registers no project `.cursor/mcp.json`, so local Cursor does not load a second `competitor-intel`.
- R32: Local Cursor and self-hosted workers load `competitor-intel` from the machine global MCP file.
- R33: Hosted Cloud Agents do not read that home-folder MCP file. A C-drive MCP check does not prove a hosted cloud agent has the tools.
- R34: Hosted Cloud Agents that need this stdio server use a portable Cloud Agents MCP config with repo-relative paths and no Windows drive letters.
- R35: Research agents stop when tools are missing. They never call `mcp_auth`. Skip is not a declined login.
- R36: Live user-level research skills match the repo skills for the cloud versus local MCP rule.

## Cases

| ID | Rule | Given | When | Then | Technique | Level | Priority | Status |
|----|------|-------|------|------|-----------|-------|----------|--------|
| T97 | R31 | marketing repo | read `.cursor/mcp.json` | the file is still absent | example | unit | high | green |
| T98 | R32 R33 | README MCP section | read the MCP instructions | README says local and self-hosted workers load the global MCP file, and hosted Cloud Agents do not read that file | guard | unit | high | green |
| T99 | R34 | repo cloud MCP example | read `mcp/cursor-cloud.example.json` | the example is stdio, uses `python3` and `mcp/server.py`, and has no `C:\`, `E:\`, `url`, `auth`, or `oauth` | guard | unit | high | green |
| T100 | R33 R35 | AGENTS.md, research-lead rule, research-lead skill, and collect-competitor skills | read the missing-tools rule | each file says hosted Cloud Agents do not read the global MCP file, never call `mcp_auth`, and Skip is not a declined login | guard | unit | high | green |
| T101 | R36 | user-level Cursor skills and repo skills | compare research skill files | user-level copies match the repo copies | guard | unit | high | green |

## Open questions

- Q1: Should `.cursor/mcp.json` return for hosted cloud? Answer: No. Hosted Cloud Agents take MCP from the Cloud Agents MCP dropdown. A project copy on this machine reloads a second local server.

## Out of scope

- Adding the stdio server in the Cloud Agents web MCP dropdown from this agent.
- Changing Cursor Sign in dialog chrome.
- Writing the Duel report in this change.
- Restarting the live MCP process or the self-hosted worker.

## Discovered while coding

- none
