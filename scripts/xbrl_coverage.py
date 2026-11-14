"""金标准里的数字有多少带 XBRL 标签（PREREG 附录 E"XBRL coverage"）。

对每份金标准申报：把每个金标准行的量和各价格，与该申报 XBRL 实例里的数值比对
（允许千倍的单位差）。分两档：在"套保事实"（xbrl.hedge_facts）里找到；在任意事实里找到。
默认只算开发集。测试集只在开封时用 --test 运行，且只打印计数。

用法：python3 scripts/xbrl_coverage.py [--test]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge.edgar import fetch, filings, instance_url  # noqa: E402
from cqlhedge.gold import label_path, manifest  # noqa: E402
from cqlhedge.xbrl import hedge_facts, parse_instance  # noqa: E402

PRICES = ("swap_price", "sub_floor_price", "floor_price", "ceiling_price", "differential", "deferred_premium")


def values(facts):
    out = set()
    for f in facts:
        if isinstance(f.value, (int, float)):
            for k in (1, 1e3, 1e-3):
                out.add(round(abs(f.value) * k, 4))
    return out


def main(which):
    tot = [0, 0, 0, 0]
    for n, e in enumerate(manifest()):
        if e["set"] != which:
            continue
        d = json.loads(label_path(e).read_text())
        f = next(x for x in filings(e["cik"]) if x["accession"] == e["accession"])
        facts = parse_instance(fetch(instance_url(f)))
        hv, av = values(hedge_facts(facts)), values(facts)
        nums = [round(abs(r[k]), 4) for r in d["positions"] for k in ("volume_as_printed", *PRICES)
                if r.get(k) is not None]
        rows_full = sum(all(round(abs(r[k]), 4) in hv for k in ("volume_as_printed", *PRICES) if r.get(k) is not None)
                        for r in d["positions"])
        c = [len(nums), sum(v in hv for v in nums), sum(v in av for v in nums), rows_full]
        tot = [a + b for a, b in zip(tot, c)]
        print(f"{n:>2} {e['company'][:24]:24} {e['form']:4} 行 {len(d['positions']):>3}（全部数字都有套保标签的 {rows_full:>3} 行）"
              f"  数字 {c[0]:>3}：套保事实里 {c[1]:>3}，任意事实里 {c[2]:>3}")
    print(f"合计：数字 {tot[0]}，套保事实里 {tot[1]}（{tot[1] / max(tot[0], 1):.0%}），"
          f"任意事实里 {tot[2]}（{tot[2] / max(tot[0], 1):.0%}）；全部数字都有套保标签的行 {tot[3]}")


if __name__ == "__main__":
    main("test" if "--test" in sys.argv else "dev")
