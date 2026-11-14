"""候选池补漏审计（2026-11-13，结论见 PREREG.md 附录 D、数据问题日志 DQ-07）。

build_universe.py 的两处漏洞：
1. 营收只查四个 us-gaap 概念；总营收用公司自定义概念的公司（如 APA 的 apa:RevenuesAndOther）
   在 frames 里没有数值，被营收门槛静默筛掉。
2. 只列 SIC 1311；SIC 2911 里并不都是综合巨头或炼厂（ConocoPhillips 是独立生产商）。

本脚本不依赖营收概念，改用几乎人人都有的 us-gaap:Assets（CY2025Q4I）找出大公司：
- SIC 1311：资产 >= MIN_ASSETS 但不在候选池里的公司；
- SIC 2911：资产 >= MIN_ASSETS 或营收 >= MIN_REVENUE 的全部公司，供人工分类。
每家附：是否有 LATEST_10Q 的 10-Q、该 10-Q 的原油套保 XBRL 事实数（只计数，不看内容）、
营收（四个概念；缺失时从 FY2025 10-K 实例里取无维度、名称含 Revenue 的最大值，含自定义概念）。
输出 universe/audit_<AUDIT_DATE>.csv。

用法：python3 scripts/audit_universe.py
"""
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from build_universe import LATEST_10Q, MIN_REVENUE, NOT_OIL, revenue_cy2025, sic_ciks  # noqa: E402
from cqlhedge.edgar import fetch, filings, instance_url  # noqa: E402
from cqlhedge.xbrl import hedge_facts, parse_instance  # noqa: E402

AUDIT_DATE = "2026-11-13"
MIN_ASSETS = 2e9
U = Path(__file__).resolve().parents[1] / "universe"


def assets_cy2025():
    data = json.loads(fetch("https://data.sec.gov/api/xbrl/frames/us-gaap/Assets/USD/CY2025Q4I.json",
                            max_age=86400))
    return {d["cik"]: d["val"] for d in data["data"]}


def revenue_from_instance(tenk):
    """FY2025 10-K 实例里无维度、全年、名称含 Revenue 的最大值及其概念名（含公司自定义概念）。"""
    best = (None, "")
    for f in parse_instance(fetch(instance_url(tenk))):
        if (not f.dims and f.value and f.period_start == "2025-01-01" and f.period_end == "2025-12-31"
                and re.search("Revenue", f.concept) and f.value > (best[0] or 0)):
            best = (f.value, f.concept)
    return best


def main():
    pool = {int(r["cik"]) for r in csv.DictReader((U / "candidates_2026-10-14.csv").open())}
    rev, assets = revenue_cy2025(), assets_cy2025()
    assert len(assets) > 1000, "Assets frame 异常"
    rows = []
    for sic in (1311, 2911):
        for cik, name in sorted(sic_ciks(sic).items()):
            a, r = assets.get(cik, 0), rev.get(cik, 0)
            if cik in pool or not (a >= MIN_ASSETS or (sic == 2911 and r >= MIN_REVENUE)):
                continue
            fs = filings(cik)
            tenq = [f for f in fs if f["form"] == "10-Q" and f["period_end"] == LATEST_10Q]
            tenk = [f for f in fs if f["form"] == "10-K" and f["period_end"] == "2025-12-31"]
            rev_val, rev_concept = (r, "us-gaap (frames)") if r else (None, "")
            if not r and tenk:
                rev_val, rev_concept = revenue_from_instance(tenk[-1])
            n_hedge = ""
            if tenq:
                hf = hedge_facts(parse_instance(fetch(instance_url(tenq[0]))))
                n_hedge = sum(1 for f in hf if f.unit and "bbl" in f.unit.lower()
                              and not any(NOT_OIL.search(m) for _, m in f.dims))
            rows.append({"sic": sic, "cik": cik, "company": name.replace("&amp;", "&"),
                         "assets_cy2025q4": a, "revenue_cy2025": rev_val or "",
                         "revenue_concept": rev_concept, "has_latest_10q": bool(tenq),
                         "crude_hedge_facts_latest_10q": n_hedge,
                         "tenk_url": tenk[-1]["url"] if tenk else ""})
    assert rows, "审计结果为空"
    rows.sort(key=lambda x: (x["sic"], -x["assets_cy2025q4"], x["cik"]))
    out = U / f"audit_{AUDIT_DATE}.csv"
    with out.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for x in rows:
        rv = f"{x['revenue_cy2025'] / 1e9:6.1f}B" if x["revenue_cy2025"] else "    缺 "
        print(f"  SIC {x['sic']} {x['company'][:34]:34} 资产 {x['assets_cy2025q4'] / 1e9:6.1f}B 营收 {rv} "
              f"有{LATEST_10Q} 10-Q={x['has_latest_10q']!s:5} 原油套保事实={x['crude_hedge_facts_latest_10q']}")
    print(f"写出 {out}（{len(rows)} 行）")


if __name__ == "__main__":
    main()
