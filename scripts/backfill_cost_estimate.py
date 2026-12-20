"""回溯读 10-K 要花多少钱：用已经付过钱的调用校准，再套到量好的年报上。不调用模型。

1. 校准：data/llm_cache/ 里每份运行编号为 0 的响应都带实际的输入、输出 token 数。把同一份申报的
   正文重新线性化，量字符数，对"输入 token = 常数 + 字符数 / 每 token 字符数"做最小二乘；常数就是
   系统提示词。输出 token 没法从正文长度推出来，直接用已跑过的 10-K 的分布。
2. 估算：results/annual_report_sizes.csv 里每份年报的字符数（主文件；有 EX-13 的加上 EX-13）
   换成 token，按 llm.PRICE_USD_PER_MTOK 算钱。universe/pool_by_year_reviewed_<DATE>.csv 存在时，
   另算一遍只含 keep 不是 no 的公司-年。
输出 results/backfill_cost_estimate.csv（按财年）。这是估算，不是报价：输出 token 的样本只有几十份 10-K。
用法：python3 scripts/backfill_cost_estimate.py
"""
import csv
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge import llm  # noqa: E402
from cqlhedge.config import ROOT  # noqa: E402

DATE = "2026-12-19"
SIZES = ROOT / "results" / "annual_report_sizes.csv"
REVIEW = ROOT / "universe" / f"pool_by_year_reviewed_{DATE}.csv"
OUT = ROOT / "results" / "backfill_cost_estimate.csv"


def accession_from_url(url: str) -> str:
    a = url.split("/")[-2]
    return f"{a[:10]}-{a[10:12]}-{a[12:]}"


def known_filings() -> dict[str, dict]:
    """已经抽取过的申报：申报号 → 链接和表单类型。"""
    out = {}
    for name, form in (("filings.csv", None), ("history_probe_filings.csv", "10-Q"),
                       ("history_probe_10k_filings.csv", "10-K")):
        for r in csv.DictReader((ROOT / "output" / name).open()):
            out[r.get("accession") or accession_from_url(r["url"])] = {"url": r["url"], "form": form or r["form"]}
    return out


def calibration() -> list[dict]:
    known, rows = known_filings(), []
    for path in sorted(llm.CACHE.glob("*_r0.json")):
        rec = json.loads(path.read_text())
        f = known.get(rec["accession"])
        if f is None:
            continue
        u = rec["response"]["usage"]
        tokens_in = u["input_tokens"] + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)
        rows.append({"accession": rec["accession"], "form": f["form"], "chars": len(llm.filing_text(f)),
                     "input_tokens": tokens_in, "output_tokens": u["output_tokens"]})
    return rows


def fit(rows: list[dict]) -> tuple[float, float]:
    """最小二乘：input_tokens = a + b * chars，返回 (a, 1 / b)。"""
    x, y = [r["chars"] for r in rows], [r["input_tokens"] for r in rows]
    mx, my = statistics.fmean(x), statistics.fmean(y)
    b = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y)) / sum((xi - mx) ** 2 for xi in x)
    return my - b * mx, 1 / b


def usd(tokens_in: float, tokens_out: float) -> float:
    p = llm.PRICE_USD_PER_MTOK
    return (tokens_in * p["input"] + tokens_out * p["output"]) / 1e6


def main():
    cal = calibration()
    assert len(cal) >= 100, f"校准样本太少：{len(cal)}"
    base, chars_per_token = fit(cal)
    annual = [r for r in cal if r["form"].startswith("10-K")]
    rel = sorted((base + r["chars"] / chars_per_token - r["input_tokens"]) / r["input_tokens"] for r in cal)
    total = sum(base + r["chars"] / chars_per_token for r in annual) / sum(r["input_tokens"] for r in annual)
    out_k = sorted(r["output_tokens"] for r in annual)
    out_mean, out_p90 = statistics.fmean(out_k), out_k[int(0.9 * (len(out_k) - 1))]
    print(f"校准：{len(cal)} 份已付费的调用；输入 token ≈ {base:,.0f} + 字符数 / {chars_per_token:.2f}，"
          f"单份相对误差的 5% 到 95% 分位是 {rel[int(0.05 * (len(rel) - 1))]:+.1%} 到 "
          f"{rel[int(0.95 * (len(rel) - 1))]:+.1%}；{len(annual)} 份 10-K 合计，预测 / 实际 = {total:.3f}")
    print(f"输出 token（{len(annual)} 份 10-K）：均值 {out_mean:,.0f}，中位数 {statistics.median(out_k):,.0f}，"
          f"90 分位 {out_p90:,.0f}，最大 {out_k[-1]:,.0f}")

    sizes = list(csv.DictReader(SIZES.open()))
    keep = None
    if REVIEW.exists():
        keep = {(int(r["cik"]), int(r["year"])) for r in csv.DictReader(REVIEW.open()) if r["keep"] != "no"}
    table = []
    for y in sorted({int(r["year"]) for r in sizes}) + ["all"]:
        row = {"fiscal_year": y}
        for label, subset in (("pool", None), ("kept", keep)):
            if label == "kept" and keep is None:
                continue
            rs = [r for r in sizes if (y == "all" or int(r["year"]) == y) and r["main_chars"]
                  and (subset is None or (int(r["cik"]), int(r["year"])) in subset)]
            t_in = sum(base + (int(r["main_chars"]) + int(r["ex13_chars"] or 0)) / chars_per_token for r in rs)
            row.update({f"{label}_filings": len(rs), f"{label}_input_mtok": round(t_in / 1e6, 1),
                        f"{label}_usd": round(usd(t_in, out_mean * len(rs))),
                        f"{label}_usd_output_p90": round(usd(t_in, out_p90 * len(rs))),
                        f"{label}_usd_batch": round(usd(t_in, out_mean * len(rs)) / 2)})
        table.append(row)
    with OUT.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(table[-1]))
        w.writeheader()
        w.writerows(table)
    tokens = sorted(base + (int(r["main_chars"]) + int(r["ex13_chars"] or 0)) / chars_per_token
                    for r in sizes if r["main_chars"])
    print(f"年报 {len(tokens)} 份：输入 token 中位数 {statistics.median(tokens):,.0f}，"
          f"90 分位 {tokens[int(0.9 * (len(tokens) - 1))]:,.0f}，最大 {tokens[-1]:,.0f}；"
          f"超过 100 万 token（模型上下文上限）的 {sum(t > 1e6 for t in tokens)} 份")
    for label in ("pool", "kept"):
        t = table[-1]
        if f"{label}_filings" in t:
            print(f"{label}: {t[f'{label}_filings']} 份，输入 {t[f'{label}_input_mtok']} 百万 token，"
                  f"约 ${t[f'{label}_usd']:,}（输出按 90 分位算 ${t[f'{label}_usd_output_p90']:,}），"
                  f"批量价约 ${t[f'{label}_usd_batch']:,}")


if __name__ == "__main__":
    main()
