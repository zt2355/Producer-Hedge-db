"""测试集标签封存（PREREG 附录 J）：任何一份测试集标签与封存哈希不符即失败。只算哈希，不解析内容。"""
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEAL_OF_LIST = "92a8029ccbe6ea544e61b18afcdc112ed8f96445f9babffdecf05ed28ad3eb52"


def test_test_labels_match_seal():
    seal = ROOT / "gold" / "test_labels.sha256"
    assert hashlib.sha256(seal.read_bytes()).hexdigest() == SEAL_OF_LIST
    lines = [ln.split() for ln in seal.read_text().splitlines()]
    assert len(lines) == 16
    for digest, rel in lines:
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == digest, rel
    assert {rel for _, rel in lines} == {str(p.relative_to(ROOT)) for p in (ROOT / "gold/labels/test").glob("*.json")}
