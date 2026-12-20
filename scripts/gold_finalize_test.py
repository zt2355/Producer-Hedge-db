"""把两份独立标注合成最终标签 gold/labels/<SET>/（PREREG 附录 E、G）；默认测试集，也可指定集合（如 hist）。

只在两份标注完全一致（gold_compare.py 无字段分歧、无单方行）时才机械合成：取 A 的行，
不确定标记取两者的并集（任一方标了就算），文件级不确定同理，B 的备注并入。
有分歧的申报由裁决子代理重读原文、直接写最终文件；这里不覆盖裁决文件，裁决文件还不存在就退出。
屏幕只打印条数，不打印标签内容。

用法：python3 scripts/gold_finalize_test.py [SET]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge.gold import check, label_path, manifest, to_position  # noqa: E402
from cqlhedge.match import pair  # noqa: E402


def join(a, b):
    a, b = (a or "").strip(), (b or "").strip()
    return a if (not b or a == b) else (f"[A] {a} [B] {b}" if a else f"[B] {b}")


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "test"
    n_rows = n_unc = n_file = n_adj = 0
    for e in manifest():
        if e["set"] != which:
            continue
        da, db = (json.loads(label_path(e, v).read_text()) for v in ("labels_a", "labels_b"))
        A = [to_position(da, r) for r in da["positions"]]
        B = [to_position(db, r) for r in db["positions"]]
        pairs, only_a, only_b = pair(A, B)
        if only_a or only_b or any(w for _, _, w in pairs) or da["table_as_of"] != db["table_as_of"] \
                or da["no_crude_positions"] != db["no_crude_positions"]:
            p = label_path(e)
            if not p.exists():
                sys.exit(f"{e['company']} {e['form']}：两份标注不一致，需要裁决")
            out = json.loads(p.read_text())      # 第三位读者已重读原文并写好最终文件：不覆盖，只校验和计数
            assert "adjudicated" in out["labeller"] and not check(out, e), f"{e['company']}：裁决文件有问题"
            n_adj += 1
            n_rows += len(out["positions"])
            n_unc += sum(r["uncertain"] for r in out["positions"])
            n_file += bool(out.get("file_uncertain"))
            continue
        row_b = {id(b): db["positions"][B.index(b)] for b in B}
        out = dict(da)
        out["labeller"] = f"{which}-A+B (identical; merged mechanically)"
        out["positions"] = []
        for a, b, _ in sorted(pairs, key=lambda t: A.index(t[0])):
            ra, rb = dict(da["positions"][A.index(a)]), row_b[id(b)]
            ra["uncertain"] = bool(ra["uncertain"] or rb["uncertain"])
            ra["uncertain_reason"] = join(ra.get("uncertain_reason"), rb.get("uncertain_reason"))
            out["positions"].append(ra)
        out["file_uncertain"] = bool(da.get("file_uncertain") or db.get("file_uncertain"))
        out["file_uncertain_reason"] = join(da.get("file_uncertain_reason"), db.get("file_uncertain_reason"))
        out["labeller_notes"] = join(da.get("labeller_notes"), db.get("labeller_notes"))
        out["no_position_evidence"] = join(da.get("no_position_evidence"), db.get("no_position_evidence"))
        errs = check(out, e)
        assert not errs, f"{e['company']} {e['form']}：合成后校验有 {len(errs)} 个问题"
        p = label_path(e)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
        n_rows += len(out["positions"])
        n_unc += sum(r["uncertain"] for r in out["positions"])
        n_file += out["file_uncertain"]
    print(f"{which} 最终标签：{n_rows} 行，行级不确定 {n_unc} 行，文件级不确定 {n_file} 份；其中由第三位读者裁决 {n_adj} 份")


if __name__ == "__main__":
    main()
