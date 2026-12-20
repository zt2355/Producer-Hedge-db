"""公司池的人工复核表：每家公司是什么、回溯时留不留、后来去了哪。不调用模型。

把三样东西并到一张表里：
1. 规则能读出来的：这家公司的 10-K 上有没有共同申报人、哪些年按"简化披露格式"申报（全资子公司
   才能用）、正文里"桶"和套保用语出现的次数、业务描述的开头一段；
2. 手写的备注 universe/pool_review_notes_<DATE>.csv：类别、留不留、去向、证据（申报号加一句话）。
   备注是人读申报后写的，每条都指到具体申报；
3. 没有备注的公司默认是生产商、保留，表里标明"未逐家核实"，只附它自己的业务描述供抽查。

keep_for_backfill：yes 保留；no 不读（信托、中游、纯油服、空壳，或整段都和母公司重复）；
part 只去掉 drop_years 里的年份（那几年它的数字已经并在母公司的合并报表里）；review 留给人定
（PREREG 附录 Z 之后没有 review 了）。保留的不全是作业者：矿权公司、有产量板块的油服、半中游半上游
的公司也保留，靠 kind 这一栏区分，汇总时可以带着它们算，也可以不带。

输出：
  universe/pool_company_review_<DATE>.csv       公司一行
  universe/pool_by_year_reviewed_<DATE>.csv     公司-年一行，带 10-K 的申报号和 keep
用法：python3 scripts/review_pool.py
"""
import csv
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge.config import DATA, ROOT  # noqa: E402

DATE = "2026-12-19"
U = ROOT / "universe"
TEXT = DATA / "annual_text"
KINDS = {"producer", "royalty_trust", "mineral_or_royalty_owner", "midstream", "oilfield_services", "shell",
         "lng_developer", "subsidiary_registrant", "holding_company_of_pool_company", "midstream_and_upstream", "other"}
KEEP = {"yes", "no", "part", "review"}
HEAD = re.compile(r"^\|?\s*(?:PART\s+I\W+)?Items?\s*1\.?(?:\s*(?:and|&)\s*2\.?)?\s*[\W_]*\s*Business", re.I)


def business_description(lines: list[str], n: int = 320) -> str:
    """"Item 1. Business" 标题之后第一段正文的开头；目录里的同名行后面没有长段落，会被跳过。"""
    for i, line in enumerate(lines):
        if HEAD.match(line):
            for j, nxt in enumerate(lines[i:i + 25]):
                body = HEAD.sub("", nxt).strip() if j == 0 else nxt
                if len(body) >= 180 and not body.startswith("| "):
                    return body[:n]
    return ""


def years_spec(spec: str) -> set[int]:
    """"2021-2023; 2014" → {2021, 2022, 2023, 2014}。"""
    out = set()
    for part in filter(None, (p.strip() for p in spec.split(";"))):
        a, _, b = part.partition("-")
        out |= set(range(int(a), int(b or a) + 1))
    return out


