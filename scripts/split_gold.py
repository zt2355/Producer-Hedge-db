"""按 PREREG.md 第 4 节拆分开发集与测试集公司，写出 gold/split.json。

规则：试点公司分为"原油套保公司"和"非套保公司"两组，各自按 cik 排序后用种子 20261014
洗牌，前一半（奇数时多一家）进开发集。"原油套保公司"的操作定义见 PREREG 附录 B：
最新一份 10-Q（2026-06-30）里原油套保 XBRL 事实数 > 0（只用数量，拆分前已算好，未看内容）。
"""
import csv
import json
import random
from pathlib import Path

SEED = 20261014
ROOT = Path(__file__).resolve().parents[1]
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
    assert not {c["cik"] for c in out["dev"]} & {c["cik"] for c in out["test"]}
    (ROOT / "gold" / "split.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    for k in ("dev", "test"):
        print(k, [(c["company"], "套保" if c["hedger"] else "非套保") for c in out[k]])


if __name__ == "__main__":
    main()
