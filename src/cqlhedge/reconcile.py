"""XBRL 对账门禁（PREREG 第 5 节）：申报里每个原油套保事实，要么能归入抽取出的某一行，要么列为未归入并给出原因。

事实按维度组合分组，原油的判定与规则基准同一套（成员名、单位、价格量级）。每个事实落入四类之一：
  out_of_scope   非原油（天然气、NGL、利率等）
  prior_period   上下文早于报告期末（上期比较数）
  zero           数值为 0：表里不适用的一栏印的是"—"，申报人给它打了 0 值标签（开发集上见于 Diamondback）
  assigned       数值等于某一行的量或价格（允许千倍单位差；量同时比对日均和整期总量）
  unexplained    其余。门禁要求为零；不为零时逐条列出，不做事后解释。
"""
import re
from collections import defaultdict

from .rulebase import CRUDE, NOT_CRUDE, _loc
from .schema import PRICE_FIELDS, month_days
from .xbrl import hedge_facts


def row_numbers(positions) -> list[float]:
    out = []
    for p in positions:
        days = month_days(p.settle_start, p.settle_end)
        vals = [p.volume_as_printed, p.volume_bpd, p.volume_bpd * days, p.deferred_premium,
                *(getattr(p, f) for f in PRICE_FIELDS)]
        out += [abs(v) for v in vals if v is not None]
    return out


def _close(v: float, nums: list[float]) -> bool:
    return any(abs(v * k - c) <= 0.005 + 1e-4 * c for c in nums for k in (1, 1e3, 1e-3))


def reconcile(facts, positions, period_end: str) -> dict:
    groups = defaultdict(list)
    for f in hedge_facts(facts):
        if f.value is not None:
            groups[f.dims].append(f)
    nums = row_numbers(positions)
    res = {"out_of_scope": 0, "prior_period": 0, "zero": 0, "assigned": 0, "unexplained": []}
    for dims in sorted(groups):
        fs = groups[dims]
        text = "".join(_loc(m) for _, m in dims)
        units = " ".join(f.unit or "" for f in fs).lower()
        concepts = " ".join(_loc(f.concept) for f in fs)
        prices = [f.value for f in fs if re.search(r"Price", f.concept) and f.value]
        crude = CRUDE.search(text + concepts) or ("bbl" in units and max(prices, default=0) >= 20)
        for f in fs:
            if NOT_CRUDE.search(text) or "bbl" not in units or not crude:
                res["out_of_scope"] += 1
            elif f.period_end < period_end:
                res["prior_period"] += 1
            elif f.value == 0:
                res["zero"] += 1
            elif _close(abs(f.value), nums):
                res["assigned"] += 1
            else:
                res["unexplained"].append({"concept": _loc(f.concept), "value": f.value, "unit": f.unit,
                                           "period": [f.period_start, f.period_end], "members": text})
    return res
