"""回溯前的准备：把公司池里每个公司-年的 10-K 取下来，量大小，跑接收时间断言。不调用模型。

对 universe/pool_by_year_<POOL_DATE>.csv 里的每个公司-年：
1. 找到该财年的 10-K（规则同 universe_by_year.py：报告期的年份，同一财年多份取最后申报的）；
2. 读申报索引页：共同申报人、各文件的类型，有没有 EX-13（早年有的公司把财务报表放在
   "致股东年报"这个附件里，主文件只写"以引用方式并入"，那样主文件里就没有套保表）；
3. 取主文件（和 EX-13），按抽取管道的同一个函数线性化成正文，存到 data/annual_text/，记录字符数；
4. 取申报头部的接收时间，跑 pit.check_acceptance；
5. 数几个关键词出现的次数，只用来帮人判断这家是不是生产商、有没有套保披露，不作任何结论。

输出 results/annual_report_sizes.csv，一行一份 10-K。可以中断后重跑：每份申报的结果存在
data/annual_text/<申报号>.json，已有的跳过。
用法：python3 scripts/size_annual_reports.py [--limit N]
"""
import csv
import html
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge import edgar, llm  # noqa: E402
from cqlhedge.config import DATA, ROOT  # noqa: E402
from cqlhedge.display import en  # noqa: E402
from cqlhedge.pit import check_acceptance  # noqa: E402
from universe_by_year import ANNUAL_FORMS, fiscal_year, parties_from_index, usual_year_end  # noqa: E402

POOL_DATE = "2026-12-19"
TEXT = DATA / "annual_text"
OUT = ROOT / "results" / "annual_report_sizes.csv"
edgar.MIN_INTERVAL = 0.25        # 这个脚本要连续下载上千份文件，比默认再慢一些
TERMS = {
    "n_barrel_terms": re.compile(r"\b(?:M?Bbls?|MMBbls?|barrels?|Bbls?/d|BOPD)\b", re.I),
    "n_hedge_terms": re.compile(r"\b(?:swaps?|collars?|put options?|costless|derivative (?:contracts|instruments))\b", re.I),
    "n_production_terms": re.compile(r"\b(?:net production|production volumes|average daily production|"
                                     r"oil production|produced)\b", re.I),
}
REDUCED = re.compile(r"reduced\s+disclosure\s+format", re.I)
SUBSIDIARY = re.compile(r"(?:wholly|majority)[- ]owned\s+subsidiary\s+of\s+([A-Z][\w&.,' -]{2,60}?)(?=[,.;(]|\s+and\b|\s+\()")
ROW = re.compile(r"<tr[^>]*>(.*?)</tr>", re.S)
CELL = re.compile(r"<t[dh][^>]*>(.*?)</t[dh]>", re.S)


def index_documents(page: str) -> list[dict]:
    """申报索引页的文件表：序号、说明、文件名、类型、字节数。"""
    docs = []
    for r in ROW.findall(page):
        cells = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip() for c in CELL.findall(r)]
        if len(cells) == 5 and cells[0].isdigit():
            docs.append({"seq": int(cells[0]), "description": cells[1], "name": cells[2].split()[0] if cells[2] else "",
                         "type": cells[3], "bytes": int(cells[4]) if cells[4].isdigit() else 0})
    return docs


def annual_filing_by_year(cik: int) -> dict[int, dict]:
    """财年 → 10-K，规则与 universe_by_year.py 完全相同（含 EDGAR 报告期记错时的处理）。"""
    fs = sorted(edgar.filings(cik, forms=tuple(ANNUAL_FORMS)), key=lambda f: (f["filing_date"], f["accession"]))
    as_pool = [{"period": f["period_end"], "filed": f["filing_date"]} for f in fs]
    year_end = usual_year_end(as_pool)
    return {fiscal_year(a, year_end): f for a, f in zip(as_pool, fs)}


def measure(job: dict) -> dict:
    """在子进程里做：线性化（文件都已在本地缓存里，不联网）、存正文、数关键词。"""
    out = {}
    parts = []
    for label, url in (("main", job["url"]), *(("ex13", u) for u in job["ex13_urls"])):
        try:
            text = llm.filing_text({"url": url})
        except Exception as e:      # noqa: BLE001  一份坏文件不该让整批停下
            out[f"{label}_error"] = f"{type(e).__name__}: {e}"
            continue
        parts.append((label, text))
    main = "\n".join(t for lab, t in parts if lab == "main")
    ex13 = "\n".join(t for lab, t in parts if lab == "ex13")
    (TEXT / f"{job['accession']}.txt").write_text(main)
    if ex13:
        (TEXT / f"{job['accession']}.ex13.txt").write_text(ex13)
    both = main + "\n" + ex13
    sub = SUBSIDIARY.search(both[:400_000])
    out.update(main_chars=len(main), main_table_rows=sum(x.startswith("| ") for x in main.splitlines()),
               ex13_chars=len(ex13), reduced_disclosure_format=bool(REDUCED.search(both[:100_000])),
               subsidiary_of=sub.group(1).strip() if sub else "",
               **{k: len(p.findall(both)) for k, p in TERMS.items()})
    return out


