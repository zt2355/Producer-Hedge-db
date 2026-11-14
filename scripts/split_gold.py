"""按 PREREG.md 第 4 节拆分开发集与测试集公司，写出 gold/split.json。

规则：试点公司分为"原油套保公司"和"非套保公司"两组，各自按 cik 排序后用种子 20261014
洗牌，前一半（奇数时多一家）进开发集。"原油套保公司"的操作定义见 PREREG 附录 B：
最新一份 10-Q（2026-06-30）里原油套保 XBRL 事实数 > 0（只用数量，拆分前已算好，未看内容）。

2026-11-13 补漏（PREREG 附录 D）：10-14 的洗牌结果不动；候选池漏掉的公司不参与洗牌，
直接追加到测试集，并标注 added。
"""
import csv
import json
import random
from pathlib import Path

SEED = 20261014
ROOT = Path(__file__).resolve().parents[1]
ADDED = "2026-11-13"   # 附录 D：漏筛公司的追加日期
ORIGINAL = {"dev": [732834, 1539838, 1486159, 1658566, 1090012, 821189],
            "test": [797468, 1520006, 893538, 1792580]}   # 10-14 的拆分结果，追加时不得改变
EXTENSION = [1609253, 1866175]   # California Resources、Crescent（附录 H）
GOLD_FILINGS = {"dev": ("10-K", "2024-12-31", "10-Q", "2025-06-30"),
                "test": ("10-K", "2025-12-31", "10-Q", "2026-06-30")}


def split(group):
    group = sorted(group, key=lambda r: int(r["cik"]))
    random.Random(SEED).shuffle(group)
    k = (len(group) + 1) // 2
    return group[:k], group[k:]


def main():
    pilot = list(csv.DictReader((ROOT / "universe" / "pilot_2026-10-14.csv").open()))
    assert len(pilot) == 10, len(pilot)
    hedgers = [r for r in pilot if int(r["crude_hedge_facts_latest_10q"]) > 0]
    others = [r for r in pilot if int(r["crude_hedge_facts_latest_10q"]) == 0]
    dev_h, test_h = split(hedgers)
    dev_o, test_o = split(others)
    out = {
        "seed": SEED,
        "gold_filings": {k: [{"form": v[0], "period_end": v[1]}, {"form": v[2], "period_end": v[3]}]
                         for k, v in GOLD_FILINGS.items()},
        "dev": [{"cik": int(r["cik"]), "company": r["company"], "hedger": r in hedgers}
                for r in dev_h + dev_o],
        "test": [{"cik": int(r["cik"]), "company": r["company"], "hedger": r in hedgers}
                 for r in test_h + test_o],
    }
    assert {k: [c["cik"] for c in out[k]] for k in ("dev", "test")} == ORIGINAL, "10-14 的拆分结果变了"

    # 附录 D：漏筛公司直接追加到测试集（不洗牌）
    audit = {r["cik"]: r for r in csv.DictReader((ROOT / "universe" / f"audit_{ADDED}.csv").open())}
    for r in csv.DictReader((ROOT / "universe" / f"production_manual_additions_{ADDED}.csv").open()):
        a = audit[r["cik"]]
        assert a["has_latest_10q"] == "True" and float(a["revenue_cy2025"]) >= 1e9, r["company"]
        out["test"].append({"cik": int(r["cik"]), "company": r["company"],
                            "hedger": int(a["crude_hedge_facts_latest_10q"]) > 0, "added": ADDED})
    # 附录 H：测试集扩充，取产量排名紧随试点之后的公司（第 13、14 名），同样不洗牌、直接进测试集
    cand = {r["cik"]: r for r in csv.DictReader((ROOT / "universe" / "candidates_2026-10-14.csv").open())}
    for cik in EXTENSION:
        r = cand[str(cik)]
        out["test"].append({"cik": cik, "company": r["company"],
                            "hedger": int(r["crude_hedge_facts_latest_10q"]) > 0, "added": ADDED,
                            "reason": "test-set extension (Appendix H)"})
    assert not {c["cik"] for c in out["dev"]} & {c["cik"] for c in out["test"]}
    assert len(out["dev"]) + len(out["test"]) == 14
    (ROOT / "gold" / "split.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    for k in ("dev", "test"):
        print(k, [(c["company"], "套保" if c["hedger"] else "非套保") for c in out[k]])


if __name__ == "__main__":
    main()
