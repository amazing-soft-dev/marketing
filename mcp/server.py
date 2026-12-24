"""MCP server. Agents may only reach collectors through these tools."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from mcp.server.mcpserver import MCPServer

from intel.tools import call_tool

mcp = MCPServer("competitor-intel")


def _dump(result: dict) -> str:
    return json.dumps(result, ensure_ascii=True)


@mcp.tool()
def registry_list_competitors() -> str:
    """List registered competitors and partner candidates."""
    return _dump(call_tool("registry_list_competitors"))


@mcp.tool()
def registry_add_competitor(record: dict) -> str:
    """Add or replace a competitor or partner candidate in the registry."""
    return _dump(call_tool("registry_add_competitor", {"record": record}))


@mcp.tool()
def collect_telegram_channel(channel: str, limit: int = 200) -> str:
    """Collect public Telegram channel posts, views, forwards, and reactions."""
    return _dump(call_tool("collect_telegram_channel", {"channel": channel, "limit": limit}))


@mcp.tool()
def collect_telegram_bot(handle: str) -> str:
    """Collect a public Telegram bot or Mini App landing page and any visible user count."""
    return _dump(call_tool("collect_telegram_bot", {"handle": handle}))


@mcp.tool()
def collect_website(url: str) -> str:
    """Collect a public website snapshot, CTAs, and visible offers."""
    return _dump(call_tool("collect_website", {"url": url}))


@mcp.tool()
def collect_social_profile(platform: str, handle: str) -> str:
    """Collect a public YouTube, Kick, Instagram, or TikTok profile."""
    return _dump(call_tool("collect_social_profile", {"platform": platform, "handle": handle}))


@mcp.tool()
def collect_post_media(evidence_id: str, post_id: str, asset: str = "thumbnail") -> str:
    """Download a stored post thumbnail, or a video after the thumbnail exists."""
    return _dump(call_tool("collect_post_media", {"evidence_id": evidence_id, "post_id": post_id, "asset": asset}))


@mcp.tool()
def extract_offers(evidence_id: str) -> str:
    """Extract promo codes, bonus mentions, and payment mentions from stored evidence."""
    return _dump(call_tool("extract_offers", {"evidence_id": evidence_id}))


@mcp.tool()
def compute_channel_metrics(evidence_id: str) -> str:
    """Compute view rate, reaction rate, forward rate, and growth from stored posts."""
    return _dump(call_tool("compute_channel_metrics", {"evidence_id": evidence_id}))


@mcp.tool()
def save_evidence(evidence_id: str, payload: dict) -> str:
    """Save an evidence record. Used for agent classifications that cite a source evidence_id."""
    return _dump(call_tool("save_evidence", {"evidence_id": evidence_id, "payload": payload}))


@mcp.tool()
def get_evidence(evidence_id: str) -> str:
    """Load a stored evidence record by id."""
    return _dump(call_tool("get_evidence", {"evidence_id": evidence_id}))


@mcp.tool()
def compare_competitors() -> str:
    """Compare stored metrics for registered competitors."""
    return _dump(call_tool("compare_competitors"))


@mcp.tool()
def build_competitor_report() -> str:
    """Build a factual competitor sales-signal report draft."""
    return _dump(call_tool("build_competitor_report"))


@mcp.tool()
def validate_report(report_path: str) -> str:
    """Fail a report that contains uncited numbers or invented revenue claims."""
    return _dump(call_tool("validate_report", {"report_path": report_path}))


if __name__ == "__main__":
    print("competitor-intel MCP starting", file=sys.stderr, flush=True)
    mcp.run()
