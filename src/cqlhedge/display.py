"""写进 output/ 的状态栏一律用英文：把管道内部的中文提示翻成英文。

只在写文件时调用，不改 schema、llm、pit 里的原始提示（管道冻结，测试也按中文原文断言）。
"""
import re

_RULES = [
    (r"第 (\d+) 行校验未过：", r"row \1 failed validation: "),
    (r"第 (\d+) 行无法转换，已丢弃：", r"row \1 could not be converted and was dropped: "),
    (r"no_crude_positions 与 positions 是否为空不一致", "no_crude_positions disagrees with whether positions is empty"),
    (r"卖出看跌价须低于买入看跌价", "sold put price must be below bought put price"),
    (r"下限须低于上限", "floor must be below ceiling"),
    (r"结算期首月晚于末月", "settlement start is after settlement end"),
    (r"未平仓头寸的结算期必须晚于报告期末", "open positions must settle after the period end"),
    (r"日均量必须为正", "daily volume must be positive"),
    (r"递延权利金不能为负", "deferred premium cannot be negative"),
    (r"roll_swap 的基准应为 NYMEX_ROLL", "roll_swap index should be NYMEX_ROLL"),
    (r" 不在允许值内", " is not an allowed value"),
    (r" 不是 YYYY-MM", " is not YYYY-MM"),
    (r"(\w+) 缺 (\w+)", r"\1 is missing \2"),
    (r"(\w+) 不应有 (\w+)", r"\1 should not have \2"),
    (r"接收 (.+?) 在 17:30 前，申报日应为当天，实际 (\S+)",
     r"accepted \1, before 17:30 ET, so the filing date should be that day; it is \2"),
    (r"接收 (.+?) 在 17:30 后，申报日应顺延，实际 (\S+)",
     r"accepted \1, after 17:30 ET, so the filing date should roll forward; it is \2"),
    (r"accepted_et 必须带时区", "accepted_et must carry a time zone"),
    (r"取不到：", "unavailable: "),
    (r"；", "; "),
]
_CJK = re.compile(r"[　-〿一-鿿＀-￯]")


def en(text: str) -> str:
    """翻译后若仍有中文字符，说明出现了这里没列的提示，直接报错，不让它悄悄写进输出。"""
    for pat, rep in _RULES:
        text = re.sub(pat, rep, text)
    assert not _CJK.search(text), f"输出提示里还有未翻译的中文：{text!r}"
    return text
