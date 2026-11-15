"""开发集上多次独立运行之间的一致率（PREREG 附录 H：代替 temperature 0 的可重复性度量）。

对每份申报，把每次运行的输出化成"评估字段的元组"的多重集合；两次运行一致 = 多重集合相同。
用法：python3 scripts/compare_runs.py 0 1 2          只读 data/llm_cache/，不调用接口
"""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge import llm  # noqa: E402
from cqlhedge.gold import manifest  # noqa: E402
from cqlhedge.schema import EVALUATED  # noqa: E402


def table(e, run):
    return Counter(tuple(round(v, 3) if isinstance(v, float) else v for v in (getattr(p, f) for f in EVALUATED))
                   for p in llm.extract(e, run, offline=True).positions)


def main(runs):
    same_files = rows_all = rows_union = n_files = 0
    for n, e in enumerate(manifest()):
        if e["set"] != "dev":
            continue
        ts = [table(e, r) for r in runs]
        common, union = ts[0], ts[0]
        for t in ts[1:]:
            common, union = common & t, union | t
        ok = all(t == ts[0] for t in ts)
        n_files += 1
        same_files += ok
        rows_all += sum(common.values())
        rows_union += sum(union.values())
        print(f"{n:>2} {e['company'][:22]:22} {e['form']:4} 各次行数 {[sum(t.values()) for t in ts]} "
              f"{'一致' if ok else '不一致：' + str(sum(union.values()) - sum(common.values())) + ' 行不同'}")
        if not ok:
            for t, r in zip(ts, runs):
                for row in sorted(t - common, key=str):
                    print(f"      运行 {r} 独有", row)
    print(f"运行 {runs}：{same_files}/{n_files} 份申报的输出完全相同；逐行看，{rows_all}/{rows_union} 行在每次运行里都逐字段相同")


if __name__ == "__main__":
    main([int(x) for x in sys.argv[1:]] or [0, 1, 2])
