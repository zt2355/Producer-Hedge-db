# Corrections to gold labels

Dev labels may be corrected when an error is found; every change is listed here. Test labels
are never changed after sealing.

| Date | Filing | Change | Reason |
|---|---|---|---|
| 2026-11-13 | EOG 10-K 2024-12-31, 10-Q 2025-06-30 | added `file_uncertain: true` with reason | protocol v2: "no crude positions" inferred, not stated |
| 2026-11-13 | Devon 10-Q 2025-06-30, NYMEX Roll row | `index_reference` "WTI" → "" (not an evaluated field) | protocol v2: roll swaps carry no reference leg |
