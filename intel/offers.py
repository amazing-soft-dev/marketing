"""Extract visible offers from stored text. No inferred terms."""

from __future__ import annotations

import re
from typing import Any

from intel.evidence import load_evidence, save_evidence
from intel.schema import envelope, missing_field, utc_now

PROMO_CODE_RE = re.compile(r"\b(?:code|promo|bonus code)[:\s]+([A-Z0-9_-]{3,20})\b", re.I)
URL_RE = re.compile(r"https?://[^\s)>\]]+")
BONUS_RE = re.compile(
    r"(\d{1,3}\s?%|\$\s?\d+|\d+\s?(?:free spins|fs)|welcome bonus|cashback|rakeback)",
    re.I,
)
PAYMENT_RE = re.compile(r"\b(visa|mastercard|btc|bitcoin|eth|usdt|crypto|card)\b", re.I)


def extract_from_text(text: str) -> dict[str, Any]:
    codes = sorted({match.group(1).upper() for match in PROMO_CODE_RE.finditer(text or "")})
    urls = sorted(set(URL_RE.findall(text or "")))
    bonuses = sorted({match.group(0) for match in BONUS_RE.finditer(text or "")})
    payments = sorted({match.group(0).lower() for match in PAYMENT_RE.finditer(text or "")})
    return {
        "promo_codes": codes,
        "urls": urls,
        "bonus_mentions": bonuses,
        "payment_mentions": payments,
        "wagering": None,
        "wagering_status": "not_stated" if "wager" not in (text or "").lower() else "mentioned_unparsed",
    }


def extract_offers(evidence_id: str) -> dict[str, Any]:
    record = load_evidence(evidence_id)
    if record is None:
        return envelope(
            ok=False,
            found=False,
            evidence_id=evidence_id,
            missing=[missing_field("evidence", "not_found")],
            error="evidence_not_found",
        )

    texts: list[str] = []
    data = record.get("data") or record
    if isinstance(data.get("text"), str):
        texts.append(data["text"])
    if isinstance(data.get("posts"), list):
        for post in data["posts"]:
            if isinstance(post, dict) and isinstance(post.get("text"), str):
                texts.append(post["text"])
    combined = "\n".join(texts)
    extracted = extract_from_text(combined)
    offer_id = f"offers_{evidence_id}"
    payload = {
        "kind": "offers",
        "source_evidence_id": evidence_id,
        "collected_at": utc_now(),
        "data": extracted,
        "missing": [
            missing_field("wagering", extracted["wagering_status"]),
            missing_field("revenue", "not_public"),
            missing_field("ftd", "not_public"),
        ],
    }
    save_evidence(offer_id, payload)
    return envelope(
        ok=True,
        found=True,
        evidence_id=offer_id,
        data=extracted,
        missing=payload["missing"],
    )
