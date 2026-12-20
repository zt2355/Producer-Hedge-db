"""按年份的公司池（2006–2025）和并购对照表草稿，不调用模型。

目的：往前回溯需要一份"当年的名单"和一张"谁被谁并掉了"的表。这里只用 EDGAR 能直接给出的东西：
申报记录、XBRL frames 里的营收和总资产、10-K 封面印的市值、并购相关申报的头部。
原油产量在 EDGAR 里没有可靠的结构化来源（见 DQ-06），所以本脚本给的是一个宽口径的池子，
不是按产量排好的名单；按 1 万桶/日截取要等读过 10-K 的产量表之后再做。

池子的规则（每个财年 y）：
1. 申报人的 SIC 是 1311；或 SIC 是 1381、1382、1389（钻井、勘探服务、油田服务，里面混着一些生产商）
   且 XBRL 里报过不低于 PROPERTY_FLOOR 的油气资产；或在 MANUAL_ADD 里（附理由）；
2. 交过财年 y 的 10-K；
3. 规模，按以下顺序取第一个可用的依据：
   a. revenue：XBRL frames 的 CY y 营收（几个常用概念取最大值）>= REVENUE_FLOOR；
   b. assets_only：当年没有营收数值但有年末总资产，>= ASSETS_FLOOR；
   c. carried_back：当年该公司还没有 XBRL 数值，取它最早一个有营收数值的年份（不晚于
      CARRY_FROM_LATEST）代替；
   d. cover_market_value：从未有过 XBRL 数值的公司，取该财年 10-K 封面印的非关联方持股市值，
      >= MARKET_VALUE_FLOOR；封面读不出来的记为 unsized，单独列出，不进池子。
REVENUE_FLOOR 取 1 亿美元：2006–2025 年 WTI 年均价最低是 2020 年的 39.16 美元（EIA），日产 1 万桶
原油的公司当年营收约 1.43 亿美元，所以这道门槛筛不掉任何产量过线的公司，只筛掉更小的。

并购对照：对已经停止申报 10-K/10-Q 的公司，在它最后一份定期报告前后的申报里找
425、SC TO-T、SC 14D9、SC 13E3、DEFM14A 等表单，从头部读出申报方和标的方，出现最多的另一方
记为对手方；同时记录破产（8-K 1.03 项）、退市（25）、注销登记（15）的日期。对手方是并购方还是
被并购方、交易是否完成，这里不判断，要人工看。

输出：
  universe/pool_by_year_<DATE>.csv      年 × 公司
  universe/pool_companies_<DATE>.csv    公司 × 存续区间 × 停止申报前后的线索
  universe/pool_unsized_<DATE>.csv      交过 10-K 但规模无从判断的公司-年
  universe/pool_review_other_sic_<DATE>.csv  SIC 138x、XBRL 之前就停止申报、封面市值过线的公司-年：
                                        无法用规则判断是不是生产商，留给人工看，不进池子
用法：python3 scripts/universe_by_year.py
"""
import csv
import html
import json
import re
import sys
import urllib.error
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from build_universe import sic_ciks  # noqa: E402
from cqlhedge.config import ROOT  # noqa: E402
from cqlhedge.edgar import SUBMISSIONS_MAX_AGE, fetch  # noqa: E402

DATE = "2026-12-19"
YEARS = range(2006, 2026)
REVENUE_FLOOR = 1e8
ASSETS_FLOOR = 1e9
MARKET_VALUE_FLOOR = 2.5e8
CARRY_FROM_LATEST = 2012
STOPPED_BEFORE = "2026-06-01"      # 最后一份 10-K/10-Q 的申报日早于此日，算已停止申报
REVENUE_CONCEPTS = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax",
                    "RevenueFromContractWithCustomerIncludingAssessedTax", "OilAndGasRevenue",
                    "SalesRevenueNet", "OilAndGasSalesRevenue"]
# SIC 不是 1311 的独立生产商；理由见 PREREG 附录 D（ConocoPhillips）。Hess 的 SIC 是 2911，
# 早年有炼油和零售业务，是否算独立生产商留给人工判断，先放进池子并在备注里标出。
# Houston Exploration 的 SIC 是 1382，2007 年以后不再申报，规则找不到它；是按名字想起来再到 EDGAR 上核实的。
MANUAL_ADD = {1163165: "SIC 2911; independent producer after 2012, integrated before (review early years)",
              4447: "SIC 2911; had refining and retail in early years (review)",
              1015293: "SIC 1382; found by name, not by rule"}
