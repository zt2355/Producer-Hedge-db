"""年报试探（PREREG 附录 T）：冻结的管道读 6 份老年报，用来和一份私下提供的年度套保量表对口径。

Pioneer FY2008、FY2012、FY2014、FY2016；Devon FY2012、FY2014。输出单独存放，不并入数据库：
  output/history_probe_10k_filings.csv、output/history_probe_10k_positions.csv
用法：python3 scripts/probe_annual.py [--list]
"""
import csv
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge import llm  # noqa: E402
from cqlhedge.config import ROOT  # noqa: E402
from cqlhedge.display import en  # noqa: E402
from cqlhedge.edgar import acceptance_et, filings  # noqa: E402
from cqlhedge.pit import check_acceptance  # noqa: E402
from cqlhedge.reconcile import reconcile  # noqa: E402
from probe_history import CHARS_PER_TOKEN, xbrl_facts  # noqa: E402

TARGETS = ((1038357, 2008), (1038357, 2012), (1038357, 2014), (1038357, 2016), (1090012, 2012), (1090012, 2014))


def targets():
    out = []
    for cik, fy in TARGETS:
        m = [f for f in filings(cik) if f["form"] == "10-K" and f["period_end"] == f"{fy}-12-31"]
        assert len(m) == 1, (cik, fy, len(m))
        out.append({**m[0], "set": "probe"})
    return out


def main():
    fs = targets()
    texts = {f["accession"]: llm.filing_text(f) for f in fs}
    if "--list" in sys.argv:
        tok = sum(len(t) for t in texts.values()) / CHARS_PER_TOKEN
        for f in fs:
            print(f"{f['company'][:26]:26} {f['period_end']} {f['url'].split('/')[-1][:28]:28} 约 {len(texts[f['accession']]) / CHARS_PER_TOKEN:>8,.0f} token")
        print(f"{len(fs)} 份，输入约 {tok:,.0f} token，约 ${tok * 4 / 1e6:.1f}")
        return
    with ThreadPoolExecutor(3) as pool:
        exs = list(pool.map(lambda f: llm.extract(f, 0, text=texts[f["accession"]]), fs))
    summary, rows, spent = [], [], 0.0
    for f, ex in zip(fs, exs):
        try:
            acc = acceptance_et(f)
            check_acceptance(acc, date.fromisoformat(f["filing_date"]))
            pit = "pass"
        except Exception as e:  # noqa: BLE001
            acc, pit = None, f"fail: {type(e).__name__}: {en(str(e))}"
        facts = xbrl_facts(f)
        if isinstance(facts, list):
            r = reconcile(facts, ex.positions, f["period_end"])
            xb = f"assigned {r['assigned']}, unexplained {len(r['unexplained'])}"
            unexplained = r["unexplained"]
        else:
            xb, unexplained = ("none" if facts is None else en(facts)), []
        cost = llm.cost_usd(ex.usage)
        spent += 0.0 if ex.cached else cost
        summary.append({"cik": f["cik"], "company": f["company"], "period_end": f["period_end"], "url": f["url"],
                        "accepted_et": acc.isoformat() if acc else "", "acceptance_check": pit,
                        "rows": len(ex.positions), "problems": en(" | ".join(ex.problems)), "xbrl": xb,
                        "table_as_of": ex.doc["table_as_of"], "cost_usd": round(cost, 3),
                        "extractor_notes": ex.doc["labeller_notes"]})
        for p, i in zip(ex.positions, ex.rows):
            src = ex.doc["positions"][i]
            d = p.to_dict()
            d.pop("xbrl_fact_ids")
            d.update(company=f["company"], source_locations="; ".join(p.source_locations),
                     source_quote=src["source_quote"], uncertain=src["uncertain"], uncertain_reason=src["uncertain_reason"])
            rows.append(d)
        print(f"{f['company'][:22]:22} FY{f['period_end'][:4]} 行 {len(ex.positions):>3} 问题 {len(ex.problems)} 时点 {pit[:4]} "
              f"表截至 {ex.doc['table_as_of']} XBRL {xb} ${cost:.2f}")
        for u in unexplained:
            print("     未解释", u["concept"][:44], u["value"], u["members"][:90])
        for p in ex.problems:
            print("     问题", p)
    for name, data in (("history_probe_10k_filings.csv", summary), ("history_probe_10k_positions.csv", rows)):
        with (ROOT / "output" / name).open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)
    print(f"{len(fs)} 份，{len(rows)} 行；本次新花费约 ${spent:.2f}")


if __name__ == "__main__":
    main()
