from cqlhedge.gold import check, to_position
from cqlhedge.htmltext import linearize

HTML = """<html><head><title>x</title></head><body><ix:header><ix:hidden>SECRET</ix:hidden></ix:header>
<p>At September 30, 2025, the Company had:</p>
<table><tr><td colspan="3">Settlement</td><td></td><td colspan="3">Floor</td><td colspan="3">Ceiling</td></tr>
<tr><td colspan="3">2026</td><td></td><td>$</td><td>65.00</td><td></td><td>$</td><td>76.05</td><td>)</td></tr></table>
</body></html>"""


def test_linearize_rows_columns_and_hidden_block():
    assert linearize(HTML) == ["At September 30, 2025, the Company had:", "| Settlement | Floor | Ceiling",
                               "| 2026 | 65.00 | 76.05)"]
    assert linearize(HTML, cols=True)[1:] == ["| Settlement @0 | Floor @4 | Ceiling @7",
                                              "| 2026 @0 | 65.00 @5 | 76.05) @8"]


def doc(**row):
    r = dict(instrument="swap", index="WTI", settle_start="2026-01", settle_end="2026-12",
             volume_as_printed=1_548_000, volume_basis="total", swap_price=66.42, uncertain=False,
             source_quote="Crude oil | 2026 | Fixed price swaps | 1,548,000 | Bbls | 66.42",
             source_locations=["Note 6"])
    r.update(row)
    return dict(cik=1, company="c", set="dev", form="10-Q", period_end="2025-09-30", accession="a", url="u",
                labeller="t", labelled_on="2026-11-13", table_as_of="2025-09-30", no_crude_positions=False,
                no_position_evidence="", labeller_notes="", positions=[r])


def test_volume_bpd_is_computed_by_code():
    d = doc()
    assert check(d) == []
    assert round(to_position(d, d["positions"][0]).volume_bpd) == 4241   # 1,548,000 / 365
    assert to_position(doc(volume_basis="per_day"), doc(volume_basis="per_day")["positions"][0]).volume_bpd == 1_548_000
    assert any("volume_bpd" in e for e in check(doc(volume_bpd=4241.0)))


def test_check_catches_schema_and_label_errors():
    assert any("swap 不应有 floor_price" in e for e in check(doc(floor_price=60.0)))
    assert any("原因" in e for e in check(doc(uncertain=True)))
    assert any("出处" in e for e in check(doc(source_quote="")))
    empty = doc()
    empty["positions"] = []
    assert any("no_crude_positions" in e for e in check(empty))
    empty["no_crude_positions"] = True
    assert any("依据" in e for e in check(empty))
