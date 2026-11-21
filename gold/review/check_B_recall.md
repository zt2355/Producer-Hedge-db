# 核对 B：有没有漏掉的头寸（PREREG 附录 N）

这一项不看任何抽取结果或标签。对下面 4 份申报，各花 10–15 分钟：

1. 打开链接，用页内搜索依次搜 `swap`、`collar`、`put`、`derivative`、`hedg`、`Bbl`。
2. 找出每一处给出**原油**衍生品头寸、且同时有数量和价格的表或句子。常见位置：财务报表附注里的衍生品附注、
   MD&A、Item 3（10-Q）或 Item 7A（10-K）、期后事项。只有天然气或 NGL 的不算；只给公允价值、没有逐笔量和价格的不算；
   报告期内已经结算完的不算。
3. 对每一处，写下它在哪里、表是截至哪一天的、有几行原油头寸（最细的那一层：有分季度就数季度，不数合计行）。
   同一张表在两处重复出现，两处都记下来并注明"与某处相同"。
4. 四份都数完之后，再打开 `check_B_key.md` 对照，把差异写在每份末尾。

## B-1 SM Energy Co 10-Q 2026-06-30
- 链接：https://www.sec.gov/Archives/edgar/data/893538/000089353826000121/sm-20260630.htm

| 位置（章节、表名） | 表的截止日期 | 原油头寸行数 | 备注（如"与上一处相同""期后新增"） |
|---|---|---|---|
| Part I, Item 1 — Note 8 Derivative Financial Instruments, "Summary of Oil, Gas, and NGL Derivative Contracts in Place" | 2026-06-30 | 13 | 油类明细（2028 列全为 —）：NYMEX WTI Swaps 3（Q3 2026、Q4 2026、2027）；NYMEX WTI Collars 3；WTI Midland-NYMEX WTI Basis Swaps 3；WTI Houston MEH-NYMEX WTI Basis Swaps 2（Q3/Q4 2026）；NYMEX WTI Roll Differential Swaps 2（Q3/Q4 2026）。天然气与 NGL（Ethane）不计入。Item 2 MD&A 仅给 10% 敏感性分析，Item 3 仅交叉引用 Item 2 与 Note 8；无期后新增衍生品披露。 |

- 与对照答案比较后的结论：[x] 行数一致  [ ] 有差异，说明：独立计数 13 行（期后 0 行），与对照答案 13 行完全一致。

## B-2 California Resources Corp 10-Q 2026-06-30
- 链接：https://www.sec.gov/Archives/edgar/data/1609253/000160925326000130/crc-20260630.htm

| 位置（章节、表名） | 表的截止日期 | 原油头寸行数 | 备注（如"与上一处相同""期后新增"） |
|---|---|---|---|
| Part I, Item 1 — Note 6 Derivatives, "Summary of Derivative Contracts"（Brent-based contracts for forecasted oil production） | 2026-06-30 | 18 | 6 个期限（Q3 2026、Q4 2026、Q1 2027、Q2 2027、2H 2027、2028）× 3 个分列工具：Sold Calls 6 + Purchased Puts 6 + Swaps 6 = 18（Sold Calls 与 Purchased Puts 同量但分列披露，按原表分行计）。天然气采购互换表不计入；Item 3 仅给"2026 余下时间约 64% 产量、加权平均下限 $64.88"的比例摘要（无桶数）并引用 Note 6；Note 15 期后事项仅披露股利。 |

- 与对照答案比较后的结论：[x] 行数一致  [ ] 有差异，说明：独立计数 18 行（期后 0 行），与对照答案 18 行完全一致。

## B-3 TALOS ENERGY INC. 10-K 2024-12-31
- 链接：https://www.sec.gov/Archives/edgar/data/1724965/000095017025028223/talo-20241231.htm

| 位置（章节、表名） | 表的截止日期 | 原油头寸行数 | 备注（如"与上一处相同""期后新增"） |
|---|---|---|---|
| Part IV, Item 15 — Note 6 Financial Instruments, "Oil and Natural Gas Derivatives" — Swap Contracts | 2024-12-31 | 2 | Crude oil 两行：Jan–Dec 2025（25,951 Bbls/d @ $72.66）、Jan–Jun 2026（10,497 Bbls/d @ $65.98），均为 NYMEX WTI CMA。天然气两行不计入。 |
| Part IV, Item 15 — Note 6 Financial Instruments, "Oil and Natural Gas Derivatives" — Two-Way Collar Contracts | 2024-12-31 | 1 | Crude oil 一行：Jan–Mar 2025（3,000 Bbls/d @ $65.00 / $84.35），NYMEX WTI CMA。Item 7A 仅给总量摘要（11,642 MBbls，无价格）与 10% 敏感性并引用 Note 6；Note 18 期后事项仅涉及 Monument 权益收购。 |

- 与对照答案比较后的结论：[x] 行数一致  [ ] 有差异，说明：独立计数 2 + 1 = 3 行（期后 0 行），与对照答案 3 行完全一致。

## B-4 Kosmos Energy Ltd. 10-K 2024-12-31
- 链接：https://www.sec.gov/Archives/edgar/data/1509991/000150999125000026/kos-20241231.htm

| 位置（章节、表名） | 表的截止日期 | 原油头寸行数 | 备注（如"与上一处相同""期后新增"） |
|---|---|---|---|
| Part II, Item 7A — "Commodity Price Sensitivity"（主表） | 2024-12-31 | 3 | 2025 年 3 行 Dated Brent：Jan–Jun Two-way collars（2,000 MBbl）、Jan–Jun Swaps（2,000 MBbl）、Jan–Dec Two-way collars（2,000 MBbl），附公允价值列。 |
| Part II, Item 7A — "Commodity Price Sensitivity"（表下文字） | 2025-01（期后） | 1 | 期后新增：2025 年 1 月签订 Dated Brent three-way collars（2.0 MMBbl，Jan–Dec 2025，$55/$70/$85）。 |
| Part II, Item 8 — Note 9 Derivative Financial Instruments, "Oil Derivative Contracts"（主表） | 2024-12-31 | 3 | 与 Item 7A 主表相同（不含公允价值列）。利率互换表不计入。 |
| Part II, Item 8 — Note 9 Derivative Financial Instruments, "Oil Derivative Contracts"（表下文字） | 2025-01（期后） | 1 | 与 Item 7A 表下期后新增句子相同。 |

- 与对照答案比较后的结论：[x] 行数一致  [ ] 有差异，说明：去重后独立计数 3（期末）+ 1（期后）= 4 行，与对照答案 4 行（其中期后事项 1 行）完全一致。
