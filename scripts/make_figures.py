"""由 output/hedge_book_next12m.csv 画两张图（口径见 scripts/build_database.py）。

figures/hedge_book_by_instrument.png  14 家公司合计：各季度末未平仓的价格保护头寸在其后 12 个月的日均量，按工具类别堆叠
figures/hedge_ratio_latest.png        最近一个季度末：各公司其后 12 个月的套保量 ÷ 2025 年原油产量
figures/hedge_book_by_settlement_year.png  同一批头寸在期末之后的总桶数，按结算所在的日历年堆叠（附录 W）
图中数字同时写入 figures/*.csv，README 里附表。用法：python3 scripts/make_figures.py
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge.config import ROOT  # noqa: E402

FIG = ROOT / "figures"
SURFACE, INK, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
CATS = ["Swaps", "Two-way collars", "Three-way collars", "Puts and put spreads"]
COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]     # 参考调色板的前四个类别色，顺序固定
SHORT = {"OCCIDENTAL PETROLEUM CORP /DE/": "Occidental", "CONOCOPHILLIPS": "ConocoPhillips",
         "EOG RESOURCES INC": "EOG", "Diamondback Energy, Inc.": "Diamondback", "DEVON ENERGY CORP/DE": "Devon",
         "CONTINENTAL RESOURCES, INC": "Continental", "APA Corp": "APA", "Ovintiv Inc.": "Ovintiv",
         "Permian Resources Corp": "Permian Resources", "Chord Energy Corp": "Chord",
         "Matador Resources Co": "Matador", "SM Energy Co": "SM Energy",
         "California Resources Corp": "California Resources", "Crescent Energy Co": "Crescent",
         "MURPHY OIL CORP": "Murphy", "NORTHERN OIL & GAS, INC.": "Northern Oil & Gas", "TALOS ENERGY INC.": "Talos",
         "Kosmos Energy Ltd.": "Kosmos", "Magnolia Oil & Gas Corp": "Magnolia", "Diversified Energy Co": "Diversified",
         "MACH NATURAL RESOURCES LP": "Mach", "EXPAND ENERGY Corp": "Expand", "ANTERO RESOURCES Corp": "Antero",
         "GULFPORT ENERGY CORP": "Gulfport", "RANGE RESOURCES CORP": "Range", "EQT Corp": "EQT", "BKV Corp": "BKV",
         "CNX Resources Corp": "CNX", "COMSTOCK RESOURCES INC": "Comstock"}
YEAR_RAMP = ["#0e3d7e", "#1757ac", "#257de0", "#519ced", "#84b9f3"]   # 序数色阶：同一色相由深到浅，相邻明度差不小于 0.06
LAST_BUCKET = 4             # 结算年份从最早一年起数，第 5 档及以后并成一档
MIN_OIL_BPD = 20_000        # 图 2 只画 2025 年原油产量不低于 2 万桶/日的公司；气为主的公司分母太小，比例没有意义


def style(ax):
    ax.set_facecolor(SURFACE)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=MUTED, length=0, labelsize=9)
    ax.set_axisbelow(True)


def production():
    out = {}
    for name in ("production_manual_2026-10-14.csv", "production_manual_additions_2026-11-13.csv"):
        for r in csv.DictReader((ROOT / "universe" / name).open()):
            if r["oil_bpd_2025"]:
                out[r["cik"]] = float(r["oil_bpd_2025"])
    return out


def main():
    book = list(csv.DictReader((ROOT / "output" / "hedge_book_next12m.csv").open()))
    FIG.mkdir(exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "figure.facecolor": SURFACE, "savefig.facecolor": SURFACE})

    # 图 1：合计，按工具类别
    agg = defaultdict(float)
    for r in book:
        agg[(r["period_end"], r["category"])] += float(r["hedged_bpd_next12m"]) / 1e3
    quarters = sorted({r["period_end"] for r in book})
    n_co = len({r["cik"] for r in book})
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    style(ax)
    bottom = [0.0] * len(quarters)
    for cat, col in zip(CATS, COLORS):
        vals = [agg[(q, cat)] for q in quarters]
        ax.bar(range(len(quarters)), vals, bottom=bottom, width=0.62, color=col, edgecolor=SURFACE, linewidth=2,
               label=cat)
        bottom = [b + v for b, v in zip(bottom, vals)]
    for i, t in enumerate(bottom):
        ax.text(i, t + max(bottom) * 0.015, f"{t:,.0f}", ha="center", va="bottom", fontsize=9, color=INK)
    ax.set_xticks(range(len(quarters)), [f"{q[:4]} Q{(int(q[5:7]) - 1) // 3 + 1}" for q in quarters])
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_ylim(0, max(bottom) * 1.12)
    ax.set_ylabel("thousand bbl/d", color=MUTED, fontsize=9)
    ax.set_title(f"Crude oil price hedges open at quarter end, average over the following 12 months\n"
                 f"{n_co} U.S. producers, from 10-Q/10-K filings", loc="left", fontsize=11, color=INK)
    ax.legend(frameon=False, fontsize=9, ncols=4, loc="upper left", bbox_to_anchor=(0, -0.09), labelcolor=MUTED,
              handlelength=1.2, columnspacing=1.4)
    fig.tight_layout()
    fig.savefig(FIG / "hedge_book_by_instrument.png", dpi=200)
    with (FIG / "hedge_book_by_instrument.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["quarter_end", *CATS, "total_kbd"])
        for i, q in enumerate(quarters):
            w.writerow([q, *(round(agg[(q, c)], 1) for c in CATS), round(bottom[i], 1)])

    # 图 3：总桶数，按结算年份
    by_year = defaultdict(float)
    rows_y = list(csv.DictReader((ROOT / "output" / "hedge_book_by_settlement_year.csv").open()))
    first = min(int(r["settlement_year"]) for r in rows_y)
    for r in rows_y:
        by_year[(r["period_end"], min(int(r["settlement_year"]) - first, LAST_BUCKET))] += float(r["hedged_bbl"]) / 1e6
    labels = [str(first + k) for k in range(LAST_BUCKET)] + [f"{first + LAST_BUCKET} or later"]
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    style(ax)
    bottom = [0.0] * len(quarters)
    for k, (lab, col) in enumerate(zip(labels, YEAR_RAMP)):
        vals = [by_year[(q, k)] for q in quarters]
        ax.bar(range(len(quarters)), vals, bottom=bottom, width=0.62, color=col, edgecolor=SURFACE, linewidth=2, label=lab)
        for i, v in enumerate(vals):
            if v >= 24:                                  # 只给放得下的段标数
                ax.text(i, bottom[i] + v / 2, f"{v:,.0f}", ha="center", va="center", fontsize=8,
                        color="#ffffff" if k <= 2 else INK)
        bottom = [b + v for b, v in zip(bottom, vals)]
    for i, t in enumerate(bottom):
        ax.text(i, t + max(bottom) * 0.015, f"{t:,.0f}", ha="center", va="bottom", fontsize=9, color=INK)
    ax.set_xticks(range(len(quarters)), [f"{q[:4]} Q{(int(q[5:7]) - 1) // 3 + 1}" for q in quarters])
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_ylim(0, max(bottom) * 1.12)
    ax.set_ylabel("million barrels", color=MUTED, fontsize=9)
    ax.set_title(f"Crude oil price hedges open at quarter end, total barrels by year of settlement\n"
                 f"{n_co} U.S. producers, from 10-Q/10-K filings", loc="left", fontsize=11, color=INK)
    ax.legend(frameon=False, fontsize=9, ncols=5, loc="upper left", bbox_to_anchor=(0, -0.09), labelcolor=MUTED,
              handlelength=1.2, columnspacing=1.4, title="settles in", title_fontsize=9, alignment="left")
    fig.tight_layout()
    fig.savefig(FIG / "hedge_book_by_settlement_year.png", dpi=200)
    with (FIG / "hedge_book_by_settlement_year.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["quarter_end", *labels, "total_mmbbl"])
        for i, q in enumerate(quarters):
            w.writerow([q, *(round(by_year[(q, k)], 1) for k in range(LAST_BUCKET + 1)), round(bottom[i], 1)])

    # 图 2：最近一个季度末各公司的套保比例
    prod, last = production(), quarters[-1]
    tot, name = defaultdict(float), {}
    for r in book:
        if r["period_end"] == last:
            tot[r["cik"]] += float(r["hedged_bpd_next12m"])
            name[r["cik"]] = SHORT.get(r["company"], r["company"])
    assert set(tot) <= set(prod), f"缺产量：{set(tot) - set(prod)}"
    # 有原油衍生品但只披露汇总量、没有价格和期限的公司（抽取为 0 行，但 XBRL 里有原油套保事实）：不能当作"没有套保"
    totals_only = {f["cik"] for f in csv.DictReader((ROOT / "output" / "filings.csv").open())
                   if f["period_end"] == last and not f["form"].endswith("/A") and f["rows"] == "0"
                   and int(f["facts_unexplained"]) > 0}
    rows = sorted(((100 * tot[c] / prod[c], name[c], tot[c], prod[c], c in totals_only) for c in tot
                   if prod[c] >= MIN_OIL_BPD))
    fig, ax = plt.subplots(figsize=(8.2, 0.33 * len(rows) + 1.2))
    style(ax)
    ax.barh(range(len(rows)), [r[0] for r in rows], height=0.62, color=COLORS[0])
    for i, r in enumerate(rows):
        ax.text(r[0] + 1, i, "hedges disclosed as totals only, no prices" if r[4] else f"{r[0]:.0f}%",
                va="center", fontsize=9, color=MUTED if r[4] else INK)
    ax.set_yticks(range(len(rows)), [r[1] for r in rows])
    ax.tick_params(axis="y", labelsize=9.5, labelcolor=INK)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_xlim(0, max(r[0] for r in rows) * 1.12 + 1)
    ax.set_xlabel("hedged volume, next 12 months, as % of 2025 crude production", color=MUTED, fontsize=9)
    ax.set_title(f"Share of crude production hedged, positions open at {last}\n"
                 f"producers with at least {MIN_OIL_BPD // 1000} kb/d of crude in 2025", loc="left", fontsize=11, color=INK)
    fig.tight_layout()
    fig.savefig(FIG / "hedge_ratio_latest.png", dpi=200)
    with (FIG / "hedge_ratio_latest.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["company", "hedged_bpd_next12m", "oil_bpd_2025", "hedge_ratio_pct", "totals_only_disclosure"])
        for r in reversed(rows):
            w.writerow([r[1], round(r[2]), round(r[3]), "" if r[4] else round(r[0], 1), r[4]])
    print("已写出", sorted(p.name for p in FIG.iterdir()))


if __name__ == "__main__":
    main()
