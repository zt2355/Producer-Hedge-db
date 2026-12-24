"""PREREG 附录 AC 第 5 条的汇总：每个报告期快照之后的套保总桶数，按结算所在的日历年拆开。

输入是 scripts/run_inventory_quarter.py 写出的 data/window_runs/<季度>/positions.csv 和 filings.csv。
计入的行与 scripts/build_database.py 相同：原油；掉期、两向/带权利金领口、三向领口、买入看跌、看跌价差；
单一绝对价格基准；status=open。

两种快照口径，都算（附录 AC 第 5 条）：
  end     不含期后事项的行，从报告期末次日起算
  latest  含期后事项的行，从 max(报告期末, table_as_of) 次日起算
两种对 offsetting 行的处理，都算：
  as_fixed  事先定的规则：只数 open 行，offsetting 行不管
  netted    DQ-23 提出的规则（看过第一阶段对照之后写的，采用与否由作者定）：同一份申报、同一类工具、
            同一基准、同一结算月份里，open 的日均量减去 offsetting 的日均量，不低于零

一个季度里同一主体有两份申报时（改财年的过渡期报告），用报告期末落在季末的那份；都不在季末用较晚的。
可选 --ciks 文件（每行一个 CIK）只汇总其中的主体，用来算“只含存续公司”的版本。

输出 data/window_runs/aggregate.csv（不入库）：一行 = 季度 × 快照口径 × 处理 × 结算年份。
用法：python3 scripts/window_aggregate.py [--ciks 文件]
"""
import calendar
import csv
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from build_database import CATEGORY, OUTRIGHT  # noqa: E402
from cqlhedge.config import DATA  # noqa: E402

RUNS = DATA / "window_runs"
VARIANTS = ("end", "latest")
TREATMENTS = ("as_fixed", "netted")


def quarter_end(label: str) -> date:
    """'2022Q2' -> 2022-06-30。"""
    y, q = int(label[:4]), int(label[5])
    return date(y, 3 * q, calendar.monthrange(y, 3 * q)[1])


def in_scope(p: dict) -> bool:
    return p["commodity"] == "crude_oil" and p["instrument"] in CATEGORY and p["index"] in OUTRIGHT


def months(start: str, end: str):
    y, m = map(int, start.split("-"))
    y1, m1 = map(int, end.split("-"))
    while (y, m) <= (y1, m1):
        yield y, m
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def days_after(y: int, m: int, origin: date) -> int:
    """这个月里晚于 origin 的天数。"""
    first, last = date(y, m, 1), date(y, m, calendar.monthrange(y, m)[1])
    return max(0, (last - max(first, origin + timedelta(days=1))).days + 1)


def origin(filing: dict, variant: str) -> date:
    pe = filing["period_end"]
    return date.fromisoformat(pe if variant == "end" else max(pe, filing.get("table_as_of") or pe))


def filing_barrels(filing: dict, positions: list[dict], variant: str, treatment: str) -> dict:
    """一份申报在一种口径下的 {结算年份: 桶数}。"""
    start = origin(filing, variant)
    monthly = defaultdict(lambda: [0.0, 0.0])           # (类别, 基准, 年, 月) -> [open 日均量, offsetting 日均量]
    for p in positions:
        if not in_scope(p) or p["status"] not in ("open", "offsetting"):
            continue
        if variant == "end" and str(p["subsequent_event"]) == "True":
            continue
        for y, m in months(p["settle_start"], p["settle_end"]):
            monthly[(CATEGORY[p["instrument"]], p["index"], y, m)][p["status"] == "offsetting"] += float(p["volume_bpd"])
    out = defaultdict(float)
    for (_, _, y, m), (opened, offset) in monthly.items():
        bpd = max(0.0, opened - offset) if treatment == "netted" else opened
        out[y] += bpd * days_after(y, m, start)
    return {y: v for y, v in out.items() if v}


def one_per_registrant(filings: list[dict], quarter: str) -> list[dict]:
    qe = quarter_end(quarter).isoformat()
    best = {}
    for f in filings:
        key = (f["period_end"] == qe, f["period_end"], f["accession"])
        if f["cik"] not in best or key > best[f["cik"]][0]:
            best[f["cik"]] = (key, f)
    return [f for _, f in best.values()]


def aggregate(quarter: str, filings: list[dict], positions: list[dict], keep: set | None = None) -> list[dict]:
    by_acc = defaultdict(list)
    for p in positions:
        by_acc[p["accession"]].append(p)
    fs = [f for f in one_per_registrant(filings, quarter) if keep is None or str(f["cik"]) in keep]
    rows = []
    for variant in VARIANTS:
        for treatment in TREATMENTS:
            total, hedgers = defaultdict(float), 0
            for f in fs:
                b = filing_barrels(f, by_acc[f["accession"]], variant, treatment)
                hedgers += bool(b)
                for y, v in b.items():
                    total[y] += v
            for y in sorted(total):
                rows.append({"quarter": quarter, "variant": variant, "treatment": treatment, "settlement_year": y,
                             "years_ahead": y - quarter_end(quarter).year, "barrels": round(total[y]),
                             "filings": len(fs), "filings_with_hedges": hedgers})
    return rows


def read(path: Path) -> list[dict]:
    with path.open() as fh:
        return list(csv.DictReader(fh))


def main():
    args = sys.argv[1:]
    keep = None
    if "--ciks" in args:
        keep = {line.split(",")[0].strip() for line in Path(args[args.index("--ciks") + 1]).read_text().splitlines()
                if line.split(",")[0].strip().isdigit()}
    out = []
    for run in sorted(d for d in RUNS.iterdir() if (d / "positions.csv").exists()):
        out += aggregate(run.name, read(run / "filings.csv"), read(run / "positions.csv"), keep)
    assert out, f"{RUNS} 下没有跑过的季度"
    path = RUNS / ("aggregate_subset.csv" if keep is not None else "aggregate.csv")
    with path.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    tot = defaultdict(float)
    for r in out:
        tot[(r["quarter"], r["variant"], r["treatment"])] += r["barrels"]
    for (q, v, t), b in sorted(tot.items()):
        split = "，".join(f"{r['settlement_year']} {r['barrels'] / 1e6:.1f}" for r in out
                         if (r["quarter"], r["variant"], r["treatment"]) == (q, v, t))
        print(f"{q} {v:6} {t:8} 合计 {b / 1e6:7.1f} 百万桶（{split}）")
    print(f"写出 {path}")


if __name__ == "__main__":
    main()
