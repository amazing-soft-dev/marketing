import ast
from pathlib import Path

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


def test_T48_mcp_tool_names_match_dispatch_table():
    source = (ROOT / "mcp" / "server.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    mcp_names = {
        node.name
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name != "_dump"
    }
    assert mcp_names == set(TOOLS)
