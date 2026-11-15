"""按 PREREG.md 第 5 节给一种抽取方法打分：召回、精确、逐字段准确率、完全正确率 FC。

用法：python3 scripts/evaluate.py rule [--detail]             规则基准，开发集
      python3 scripts/evaluate.py llm [--run K] [--detail]   LLM 抽取，开发集；只读 data/llm_cache/，不调用接口
测试集只在开封时评估一次（PREREG 第 6 节）；本脚本目前拒绝评估测试集。
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge import llm, rulebase  # noqa: E402
from cqlhedge.edgar import fetch, filings, instance_url  # noqa: E402
from cqlhedge.gold import label_path, manifest, to_position  # noqa: E402
from cqlhedge.match import pair  # noqa: E402
from cqlhedge.schema import EVALUATED  # noqa: E402
from cqlhedge.xbrl import parse_instance  # noqa: E402


def predict_rule(e):
    f = next(x for x in filings(e["cik"]) if x["accession"] == e["accession"])
    return rulebase.positions(parse_instance(fetch(instance_url(f))), e)


def predict_llm(e, run):
    ex = llm.extract(e, run, offline=True)
    return ex.positions, [{"dims": "", "reason": p} for p in ex.problems]


def main(method, detail, run=0):
    assert method in ("rule", "llm"), "方法只有 rule 和 llm"
    tot, wrong = Counter(), Counter()
    for n, e in enumerate(manifest()):
        if e["set"] != "dev":
            continue
        d = json.loads(label_path(e).read_text())
        gold = [to_position(d, r) for r in d["positions"]]
        pred, unmatched = predict_rule(e) if method == "rule" else predict_llm(e, run)
        pairs, miss, spur = pair(gold, pred)
        fc = sum(1 for _, _, w in pairs if not w)
        tot.update(gold=len(gold), pred=len(pred), matched=len(pairs), fc=fc, unmatched_groups=len(unmatched),
                   empty_ok=int(not gold and not pred), empty=int(not gold))
        for _, _, w in pairs:
            wrong.update(w)
        print(f"{n:>2} {e['company'][:22]:22} {e['form']:4} 金标准 {len(gold):>3} 预测 {len(pred):>3} "
              f"配上 {len(pairs):>3} 完全正确 {fc:>3} 漏 {len(miss):>3} 多 {len(spur):>3} 未映射分组 {len(unmatched)}")
        if detail:
            for g, p, w in pairs:
                if w:
                    print("      字段错", g.key()[1:], {f: (getattr(g, f), getattr(p, f)) for f in w})
            for g in miss:
                print("      漏  ", g.key()[1:], round(g.volume_bpd), "期后" if g.subsequent_event else "")
            for p in spur:
                print("      多  ", p.key()[1:], round(p.volume_bpd), p.notes[:70])
            for u in unmatched:
                print("      未映射", u["dims"][:80], "|", u["reason"][:60])
    g, m = tot["gold"], tot["matched"]
    print(f"\n开发集合计：金标准 {g} 行，预测 {tot['pred']} 行，配上 {m}")
    print(f"  召回 {m / g:.3f}  精确 {m / max(tot['pred'], 1):.3f}  完全正确率 FC = {tot['fc']}/{g} = {tot['fc'] / g:.3f}")
    print(f"  空申报判对 {tot['empty_ok']}/{tot['empty']}")
    print("  配上的行里各字段准确率：" + "，".join(f"{f} {1 - wrong[f] / max(m, 1):.2f}" for f in EVALUATED
                                              if f not in ("instrument", "index", "settle_start", "settle_end")))


if __name__ == "__main__":
    main(sys.argv[1], "--detail" in sys.argv,
         int(sys.argv[sys.argv.index("--run") + 1]) if "--run" in sys.argv else 0)
