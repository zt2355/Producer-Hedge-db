"""不花钱的检查：节选规则（cqlhedge.production.excerpt）有没有把手工读出的产量数字圈进去。

开发集：universe/production_manual_2026-10-14.csv 和 production_manual_additions_2026-11-13.csv 里
2025 财年的手读数字（附录 A、D）。每个数字照印刷的样子在节选里找，找到才算圈中。
加 --gold SET 时改用 gold/production/SET/ 下的标签（只打印条数，不打印标签内容）。
同时报告节选占全文的比例。正文取自 data/annual_text/（scripts/size_annual_reports.py 生成）。
用法：python3 scripts/production_excerpt_recall.py [--gold hist]
"""
import csv
import json
import re
import sys
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge import llm, production  # noqa: E402
from cqlhedge.config import DATA, ROOT  # noqa: E402
from cqlhedge.gold import GOLD, manifest  # noqa: E402

FILES = ("production_manual_2026-10-14.csv", "production_manual_additions_2026-11-13.csv")


def printed(value) -> list[str]:
    """一个数可能的印刷写法：带千分位和不带的。"""
    if isinstance(value, str):
        return [value.strip()]
    s = f"{value:,.10f}".rstrip("0").rstrip(".")
    return sorted({s, s.replace(",", "")})


def found(forms: list[str], text: str) -> bool:
    return any(re.search(r"(?<![\d,.])" + re.escape(v) + r"(?![\d,]|\.\d)", text) for v in forms)


def text_of(accession: str, url: str) -> str:
    p = DATA / "annual_text" / f"{accession}.txt"
    return p.read_text() if p.exists() else llm.filing_text({"url": url})


def dev_cases():
    for name in FILES:
        for r in csv.DictReader((ROOT / "universe" / name).open()):
            if r["operates_oil_production"] != "yes":
                continue
            a = re.search(r"/(\d{18})/", r["source_url"]).group(1)
            yield r["company"], f"{a[:10]}-{a[10:12]}-{a[12:]}", r["source_url"], \
                [printed(v) for v in r["source_value_as_printed"].split(";")]


def gold_cases(which: str):
    for e in manifest():
        p = GOLD / "production" / which / f"{e['cik']}_{e['period_end']}_{e['form']}.json"
        if e["set"] != which or not p.exists():
            continue
        doc = json.loads(p.read_text())
        year = next((y for y in doc["years"] if y["year_offset"] == 0), None)
        if year:
            yield e["company"], e["accession"], e["url"], [printed(c["value_as_printed"]) for c in year["components"]]


def main():
    gold = sys.argv[sys.argv.index("--gold") + 1] if "--gold" in sys.argv else None
    hit, shares, sizes, n = 0, [], [], 0
    for company, acc, url, values in (gold_cases(gold) if gold else dev_cases()):
        text = text_of(acc, url)
        ex = production.excerpt(text)
        ok = all(found(v, ex) for v in values)
        n += 1
        hit += ok
        shares.append(len(ex) / len(text))
        sizes.append(len(ex))
        if not gold:
            print(f"{'圈中' if ok else '没圈中':4} {company[:30]:30} 节选 {len(ex):>7,} 字符，占全文 {len(ex) / len(text):.0%}")
    print(f"{gold or '开发集'}：{n} 份里 {hit} 份的数字在节选里；节选字符数中位 {median(sizes):,.0f}、最大 {max(sizes):,}；"
          f"占全文比例中位 {median(shares):.0%}")


if __name__ == "__main__":
    main()
