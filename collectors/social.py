"""Dispatch public social profile collection."""

from __future__ import annotations

from collectors.kick import collect_kick
from collectors.youtube import collect_youtube
from intel.schema import envelope, missing_field


def collect_social_profile(platform: str, handle: str) -> dict:
    name = platform.strip().lower()
    if name == "youtube":
        return collect_youtube(handle)
    if name == "kick":
        return collect_kick(handle)
    if name in {"instagram", "tiktok"}:
        return envelope(
            ok=True,
            found=False,
            source_url=None,
            data={"platform": name, "handle": handle},
            missing=[missing_field("metrics", "not_available")],
            warnings=["official_competitor_api_restricted"],
        )
    return envelope(
        ok=False,
        found=False,
        missing=[missing_field("platform", "unsupported")],
        error="unsupported_platform",
    )