OTHER_SICS = (1381, 1382, 1389)
PROPERTY_FLOOR = 1e8
PROPERTY_CONCEPTS = ["OilAndGasPropertyFullCostMethodNet", "OilAndGasPropertySuccessfulEffortMethodNet",
                     "OilAndGasPropertyFullCostMethodGross", "OilAndGasPropertySuccessfulEffortMethodGross",
                     "CapitalizedCostsProvedProperties"]
ANNUAL_FORMS = {"10-K", "10-K405", "10-KT"}
PERIODIC_FORMS = ANNUAL_FORMS | {"10-Q", "10-QT"}
DEAL_FORMS = {"425", "SC TO-T", "SC TO-T/A", "SC 14D9", "SC 14D9/A", "SC 13E3", "SC 13E3/A",
              "DEFM14A", "DEFM14C", "PREM14A", "SC TO-I", "S-4", "S-4/A"}
HEADER_FORMS = {"425", "SC TO-T", "SC TO-T/A", "SC 14D9", "SC 13E3", "DEFM14A"}
MAX_HEADERS = 40
PROXY_FORMS = ("DEFM14A", "DEFM14C", "SC 14D9", "SC 13E3", "PREM14A")   # 按此顺序找合并协议的原句
U = ROOT / "universe"


def frame(concept: str, period: str) -> dict[int, float]:
    try:
        data = json.loads(fetch(f"https://data.sec.gov/api/xbrl/frames/us-gaap/{concept}/USD/{period}.json",
                                max_age=30 * 86400))
    except urllib.error.HTTPError:
        return {}
    return {d["cik"]: d["val"] for d in data["data"]}


def revenue(year: int) -> dict[int, float]:
    best: dict[int, float] = {}
    for c in REVENUE_CONCEPTS:
        for cik, v in frame(c, f"CY{year}").items():
            best[cik] = max(best.get(cik, 0), v)
    return best


def company(cik: int) -> dict | None:
    """申报人的名称、曾用名、SIC 和全部申报（表单、申报日、报告期、申报号、8-K 项目）。"""
    try:
        data = json.loads(fetch(f"https://data.sec.gov/submissions/CIK{cik:010d}.json", max_age=SUBMISSIONS_MAX_AGE))
    except urllib.error.HTTPError:
        return None
    pages = [data["filings"]["recent"]]
    for f in data["filings"].get("files", []):
        pages.append(json.loads(fetch(f"https://data.sec.gov/submissions/{f['name']}", max_age=SUBMISSIONS_MAX_AGE)))
    rows = []
    for p in pages:
        items = p.get("items") or [""] * len(p["form"])
        docs = p.get("primaryDocument") or [""] * len(p["form"])
        for i, form in enumerate(p["form"]):
            rows.append({"form": form, "filed": p["filingDate"][i], "period": p["reportDate"][i],
                         "accession": p["accessionNumber"][i], "items": items[i], "doc": docs[i]})
    rows.sort(key=lambda r: (r["filed"], r["accession"]))
    return {"cik": cik, "name": data["name"], "sic": data.get("sic", ""),
            "former": "; ".join(f["name"] for f in data.get("formerNames", [])), "filings": rows}


MIN_LAG_DAYS = 15        # 10-K 不可能在财年结束后 15 天内交；更短说明 EDGAR 记的报告期是错的


def period_is_usable(f: dict) -> bool:
    """EDGAR 的报告期有时为空，有时误记成申报日当天或前几天（池内公司有 15 份 10-K 如此）。"""
    return bool(f["period"]) and (date.fromisoformat(f["filed"]) - date.fromisoformat(f["period"])).days >= MIN_LAG_DAYS


def usual_year_end(annual: list[dict]) -> str:
    """这家公司报告期可用的 10-K 里最常见的财年截止月日，没有就按 12-31。"""
    ends = Counter(f["period"][5:] for f in annual if period_is_usable(f))
    return ends.most_common(1)[0][0] if ends else "12-31"


def fiscal_year(f: dict, year_end: str = "12-31") -> int:
    """10-K 所属财年：报告期的年份；报告期不可用时，取申报日之前最近一个财年截止日所在的年份。"""
    if period_is_usable(f):
        return int(f["period"][:4])
    y = int(f["filed"][:4])
    if year_end == "02-29":
        year_end = "02-28"
    return y if f"{y}-{year_end}" <= (date.fromisoformat(f["filed"]) - timedelta(days=MIN_LAG_DAYS)).isoformat() else y - 1


