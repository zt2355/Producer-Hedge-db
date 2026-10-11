"""探针：历年 10-Q 的 XBRL 实例里，套保量和价有没有带维度的标签。

对每份申报取 XBRL 实例（inline 申报用 SEC 抽出的 *_htm.xml），统计套保相关概念的事实数，
并列出原油量的维度成员，用来判断工具类型、定价基准、结算期能否从标签里还原。
用法：python3 scripts/probe_xbrl_history.py
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge.edgar import fetch, filings  # noqa: E402

COMPANIES = {1090012: "Devon", 1539838: "Diamondback", 821189: "EOG"}
YEARS = ("2013", "2017", "2020", "2023")
VOLUME = re.compile(r"NonmonetaryNotionalAmount", re.I)
PRICE = re.compile(r"(Floor|Cap|Ceiling|Swap\w*Price|StrikePrice|FixedPrice|Differential)", re.I)
XBRLI = "{http://www.xbrl.org/2003/instance}"
XBRLDI = "{http://xbrl.org/2006/xbrldi}"


def instance_url(f):
    base = f["url"].rsplit("/", 1)[0]
    idx = json.loads(fetch(base + "/index.json"))
    names = [i["name"] for i in idx["directory"]["item"]]
    inline = [n for n in names if n.endswith("_htm.xml")]
    if inline:
        return f"{base}/{inline[0]}"
    plain = [n for n in names if n.endswith(".xml") and not re.search(
        r"_(cal|def|lab|pre)\.xml$|FilingSummary|MetaLinks", n)]
    return f"{base}/{plain[0]}" if plain else None


def parse(xml_bytes):
    root = ET.fromstring(xml_bytes)
    ctx_dims = {}
    for c in root.iter(XBRLI + "context"):
        dims = [m.text.strip().split(":")[-1] for m in c.iter()
                if m.tag in (XBRLDI + "explicitMember", XBRLDI + "typedMember") and m.text]
        ctx_dims[c.get("id")] = dims
    facts = []
    for el in root:
        ctx = el.get("contextRef")
        if ctx is None:
            continue
        name = el.tag.split("}")[-1]
        facts.append((name, el.text, el.get("unitRef"), ctx_dims.get(ctx, [])))
    return facts


def main():
    for cik, label in COMPANIES.items():
        for f in filings(cik, forms=("10-Q",)):
            if f["period_end"][5:7] != "06" or f["period_end"][:4] not in YEARS:
                continue
            url = instance_url(f)
            if not url:
                print(f"{label} {f['period_end']}: 找不到 XBRL 实例")
                continue
            facts = parse(fetch(url))
            vol = [x for x in facts if VOLUME.search(x[0])]
            price = [x for x in facts if PRICE.search(x[0]) and x[3]]
            dimmed = sum(1 for x in vol if x[3])
            print(f"\n{label} {f['period_end']} inline={f['is_inline_xbrl']}: "
                  f"量事实 {len(vol)}（带维度 {dimmed}），价格事实 {len(price)}；"
                  f"量概念 {dict(Counter(x[0] for x in vol))}；单位 {dict(Counter(x[2] for x in vol))}")
            for name, val, unit, dims in vol[:6]:
                print(f"    {val:>12}  {'; '.join(dims)}")
            if len(vol) > 6:
                print(f"    ... 另 {len(vol) - 6} 条")


if __name__ == "__main__":
    main()
