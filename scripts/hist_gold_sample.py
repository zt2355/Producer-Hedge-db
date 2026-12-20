"""老年报金标准的抽样（PREREG 附录 AA）。不调用模型，不读任何申报正文。

抽样框：universe/pool_by_year_reviewed_<POOL_DATE>.csv 里 keep=yes、财年 2006–2023 的年报，去掉
  - 已有模型响应缓存的申报（管道已经读过，不能再当金标准）；
  - 套保表在 EX-13 附件里的申报（标注入口和冻结的管道都只读主文件）；
  - EDGAR 报告期记错的申报（DQ-17；标注和抽取都要用到报告期）；
  - 同一申报号的重复行（共同申报的子公司与母公司共用一份 10-K）。
年代：A = 财年 2006–2009（没有 XBRL），B = 2010–2013（有 XBRL，套保细节不可用或不全），
      C = 2014–2023（XBRL 对账可用）。划分依据是附录 R 的试探结果。
抽法：整个抽样框按（财年, CIK, 申报号）排序后用固定种子洗牌，依次往下取；一家公司最多取一份，
      每个年代取满 9 份为止。每个年代先取到的 6 份是开封集 hist，后 3 份是备用集 hist_reserve。

输出：
  gold/hist_sample_<SAMPLE_DATE>.csv   抽到的 27 份和抽样框的计数
  gold/manifest.json                   末尾追加 27 条（set = hist / hist_reserve）；已追加过则只核对
用法：python3 scripts/hist_gold_sample.py [--dry-run]
"""
import csv
import json
import random
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge.config import DATA, ROOT  # noqa: E402
from cqlhedge.gold import GOLD  # noqa: E402

POOL_DATE = "2026-12-19"
SAMPLE_DATE = "2026-12-20"
SEED = 20261220
ERAS = {"A": (2006, 2009), "B": (2010, 2013), "C": (2014, 2023)}
N_OPEN, N_RESERVE = 6, 3
MIN_LAG_DAYS = 15       # 与 universe_by_year.py 相同：报告期距申报日不足 15 天视为 EDGAR 记错
ACC = re.compile(r"^(\d{10}-\d{2}-\d{6})_")


def era_of(year: int) -> str | None:
    return next((k for k, (a, b) in ERAS.items() if a <= year <= b), None)


def cached_accessions() -> set[str]:
    return {m.group(1) for p in (DATA / "llm_cache").glob("*.json") if (m := ACC.match(p.name))}


def frame():
    """返回 (抽样框, 各年代的排除计数)。抽样框的每一行是公司-年表的一行加上主文件网址。"""
    sizes = {r["accession"]: r for r in csv.DictReader((ROOT / "results" / "annual_report_sizes.csv").open())}
    pool = list(csv.DictReader((ROOT / "universe" / f"pool_by_year_reviewed_{POOL_DATE}.csv").open()))
    cached = cached_accessions()
    out, dropped, seen = [], Counter(), set()
    for r in sorted(pool, key=lambda r: (int(r["year"]), int(r["cik"]), r["accession"])):
        era = era_of(int(r["year"]))
        if r["keep"] != "yes" or era is None:
            continue
        s = sizes[r["accession"]]
        lag = (date.fromisoformat(r["filing_date"]) - date.fromisoformat(r["period_end"])).days
        reason = ("already_extracted" if r["accession"] in cached else
                  "ex13" if s["ex13_urls"] else
                  "period_end_misrecorded" if lag < MIN_LAG_DAYS else
                  "same_accession_as_another_row" if r["accession"] in seen else None)
        seen.add(r["accession"])
        if reason:
            dropped[era, reason] += 1
            continue
        out.append({**r, "era": era, "url": s["url"]})
    return out, dropped


def draw(rows: list[dict]) -> list[dict]:
    order = list(rows)
    random.Random(SEED).shuffle(order)
    taken, companies, n = [], set(), Counter()
    for r in order:
        if r["cik"] in companies or n[r["era"]] == N_OPEN + N_RESERVE:
            continue
        companies.add(r["cik"])
        n[r["era"]] += 1
        taken.append({**r, "set": "hist" if n[r["era"]] <= N_OPEN else "hist_reserve", "draw": len(taken) + 1})
    assert all(n[e] == N_OPEN + N_RESERVE for e in ERAS), n
    return taken


def entry(r: dict) -> dict:
    return {"set": r["set"], "cik": int(r["cik"]), "company": r["company"], "form": r["form"],
            "period_end": r["period_end"], "accession": r["accession"], "url": r["url"],
            "filing_date": r["filing_date"]}


def main():
    rows, dropped = frame()
    sample = draw(rows)
    per_era = Counter(r["era"] for r in rows)
    for e in ERAS:
        why = "，".join(f"{k[1]} {v}" for k, v in sorted(dropped.items()) if k[0] == e) or "无"
        print(f"年代 {e}（财年 {ERAS[e][0]}–{ERAS[e][1]}）：抽样框 {per_era[e]} 份；排除：{why}")
    print(f"抽到 {len(sample)} 份：开封集 {sum(r['set'] == 'hist' for r in sample)}，"
          f"备用集 {sum(r['set'] == 'hist_reserve' for r in sample)}；"
          f"按类别 {dict(Counter(r['kind'] for r in sample))}")
    if "--dry-run" in sys.argv:
        return
    cols = ["draw", "set", "era", "year", "cik", "company", "kind", "form", "accession", "period_end",
            "filing_date", "url"]
    with (GOLD / f"hist_sample_{SAMPLE_DATE}.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, cols, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(sorted(sample, key=lambda r: (r["set"], r["era"], r["draw"])))
    path = GOLD / "manifest.json"
    man = json.loads(path.read_text())
    new = [entry(r) for r in sorted(sample, key=lambda r: (r["set"], r["era"], r["draw"]))]
    old = [e for e in man if e["set"].startswith("hist")]
    if old:
        assert old == new, "manifest 里已有的 hist 条目与这次抽样不一致；抽样只做一次，不重抽"
        print("manifest 已含这 27 条，未改动")
        return
    assert not {e["accession"] for e in man} & {e["accession"] for e in new}
    path.write_text(json.dumps(man + new, indent=1))      # 与原文件同一格式（无结尾换行）
    print(f"manifest 追加 {len(new)} 条，序号 {len(man)} 到 {len(man) + len(new) - 1}")


if __name__ == "__main__":
    main()