MONEY = re.compile(r"\$\s*([\d,]+(?:\.\d+)?)\s*(billion|million|thousand)?", re.I)
MV_ANCHOR = re.compile(r"aggregate\s+market\s+value", re.I)


def market_value_from_text(text: str) -> float | None:
    """封面文字里的非关联方持股市值（美元）：取 "aggregate market value" 之后 600 个字符里最大的金额
    （第一个金额常是每股面值或收盘价）。"""
    for m in MV_ANCHOR.finditer(text[:60_000]):          # 封面在文件开头
        near = text[m.end():m.end() + 600]
        vals = []
        for h in MONEY.finditer(near):
            if not h.group(1).strip(",."):
                continue
            v = float(h.group(1).replace(",", ""))
            # 已经写到个位的金额后面再跟 million 是申报本身的笔误（见过 "$668,471,227 million"），不再放大
            vals.append(v if v >= 1e6 else v * {"billion": 1e9, "million": 1e6, "thousand": 1e3}.get(
                (h.group(2) or "").lower(), 1))
        if vals:
            return max(vals)
    return None


def cover_market_value(cik: int, f: dict) -> float | None:
    if not f["doc"]:
        return None
    url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{f['accession'].replace('-', '')}/{f['doc']}"
    try:
        raw = fetch(url).decode("latin1")
    except urllib.error.HTTPError:
        return None
    return market_value_from_text(re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw[:400_000]))))


PARTY = re.compile(r'companyName">\s*(.+?)\s+\(([^()]+)\)\s*<acronym[^>]*>CIK</acronym>:\s*<a[^>]*>(\d+)', re.S)


def header_parties(cik: int, accession: str) -> list[tuple[str, str, int]]:
    """申报索引页上列出的各方：(角色, 名称, CIK)，角色是 Filed by、Subject 或 Filer。"""
    url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession.replace('-', '')}/{accession}-index.htm"
    try:
        return parties_from_index(fetch(url).decode("latin1"))
    except urllib.error.HTTPError:
        return []


def parties_from_index(page: str) -> list[tuple[str, str, int]]:
    return [(role, html.unescape(name).strip(), int(c)) for name, role, c in PARTY.findall(page)]


MERGER = re.compile(r"[^.;]{0,300}Agreement and Plan of Merger[^.;]{0,400}[.;]", re.I)
NOT_OPERATOR = re.compile(r"\b(trust|royalt\w*|minerals?|midstream|pipeline|finance)\b", re.I)


def merger_sentence_from_text(text: str) -> str:
    """并购申报里第一句同时出现 "Agreement and Plan of Merger" 和 "among/between" 的话，原文照录。"""
    for m in MERGER.finditer(text):
        sent = m.group(0).strip()
        if re.search(r"\b(among|between)\b", sent, re.I):
            return sent
    return ""


def merger_sentence(cik: int, window: list[dict]) -> tuple[str, str]:
    for form in PROXY_FORMS:
        for f in reversed([f for f in window if f["form"] == form and f["doc"]]):
            url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{f['accession'].replace('-', '')}/{f['doc']}"
            try:
                raw = fetch(url).decode("latin1")
            except urllib.error.HTTPError:
                continue
            text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw[:600_000])))
            sent = merger_sentence_from_text(text)
            if sent:
                return sent, f"{f['form']} {f['accession']} ({f['filed']})"
    return "", ""


def end_evidence(co: dict, last_periodic: dict) -> dict:
    """停止申报前后的线索：对手方、破产、退市、注销登记。"""
    end = date.fromisoformat(last_periodic["filed"])
    lo, hi = (end - timedelta(days=540)).isoformat(), (end + timedelta(days=400)).isoformat()
    window = [f for f in co["filings"] if lo <= f["filed"] <= hi]
    deal = [f for f in window if f["form"] in DEAL_FORMS]
    other, evidence = Counter(), {}
    for f in [f for f in deal if f["form"] in HEADER_FORMS][-MAX_HEADERS:]:
        for role, name, c in header_parties(co["cik"], f["accession"]):
            if c != co["cik"]:
                other[(c, name)] += 1
                evidence[(c, name)] = f"{f['form']} {f['accession']} ({f['filed']})"
    top = other.most_common(1)[0][0] if other else None
    sentence, sentence_source = merger_sentence(co["cik"], window)

    def last(pred):
        hits = [f["filed"] for f in window if pred(f)]
        return hits[-1] if hits else ""
    return {
        "deal_forms_near_end": "; ".join(f"{k}×{v}" for k, v in sorted(Counter(f["form"] for f in deal).items())),
        "counterparty_cik": top[0] if top else "",
        "counterparty": top[1] if top else "",
        "counterparty_evidence": evidence[top] if top else "",
        "merger_agreement_sentence": sentence,
        "merger_agreement_source": sentence_source,
        "bankruptcy_8k_1.03": last(lambda f: f["form"] == "8-K" and "1.03" in f["items"]),
        "change_in_control_8k_5.01": last(lambda f: f["form"] == "8-K" and "5.01" in f["items"]),
        "delisting_form_25": last(lambda f: f["form"].startswith("25")),
        "deregistration_form_15": last(lambda f: f["form"].startswith("15-")),
        "last_filing_any_form": co["filings"][-1]["filed"],
    }


