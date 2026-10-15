from dataclasses import replace

from cqlhedge.schema import HedgePosition, month_days, total_to_bpd, validate


def base(**kw):
    p = HedgePosition(cik=1, accession="a", form="10-Q", period_end="2025-09-30",
                      commodity="crude_oil", instrument="three_way_collar", index="WTI",
                      settle_start="2026-01", settle_end="2026-12", volume_bpd=11589.0,
                      volume_basis="total", sub_floor_price=51.07, floor_price=65.80,
                      ceiling_price=77.51)
    return replace(p, **kw)


def test_valid_three_way_collar():
    assert validate(base()) == []


def test_price_order_and_required_fields():
    assert "卖出看跌价须低于买入看跌价" in validate(base(sub_floor_price=70.0))
    assert "下限须低于上限" in validate(base(ceiling_price=60.0))
    assert "three_way_collar 缺 sub_floor_price" in validate(base(sub_floor_price=None))
    assert "three_way_collar 不应有 swap_price" in validate(base(swap_price=60.0))


def test_open_position_must_settle_after_period_end():
    assert "未平仓头寸的结算期必须晚于报告期末" in validate(base(settle_start="2025-07", settle_end="2025-09"))
    assert validate(base(settle_start="2025-07", settle_end="2025-09", status="closed")) == []


def test_enums_and_month_format():
    assert any("instrument" in e for e in validate(base(instrument="fence")))
    assert any("settle_end" in e for e in validate(base(settle_end="2026-13")))


def test_roll_swap_index():
    p = base(instrument="roll_swap", index="WTI", sub_floor_price=None, floor_price=None,
             ceiling_price=None, differential=0.95)
    assert "roll_swap 的基准应为 NYMEX_ROLL" in validate(p)
    assert validate(replace(p, index="NYMEX_ROLL")) == []


def test_total_to_bpd_uses_calendar_days():
    # Chord 2025-09-30 10-Q：2026 年三向领口 4,230,000 桶
    assert month_days("2026-01", "2026-12") == 365
    assert round(total_to_bpd(4_230_000, "2026-01", "2026-12")) == 11589
    # "2025" 在 9 月末的申报里指剩余的 10–12 月，共 92 天
    assert month_days("2025-10", "2025-12") == 92
    assert month_days("2028-02", "2028-02") == 29
