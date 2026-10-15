"""候选池的自动规则部分（规则见 PREREG.md 第 2 节）。

1. EDGAR 按行业代码 SIC 1311（Crude Petroleum & Natural Gas）列出全部公司；
   综合巨头（SIC 2911）自然不在其中。
2. XBRL frames 取 CY2025 年营收（几个常用概念取最大值），保留营收 >= MIN_REVENUE 的公司。
3. 保留交过 LATEST_10Q 这一季 10-Q 的公司（仍在美国本土申报，且有测试集所需的申报）。
4. 附两列只作参考的信息：最近一份 10-Q 的原油套保 XBRL 事实数；储量表 XBRL 原油产量
   （按声明单位换算，不做量级修正）。2026-10-14 实测这一列覆盖差、单位常错，不用于排名。
输出 universe/candidates_<FREEZE>.csv。排名用的原油产量由人工从 10-K 读取，
另存 universe/production_manual_<FREEZE>.csv，再由 scripts/rank_universe.py 合并。

用法：python3 scripts/build_universe.py
"""
import csv
import json
import re
import sys
import urllib.error
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge.edgar import fetch, filings, instance_url  # noqa: E402
from cqlhedge.xbrl import hedge_facts, parse_instance  # noqa: E402

FREEZE = date(2026, 10, 14)
MIN_REVENUE = 1e9
LATEST_10Q = "2026-06-30"
OUT = Path(__file__).resolve().parents[1] / "universe" / f"candidates_{FREEZE}.csv"
REVENUE_CONCEPTS = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax",
                    "RevenueFromContractWithCustomerIncludingAssessedTax", "OilAndGasRevenue"]
OIL_MEMBER = re.compile(r"(Crude)?Oil(AndCondensate|Reserves|AndCondensateReserves)?Member$", re.I)
NOT_OIL = re.compile(r"NaturalGas|NGL|Liquids|Equivalent|OilAndGas|Ethane|Propane|Butane|Gasoline", re.I)
UNIT_BBL = {"bbl": 1, "mbbls": 1e3, "mbbl": 1e3, "mmbbls": 1e6, "mmbbl": 1e6}
BPD_RANGE = (1e3, 5e6)  # 单家公司原油日产量的合理区间


def sic_ciks(sic=1311):
    out, start = {}, 0
    while True:
        url = (f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&SIC={sic}"
               f"&owner=include&count=100&start={start}")
        h = fetch(url, max_age=86400).decode("latin1")
        rows = re.findall(r"CIK=(\d+)[^>]*>\d+</a></td>\s*<td[^>]*>(.*?)</td>", h, re.S)
        for cik, name in rows:
            out[int(cik)] = re.sub(r"<[^>]+>", "", name).strip()
        if len(rows) < 100:
            return out
        start += 100


def revenue_cy2025():
    best = {}
    for c in REVENUE_CONCEPTS:
        try:
            data = json.loads(fetch(f"https://data.sec.gov/api/xbrl/frames/us-gaap/{c}/USD/CY2025.json",
                                    max_age=86400))
        except urllib.error.HTTPError:
            continue
        for d in data["data"]:
            best[d["cik"]] = max(best.get(d["cik"], 0), d["val"])
    return best


def oil_production_bpd(facts):
    """按声明单位换算的原油日产量 (日产量, 原始值, 声明单位, 是否落在合理区间)；找不到返回 None。"""
    for f in facts:
        if not f.concept.endswith("ProvedDevelopedAndUndevelopedReservesProduction"):
            continue
        if f.period_start is None or not f.period_end.startswith("2025"):
            continue
        days = (date.fromisoformat(f.period_end) - date.fromisoformat(f.period_start)).days + 1
        if not 355 <= days <= 375 or len(f.dims) != 1:
            continue
        member = f.dims[0][1].split(":")[-1]
        if not OIL_MEMBER.search(member) or NOT_OIL.search(member) or f.value is None:
            continue
        declared = UNIT_BBL.get((f.unit or "").split(":")[-1].lower())
        if declared is None:
            continue
        bpd = f.value * declared / days
        return bpd, f.value, f.unit, BPD_RANGE[0] <= bpd <= BPD_RANGE[1]
    return None


def main():
    sic = sic_ciks()
    rev = revenue_cy2025()
    ranked = sorted((c for c in sic if rev.get(c, 0) >= MIN_REVENUE), key=lambda c: (-rev[c], c))
    print(f"SIC 1311 公司 {len(sic)} 家；有 CY2025 营收的 {sum(c in rev for c in sic)} 家；"
          f"营收 >= {MIN_REVENUE:.0e} 的 {len(ranked)} 家")
    assert ranked, "粗筛结果为空"

    rows = []
    for cik in ranked:
        fs = filings(cik)
        tenq = [f for f in fs if f["form"] == "10-Q"]
        active = any(f["period_end"] == LATEST_10Q for f in tenq)
        row = {"cik": cik, "company": fs[0]["company"] if fs else sic[cik],
               "revenue_cy2025": rev[cik], "active_10q": active, "xbrl_oil_bpd_ref": "",
               "xbrl_prod_raw": "", "xbrl_prod_unit": "", "xbrl_prod_plausible": "",
               "latest_10q_period": tenq[-1]["period_end"] if tenq else "", "tenk_url": "",
               "crude_hedge_facts_latest_10q": ""}
        tenk = [f for f in fs if f["form"] == "10-K" and f["period_end"].startswith("2025")]
        if active and tenk:
            prod = oil_production_bpd(parse_instance(fetch(instance_url(tenk[-1]))))
            if prod:
                row.update(xbrl_oil_bpd_ref=round(prod[0]), xbrl_prod_raw=prod[1],
                           xbrl_prod_unit=prod[2], xbrl_prod_plausible=prod[3])
            row["tenk_url"] = tenk[-1]["url"]
        if active:
            hf = hedge_facts(parse_instance(fetch(instance_url(tenq[-1]))))
            row["crude_hedge_facts_latest_10q"] = sum(
                1 for f in hf if f.unit and "bbl" in f.unit.lower()
                and not any(NOT_OIL.search(m) for _, m in f.dims))
        rows.append(row)
        print(f"  {row['company'][:34]:34} 有{LATEST_10Q} 10-Q={active!s:5} "
              f"原油套保事实={row['crude_hedge_facts_latest_10q']}")

    rows = [r for r in rows if r["active_10q"]]
    assert rows, "活跃公司为空"
    rows.sort(key=lambda r: (-r["revenue_cy2025"], r["cik"]))
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"写出 {OUT}")


if __name__ == "__main__":
    main()
