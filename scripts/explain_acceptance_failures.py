"""接收时间断言没过的年报：按预注册附录 Z 的规则逐份判定，判不了就停。不调用模型。

pit.check_acceptance 认为 17:30（美东）之后接收的申报，申报日应该顺延到下一个工作日。年报高峰日
EDGAR 处理得慢，会有一批申报在 17:30 之后才盖上接收时间、申报日却记当天。时点用的是接收时间，
申报日只拿来验时区，所以这类失败不影响面板；但要有一条写死的规则来区分它和真正的时区读错。

一份失败的申报算"已解释"，要同时满足三条：
1. 同一申报日另有至少 MIN_OTHERS 份 10-Q/10-K 也在当天 17:30 之后接收
   （scripts/audit_filing_day.py 的结果，results/filing_day_audit.csv）；
2. 当天还有比它更晚接收的申报；
3. 这家公司在池内的其他年报至少有一份，且全部通过断言（时区读错会让一家公司的申报一起偏）。
三条有一条不满足就是 unexplained，脚本以非零状态退出。

EDGAR 里根本没有接收时间的申报：按申报日 23:59:59（美东）算公开时间，标 date_only。只会偏晚。

输出 results/acceptance_failures.csv。
用法：python3 scripts/explain_acceptance_failures.py
"""
import csv
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge.config import ROOT  # noqa: E402

ET = ZoneInfo("America/New_York")
MIN_OTHERS = 10
SIZES = ROOT / "results" / "annual_report_sizes.csv"
AUDIT = ROOT / "results" / "filing_day_audit.csv"
OUT = ROOT / "results" / "acceptance_failures.csv"


def date_only_public_from(filing_date: str) -> str:
    """没有接收时间时的公开时间：申报日的最后一秒（美东）。"""
    return datetime.fromisoformat(f"{filing_date}T23:59:59").replace(tzinfo=ET).isoformat()


def verdict(accepted_et: str, day: dict | None, filer_others: int, filer_others_passing: int) -> tuple[str, str]:
    """(explained | unexplained, 原因)。day 是 filing_day_audit.csv 里这个申报日的一行，没审计过传 None。"""
    if day is None:
        return "unexplained", "filing day not audited"
    others = int(day["accepted_same_day_after_1730"]) - 1          # 那个计数包含这份申报自己
    if others < MIN_OTHERS:
        return "unexplained", f"only {others} other filings accepted after 17:30 with this filing date"
    if not accepted_et[11:19] < day["latest_same_day_acceptance"]:
        return "unexplained", "no filing with this date was accepted later"
    if filer_others == 0 or filer_others_passing < filer_others:
        return "unexplained", f"{filer_others_passing} of the filer's {filer_others} other reports pass"
    return "explained", (f"{others} other filings accepted after 17:30 with this filing date, the last at "
                         f"{day['latest_same_day_acceptance']}; the filer's {filer_others} other reports pass")


def main():
    sizes = list(csv.DictReader(SIZES.open()))
    days = {r["filing_date"]: r for r in csv.DictReader(AUDIT.open())}
    out = []
    for r in sizes:
        if r["acceptance_check"] == "pass":
            continue
        rest = [x for x in sizes if x["cik"] == r["cik"] and x["accession"] != r["accession"]]
        passing = sum(x["acceptance_check"] == "pass" for x in rest)
        row = {k: r[k] for k in ("year", "cik", "company", "form", "accession", "filing_date", "accepted_et")}
        if not r["accepted_et"]:
            row |= {"verdict": "no_acceptance_time", "reason": "EDGAR holds no acceptance time for this filing",
                    "timing": "date_only", "public_from_et": date_only_public_from(r["filing_date"])}
        else:
            v, why = verdict(r["accepted_et"], days.get(r["filing_date"]), len(rest), passing)
            row |= {"verdict": v, "reason": why, "timing": "acceptance_time", "public_from_et": r["accepted_et"]}
        out.append(row)
    with OUT.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    for row in out:
        print(f"{row['verdict']:19} {row['company'][:30]:30} FY{row['year']} {row['accession']}  {row['reason']}")
    bad = [row for row in out if row["verdict"] == "unexplained"]
    print(f"{len(sizes)} 份年报；断言没过 {len(out)} 份，其中已解释 {sum(r['verdict'] == 'explained' for r in out)}、"
          f"无接收时间 {sum(r['verdict'] == 'no_acceptance_time' for r in out)}、未解释 {len(bad)}")
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
