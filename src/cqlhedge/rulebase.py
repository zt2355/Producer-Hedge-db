"""规则基准（PREREG.md 第 5 节 Baseline）：只用 XBRL 的维度成员名、概念名和正则，不用 LLM。

做法：把带维度的套保事实按维度组合分组（同一头寸的量在期间上下文、价格在时点上下文，
维度相同），再用正则从成员名里读工具、基准和结算期，从概念名里读各价格字段。
它只看得到打了 XBRL 标签的数字；只印在正文里的头寸（DQ-08）它必然漏掉。
规则只在开发集上调过；它是 LLM 管道的比较对象，不追求覆盖每家公司的写法。
"""
import re
from collections import defaultdict

from .schema import REQUIRED_PRICES, HedgePosition, total_to_bpd, validate
from .xbrl import Fact, hedge_facts

NOT_CRUDE = re.compile(r"NaturalGas|Gas(?!oline)|NGL|Ngl|Ethane|Propane|Butane|Gasoline|HenryHub|Waha|HSC|"
                       r"InterestRate|Debt|Credit|Notes|Treasury|Warrant|Equity|Stock", re.I)
MONTHS = {m: i + 1 for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
     "november", "december"])}
MONTHS.update({k[:3]: v for k, v in list(MONTHS.items())})
MON = "|".join(sorted(MONTHS, key=len, reverse=True))
ORD = {w: i + 1 for i, w in enumerate(["one", "two", "three", "four", "five", "six", "seven", "eight",
                                       "nine", "ten", "eleven", "twelve"])}
ORDS = "|".join(ORD)
CRUDE = re.compile(r"Oil|Crude|WTI|WestTexas|Brent|Midland|Cushing|Houston|MEH|Roll|LLS|WCS", re.I)
YR = r"(20\d\d|\d\d)"


def _year(s: str) -> int:
    return int(s) if len(s) == 4 else 2000 + int(s)


def _loc(q: str) -> str:
    return q.split(":")[-1]


def instrument(text: str, concepts: set[str]) -> str | None:
    t = text.lower()
    if "threeway" in t or "three_way" in t:
        return "three_way_collar"
    if "roll" in t:
        return "roll_swap"
    if "basis" in t or any("differential" in c.lower() for c in concepts):
        return "basis_swap"
    if "collar" in t:
        return "two_way_collar"
    if "putspread" in t:
        return "put_spread"
    if "put" in t:
        return "purchased_put"
    if "call" in t:
        return "sold_call"
    if "swap" in t or any("fixedprice" in c.lower() for c in concepts):
        return "swap"
    if any("floor" in c.lower() for c in concepts) and any("cap" in c.lower() for c in concepts):
        return "two_way_collar"
    return None


def index(text: str, inst: str) -> str:
    t = text.lower()
    if inst == "roll_swap":
        return "NYMEX_ROLL"
    for pat, val in (("midland", "WTI_MIDLAND"), ("houston|meh", "WTI_HOUSTON"), ("wtibrent|brentwti", "WTI_BRENT"),
                     ("brent", "BRENT"), ("wcs", "WCS"), ("lls", "LLS")):
        if re.search(pat, t):
            return val
    return "WTI"


def settle(text: str, period_end: str) -> tuple[str, str] | None:
    """从成员名读结算期，返回 (YYYY-MM, YYYY-MM)；读不出返回 None。"""
    py, pm = int(period_end[:4]), int(period_end[5:7])
    t = text.lower()

    def rest_of(year):
        return (f"{year}-{pm + 1:02d}" if year == py and pm < 12 else f"{year}-01"), f"{year}-12"

    m = re.search(rf"({MON}){YR}?(?:to|through|thru)({MON}){YR}", t)
    if m:
        y1 = _year(m.group(4))
        y0 = _year(m.group(2)) if m.group(2) else y1
        return f"{y0}-{MONTHS[m.group(1)]:02d}", f"{y1}-{MONTHS[m.group(3)]:02d}"
    m = re.search(rf"({MON})(?:to|through|thru)({MON})year({ORDS})", t)
    if m:
        y = py + ORD[m.group(3)] - 1
        return f"{y}-{MONTHS[m.group(1)]:02d}", f"{y}-{MONTHS[m.group(2)]:02d}"
    m = re.search(r"q([1-4])(?:to|through)?q([1-4])(20\d\d)", t)
    if m:
        y = int(m.group(3))
        return f"{y}-{3 * int(m.group(1)) - 2:02d}", f"{y}-{3 * int(m.group(2)):02d}"
    m = re.search(r"q([1-4])(20\d\d)", t)
    if m:
        y, q = int(m.group(2)), int(m.group(1))
        return f"{y}-{3 * q - 2:02d}", f"{y}-{3 * q:02d}"
    m = re.search(rf"period({ORDS})", t)
    if m:                                   # 第 N 个季度（从报告期末的下一个季度数起）
        q0 = py * 4 + (pm - 1) // 3 + ORD[m.group(1)]
        y, q = divmod(q0, 4)
        return f"{y}-{3 * q + 1:02d}", f"{y}-{3 * q + 3:02d}"
    m = re.search(rf"year({ORDS})", t)
    if m:                                   # 数据字典结算期规则 3：YearOne = 报告期末所在年
        return rest_of(py + ORD[m.group(1)] - 1) if pm < 12 else rest_of(py + ORD[m.group(1)])
    years = re.findall(r"20\d\d", t)
    if years:
        return rest_of(int(years[-1]))
    return None


