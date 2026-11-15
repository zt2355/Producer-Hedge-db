"""测试集开封评估（PREREG 第 5、6 节）：只运行一次，结果连同提交哈希写入 results/test_result.json。

用法：
  python3 scripts/open_test.py dev                 演练：同一套代码在开发集上跑（只读缓存），写 results/dev_result.json
  python3 scripts/open_test.py test --unsealed     开封：要求工作区干净、封存哈希相符、结果文件尚不存在
开封时对 16 份测试集金标准申报调用模型（约 9 美元），同时评估冻结的规则基准，按三个口径和分公司报告。
"""
import hashlib
import json
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge import llm, rulebase  # noqa: E402
from cqlhedge.config import ROOT  # noqa: E402
from cqlhedge.edgar import fetch, filings, instance_url  # noqa: E402
from cqlhedge.gold import label_path, manifest, to_position  # noqa: E402
from cqlhedge.match import pair  # noqa: E402
from cqlhedge.reconcile import reconcile  # noqa: E402
from cqlhedge.xbrl import hedge_facts, parse_instance  # noqa: E402

SEAL_OF_LIST = "92a8029ccbe6ea544e61b18afcdc112ed8f96445f9babffdecf05ed28ad3eb52"   # 附录 J
EXTENSION = {1609253, 1866175}            # California Resources、Crescent（附录 H）
ADDED = {1841666, 1163165}                # APA、ConocoPhillips（附录 D）
PASS_FC, PASS_RATIO = 0.95, 0.5


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def score(gold, pred):
    pairs, miss, spur = pair(gold, pred)
    wrong = Counter(f for _, _, w in pairs for f in w)
    return {"gold": len(gold), "pred": len(pred), "matched": len(pairs), "fc": sum(1 for _, _, w in pairs if not w),
            "missed": len(miss), "spurious": len(spur), "wrong_fields": dict(wrong),
            "detail": [{"gold": g.key()[1:], "wrong": {f: [getattr(g, f), getattr(p, f)] for f in w}}
                       for g, p, w in pairs if w]
            + [{"missed": g.key()[1:], "volume_bpd": round(g.volume_bpd, 1)} for g in miss]
            + [{"spurious": p.key()[1:], "volume_bpd": round(p.volume_bpd, 1)} for p in spur]}


def total(per_filing, method, ciks=None):
    rows = [r[method] for r in per_filing if ciks is None or r["cik"] in ciks]
    t = {k: sum(r[k] for r in rows) for k in ("gold", "pred", "matched", "fc", "missed", "spurious")}
    t["filings"] = len(rows)
    t["empty_filings_correct"] = f"{sum(r['gold'] == 0 and r['pred'] == 0 for r in rows)}/{sum(r['gold'] == 0 for r in rows)}"
    t["FC"] = t["fc"] / t["gold"] if t["gold"] else None
    return t


