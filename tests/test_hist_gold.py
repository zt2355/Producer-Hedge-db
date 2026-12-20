"""老年报金标准（PREREG 附录 AA）：抽样可复现，金标准申报被隔离，备用集不对标注入口开放。"""
import csv
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from cqlhedge import holdback  # noqa: E402
from cqlhedge.gold import GOLD, manifest  # noqa: E402


def test_manifest_has_the_sample_and_nothing_else_changed():
    man = manifest()
    assert [e["set"] for e in man[:28]].count("dev") == 12 and [e["set"] for e in man[:28]].count("test") == 16
    hist = [e for e in man if e["set"].startswith("hist")]
    assert man[28:] == hist and len(hist) == 27
    assert sum(e["set"] == "hist" for e in hist) == 18
    assert len({e["cik"] for e in hist}) == 27 and len({e["accession"] for e in man}) == len(man)
    listed = list(csv.DictReader((GOLD / "hist_sample_2026-12-20.csv").open()))
    assert [r["accession"] for r in listed] == [e["accession"] for e in hist]
    assert all(sum(r["era"] == k and r["set"] == s for r in listed) == n
               for k in "ABC" for s, n in (("hist", 6), ("hist_reserve", 3)))


def test_the_draw_reproduces_from_the_pool_files():
    data = ROOT / "data" / "llm_cache"
    if not (ROOT / "results" / "annual_report_sizes.csv").exists() or not data.exists():
        pytest.skip("缺抽样框的输入文件")
    import hist_gold_sample as h
    rows, _ = h.frame()
    hist = {e["accession"]: e for e in manifest() if e["set"].startswith("hist")}
    # 开封之后这些申报会有模型缓存、从抽样框里消失，那时不再重抽，只核对抽样记录
    if any(a in h.cached_accessions() for a in hist):
        pytest.skip("金标准申报已有模型响应；抽样记录以 gold/hist_sample_*.csv 为准")
    assert {r["accession"]: h.entry(r) for r in h.draw(rows)} == hist


def test_gold_filings_are_held_back_until_markers_exist(tmp_path, monkeypatch):
    held = holdback.held_back()
    expect = {e["accession"] for e in manifest()
              if e["set"] in holdback.MARKER and not (GOLD / holdback.MARKER[e["set"]]).exists()}
    assert set(held) == expect
    monkeypatch.setattr(holdback, "GOLD", tmp_path)
    assert len(holdback.held_back()) == 27
    with pytest.raises(AssertionError):
        holdback.assert_free(next(e["accession"] for e in manifest() if e["set"] == "hist"))
    holdback.assert_free(next(e["accession"] for e in manifest() if e["set"] == "dev"))
    (tmp_path / "hist_opened.json").write_text("{}")
    assert set(holdback.held_back().values()) == {"hist_reserve"}


def test_viewer_refuses_reserve_filings():
    if (GOLD / "hist_reserve_released").exists():
        pytest.skip("备用集已放行")
    n = next(i for i, e in enumerate(manifest()) if e["set"] == "hist_reserve")
    before = (GOLD / "access_log.csv").read_text()
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "gold_view.py"), str(n), "find", "x"],
                       env={"GOLD_VIEWER": "test", "PATH": ""}, capture_output=True, text=True)
    assert r.returncode != 0 and "hist_reserve" in r.stderr
    assert (GOLD / "access_log.csv").read_text() == before
