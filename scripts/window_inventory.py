"""列出一组申报主体在一段报告期内的全部 10-Q、10-K，量大小，跑接收时间断言，估费用。不调用模型。

输入是一张申报主体的表（CSV，至少有 cik 一列），放在仓库外面，路径由命令行给出。可选的列：
  role           primary（默认）或 duplicate。duplicate 的主体只列出、不计入（同一本套保账有两个申报主体）
  superseded_by  另一个主体的 cik。那个主体在同一季度有申报时，本主体该季度的申报记为 duplicate
对每个主体：
1. 取 10-K、10-KT、10-Q、10-QT，把报告期末归到最近的日历季末（财年不在 12 月的公司也是季末对季末），
   季末落在 --from 到 --to 之间的留下；修正申报（/A）只计数，不列入。
   EDGAR 记的报告期有时是申报日当天或前几天（规则同 universe_by_year.period_is_usable）：
   那样的申报归到申报日 15 天之前最近的季末，标 period_misrecorded；
2. 同一主体、同一报告期、同一表单交了两份原始申报的，留接收最早的一份（数据库一直用的规则），其余记 refiled；
3. 读索引页和申报头部，取主文件，按抽取管道的同一个函数线性化，记字符数，跑 pit.check_acceptance
   （做法和缓存与 scripts/size_annual_reports.py 相同，量过的年报直接复用）；
4. 断言没过的按预注册附录 Z 的规则逐份判定（scripts/explain_acceptance_failures.verdict，
   申报日的全市场审计在 results/filing_day_audit.csv）。这里只判定、不停：清单不调用模型；
5. 标出封存的金标准申报（开封或放行前不许送进模型）和已经抽取过的申报。
费用用 scripts/backfill_cost_estimate.py 的校准（已付费调用的实际 token 数），输出 token 按表单类型分别取均值。

输出：
  data/window_inventory/filings_<from>_<to>.csv   一行一份申报（不入库：从它能看出输入的名单）
  results/window_inventory_summary.csv            按季度的份数、主体数、token 和费用（入库）
用法：python3 scripts/window_inventory.py SAMPLE.csv [--from 2015-12-31] [--to 2022-06-30] [--list-only]
"""
import csv
import json
import statistics
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge import edgar, holdback  # noqa: E402
from cqlhedge.config import DATA, ROOT  # noqa: E402
import backfill_cost_estimate as cost  # noqa: E402
import explain_acceptance_failures as explain  # noqa: E402
import size_annual_reports as sizing  # noqa: E402
from universe_by_year import MIN_LAG_DAYS, period_is_usable  # noqa: E402

FORMS = ("10-K", "10-KT", "10-Q", "10-QT")
AMENDED = tuple(f + "/A" for f in FORMS)
OFF_CALENDAR_DAYS = 15   # 报告期末离最近的日历季末超过这么多天，标出来
OUT_DIR = DATA / "window_inventory"
SUMMARY = ROOT / "results" / "window_inventory_summary.csv"


def quarter_end(d: date) -> date:
    """离 d 最近的日历季末。"""
    ends = [date(y, m, 1) + timedelta(days=31) for y in (d.year - 1, d.year, d.year + 1) for m in (3, 6, 9, 12)]
    ends = [e.replace(day=1) - timedelta(days=1) for e in ends]
    return min(ends, key=lambda e: abs((e - d).days))


def quarter_label(d: date) -> str:
    return f"{d.year}Q{(d.month - 1) // 3 + 1}"


def last_quarter_end_before(d: date) -> date:
    """不晚于 d 的最近一个日历季末。"""
    q = quarter_end(d)
    return q if q <= d else quarter_end(q - timedelta(days=80))


def filing_quarter(period_end: str, filing_date: str) -> tuple[date, str]:
    """(所属季末, 标记)。标记：空、off_calendar（报告期末离季末超过 15 天）、period_misrecorded。"""
    if not period_is_usable({"period": period_end, "filed": filing_date}):
        return last_quarter_end_before(date.fromisoformat(filing_date) - timedelta(days=MIN_LAG_DAYS)), "period_misrecorded"
    d = date.fromisoformat(period_end)
    q = quarter_end(d)
    return q, "off_calendar" if abs((q - d).days) > OFF_CALENDAR_DAYS else ""


def list_filings(sample: list[dict], start: date, end: date) -> tuple[list[dict], Counter]:
    """每个主体窗口内的原始申报，加上季度和 role。返回（申报，修正申报按表单的计数）。"""
    out, amended = [], Counter()
    for s in sample:
        seen = set()
        for f in edgar.filings(int(s["cik"]), forms=FORMS + AMENDED):      # 已按接收时间排序
            q, flag = filing_quarter(f["period_end"], f["filing_date"])
            if not start <= q <= end:
                continue
            if f["form"] in AMENDED:
                amended[f["form"]] += 1
                continue
            key = (f["period_end"], f["form"])
            out.append({**f, "quarter": quarter_label(q), "period_flag": flag,
                        "role": "refiled" if key in seen else s.get("role") or "primary"})
            seen.add(key)
    return assign_roles(out, sample), amended