def positions(facts: list[Fact], meta: dict) -> tuple[list[HedgePosition], list[dict]]:
    """返回 (头寸列表, 未能映射的分组及原因)。meta 含 cik、accession、form、period_end。"""
    groups = defaultdict(list)
    for f in hedge_facts(facts):
        if f.value is not None and f.period_end >= meta["period_end"]:   # 期后事项的上下文晚于报告期末
            groups[f.dims].append(f)
    out, unmatched = [], []
    for dims in sorted(groups):
        fs = groups[dims]
        text = "".join(_loc(m) for _, m in dims)
        units = " ".join(f.unit or "" for f in fs).lower()
        concepts = {_loc(f.concept) for f in fs}
        prices = [f.value for f in fs if re.search(r"Price", f.concept) and f.value]
        # 原油的判定：成员名或概念名里有原油字样；否则要求单位是桶且有一个 20 美元以上的价格
        # （有的公司把天然气事实的单位错标成桶，天然气价格远低于 20）
        crude = CRUDE.search(text + " ".join(concepts)) or ("bbl" in units and max(prices, default=0) >= 20)
        if NOT_CRUDE.search(text) or "bbl" not in units or not crude:
            continue
        vals = defaultdict(list)
        for f in fs:
            vals[_loc(f.concept)].append(f.value)
        inst = instrument(text, concepts)
        per = settle(text, meta["period_end"])
        if inst is None or per is None:
            unmatched.append({"dims": text, "reason": "工具或结算期读不出"})
            continue

        def first(pat, positive=True):
            xs = [v for c, vs in sorted(vals.items()) if re.search(pat, c, re.I) for v in vs
                  if not positive or v > 0]
            return xs[0] if xs else None

        per_day = first(r"PerDay")
        vol = first(r"(NonmonetaryNotionalAmount|VolumeHedged)(?!.*PerDay)")
        if per_day is not None:
            basis, bpd = "per_day", per_day
        elif vol is None:
            unmatched.append({"dims": text, "reason": "没有量"})
            continue
        elif vol > 200_000:                 # 量级启发式：超过 20 万视为总桶数
            basis, bpd = "total", total_to_bpd(vol, *per)
        else:
            basis, bpd = "per_day", vol
        puts = sorted(v for c, vs in vals.items() if re.search(r"Floor|StrikePrice|PutPrice", c, re.I)
                      for v in vs if v > 0)
        price = {"swap_price": first(r"FixedPrice"), "ceiling_price": first(r"Cap(Price)?$|Ceiling"),
                 "differential": first(r"Differential|VariablePrice", positive=False),
                 "deferred_premium": first(r"DeferredPremium"),
                 "floor_price": puts[-1] if puts else None,
                 "sub_floor_price": puts[0] if len(puts) > 1 else None}
        if inst in ("basis_swap", "roll_swap") and price["differential"] is None:
            price["differential"] = price["swap_price"]
        if inst == "sold_put":
            price["sub_floor_price"], price["floor_price"] = price["floor_price"], None
        need = REQUIRED_PRICES.get(inst, set())
        kw = {k: (v if k in need or k == "deferred_premium" else None) for k, v in price.items()}
        p = HedgePosition(cik=meta["cik"], accession=meta["accession"], form=meta["form"],
                          period_end=meta["period_end"], commodity="crude_oil", instrument=inst,
                          index=index(text, inst), settle_start=per[0], settle_end=per[1], volume_bpd=bpd,
                          volume_basis=basis,
                          subsequent_event="subsequent" in text.lower() or fs[0].period_end > meta["period_end"],
                          extraction_method="rule", notes=text, **kw)
        errs = validate(p)
        if errs:
            unmatched.append({"dims": text, "reason": "校验未过：" + "；".join(errs)})
        else:
            out.append(p)
    return out, unmatched
