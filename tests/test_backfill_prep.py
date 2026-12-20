"""回溯准备脚本里不联网的部分：申报索引页的文件表、申报号还原、校准用的最小二乘。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import backfill_cost_estimate as cost  # noqa: E402
import size_annual_reports as size  # noqa: E402

INDEX = """
<table class="tableFile" summary="Document Format Files">
<tr><th scope="col">Seq</th><th scope="col">Description</th><th scope="col">Document</th><th scope="col">Type</th><th scope="col">Size</th></tr>
<tr><td scope="row">1</td><td scope="row">ANNUAL REPORT</td>
 <td scope="row"><a href="/ix?doc=/Archives/edgar/data/1/000000000107000001/form10k.htm">form10k.htm</a> &nbsp; iXBRL</td>
 <td scope="row">10-K</td><td scope="row">1234567</td></tr>
<tr class="evenRow"><td scope="row">2</td><td scope="row">ANNUAL REPORT TO SHAREHOLDERS</td>
 <td scope="row"><a href="/Archives/edgar/data/1/000000000107000001/ex13.htm">ex13.htm</a></td>
 <td scope="row">EX-13</td><td scope="row">765432</td></tr>
<tr><td scope="row">&nbsp;</td><td scope="row">Complete submission text file</td>
 <td scope="row"><a href="/Archives/edgar/data/1/000000000107000001/0000000001-07-000001.txt">0000000001-07-000001.txt</a></td>
 <td scope="row">&nbsp;</td><td scope="row">2100000</td></tr>
</table>
"""


def test_index_documents_reads_name_type_and_size():
    docs = size.index_documents(INDEX)
    assert [(d["seq"], d["name"], d["type"], d["bytes"]) for d in docs] == [
        (1, "form10k.htm", "10-K", 1234567), (2, "ex13.htm", "EX-13", 765432)]


def test_subsidiary_and_reduced_disclosure_patterns():
    text = ("Beta Petroleum, Inc. is a wholly-owned subsidiary of Alpha Oil Corporation, and meets the conditions "
            "for the reduced disclosure format.")
    assert size.SUBSIDIARY.search(text).group(1) == "Alpha Oil Corporation"
    assert size.REDUCED.search(text)
    assert not size.SUBSIDIARY.search("we have several wholly-owned subsidiaries")


def test_accession_from_url():
    url = "https://www.sec.gov/Archives/edgar/data/1038357/000103835709000008/pxd10k082.htm"
    assert cost.accession_from_url(url) == "0001038357-09-000008"


def test_fit_recovers_a_straight_line():
    rows = [{"chars": c, "input_tokens": 12000 + c / 2.5} for c in (100_000, 300_000, 800_000)]
    base, chars_per_token = cost.fit(rows)
    assert abs(base - 12000) < 1e-6 and abs(chars_per_token - 2.5) < 1e-9
    assert abs(cost.usd(1e6, 1e5) - 6.0) < 1e-9      # 100 万输入加 10 万输出，按现行标准价


def test_acceptance_failure_verdict():
    import explain_acceptance_failures as e

    busy = {"accepted_same_day_after_1730": "15", "latest_same_day_acceptance": "17:41:58"}
    assert e.verdict("2011-02-25T17:41:06-05:00", busy, 5, 5)[0] == "explained"
    # 同伴不够 10 份
    quiet = {"accepted_same_day_after_1730": "4", "latest_same_day_acceptance": "17:45:00"}
    assert e.verdict("2020-08-06T17:41:06-04:00", quiet, 5, 5)[0] == "unexplained"
    assert e.verdict("2011-02-25T17:41:06-05:00", {**busy, "accepted_same_day_after_1730": "10"}, 5, 5)[0] == "unexplained"
    assert e.verdict("2011-02-25T17:41:06-05:00", {**busy, "accepted_same_day_after_1730": "11"}, 5, 5)[0] == "explained"
    # 它自己就是当天最晚的一份
    assert e.verdict("2011-02-25T17:41:58-05:00", busy, 5, 5)[0] == "unexplained"
    # 这家公司别的年报也有没过的，或者没有别的年报可比
    assert e.verdict("2011-02-25T17:41:06-05:00", busy, 5, 4)[0] == "unexplained"
    assert e.verdict("2011-02-25T17:41:06-05:00", busy, 0, 0)[0] == "unexplained"
    # 申报日没审计过
    assert e.verdict("2011-02-25T17:41:06-05:00", None, 5, 5)[0] == "unexplained"
    # DQ-16 的那份 10-Q：2020-07-30，当天 81 份在 17:30 之后接收，最晚 19:17:47
    outage = {"accepted_same_day_after_1730": "81", "latest_same_day_acceptance": "19:17:47"}
    assert e.verdict("2020-07-30T18:46:27-04:00", outage, 20, 20)[0] == "explained"


def test_date_only_public_time_is_the_last_second_of_the_filing_date_in_new_york():
    import explain_acceptance_failures as e

    assert e.date_only_public_from("2009-02-23") == "2009-02-23T23:59:59-05:00"
    assert e.date_only_public_from("2009-07-01") == "2009-07-01T23:59:59-04:00"
