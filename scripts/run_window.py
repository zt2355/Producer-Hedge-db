"""在试点窗口（报告期末 2024-09-30 至 2026-06-30）内，对一组公司的全部 10-Q/10-K 运行 LLM 抽取，输出头寸表。

用法：
  python3 scripts/run_window.py dev --list           只列申报和估算的输入 token（按字符数），不调用接口
  python3 scripts/run_window.py dev [--workers 3]    抽取（已有缓存的跳过）、时点断言、XBRL 对账，写 output/
  python3 scripts/run_window.py pool                 候选池里试点以外的 15 家生产商（PREREG 附录 N）
测试集公司（test）在开封前拒绝运行；开封时加 --unsealed（PREREG 第 6 节，开封附录写好之后）。
输出：output/positions_<set>.csv（一行一笔头寸）、output/filings_<set>.csv（一行一份申报的行数与对账结果）。
"""
import csv
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge import llm  # noqa: E402
from cqlhedge.config import ROOT  # noqa: E402
from cqlhedge.display import en  # noqa: E402
from cqlhedge.edgar import acceptance_et, fetch, filings, instance_url  # noqa: E402
from cqlhedge.pit import check_acceptance  # noqa: E402
from cqlhedge.reconcile import reconcile  # noqa: E402
from cqlhedge.xbrl import hedge_facts, parse_instance  # noqa: E402

WINDOW = ("2024-09-30", "2026-06-30")
CHARS_PER_TOKEN = 2.64      # 开发集 12 份实测：377 万字符 / 143 万 token


def companies(which):
    split = json.loads((ROOT / "gold" / "split.json").read_text())
    if which != "pool":
        return split[which]
    # pool：候选池（universe/candidates_2026-10-14.csv）里试点 14 家以外、自己经营油气生产、且未被其他候选公司并表的全部公司
    pilot = {c["cik"] for c in split["dev"] + split["test"]}
    manual = {int(r["cik"]): r for r in csv.DictReader((ROOT / "universe" / "production_manual_2026-10-14.csv").open())}
    out = [{"cik": cik, "company": r["company"]} for cik, r in manual.items()
           if cik not in pilot and r["operates_oil_production"] == "yes" and not r["consolidated_by"]]
    assert len(out) == 15, len(out)
    return out


def window_filings(which):
    out = []
    for c in sorted(companies(which), key=lambda c: c["cik"]):
        for f in filings(c["cik"]):
            if WINDOW[0] <= f["period_end"] <= WINDOW[1]:
                out.append({**f, "set": which})
    return out


def main(which, unsealed):
    assert which in ("dev", "pool") or (which == "test" and unsealed), "测试集公司只在开封时运行（加 --unsealed）"
    fs = window_filings(which)
    assert fs, "窗口内没有申报"
    texts = {f["accession"]: llm.filing_text(f) for f in fs}          # 先顺序下载（SEC 限速），再并行调用模型
    if "--list" in sys.argv:
        tok = 0
        for f in fs:
            t = len(texts[f["accession"]]) / CHARS_PER_TOKEN
            tok += t
            print(f"{f['company'][:26]:26} {f['form']:6} {f['period_end']} 约 {t:>9,.0f} token")
        print(f"{len(fs)} 份，输入约 {tok:,.0f} token，约 ${tok * 4 / 1e6:.0f}（未扣除已缓存的）")
        return
    cl = None                 # 全部命中缓存时不需要密钥；缺缓存时 llm.raw_response 才会建客户端
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 3

    def one(f):
        return llm.extract(f, 0, text=texts[f["accession"]], cl=cl, allow_test=unsealed)

    with ThreadPoolExecutor(workers) as pool:
        exs = list(pool.map(one, fs))
    rows, summary, spent = [], [], 0.0
    for f, ex in zip(fs, exs):
        acc = acceptance_et(f)
        check_acceptance(acc, date.fromisoformat(f["filing_date"]))     # 时点断言：接收时间与申报日一致
        facts = parse_instance(fetch(instance_url(f)))
        r, hv = reconcile(facts, ex.positions, f["period_end"]), llm.hedge_values(hedge_facts(facts))
        conf_all = []
        for p, i in zip(ex.positions, ex.rows):
            src = ex.doc["positions"][i]
            conf = llm.xbrl_confirmed(src, hv)
            conf_all += conf.values()
            d = p.to_dict()
            d.update(company=f["company"], accepted_et=acc.isoformat(), source_locations="; ".join(p.source_locations),
                     source_quote=src["source_quote"], uncertain=src["uncertain"],
                     uncertain_reason=src["uncertain_reason"], numbers=len(conf), numbers_xbrl_confirmed=sum(conf.values()))
            d.pop("xbrl_fact_ids")
            rows.append(d)
        spent += 0.0 if ex.cached else llm.cost_usd(ex.usage)
        summary.append({"cik": f["cik"], "company": f["company"], "form": f["form"], "period_end": f["period_end"],
                        "accession": f["accession"], "url": f["url"], "accepted_et": acc.isoformat(),
                        "rows": len(ex.positions),
                        "problems": en(" | ".join(ex.problems)), "file_uncertain": ex.doc["file_uncertain"],
                        "facts_assigned": r["assigned"], "facts_unexplained": len(r["unexplained"]),
                        "numbers": len(conf_all), "numbers_xbrl_confirmed": sum(conf_all),
                        "file_uncertain_reason": ex.doc["file_uncertain_reason"],
                        "extractor_notes": ex.doc["labeller_notes"],
                        "no_position_evidence": ex.doc["no_position_evidence"]})
        print(f"{f['company'][:24]:24} {f['form']:6} {f['period_end']} 行 {len(ex.positions):>3} 问题 {len(ex.problems)} "
              f"未解释事实 {len(r['unexplained']):>2} 数字 {len(conf_all):>3} 印证 {sum(conf_all):>3}"
              f"{' 文件级存疑' if ex.doc['file_uncertain'] else ''}")
        for p in ex.problems:
            print("     问题", p)
        for u in r["unexplained"]:
            print("     未解释", u["concept"][:50], u["value"], u["unit"], u["period"], u["members"][:80])
    out = ROOT / "output"
    out.mkdir(exist_ok=True)
    for name, data in (("positions", rows), ("filings", summary)):
        assert data, f"{name} 行数为 0"
        with (out / f"{name}_{which}.csv").open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)
    n, c = sum(s["numbers"] for s in summary), sum(s["numbers_xbrl_confirmed"] for s in summary)
    print(f"{len(fs)} 份申报，{len(rows)} 行；有问题的申报 {sum(bool(s['problems']) for s in summary)}，"
          f"未解释事实 {sum(s['facts_unexplained'] for s in summary)}；数字 {n}，XBRL 印证 {c}（{c / max(n, 1):.1%}）；"
          f"本次新花费约 ${spent:.2f}")


if __name__ == "__main__":
    main(sys.argv[1], "--unsealed" in sys.argv)
