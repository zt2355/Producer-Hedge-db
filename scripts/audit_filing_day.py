"""审计：某个申报日全市场 10-Q/10-K 的接收时间分布（查 DQ-16 这类"17:30 后接收、申报日却是当天"的情况）。

pit.check_acceptance 假定 17:30（美东）后接收的申报，申报日顺延到下一个工作日。某份申报不满足时，
有两种可能：我们读错了时区，或者那天 EDGAR 本身出了状况、SEC 保留了当天的申报日。
本脚本用全市场的数据区分这两种情况：取 EDGAR 每日索引里申报日为 D 的全部 10-Q/10-K，
逐份读申报头部的 ACCEPTANCE-DATETIME，统计
- 当天 17:30 后接收的份数（正常日子只有 17:30–17:33 之间的零星几份）；
- 按小时的接收份数（故障日会出现几个小时的空档，随后集中放行）；
- 申报日为下一个工作日的申报里最早的接收时间（即当天实际的截止时刻）。
不调用模型。输出 results/filing_day_audit.csv，并打印摘要。

用法：python3 scripts/audit_filing_day.py 20200730 20200729 20200731 20200806
"""
import csv
import re
import sys
import urllib.error
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge.config import ROOT  # noqa: E402
from cqlhedge.edgar import fetch  # noqa: E402

FORMS = ("10-Q", "10-K")
OUT = ROOT / "results" / "filing_day_audit.csv"
LINE = re.compile(r"^(\S+)\s{2,}(.+?)\s{2,}(\d+)\s+(\d{8})\s+(edgar/data/\S+)")
ACCEPT = re.compile(r"ACCEPTANCE-DATETIME(?:>|&gt;|:)\s*(\d{14})")


def day_filings(day: str) -> list[tuple[str, str, int, str]]:
    """EDGAR 每日索引里申报日为 day 的 10-Q/10-K：(表单, 公司, CIK, 申报号)。"""
    quarter = (int(day[4:6]) - 1) // 3 + 1
    idx = fetch(f"https://www.sec.gov/Archives/edgar/daily-index/{day[:4]}/QTR{quarter}/form.{day}.idx").decode("latin1")
    rows = []
    for line in idx.splitlines():
        m = LINE.match(line)
        if m and m.group(1) in FORMS and m.group(4) == day:   # 索引里偶有申报日是前一天的条目，不计
            rows.append((m.group(1), m.group(2), int(m.group(5).split("/")[2]), m.group(5).split("/")[-1].removesuffix(".txt")))
    assert rows, f"{day} 的索引里没有 10-Q/10-K"
    return rows


def accepted(cik: int, accession: str) -> str:
    base = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession.replace('-', '')}"
    for url in (f"{base}/{accession}-index-headers.html", f"{base}/{accession}.hdr.sgml"):
        try:
            m = ACCEPT.search(fetch(url).decode("latin1"))
        except urllib.error.HTTPError:
            continue
        if m:
            return m.group(1)
    raise AssertionError(f"{accession}: 头部没有 ACCEPTANCE-DATETIME")


def audit(day: str) -> dict:
    times = [accepted(cik, acc) for _, _, cik, acc in day_filings(day)]
    same = sorted(t[8:] for t in times if t[:8] == day)
    late = [t for t in same if t > "173000"]
    by_hour = Counter(t[:2] for t in same)
    return {
        "filing_date": f"{day[:4]}-{day[4:6]}-{day[6:]}",
        "n_10q_10k": len(times),
        "accepted_on_an_earlier_day": sum(t[:8] < day for t in times),
        "earliest_acceptance": (lambda t: f"{t[:4]}-{t[4:6]}-{t[6:8]} {t[8:10]}:{t[10:12]}:{t[12:]}")(min(times)),
        "accepted_same_day_after_1730": len(late),
        "latest_same_day_acceptance": f"{same[-1][:2]}:{same[-1][2:4]}:{same[-1][4:]}",
        "accepted_14h_to_16h": sum(by_hour[h] for h in ("14", "15", "16")),
        "accepted_17h": by_hour["17"],
        "accepted_18h_or_later": sum(n for h, n in by_hour.items() if h >= "18"),
    }


def main(days):
    rows = [audit(d) for d in days]
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r)
    print(f"写出 {OUT}")


if __name__ == "__main__":
    main(sys.argv[1:] or ["20200729", "20200730", "20200731", "20200806"])