def assign_roles(filings: list[dict], sample: list[dict]) -> list[dict]:
    """superseded_by：接替的主体在同一季度有申报时，本主体那一季度的申报记为 duplicate。"""
    has = {(f["cik"], f["quarter"]) for f in filings if f["role"] == "primary"}
    later = {int(s["cik"]): int(s["superseded_by"]) for s in sample if s.get("superseded_by")}
    for f in filings:
        if f["role"] == "primary" and f["cik"] in later and (later[f["cik"]], f["quarter"]) in has:
            f["role"] = "duplicate"
    return filings


def gaps(filings: list[dict]) -> list[tuple[int, str, list[str]]]:
    """每个主体第一份和最后一份申报之间缺的季度。"""
    by = defaultdict(set)
    name = {}
    for f in filings:
        by[f["cik"]].add(f["quarter"])
        name[f["cik"]] = f["company"]
    out = []
    for cik, qs in by.items():
        ys = sorted(qs)
        y, q = int(ys[0][:4]), int(ys[0][5])
        span = []
        while f"{y}Q{q}" <= ys[-1]:
            span.append(f"{y}Q{q}")
            y, q = (y, q + 1) if q < 4 else (y + 1, 1)
        missing = [s for s in span if s not in qs]
        if missing:
            out.append((cik, name[cik], missing))
    return out


def measure_all(filings: list[dict]) -> dict[str, dict]:
    """联网取文件、线性化、断言。结果按申报号缓存在 data/annual_text/（与 size_annual_reports.py 共用）。"""
    sizing.TEXT.mkdir(parents=True, exist_ok=True)
    results, pending = [], []
    with ProcessPoolExecutor(4) as workers:
        for i, f in enumerate(filings):
            done = sizing.TEXT / f"{f['accession']}.json"
            if done.exists():
                results.append(json.loads(done.read_text()))
                continue
            row = {"year": int(f["period_end"][:4]), "company": f["company"]}
            try:
                job = sizing.prepare(row, f)
            except Exception as e:      # noqa: BLE001  一份坏文件不该让整批停下
                job = {**row, "cik": f["cik"], "form": f["form"], "accession": f["accession"], "period_end": f["period_end"],
                       "filing_date": f["filing_date"], "url": f["url"], "ex13_urls": [],
                       "fetch_error": f"index: {type(e).__name__}: {e}"}
            pending.append((job, workers.submit(sizing.measure, job)))
            pending = sizing.save_finished(pending, results)
            if i % 100 == 0:
                print(f"{i}/{len(filings)}", flush=True)
        sizing.save_finished(pending, results, wait=True)
    return {r["accession"]: r for r in results}