def main():
    companies = list(csv.DictReader((U / f"pool_companies_{DATE}.csv").open()))
    pool = list(csv.DictReader((U / f"pool_by_year_{DATE}.csv").open()))
    sizes = {(int(r["cik"]), int(r["year"])): r for r in csv.DictReader((ROOT / "results" / "annual_report_sizes.csv").open())}
    notes = {int(r["cik"]): r for r in csv.DictReader((U / f"pool_review_notes_{DATE}.csv").open())}
    names = {int(c["cik"]): c["company"] for c in companies}
    assert set(notes) <= set(names), f"备注里有不在池子里的公司：{set(notes) - set(names)}"
    missing = [(r["cik"], r["year"]) for r in pool if (int(r["cik"]), int(r["year"])) not in sizes]
    assert not missing, f"有公司-年还没量过年报：{missing[:5]}"
    by_cik = defaultdict(list)
    for r in pool:
        by_cik[int(r["cik"])].append(sizes[(int(r["cik"]), int(r["year"]))])

    review, drop = [], {}
    for c in companies:
        cik = int(c["cik"])
        fs = sorted(by_cik[cik], key=lambda r: int(r["year"]))
        note = notes.get(cik, {})
        kind, keep = note.get("kind") or "producer", note.get("keep") or "yes"
        assert kind in KINDS and keep in KEEP, (cik, kind, keep)
        drop[cik] = years_spec(note.get("drop_years", ""))
        assert (keep == "part") == bool(drop[cik]), f"{cik}: part 和 drop_years 必须同时出现"
        co = Counter(x for f in fs for x in filter(None, f["co_registrant_ciks"].split("; ")))
        text = TEXT / f"{fs[-1]['accession']}.txt"
        review.append({
            "cik": cik, "company": c["company"], "former_names": c["former_names"], "sic": c["sic"],
            "first_year_in_pool": c["first_year_in_pool"], "last_year_in_pool": c["last_year_in_pool"],
            "still_filing": c["still_filing"], "kind": kind, "keep_for_backfill": keep,
            "drop_years": note.get("drop_years", ""),
            "basis": "hand note with evidence" if note else "default; not individually reviewed",
            "how_filing_ended": note.get("how_filing_ended", ""),
            "related_company": note.get("related_company") or c["counterparty"],
            "related_cik": note.get("related_cik") or c["counterparty_cik"],
            "evidence_filing": note.get("evidence_filing") or c["counterparty_evidence"] or c["merger_agreement_source"],
            "evidence": note.get("evidence", ""),
            "co_registrants_on_its_10k": "; ".join(f"{names.get(int(k), 'not in pool')} ({k}) x{v}" for k, v in co.items()),
            "reduced_disclosure_years": "; ".join(f["year"] for f in fs if f["reduced_disclosure_format"] == "True"),
            "median_barrel_terms": round(statistics.median(int(f["n_barrel_terms"] or 0) for f in fs)),
            "median_hedge_terms": round(statistics.median(int(f["n_hedge_terms"] or 0) for f in fs)),
            "business_description_last_pool_year": business_description(text.read_text().splitlines()) if text.exists() else "",
        })
    review.sort(key=lambda r: (r["keep_for_backfill"] == "yes", r["kind"], r["company"]))

    keep_of = {r["cik"]: r["keep_for_backfill"] for r in review}
    kind_of = {r["cik"]: r["kind"] for r in review}
    by_year = []
    for r in pool:
        cik, y = int(r["cik"]), int(r["year"])
        k = keep_of[cik]
        if k == "part":
            k = "no" if y in drop[cik] else "yes"
        s = sizes[(cik, y)]
        by_year.append({"year": y, "cik": cik, "company": r["company"], "keep": k, "kind": kind_of[cik], "form": s["form"],
                        "accession": s["accession"], "period_end": s["period_end"], "filing_date": s["filing_date"],
                        "accepted_et": s["accepted_et"], "size_basis": r["size_basis"],
                        "revenue_usd_m": r["revenue_usd_m"], "in_current_29": r["in_current_29"]})
    for name, data in ((f"pool_company_review_{DATE}.csv", review), (f"pool_by_year_reviewed_{DATE}.csv", by_year)):
        with (U / name).open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)

    print("类别 × 去留：")
    for (kind, keep), n in sorted(Counter((r["kind"], r["keep_for_backfill"]) for r in review).items()):
        print(f"  {kind:34} {keep:7} {n}")
    print("年份  池内  保留  不读  待定")
    for y in sorted({r["year"] for r in by_year}):
        c = Counter(r["keep"] for r in by_year if r["year"] == y)
        print(f"{y}  {sum(c.values()):>4}  {c['yes']:>4}  {c['no']:>4}  {c['review']:>4}")
    c = Counter(r["keep"] for r in by_year)
    print(f"合计  {sum(c.values()):>4}  {c['yes']:>4}  {c['no']:>4}  {c['review']:>4}")


if __name__ == "__main__":
    main()
