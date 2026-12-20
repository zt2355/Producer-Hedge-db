"""标注金标准时阅读申报原文的唯一入口：输出去掉全部 XBRL 标签的纯文本，并记访问日志。

用法（申报由 gold/manifest.json 的序号 N 指定）：
  python3 scripts/gold_view.py N find 'REGEX'      列出匹配行的行号和摘要（不区分大小写）
  python3 scripts/gold_view.py N lines A B         打印第 A 到 B 行（表格行以 "| " 开头）
  python3 scripts/gold_view.py N cols A B          同上，但每个单元格后附 "@列号"，用于把数值对到表头的列
                                                   （空单元格被丢弃，不看列号无法分辨数值属于哪一列）
每次调用都在 gold/access_log.csv 追加一行（时间、申报、操作、调用者），用于审计"谁在何时看过哪份
金标准申报"。调用者由环境变量 GOLD_VIEWER 给出（如 labeller-A）；未设置则拒绝运行。
"""
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge.edgar import fetch  # noqa: E402
from cqlhedge.gold import GOLD, manifest  # noqa: E402
from cqlhedge.htmltext import linearize  # noqa: E402


def main(argv):
    who = os.environ.get("GOLD_VIEWER", "").strip()
    if not who:
        sys.exit("必须设置环境变量 GOLD_VIEWER（标注者代号）")
    e = manifest()[int(argv[0])]
    if e["set"] == "hist_reserve" and not (GOLD / "hist_reserve_released").exists():
        sys.exit("备用集（hist_reserve）在预注册附录放行之前不对任何人开放")
    with (GOLD / "access_log.csv").open("a") as fh:
        fh.write(f"{datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ},{e['set']},{e['cik']},{e['form']},"
                 f"{e['period_end']},{argv[1]},{who}\n")
    lines = linearize(fetch(e["url"]).decode("utf-8", "replace"), cols=argv[1] == "cols")
    if argv[1] == "find":
        pat = re.compile(argv[2], re.I)
        hits = [(i, s) for i, s in enumerate(lines) if pat.search(s)]
        print(f"{e['company']} {e['form']} {e['period_end']}：共 {len(lines)} 行，匹配 {len(hits)} 行")
        for i, s in hits[:400]:
            print(f"{i:>6}: {s[:200]}")
    elif argv[1] in ("lines", "cols"):
        a, b = int(argv[2]), int(argv[3])
        assert b - a <= 400, "一次最多 400 行"
        for i in range(max(0, a), min(len(lines), b + 1)):
            print(f"{i:>6}: {lines[i]}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
