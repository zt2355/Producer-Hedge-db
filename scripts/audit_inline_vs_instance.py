"""审计：同一份申报的两套算法——inline HTML 直接解析（自行处理 sign/scale/破折号）
与 SEC 抽出的 XBRL 实例（xbrl.parse_instance）——套保事实的数值必须逐一相等。

用法：python3 scripts/audit_inline_vs_instance.py <inline.htm> <CIK> <accession>
"""
import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge.edgar import fetch, filings, instance_url  # noqa: E402
from cqlhedge.xbrl import hedge_facts, parse_instance  # noqa: E402

TAG = re.compile(r"<ix:nonFraction\b([^>]*)>(.*?)</ix:nonFraction>", re.S | re.I)
ATTR = re.compile(r'(\w[\w:-]*)="([^"]*)"')
DASHES = {"—", "–", "-", ""}
ZERO_WORDS = {"no", "none", "zero", "nil"}  # ixt-sec:numwordsen


def inline_values(path):
    out = {}
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    for attrs, inner in TAG.findall(text):
        a = dict(ATTR.findall(attrs))
        if a.get("xsi:nil") == "true":
            out[(a["name"], a["contextRef"])] = None
            continue
        raw = html.unescape(re.sub(r"<[^>]+>", "", inner)).strip()
        if raw in DASHES or raw.lower() in ZERO_WORDS or "zerodash" in a.get("format", "") \
                or "fixed-zero" in a.get("format", ""):
            v = 0.0
        else:
            try:
                v = float(raw.replace(",", "").replace(" ", ""))
            except ValueError:
                print(f"    无法解析 {a['name']} {raw!r}（format={a.get('format')}），跳过")
                continue
        v *= 10 ** int(a.get("scale", "0"))
        if a.get("sign") == "-":
            v = -v
        out[(a["name"], a["contextRef"])] = v
    return out


def main(htm, cik, accession):
    f = next(r for r in filings(cik) if r["accession"] == accession)
    inst = {(x.concept, x.context_id): x.value for x in hedge_facts(parse_instance(fetch(instance_url(f))))}
    inl = inline_values(htm)
    missing = [k for k in inst if k not in inl]
    diff = [(k, inst[k], inl[k]) for k in inst if k in inl and
            not (inst[k] is None and inl[k] is None) and
            (inst[k] is None or inl[k] is None or abs(inst[k] - inl[k]) > 1e-9)]
    print(f"{accession}: 实例中套保事实 {len(inst)} 个；inline 中找不到 {len(missing)} 个；数值不一致 {len(diff)} 个")
    for row in (missing + diff)[:10]:
        print("   ", row)
    return 1 if missing or diff else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], int(sys.argv[2]), sys.argv[3]))
