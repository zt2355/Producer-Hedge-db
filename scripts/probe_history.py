"""历史试探（PREREG 附录 Q）：冻结的管道能不能读 2006–2020 年的老申报。

三家公司、隔年的二季报，共 24 份。输出与数据库分开存放：
  output/history_probe_filings.csv、output/history_probe_positions.csv
用法：
  python3 scripts/probe_history.py --list     只列申报和估算 token，不调用模型
  python3 scripts/probe_history.py            抽取（有缓存的跳过）并汇总
  python3 scripts/probe_history.py --sheet    生成作者核对清单 gold/review/check_C_history.md
"""
import csv
import random
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge import llm  # noqa: E402
from cqlhedge.config import ROOT  # noqa: E402
from cqlhedge.display import en  # noqa: E402
from cqlhedge.edgar import acceptance_et, fetch, filings, instance_url  # noqa: E402
from cqlhedge.pit import check_acceptance  # noqa: E402
from cqlhedge.reconcile import reconcile  # noqa: E402
from cqlhedge.xbrl import hedge_facts, parse_instance  # noqa: E402
from gold_review_sheet import describe  # noqa: E402

CIKS = (1090012, 1038357, 6769)           # Devon、Pioneer、Apache
YEARS = (2006, 2008, 2010, 2012, 2014, 2016, 2018, 2020)
SEED, N_CHECK = 20261208, 10
CHARS_PER_TOKEN = 2.64


def probe_filings():
    out = []
    for cik in sorted(CIKS):
        fs = [f for f in filings(cik) if f["form"] == "10-Q"]
        for y in YEARS:
            m = [f for f in fs if f["period_end"] == f"{y}-06-30"]
            assert len(m) == 1, (cik, y, len(m))
            out.append({**m[0], "set": "probe"})
    return out


def xbrl_facts(f):
    """老申报可能没有 XBRL 实例；没有就返回 None。"""
    try:
        url = instance_url(f)
        return parse_instance(fetch(url)) if url else None
    except Exception as e:      # noqa: BLE001  试探阶段：任何取不到或解析不了都记为"没有可用实例"
        return f"取不到：{type(e).__name__}"


