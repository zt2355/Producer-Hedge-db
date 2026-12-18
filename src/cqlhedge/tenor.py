"""把一笔头寸的量按结算所在的日历年拆成总桶数（PREREG 附录 W）。

只算报告期末之后的部分：期末当天及以前的结算日不计，所以随着时间推进，当年的量会逐季减少。
"""
import calendar
from datetime import date, timedelta


def barrels_by_settlement_year(volume_bpd: float, settle_start: str, settle_end: str, period_end: str) -> dict:
    """返回 {日历年: 桶数}。settle_start、settle_end 为 YYYY-MM，period_end 为 YYYY-MM-DD。"""
    y0, m0 = map(int, settle_start.split("-"))
    y1, m1 = map(int, settle_end.split("-"))
    start = max(date(y0, m0, 1), date.fromisoformat(period_end) + timedelta(days=1))
    end = date(y1, m1, calendar.monthrange(y1, m1)[1])
    out = {}
    for year in range(start.year, end.year + 1):
        days = (min(end, date(year, 12, 31)) - max(start, date(year, 1, 1))).days + 1
        if days > 0:
            out[year] = volume_bpd * days
    return out
