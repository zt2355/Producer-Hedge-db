"""从 10-K 读公司全年的原油产量（PREREG 附录 AB）。和套保抽取（llm.py）分开，互不改动。

为什么分开：套保抽取的提示词和请求格式在 2026-11-20 开封前冻结，不能往里加字段。
为什么只送节选：产量只占年报的几张表。整份年报送进去每份约 0.7 美元，节选约十分之一。
节选由 excerpt() 按固定规则从线性化正文里圈出，不调模型；规则圈没圈到产量表可以不花钱地测
（scripts/production_excerpt_recall.py）。模型说节选里没有产量表时，再把整份正文送一次。

口径在 docs/production_protocol.md，标注者和模型用同一份。数字照抄，换算由 to_bpd() 做。
"""
import calendar
import hashlib
import json
import re
from datetime import date

from .config import DATA, ROOT

MODEL = "claude-opus-5-5"
EFFORT = "high"
MAX_TOKENS = 16000
PROMPT_FILE = ROOT / "prompts" / "production_v1.md"
PROTOCOL_FILE = ROOT / "docs" / "production_protocol.md"
CACHE = DATA / "llm_cache_production"

UNITS = {"bbl": (1, False), "mbbl": (1e3, False), "mmbbl": (1e6, False),
         "bbl_per_day": (1, True), "mbbl_per_day": (1e3, True)}      # 单位 →（倍数，是否已是日均）
STATUS = ("reported", "no_oil_production", "not_disclosed")
MEASURE = ("production", "sales")

# ---- 节选 ---------------------------------------------------------------------------------
WINDOW = 15                 # 命中的表格行前后各保留的行数
LOOK_BACK = 40              # 产量字样可以在表格行上方多远（长表的标题离数据行很远）
PROSE_WINDOW = 2            # 命中的正文句子前后各保留的行数
MAX_CHARS = 120_000         # 节选上限；超过时按命中密度从高到低留窗口
_ANCHOR = re.compile(r"\b(?:production|produced|sales volumes?|volumes? sold|net volumes?|daily volumes?|"
                     r"net sales|sales per day|operating (?:data|statistics))\b", re.I)
_OIL = re.compile(r"\b(?:oil|crude|condensate|liquids?)\b", re.I)
_UNIT = re.compile(r"\b(?:M{0,2}Bbls?|MBD|MBOD|MBPD|MBOPD|BOPD|BO/d|B/d|Bbls?/d|barrels?)\b|\bBbls?\b", re.I)
_NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")
_COL = re.compile(r" @\d+")           # 线性化时加在单元格后的列号，不是申报里的数字


def excerpt(text: str) -> str:
    """圈出可能含产量表的段落，保持原文顺序；每段前加一行 "[lines a-b]"。圈不到返回空串。

    两种命中：
    1. 表格行：提到油（oil/crude/condensate/liquids）、带数字或桶的单位，上方 LOOK_BACK 行到下方 5 行内有产量字样
       （production、sales volumes 等），前后 WINDOW 行内有桶的单位。前后各留 WINDOW 行。
    2. 正文句子：同一行里产量字样、油、桶的单位、数字都有。前后各留 PROSE_WINDOW 行。
    相邻窗口合并。
    """
    lines = text.split("\n")
    bare = [_COL.sub("", s) for s in lines]
    anchor = [bool(_ANCHOR.search(s)) for s in bare]
    unit = [bool(_UNIT.search(s)) for s in bare]
    oil = [bool(_OIL.search(s)) for s in bare]
    num = [bool(_NUM.search(s)) for s in bare]
    # 没有任何表格行的申报（早年的纯文本，或用定位 <div> 排版、一格一行的 HTML）：每一行都当表格行看，
    # 窗口放大到三倍，因为一张表的一行会散成好几行
    no_tables = not any(s.startswith("| ") for s in lines)
    w = WINDOW * 3 if no_tables else WINDOW
    hits = []
    for i, s in enumerate(lines):
        if not oil[i]:
            continue
        if s.startswith("| ") or no_tables:   # 数据行，或只有"Oil (MBbl/d)"这种小标题、数字在下面几行的
            if (num[i] or unit[i]) and any(anchor[max(0, i - LOOK_BACK): i + 6]) \
                    and any(unit[max(0, i - w): i + w + 1]):
                hits.append((i, w))
        elif num[i] and anchor[i] and unit[i]:
            hits.append((i, PROSE_WINDOW))
    spans = []
    for i, k in hits:
        a, b = max(0, i - k), min(len(lines) - 1, i + k)
        if spans and a <= spans[-1][1] + 1:
            spans[-1][1] = max(spans[-1][1], b)
            spans[-1][2] += 1
        else:
            spans.append([a, b, 1])
    size = lambda s: sum(len(x) + 1 for x in lines[s[0]: s[1] + 1])    # noqa: E731
    if sum(map(size, spans)) > MAX_CHARS:
        kept, used = [], 0
        for s in sorted(spans, key=lambda s: (-s[2] / (s[1] - s[0] + 1), s[0])):    # 命中密度高的先留
            if used + size(s) <= MAX_CHARS:
                kept.append(s)
                used += size(s)
        spans = sorted(kept)
    return "\n".join(f"[lines {a}-{b}]\n" + "\n".join(lines[a: b + 1]) for a, b, _ in spans)


