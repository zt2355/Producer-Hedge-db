"""按年份公司池脚本里不联网的部分：财年归属、封面市值、申报索引页上的各方。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import universe_by_year as u  # noqa: E402


def test_fiscal_year_uses_period_then_filing_date():
    assert u.fiscal_year({"period": "2006-12-31", "filed": "2007-02-28"}) == 2006
    assert u.fiscal_year({"period": "", "filed": "2007-03-15"}) == 2006


def test_fiscal_year_ignores_a_report_date_that_is_the_filing_date():
    # EDGAR 把报告期误记成申报日：这份 2014 年 2 月交的 10-K 属于 2013 财年
    assert u.fiscal_year({"period": "2014-02-21", "filed": "2014-02-21"}) == 2013
    assert u.fiscal_year({"period": "2007-02-28", "filed": "2007-03-01"}) == 2006
    # 财年截止在 3 月底的公司，6 月交的 10-K 属于当年
    annual = [{"period": "2012-03-31", "filed": "2012-06-14"}, {"period": "2013-03-31", "filed": "2013-06-13"},
              {"period": "2011-06-09", "filed": "2011-06-16"}]
    assert u.usual_year_end(annual) == "03-31"
    assert u.fiscal_year(annual[2], "03-31") == 2011
    assert u.usual_year_end([]) == "12-31"


def test_market_value_takes_the_largest_amount_after_the_anchor():
    text = ("The aggregate market value of the Common Stock, par value $0.01 per share, held by "
            "non-affiliates was approximately $866,816,656 based on the closing price of $17.71.")
    assert u.market_value_from_text(text) == 866816656.0
    assert u.market_value_from_text("aggregate market value of voting stock: $8.8 billion") == 8.8e9
    assert u.market_value_from_text("no such sentence, only $5 million of notes") is None
    # 申报本身的笔误：写到个位的金额后面又跟了 million
    assert u.market_value_from_text("aggregate market value was approximately $668,471,227 million") == 668471227.0


def test_parties_from_index_page():
    page = ('<span class="companyName">BURLINGTON RESOURCES INC (Subject)\n <acronym title="Central Index Key">CIK'
            '</acronym>: <a href="/cgi-bin/browse-edgar?CIK=0000833320&amp;action=getcompany">0000833320 (see all'
            '</a></span><span class="companyName">CONOCOPHILLIPS (Filed by)\n <acronym title="Central Index Key">'
            'CIK</acronym>: <a href="/cgi-bin/browse-edgar?CIK=0001163165&amp;action=getcompany">0001163165</a>')
    assert u.parties_from_index(page) == [("Subject", "BURLINGTON RESOURCES INC", 833320),
                                          ("Filed by", "CONOCOPHILLIPS", 1163165)]


def test_merger_sentence_needs_the_parties():
    # 虚构的公司名，只测句子的截取
    text = ("See the Agreement and Plan of Merger attached as Annex A. You are asked to adopt the Agreement and "
            "Plan of Merger, dated as of a given day, among Alpha Oil Corporation, Alpha Merger Sub, "
            "Inc. and Beta Petroleum Corporation; the board recommends a vote for it.")
    s = u.merger_sentence_from_text(text)
    assert "among Alpha Oil Corporation" in s and s.startswith("You are asked")
    assert u.merger_sentence_from_text("No merger here.") == ""
