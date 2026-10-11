from datetime import date, datetime

import pytest

from cqlhedge.pit import ET, as_of, check_acceptance, truncation_guard


def et(*args):
    return datetime(*args, tzinfo=ET)


def test_acceptance_before_cutoff_same_day():
    check_acceptance(et(2023, 8, 3, 16, 12, 4), date(2023, 8, 3))


def test_acceptance_after_cutoff_next_business_day():
    check_acceptance(et(2013, 8, 7, 19, 53, 22), date(2013, 8, 8))
    check_acceptance(et(2026, 10, 9, 18, 0), date(2026, 10, 13))  # 周五晚，周一哥伦布日后顺延


def test_acceptance_grace_window():
    # 实例：Diamondback 0001539838-18-000117，17:32 接收、申报日当天（提交在 17:30 前）
    check_acceptance(et(2018, 11, 7, 17, 32, 16), date(2018, 11, 7))
    check_acceptance(et(2018, 11, 7, 17, 32, 16), date(2018, 11, 8))
    with pytest.raises(AssertionError):
        check_acceptance(et(2018, 11, 7, 17, 45), date(2018, 11, 7))


def test_acceptance_misread_timezone_is_caught():
    # 把 JSON 的 "Z" 当真 UTC：16:12 ET 会被读成 20:12 ET，与当天申报日矛盾
    with pytest.raises(AssertionError):
        check_acceptance(et(2023, 8, 3, 20, 12, 4), date(2023, 8, 3))


def test_acceptance_requires_timezone():
    with pytest.raises(AssertionError):
        check_acceptance(datetime(2023, 8, 3, 16, 12), date(2023, 8, 3))


ROWS = [
    {"accession": "a", "accepted_et": et(2026, 5, 6, 16, 0)},
    {"accession": "b", "accepted_et": et(2026, 8, 5, 16, 5)},
]


def test_as_of_excludes_future_filings():
    assert [r["accession"] for r in as_of(ROWS, et(2026, 8, 5, 16, 4))] == ["a"]
    assert [r["accession"] for r in as_of(ROWS, et(2026, 8, 5, 16, 5))] == ["a", "b"]


def test_as_of_requires_timezone():
    with pytest.raises(AssertionError):
        as_of(ROWS, datetime(2026, 8, 5))


def test_truncation_guard_passes_for_pit_builder():
    truncation_guard(lambda rows, t: sorted(r["accession"] for r in as_of(rows, t)),
                     ROWS, et(2026, 6, 30))


def test_truncation_guard_catches_lookahead():
    def leaky(rows, t):  # 用了全部申报，不管时点
        return sorted(r["accession"] for r in rows)
    with pytest.raises(AssertionError):
        truncation_guard(leaky, ROWS, et(2026, 6, 30))
