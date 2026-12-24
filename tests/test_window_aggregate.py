"""scripts/window_aggregate.py：快照口径、按结算年份拆分、offsetting 行的两种处理、一主体一份申报。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import window_aggregate as wa  # noqa: E402


def row(**kw):
    base = {"accession": "a1", "commodity": "crude_oil", "instrument": "swap", "index": "WTI", "status": "open",
            "subsequent_event": "False", "settle_start": "2022-07", "settle_end": "2022-12", "volume_bpd": "1000"}
    return {**base, **kw}


F = {"cik": "1", "accession": "a1", "period_end": "2022-06-30", "table_as_of": ""}


def test_split_by_settlement_year_and_origin():
    ps = [row(settle_start="2022-01", settle_end="2023-12")]
    b = wa.filing_barrels(F, ps, "end", "as_fixed")
    assert b == {2022: 1000 * 184, 2023: 1000 * 365}          # 6 月 30 日及以前的结算日不计


def test_latest_counts_subsequent_rows_from_the_later_date():
    f = {**F, "table_as_of": "2022-07-29"}
    ps = [row(), row(subsequent_event="True", volume_bpd="500")]
    assert wa.filing_barrels(f, ps, "end", "as_fixed") == {2022: 1000 * 184}
    assert wa.filing_barrels(f, ps, "latest", "as_fixed") == {2022: 1500 * (2 + 153)}   # 7 月 30、31 日加 8–12 月


def test_out_of_scope_rows_are_left_out():
    ps = [row(instrument="basis_swap", index="WTI_MIDLAND"), row(instrument="sold_call"), row(commodity="natural_gas"),
          row(index="NYMEX_ROLL"), row(status="closed"), row(instrument="swaption_or_extendable")]
    assert wa.filing_barrels(F, ps, "latest", "as_fixed") == {}


def test_offsetting_rows_net_only_under_the_netted_treatment():
    ps = [row(settle_start="2022-10", volume_bpd="87000"), row(settle_start="2022-10", volume_bpd="87000", status="offsetting"),
          row(settle_start="2022-07", settle_end="2022-09", volume_bpd="140000")]
    assert wa.filing_barrels(F, ps, "end", "as_fixed") == {2022: 87000 * 92 + 140000 * 92}
    assert wa.filing_barrels(F, ps, "end", "netted") == {2022: 140000 * 92}


def test_netting_stays_within_class_and_index_and_never_goes_negative():
    ps = [row(volume_bpd="1000"), row(index="BRENT", volume_bpd="5000", status="offsetting"),
          row(instrument="purchased_put", volume_bpd="300"), row(instrument="put_spread", volume_bpd="900", status="offsetting")]
    assert wa.filing_barrels(F, ps, "end", "netted") == {2022: 1000 * 184}      # 布伦特的冲抵不碰 WTI；看跌类净到零为止


def test_one_filing_per_registrant_prefers_the_quarter_end():
    fs = [{"cik": "1", "accession": "nov", "period_end": "2015-11-30"}, {"cik": "1", "accession": "dec", "period_end": "2015-12-31"},
          {"cik": "2", "accession": "x", "period_end": "2015-12-31"}]
    assert sorted(f["accession"] for f in wa.one_per_registrant(fs, "2015Q4")) == ["dec", "x"]


def test_aggregate_adds_filings_and_respects_the_subset():
    fs = [F, {"cik": "2", "accession": "a2", "period_end": "2022-06-30", "table_as_of": ""}]
    ps = [row(), row(accession="a2", volume_bpd="2000", settle_start="2023-01", settle_end="2023-12")]
    rows = wa.aggregate("2022Q2", fs, ps)
    got = {(r["variant"], r["treatment"], r["settlement_year"]): r["barrels"] for r in rows}
    assert got[("end", "as_fixed", 2022)] == 1000 * 184 and got[("latest", "netted", 2023)] == 2000 * 365
    assert {r["years_ahead"] for r in rows} == {0, 1} and rows[0]["filings"] == 2 and rows[0]["filings_with_hedges"] == 2
    only = wa.aggregate("2022Q2", fs, ps, keep={"2"})
    assert {r["settlement_year"] for r in only} == {2023} and only[0]["filings"] == 1