# ---- 换算与校验 ------------------------------------------------------------------------------
def fiscal_year_days(period_end: str, year_offset: int = 0) -> int:
    """财年的天数。year_offset = 0 是申报所属财年，-1 是上一个财年。"""
    end = date.fromisoformat(period_end)
    y = end.year + year_offset
    end = date(y, end.month, min(end.day, calendar.monthrange(y, end.month)[1]))
    start = date(y - 1, end.month, min(end.day, calendar.monthrange(y - 1, end.month)[1]))
    return (end - start).days


def to_bpd(year: dict, period_end: str) -> float:
    """一个财年的日均桶数：各分项照抄的数乘单位倍数后相加，年总量再除以财年天数。"""
    total = 0.0
    for c in year["components"]:
        mult, daily = UNITS[c["unit"]]
        v = c["value_as_printed"] * mult
        total += v if daily else v / fiscal_year_days(period_end, year["year_offset"])
    return total


def check(doc: dict) -> list[str]:
    """一份产量记录（标签或模型输出）的全部问题；空列表表示通过。"""
    errs = [f"缺字段 {k}" for k in ("status", "evidence", "years", "notes", "uncertain", "uncertain_reason")
            if k not in doc]
    if errs:
        return errs
    if doc["status"] not in STATUS:
        errs.append(f"status 不在 {STATUS} 里")
    if (doc["status"] == "reported") != bool(doc["years"]):
        errs.append("status 与 years 是否为空不一致")
    if doc["status"] != "reported" and not str(doc["evidence"]).strip():
        errs.append("没有产量数字时必须在 evidence 里写依据")
    if doc["uncertain"] and not str(doc["uncertain_reason"]).strip():
        errs.append("标了不确定但没写原因")
    offsets = [y.get("year_offset") for y in doc["years"]]
    if len(set(offsets)) != len(offsets):
        errs.append("同一财年出现两次")
    if doc["years"] and 0 not in offsets:
        errs.append("缺申报所属财年（year_offset = 0）")
    for y in doc["years"]:
        tag = f"year_offset {y.get('year_offset')}"
        miss = [k for k in ("year_offset", "period_as_printed", "measure", "includes_ngl", "components",
                            "source_section", "source_quote") if k not in y]
        if miss:
            errs.append(f"{tag} 缺 {miss}")
            continue
        if y["year_offset"] not in (0, -1, -2):
            errs.append(f"{tag}：year_offset 只能是 0、-1、-2")
        if y["measure"] not in MEASURE:
            errs.append(f"{tag}：measure 不在 {MEASURE} 里")
        if not y["components"] or not str(y["source_quote"]).strip():
            errs.append(f"{tag}：缺分项或出处")
        for c in y["components"]:
            if c.get("unit") not in UNITS or not isinstance(c.get("value_as_printed"), (int, float)) \
                    or isinstance(c.get("value_as_printed"), bool) or c["value_as_printed"] < 0 \
                    or not str(c.get("label_as_printed", "")).strip():
                errs.append(f"{tag}：分项不完整或单位不认识：{c}")
        if len({UNITS[c["unit"]][1] for c in y["components"] if c.get("unit") in UNITS}) > 1:
            errs.append(f"{tag}：分项里日均和年总量混用")
    return errs


def agree(a: dict, b: dict, period_end: str, tol: float = 0.005) -> list[str]:
    """两份记录在申报所属财年上是否一致；返回不一致的字段名。数值容差是相对 0.5%。"""
    if a["status"] != b["status"]:
        return ["status"]
    if a["status"] != "reported":
        return []
    ya, yb = (next(y for y in d["years"] if y["year_offset"] == 0) for d in (a, b))
    va, vb = to_bpd(ya, period_end), to_bpd(yb, period_end)
    out = [] if abs(va - vb) <= tol * max(va, vb, 1e-9) else ["oil_bpd"]
    return out + [k for k in ("includes_ngl",) if ya[k] != yb[k]]


# ---- 请求 ---------------------------------------------------------------------------------
_COMPONENT = {"label_as_printed": {"type": "string"}, "value_as_printed": {"type": "number"},
              "unit": {"type": "string", "enum": list(UNITS)}}
_YEAR = {
    "year_offset": {"type": "integer", "enum": [0, -1, -2]},
    "period_as_printed": {"type": "string"},
    "measure": {"type": "string", "enum": list(MEASURE)},
    "includes_ngl": {"type": "boolean"},
    "components": {"type": "array", "items": {"type": "object", "properties": _COMPONENT,
                                              "required": list(_COMPONENT), "additionalProperties": False}},
    "source_section": {"type": "string"}, "source_quote": {"type": "string"},
}
_FILE = {
    "status": {"type": "string", "enum": list(STATUS)},
    "evidence": {"type": "string"},
    "years": {"type": "array", "items": {"type": "object", "properties": _YEAR, "required": list(_YEAR),
                                         "additionalProperties": False}},
    "notes": {"type": "string"},
    "uncertain": {"type": "boolean"}, "uncertain_reason": {"type": "string"},
    "table_not_in_excerpt": {"type": "boolean"},
}
SCHEMA = {"type": "object", "properties": _FILE, "required": list(_FILE), "additionalProperties": False}