def main():
    args = sys.argv[1:]
    opt = {k: args[args.index(k) + 1] for k in ("--from", "--to") if k in args}
    start, end = date.fromisoformat(opt.get("--from", "2015-12-31")), date.fromisoformat(opt.get("--to", "2022-06-30"))
    sample = list(csv.DictReader(Path(args[0]).open()))
    assert sample and "cik" in sample[0], "名单要有 cik 一列"
    filings, amended = list_filings(sample, start, end)
    filings.sort(key=lambda f: (f["quarter"], f["cik"], f["filing_date"]))
    silent = sorted({int(s["cik"]) for s in sample} - {f["cik"] for f in filings})
    print(f"名单 {len(sample)} 个主体，窗口内 {len(filings)} 份原始申报（"
          + "，".join(f"{k} {v}" for k, v in sorted(Counter(f['form'] for f in filings).items()))
          + f"）；修正申报 {sum(amended.values())} 份未列入；窗口内没有申报的主体 {len(silent)} 个")
    if "--list-only" in args:
        return
    held = holdback.held_back()
    known = cost.known_filings()
    sized = measure_all(filings)
    for f in filings:
        m = sized.get(f["accession"], {})
        f.update(accepted_et=m.get("accepted_et", ""), acceptance_check=m.get("acceptance_check", ""),
                 main_chars=m.get("main_chars", ""), ex13_chars=m.get("ex13_chars", ""),
                 main_table_rows=m.get("main_table_rows", ""), co_registrant_ciks=m.get("co_registrant_ciks", ""),
                 fetch_error=m.get("fetch_error", "") or m.get("main_error", ""),
                 held_back=held.get(f["accession"], ""), already_extracted=f["accession"] in known)

    days = {r["filing_date"]: r for r in csv.DictReader(explain.AUDIT.open())}
    for f in filings:
        f["acceptance_verdict"] = ""
        if f["role"] != "primary" or f["acceptance_check"] == "pass":
            continue
        rest = [x for x in filings if x["cik"] == f["cik"] and x["role"] == "primary" and x["accession"] != f["accession"]]
        if not f["accepted_et"]:
            f["acceptance_verdict"] = "no_acceptance_time"
        else:
            v, why = explain.verdict(f["accepted_et"], days.get(f["filing_date"]), len(rest),
                                     sum(x["acceptance_check"] == "pass" for x in rest))
            f["acceptance_verdict"] = f"{v}: {why}"

    cal = cost.calibration()
    base, chars_per_token = cost.fit(cal)
    out_mean = {kind: statistics.fmean(r["output_tokens"] for r in cal if r["form"].startswith(kind)) for kind in ("10-K", "10-Q")}
    for f in filings:
        chars = int(f["main_chars"] or 0) + int(f["ex13_chars"] or 0)
        f["input_tokens_est"] = round(base + chars / chars_per_token) if chars else ""
        f["usd_est"] = round(cost.usd(f["input_tokens_est"], out_mean[f["form"][:4]]), 3) if chars else ""

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    detail = OUT_DIR / f"filings_{start}_{end}.csv"
    fields = ["quarter", "cik", "company", "form", "period_end", "filing_date", "accepted_et", "acceptance_check",
              "acceptance_verdict",
              "accession", "url", "role", "period_flag", "main_chars", "ex13_chars", "main_table_rows",
              "co_registrant_ciks", "held_back", "already_extracted", "input_tokens_est", "usd_est", "fetch_error"]
    with detail.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(filings)

    def line(label, rs):
        todo = [r for r in rs if r["role"] == "primary" and r["usd_est"] != "" and not r["already_extracted"]]
        usd = sum(r["usd_est"] for r in todo)
        return {"quarter": label, "filers": len({r["cik"] for r in rs if r["role"] == "primary"}),
                "filings": sum(r["role"] == "primary" for r in rs),
                "annual": sum(r["role"] == "primary" and r["form"].startswith("10-K") for r in rs),
                "quarterly": sum(r["role"] == "primary" and r["form"].startswith("10-Q") for r in rs),
                "duplicate_registrant": sum(r["role"] != "primary" for r in rs),
                "held_back_gold": sum(bool(r["held_back"]) for r in rs if r["role"] == "primary"),
                "acceptance_check_not_passed": sum(r["acceptance_check"] != "pass" for r in rs if r["role"] == "primary"),
                "of_which_explained": sum(r["acceptance_verdict"].startswith("explained") for r in rs),
                "not_sized": sum(r["usd_est"] == "" for r in rs if r["role"] == "primary"),
                "input_mtok": round(sum(r["input_tokens_est"] for r in todo) / 1e6, 2),
                "usd": round(usd), "usd_batch": round(usd / 2)}

    quarters = sorted({f["quarter"] for f in filings})
    table = [line(q, [f for f in filings if f["quarter"] == q]) for q in quarters] + [line("all", filings)]
    with SUMMARY.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(table[0]))
        w.writeheader()
        w.writerows(table)

    t = table[-1]
    print(f"校准：{len(cal)} 份已付费调用；输入 token ≈ {base:,.0f} + 字符数 / {chars_per_token:.2f}；"
          f"输出 token 均值 10-K {out_mean['10-K']:,.0f}，10-Q {out_mean['10-Q']:,.0f}")
    print(f"计入 {t['filings']} 份（年报 {t['annual']}，季报 {t['quarterly']}），重复主体 {t['duplicate_registrant']} 份不计；"
          f"封存的金标准 {t['held_back_gold']} 份；接收时间断言未过 {t['acceptance_check_not_passed']} 份"
          f"（按附录 Z 的规则已解释 {t['of_which_explained']} 份）；没量到大小 {t['not_sized']} 份")
    print(f"输入 {t['input_mtok']} 百万 token，约 ${t['usd']:,}，批量价约 ${t['usd_batch']:,}")
    for f in filings:
        if f["acceptance_verdict"]:
            print("  断言未过:", f["company"][:30], f["form"], f["period_end"], f["accession"], f["accepted_et"],
                  "申报日", f["filing_date"], "→", f["acceptance_verdict"])
    print("报告期标记：" + "，".join(f"{k} {v}" for k, v in Counter(f["period_flag"] for f in filings if f["period_flag"]).items())
          + f"；同一报告期重交的 {sum(f['role'] == 'refiled' for f in filings)} 份")
    multi = Counter((f["cik"], f["quarter"]) for f in filings if f["role"] == "primary")
    print(f"同一主体同一季度仍有多份计入的 {sum(v > 1 for v in multi.values())} 处")
    g = gaps([f for f in filings if f["role"] == "primary"])
    print(f"首末申报之间缺季度的主体 {len(g)} 个")
    for cik, name, missing in g:
        print("  缺:", cik, name[:30], " ".join(missing))
    print(f"明细 {detail.relative_to(ROOT)}；按季度汇总 {SUMMARY.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
