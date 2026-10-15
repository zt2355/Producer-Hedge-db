"""合并自动规则与人工产量，排出试点名单（PREREG.md 第 2 节）。

输入：universe/candidates_<FREEZE>.csv（build_universe.py）
      universe/production_manual_<FREEZE>.csv（人工读取，带出处）
输出：universe/pilot_<FREEZE>.csv，前 PILOT_N 家，按 2025 年原油日产量降序。
"""
import csv
import sys
from pathlib import Path

FREEZE = "2026-10-14"
PILOT_N = 10
U = Path(__file__).resolve().parents[1] / "universe"


def main():
    auto = {r["cik"]: r for r in csv.DictReader((U / f"candidates_{FREEZE}.csv").open())}
    manual = {r["cik"]: r for r in csv.DictReader((U / f"production_manual_{FREEZE}.csv").open())}
    assert set(auto) == set(manual), f"人工表与自动表的公司不一致：{set(auto) ^ set(manual)}"

    kept, dropped = [], []
    for cik, m in manual.items():
        if m["operates_oil_production"].strip().lower() != "yes":
            dropped.append((m["company"], f"不经营油气资产：{m['exclude_reason']}"))
        elif m["consolidated_by"].strip():
            dropped.append((m["company"], f"并表于 {m['consolidated_by']}"))
        elif not m["oil_bpd_2025"].strip():
            dropped.append((m["company"], f"缺产量：{m['notes']}"))
        else:
            assert m["source_value_as_printed"].strip() and m["source_url"].strip(), f"{cik} 缺出处"
            kept.append({**auto[cik], **m, "oil_bpd_2025": float(m["oil_bpd_2025"])})
    assert kept, "排除后为空"

    kept.sort(key=lambda r: (-r["oil_bpd_2025"], int(r["cik"])))
    for i, r in enumerate(kept, 1):
        r["rank"] = i
    pilot = kept[:PILOT_N]
    fields = ["rank", "cik", "company", "oil_bpd_2025", "crude_hedge_facts_latest_10q",
              "source_row_label", "source_value_as_printed", "source_unit_as_printed",
              "source_section", "source_url", "notes"]
    with (U / f"pilot_{FREEZE}.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(pilot)

    print(f"保留 {len(kept)} 家，排除 {len(dropped)} 家")
    for name, why in sorted(dropped):
        print(f"  排除 {name}：{why}")
    for r in kept[:PILOT_N + 3]:
        mark = "试点" if r["rank"] <= PILOT_N else "    "
        print(f"  {mark} {r['rank']:>2}. {r['company'][:34]:34} {r['oil_bpd_2025']:>9,.0f} bbl/d  "
              f"XBRL 原油套保事实={r['crude_hedge_facts_latest_10q']}")


if __name__ == "__main__":
    sys.exit(main())
