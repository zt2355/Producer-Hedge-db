"""LLM 抽取（PREREG 附录 H）：模型读线性化后的整份申报正文，按金标准标注规程输出头寸行。

- 提示词 = prompts/extract_v1.md + 数据字典 + 标注规程里与"怎么填"有关的章节，原文拼接，
  这样抽取器和标注者用的是同一套规则；只对开发集写的"已知披露写法"一节不放进去，避免把
  开发集公司的提示带进提示词。
- 输出用结构化输出（output_config.format）约束成与标签文件同形的 JSON，转换与校验复用 gold.to_position。
- 现行模型不接受 temperature 等采样参数：每次调用的原始响应按"请求哈希 + 运行编号"缓存到
  data/llm_cache/，从缓存重跑必须逐位复现；运行间差异用不同运行编号的独立调用来测。
- 测试集申报默认拒绝处理，开封时才显式放行（PREREG 第 6 节）。
"""
import hashlib
import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone

from .config import DATA, ROOT, env_value
from .edgar import fetch
from .gold import to_position
from .htmltext import linearize
from .schema import INDEXES, INSTRUMENTS, STATUS, VOLUME_BASIS, HedgePosition, validate

MODEL = "claude-opus-5-5"      # 附录 H：开封前不换
EFFORT = "high"
MAX_TOKENS = 64000
PROMPT_FILE = ROOT / "prompts" / "extract_v1.md"
CACHE = DATA / "llm_cache"
PRICE_USD_PER_MTOK = {"input": 4.0, "output": 20.0}   # claude-opus-5-5 标准价；批量接口减半

# 从两份规则文档里去掉的章节：写给标注者的工具/流程说明，以及只描述开发集公司的一节
_DROP = {"Ground rules", "File format", "Independence and review",
         "Known disclosure patterns (from dev non-gold filings)"}
_NUM_OR_NULL = {"anyOf": [{"type": "number"}, {"type": "null"}]}
_PRICES = ("swap_price", "floor_price", "sub_floor_price", "ceiling_price", "differential", "deferred_premium")
_ROW = {
    "instrument": {"type": "string", "enum": list(INSTRUMENTS)},
    "index": {"type": "string", "enum": list(INDEXES)},
    "settle_start": {"type": "string"}, "settle_end": {"type": "string"},
    "volume_as_printed": {"type": "number"},
    "volume_basis": {"type": "string", "enum": list(VOLUME_BASIS)},
    **{k: _NUM_OR_NULL for k in _PRICES},
    "status": {"type": "string", "enum": list(STATUS)},
    "subsequent_event": {"type": "boolean"},
    "instrument_as_printed": {"type": "string"}, "index_as_printed": {"type": "string"},
    "settle_as_printed": {"type": "string"}, "index_reference": {"type": "string"},
    "source_locations": {"type": "array", "items": {"type": "string"}},
    "source_quote": {"type": "string"}, "notes": {"type": "string"},
    "uncertain": {"type": "boolean"}, "uncertain_reason": {"type": "string"},
}
_FILE = {
    "table_as_of": {"type": "string"},
    "labeller_notes": {"type": "string"},
    "file_uncertain": {"type": "boolean"}, "file_uncertain_reason": {"type": "string"},
    "no_crude_positions": {"type": "boolean"}, "no_position_evidence": {"type": "string"},
    "positions": {"type": "array", "items": {"type": "object", "properties": _ROW,
                                             "required": list(_ROW), "additionalProperties": False}},
}
SCHEMA = {"type": "object", "properties": _FILE, "required": list(_FILE), "additionalProperties": False}


def _sections(md: str) -> str:
    """去掉 _DROP 里的二级章节（"## 标题" 到下一个 "## " 之前），其余原样保留。"""
    parts = re.split(r"(?m)^(?=## )", md)
    return "".join(p for p in parts if not (p.startswith("## ") and p[3:].split("\n", 1)[0].strip() in _DROP))


def system_prompt() -> str:
    docs = ROOT / "docs"
    return "\n\n".join([
        PROMPT_FILE.read_text().strip(),
        "# Document 1: data dictionary\n\n" + _sections((docs / "data_dictionary.md").read_text()).strip(),
        "# Document 2: labelling protocol\n\n" + _sections((docs / "gold_labelling_protocol.md").read_text()).strip(),
    ])


def filing_text(entry: dict) -> str:
    """与标注者看到的同一份线性化正文（带列号）。

    早年的纯文本申报（.txt，表格靠空格对齐）不经过 HTML 线性化：逐行原样保留、只去掉行尾空白，
    否则列对齐会被破坏；这类文本没有 "| " 行和列号（PREREG 附录 Q）。
    """
    raw = fetch(entry["url"]).decode("utf-8", "replace")
    if entry["url"].lower().endswith(".txt") and not re.search(r"<(html|table|td)\b", raw, re.I):
        return "\n".join(line.rstrip() for line in raw.splitlines())
    return "\n".join(linearize(raw, cols=True))


