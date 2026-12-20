"""读产量（PREREG 附录 AB）：节选规则、换算、校验、两份标签的比对、调用流程。全部不联网、不调模型。"""
import json

import pytest

from cqlhedge import holdback, production as P

FILLER = [f"Paragraph {i} about leases, pipelines, and employees." for i in range(60)]
AFTER = [f"Sentence {i} about legal proceedings and properties." for i in range(60)]
TABLE = ["The following table sets forth our net production volumes:",
         "| 2007 @6 | 2006 @12 | 2005 @18",
         "| Oil (MBbls) @0 | 4,583 @6 | 4,120 @12 | 3,877 @18",
         "| Natural gas (MMcf) @0 | 50,100 @6 | 48,200 @12 | 47,000 @18"]


def year(value=4583, unit="mbbl", offset=0, **kw):
    y = dict(year_offset=offset, period_as_printed="2007", measure="production", includes_ngl=False,
             components=[dict(label_as_printed="Oil (MBbls)", value_as_printed=value, unit=unit)],
             source_section="Item 2", source_quote="Oil (MBbls) | 4,583")
    y.update(kw)
    return y


def doc(*years, **kw):
    d = dict(status="reported", evidence="", years=list(years) or [year()], notes="", uncertain=False,
             uncertain_reason="")
    d.update(kw)
    return d


def test_excerpt_keeps_the_production_table_and_drops_the_rest():
    ex = P.excerpt("\n".join(FILLER + TABLE + AFTER))
    assert "Oil (MBbls) @0 | 4,583" in ex and ex.startswith("[lines ")
    assert "Paragraph 0 " not in ex and "Paragraph 59 " in ex      # 只留命中行前后 WINDOW 行
    assert "Sentence 0 " in ex and "Sentence 59 " not in ex
    assert P.excerpt("\n".join(FILLER)) == ""


def test_excerpt_needs_a_production_word_and_a_barrel_unit_nearby():
    prices = ["Average realised prices:", "| Oil ($/Bbl) @0 | 71.20 @6"]          # 有单位，没有产量字样
    assert P.excerpt("\n".join(FILLER + prices + FILLER)) == ""
    no_unit = ["Production revenue:", "| Oil @0 | 4,583 @6"]                       # 有产量字样，没有桶的单位
    assert P.excerpt("\n".join(FILLER + no_unit + FILLER)) == ""
    assert P.excerpt("\n".join(FILLER + ["Net production:", "| Oil (MBbls) @0", "| Total @0 | 4,583 @6"] + FILLER))


def test_excerpt_column_markers_are_not_numbers_and_headings_count():
    heading = ["Production volumes by country:", "| Oil Volumes – b/d: @0", "| Total @0 | 237,431 @6"]
    assert "237,431" in P.excerpt("\n".join(FILLER + heading + FILLER))
    assert P.excerpt("\n".join(FILLER + ["Production:", "| Oil @0"] + FILLER)) == ""   # "@0" 不算数字，也没有单位


def test_excerpt_takes_a_sentence_and_a_filing_without_table_rows():
    prose = "Produced average oil and condensate volumes of 209.4 Mbbls/d in 2025."
    ex = P.excerpt("\n".join(FILLER + [prose] + FILLER + TABLE))
    assert prose in ex and "Paragraph 50 " not in ex.split(prose)[0][-400:]      # 句子只带前后两行
    cells = ["Average Net Production", "Crude oil (MBD)", "Consolidated Operations", "555", "692", "Total crude oil",
             "568", "705"]
    assert "568" in P.excerpt("\n".join(FILLER + cells + FILLER))                  # 一格一行、没有表格行


def test_excerpt_respects_the_size_cap(monkeypatch):
    monkeypatch.setattr(P, "MAX_CHARS", 2000)
    text = "\n".join((FILLER + TABLE) * 20)
    assert 0 < len(P.excerpt(text)) <= 2000 + 20 * 30


def test_conversion_is_done_by_code():
    assert P.fiscal_year_days("2007-12-31") == 365 and P.fiscal_year_days("2008-12-31") == 366
    assert P.fiscal_year_days("2009-06-30") == 365 and P.fiscal_year_days("2008-12-31", -1) == 365
    assert P.to_bpd(year(), "2007-12-31") == pytest.approx(4_583_000 / 365)
    assert P.to_bpd(year(93_197, "bbl_per_day"), "2025-12-31") == 93_197
    two = year(components=[dict(label_as_printed="US", value_as_printed=620, unit="mbbl_per_day"),
                           dict(label_as_printed="International", value_as_printed=108, unit="mbbl_per_day")])
    assert P.to_bpd(two, "2025-12-31") == 728_000


