"""老年报金标准的作者核对清单（PREREG 附录 AA、AB；抽查比例与第 4 节的测试集相同）。

套保行：全部不确定行 + 其余行按固定种子随机抽 30%（向上取整）；标注者对整份申报的结论有保留的，
另列文件级核对。产量：每份申报一条，全部核对。
输出 gold/review/review_hist.md（中文，给作者看）。屏幕只打印条数；主会话不打开这份清单。
清单生成后不要重跑：重跑会覆盖作者打的勾，所以文件已存在时拒绝运行，除非加 --force。
用法：python3 scripts/hist_review_sheet.py [--force]
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge import production  # noqa: E402
from cqlhedge.gold import GOLD, label_path, manifest  # noqa: E402
from gold_review_sheet import describe  # noqa: E402
from production_gold import path as production_path  # noqa: E402

SEED = 20261220
SHARE = 0.30
SET = "hist"
OUT = GOLD / "review" / "review_hist.md"
UNIT = {"bbl": "桶（全年）", "mbbl": "千桶（全年）", "mmbbl": "百万桶（全年）", "bbl_per_day": "桶/日",
        "mbbl_per_day": "千桶/日"}
STATUS = {"no_oil_production": "这一年没有原油产量", "not_disclosed": "有产量但年报没有单独印出原油数字"}


def main():
    if OUT.exists() and "--force" not in sys.argv:
        sys.exit(f"{OUT.name} 已存在；重跑会覆盖作者的勾选。确实要重做请加 --force")
    entries = [e for e in manifest() if e["set"] == SET]
    rows, files, prod = [], [], []
    for e in entries:
        d = json.loads(label_path(e).read_text())
        if d.get("file_uncertain"):
            files.append((e, d))
        rows += [(e, i, r) for i, r in enumerate(d["positions"])]
        prod.append((e, json.loads(production_path(e).read_text())))
    unc = [x for x in rows if x[2]["uncertain"]]
    rest = [x for x in rows if not x[2]["uncertain"]]
    k = math.ceil(SHARE * len(rest))
    picked = unc + [rest[i] for i in sorted(random.Random(SEED).sample(range(len(rest)), k))]
    out = ["# 老年报金标准抽查清单（2006–2023 财年的 10-K，开封集 18 份）", "",
           f"三部分：文件级核对 {len(files)} 份；套保行 {len(picked)} 行（不确定的 {len(unc)} 行全部列出，其余 "
           f"{len(rest)} 行按种子 {SEED} 随机抽 30% 即 {k} 行）；产量 {len(prod)} 条（每份申报一条，全部核对）。", "",
           "做法：点开链接，在页面里搜\"原文\"里的数字找到那一行，核对\"标注\"是否与原文一致，在结论处把 [ ] 改成 [x]。"
           "套保字段的含义见 docs/data_dictionary.md，产量的口径见 docs/production_protocol.md。"
           "不一致的写明哪个字段、原文是什么。", ""]
    out += ["## 一、文件级核对（标注者对整份申报的结论有保留）", ""]
    for j, (e, d) in enumerate(files, 1):
        out += [f"### HF-{j:02d} {e['company']} {e['form']} {e['period_end']}", f"- 链接：{e['url']}",
                f"- 标注结论：{'没有原油头寸' if d['no_crude_positions'] else str(len(d['positions'])) + ' 行原油头寸'}",
                f"- 保留原因：{d.get('file_uncertain_reason', '')}",
                f"- 依据：{d.get('no_position_evidence', '')}",
                f"- 标注者备注：{d.get('labeller_notes', '')}",
                "- 结论：[ ] 同意  [ ] 不同意，说明：", ""]
    out += ["## 二、套保行逐行核对", ""]
    for j, (e, i, r) in enumerate(picked, 1):
        out += [f"### H-{j:02d} {e['company']} {e['form']} {e['period_end']}（第 {i} 行{'，不确定' if r['uncertain'] else ''}）",
                f"- 链接：{e['url']}", f"- 原文位置：{'；'.join(map(str, r['source_locations']))}",
                f"- 原文：`{r['source_quote']}`", f"- 标注：{describe(r)}"]
        if r["uncertain"]:
            out.append(f"- 不确定原因：{r.get('uncertain_reason', '')}")
        if r.get("notes"):
            out.append(f"- 备注：{r['notes']}")
        out += ["- 结论：[ ] 一致  [ ] 不一致，说明：", ""]
    out += ["## 三、产量（每份申报一条）", "",
            "要核对的是：这家公司在这个财年的原油加凝析油净产量，是不是原文印的这个数、这个单位；"
            "\"含 NGL\"标得对不对。日均桶数是代码算的，不用核对算术。", ""]
    for j, (e, d) in enumerate(prod, 1):
        out += [f"### P-{j:02d} {e['company']} {e['form']} {e['period_end']}{'（不确定）' if d['uncertain'] else ''}",
                f"- 链接：{e['url']}"]
        if d["status"] == "reported":
            y = next(y for y in d["years"] if y["year_offset"] == 0)
            parts = "；".join(f"{c['label_as_printed']} = {c['value_as_printed']:,} {UNIT[c['unit']]}" for c in y["components"])
            out += [f"- 原文位置：{y['source_section']}", f"- 原文：`{y['source_quote']}`",
                    f"- 标注：{parts}；口径 {'产量' if y['measure'] == 'production' else '销量'}；"
                    f"{'含' if y['includes_ngl'] else '不含'} NGL；折合日均 {production.to_bpd(y, e['period_end']):,.0f} 桶"]
        else:
            out += [f"- 标注：{STATUS[d['status']]}", f"- 依据：{d['evidence']}"]
        if d["uncertain"]:
            out.append(f"- 不确定原因：{d['uncertain_reason']}")
        if d["notes"]:
            out.append(f"- 备注：{d['notes']}")
        out += ["- 结论：[ ] 一致  [ ] 不一致，说明：", ""]
    OUT.write_text("\n".join(out) + "\n")
    print(f"套保：共 {len(rows)} 行，列出不确定 {len(unc)} 行 + 抽样 {k} 行 = {len(picked)} 行；文件级 {len(files)} 份；"
          f"产量 {len(prod)} 条（其中标了不确定 {sum(d['uncertain'] for _, d in prod)} 条）")


if __name__ == "__main__":
    main()
