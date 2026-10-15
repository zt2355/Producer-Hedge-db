"""打印某公司某期申报 HTML 中疑似原油套保表的表格（用于调研结构，非抽取）。

用法：python3 scripts/show_hedge_tables.py <CIK> <period_end> [form]
会拒绝金标准申报（gold/split.json），避免在标注前看到它们。
"""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cqlhedge.edgar import fetch, filings  # noqa: E402

KEY = re.compile(r"Bbls?\b|BO/d|Bopd|barrels", re.I)
HEDGE = re.compile(r"swap|collar|put|call|floor|ceiling|derivative|hedg", re.I)


class Tables(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables, self.depth, self.cur, self.row, self.cell = [], 0, None, None, None

    def handle_starttag(self, t, a):
        if t == "table":
            self.depth += 1
            if self.depth == 1:
                self.cur = []
        elif t == "tr" and self.cur is not None:
            self.row = []
        elif t in ("td", "th") and self.row is not None:
            self.cell = []

    def handle_endtag(self, t):
        if t in ("td", "th") and self.cell is not None:
            self.row.append(re.sub(r"\s+", " ", "".join(self.cell)).strip())
            self.cell = None
        elif t == "tr" and self.row is not None:
            r = [c for c in self.row if c not in ("", "$", "%", ")")]
            if r:
                self.cur.append(r)
            self.row = None
        elif t == "table":
            self.depth -= 1
            if self.depth == 0:
                self.tables.append(self.cur)
                self.cur = None

    def handle_data(self, d):
        if self.cell is not None:
            self.cell.append(d)


def is_gold(cik, form, period):
    split = json.loads((ROOT / "gold" / "split.json").read_text())
    companies = {c["cik"]: k for k in ("dev", "test") for c in split[k]}
    if cik not in companies:
        return False
    return {"form": form, "period_end": period} in split["gold_filings"][companies[cik]]


def main(cik, period, form="10-Q"):
    if is_gold(cik, form, period):
        sys.exit(f"{cik} {form} {period} 是金标准申报，标注前不得查看")
    f = next(x for x in filings(cik) if x["form"] == form and x["period_end"] == period)
    p = Tables()
    p.feed(fetch(f["url"]).decode("utf-8", "replace"))
    print(f"== {f['company']} {form} {period} {f['url']}")
    for i, t in enumerate(p.tables):
        text = " ".join(" ".join(r) for r in t)
        if len(t) > 2 and KEY.search(text) and HEDGE.search(text):
            print(f"--- table {i} ({len(t)} rows)")
            for r in t[:30]:
                print("  " + " | ".join(r)[:230])


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2], *(sys.argv[3:4]))