def prepare(row: dict, f: dict) -> dict:
    """联网的部分，主进程里顺序做：索引页、头部、主文件和 EX-13 落到本地缓存。"""
    job = {"year": int(row["year"]), "cik": f["cik"], "company": row["company"], "form": f["form"],
           "accession": f["accession"], "period_end": f["period_end"], "filing_date": f["filing_date"],
           "url": f["url"], "ex13_urls": []}
    page = edgar.fetch(f"{f['base']}/{f['accession']}-index.htm").decode("latin1")
    docs = index_documents(page)
    filers = [(name, c) for role, name, c in parties_from_index(page) if role.lower().startswith("filer")]
    job["co_registrant_ciks"] = "; ".join(str(c) for _, c in filers if c != f["cik"])
    job["main_bytes"] = next((d["bytes"] for d in docs if d["name"] == f["url"].rsplit("/", 1)[-1]), 0)
    ex13 = [d for d in docs if d["type"].upper().startswith("EX-13") and d["name"].lower().endswith((".htm", ".html", ".txt"))]
    job["ex13_urls"] = [f"{f['base']}/{d['name']}" for d in ex13]
    job["ex13_bytes"] = sum(d["bytes"] for d in ex13)
    try:
        acc = edgar.acceptance_et(f)
        job["accepted_et"] = acc.isoformat()
        try:
            check_acceptance(acc, date.fromisoformat(f["filing_date"]))
            job["acceptance_check"] = "pass"
        except AssertionError as e:
            job["acceptance_check"] = "fail: " + en(str(e))
    except Exception as e:          # noqa: BLE001
        job["accepted_et"], job["acceptance_check"] = "", f"no header: {type(e).__name__}"
    for u in (job["url"], *job["ex13_urls"]):
        try:
            edgar.fetch(u)
        except Exception as e:      # noqa: BLE001
            job.setdefault("fetch_error", f"{u.rsplit('/', 1)[-1]}: {type(e).__name__}: {e}")
    return job


def save_finished(pending: list, results: list, wait: bool = False) -> list:
    """把已经量完的申报落盘（中断后重跑时跳过）；wait=True 时等全部做完。"""
    left = []
    for job, fut in pending:
        if not (wait or fut.done()):
            left.append((job, fut))
            continue
        job.update(fut.result())
        job["ex13_urls"] = "; ".join(u.rsplit("/", 1)[-1] for u in job["ex13_urls"])
        (TEXT / f"{job['accession']}.json").write_text(json.dumps(job, ensure_ascii=False))
        results.append(job)
    return left


def main():
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    TEXT.mkdir(parents=True, exist_ok=True)
    pool = list(csv.DictReader((ROOT / "universe" / f"pool_by_year_{POOL_DATE}.csv").open()))
    pool.sort(key=lambda r: (int(r["cik"]), int(r["year"])))
    if limit:
        pool = pool[:limit]
    results, pending, missing = [], [], []
    with ProcessPoolExecutor(4) as workers:
        by_year, last_cik = {}, None
        for i, row in enumerate(pool):
            cik, y = int(row["cik"]), int(row["year"])
            if cik != last_cik:
                by_year, last_cik = annual_filing_by_year(cik), cik
            f = by_year.get(y)
            if f is None:
                missing.append((cik, y))
                continue
            done = TEXT / f"{f['accession']}.json"
            if done.exists():
                # 两家共同申报人共用一份 10-K 时，量过的结果按申报号存了一份，公司和年份以池子这一行为准
                saved = json.loads(done.read_text())
                others = {str(saved["cik"]), *filter(None, saved.get("co_registrant_ciks", "").split("; "))} - {str(cik)}
                results.append({**saved, "year": y, "cik": cik, "company": row["company"],
                                "co_registrant_ciks": "; ".join(sorted(others))})
                continue
            try:
                job = prepare(row, f)
            except Exception as e:      # noqa: BLE001
                job = {"year": y, "cik": cik, "company": row["company"], "form": f["form"], "accession": f["accession"],
                       "period_end": f["period_end"], "filing_date": f["filing_date"], "url": f["url"],
                       "ex13_urls": [], "fetch_error": f"index: {type(e).__name__}: {e}"}
            pending.append((job, workers.submit(measure, job)))
            pending = save_finished(pending, results)
            if i % 50 == 0:
                print(f"{i}/{len(pool)} {row['company'][:30]} FY{y}", flush=True)
        save_finished(pending, results, wait=True)
    assert not missing, f"池子里有公司-年找不到 10-K：{missing[:10]}"
    fields = ["year", "cik", "company", "form", "accession", "period_end", "filing_date", "accepted_et",
              "acceptance_check", "url", "main_bytes", "main_chars", "main_table_rows", "ex13_urls", "ex13_bytes",
              "ex13_chars", "co_registrant_ciks", "reduced_disclosure_format", "subsidiary_of",
              "n_barrel_terms", "n_hedge_terms", "n_production_terms", "fetch_error", "main_error", "ex13_error"]
    results.sort(key=lambda r: (r["year"], r["cik"]))
    with OUT.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, restval="", extrasaction="ignore")
        w.writeheader()
        w.writerows(results)
    fails = [r for r in results if r.get("acceptance_check") != "pass"]
    print(f"{len(results)} 份；接收时间断言未过或读不到头部 {len(fails)} 份；有 EX-13 的 "
          f"{sum(bool(r.get('ex13_urls')) for r in results)} 份；取文件出错 "
          f"{sum(bool(r.get('fetch_error') or r.get('main_error')) for r in results)} 份")
    for r in fails:
        print("  ", r["company"][:30], r["year"], r["accession"], r.get("acceptance_check"))


if __name__ == "__main__":
    main()
