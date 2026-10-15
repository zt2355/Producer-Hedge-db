"""套保头寸的数据结构与校验规则（字段定义见 docs/data_dictionary.md，评估字段见 PREREG.md 第 3 节）。

一行 = 一笔披露的未平仓（或已平仓/对冲抵消）套保头寸：
公司 × 申报 × 商品 × 工具 × 定价基准 × 结算期。
"""
import calendar
from dataclasses import asdict, dataclass, field, fields
from datetime import date

INSTRUMENTS = (
    "swap", "two_way_collar", "three_way_collar", "premium_collar", "purchased_put",
    "put_spread", "sold_call", "sold_put", "basis_swap", "roll_swap",
    "swaption_or_extendable", "other",
)
INDEXES = (
    "WTI",          # NYMEX WTI / WTI Cushing（同一合约，交割地 Cushing）
    "WTI_MIDLAND",  # Argus WTI Midland / Midland Sweet
    "WTI_HOUSTON",  # Argus WTI Houston / Magellan East Houston (MEH)
    "BRENT",        # ICE Brent
    "WTI_BRENT",    # WTI 与 Brent 价差
    "NYMEX_ROLL",   # NYMEX 日历月均价滚动差（roll）
    "WCS", "LLS", "OTHER",
)
COMMODITIES = ("crude_oil", "natural_gas", "ngl")
VOLUME_BASIS = ("per_day", "total")
STATUS = ("open", "closed", "offsetting")

# 每种工具必须有、且只能有的价格字段（其余价格字段必须为空）
PRICE_FIELDS = ("swap_price", "floor_price", "sub_floor_price", "ceiling_price", "differential")
REQUIRED_PRICES = {
    "swap": {"swap_price"},
    "two_way_collar": {"floor_price", "ceiling_price"},
    "premium_collar": {"floor_price", "ceiling_price"},
    "three_way_collar": {"sub_floor_price", "floor_price", "ceiling_price"},
    "purchased_put": {"floor_price"},
    "put_spread": {"sub_floor_price", "floor_price"},
    "sold_call": {"ceiling_price"},
    "sold_put": {"sub_floor_price"},
    "basis_swap": {"differential"},
    "roll_swap": {"differential"},
}

# PREREG.md 第 3 节的评估字段
EVALUATED = ("instrument", "index", "settle_start", "settle_end", "volume_bpd", "volume_basis",
             *PRICE_FIELDS, "deferred_premium", "status", "subsequent_event")


@dataclass
class HedgePosition:
    # 标识
    cik: int
    accession: str
    form: str
    period_end: str                 # 报告期末 YYYY-MM-DD
    commodity: str
    # 评估字段
    instrument: str
    index: str
    settle_start: str               # 结算期首月 YYYY-MM
    settle_end: str                 # 结算期末月 YYYY-MM
    volume_bpd: float               # 换算为桶/日（天然气为 MMBtu/日）
    volume_basis: str               # 原文是日均还是总量
    swap_price: float | None = None
    floor_price: float | None = None
    sub_floor_price: float | None = None
    ceiling_price: float | None = None
    differential: float | None = None
    deferred_premium: float | None = None
    status: str = "open"
    subsequent_event: bool = False
    # 不评估的补充字段
    volume_as_printed: float | None = None
    index_as_printed: str = ""
    index_reference: str = ""       # 基差类工具的参照腿，如 WTI
    instrument_as_printed: str = ""
    settle_as_printed: str = ""
    # 审计
    source_locations: list = field(default_factory=list)  # 同一头寸在申报中出现的每处位置
    xbrl_fact_ids: list = field(default_factory=list)
    extraction_method: str = ""     # llm / rule / manual
    notes: str = ""

    def key(self) -> tuple:
        """匹配键（PREREG 第 5 节）：申报、工具、基准、结算起止。"""
        return (self.accession, self.instrument, self.index, self.settle_start, self.settle_end)

    def to_dict(self) -> dict:
        return asdict(self)


def month_days(start: str, end: str) -> int:
    """结算期 [start 首日, end 末日] 的自然日数；start/end 形如 YYYY-MM。"""
    y0, m0 = map(int, start.split("-"))
    y1, m1 = map(int, end.split("-"))
    last = calendar.monthrange(y1, m1)[1]
    return (date(y1, m1, last) - date(y0, m0, 1)).days + 1


def total_to_bpd(total: float, start: str, end: str) -> float:
    return total / month_days(start, end)


def validate(p: HedgePosition) -> list[str]:
    """返回违反的规则列表；空列表表示通过。"""
    errs = []
    for name, allowed in (("commodity", COMMODITIES), ("instrument", INSTRUMENTS),
                          ("index", INDEXES), ("volume_basis", VOLUME_BASIS), ("status", STATUS)):
        if getattr(p, name) not in allowed:
            errs.append(f"{name}={getattr(p, name)!r} 不在允许值内")
    for name in ("settle_start", "settle_end"):
        v = getattr(p, name)
        if len(v) != 7 or v[4] != "-" or not (v[:4] + v[5:]).isdigit() or not 1 <= int(v[5:]) <= 12:
            errs.append(f"{name}={v!r} 不是 YYYY-MM")
    if errs:
        return errs

    if p.settle_start > p.settle_end:
        errs.append("结算期首月晚于末月")
    if p.status == "open" and p.settle_end <= p.period_end[:7]:
        errs.append("未平仓头寸的结算期必须晚于报告期末")
    if not (p.volume_bpd and p.volume_bpd > 0):
        errs.append("日均量必须为正")

    need = REQUIRED_PRICES.get(p.instrument)
    if need is not None:
        for f in PRICE_FIELDS:
            v = getattr(p, f)
            if f in need and v is None:
                errs.append(f"{p.instrument} 缺 {f}")
            if f not in need and v is not None:
                errs.append(f"{p.instrument} 不应有 {f}")
    lo, mid, hi = p.sub_floor_price, p.floor_price, p.ceiling_price
    if lo is not None and mid is not None and not lo < mid:
        errs.append("卖出看跌价须低于买入看跌价")
    if mid is not None and hi is not None and not mid < hi:
        errs.append("下限须低于上限")
    if p.deferred_premium is not None and p.deferred_premium < 0:
        errs.append("递延权利金不能为负")
    if p.instrument == "roll_swap" and p.index != "NYMEX_ROLL":
        errs.append("roll_swap 的基准应为 NYMEX_ROLL")
    return errs


EVALUATED_FIELDS = tuple(f.name for f in fields(HedgePosition) if f.name in EVALUATED)
assert set(EVALUATED_FIELDS) == set(EVALUATED), "评估字段与数据结构不一致"
