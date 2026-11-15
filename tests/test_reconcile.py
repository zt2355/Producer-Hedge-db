from cqlhedge.reconcile import reconcile
from cqlhedge.schema import HedgePosition
from cqlhedge.xbrl import Fact


def fact(concept, value, unit, member, end="2025-06-30"):
    return Fact(f"us-gaap:{concept}", value, unit, None, "c", None, end, (("ax", f"co:{member}"),))


def test_each_fact_lands_in_one_bucket():
    row = HedgePosition(cik=1, accession="a", form="10-Q", period_end="2025-06-30", commodity="crude_oil",
                        instrument="swap", index="WTI", settle_start="2025-07", settle_end="2025-09",
                        volume_bpd=43000.0, volume_basis="per_day", volume_as_printed=43000.0, swap_price=70.5)
    facts = [
        fact("DerivativeNonmonetaryNotionalAmountVolume", 3956000.0, "utr:bbl", "CrudeOilSwapQ3Member"),  # 43,000 × 92 天
        fact("DerivativeSwapTypeAverageFixedPrice", 70.5, "iso4217:USD/utr:bbl", "CrudeOilSwapQ3Member"),
        fact("DerivativeCapPrice", 0.0, "iso4217:USD/utr:bbl", "CrudeOilSwapQ3Member"),
        fact("DerivativeSwapTypeAverageFixedPrice", 66.0, "iso4217:USD/utr:bbl", "CrudeOilSwapQ4Member"),
        fact("DerivativeNonmonetaryNotionalAmountVolume", 1000.0, "utr:bbl", "CrudeOilSwapQ4Member", "2024-12-31"),
        fact("DerivativeSwapTypeAverageFixedPrice", 3.07, "iso4217:USD/utr:MMBTU", "NaturalGasSwapMember"),
    ]
    r = reconcile(facts, [row], "2025-06-30")
    assert (r["assigned"], r["zero"], r["prior_period"], r["out_of_scope"]) == (2, 1, 1, 1)
    assert [u["value"] for u in r["unexplained"]] == [66.0]
