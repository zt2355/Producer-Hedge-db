"""生成附录 N 的两份作者核对清单（都不依赖模型写的标签）。种子 20261120。

A 精确率：从 15 家新公司的全部抽取行里均匀随机抽 30 行（按 CIK、接收时间、申报内顺序排序后抽），逐字段对照原文。
B 召回：抽 4 份至少有一行的申报（28 份金标准申报里 2 份、新公司里 2 份）。作者不看抽取结果，自己在原文里
  找出所有带量和价格的原油衍生品头寸、数行数；答案（各位置的抽取行数）另存一个文件，数完再对照。
输出 gold/review/check_A_precision.md、check_B_recall.md、check_B_key.md。用法：python3 scripts/author_checks.py
"""
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge import llm  # noqa: E402
from cqlhedge.gold import GOLD, manifest  # noqa: E402
from gold_review_sheet import describe  # noqa: E402
from run_window import window_filings  # noqa: E402

SEED, N_ROWS = 20261120, 30


def extracted(f):
    ex = llm.extract(f, 0, offline=True, allow_test=True)
    return [ex.doc["positions"][i] for i in ex.rows]


def main():
    pool = window_filings("pool")
    order = {f["accession"]: i for i, f in enumerate(pool)}       # window_filings 已按 CIK、接收时间排序
    rows = [(f, i, r) for f in pool for i, r in enumerate(extracted(f))]
    rows.sort(key=lambda x: (order[x[0]["accession"]], x[1]))
    assert rows, "新公司没有任何抽取行"
    picked = [rows[i] for i in sorted(random.Random(SEED).sample(range(len(rows)), min(N_ROWS, len(rows))))]
    out = ["# 核对 A：新公司抽取行的精确率（PREREG 附录 N）", "",
           f"15 家新公司共抽取 {len(rows)} 行，按种子 {SEED} 随机抽 {len(picked)} 行。这些行是抽取器的直接输出，没有标注者写过标签。",
           "", "做法与之前的清单相同：点开链接，按\"原文位置\"和\"原文\"找到那一行，逐项核对\"抽取\"，在结论处打勾。"
           "任何一个字段不对就算不一致，请写明是哪个字段、原文是什么。", ""]
    for j, (f, i, r) in enumerate(picked, 1):
        out += [f"### A-{j:02d} {f['company']} {f['form']} {f['period_end']}（第 {i} 行{'，抽取器自己标了存疑' if r['uncertain'] else ''}）",
                f"- 链接：{f['url']}", f"- 原文位置：{'；'.join(map(str, r['source_locations']))}",
                f"- 原文：`{r['source_quote']}`", f"- 抽取：{describe(r)}"]
        if r["uncertain"]:
            out.append(f"- 存疑原因：{r['uncertain_reason']}")
        if r["notes"]:
            out.append(f"- 备注：{r['notes']}")
        out += ["- 结论：[ ] 一致  [ ] 不一致，说明：", ""]
    (GOLD / "review" / "check_A_precision.md").write_text("\n".join(out) + "\n")

    rng = random.Random(SEED)
    gold = [e for e in manifest() if extracted(e)]
    new = [f for f in pool if extracted(f)]
    chosen = rng.sample(gold, 2) + rng.sample(new, 2)
    form = ["# 核对 B：有没有漏掉的头寸（PREREG 附录 N）", "",
            "这一项不看任何抽取结果或标签。对下面 4 份申报，各花 10–15 分钟：", "",
            "1. 打开链接，用页内搜索依次搜 `swap`、`collar`、`put`、`derivative`、`hedg`、`Bbl`。",
            "2. 找出每一处给出**原油**衍生品头寸、且同时有数量和价格的表或句子。常见位置：财务报表附注里的衍生品附注、",
            "   MD&A、Item 3（10-Q）或 Item 7A（10-K）、期后事项。只有天然气或 NGL 的不算；只给公允价值、没有逐笔量和价格的不算；",
            "   报告期内已经结算完的不算。",
            "3. 对每一处，写下它在哪里、表是截至哪一天的、有几行原油头寸（最细的那一层：有分季度就数季度，不数合计行）。",
            "   同一张表在两处重复出现，两处都记下来并注明\"与某处相同\"。",
            "4. 四份都数完之后，再打开 `check_B_key.md` 对照，把差异写在每份末尾。", ""]
    key = ["# 核对 B 的对照答案（数完再看）", "",
           "每份申报列出抽取器输出的行数，以及这些行引用的位置。同一头寸在多处出现时只算一行，位置会列出多个。",
           "抽取规则里有两条会让行数少于你数到的：同一头寸重复出现只记一行；已有期末时点的表时，晚于期末的整张表不采用。", ""]
    for j, f in enumerate(chosen, 1):
        rs = extracted(f)
        form += [f"## B-{j} {f['company']} {f['form']} {f['period_end']}", f"- 链接：{f['url']}", "",
                 "| 位置（章节、表名） | 表的截止日期 | 原油头寸行数 | 备注（如\"与上一处相同\"\"期后新增\"） |", "|---|---|---|---|",
                 "| | | | |", "| | | | |", "| | | | |", "",
                 "- 与对照答案比较后的结论：[ ] 行数一致  [ ] 有差异，说明：", ""]
        loc = Counter(" + ".join(map(str, r["source_locations"])) for r in rs)
        sub = sum(bool(r["subsequent_event"]) for r in rs)
        key += [f"## B-{j} {f['company']} {f['form']} {f['period_end']}",
                f"- 抽取行数：{len(rs)}（其中期后事项 {sub} 行）"]
        key += [f"  - {n} 行：{k}" for k, n in loc.items()]
        key += [f"- 抽取器的文件级备注：{llm.extract(f, 0, offline=True, allow_test=True).doc['labeller_notes'] or '无'}", ""]
    (GOLD / "review" / "check_B_recall.md").write_text("\n".join(form) + "\n")
    (GOLD / "review" / "check_B_key.md").write_text("\n".join(key) + "\n")
    print(f"A：{len(rows)} 行里抽 {len(picked)} 行，来自 {len({x[0]['cik'] for x in picked})} 家公司；"
          f"B：{[(f['company'][:16], f['form'], f['period_end']) for f in chosen]}")


if __name__ == "__main__":
    main()
