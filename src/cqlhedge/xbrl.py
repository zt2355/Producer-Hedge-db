"""XBRL 实例解析：数值事实加上下文（期间、维度）和单位。

只解析 XBRL 实例 .xml（inline 申报用 SEC 抽出的 *_htm.xml），其中 sign 和 scale 已经
体现在数值里，不需要再处理 inline 的 sign/scale 属性。
"""
import io
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

XBRLI = "{http://www.xbrl.org/2003/instance}"
XBRLDI = "{http://xbrl.org/2006/xbrldi}"
XSI_NIL = "{http://www.w3.org/2001/XMLSchema-instance}nil"

# 套保头寸相关概念：量（历年概念名不同）、各类价格、差价、递延权利金
HEDGE_CONCEPT = re.compile(
    r"NonmonetaryNotionalAmount|Floor|Cap(Price)?$|Ceiling|SwapType\w*Price|StrikePrice"
    r"|FixedPrice|Differential|DeferredPremium|ShortPutPrice|LongPutPrice"
    r"|VolumeHedged|VariablePrice",   # 2026-11-13 在开发集上补充（DQ-08）：Continental 的量、Permian 的价差
    re.I,
)


@dataclass(frozen=True)
class Fact:
    concept: str              # 带前缀，如 us-gaap:DerivativeNonmonetaryNotionalAmountVolume
    value: float | None       # nil 为 None
    unit: str | None          # 度量，如 utr:bbl 或 iso4217:USD/utr:bbl
    decimals: str | None
    context_id: str
    period_start: str | None
    period_end: str | None    # instant 时等于时点
    dims: tuple = field(default_factory=tuple)  # ((axis, member), ...)，均带前缀


def _qname(tag: str, nsmap: dict) -> str:
    uri, local = tag[1:].split("}")
    return f"{nsmap.get(uri, uri)}:{local}"


def parse_instance(xml_bytes: bytes) -> list[Fact]:
    nsmap = {}
    for _, (prefix, uri) in ET.iterparse(io.BytesIO(xml_bytes), events=("start-ns",)):
        nsmap.setdefault(uri, prefix)
    root = ET.fromstring(xml_bytes)

    contexts = {}
    for c in root.iter(XBRLI + "context"):
        start = c.find(f"{XBRLI}period/{XBRLI}startDate")
        end = c.find(f"{XBRLI}period/{XBRLI}endDate")
        inst = c.find(f"{XBRLI}period/{XBRLI}instant")
        dims = []
        for m in c.iter():
            if m.tag == XBRLDI + "explicitMember":
                dims.append((m.get("dimension"), (m.text or "").strip()))
            elif m.tag == XBRLDI + "typedMember":
                dims.append((m.get("dimension"), "".join(m.itertext()).strip()))
        contexts[c.get("id")] = (
            start.text.strip() if start is not None else None,
            (end if end is not None else inst).text.strip(),
            tuple(sorted(dims)),
        )

    units = {}
    for u in root.iter(XBRLI + "unit"):
        div = u.find(XBRLI + "divide")
        if div is not None:
            num = [m.text.strip() for m in div.find(XBRLI + "unitNumerator").iter(XBRLI + "measure")]
            den = [m.text.strip() for m in div.find(XBRLI + "unitDenominator").iter(XBRLI + "measure")]
            units[u.get("id")] = "*".join(num) + "/" + "*".join(den)
        else:
            units[u.get("id")] = "*".join(m.text.strip() for m in u.iter(XBRLI + "measure"))

    facts = []
    for el in root:
        ctx = el.get("contextRef")
        unit = el.get("unitRef")
        if ctx is None or unit is None:  # 只要数值事实
            continue
        if el.get(XSI_NIL) == "true":
            value = None
        else:
            try:
                value = float((el.text or "").strip())
            except ValueError:
                continue
        start, end, dims = contexts[ctx]
        facts.append(Fact(_qname(el.tag, nsmap), value, units.get(unit), el.get("decimals"),
                          ctx, start, end, dims))
    return facts


def hedge_facts(facts: list[Fact]) -> list[Fact]:
    """套保表候选：概念名匹配，且带维度（套保表的每一格都靠维度区分）。"""
    return [f for f in facts if f.dims and HEDGE_CONCEPT.search(f.concept.split(":")[-1])]