def build_request(entry: dict, text: str) -> dict:
    user = (f'<filing company="{entry["company"]}" form="{entry["form"]}" period_end="{entry["period_end"]}">\n'
            f"{text}\n</filing>\n\n"
            f'Extract the crude oil hedge positions from this {entry["form"]} for the period ended '
            f'{entry["period_end"]}.')
    return {"model": MODEL, "max_tokens": MAX_TOKENS, "system": system_prompt(),
            "messages": [{"role": "user", "content": user}],
            "output_config": {"effort": EFFORT, "format": {"type": "json_schema", "schema": SCHEMA}}}


def sha(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def prompt_hash() -> str:
    """提示词、输出格式、模型和 effort 的联合哈希；开封前写进预注册附录。"""
    return sha({"system": system_prompt(), "schema": SCHEMA, "model": MODEL, "effort": EFFORT,
                "max_tokens": MAX_TOKENS})


def client():
    import anthropic
    key = env_value("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError("需要 ANTHROPIC_API_KEY（环境变量或 .env.local），由用户本人创建并设消费上限")
    return anthropic.Anthropic(api_key=key, max_retries=4)


def _call(cl, req: dict) -> dict:
    with cl.messages.stream(**req) as stream:
        msg = stream.get_final_message()
    return msg.to_dict()


def raw_response(entry: dict, run: int = 0, text: str | None = None, cl=None, offline: bool = False,
                 allow_test: bool = False) -> tuple[dict, bool]:
    """返回 (缓存记录, 是否命中缓存)。offline=True 时缓存没有就报错，绝不调用接口。"""
    assert entry["set"] != "test" or allow_test, "测试集申报只在开封时处理（PREREG 第 6 节）"
    req = build_request(entry, filing_text(entry) if text is None else text)
    key = sha(req)
    path = CACHE / f"{entry['accession']}_{key[:16]}_r{run}.json"
    if path.exists():
        rec = json.loads(path.read_text())
        assert rec["request_sha256"] == key, f"{path.name}: 缓存与请求不一致"
        return rec, True
    if offline:
        raise FileNotFoundError(f"{entry['accession']} 运行 {run} 没有缓存；先跑 scripts/extract_llm.py")
    resp = _call(cl or client(), req)
    rec = {"request_sha256": key, "prompt_sha256": prompt_hash(), "model": MODEL, "effort": EFFORT,
           "accession": entry["accession"], "run": run,
           "created_utc": f"{datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ}", "response": resp}
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rec, sort_keys=True, ensure_ascii=False, indent=1))
    return rec, False


@dataclass
class Extraction:
    doc: dict                                   # 模型输出加上申报标识，与标签文件同形
    positions: list = field(default_factory=list)   # list[HedgePosition]，与 doc["positions"] 的下标对应见 rows
    rows: list = field(default_factory=list)        # 每个 position 对应的 doc 行下标
    problems: list = field(default_factory=list)    # 无法转换或校验未过的行，逐条说明
    usage: dict = field(default_factory=dict)
    cached: bool = False


def parse(rec: dict, entry: dict) -> Extraction:
    resp = rec["response"]
    if resp.get("stop_reason") != "end_turn":
        raise RuntimeError(f"{entry['accession']}: stop_reason={resp.get('stop_reason')}，输出不可用")
    out = json.loads(next(b["text"] for b in resp["content"] if b["type"] == "text"))
    doc = {**{k: entry[k] for k in ("cik", "company", "set", "form", "period_end", "accession", "url")}, **out}
    ex = Extraction(doc=doc, usage=resp.get("usage", {}))
    if doc["no_crude_positions"] != (not doc["positions"]):
        ex.problems.append("no_crude_positions 与 positions 是否为空不一致")
    for i, row in enumerate(doc["positions"]):
        row = {k: v for k, v in row.items() if v is not None}
        try:
            p: HedgePosition = to_position(doc, row)
        except (TypeError, ValueError, KeyError, ZeroDivisionError) as e:
            ex.problems.append(f"第 {i} 行无法转换，已丢弃：{e!r}")
            continue
        p.extraction_method = "llm"
        errs = validate(p)
        if errs:   # 保留该行（丢掉会掩盖错误），只记录
            ex.problems.append(f"第 {i} 行校验未过：" + "；".join(errs))
        ex.positions.append(p)
        ex.rows.append(i)
    return ex


def extract(entry: dict, run: int = 0, **kw) -> Extraction:
    rec, cached = raw_response(entry, run, **kw)
    ex = parse(rec, entry)
    ex.cached = cached
    return ex


def xbrl_confirmed(row: dict, hedge_values: set) -> dict:
    """行里每个数字是否等于该申报某个套保 XBRL 事实的值（允许千倍单位差）；附录 H 的"核对"。"""
    return {k: round(abs(row[k]), 4) in hedge_values for k in ("volume_as_printed", *_PRICES)
            if row.get(k) is not None}


def hedge_values(facts) -> set:
    return {round(abs(f.value) * k, 4) for f in facts if isinstance(f.value, (int, float)) for k in (1, 1e3, 1e-3)}


def cost_usd(usage: dict, batch: bool = False) -> float:
    i = usage.get("input_tokens", 0) + usage.get("cache_creation_input_tokens", 0) \
        + usage.get("cache_read_input_tokens", 0)
    c = (i * PRICE_USD_PER_MTOK["input"] + usage.get("output_tokens", 0) * PRICE_USD_PER_MTOK["output"]) / 1e6
    return c / 2 if batch else c
