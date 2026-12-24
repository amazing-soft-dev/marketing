from intel.metrics import compute_from_posts, growth_from_snapshots
from intel.offers import extract_from_text
from intel.validate import validate_report
from pathlib import Path


def test_extract_from_text_reads_code_and_bonus():
    result = extract_from_text("Welcome bonus 100% code WELCOME100 pay with USDT")
    assert "WELCOME100" in result["promo_codes"]
    assert result["bonus_mentions"]
    assert "usdt" in result["payment_mentions"]
    assert result["wagering"] is None
    assert result["wagering_status"] == "not_stated"


def test_cadence_from_posts_counts_calendar_and_posting_days():
    from intel.metrics import cadence_from_posts

    cadence = cadence_from_posts(
        [
            {"id": 1, "date": "2026-12-20T10:00:00Z"},
            {"id": 2, "date": "2026-12-22T09:00:00Z"},
        ]
    )
    assert cadence["posting_days"] == 2
    assert cadence["posts_per_calendar_day"] == 2 / 3
    assert cadence["posts_per_posting_day"] == 1.0


def test_compute_from_posts_uses_views_and_reactions():
    posts = [
        {"views": 2000, "forwards": 40, "reactions_total": 80, "replies": 10, "content_type": "promo"},
        {"views": 1000, "forwards": 10, "reactions_total": 20, "replies": 5, "content_type": "gameplay"},
    ]
    metrics = compute_from_posts(posts, 10000)
    assert metrics["post_count"] == 2
    assert metrics["avg_views"] == 1500
    assert metrics["view_rate"] == 0.15
    assert metrics["promo_reaction_rate"] is not None
    assert metrics["ordinary_reaction_rate"] is not None


def test_growth_requires_two_snapshots():
    assert growth_from_snapshots([{"audience": 100}], 7) is None
    growth = growth_from_snapshots(
        [
            {"collected_at": "2026-12-16T00:00:00Z", "audience": 100},
            {"collected_at": "2026-12-23T00:00:00Z", "audience": 110},
        ],
        7,
    )
    assert growth == 0.1
    assert (
        growth_from_snapshots(
            [
                {"collected_at": "2026-12-22T00:00:00Z", "audience": 100},
                {"collected_at": "2026-12-23T00:00:00Z", "audience": 110},
            ],
            7,
        )
        is None
    )


def test_merge_posts_keeps_stored_metrics_until_window_is_due():
    from intel.snapshots import merge_posts

    previous = [
        {
            "id": 1,
            "date": "2026-12-23T10:00:00Z",
            "views": 100,
            "reaction_snapshots": [{"window_hours": 1, "views": 100}],
        }
    ]
    fresh = [{"id": 1, "date": "2026-12-23T10:00:00Z", "views": 180}]
    merged = merge_posts(previous, fresh, "2026-12-23T12:00:00Z")
    assert merged[0]["views"] == 100
    refreshed = merge_posts(previous, fresh, "2026-12-24T11:00:00Z")
    assert refreshed[0]["views"] == 180


def test_validate_report_rejects_uncited_numbers(tmp_path: Path):
    report = tmp_path / "bad.md"
    report.write_text("# Report\n\nAverage views are 1850.\n", encoding="utf-8")
    result = validate_report(str(report))
    assert result["ok"] is False
    assert any(item.startswith("uncited_number:") for item in result["data"]["failures"])
