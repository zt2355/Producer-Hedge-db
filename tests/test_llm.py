"""LLM 抽取的离线测试：用假客户端，不调用接口。"""
import json

import pytest

from cqlhedge import llm

ENTRY = {"cik": 1, "company": "Test Co", "set": "dev", "form": "10-Q", "period_end": "2025-06-30",
         "accession": "0000000001-25-000001", "url": "https://example.invalid/x.htm"}
ROW = {"instrument": "swap", "index": "WTI", "settle_start": "2025-07", "settle_end": "2025-12",
       "volume_as_printed": 1840000, "volume_basis": "total", "swap_price": 70.5, "floor_price": None,
       "sub_floor_price": None, "ceiling_price": None, "differential": None, "deferred_premium": None,
       "status": "open", "subsequent_event": False, "instrument_as_printed": "Swaps",
       "index_as_printed": "NYMEX WTI", "settle_as_printed": "2025", "index_reference": "",
       "source_locations": ["Note 5"], "source_quote": "2025 | 1,840,000 | 70.50", "notes": "",
       "uncertain": False, "uncertain_reason": ""}


def doc(rows):
    return {"table_as_of": "2025-06-30", "labeller_notes": "", "file_uncertain": False,
            "file_uncertain_reason": "", "no_crude_positions": not rows, "no_position_evidence": "",
            "positions": rows}


class FakeClient:
    """模仿 client.messages.stream(...) 的上下文管理器；记录调用次数。"""
    def __init__(self, out, stop="end_turn"):
        self.calls, self.out, self.stop, self.messages = 0, out, stop, self

    def stream(self, **req):
        self.calls += 1
        self.req = req
        return self

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def get_final_message(self):
        return self

    def to_dict(self):
        return {"stop_reason": self.stop, "usage": {"input_tokens": 1000, "output_tokens": 100},
                "content": [{"type": "thinking", "thinking": ""}, {"type": "text", "text": json.dumps(self.out)}]}


@pytest.fixture(autouse=True)
def tmp_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(llm, "CACHE", tmp_path)


def test_system_prompt_has_rules_but_not_dev_hints():
    s = llm.system_prompt()
    assert "## Settlement period rules" in s and "## Rulings added after dev labelling" in s
    assert "Known disclosure patterns" not in s and "gold_view.py N" not in s
    assert llm.SCHEMA["properties"]["positions"]["items"]["additionalProperties"] is False


def test_extract_converts_and_caches():
    cl = FakeClient(doc([ROW]))
    ex = llm.extract(ENTRY, text="| 2025 @0 | 1,840,000 @2 | 70.50 @4", cl=cl)
    assert cl.calls == 1 and not ex.cached and not ex.problems
    p = ex.positions[0]
    assert p.extraction_method == "llm" and p.swap_price == 70.5 and p.floor_price is None
    assert p.volume_bpd == pytest.approx(1840000 / 184)
    assert cl.req["model"] == "claude-opus-5-5" and "temperature" not in cl.req
    again = llm.extract(ENTRY, text="| 2025 @0 | 1,840,000 @2 | 70.50 @4", cl=cl)
    assert cl.calls == 1 and again.cached and again.positions == ex.positions      # 从缓存重跑逐位一致
    llm.extract(ENTRY, run=1, text="| 2025 @0 | 1,840,000 @2 | 70.50 @4", cl=cl)
    assert cl.calls == 2                                                            # 新的运行编号是独立调用


def test_offline_never_calls_and_test_set_is_refused():
    cl = FakeClient(doc([]))
    with pytest.raises(FileNotFoundError):
        llm.extract(ENTRY, text="x", cl=cl, offline=True)
    with pytest.raises(AssertionError):
        llm.extract({**ENTRY, "set": "test"}, text="x", cl=cl)
    assert cl.calls == 0


def test_problems_are_reported_not_hidden():
    bad_dates = {**ROW, "settle_start": "2025", "settle_end": "2025"}
    settled = {**ROW, "settle_start": "2025-01", "settle_end": "2025-06"}     # 未平仓却已结算完
    ex = llm.extract(ENTRY, text="x", cl=FakeClient(doc([bad_dates, settled, ROW])))
    assert len(ex.positions) == 2 and ex.rows == [1, 2] and len(ex.problems) == 2
    with pytest.raises(RuntimeError):
        llm.extract(ENTRY, run=5, text="x", cl=FakeClient(doc([]), stop="max_tokens"))


def test_xbrl_confirmation_and_cost():
    hv = llm.hedge_values([type("F", (), {"value": v})() for v in (1840.0, 70.5)])
    assert llm.xbrl_confirmed(ROW, hv) == {"volume_as_printed": True, "swap_price": True}
    assert llm.cost_usd({"input_tokens": 1_000_000, "output_tokens": 100_000}) == pytest.approx(6.0)
