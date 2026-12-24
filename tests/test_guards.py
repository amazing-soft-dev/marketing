import ast
from pathlib import Path

import pytest

from intel.tools import TOOLS

ROOT = Path(__file__).resolve().parent.parent


def test_T47_readme_env_keys_exist_in_example():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    example = (ROOT / ".env.example").read_text(encoding="utf-8")
    for key in ("ACC1_SESSION_NAME", "YOUTUBE_API_KEY"):
        assert key in readme
        assert key in example


JOIN_MARKERS = (
    "JoinChannelRequest",
    "ImportChatInviteRequest",
    "join_channel",
    "import_invite",
)


def test_T80_collectors_and_skills_do_not_join_telegram():
    paths = [
        ROOT / "collectors" / "telegram.py",
        ROOT / "AGENTS.md",
        ROOT / ".cursor" / "skills" / "research-lead" / "SKILL.md",
        ROOT / ".cursor" / "skills" / "collect-competitor" / "SKILL.md",
        ROOT / "skills" / "collect-competitor.md",
    ]
    bot_collector = ROOT / "collectors" / "telegram_bot.py"
    if bot_collector.exists():
        paths.append(bot_collector)
    for path in paths:
        text = path.read_text(encoding="utf-8")
        for marker in JOIN_MARKERS:
            assert marker not in text, f"{path} contains {marker}"
    telegram = (ROOT / "collectors" / "telegram.py").read_text(encoding="utf-8")
    assert "private_or_not_member" in telegram
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    assert "do not join" in agents.lower() or "must not join" in agents.lower()


def test_T81_step1_docs_wait_for_human_telegram_join():
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    skill = (ROOT / ".cursor" / "skills" / "research-lead" / "SKILL.md").read_text(encoding="utf-8")
    for text in (agents, skill):
        lowered = text.lower()
        assert "step 1" in lowered
        assert "step 2" in lowered
        assert "join" in lowered
        assert "wait" in lowered


def test_T82_docs_use_x_browse_and_save_without_collector():
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    collect = (ROOT / ".cursor" / "skills" / "collect-competitor" / "SKILL.md").read_text(encoding="utf-8")
    assert "collect_x_account" not in agents
    assert "collect_x_account" not in collect
    assert "save_evidence" in collect
    assert "collect_telegram_bot" in agents


def test_T87_docs_require_saved_web_research_for_result():
    paths = [
        ROOT / "AGENTS.md",
        ROOT / ".cursor" / "skills" / "write-report" / "SKILL.md",
        ROOT / "skills" / "write-report.md",
    ]
    for path in paths:
        text = path.read_text(encoding="utf-8")
        lowered = text.lower()
        assert "online research" in lowered or "web search" in lowered
        assert "save_evidence" in text
        assert "evidence_id" in text
        assert "result" in lowered


def test_T88_user_level_cursor_skills_match_repo_research_skills():
    user_root = Path.home() / ".cursor" / "skills"
    pairs = [
        (ROOT / ".cursor" / "skills" / "research-lead" / "SKILL.md", user_root / "research-lead" / "SKILL.md"),
        (ROOT / ".cursor" / "skills" / "collect-competitor" / "SKILL.md", user_root / "collect-competitor" / "SKILL.md"),
        (ROOT / ".cursor" / "skills" / "analyze-channel" / "SKILL.md", user_root / "analyze-channel" / "SKILL.md"),
        (ROOT / ".cursor" / "skills" / "write-report" / "SKILL.md", user_root / "write-report" / "SKILL.md"),
        (ROOT / "skills" / "collect-competitor.md", user_root / "research-lead" / "collect-competitor.md"),
        (ROOT / "skills" / "analyze-channel.md", user_root / "research-lead" / "analyze-channel.md"),
        (ROOT / "skills" / "write-report.md", user_root / "research-lead" / "write-report.md"),
    ]
    missing = [str(user_path) for _, user_path in pairs if not user_path.exists()]
    if missing:
        pytest.skip("user-level Cursor skills are not installed on this machine")
    for repo_path, user_path in pairs:
        user_text = user_path.read_text(encoding="utf-8")
        assert "collect_x_account" not in user_text
        if "write-report" in user_path.name:
            assert "online research" in user_text.lower()
            assert "save_evidence" in user_text
        if "collect-competitor" in user_path.name or user_path.name == "SKILL.md" and "research-lead" in str(user_path):
            assert "collect_telegram_bot" in user_text
        assert repo_path.read_text(encoding="utf-8") == user_text


