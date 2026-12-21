"""用冻结的管道抽取清单里某一个季度的全部申报（PREREG 附录 AC 的第一阶段）。

输入是 scripts/window_inventory.py 写出的明细（data/window_inventory/filings_<from>_<to>.csv），
只取 role = primary 的申报。抽取调用 cqlhedge.llm.extract，提示词、模型、输出格式都不动；
原始响应缓存到 data/llm_cache_window/（不入库：从申报号能看出仓库外那张名单）。
每份申报调用模型前先过 holdback.assert_free；接收时间断言没过的申报不跑，直接停（附录 Z）。

  python3 scripts/run_inventory_quarter.py INVENTORY.csv 2022Q2 --list          只列申报和估算费用
  python3 scripts/run_inventory_quarter.py INVENTORY.csv 2022Q2 --max-usd 20    抽取；估算超过上限就不跑
输出 data/window_runs/<季度>/positions.csv、filings.csv（一行一笔头寸、一行一份申报）。
"""
import csv
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge import holdback, llm  # noqa: E402
from cqlhedge.config import DATA  # noqa: E402
from cqlhedge.display import en  # noqa: E402
from cqlhedge.edgar import fetch, instance_url  # noqa: E402
from cqlhedge.reconcile import reconcile  # noqa: E402
from cqlhedge.xbrl import hedge_facts, parse_instance  # noqa: E402

llm.CACHE = DATA / "llm_cache_window"       # 只换缓存目录；请求本身与 data/llm_cache/ 里的完全同形
RUNS = DATA / "window_runs"
EXPECTED_PROMPT = "4bfcb77555409615"        # 冻结的提示词哈希（附录 H 起未变）


def select(inventory: Path, quarter: str) -> list[dict]:
    rows = [r for r in csv.DictReader(inventory.open()) if r["quarter"] == quarter and r["role"] == "primary"]
    assert rows, f"清单里没有 {quarter} 的申报"
    for r in rows:
        assert r["acceptance_check"] == "pass" or r["acceptance_verdict"].startswith("explained"), \
            f"{r['accession']} 的接收时间断言没过且未解释，按附录 Z 停下"
        holdback.assert_free(r["accession"])
    return [{**r, "cik": int(r["cik"]), "set": "window"} for r in rows]


def xbrl_facts(f):
    try:
        url = instance_url({"base": f["url"].rsplit("/", 1)[0]})
        return parse_instance(fetch(url)) if url else None
    except Exception as e:      # noqa: BLE001  对账只是旁证，取不到不该让抽取结果丢掉
        return f"{type(e).__name__}"


def main():
    args = sys.argv[1:]
    inventory, quarter = Path(args[0]), args[1]
    assert llm.prompt_hash().startswith(EXPECTED_PROMPT), "提示词哈希变了，停"
    fs = select(inventory, quarter)
    est = sum(float(f["usd_est"]) for f in fs)
    print(f"{quarter}: {len(fs)} 份，估算 ${est:.2f}")
    if "--list" in args:
        return
    cap = float(args[args.index("--max-usd") + 1])
    assert est <= cap, f"估算 ${est:.2f} 超过本次上限 ${cap:.2f}"
    texts = {f["accession"]: llm.filing_text(f) for f in fs}        # 文件已在本地缓存里
    workers = int(args[args.index("--workers") + 1]) if "--workers" in args else 4

    def one(f):
        try:
            return llm.extract(f, 0, text=texts[f["accession"]])
        except Exception as e:      # noqa: BLE001  一份失败不该丢掉其余已付费的结果；失败的单列
            return e

    with ThreadPoolExecutor(workers) as pool:
        exs = list(pool.map(one, fs))
    rows, summary, spent, failed = [], [], 0.0, []
    for f, ex in zip(fs, exs):
        if isinstance(ex, Exception):
            failed.append((f, ex))
            continue
        facts = xbrl_facts(f)
        if isinstance(facts, list):
            r, hv = reconcile(facts, ex.positions, f["period_end"]), llm.hedge_values(hedge_facts(facts))
            xb = {"xbrl": "yes", "facts_assigned": r["assigned"], "facts_unexplained": len(r["unexplained"])}
        else:
            hv, xb = set(), {"xbrl": "none" if facts is None else facts, "facts_assigned": "", "facts_unexplained": ""}
        conf_all = []
        for p, i in zip(ex.positions, ex.rows):
            src = ex.doc["positions"][i]
            conf = llm.xbrl_confirmed(src, hv)
            conf_all += conf.values()
            d = p.to_dict()
            d.pop("xbrl_fact_ids")
            d.update(company=f["company"], accepted_et=f["accepted_et"], table_as_of=ex.doc["table_as_of"],
                     source_locations="; ".join(p.source_locations), source_quote=src["source_quote"],
                     uncertain=src["uncertain"], uncertain_reason=src["uncertain_reason"],
                     numbers=len(conf), numbers_xbrl_confirmed=sum(conf.values()))
            rows.append(d)
        cost = llm.cost_usd(ex.usage)
        spent += 0.0 if ex.cached else cost
        summary.append({"cik": f["cik"], "company": f["company"], "form": f["form"], "period_end": f["period_end"],
                        "accession": f["accession"], "url": f["url"], "accepted_et": f["accepted_et"],
                        "table_as_of": ex.doc["table_as_of"], "rows": len(ex.positions),
                        "rows_uncertain": sum(bool(ex.doc["positions"][i]["uncertain"]) for i in ex.rows),
                        "rows_subsequent": sum(bool(ex.doc["positions"][i]["subsequent_event"]) for i in ex.rows),
                        "problems": en(" | ".join(ex.problems)), "file_uncertain": ex.doc["file_uncertain"], **xb,
                        "numbers": len(conf_all), "numbers_xbrl_confirmed": sum(conf_all),
                        "input_tokens": ex.usage.get("input_tokens", 0), "output_tokens": ex.usage.get("output_tokens", 0),
                        "cost_usd": round(cost, 3), "cached": ex.cached,
                        "file_uncertain_reason": ex.doc["file_uncertain_reason"],
                        "extractor_notes": ex.doc["labeller_notes"],
                        "no_position_evidence": ex.doc["no_position_evidence"]})
        print(f"{f['company'][:26]:26} 行 {len(ex.positions):>3} 问题 {len(ex.problems)} 未解释事实 {xb['facts_unexplained']!s:>2} "
              f"${cost:.2f}{' 缓存' if ex.cached else ''}{' 文件级存疑' if ex.doc['file_uncertain'] else ''}", flush=True)
        for p in ex.problems:
            print("     问题", p)
    out = RUNS / quarter
    out.mkdir(parents=True, exist_ok=True)
    for name, data in (("positions", rows), ("filings", summary)):
        if data:
            with (out / f"{name}.csv").open("w", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(data[0]))
                w.writeheader()
                w.writerows(data)
    total = sum(s["cost_usd"] for s in summary)
    print(f"{len(summary)} 份完成，{len(rows)} 行；合计 ${total:.2f}，本次新花费 ${spent:.2f}；失败 {len(failed)} 份")
    for f, e in failed:
        print("  失败:", f["company"][:30], f["accession"], type(e).__name__, str(e)[:200])
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
