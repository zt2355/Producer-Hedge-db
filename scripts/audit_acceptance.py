"""审计：接收时间口径。

对每家公司 2009 年以后（XBRL 时代）的全部 10-Q/10-K（含修订版）：
1. 从申报头部取美东接收时间，断言它与 SEC 申报日一致（pit.check_acceptance）；
2. 统计 submissions JSON 的 acceptanceDateTime 与真 UTC 的差，证明 JSON 的 "Z" 不可直接用。
用法：python3 scripts/audit_acceptance.py [CIK ...]
"""
import sys
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge.edgar import acceptance_et, filings  # noqa: E402
from cqlhedge.pit import check_acceptance  # noqa: E402

DEFAULT = [1090012, 1539838, 821189]


def main(ciks):
    offsets, n, failures = Counter(), 0, []
    for cik in ciks:
        for f in filings(cik):
            if f["period_end"] < "2009-01-01":
                continue
            acc_et = acceptance_et(f)
            try:
                check_acceptance(acc_et, date.fromisoformat(f["filing_date"]))
            except AssertionError as e:
                failures.append((f["company"], f["accession"], str(e)))
            raw = datetime.strptime(f["acceptance_json_raw"][:19], "%Y-%m-%dT%H:%M:%S")
            true_utc = acc_et.astimezone(timezone.utc).replace(tzinfo=None)
            offsets[(raw - true_utc).total_seconds() / 3600] += 1
            n += 1
    print(f"申报 {n} 份；申报日断言失败 {len(failures)} 份")
    for row in failures:
        print("  失败:", *row)
    print("JSON 时间减真 UTC（小时）分布:", dict(sorted(offsets.items())))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main([int(c) for c in sys.argv[1:]] or DEFAULT))
