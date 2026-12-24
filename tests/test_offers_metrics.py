from intel.metrics import compute_from_posts, growth_from_snapshots
from intel.offers import extract_from_text
from intel.tools import call_tool
from tests.conftest import assert_envelope


FIXTURE = {
    "kind": "telegram",
    "source_url": "https://t.me/samplechannel",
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
            },
            {
                "id": 2,
                "text": "Night session highlights",
                "views": 1500,
                "forwards": 12,
                "reactions_total": 30,
                "replies": 4,
                "promo_codes": [],
                "content_type": "gameplay",
            },
        ],
        "audience_snapshots": [
            {"collected_at": "2026-12-16T00:00:00Z", "audience": 9800},
            {"collected_at": "2026-12-23T00:00:00Z", "audience": 10000},
        ],
    },
    "missing": [{"field": "revenue", "reason": "not_public"}],
}


def test_T4_extract_from_text_reads_code_bonus_and_payment():
    result = extract_from_text("Welcome bonus 100% code WELCOME100 pay with USDT")
    assert "WELCOME100" in result["promo_codes"]
    assert result["bonus_mentions"]
    assert "usdt" in result["payment_mentions"]
    assert result["wagering"] is None
    assert result["wagering_status"] == "not_stated"


def test_T5_extract_offers_from_stored_evidence(store):
    call_tool("save_evidence", {"evidence_id": "tg_samplechannel", "payload": FIXTURE})
    result = call_tool("extract_offers", {"evidence_id": "tg_samplechannel"})
    assert_envelope(result)
    assert result["ok"] is True
    assert result["evidence_id"] == "offers_tg_samplechannel"
    reasons = {(item["field"], item["reason"]) for item in result["missing"]}
    assert ("revenue", "not_public") in reasons
    assert any(item["field"] == "wagering" for item in result["missing"])


def test_T6_extract_offers_missing_evidence(store):
    result = call_tool("extract_offers", {"evidence_id": "missing_channel"})
    assert_envelope(result)
    assert result["ok"] is False
    assert result["error"] == "evidence_not_found"


def test_T7_empty_posts_have_null_avg_views():
    metrics = compute_from_posts([], 10000)
    assert metrics["post_count"] == 0
    assert metrics["avg_views"] is None


def test_T8_compute_from_posts_uses_views_and_reactions():
    posts = [
        {"views": 2000, "forwards": 40, "reactions_total": 80, "replies": 10, "content_type": "promo"},
        {"views": 1000, "forwards": 10, "reactions_total": 20, "replies": 5, "content_type": "gameplay"},
    ]
    metrics = compute_from_posts(posts, 10000)
    assert metrics["avg_views"] == 1500
    assert metrics["view_rate"] == 0.15


def test_T9_audience_zero_does_not_divide():
    metrics = compute_from_posts([{"views": 100, "forwards": 1, "reactions_total": 1}], 0)
    assert metrics["view_rate"] is None


def test_T10_growth_requires_two_snapshots():
    assert growth_from_snapshots([{"audience": 100}], 7) is None


def test_T11_growth_7d_from_two_snapshots():
    growth = growth_from_snapshots(
        [
            {"collected_at": "2026-12-16T00:00:00Z", "audience": 100},
            {"collected_at": "2026-12-23T00:00:00Z", "audience": 110},
        ],
        7,
    )
    assert growth == 0.1


def test_T12_growth_null_when_snapshots_are_one_day_apart():
    growth = growth_from_snapshots(
        [
            {"collected_at": "2026-12-22T00:00:00Z", "audience": 100},
            {"collected_at": "2026-12-23T00:00:00Z", "audience": 110},
        ],
        7,
    )
    assert growth is None


def test_T13_compute_channel_metrics_records_growth_and_unobservable_fields(store):
    call_tool("save_evidence", {"evidence_id": "tg_samplechannel", "payload": FIXTURE})
    result = call_tool("compute_channel_metrics", {"evidence_id": "tg_samplechannel"})
    assert_envelope(result)
    assert result["ok"] is True
    assert result["data"]["growth_7d"] is not None
    reasons = {(item["field"], item["reason"]) for item in result["missing"]}
    assert ("revenue", "not_public") in reasons
    assert ("ftd", "not_public") in reasons


