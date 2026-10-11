"""探针：10-Q inline XBRL 里套保头寸（量、价、结算期）有没有被打标签。

用法：python3 scripts/probe_ixbrl.py <10-Q.htm> [...]
输出：每份文件中与衍生品相关的数值事实，按概念名汇总，附上下文的期间和维度。
"""
import re
import sys
from collections import Counter, defaultdict
from html.parser import HTMLParser

KEYWORDS = re.compile(
    r"deriv|hedg|swap|collar|floor|ceiling|put|call|notional|volume|bbl|barrel|price",
    re.I,
)


class IxParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.facts = []          # (name, contextRef, unitRef, scale, sign, text)
        self.contexts = {}       # id -> {"period": str, "dims": [(axis, member)]}
        self.units = {}          # id -> measure text
        self._fact = None
        self._ctx = None
        self._dim = None
        self._unit = None
        self._period_tag = None
        self._buf = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "ix:nonfraction":
            self._fact = [a.get("name"), a.get("contextref"), a.get("unitref"),
                          a.get("scale"), a.get("sign"), ""]
            self._buf = []
        elif tag == "xbrli:context":
            self._ctx = a.get("id")
            self.contexts[self._ctx] = {"period": "", "dims": []}
        elif self._ctx and tag in ("xbrli:startdate", "xbrli:enddate", "xbrli:instant"):
            self._period_tag = tag
            self._buf = []
        elif self._ctx and tag in ("xbrldi:explicitmember", "xbrldi:typedmember"):
            self._dim = a.get("dimension")
            self._buf = []
        elif tag == "xbrli:unit":
            self._unit = a.get("id")
            self.units[self._unit] = ""
        elif self._unit and tag == "xbrli:measure":
            self._buf = []

    def handle_data(self, data):
        self._buf.append(data)

    def handle_endtag(self, tag):
        text = "".join(self._buf).strip()
        if tag == "ix:nonfraction" and self._fact:
            self._fact[5] = text
            self.facts.append(tuple(self._fact))
            self._fact = None
        elif self._period_tag and tag == self._period_tag:
            p = self.contexts[self._ctx]["period"]
            self.contexts[self._ctx]["period"] = (p + ".." if p else "") + text
            self._period_tag = None
        elif self._dim and tag in ("xbrldi:explicitmember", "xbrldi:typedmember"):
            self.contexts[self._ctx]["dims"].append((self._dim, text))
            self._dim = None
        elif tag == "xbrli:context":
            self._ctx = None
        elif self._unit and tag == "xbrli:measure":
            self.units[self._unit] += ("/" if self.units[self._unit] else "") + text
        elif tag == "xbrli:unit":
            self._unit = None


def probe(path):
    p = IxParser()
    with open(path, encoding="utf-8", errors="replace") as f:
        p.feed(f.read())
    prefix_count = Counter(n.split(":")[0] for n, *_ in p.facts if n)
    print(f"\n===== {path}")
    print(f"数值事实 {len(p.facts)} 个；前缀分布 {dict(prefix_count)}")

    by_name = defaultdict(list)
    for name, ctx, unit, scale, sign, text in p.facts:
        c = p.contexts.get(ctx, {})
        dims = c.get("dims", [])
        hit = KEYWORDS.search(name or "") or any(KEYWORDS.search(d + m) for d, m in dims)
        if hit:
            by_name[name].append((text, p.units.get(unit, unit), c.get("period"), dims))

    for name, rows in sorted(by_name.items()):
        units = Counter(r[1] for r in rows)
        print(f"\n  {name}  ×{len(rows)}  单位 {dict(units)}")
        for text, unit, period, dims in rows[:4]:
            d = "; ".join(f"{ax.split(':')[-1]}={m.split(':')[-1]}" for ax, m in dims)
            print(f"      {text:>12} {unit or '':<14} {period}  [{d}]")
        if len(rows) > 4:
            print(f"      ... 另 {len(rows) - 4} 条")


if __name__ == "__main__":
    for path in sys.argv[1:]:
        probe(path)
