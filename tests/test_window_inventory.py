"""scripts/window_inventory.py 里不联网的部分：季度归属、窗口、重复主体、缺季度。"""
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import window_inventory as wi  # noqa: E402


def test_quarter_end_calendar_and_off_calendar():
    assert wi.quarter_end(date(2016, 3, 31)) == date(2016, 3, 31)
    assert wi.quarter_end(date(2015, 12, 31)) == date(2015, 12, 31)
    assert wi.quarter_end(date(2020, 2, 29)) == date(2020, 3, 31)       # 财季截在 2 月底：归到最近的季末
    assert wi.quarter_end(date(2019, 1, 2)) == date(2018, 12, 31)       # 52/53 周财年，跨年几天
    assert wi.quarter_label(date(2022, 6, 30)) == "2022Q2"


def test_misrecorded_period_goes_to_the_quarter_before_the_filing():
    # EDGAR 把报告期记成了申报日：年报 3 月 1 日交，属于上一年四季度
    assert wi.filing_quarter("2018-03-01", "2018-03-01") == (date(2017, 12, 31), "period_misrecorded")
    assert wi.filing_quarter("2017-08-03", "2017-08-03") == (date(2017, 6, 30), "period_misrecorded")
    assert wi.filing_quarter("", "2016-02-25") == (date(2015, 12, 31), "period_misrecorded")
    assert wi.filing_quarter("2016-03-31", "2016-05-05") == (date(2016, 3, 31), "")
    assert wi.filing_quarter("2020-02-29", "2020-04-10") == (date(2020, 3, 31), "off_calendar")
    assert wi.last_quarter_end_before(date(2016, 3, 31)) == date(2016, 3, 31)
    assert wi.last_quarter_end_before(date(2016, 3, 30)) == date(2015, 12, 31)


def test_superseded_registrant_is_duplicate_only_when_successor_files():
    sample = [{"cik": "1", "superseded_by": "2"}, {"cik": "2", "superseded_by": ""}]
    filings = [{"cik": 1, "quarter": "2020Q4", "role": "primary"}, {"cik": 1, "quarter": "2021Q1", "role": "primary"},
               {"cik": 2, "quarter": "2021Q1", "role": "primary"}]
    out = wi.assign_roles(filings, sample)
    assert [f["role"] for f in out] == ["primary", "duplicate", "primary"]


def test_gaps_lists_missing_quarters_between_first_and_last():
    filings = [{"cik": 7, "company": "X", "quarter": q} for q in ("2016Q3", "2016Q4", "2017Q2")]
    filings += [{"cik": 8, "company": "Y", "quarter": q} for q in ("2019Q4", "2020Q1")]
    assert wi.gaps(filings) == [(7, "X", ["2017Q1"])]