def main():
    fs = probe_filings()
    texts = {f["accession"]: llm.filing_text(f) for f in fs}
    if "--list" in sys.argv:
        tok = sum(len(t) for t in texts.values()) / CHARS_PER_TOKEN
        for f in fs:
            t = texts[f["accession"]]
            print(f"{f['company'][:26]:26} {f['period_end']} {f['url'].split('.')[-1]:4} 约 {len(t) / CHARS_PER_TOKEN:>8,.0f} token，"
                  f"表格行 {sum(x.startswith('| ') for x in t.splitlines()):>5}")
        print(f"{len(fs)} 份，输入约 {tok:,.0f} token，约 ${tok * 4 / 1e6:.0f}")
        return
    if "--sheet" in sys.argv:
        rows = [(f, i, r) for f in fs if f["period_end"][:4] in ("2006", "2008")
                for i, r in enumerate(llm.extract(f, 0, text=texts[f["accession"]], offline=True).doc["positions"])]
        picked = [rows[i] for i in sorted(random.Random(SEED).sample(range(len(rows)), min(N_CHECK, len(rows))))]
        out = ["# 核对 C：2006、2008 年老申报的抽取行（PREREG 附录 Q）", "",
               f"2006 和 2008 年的 6 份申报共抽取 {len(rows)} 行，按种子 {SEED} 随机抽 {len(picked)} 行。",
               "做法同前：点开链接，按\"原文位置\"和\"原文\"找到那一行，逐项核对\"抽取\"，在结论处打勾。", ""]
        empty = [f for f in fs if f["period_end"][:4] in ("2006", "2008")
                 and not llm.extract(f, 0, text=texts[f["accession"]], offline=True).doc["positions"]]
        if empty:
            out += ["## 一、没有抽出任何行的申报（请确认是否确实没有原油头寸表）", ""]
            for j, f in enumerate(empty, 1):
                d = llm.extract(f, 0, text=texts[f["accession"]], offline=True).doc
                out += [f"### CF-{j:02d} {f['company']} {f['form']} {f['period_end']}", f"- 链接：{f['url']}",
                        f"- 抽取器的说明：{d['labeller_notes']}", f"- 依据：{d['no_position_evidence']}",
                        "- 结论：[ ] 同意  [ ] 不同意，说明：", ""]
        out += ["## 二、逐行核对", ""]
        for j, (f, i, r) in enumerate(picked, 1):
            out += [f"### C-{j:02d} {f['company']} {f['form']} {f['period_end']}（第 {i} 行{'，抽取器自己标了存疑' if r['uncertain'] else ''}）",
                    f"- 链接：{f['url']}", f"- 原文位置：{'；'.join(map(str, r['source_locations']))}",
                    f"- 原文：`{r['source_quote']}`", f"- 抽取：{describe(r)}"]
            if r["uncertain"]:
                out.append(f"- 存疑原因：{r['uncertain_reason']}")
            if r["notes"]:
                out.append(f"- 备注：{r['notes']}")
            out += ["- 结论：[ ] 一致  [ ] 不一致，说明：", ""]
        (ROOT / "gold" / "review" / "check_C_history.md").write_text("\n".join(out) + "\n")
        print(f"清单：{len(rows)} 行里抽 {len(picked)} 行；无行申报 {len(empty)} 份")
        return

    with ThreadPoolExecutor(4) as pool:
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
            xb = f"yes; hedge facts {len(hedge_facts(facts))}, assigned {r['assigned']}, unexplained {len(r['unexplained'])}"
        else:
            xb = "none" if facts is None else en(facts)
        cost = llm.cost_usd(ex.usage)
        spent += 0.0 if ex.cached else cost
        unc = sum(bool(ex.doc["positions"][i]["uncertain"]) for i in ex.rows)
        summary.append({"cik": f["cik"], "company": f["company"], "period_end": f["period_end"], "url": f["url"],
                        "format": f["url"].split(".")[-1], "accepted_et": acc.isoformat() if acc else "",
                        "acceptance_check": pit, "rows": len(ex.positions), "rows_uncertain": unc,
                        "problems": en(" | ".join(ex.problems)), "file_uncertain": ex.doc["file_uncertain"], "xbrl": xb,
                        "input_tokens": ex.usage.get("input_tokens", 0), "output_tokens": ex.usage.get("output_tokens", 0),
                        "cost_usd": round(cost, 3), "extractor_notes": ex.doc["labeller_notes"],
                        "no_position_evidence": ex.doc["no_position_evidence"]})
        for p, i in zip(ex.positions, ex.rows):
            src = ex.doc["positions"][i]
            d = p.to_dict()
            d.pop("xbrl_fact_ids")
            d.update(company=f["company"], source_locations="; ".join(p.source_locations),
                     source_quote=src["source_quote"], uncertain=src["uncertain"], uncertain_reason=src["uncertain_reason"])
            rows.append(d)
        print(f"{f['company'][:22]:22} {f['period_end']} 行 {len(ex.positions):>3} 存疑 {unc:>2} 问题 {len(ex.problems)} "
              f"时点 {pit[:4]} XBRL {xb[:34]:34} ${cost:.2f}{' 文件级存疑' if ex.doc['file_uncertain'] else ''}")
        for p in ex.problems:
            print("     问题", p)
    for name, data in (("history_probe_filings.csv", summary), ("history_probe_positions.csv", rows)):
        assert data, name
        with (ROOT / "output" / name).open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)
    tot = sum(s["cost_usd"] for s in summary)
    print(f"{len(fs)} 份，{len(rows)} 行；平均每份 ${tot / len(fs):.2f}；本次新花费约 ${spent:.2f}")


if __name__ == "__main__":
    main()
