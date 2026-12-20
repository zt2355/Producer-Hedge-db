"""读产量要花多少钱（PREREG 附录 AB）：量每份年报的节选有多长，换成 token 和美元。不调用模型。

输入 token ≈（系统提示词字符数 + 节选字符数）/ CHARS_PER_TOKEN + 格式开销。CHARS_PER_TOKEN 取套保抽取
校准出来的 2.91（scripts/backfill_cost_estimate.py）；节选里表格多，实际可能略低于这个数，所以是估计。
输出 token 没有任何实测，按每份 1,500 和 4,000 两种假设各算一次。
节选为空的申报只能整份送；另外假设 5% 的申报模型会说"节选里没有产量表"而要整份重送一次。
正文取自 data/annual_text/（scripts/size_annual_reports.py 生成）。
输出 results/production_cost_estimate.csv（按财年）。
用法：python3 scripts/production_cost_estimate.py
"""
import csv
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge import llm, production  # noqa: E402
from cqlhedge.config import DATA, ROOT  # noqa: E402

DATE = "2026-12-19"
CHARS_PER_TOKEN = 2.91
SCHEMA_TOKENS = 600                 # 结构化输出的格式说明，粗估
OUTPUT_TOKENS = (1500, 4000)
FALLBACK_SHARE = 0.05
OUT = ROOT / "results" / "production_cost_estimate.csv"


def measure(accession: str) -> tuple[str, int, int]:
    text = (DATA / "annual_text" / f"{accession}.txt").read_text()
    return accession, len(text), len(production.excerpt(text))


def usd(tokens_in: float, tokens_out: float) -> float:
    p = llm.PRICE_USD_PER_MTOK
    return (tokens_in * p["input"] + tokens_out * p["output"]) / 1e6


def main():
    pool = [r for r in csv.DictReader((ROOT / "universe" / f"pool_by_year_reviewed_{DATE}.csv").open())
            if r["keep"] == "yes"]
    with ProcessPoolExecutor() as ex:
        size = {a: (n, m) for a, n, m in ex.map(measure, sorted({r["accession"] for r in pool}), chunksize=20)}
    base = len(production.system_prompt()) / CHARS_PER_TOKEN + SCHEMA_TOKENS
    table = []
    for y in sorted({int(r["year"]) for r in pool}) + ["all"]:
        rs = [r for r in pool if y == "all" or int(r["year"]) == y]
        empty = [r for r in rs if size[r["accession"]][1] == 0]
        t_ex = sum(base + size[r["accession"]][1] / CHARS_PER_TOKEN for r in rs if r not in empty)
        t_whole = sum(base + size[r["accession"]][0] / CHARS_PER_TOKEN for r in empty) \
            + FALLBACK_SHARE * sum(base + size[r["accession"]][0] / CHARS_PER_TOKEN for r in rs if r not in empty)
        calls = len(rs) + FALLBACK_SHARE * (len(rs) - len(empty))
        row = {"fiscal_year": y, "filings": len(rs), "empty_excerpt": len(empty),
               "excerpt_input_mtok": round(t_ex / 1e6, 2), "fallback_input_mtok": round(t_whole / 1e6, 2)}
        for o in OUTPUT_TOKENS:
            row[f"usd_output_{o}"] = round(usd(t_ex + t_whole, o * calls))
            row[f"usd_batch_output_{o}"] = round(usd(t_ex + t_whole, o * calls) / 2)
        table.append(row)
    with OUT.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(table[-1]), lineterminator="\n")
        w.writeheader()
        w.writerows(table)
    ex_chars = sorted(m for _, m in size.values())
    share = sorted(m / n for n, m in size.values() if n)
    t = table[-1]
    print(f"保留的年报 {t['filings']} 份；节选字符数中位 {statistics.median(ex_chars):,.0f}、90 分位 "
          f"{ex_chars[int(0.9 * (len(ex_chars) - 1))]:,}、最大 {ex_chars[-1]:,}；占全文比例中位 {statistics.median(share):.0%}；"
          f"节选为空 {t['empty_excerpt']} 份")
    print(f"输入：节选 {t['excerpt_input_mtok']} 百万 token，整份后备 {t['fallback_input_mtok']} 百万 token")
    for o in OUTPUT_TOKENS:
        print(f"输出按每份 {o:,} token：约 ${t[f'usd_output_{o}']:,}，批量价约 ${t[f'usd_batch_output_{o}']:,}")
    by_kind = {}
    for r in pool:
        if size[r["accession"]][1] == 0:
            by_kind[r["kind"]] = by_kind.get(r["kind"], 0) + 1
    print(f"节选为空的申报按类别：{by_kind}")


if __name__ == "__main__":
    main()