def main(which, unsealed):
    out = ROOT / "results" / f"{which}_result.json"
    if which == "test":
        assert unsealed, "开封必须显式加 --unsealed"
        assert not out.exists(), "测试集已经开封过：结果文件已存在，不得重跑（PREREG 第 6 节）"
        assert git("status", "--porcelain") == "", "工作区不干净：先提交，保证结果对应一个确定的提交"
        seal = ROOT / "gold" / "test_labels.sha256"
        assert hashlib.sha256(seal.read_bytes()).hexdigest() == SEAL_OF_LIST, "封存清单被改动"
        for line in seal.read_text().splitlines():
            digest, rel = line.split()
            assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == digest, f"{rel} 与封存哈希不符"
    else:
        assert which == "dev"
    entries = [e for e in manifest() if e["set"] == which]
    cl = llm.client() if which == "test" else None
    per_filing, gate, nums, conf, usage = [], Counter(), 0, 0, Counter()
    for e in entries:                                   # manifest 顺序固定
        d = json.loads(label_path(e).read_text())
        gold = [to_position(d, r) for r in d["positions"]]
        ex = llm.extract(e, 0, cl=cl, offline=which == "dev", allow_test=which == "test")
        f = next(x for x in filings(e["cik"]) if x["accession"] == e["accession"])
        facts = parse_instance(fetch(instance_url(f)))
        rule_pred, _ = rulebase.positions(facts, e)
        r = reconcile(facts, ex.positions, e["period_end"])
        hv = llm.hedge_values(hedge_facts(facts))
        c = [v for i in ex.rows for v in llm.xbrl_confirmed(ex.doc["positions"][i], hv).values()]
        nums, conf = nums + len(c), conf + sum(c)
        for k in ("assigned", "out_of_scope", "prior_period", "zero"):
            gate[k] += r[k]
        gate["unexplained"] += len(r["unexplained"])
        usage.update({k: v for k, v in ex.usage.items() if isinstance(v, int)})
        per_filing.append({"cik": e["cik"], "company": e["company"], "form": e["form"], "period_end": e["period_end"],
                           "accession": e["accession"], "llm": score(gold, ex.positions), "rule": score(gold, rule_pred),
                           "llm_problems": ex.problems, "unexplained_facts": r["unexplained"],
                           "gold_uncertain_rows": sum(bool(x.get("uncertain")) for x in d["positions"])})
        s = per_filing[-1]
        print(f"{e['company'][:24]:24} {e['form']:4} 金标准 {s['llm']['gold']:>3} ｜ LLM 全对 {s['llm']['fc']:>3} 漏 {s['llm']['missed']} "
              f"多 {s['llm']['spurious']} ｜ 规则全对 {s['rule']['fc']:>3}")
    ciks = {e["cik"] for e in entries}
    scopes = {"all": None}
    if which == "test":
        scopes = {"8_companies": None, "6_companies": ciks - EXTENSION, "original_4": ciks - EXTENSION - ADDED}
    res = {"set": which, "commit": git("rev-parse", "HEAD"), "prompt_sha256": llm.prompt_hash(), "model": llm.MODEL,
           "effort": llm.EFFORT, "label_seal_sha256": SEAL_OF_LIST if which == "test" else None,
           "run_utc": f"{datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ}", "scopes": {}, "by_company": {},
           "reconciliation": dict(gate), "numbers_extracted": nums, "numbers_xbrl_confirmed": conf,
           "usage": dict(usage), "per_filing": per_filing}
    for name, sub in scopes.items():
        l, r = total(per_filing, "llm", sub), total(per_filing, "rule", sub)
        ratio = (1 - l["FC"]) / (1 - r["FC"]) if l["FC"] is not None and r["FC"] not in (None, 1) else None
        res["scopes"][name] = {"llm": l, "rule": r, "error_ratio": ratio,
                               "pass": bool(l["FC"] is not None and l["FC"] >= PASS_FC and ratio is not None
                                            and ratio <= PASS_RATIO)}
        print(f"[{name}] LLM FC {l['fc']}/{l['gold']} = {l['FC']:.3f}（召回 {l['matched']}/{l['gold']}，多 {l['spurious']}，"
              f"空申报 {l['empty_filings_correct']}）；规则 FC {r['fc']}/{r['gold']} = {r['FC']:.3f}；"
              f"错误率比值 {ratio if ratio is None else round(ratio, 3)}；通过线 {'过' if res['scopes'][name]['pass'] else '未过'}")
    for cik in sorted(ciks):
        l, r = total(per_filing, "llm", {cik}), total(per_filing, "rule", {cik})
        name = next(e["company"] for e in entries if e["cik"] == cik)
        res["by_company"][name] = {"llm": l, "rule": r}
        print(f"  {name[:28]:28} LLM {l['fc']:>3}/{l['gold']:<3} 规则 {r['fc']:>3}/{r['gold']:<3}")
    print(f"对账：归入 {gate['assigned']}，未解释 {gate['unexplained']}；抽取数字 {nums}，XBRL 印证 {conf}")
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(res, indent=1, ensure_ascii=False, sort_keys=True))
    print("已写出", out.relative_to(ROOT))


if __name__ == "__main__":
    main(sys.argv[1], "--unsealed" in sys.argv)