def test_check_catches_bad_records():
    assert P.check(doc()) == []
    assert P.check(doc(status="no_oil_production", years=[], evidence="No oil and gas operations.")) == []
    assert any("依据" in e for e in P.check(doc(status="not_disclosed", years=[])))
    assert any("不一致" in e for e in P.check(doc(status="no_oil_production", evidence="x")))
    assert any("原因" in e for e in P.check(doc(uncertain=True)))
    assert any("year_offset = 0" in e for e in P.check(doc(year(offset=-1))))
    assert any("两次" in e for e in P.check(doc(year(), year())))
    assert any("单位" in e for e in P.check(doc(year(unit="boe"))))
    mixed = year(components=[dict(label_as_printed="a", value_as_printed=1, unit="mbbl"),
                             dict(label_as_printed="b", value_as_printed=1, unit="bbl_per_day")])
    assert any("混用" in e for e in P.check(doc(mixed)))


def test_two_records_agree_on_value_not_on_form():
    daily = doc(year(12_556, "bbl_per_day"))                      # 4,583 MBbl / 365 = 12,556 桶/日
    assert P.agree(doc(), daily, "2007-12-31") == []
    assert P.agree(doc(), doc(year(4683)), "2007-12-31") == ["oil_bpd"]
    assert P.agree(doc(), doc(year(includes_ngl=True)), "2007-12-31") == ["includes_ngl"]
    none = doc(status="no_oil_production", years=[], evidence="x")
    assert P.agree(doc(), none, "2007-12-31") == ["status"] and P.agree(none, none, "2007-12-31") == []


def test_request_carries_rules_but_not_labeller_tooling():
    entry = dict(company="X", form="10-K", period_end="2007-12-31", accession="a")
    req = P.build_request(entry, "\n".join(FILLER + TABLE + AFTER))
    assert "Daily before annual" in req["system"] and "gold_view.py" not in req["system"]
    assert 'content="excerpts"' in req["messages"][0]["content"] and "Paragraph 0 " not in req["messages"][0]["content"]
    assert "Paragraph 0 " in P.build_request(entry, "\n".join(FILLER + TABLE), whole=True)["messages"][0]["content"]
    assert len(P.prompt_hash()) == 64


class FakeClient:
    """按顺序吐出预先写好的输出，记录每次请求；用来测"节选不够就整份重送"的流程。"""

    def __init__(self, outputs):
        self.outputs, self.requests, self.messages = list(outputs), [], self

    def stream(self, **req):
        self.requests.append(req)
        return self

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def get_final_message(self):
        out = self.outputs.pop(0)
        return type("M", (), {"to_dict": lambda s: {"stop_reason": "end_turn", "usage": {"input_tokens": 1},
                                                    "content": [{"type": "text", "text": json.dumps(out)}]}})()


def test_read_falls_back_to_the_whole_filing(tmp_path, monkeypatch):
    monkeypatch.setattr(P, "CACHE", tmp_path)
    entry = dict(company="X", form="10-K", period_end="2007-12-31", accession="0000000000-08-000001")
    text = "\n".join(FILLER + TABLE + FILLER)
    miss = doc(status="not_disclosed", years=[], evidence="not in the passages", table_not_in_excerpt=True)
    hit = doc(table_not_in_excerpt=False)
    cl = FakeClient([miss, hit])
    out = P.read(entry, text, cl=cl)
    assert out["sent"] == "whole" and out["problems"] == [] and len(cl.requests) == 2
    assert 'content="whole"' in cl.requests[1]["messages"][0]["content"]
    assert P.read(entry, text, offline=True)["status"] == "reported"          # 第二次全部来自缓存
    assert P.read(entry, "\n".join(FILLER), cl=FakeClient([hit]))["sent"] == "whole"   # 节选为空，直接整份


def test_gold_filings_are_held_back_from_the_reader(tmp_path, monkeypatch):
    monkeypatch.setattr(P, "CACHE", tmp_path)
    acc = next(iter(holdback.held_back()), None)
    if acc is None:
        pytest.skip("金标准已全部开封或放行")
    with pytest.raises(AssertionError):
        P.read(dict(company="X", form="10-K", period_end="2007-12-31", accession=acc), "\n".join(TABLE),
               cl=FakeClient([]))
