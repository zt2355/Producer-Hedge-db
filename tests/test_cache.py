"""入库的模型原始响应缓存与发布的数据库一致：每份申报都有运行 0 的缓存，开发集金标准申报另有运行 1、2。"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / "llm_cache"


def runs_by_accession():
    out = {}
    for p in CACHE.glob("*.json"):
        acc, _, run = p.stem.rsplit("_", 2)
        out.setdefault(acc, set()).add(int(run[1:]))
    return out


def test_every_released_filing_has_a_cached_response():
    have = runs_by_accession()
    filings = list(csv.DictReader((ROOT / "output" / "filings.csv").open()))
    assert len(filings) == 230
    assert all(0 in have.get(f["accession"], ()) for f in filings)
    dev_gold = [e["accession"] for e in json.loads((ROOT / "gold" / "manifest.json").read_text()) if e["set"] == "dev"]
    assert all(have[a] == {0, 1, 2} for a in dev_gold)
    probe = list(csv.DictReader((ROOT / "output" / "history_probe_filings.csv").open()))
    assert len(probe) == 24 and all(0 in have.get(f["url"].split("/")[-2][:10] + "-" + f["url"].split("/")[-2][10:12]
                                                  + "-" + f["url"].split("/")[-2][12:], ()) for f in probe)
    assert sum(len(v) for v in have.values()) == 254 + 24 + 6      # 数据库 254 次，历史试探 24 次（附录 Q），年报试探 6 次（附录 T）
