"""金标准标签的读写与校验（规则见 docs/gold_labelling_protocol.md、PREREG.md 第 4 节）。"""
import json
from dataclasses import fields
from pathlib import Path

from .schema import HedgePosition, total_to_bpd, validate

ROOT = Path(__file__).resolve().parents[2]
GOLD = ROOT / "gold"
LABEL_ONLY = ("uncertain", "uncertain_reason", "source_quote")   # 标签文件独有、不属于 HedgePosition 的键
HEADER = ("cik", "company", "set", "form", "period_end", "accession", "url", "labeller", "labelled_on",
          "table_as_of", "no_crude_positions", "no_position_evidence", "labeller_notes", "positions")
_FIELDS = {f.name for f in fields(HedgePosition)}


def manifest() -> list[dict]:
    return json.loads((GOLD / "manifest.json").read_text())


def label_path(entry: dict, variant: str = "labels") -> Path:
    return GOLD / variant / entry["set"] / f"{entry['cik']}_{entry['period_end']}_{entry['form']}.json"


def to_position(doc: dict, row: dict) -> HedgePosition:
    """标签行 → HedgePosition。volume_bpd 一律由代码按 volume_as_printed 和结算期算出，标注者不填。"""
    kw = {k: v for k, v in row.items() if k in _FIELDS}
    kw.update(cik=doc["cik"], accession=doc["accession"], form=doc["form"], period_end=doc["period_end"],
              commodity="crude_oil", extraction_method="manual")
    v = row["volume_as_printed"]
    kw["volume_bpd"] = v if row["volume_basis"] == "per_day" else total_to_bpd(v, row["settle_start"],
                                                                                row["settle_end"])
    return HedgePosition(**kw)


def check(doc: dict, entry: dict | None = None) -> list[str]:
    """返回一份标签文件的全部问题；空列表表示通过。"""
    errs = [f"缺文件级字段 {k}" for k in HEADER if k not in doc]
    if errs:
        return errs
    if entry:
        errs += [f"{k} 与 manifest 不一致" for k in ("cik", "form", "period_end", "accession", "set")
                 if doc[k] != entry[k]]
    if doc["no_crude_positions"] != (len(doc["positions"]) == 0):
        errs.append("no_crude_positions 与 positions 是否为空不一致")
    if doc["no_crude_positions"] and not doc["no_position_evidence"].strip():
        errs.append("无头寸时必须在 no_position_evidence 里抄录依据")
    if doc.get("file_uncertain") and not str(doc.get("file_uncertain_reason", "")).strip():
        errs.append("文件级标了不确定但没写原因")
    for i, row in enumerate(doc["positions"]):
        extra = set(row) - _FIELDS - set(LABEL_ONLY)
        if extra:
            errs.append(f"第 {i} 行有未知键 {sorted(extra)}")
        if "volume_bpd" in row:
            errs.append(f"第 {i} 行不应填写 volume_bpd")
        missing = [k for k in ("instrument", "index", "settle_start", "settle_end", "volume_as_printed",
                               "volume_basis", "source_quote", "source_locations", "uncertain") if k not in row]
        if missing:
            errs.append(f"第 {i} 行缺 {missing}")
            continue
        if not str(row["source_quote"]).strip() or not row["source_locations"]:
            errs.append(f"第 {i} 行缺出处")
        if row["uncertain"] and not str(row.get("uncertain_reason", "")).strip():
            errs.append(f"第 {i} 行标了不确定但没写原因")
        try:
            errs += [f"第 {i} 行：{e}" for e in validate(to_position(doc, row))]
        except (TypeError, ValueError) as e:
            errs.append(f"第 {i} 行无法解析：{e}")
    return errs
