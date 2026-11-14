"""生成作者抽查清单（PREREG 第 4 节：全部不确定行 + 其余行的随机样本，开发集 20%、测试集 30%）。

输出 gold/review/review_<set>.md。抽样种子固定，样本量向上取整。屏幕只打印条数；
测试集清单含测试集内容，主会话不得打开，只给作者看。

用法：python3 scripts/gold_review_sheet.py
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge.gold import GOLD, label_path, manifest  # noqa: E402

SEED = 20261113
SHARE = {"dev": 0.20, "test": 0.30, "test_ext": 0.30}
FIRST_EXT = 24      # manifest 序号 24 起是附录 H 扩充的测试集申报；单独抽样，原有样本不变
TITLE = {"dev": "开发集", "test": "测试集", "test_ext": "测试集扩充部分（附录 H）"}
PRICES = ("swap_price", "sub_floor_price", "floor_price", "ceiling_price", "differential", "deferred_premium")


def describe(r):
    vol = f"{r['volume_as_printed']:,} " + ("桶/日" if r["volume_basis"] == "per_day" else "桶（总量）")
    prices = "，".join(f"{k}={r[k]}" for k in PRICES if r.get(k) is not None)
    return (f"{r['instrument']} / {r['index']} / {r['settle_start']} 至 {r['settle_end']} / {vol} / {prices} / "
            f"状态 {r.get('status', 'open')} / 期后事项：{'是' if r.get('subsequent_event') else '否'}")


def main():
    (GOLD / "review").mkdir(exist_ok=True)
    for s in ("dev", "test", "test_ext"):
        rows, files = [], []
        for n, e in enumerate(manifest()):
            if e["set"] != s.split("_")[0] or (s == "test") != (n < FIRST_EXT) and e["set"] == "test":
                continue
            if not label_path(e).exists():
                continue
            d = json.loads(label_path(e).read_text())
            if d.get("file_uncertain"):
                files.append((e, d))
            rows += [(e, i, r) for i, r in enumerate(d["positions"])]
        unc = [x for x in rows if x[2]["uncertain"]]
        rest = [x for x in rows if not x[2]["uncertain"]]
        k = math.ceil(SHARE[s] * len(rest))
        sample = sorted(random.Random(SEED).sample(range(len(rest)), k))
        picked = unc + [rest[i] for i in sample]
        if not rows and not files and s == "test_ext":
            print("test_ext：尚无标签")
            continue
        tag = {"dev": "D", "test": "T", "test_ext": "X"}[s]
        out = [f"# 金标准抽查清单（{TITLE[s]}）", "",
               f"共 {len(rows)} 行：不确定 {len(unc)} 行全部列出；其余 {len(rest)} 行按种子 {SEED} 随机抽 "
               f"{int(SHARE[s] * 100)}%（{k} 行）。另有 {len(files)} 份申报需要文件级核对。", "",
               "做法：点开链接，按\"原文位置\"找到那一行，核对\"标注\"是否与原文一致，在结论处打勾。"
               "字段含义见 docs/data_dictionary.md。", ""]
        if files:
            out += ["## 一、文件级核对（标注者对整份申报的结论有保留）", ""]
            for j, (e, d) in enumerate(files, 1):
                out += [f"### {tag}F-{j:02d} {e['company']} {e['form']} {e['period_end']}", f"- 链接：{e['url']}",
                        f"- 标注结论：{'没有原油头寸' if d['no_crude_positions'] else str(len(d['positions'])) + ' 行原油头寸'}",
                        f"- 保留原因：{d.get('file_uncertain_reason', '')}",
                        f"- 依据：{d.get('no_position_evidence', '')}",
                        f"- 标注者备注：{d.get('labeller_notes', '')}",
                        "- 结论：[ ] 同意  [ ] 不同意，说明：", ""]
        out += ["## 二、逐行核对", ""]
        for j, (e, i, r) in enumerate(picked, 1):
            out += [f"### {tag}-{j:02d} {e['company']} {e['form']} {e['period_end']}"
                    f"（第 {i} 行{'，不确定' if r['uncertain'] else ''}）",
                    f"- 链接：{e['url']}", f"- 原文位置：{'；'.join(map(str, r['source_locations']))}",
                    f"- 原文：`{r['source_quote']}`", f"- 标注：{describe(r)}"]
            if r["uncertain"]:
                out.append(f"- 不确定原因：{r.get('uncertain_reason', '')}")
            if r.get("notes"):
                out.append(f"- 备注：{r['notes']}")
            out += ["- 结论：[ ] 一致  [ ] 不一致，说明：", ""]
        (GOLD / "review" / f"review_{s}.md").write_text("\n".join(out) + "\n")
        print(f"{s}：共 {len(rows)} 行，列出不确定 {len(unc)} 行 + 抽样 {k} 行 = {len(picked)} 行；文件级 {len(files)} 份")


if __name__ == "__main__":
    main()
