"""按结算年份拆分总桶数（PREREG 附录 W）。"""
import csv
from collections import defaultdict

from cqlhedge.config import ROOT
from cqlhedge.tenor import barrels_by_settlement_year as split


def test_split_across_calendar_years():
    out = split(1000.0, "2025-07", "2026-06", "2025-06-30")
    assert out == {2025: 184 * 1000.0, 2026: 181 * 1000.0}


def test_days_up_to_period_end_do_not_count():
    assert split(1000.0, "2025-01", "2025-12", "2025-03-31") == {2025: 275 * 1000.0}
    assert split(1000.0, "2025-01", "2025-12", "2025-12-31") == {}


def test_leap_year():
    assert split(1.0, "2028-01", "2028-12", "2027-12-31") == {2028: 366.0}


def test_released_file_matches_the_figure_table():
    book = defaultdict(float)
    for r in csv.DictReader((ROOT / "output" / "hedge_book_by_settlement_year.csv").open()):
        assert int(r["years_ahead"]) == int(r["settlement_year"]) - int(r["period_end"][:4]) >= 0
        book[r["period_end"]] += float(r["hedged_bbl"])
    fig = {r["quarter_end"]: float(r["total_mmbbl"])
           for r in csv.DictReader((ROOT / "figures" / "hedge_book_by_settlement_year.csv").open())}
    assert set(fig) == set(book) and len(fig) == 8
    assert all(abs(fig[q] - book[q] / 1e6) < 0.06 for q in fig)
