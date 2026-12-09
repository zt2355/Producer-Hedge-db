"""按年份的公司名单草稿（不调用模型）：每个日历年里，SIC 1311 且当年营收不低于 10 亿美元的申报人。

只是草稿，给"往前回溯需要哪些公司"一个量级，不是定稿的名单：
- 营收来自 XBRL frames（四个常用概念取最大值），2009 年以前没有 XBRL，所以 2006–2008 年这里是空的；
- 营收用公司自定义概念的会漏（DQ-07 的 APA 就是这样），SIC 不是 1311 的独立生产商也会漏（如 ConocoPhillips）；
- 天然气为主的公司没有剔除；并购方是谁这里不记，只记每家公司在 EDGAR 上最早和最晚一份 10-Q/10-K 的报告期。
输出 universe/history_draft_<日期>.csv（年 × 公司）和 universe/history_draft_companies_<日期>.csv（公司 × 存续区间）。
用法：python3 scripts/history_universe_draft.py
"""
import csv
import json
import sys
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from build_universe import MIN_REVENUE, REVENUE_CONCEPTS, sic_ciks  # noqa: E402
from cqlhedge.config import ROOT  # noqa: E402
from cqlhedge.edgar import fetch, filings  # noqa: E402

DATE = "2026-12-08"
YEARS = range(2009, 2026)


def revenue(year):
    best = {}
    for c in REVENUE_CONCEPTS:
        try:
            data = json.loads(fetch(f"https://data.sec.gov/api/xbrl/frames/us-gaap/{c}/USD/CY{year}.json", max_age=30 * 86400))
        except urllib.error.HTTPError:
            continue
        for d in data["data"]:
            best[d["cik"]] = max(best.get(d["cik"], 0), d["val"])
    return best


def main():
    sic = sic_ciks(1311)
    split = json.loads((ROOT / "gold" / "split.json").read_text())
    current = {c["cik"] for c in split["dev"] + split["test"]}
    current |= {int(r["cik"]) for r in csv.DictReader((ROOT / "universe" / "production_manual_2026-10-14.csv").open())
                if r["operates_oil_production"] == "yes" and not r["consolidated_by"]}
    by_year, rows = {}, []
    for y in YEARS:
        rev = revenue(y)
        keep = sorted(((v, cik) for cik, v in rev.items() if cik in sic and v >= MIN_REVENUE), reverse=True)
        by_year[y] = [cik for _, cik in keep]
        rows += [{"year": y, "rank": i + 1, "cik": cik, "company": sic[cik], "revenue_usd_bn": round(v / 1e9, 2),
                  "in_current_29": cik in current} for i, (v, cik) in enumerate(keep)]
    assert rows
    span = {}
    for cik in sorted({r["cik"] for r in rows}):
        fs = filings(cik)
        span[cik] = (fs[0]["period_end"], fs[-1]["period_end"], len(fs)) if fs else ("", "", 0)
    companies = [{"cik": cik, "company": sic[cik], "in_current_29": cik in current,
                  "years_listed": sum(cik in v for v in by_year.values()),
                  "first_year_listed": min(y for y, v in by_year.items() if cik in v),
                  "last_year_listed": max(y for y, v in by_year.items() if cik in v),
                  "first_period_on_edgar": span[cik][0], "last_period_on_edgar": span[cik][1],
                  "n_10q_10k": span[cik][2]} for cik in span]
    companies.sort(key=lambda c: (-c["years_listed"], c["company"]))
    for name, data in ((f"history_draft_{DATE}.csv", rows), (f"history_draft_companies_{DATE}.csv", companies)):
        with (ROOT / "universe" / name).open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)
    print("年份  公司数  其中在现有 29 家里")
    for y in YEARS:
        print(f"{y}  {len(by_year[y]):>4}  {sum(c in current for c in by_year[y]):>4}")
    gone = [c for c in companies if not c["in_current_29"]]
    print(f"\n出现过的公司共 {len(companies)} 家；不在现有 29 家里的 {len(gone)} 家：")
    for c in gone:
        print(f"  {c['company'][:34]:34} 上榜 {c['first_year_listed']}–{c['last_year_listed']}（{c['years_listed']} 年） "
              f"EDGAR 最晚报告期 {c['last_period_on_edgar']}")
    n = sum(max(0, min(int(c["last_period_on_edgar"][:4] or 0), 2024) - max(int(c["first_period_on_edgar"][:4] or 9999), 2006) + 1)
            for c in companies)
    print(f"\n这 {len(companies)} 家在 2006–2024 年间存续的公司-年合计 {n}，每年 4 份申报约 {4 * n} 份")


if __name__ == "__main__":
    main()