def test_T89_mcp_tool_names_still_match_dispatch_table():
    source = (ROOT / "mcp" / "server.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    mcp_names = {
        node.name
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name != "_dump"
    }
    assert mcp_names == set(TOOLS)
    assert "collect_telegram_bot" in mcp_names
    assert "collect_x_account" not in mcp_names


def test_T90_repo_does_not_register_a_second_competitor_intel_server():
    project_mcp = ROOT / ".cursor" / "mcp.json"
    assert not project_mcp.exists()


NO_SIGNIN_PATHS = (
    ROOT / "AGENTS.md",
    ROOT / ".cursor" / "rules" / "research-lead.mdc",
    ROOT / ".cursor" / "skills" / "research-lead" / "SKILL.md",
)


def test_T91_readme_points_only_to_the_global_mcp_and_rejects_signin():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert r"C:\Users\Pirate\.cursor\mcp.json" in readme
    assert "no account sign-in" in readme.lower() or "no sign-in" in readme.lower()
    assert "mcp_auth" in readme
    assert ".cursor/mcp.json" not in readme
    assert "${workspaceFolder}" not in readme


def test_T92_research_docs_forbid_mcp_auth_and_declined_login():
    for path in NO_SIGNIN_PATHS:
        text = path.read_text(encoding="utf-8")
        lowered = text.lower()
        assert "mcp_auth" in text, path
        assert "never call" in lowered or "do not call" in lowered, path
        assert "skip is not a declined login" in lowered, path


def test_T93_collect_competitor_skills_forbid_mcp_auth():
    paths = [
        ROOT / ".cursor" / "skills" / "collect-competitor" / "SKILL.md",
        ROOT / "skills" / "collect-competitor.md",
    ]
    for path in paths:
        text = path.read_text(encoding="utf-8")
        lowered = text.lower()
        assert "mcp_auth" in text, path
        assert "do not call" in lowered or "never call" in lowered, path
        assert "global" in lowered, path


def test_T94_user_level_cursor_skills_forbid_mcp_auth():
    user_root = Path.home() / ".cursor" / "skills"
    pairs = [
        (ROOT / ".cursor" / "skills" / "research-lead" / "SKILL.md", user_root / "research-lead" / "SKILL.md"),
        (ROOT / ".cursor" / "skills" / "collect-competitor" / "SKILL.md", user_root / "collect-competitor" / "SKILL.md"),
        (ROOT / "skills" / "collect-competitor.md", user_root / "research-lead" / "collect-competitor.md"),
    ]
    missing = [str(user_path) for _, user_path in pairs if not user_path.exists()]
    if missing:
        pytest.skip("user-level Cursor skills are not installed on this machine")
    for repo_path, user_path in pairs:
        user_text = user_path.read_text(encoding="utf-8")
        assert "mcp_auth" in user_text
        assert repo_path.read_text(encoding="utf-8") == user_text


def _assert_stdio_competitor_intel(config: dict) -> None:
    server = config["mcpServers"]["competitor-intel"]
    assert "command" in server
    assert "url" not in server
    assert "auth" not in server
    assert "oauth" not in server


def test_T95_global_user_mcp_registers_stdio_competitor_intel():
    user_mcp = Path.home() / ".cursor" / "mcp.json"
    if not user_mcp.exists():
        pytest.skip("global Cursor mcp.json is not installed on this machine")
    import json

    _assert_stdio_competitor_intel(json.loads(user_mcp.read_text(encoding="utf-8-sig")))


def test_T96_example_global_mcp_config_is_stdio_without_auth():
    import json

    example = ROOT / "mcp" / "cursor-global.example.json"
    _assert_stdio_competitor_intel(json.loads(example.read_text(encoding="utf-8")))


CLOUD_LOCAL_PATHS = (
    ROOT / "AGENTS.md",
    ROOT / ".cursor" / "rules" / "research-lead.mdc",
    ROOT / ".cursor" / "skills" / "research-lead" / "SKILL.md",
    ROOT / ".cursor" / "skills" / "collect-competitor" / "SKILL.md",
    ROOT / "skills" / "collect-competitor.md",
)


def test_T97_repo_still_has_no_project_mcp_json():
    assert not (ROOT / ".cursor" / "mcp.json").exists()


def test_T98_readme_separates_local_global_mcp_from_hosted_cloud():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    lowered = readme.lower()
    assert r"C:\Users\Pirate\.cursor\mcp.json" in readme
    assert "self-hosted" in lowered
    assert "hosted cloud agents do not read" in lowered
    assert "mcp/cursor-cloud.example.json" in readme
    assert ".cursor/mcp.json" not in readme