def _rules() -> str:
    """规程里写给标注者的工具说明和文件格式不进提示词，其余原文照搬。"""
    parts = re.split(r"(?m)^(?=## )", PROTOCOL_FILE.read_text())
    drop = {"For labellers: tools and files"}
    return "".join(p for p in parts if not (p.startswith("## ") and p[3:].split("\n", 1)[0].strip() in drop))


def system_prompt() -> str:
    return PROMPT_FILE.read_text().strip() + "\n\n# The rules\n\n" + _rules().strip()


def build_request(entry: dict, text: str, whole: bool = False) -> dict:
    """whole=False 送节选；whole=True 送整份正文（节选里没有产量表时的后备）。"""
    body = text if whole else excerpt(text)
    kind = "whole" if whole else "excerpts"
    user = (f'<filing company="{entry["company"]}" form="{entry["form"]}" period_end="{entry["period_end"]}" '
            f'content="{kind}">\n{body}\n</filing>\n\n'
            f'Read the crude oil production for the fiscal year ended {entry["period_end"]} and for any earlier '
            f"fiscal year printed beside it.")
    return {"model": MODEL, "max_tokens": MAX_TOKENS, "system": system_prompt(),
            "messages": [{"role": "user", "content": user}],
            "output_config": {"effort": EFFORT, "format": {"type": "json_schema", "schema": SCHEMA}}}


def prompt_hash() -> str:
    """提示词、规程、输出格式、模型、effort，加上节选和换算的源代码，联合哈希；跑之前写进预注册附录。"""
    import inspect
    obj = {"system": system_prompt(), "schema": SCHEMA, "model": MODEL, "effort": EFFORT, "max_tokens": MAX_TOKENS,
           "excerpt": [WINDOW, LOOK_BACK, PROSE_WINDOW, MAX_CHARS],
           "patterns": [p.pattern for p in (_ANCHOR, _OIL, _UNIT, _NUM, _COL)],
           "code": [inspect.getsource(f) for f in (excerpt, fiscal_year_days, to_bpd, build_request)]}
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


# ---- 调用与缓存（写于 2026-12-20，尚未对接口跑过；用假客户端测过流程）------------------------------
def raw_response(entry: dict, text: str, whole: bool = False, cl=None, offline: bool = False) -> tuple[dict, bool]:
    """返回 (缓存记录, 是否命中缓存)。缓存按请求哈希存放，重跑逐位复现；offline=True 时绝不调用接口。"""
    from . import holdback, llm      # 放在函数里：只算节选和换算的代码不需要 anthropic 包
    holdback.assert_free(entry["accession"])
    req = build_request(entry, text, whole)
    key = hashlib.sha256(json.dumps(req, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    path = CACHE / f"{entry['accession']}_{key[:16]}_{'whole' if whole else 'excerpt'}.json"
    if path.exists():
        rec = json.loads(path.read_text())
        assert rec["request_sha256"] == key, f"{path.name}: 缓存与请求不一致"
        return rec, True
    if offline:
        raise FileNotFoundError(f"{entry['accession']} 没有缓存")
    resp = llm._call(cl or llm.client(), req)
    rec = {"request_sha256": key, "prompt_sha256": prompt_hash(), "model": MODEL, "effort": EFFORT,
           "accession": entry["accession"], "whole": whole, "response": resp}
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rec, sort_keys=True, ensure_ascii=False, indent=1))
    return rec, False


def _parse(rec: dict, entry: dict) -> dict:
    resp = rec["response"]
    if resp.get("stop_reason") != "end_turn":
        raise RuntimeError(f"{entry['accession']}: stop_reason={resp.get('stop_reason')}，输出不可用")
    return json.loads(next(b["text"] for b in resp["content"] if b["type"] == "text"))


def read(entry: dict, text: str, cl=None, offline: bool = False) -> dict:
    """读一份年报的产量：先送节选；节选为空，或模型说节选里没有产量表，再送整份。

    返回模型输出加上 sent（excerpt / whole）、problems（check() 的结果）和各次调用的 usage。
    """
    usage, sent = [], "excerpt"
    doc = None
    if excerpt(text):
        rec, _ = raw_response(entry, text, False, cl, offline)
        doc = _parse(rec, entry)
        usage.append(rec["response"].get("usage", {}))
    if doc is None or doc["table_not_in_excerpt"]:
        rec, _ = raw_response(entry, text, True, cl, offline)
        doc, sent = _parse(rec, entry), "whole"
        usage.append(rec["response"].get("usage", {}))
    return {**doc, "sent": sent, "problems": check(doc), "usage": usage}
