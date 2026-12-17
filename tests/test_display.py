"""output/ 里的状态栏只用英文（PREREG 附录 V）。"""
import csv
import re
from datetime import date, datetime
from zoneinfo import ZoneInfo

import pytest

from cqlhedge.config import ROOT
from cqlhedge.display import en
from cqlhedge.pit import check_acceptance

CJK = re.compile(r"[　-〿一-鿿＀-￯]")
STATUS = ("problems", "acceptance_check", "xbrl")


def test_validation_messages_translate():
    out = en("第 13 行校验未过：卖出看跌价须低于买入看跌价；下限须低于上限")
    assert out == "row 13 failed validation: sold put price must be below bought put price; floor must be below ceiling"
    assert en("swap 缺 swap_price") == "swap is missing swap_price"
    assert en("") == ""


def test_acceptance_message_translates():
    late = datetime(2020, 7, 30, 18, 46, 27, tzinfo=ZoneInfo("America/New_York"))
    with pytest.raises(AssertionError) as e:
        check_acceptance(late, date(2020, 7, 30))
    assert en(str(e.value)).startswith("accepted 2020-07-30 18:46:27-04:00, after 17:30 ET")


def test_unknown_chinese_message_is_refused():
    with pytest.raises(AssertionError):
        en("没见过的提示")


def test_status_columns_of_released_files_are_english():
    files = sorted((ROOT / "output").glob("*filings*.csv"))
    assert len(files) >= 6
    for path in files:
        for row in csv.DictReader(path.open()):
            for col in STATUS:
                assert not CJK.search(row.get(col, "")), (path.name, col, row[col])