def test_T99_cloud_mcp_example_is_portable_stdio_without_auth():
    import json

    example = ROOT / "mcp" / "cursor-cloud.example.json"
    raw = example.read_text(encoding="utf-8")
    assert "C:\\" not in raw
    assert "E:\\" not in raw
    config = json.loads(raw)
    _assert_stdio_competitor_intel(config)
    server = config["mcpServers"]["competitor-intel"]
    assert server["command"] == "python3"
    assert "mcp/server.py" in server["args"]


def test_T100_research_docs_explain_hosted_cloud_mcp_and_forbid_signin():
    for path in CLOUD_LOCAL_PATHS:
        text = path.read_text(encoding="utf-8")
        lowered = text.lower()
        assert "hosted cloud agents do not read" in lowered, path
        assert "mcp_auth" in text, path
        assert "never call" in lowered or "do not call" in lowered, path
        assert "skip is not a declined login" in lowered, path


def test_T101_user_level_cursor_skills_match_cloud_local_mcp_rule():
    user_root = Path.home() / ".cursor" / "skills"
    pairs = [
        (ROOT / ".cursor" / "skills" / "research-lead" / "SKILL.md", user_root / "research-lead" / "SKILL.md"),
        (ROOT / ".cursor" / "skills" / "collect-competitor" / "SKILL.md", user_root / "collect-competitor" / "SKILL.md"),
        (ROOT / "skills" / "collect-competitor.md", user_root / "research-lead" / "collect-competitor.md"),
    ]
    missing = [str(user_path) for _, user_path in pairs if not user_path.exists()]
    if missing:
        pytest.skip("user-level Cursor skills are not installed on this machine")
    for repo_path, user_path in pairs:
        user_text = user_path.read_text(encoding="utf-8")
        assert "hosted cloud agents do not read" in user_text.lower()
        assert repo_path.read_text(encoding="utf-8") == user_text


TELEGRAM_JOIN_PATHS = (
    ROOT / "AGENTS.md",
    ROOT / ".cursor" / "rules" / "research-lead.mdc",
    ROOT / ".cursor" / "skills" / "research-lead" / "SKILL.md",
    ROOT / ".cursor" / "skills" / "collect-competitor" / "SKILL.md",
    ROOT / "skills" / "collect-competitor.md",
)


def test_T102_research_docs_forbid_opening_telegram_links_in_the_browser():
    for path in TELEGRAM_JOIN_PATHS:
        text = path.read_text(encoding="utf-8")
        lowered = text.lower()
        assert "do not open" in lowered, path
        assert "t.me" in lowered, path
        assert "tg://" in lowered, path
        assert "browser" in lowered, path


def test_T103_join_prompt_uses_telegram_handles_not_urls():
    for path in TELEGRAM_JOIN_PATHS:
        text = path.read_text(encoding="utf-8")
        lowered = text.lower()
        assert "join prompt" in lowered, path
        assert "@channel" in lowered or "@duelcasinorus" in lowered, path
        assert "telegram url" in lowered, path
        assert "handle" in lowered, path


def test_T104_telegram_collection_uses_research_account_credentials():
    paths = (
        ROOT / "README.md",
        ROOT / "AGENTS.md",
        ROOT / ".cursor" / "skills" / "collect-competitor" / "SKILL.md",
        ROOT / "skills" / "collect-competitor.md",
    )
    for path in paths:
        text = path.read_text(encoding="utf-8")
        lowered = text.lower()
        assert "api_id" in lowered or "api id" in lowered, path
        assert "api_hash" in lowered or "api hash" in lowered, path
        assert "phone" in lowered, path
        assert "session" in lowered, path
        assert "telegram_login.py" in text, path


def test_T105_user_level_cursor_skills_match_telegram_join_handle_rule():
    user_root = Path.home() / ".cursor" / "skills"
    pairs = [
        (ROOT / ".cursor" / "skills" / "research-lead" / "SKILL.md", user_root / "research-lead" / "SKILL.md"),
        (ROOT / ".cursor" / "skills" / "collect-competitor" / "SKILL.md", user_root / "collect-competitor" / "SKILL.md"),
        (ROOT / "skills" / "collect-competitor.md", user_root / "research-lead" / "collect-competitor.md"),
    ]
    missing = [str(user_path) for _, user_path in pairs if not user_path.exists()]
    if missing:
        pytest.skip("user-level Cursor skills are not installed on this machine")
    for repo_path, user_path in pairs:
        user_text = user_path.read_text(encoding="utf-8")
        assert "join prompt" in user_text.lower()
        assert repo_path.read_text(encoding="utf-8") == user_text


def test_T48_mcp_tool_names_match_dispatch_table():
    source = (ROOT / "mcp" / "server.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    mcp_names = {
        node.name
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name != "_dump"
    }
    assert mcp_names == set(TOOLS)
