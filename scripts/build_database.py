"""把开发集公司和测试集公司的窗口运行结果合并成数据库，并生成按季度的套保账簿汇总。

输入：output/positions_{dev,test}.csv、output/filings_{dev,test}.csv（scripts/run_window.py 写出）
输出：
  output/hedge_positions.csv    一行一笔披露的头寸（14 家公司、8 个季度），按公司、接收时间、申报内顺序排列
  output/filings.csv            一行一份申报：接收时间（美东）、行数、校验问题、对账结果
  output/hedge_book_next12m.csv 一行 = 公司 × 报告期末 × 工具类别：期末未平仓的"价格保护"头寸在其后 12 个月内的日均量
  output/hedge_book_by_settlement_year.csv 一行 = 公司 × 报告期末 × 结算年份：同一批头寸在期末之后的总桶数（附录 W）；没有量的组合不写行
"价格保护"头寸的口径（只用于汇总表和图，数据库本身不做筛选）：
  工具为 swap / two_way_collar / premium_collar / three_way_collar / purchased_put / put_spread，
  基准为单一价格（不含 WTI–Brent 价差和 NYMEX roll），status=open，非期后事项。
  不含 basis_swap、roll_swap（不是绝对价格保护）、sold_call / sold_put（多为分开披露的领口的另一条腿，计入会重复）、
  swaption_or_extendable（对手方的选择权，不是确定头寸）。
每家公司每个报告期只取原始申报（不含 /A）。用法：python3 scripts/build_database.py
"""
import calendar
import csv
import sys
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge.config import ROOT  # noqa: E402
from cqlhedge.tenor import barrels_by_settlement_year  # noqa: E402

OUT = ROOT / "output"
CATEGORY = {"swap": "Swaps", "two_way_collar": "Two-way collars", "premium_collar": "Two-way collars",
            "three_way_collar": "Three-way collars", "purchased_put": "Puts and put spreads",
            "put_spread": "Puts and put spreads"}
OUTRIGHT = {"WTI", "WTI_MIDLAND", "WTI_HOUSTON", "BRENT", "LLS", "WCS"}


def read(name):
    rows = []
    for which in ("dev", "test", "pool"):
        if which == "pool" and not (OUT / f"{name}_pool.csv").exists():
            continue
        for r in csv.DictReader((OUT / f"{name}_{which}.csv").open()):
            rows.append({**r, "gold_set": which})
    return rows


def write(name, rows):
    assert rows, f"{name} 行数为 0"
    with (OUT / name).open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{name}: {len(rows)} 行")


def month_span(start, end):
    y0, m0 = map(int, start.split("-"))
    y1, m1 = map(int, end.split("-"))
    return date(y0, m0, 1), date(y1, m1, calendar.monthrange(y1, m1)[1])


def next12(period_end):
    y, m = int(period_end[:4]), int(period_end[5:7])
    y0, m0 = (y, m + 1) if m < 12 else (y + 1, 1)
    y1, m1 = (y0 + 1, m0 - 1) if m0 > 1 else (y0, 12)
    return date(y0, m0, 1), date(y1, m1, calendar.monthrange(y1, m1)[1])


def main():
    filings = read("filings")
    positions = read("positions")
    order = {f["accession"]: (int(f["cik"]), f["accepted_et"]) for f in filings}
    positions = [p for _, p in sorted(enumerate(positions), key=lambda ip: (order[ip[1]["accession"]], ip[0]))]
    filings.sort(key=lambda f: order[f["accession"]])
    for f in filings:                                   # 时点断言：接收时间带时区，且不早于报告期末
        assert datetime.fromisoformat(f["accepted_et"]).tzinfo is not None
        assert f["accepted_et"][:10] > f["period_end"], f
    assert len({f["accession"] for f in filings}) == len(filings), "申报重复"
    write("hedge_positions.csv", positions)
    write("filings.csv", filings)

    original = {}                                       # (cik, 报告期末) → 最早接收的原始申报
    for f in filings:
        if not f["form"].endswith("/A"):
            original.setdefault((f["cik"], f["period_end"]), f)
    keep = {f["accession"] for f in original.values()}
    book, by_year = defaultdict(float), defaultdict(float)
    for p in positions:
        if (p["accession"] in keep and p["instrument"] in CATEGORY and p["index"] in OUTRIGHT
                and p["status"] == "open" and p["subsequent_event"] == "False"):
            for year, bbl in barrels_by_settlement_year(float(p["volume_bpd"]), p["settle_start"], p["settle_end"],
                                                        p["period_end"]).items():
                by_year[(p["cik"], p["period_end"], year)] += bbl
            w0, w1 = next12(p["period_end"])
            s0, s1 = month_span(p["settle_start"], p["settle_end"])
            days = (min(w1, s1) - max(w0, s0)).days + 1
            if days > 0:
                book[(p["cik"], p["period_end"], CATEGORY[p["instrument"]])] += (
                    float(p["volume_bpd"]) * days / ((w1 - w0).days + 1))
    name = {f["cik"]: f["company"] for f in filings}
    rows = [{"cik": cik, "company": name[cik], "period_end": pe, "category": cat,
             "hedged_bpd_next12m": round(book.get((cik, pe, cat), 0.0), 1)}
            for (cik, pe) in sorted(original, key=lambda k: (int(k[0]), k[1]))
            for cat in dict.fromkeys(CATEGORY.values())]
    write("hedge_book_next12m.csv", rows)
    write("hedge_book_by_settlement_year.csv",
          [{"cik": cik, "company": name[cik], "period_end": pe, "settlement_year": year,
            "years_ahead": year - int(pe[:4]), "hedged_bbl": round(bbl)}
           for (cik, pe, year), bbl in sorted(by_year.items(), key=lambda kv: (int(kv[0][0]), kv[0][1], kv[0][2]))])
    print(f"公司 {len(name)} 家，报告期 {len({pe for _, pe in original})} 个，原始申报 {len(original)} 份")


if __name__ == "__main__":
    main()
