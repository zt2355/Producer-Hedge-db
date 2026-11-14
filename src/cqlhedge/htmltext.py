"""把申报 HTML 线性化为纯文本行，供金标准标注时阅读（不暴露任何 XBRL 标签或属性）。

每个表格行 <tr> 输出为一行，单元格以 " | " 连接；表外文字按块级标签分行。
空单元格会被丢弃，所以默认输出看不出数值属于哪一列；cols=True 时每个单元格后附 "@列号"
（按 colspan 累计的起始列），可与表头行的列号对齐（数值常比表头偏右 1 列，因为 "$" 独占一格）。
inline XBRL 的隐藏区（ix:header）、脚本和样式整体丢弃。
"""
import re
from html.parser import HTMLParser

BLOCK = {"p", "div", "br", "li", "h1", "h2", "h3", "h4", "h5", "h6", "table", "tr", "hr", "title"}
SKIP = {"ix:header", "script", "style", "head"}


class _Lin(HTMLParser):
    def __init__(self, cols=False):
        super().__init__(convert_charrefs=True)
        self.cols, self.col, self.cell_col = cols, 0, 0
        self.span, self.pending = {}, {}   # 被上方 rowspan 占住的列 → 还要占几行
        self.lines, self.buf, self.row, self.cell = [], [], None, None
        self.skip = 0

    def _flush(self):
        t = re.sub(r"\s+", " ", "".join(self.buf)).strip()
        self.buf = []
        if t:
            self.lines.append(t)

    def handle_starttag(self, tag, attrs):
        if tag in SKIP:
            self.skip += 1
        elif self.skip:
            return
        elif tag == "tr":
            self._flush()
            self.row, self.col = [], 0
        elif tag in ("td", "th") and self.row is not None:
            while self.col in self.span:
                self.col += 1
            a = dict(attrs)
            cs, rs = (int(a[k]) if (a.get(k) or "").isdigit() else 1 for k in ("colspan", "rowspan"))
            self.cell, self.cell_col = [], self.col
            if rs > 1:
                self.pending.update({c: rs - 1 for c in range(self.col, self.col + cs)})
            self.col += cs
        elif tag in BLOCK and self.row is None:
            self._flush()

    def handle_endtag(self, tag):
        if tag in SKIP:
            self.skip = max(0, self.skip - 1)
        elif self.skip:
            return
        elif tag in ("td", "th") and self.cell is not None:
            t = re.sub(r"\s+", " ", "".join(self.cell)).strip()
            self.cell = None
            if t in (")", "%", ")%") and self.row:
                self.row[-1] = self.row[-1][0] + t, self.row[-1][1]
            elif t and t != "$":
                self.row.append((t, self.cell_col))
        elif tag == "tr" and self.row is not None:
            if self.row:
                self.lines.append("| " + " | ".join(f"{t} @{c}" if self.cols else t for t, c in self.row))
            self.row = None
            self.span = {c: n - 1 for c, n in self.span.items() if n > 1} | self.pending
            self.pending = {}
        elif tag == "table":
            self.span, self.pending = {}, {}
        elif tag in BLOCK and self.row is None:
            self._flush()

    def handle_data(self, d):
        if self.skip:
            return
        if self.cell is not None:
            self.cell.append(d)
        elif self.row is None:
            self.buf.append(d)


def linearize(html: str, cols: bool = False) -> list[str]:
    p = _Lin(cols)
    p.feed(html)
    p._flush()
    return p.lines
