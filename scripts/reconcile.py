"""对开发集金标准申报的 LLM 抽取结果做 XBRL 对账（PREREG 第 5 节门禁），并报告抽取数字被标签印证的比例（附录 H）。

用法：python3 scripts/reconcile.py [--run K] [--detail]     只读 data/llm_cache/，不调用接口
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge import llm  # noqa: E402
from cqlhedge.edgar import fetch, filings, instance_url  # noqa: E402
from cqlhedge.gold import manifest  # noqa: E402
from cqlhedge.reconcile import reconcile  # noqa: E402
from cqlhedge.xbrl import hedge_facts, parse_instance  # noqa: E402


def filing_facts(e):
    f = next(x for x in filings(e["cik"]) if x["accession"] == e["accession"])
    return parse_instance(fetch(instance_url(f)))


def main(run, detail):
    tot = {"out_of_scope": 0, "prior_period": 0, "zero": 0, "assigned": 0, "unexplained": 0, "nums": 0, "confirmed": 0}
    for n, e in enumerate(manifest()):
        if e["set"] != "dev":
            continue
        ex, facts = llm.extract(e, run, offline=True), filing_facts(e)
        r = reconcile(facts, ex.positions, e["period_end"])
        hv = llm.hedge_values(hedge_facts(facts))
        conf = [v for i in ex.rows for v in llm.xbrl_confirmed(ex.doc["positions"][i], hv).values()]
        for k in ("out_of_scope", "prior_period", "zero", "assigned"):
            tot[k] += r[k]
        tot["unexplained"] += len(r["unexplained"])
        tot["nums"] += len(conf)
        tot["confirmed"] += sum(conf)
        print(f"{n:>2} {e['company'][:22]:22} {e['form']:4} 事实：归入 {r['assigned']:>3} 非原油 {r['out_of_scope']:>3} "
              f"上期 {r['prior_period']:>3} 零值 {r['zero']:>2} 未解释 {len(r['unexplained']):>2} ｜ 抽取数字 {len(conf):>3}，有标签印证 {sum(conf):>3}")
        if detail:
            for u in r["unexplained"]:
                print("      未解释", u["concept"][:50], u["value"], u["unit"], u["period"], u["members"][:90])
    print(f"合计：原油套保事实归入 {tot['assigned']}，未解释 {tot['unexplained']}（门禁要求 0）；非原油 {tot['out_of_scope']}，"
          f"上期 {tot['prior_period']}，零值占位 {tot['zero']}。抽取数字 {tot['nums']}，有 XBRL 标签印证 {tot['confirmed']}"
          f"（{tot['confirmed'] / max(tot['nums'], 1):.1%}）")


if __name__ == "__main__":
    main(int(sys.argv[sys.argv.index("--run") + 1]) if "--run" in sys.argv else 0, "--detail" in sys.argv)