def main():
    rev = {y: revenue(y) for y in range(2007, 2026)}
    assets = {y: frame("Assets", f"CY{y}Q4I") for y in range(2008, 2026)}
    prop: dict[int, float] = {}
    for y in range(2009, 2026):
        for c in PROPERTY_CONCEPTS:
            for cik, v in frame(c, f"CY{y}Q4I").items():
                prop[cik] = max(prop.get(cik, 0), v)
    other = {}
    for s in OTHER_SICS:
        other.update({cik: s for cik in sic_ciks(s)})
    has_xbrl = set().union(*rev.values(), *assets.values())
    by_rule = {cik: f"SIC {s}; reports oil and gas properties in XBRL" for cik, s in other.items()
               if prop.get(cik, 0) >= PROPERTY_FLOOR}
    review_only = {cik for cik in other if cik not in has_xbrl and cik not in MANUAL_ADD}
    note = {**by_rule, **MANUAL_ADD}
    ciks = sorted(set(sic_ciks(1311)) | set(note) | review_only)
    assert len(rev[2015]) > 3000 and len(assets[2015]) > 3000, "frames 异常"
    current = {int(r["cik"]) for r in csv.DictReader((U / "candidates_2026-10-14.csv").open())}
    split = json.loads((ROOT / "gold" / "split.json").read_text())
    in29 = {c["cik"] for c in split["dev"] + split["test"]}
    in29 |= {int(r["cik"]) for r in csv.DictReader((U / "production_manual_2026-10-14.csv").open())
             if r["operates_oil_production"] == "yes" and not r["consolidated_by"]}

    pool, unsized, review, cos = [], [], [], {}
    for cik in ciks:
        co = company(cik)
        if co is None:
            continue
        tenk = {}
        annual = [f for f in co["filings"] if f["form"] in ANNUAL_FORMS]
        year_end = usual_year_end(annual)
        for f in annual:
            tenk[fiscal_year(f, year_end)] = f    # 同一财年有多份时取最后申报的
        if not any(y in tenk for y in YEARS):
            continue
        first_xbrl = min((y for y in rev if cik in rev[y]), default=None)
        for y in YEARS:
            if y not in tenk:
                continue
            r, a = rev.get(y, {}).get(cik), assets.get(y, {}).get(cik)
            if r is not None:
                basis, ok, mv = "revenue", r >= REVENUE_FLOOR, None
            elif a is not None:
                basis, ok, mv = "assets_only", a >= ASSETS_FLOOR, None
            elif first_xbrl is not None and y < first_xbrl <= CARRY_FROM_LATEST:
                basis, ok, mv = f"carried_back_from_{first_xbrl}", rev[first_xbrl][cik] >= REVENUE_FLOOR, None
                r = rev[first_xbrl][cik]
            elif first_xbrl is None:
                if cik in review_only and y > 2010:
                    continue
                mv = cover_market_value(cik, tenk[y])
                basis, ok = "cover_market_value", mv is not None and mv >= MARKET_VALUE_FLOOR
                if cik in review_only:
                    if ok:
                        review.append({"year": y, "cik": cik, "company": co["name"], "former_names": co["former"],
                                       "sic": other[cik], "cover_market_value_usd_m": round(mv / 1e6),
                                       "form": tenk[y]["form"], "accession": tenk[y]["accession"]})
                    continue
                if mv is None:
                    unsized.append({"year": y, "cik": cik, "company": co["name"], "form": tenk[y]["form"],
                                    "accession": tenk[y]["accession"], "why": "no market value read from the cover"})
            else:
                if cik not in review_only:
                    unsized.append({"year": y, "cik": cik, "company": co["name"], "form": tenk[y]["form"],
                                    "accession": tenk[y]["accession"], "why": "no XBRL revenue or assets for the year"})
                continue
            if ok:
                pool.append({"year": y, "cik": cik, "company": co["name"], "size_basis": basis,
                             "revenue_usd_m": "" if r is None else round(r / 1e6),
                             "revenue_year": "" if r is None else (first_xbrl if basis.startswith("carried") else y),
                             "assets_usd_m": "" if a is None else round(a / 1e6),
                             "cover_market_value_usd_m": "" if mv is None else round(mv / 1e6),
                             "in_current_29": cik in in29,
                             "note": note.get(cik, "")})
                cos[cik] = (co, tenk)
    assert pool

    per_year = Counter(r["year"] for r in pool)
    for r in pool:      # 年内按营收排名只是为了看着方便；营收缺失的排在最后
        r["rank_by_revenue"] = 0
    for y in YEARS:
        rows = sorted((r for r in pool if r["year"] == y), key=lambda r: -(r["revenue_usd_m"] or 0))
        for i, r in enumerate(rows):
            r["rank_by_revenue"] = i + 1
    pool.sort(key=lambda r: (r["year"], r["rank_by_revenue"]))

    companies = []
    for cik, (co, tenk) in sorted(cos.items()):
        periodic = [f for f in co["filings"] if f["form"] in PERIODIC_FORMS]
        last = periodic[-1]
        stopped = last["filed"] < STOPPED_BEFORE
        years = sorted(r["year"] for r in pool if r["cik"] == cik)
        row = {"cik": cik, "company": co["name"], "former_names": co["former"], "sic": co["sic"],
               "in_current_29": cik in in29, "in_2026_candidate_pool": cik in current,
               "years_in_pool": len(years), "first_year_in_pool": years[0], "last_year_in_pool": years[-1],
               "first_10k_fiscal_year": min(tenk), "last_10k_fiscal_year": max(tenk),
               "last_periodic_form": last["form"], "last_periodic_period": last["period"],
               "last_periodic_filed": last["filed"], "still_filing": not stopped}
        blank = {"deal_forms_near_end": "", "counterparty_cik": "", "counterparty": "", "counterparty_evidence": "",
                 "merger_agreement_sentence": "", "merger_agreement_source": "",
                 "bankruptcy_8k_1.03": "", "change_in_control_8k_5.01": "", "delisting_form_25": "",
                 "deregistration_form_15": "", "last_filing_any_form": co["filings"][-1]["filed"]}
        row.update(end_evidence(co, last) if stopped else blank)
        row["name_suggests_not_an_operator"] = bool(NOT_OPERATOR.search(co["name"] + " " + co["former"]))
        row["note"] = note.get(cik, "")
        companies.append(row)
    for row in companies:      # 对手方本身在不在池子里：在的话，合计才有可能做成可比口径
        row["counterparty_in_pool"] = row["counterparty_cik"] in cos if row["counterparty_cik"] else ""
    companies.sort(key=lambda c: (c["still_filing"], c["last_periodic_filed"], c["company"]))

    for name, data in ((f"pool_by_year_{DATE}.csv", pool), (f"pool_companies_{DATE}.csv", companies),
                       (f"pool_unsized_{DATE}.csv", unsized), (f"pool_review_other_sic_{DATE}.csv", review)):
        with (U / name).open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)

    print("年份  池内  营收  仅资产  前推  封面市值  在现有29家里")
    for y in YEARS:
        rows = [r for r in pool if r["year"] == y]
        b = Counter(r["size_basis"].split("_from_")[0] for r in rows)
        print(f"{y}  {per_year[y]:>4}  {b['revenue']:>4}  {b['assets_only']:>5}  {b['carried_back']:>4}  "
              f"{b['cover_market_value']:>6}  {sum(r['in_current_29'] for r in rows):>4}")
    gone = [c for c in companies if not c["still_filing"]]
    print(f"\n进过池子的公司 {len(companies)} 家；已停止申报 {len(gone)} 家，其中找到对手方的 "
          f"{sum(bool(c['counterparty']) for c in gone)} 家；规模无从判断的公司-年 {len(unsized)} 个；"
          f"SIC 138x 待人工看的公司-年 {len(review)} 个")


if __name__ == "__main__":
    main()
