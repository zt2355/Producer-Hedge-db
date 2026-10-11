"""时点（PIT）规则与断言。

一份申报在美东接收时刻 accepted_et 之后才算公开可得。按日期 t 构建的任何面板
只能包含 accepted_et <= t 的申报。
"""
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
FILING_CUTOFF = time(17, 30)  # Reg S-T 201.13：美东 17:30 后接收的，申报日记为下一个工作日
GRACE_END = time(17, 40)      # 截止按"提交"计，接收会滞后几分钟；过渡区内当天或顺延都接受
MAX_HOLIDAY_GAP = 4           # 17:30 后接收时，申报日最多顺延的自然日数（周末加节假日）


def check_acceptance(accepted_et: datetime, filing_date: date) -> None:
    """断言接收时间与 SEC 申报日一致；用来证明 accepted_et 的时区口径正确。"""
    assert accepted_et.tzinfo is not None, "accepted_et 必须带时区"
    local = accepted_et.astimezone(ET)
    if local.time() <= FILING_CUTOFF:
        assert filing_date == local.date(), (
            f"接收 {local} 在 17:30 前，申报日应为当天，实际 {filing_date}")
    else:
        gap = (filing_date - local.date()).days
        lo = 0 if local.time() <= GRACE_END else 1
        assert lo <= gap <= MAX_HOLIDAY_GAP, (
            f"接收 {local} 在 17:30 后，申报日应顺延，实际 {filing_date}")


def as_of(rows: list[dict], t: datetime) -> list[dict]:
    """只保留 t 时刻已公开的申报；t 必须带时区。"""
    assert t.tzinfo is not None, "t 必须带时区"
    out = [r for r in rows if r["accepted_et"] <= t]
    assert all(r["accepted_et"] <= t for r in out)
    return out


def truncation_guard(build, rows: list[dict], t: datetime) -> None:
    """截断守卫：用全部申报和只用 t 之前的申报构建 t 时刻的面板，结果必须相同。

    build(rows, t) 是任意面板构建函数。若两者不同，说明 build 用到了 t 之后的信息。
    """
    truncated = [r for r in rows if r["accepted_et"] <= t]
    assert build(rows, t) == build(truncated, t), f"面板在 {t} 用到了未来申报"
