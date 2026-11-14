"""头寸配对与逐字段比较（PREREG.md 第 5 节、附录 E"重复键"）。

配对键：申报、工具、基准、结算起止。同一键下有多行时，先配"全部评估字段都相等"的，
再按错误字段数从少到多配其余的，使完全正确的配对数最大。评估和双人标注比对共用。
"""
from collections import defaultdict

from .schema import EVALUATED, PRICE_FIELDS, HedgePosition

PRICE_TOL, VOLUME_TOL = 0.005, 0.5
KEY_FIELDS = ("instrument", "index", "settle_start", "settle_end")
_PRICE_LIKE = set(PRICE_FIELDS) | {"deferred_premium"}


def field_equal(name: str, a, b) -> bool:
    if a is None or b is None:
        return a is None and b is None
    if name in _PRICE_LIKE:
        return abs(a - b) <= PRICE_TOL + 1e-9
    if name == "volume_bpd":
        return abs(a - b) <= VOLUME_TOL + 1e-9
    return a == b


def wrong_fields(g: HedgePosition, p: HedgePosition) -> list[str]:
    return [f for f in EVALUATED if not field_equal(f, getattr(g, f), getattr(p, f))]


def pair(gold: list[HedgePosition], pred: list[HedgePosition]):
    """返回 (配对列表 [(g, p, 错误字段)], 未配上的 gold, 未配上的 pred)。输入顺序决定同分时的次序。"""
    gs, ps = defaultdict(list), defaultdict(list)
    for g in gold:
        gs[g.key()].append(g)
    for p in pred:
        ps[p.key()].append(p)
    pairs, miss, spurious = [], [], []
    for k in sorted(set(gs) | set(ps)):
        G, P = list(gs.get(k, [])), list(ps.get(k, []))
        cand = sorted(((len(wrong_fields(g, p)), i, j) for i, g in enumerate(G) for j, p in enumerate(P)))
        used_g, used_p = set(), set()
        for n, i, j in cand:
            if i not in used_g and j not in used_p:
                used_g.add(i)
                used_p.add(j)
                pairs.append((G[i], P[j], wrong_fields(G[i], P[j])))
        miss += [g for i, g in enumerate(G) if i not in used_g]
        spurious += [p for j, p in enumerate(P) if j not in used_p]
    return pairs, miss, spurious
