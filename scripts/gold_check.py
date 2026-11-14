"""校验金标准标签文件。

  python3 scripts/gold_check.py FILE.json      校验一份文件，打印全部问题（标注者自查用）
  python3 scripts/gold_check.py --summary      全部申报的汇总：只打印行数、不确定行数和问题条数，
                                               不打印任何标签内容（主会话可对测试集使用）
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge.gold import check, label_path, manifest  # noqa: E402


def main(argv):
    if argv and argv[0] != "--summary":
        doc = json.loads(Path(argv[0]).read_text())
        entry = next((e for e in manifest() if (e["cik"], e["form"], e["period_end"]) ==
                      (doc.get("cik"), doc.get("form"), doc.get("period_end"))), None)
        errs = check(doc, entry) if entry else ["manifest 里找不到这份申报"]
        print("\n".join(errs) or f"通过：{len(doc['positions'])} 行")
        sys.exit(1 if errs else 0)
    variant = argv[1] if len(argv) > 1 else "labels"
    bad = 0
    for n, e in enumerate(manifest()):
        p = label_path(e, variant)
        if not p.exists():
            print(f"{n:>2} {e['set']:4} {e['company'][:26]:26} {e['form']:4} {e['period_end']}  未标注")
            bad += 1
            continue
        doc = json.loads(p.read_text())
        errs = check(doc, e)
        bad += bool(errs)
        print(f"{n:>2} {e['set']:4} {e['company'][:26]:26} {e['form']:4} {e['period_end']}  "
              f"行数 {len(doc['positions']):>3}  不确定 {sum(r.get('uncertain', False) for r in doc['positions']):>2}  "
              f"问题 {len(errs)}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
