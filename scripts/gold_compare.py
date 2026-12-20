"""比对两份独立标注（gold/labels_a 与 gold/labels_b）；默认比测试集，也可指定集合（如 hist）。

屏幕上只打印条数（行数、完全一致、有字段分歧、只在一方出现），不打印任何标签内容，
主会话可以运行。分歧明细写入 gold/compare/<文件名>.json，只给裁决子代理和作者看。

用法：python3 scripts/gold_compare.py [SET]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge.gold import GOLD, label_path, manifest, to_position  # noqa: E402
from cqlhedge.match import pair  # noqa: E402


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "test"
    out_dir = GOLD / "compare" if which == "test" else GOLD / "compare" / which
    out_dir.mkdir(parents=True, exist_ok=True)
    tot = [0, 0, 0, 0, 0, 0]
    for n, e in enumerate(manifest()):
        if e["set"] != which:
            continue
        pa, pb = label_path(e, "labels_a"), label_path(e, "labels_b")
        if not (pa.exists() and pb.exists()):
            print(f"{n:>2} {e['company'][:26]:26} {e['form']:4} 缺标注：A={pa.exists()} B={pb.exists()}")
            continue
        da, db = json.loads(pa.read_text()), json.loads(pb.read_text())
        A = [to_position(da, r) for r in da["positions"]]
        B = [to_position(db, r) for r in db["positions"]]
        pairs, only_a, only_b = pair(A, B)
        same = sum(1 for _, _, w in pairs if not w)
        diff = [(a, b, w) for a, b, w in pairs if w]
        counts = [len(A), len(B), same, len(diff), len(only_a), len(only_b)]
        tot = [x + y for x, y in zip(tot, counts)]
        detail = {"filing": {k: e[k] for k in ("cik", "company", "form", "period_end")},
                  "field_disagreements": [{"key": a.key()[1:], "fields": w,
                                           "a": {f: getattr(a, f) for f in w}, "b": {f: getattr(b, f) for f in w}}
                                          for a, b, w in diff],
                  "only_in_a": [p.key()[1:] + (p.status, p.subsequent_event) for p in only_a],
                  "only_in_b": [p.key()[1:] + (p.status, p.subsequent_event) for p in only_b],
                  "table_as_of": {"a": da["table_as_of"], "b": db["table_as_of"]}}
        (out_dir / pa.name).write_text(json.dumps(detail, indent=1, ensure_ascii=False) + "\n")
        print(f"{n:>2} {e['company'][:26]:26} {e['form']:4} A {counts[0]:>3} 行 B {counts[1]:>3} 行  "
              f"一致 {same:>3}  字段分歧 {len(diff):>2}  仅A {len(only_a):>2}  仅B {len(only_b):>2}")
    print(f"合计：A {tot[0]} 行，B {tot[1]} 行，一致 {tot[2]}，字段分歧 {tot[3]}，仅A {tot[4]}，仅B {tot[5]}")


if __name__ == "__main__":
    main()
