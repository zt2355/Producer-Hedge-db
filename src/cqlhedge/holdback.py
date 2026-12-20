"""老年报金标准的隔离（PREREG 附录 AA）：金标准申报在开封或放行之前，任何模型调用都不许碰。

- set = hist：        标签封存并由作者在预注册附录里开封之后才放行，标志是 gold/hist_opened.json。
- set = hist_reserve：备用集。开封集通过就放行（gold/hist_reserve_released）；开封集没通过、管道要改，
                      就先给它们标注、封存，再作为改动后的一次性测试开封。
回溯脚本（套保抽取和读产量都算）在调用模型前必须对每份申报调用 assert_free()。
"""
from .gold import GOLD, manifest

MARKER = {"hist": "hist_opened.json", "hist_reserve": "hist_reserve_released"}


def held_back() -> dict[str, str]:
    """申报号 → 所属集合，只含现在还不许读的。"""
    return {e["accession"]: e["set"] for e in manifest()
            if e["set"] in MARKER and not (GOLD / MARKER[e["set"]]).exists()}


def assert_free(accession: str) -> None:
    held = held_back()
    assert accession not in held, (f"{accession} 属于 {held.get(accession)}，在 gold/{MARKER.get(held.get(accession))} "
                                   f"出现之前不许用模型读（PREREG 附录 AA）")
