from dataclasses import replace

from cqlhedge.match import pair, wrong_fields
from cqlhedge.schema import HedgePosition


def pos(**kw):
    p = HedgePosition(cik=1, accession="a", form="10-Q", period_end="2025-06-30", commodity="crude_oil",
                      instrument="swap", index="WTI", settle_start="2026-01", settle_end="2026-12",
                      volume_bpd=1000.0, volume_basis="per_day", swap_price=65.0)
    return replace(p, **kw)


def test_tolerances():
    assert wrong_fields(pos(), pos(swap_price=65.004, volume_bpd=1000.4)) == []
    assert wrong_fields(pos(), pos(swap_price=65.01)) == ["swap_price"]
    assert wrong_fields(pos(), pos(volume_bpd=1001.0)) == ["volume_bpd"]
    assert wrong_fields(pos(), pos(swap_price=None)) == ["swap_price"]


def test_duplicate_keys_pair_to_maximise_fully_correct():
    g = [pos(swap_price=60.0), pos(swap_price=70.0)]
    p = [pos(swap_price=70.0), pos(swap_price=60.0, volume_bpd=2000.0)]   # 顺序相反，其中一行量错
    pairs, miss, spur = pair(g, p)
    assert sorted(len(w) for _, _, w in pairs) == [0, 1] and not miss and not spur
    assert [w for a, _, w in pairs if a.swap_price == 60.0] == [["volume_bpd"]]


def test_unmatched_rows():
    pairs, miss, spur = pair([pos(), pos(instrument="two_way_collar")], [pos(), pos(index="BRENT")])
    assert len(pairs) == 1 and len(miss) == 1 and len(spur) == 1
