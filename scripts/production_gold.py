"""产量金标准的校验、比对、合成（PREREG 附录 AB；口径见 docs/production_protocol.md）。

  python3 scripts/production_gold.py check FILE      校验一份标签，打印全部问题（标注者自查用）
  python3 scripts/production_gold.py compare SET     比对 gold/production_a 与 gold/production_b，只打印条数；
                                                     明细写入 gold/compare/production_<SET>/，主会话不打开
  python3 scripts/production_gold.py finalize SET    两份在申报所属财年上一致时合成 gold/production/<SET>/；
                                                     不一致的申报跳过并计数，留给第三位读者裁决
  python3 scripts/production_gold.py summary SET     每份申报有没有标签、几个问题；不打印内容
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge import production  # noqa: E402
from cqlhedge.gold import GOLD, manifest  # noqa: E402

HEADER = ("cik", "company", "set", "form", "period_end", "accession", "labeller", "labelled_on")


def path(entry: dict, variant: str = "production") -> Path:
    return GOLD / variant / entry["set"] / f"{entry['cik']}_{entry['period_end']}_{entry['form']}.json"


def check(doc: dict, entry: dict | None) -> list[str]:
    errs = [f"缺文件级字段 {k}" for k in HEADER if k not in doc]
    if entry is None:
        return errs + ["manifest 里找不到这份申报"]
    errs += [f"{k} 与 manifest 不一致" for k in ("cik", "form", "period_end", "accession", "set")
             if doc.get(k) != entry[k]]
    return errs + production.check(doc)


def entry_of(doc: dict) -> dict | None:
    return next((e for e in manifest() if (e["cik"], e["form"], e["period_end"]) ==
                 (doc.get("cik"), doc.get("form"), doc.get("period_end"))), None)


def pairs(which: str):
    for n, e in enumerate(manifest()):
        if e["set"] == which:
            yield n, e, path(e, "production_a"), path(e, "production_b")


def compare(which: str):
    out = GOLD / "compare" / f"production_{which}"
    out.mkdir(parents=True, exist_ok=True)
    same = diff = missing = 0
    for n, e, pa, pb in pairs(which):
        if not (pa.exists() and pb.exists()):
            print(f"{n:>2} {e['company'][:28]:28} 缺标注：A={pa.exists()} B={pb.exists()}")
            missing += 1
            continue
        a, b = json.loads(pa.read_text()), json.loads(pb.read_text())
        w = production.agree(a, b, e["period_end"])
        same += not w
        diff += bool(w)
        (out / pa.name).write_text(json.dumps({"filing": {k: e[k] for k in ("cik", "company", "form", "period_end")},
                                               "disagree_on": w, "a": a, "b": b}, indent=1, ensure_ascii=False) + "\n")
        print(f"{n:>2} {e['company'][:28]:28} {'一致' if not w else '不一致（' + str(len(w)) + ' 项）'}")
    print(f"合计：一致 {same}，不一致 {diff}，缺标注 {missing}")


def finalize(which: str):
    done = skipped = unc = 0
    for n, e, pa, pb in pairs(which):
        a, b = json.loads(pa.read_text()), json.loads(pb.read_text())
        if production.agree(a, b, e["period_end"]):
            skipped += 1
            continue
        out = dict(a)
        out["labeller"] = f"{which}-A+B (agree on the filing's fiscal year; A's record kept)"
        out["uncertain"] = bool(a["uncertain"] or b["uncertain"])
        out["uncertain_reason"] = " ".join(f"[{k}] {d['uncertain_reason'].strip()}" for k, d in (("A", a), ("B", b))
                                           if d["uncertain"])
        if b["notes"].strip() and b["notes"].strip() != a["notes"].strip():
            out["notes"] = f"[A] {a['notes'].strip()} [B] {b['notes'].strip()}".strip()
        assert not check(out, e), e["company"]
        p = path(e)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
        done += 1
        unc += out["uncertain"]
    print(f"{which} 产量标签：合成 {done} 份（其中标了不确定 {unc} 份），两份不一致、待裁决 {skipped} 份")


def summary(which: str):
    for variant in ("production_a", "production_b", "production"):
        n = bad = 0
        for e in manifest():
            if e["set"] != which or not path(e, variant).exists():
                continue
            n += 1
            bad += bool(check(json.loads(path(e, variant).read_text()), e))
        print(f"{variant}/{which}：{n} 份，有问题 {bad} 份")


def main(argv):
    if len(argv) == 2 and argv[0] == "check":
        doc = json.loads(Path(argv[1]).read_text())
        errs = check(doc, entry_of(doc))
        print("\n".join(errs) or "通过")
        sys.exit(1 if errs else 0)
    if len(argv) == 2 and argv[0] in ("compare", "finalize", "summary"):
        return {"compare": compare, "finalize": finalize, "summary": summary}[argv[0]](argv[1])
    sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
