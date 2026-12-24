"""Full collect-to-validate journey. Live collectors run when they can; otherwise fixtures."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from intel.config import telegram_accounts, youtube_api_key
from intel.evidence import save_evidence
from intel.schema import utc_now
from intel.tools import call_tool

ENVELOPE_KEYS = ("ok", "found", "data", "missing", "warnings")
CANNOT_RUN = {
    "credentials_missing",
    "telegram_session_not_authorized",
    "all_accounts_failed",
}


def assert_envelope(name: str, result: dict[str, Any], check_evidence: bool = True) -> None:
    if not isinstance(result, dict):
        raise AssertionError(f"{name}: result is not a dict")
    for key in ENVELOPE_KEYS:
        if key not in result:
            raise AssertionError(f"{name}: missing envelope key {key}")
    json.dumps(result)
    if check_evidence and result.get("ok") and result.get("found") and result.get("evidence_id"):
        loaded = call_tool("get_evidence", {"evidence_id": result["evidence_id"]})
        assert_envelope(f"get_evidence:{result['evidence_id']}", loaded, check_evidence=False)
        if not loaded.get("ok"):
            raise AssertionError(f"{name}: evidence_id {result['evidence_id']} was not loadable")


def cannot_run(result: dict[str, Any]) -> bool:
    error = str(result.get("error") or "")
    if error in CANNOT_RUN:
        return True
    reasons = {item.get("reason") for item in result.get("missing") or []}
    return "credentials_missing" in reasons or "request_failed" in reasons or "not_authorized" in reasons


def fixture_telegram() -> dict[str, Any]:
    evidence_id = "tg_samplechannel"
    save_evidence(
        evidence_id,
        {
            "kind": "telegram",
            "source_url": "https://t.me/samplechannel",
            "collected_at": utc_now(),
            "data": {
                "channel": "samplechannel",
                "subscribers": 10000,
                "posts": [
                    {
                        "id": 1,
                        "text": "Welcome bonus 100% code WELCOME100 https://example.com",
                        "views": 2000,
                        "forwards": 40,
                        "reactions_total": 80,
                        "replies": 10,
                        "promo_codes": ["WELCOME100"],
                        "content_type": "promo",
                    }
                ],
                "audience_snapshots": [
                    {"collected_at": "2026-12-16T00:00:00Z", "audience": 9800},
                    {"collected_at": "2026-12-23T00:00:00Z", "audience": 10000},
                ],
            },
            "missing": [{"field": "revenue", "reason": "not_public"}],
        },
    )
    return {
        "ok": True,
        "found": True,
        "source_url": "https://t.me/samplechannel",
        "collected_at": utc_now(),
        "evidence_id": evidence_id,
        "data": {"channel": "samplechannel", "subscribers": 10000, "posts_collected": 1},
        "missing": [{"field": "revenue", "reason": "not_public"}],
        "warnings": ["fixture_fallback"],
    }


def fixture_website() -> dict[str, Any]:
    evidence_id = "web_example_com"
    save_evidence(
        evidence_id,
        {
            "kind": "website",
            "source_url": "https://example.com",
            "collected_at": utc_now(),
            "data": {
                "url": "https://example.com",
                "title": "Example",
                "text": "Welcome bonus 100% code WELCOME100",
                "links": ["https://t.me/samplechannel"],
                "ctas": ["Join now"],
                "posts": [],
            },
            "missing": [{"field": "revenue", "reason": "not_public"}],
        },
    )
    return {
        "ok": True,
        "found": True,
        "source_url": "https://example.com",
        "collected_at": utc_now(),
        "evidence_id": evidence_id,
        "data": {"url": "https://example.com", "posts": []},
        "missing": [{"field": "revenue", "reason": "not_public"}],
        "warnings": ["fixture_fallback"],
    }


def fixture_kick() -> dict[str, Any]:
    evidence_id = "kick_samplechannel"
    save_evidence(
        evidence_id,
        {
            "kind": "kick",
            "source_url": "https://kick.com/samplechannel",
            "collected_at": utc_now(),
            "data": {"slug": "samplechannel", "followers": None, "live": False, "posts": []},
            "missing": [{"field": "post_history", "reason": "not_available"}],
        },
    )
    return {
        "ok": True,
        "found": True,
        "source_url": "https://kick.com/samplechannel",
        "collected_at": utc_now(),
        "evidence_id": evidence_id,
        "data": {"slug": "samplechannel", "followers": None, "live": False, "posts": []},
        "missing": [{"field": "post_history", "reason": "not_available"}],
        "warnings": ["fixture_fallback"],
    }


def fixture_x() -> dict[str, Any]:
    evidence_id = "x_samplechannel"
    save_evidence(
        evidence_id,
        {
            "kind": "x",
            "source_url": "https://x.com/samplechannel",
            "collected_at": utc_now(),
            "data": {
                "handle": "samplechannel",
                "followers": 100,
                "posts": [
                    {
                        "id": "1",
                        "text": "Welcome bonus 100% code WELCOME100",
                        "created_at": "2026-12-20T00:00:00Z",
                        "views": 50,
                        "likes": 2,
                    }
                ],
            },
            "missing": [{"field": "revenue", "reason": "not_public"}],
        },
    )
    return {
        "ok": True,
        "found": True,
        "source_url": "https://x.com/samplechannel",
        "collected_at": utc_now(),
        "evidence_id": evidence_id,
        "data": {"handle": "samplechannel", "followers": 100, "posts_collected": 1},
        "missing": [{"field": "revenue", "reason": "not_public"}],
        "warnings": ["fixture_fallback"],
    }


def fixture_youtube() -> dict[str, Any]:
    evidence_id = "yt_samplechannel"
    save_evidence(
        evidence_id,
        {
            "kind": "youtube",
            "collected_at": utc_now(),
            "data": {"title": "Sample", "subscribers": 10, "posts": []},
            "missing": [{"field": "revenue", "reason": "not_public"}],
        },
    )
    return {
        "ok": True,
        "found": True,
        "collected_at": utc_now(),
        "evidence_id": evidence_id,
        "data": {"title": "Sample", "subscribers": 10, "posts_collected": 0},
        "missing": [{"field": "revenue", "reason": "not_public"}],
        "warnings": ["fixture_fallback"],
    }


def collect_with_fallback(
    channel: str,
    live: Callable[[], dict[str, Any]],
    fixture: Callable[[], dict[str, Any]],
    can_attempt: bool,
) -> dict[str, Any]:
    if not can_attempt:
        result = fixture()
        assert_envelope(channel, result)
        return {"channel": channel, "mode": "fixture", "reason": "cannot_attempt", "result": summarize(result)}
    live_result = live()
    assert_envelope(channel, live_result)
    if live_result.get("ok") and live_result.get("found"):
        return {"channel": channel, "mode": "live", "reason": None, "result": summarize(live_result)}
    if cannot_run(live_result):
        fixture_result = fixture()
        assert_envelope(f"{channel}:fixture", fixture_result)
        return {
            "channel": channel,
            "mode": "fixture",
            "reason": live_result.get("error") or live_result.get("missing"),
            "live_failure": summarize(live_result),
            "result": summarize(fixture_result),
        }
    return {
        "channel": channel,
        "mode": "live_failure",
        "reason": live_result.get("error") or live_result.get("missing"),
        "result": summarize(live_result),
    }


def summarize(result: dict[str, Any]) -> dict[str, Any]:
    return {
        "ok": result.get("ok"),
        "found": result.get("found"),
        "evidence_id": result.get("evidence_id"),
        "error": result.get("error"),
        "missing": result.get("missing"),
        "warnings": result.get("warnings"),
    }


def main() -> None:
    listed = call_tool("registry_list_competitors")
    assert_envelope("registry_list_competitors", listed)
    competitors = [
        item
        for item in (listed.get("data") or {}).get("competitors") or []
        if item.get("id") != "sample_competitor"
    ]
    target = competitors[0] if competitors else {}
    website = target.get("website") or "https://yeet.com"
    telegram = (target.get("telegram") or ["yeetcasino"])[0]
    x_handle = (target.get("x") or ["yeet"])[0]
    kick = (target.get("kick") or ["yeetcasino"])[0]
    youtube_handles = target.get("youtube") or []
    instagram = (target.get("instagram") or ["yeetcasino"])[0]

    channels = [
        collect_with_fallback(
            "website",
            lambda: call_tool("collect_website", {"url": website}),
            fixture_website,
            True,
        ),
        collect_with_fallback(
            "kick",
            lambda: call_tool("collect_social_profile", {"platform": "kick", "handle": kick}),
            fixture_kick,
            True,
        ),
        collect_with_fallback(
            "telegram",
            lambda: call_tool("collect_telegram_channel", {"channel": telegram, "limit": 50}),
            fixture_telegram,
            bool(telegram_accounts()),
        ),
        {
            "channel": "x",
            "mode": "fixture",
            "reason": "X developer API collector removed; e2e uses saved fixture facts",
            "result": fixture_x(),
        },
    ]

    if youtube_handles:
        channels.append(
            collect_with_fallback(
                "youtube",
                lambda: call_tool("collect_social_profile", {"platform": "youtube", "handle": youtube_handles[0]}),
                fixture_youtube,
                bool(youtube_api_key()),
            )
        )
    else:
        channels.append(
            {
                "channel": "youtube",
                "mode": "not_found",
                "reason": "no official youtube handle in registry",
                "result": {"ok": True, "found": False, "evidence_id": None, "error": None, "missing": [], "warnings": []},
            }
        )

    instagram_result = call_tool("collect_social_profile", {"platform": "instagram", "handle": instagram})
    assert_envelope("instagram", instagram_result)
    channels.append({"channel": "instagram", "mode": "live", "reason": None, "result": summarize(instagram_result)})

    analyzed = []
    for item in channels:
        evidence_id = (item.get("result") or {}).get("evidence_id")
        if not evidence_id or not (item.get("result") or {}).get("ok") or not (item.get("result") or {}).get("found"):
            continue
        offers = call_tool("extract_offers", {"evidence_id": evidence_id})
        metrics = call_tool("compute_channel_metrics", {"evidence_id": evidence_id})
        assert_envelope(f"extract_offers:{evidence_id}", offers)
        assert_envelope(f"compute_channel_metrics:{evidence_id}", metrics)
        analyzed.append(
            {
                "evidence_id": evidence_id,
                "offers_ok": offers.get("ok"),
                "metrics_ok": metrics.get("ok"),
            }
        )

    compare = call_tool("compare_competitors")
    report = call_tool("build_competitor_report")
    assert_envelope("compare_competitors", compare)
    assert_envelope("build_competitor_report", report)
    report_path = (report.get("data") or {}).get("report_path")
    validation = call_tool("validate_report", {"report_path": report_path})
    assert_envelope("validate_report", validation)

    summary = {
        "registry_ok": listed.get("ok"),
        "target": target.get("id"),
        "channels": channels,
        "analyzed": analyzed,
        "report_ok": report.get("ok"),
        "report_path": report_path,
        "validation_ok": validation.get("ok"),
        "validation": validation.get("data"),
    }
    print(json.dumps(summary, indent=2, ensure_ascii=True))
    if not (listed.get("ok") and report.get("ok") and analyzed):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