def test_T14_compute_channel_metrics_missing_evidence(store):
    result = call_tool("compute_channel_metrics", {"evidence_id": "missing_channel"})
    assert_envelope(result)
    assert result["ok"] is False
    assert result["error"] == "evidence_not_found"


CADENCE_POSTS = [
    {
        "id": 1,
        "date": "2026-12-20T10:00:00Z",
        "media_type": "photo",
        "views": 10,
        "reactions_total": 2,
        "forwards": 1,
    },
    {
        "id": 2,
        "created_at": "2026-12-20T18:00:00Z",
        "media_type": "video",
        "views": 30,
        "likes": 5,
        "reactions_total": 5,
        "reposts": 4,
        "forwards": 0,
    },
    {
        "id": 3,
        "date": "2026-12-22T09:00:00Z",
        "media_type": "text",
        "views": 20,
        "reactions_total": 1,
        "forwards": 0,
    },
]


def test_T71_cadence_uses_stored_timestamps_only():
    from intel.metrics import cadence_from_posts

    cadence = cadence_from_posts(CADENCE_POSTS)
    assert cadence["posts_per_calendar_day"] == 1.0
    assert cadence["posts_per_posting_day"] == 1.5
    assert cadence["posting_days"] == 2
    assert cadence["first_post_at"].startswith("2026-12-20")
    assert cadence["last_post_at"].startswith("2026-12-22")


def test_T72_empty_posts_leave_cadence_null():
    from intel.metrics import cadence_from_posts

    cadence = cadence_from_posts([])
    assert cadence["posts_per_calendar_day"] is None
    assert cadence["posts_per_posting_day"] is None
    assert cadence["posting_days"] is None
    assert cadence["first_post_at"] is None
    assert cadence["last_post_at"] is None


def test_T73_media_counts_and_top_posts_from_stored_fields():
    from intel.metrics import media_type_counts, top_posts

    assert media_type_counts(CADENCE_POSTS) == {"photo": 1, "video": 1, "text": 1}
    assert top_posts(CADENCE_POSTS, "views")[0]["id"] == 2
    assert top_posts(CADENCE_POSTS, "reactions_total")[0]["id"] == 2
    assert top_posts(CADENCE_POSTS, "forwards")[0]["id"] == 1
    assert top_posts(CADENCE_POSTS, "likes")[0]["id"] == 2
    assert top_posts(CADENCE_POSTS, "reposts")[0]["id"] == 2


def test_T74_compute_channel_metrics_stores_cadence_and_top_posts(store):
    call_tool(
        "save_evidence",
        {
            "evidence_id": "tg_samplechannel",
            "payload": {
                "kind": "telegram",
                "data": {"channel": "samplechannel", "subscribers": 100, "posts": CADENCE_POSTS},
            },
        },
    )
    result = call_tool("compute_channel_metrics", {"evidence_id": "tg_samplechannel"})
    assert_envelope(result)
    assert result["ok"] is True
    assert result["data"]["posts_per_calendar_day"] == 1.0
    assert result["data"]["media_type_counts"]["video"] == 1
    assert result["data"]["top_by_views"][0]["id"] == 2
    assert result["data"]["top_by_likes"][0]["id"] == 2
    assert result["data"]["top_by_reposts"][0]["id"] == 2


def test_T40_website_metrics_keep_null_views_and_not_public_revenue(store):
    call_tool(
        "save_evidence",
        {
            "evidence_id": "web_example_com",
            "payload": {"kind": "website", "data": {"url": "https://example.com", "posts": [], "text": "Join now"}},
        },
    )
    result = call_tool("compute_channel_metrics", {"evidence_id": "web_example_com"})
    assert_envelope(result)
    assert result["ok"] is True
    assert result["data"]["avg_views"] is None
    reasons = {(item["field"], item["reason"]) for item in result["missing"]}
    assert ("revenue", "not_public") in reasons
