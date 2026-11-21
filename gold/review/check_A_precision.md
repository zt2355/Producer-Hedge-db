# 核对 A：新公司抽取行的精确率（PREREG 附录 N）

15 家新公司共抽取 398 行，按种子 20261120 随机抽 30 行。这些行是抽取器的直接输出，没有标注者写过标签。

做法与之前的清单相同：点开链接，按"原文位置"和"原文"找到那一行，逐项核对"抽取"，在结论处打勾。任何一个字段不对就算不一致，请写明是哪个字段、原文是什么。

### A-01 NORTHERN OIL & GAS, INC. 10-Q 2024-09-30（第 1 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448524000214/nog-20240930.htm
- 原文位置：Item 3 Commodity Price Risk；Note 10 Derivative Instruments and Price Risk Management
- 原文：`Swaps(1) | 2025: | Q1 | 2,861,199 | 74.84 | 2,303,286 | 1,889,849 | 78.25 | 69.68`
- 抽取：swap / WTI / 2025-01 至 2025-03 / 2,861,199 桶（总量） / swap_price=74.84 / 状态 open / 期后事项：否
- 备注：Note 10 prints 2025 annual total 8,673,162 Bbl at 74.18.
- 结论：[x] 一致  [ ] 不一致，说明：

### A-02 NORTHERN OIL & GAS, INC. 10-Q 2024-09-30（第 19 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448524000214/nog-20240930.htm
- 原文位置：Note 10 Derivative Instruments and Price Risk Management
- 原文：`WTI NYMEX - Swaptions(1): | Volume (Bbl) | — | 4,958,700 | 3,512,950 | 4,369,050 | 640,500 | Weighted-Average Price ($/Bbl) | — | 74.68 | 70.42 | 70.54 | 70.00`
- 抽取：swaption_or_extendable / WTI / 2026-01 至 2026-12 / 3,512,950 桶（总量） /  / 状态 open / 期后事项：否
- 备注：Weighted-average swap price $70.42/Bbl. Counterparty option to extend swaps; effective only if exercised.
- 结论：[ ] 一致  [x] 不一致，说明：swaption 价格（原文 Note 10 中 2026 年加权均价 $70.42/Bbl 仅写在备注里，swap_price 字段为空，属已知问题 DQ-11）

### A-03 NORTHERN OIL & GAS, INC. 10-Q 2024-09-30（第 28 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448524000214/nog-20240930.htm
- 原文位置：Note 10 Derivative Instruments and Price Risk Management
- 原文：`WTI NYMEX - Call Options(1): | Volume (Bbl) | 184,000 | 4,346,420 | 4,526,365 | 3,102,500 | 366,000 | Weighted-Average Price ($/Bbl) | 85.00 | 80.36 | 70.65 | 82.94 | 80.00`
- 抽取：sold_call / WTI / 2027-01 至 2027-12 / 3,102,500 桶（总量） / ceiling_price=82.94 / 状态 open / 期后事项：否
- 备注：Sold by the Company per footnote (1).
- 结论：[x] 一致  [ ] 不一致，说明：

### A-04 NORTHERN OIL & GAS, INC. 10-K 2024-12-31（第 2 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448525000039/nog-20241231.htm
- 原文位置：Item 7A Commodity Price Risk
- 原文：`Crude Oil Contracts | Swaps(1) | 2025: | Q3 | 2,338 | 73.29`
- 抽取：swap / WTI / 2025-07 至 2025-09 / 2,338,000 桶（总量） / swap_price=73.29 / 状态 open / 期后事项：否
- 备注：Volume in MBbls x1000.
- 结论：[x] 一致  [ ] 不一致，说明：

### A-05 NORTHERN OIL & GAS, INC. 10-K 2024-12-31（第 7 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448525000039/nog-20241231.htm
- 原文位置：Item 7A Commodity Price Risk
- 原文：`Crude Oil Contracts | Swaps(1) | 2026: | Q4 | 270 | 70.15`
- 抽取：swap / WTI / 2026-10 至 2026-12 / 270,000 桶（总量） / swap_price=70.15 / 状态 open / 期后事项：否
- 备注：Volume in MBbls x1000.
- 结论：[x] 一致  [ ] 不一致，说明：

### A-06 NORTHERN OIL & GAS, INC. 10-K 2024-12-31（第 11 行，抽取器自己标了存疑）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448525000039/nog-20241231.htm
- 原文位置：Item 7A Commodity Price Risk
- 原文：`Crude Oil Contracts | Collars | 2025: | Q4 | 2,279 | 1,791 | 77.55 | 69.15`
- 抽取：two_way_collar / WTI / 2025-10 至 2025-12 / 1,791,000 桶（总量） / floor_price=69.15，ceiling_price=77.55 / 状态 open / 期后事项：否
- 存疑原因：Ceiling and floor volumes differ; floor (put) volume used.
- 备注：Volume Floor 1,791 MBbls entered; Volume Ceiling 2,279 MBbls.
- 结论：[x] 一致  [ ] 不一致，说明：

### A-07 NORTHERN OIL & GAS, INC. 10-K 2024-12-31（第 14 行，抽取器自己标了存疑）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448525000039/nog-20241231.htm
- 原文位置：Item 7A Commodity Price Risk
- 原文：`Crude Oil Contracts | Collars | 2026: | Q3 | 1,355 | 914 | 74.41 | 66.15`
- 抽取：two_way_collar / WTI / 2026-07 至 2026-09 / 914,000 桶（总量） / floor_price=66.15，ceiling_price=74.41 / 状态 open / 期后事项：否
- 存疑原因：Ceiling and floor volumes differ; floor (put) volume used.
- 备注：Volume Floor 914 MBbls entered; Volume Ceiling 1,355 MBbls.
- 结论：[x] 一致  [ ] 不一致，说明：

### A-08 NORTHERN OIL & GAS, INC. 10-K 2024-12-31（第 23 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448525000039/nog-20241231.htm
- 原文位置：Note 12 Derivative Instruments and Price Risk Management
- 原文：`WTI NYMEX - Call Options(1): | Volume (Bbl) | 3,102,500 | Weighted Average Price ($/Bbl) | 82.94`
- 抽取：sold_call / WTI / 2027-01 至 2027-12 / 3,102,500 桶（总量） / ceiling_price=82.94 / 状态 open / 期后事项：否
- 备注：Calls sold by the Company per footnote.
- 结论：[x] 一致  [ ] 不一致，说明：

### A-09 NORTHERN OIL & GAS, INC. 10-Q 2025-06-30（第 2 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448525000143/nog-20250630.htm
- 原文位置：Item 3 Commodity Price Risk；Note 10 Derivative Instruments and Price Risk Management
- 原文：`Crude Oil Contracts | Swaps(1) | 2026(1) | Q1 | 1,433,726 | 69.84 | 3,121,226 | 2,446,789 | 72.98 | 62.94`
- 抽取：swap / WTI / 2026-01 至 2026-03 / 1,433,726 桶（总量） / swap_price=69.84 / 状态 open / 期后事项：否
- 备注：Index taken from Note 10. The Note 10 annual 2026 total of 5,313,057 Bbl at $69.08 equals the sum of the 2026 quarters.
- 结论：[x] 一致  [ ] 不一致，说明：

### A-10 NORTHERN OIL & GAS, INC. 10-Q 2025-06-30（第 4 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448525000143/nog-20250630.htm
- 原文位置：Item 3 Commodity Price Risk；Note 10 Derivative Instruments and Price Risk Management
- 原文：`Crude Oil Contracts | Swaps(1) | 2026(1) | Q3 | 1,419,587 | 69.06 | 1,810,587 | 1,121,163 | 72.33 | 65.01`
- 抽取：swap / WTI / 2026-07 至 2026-09 / 1,419,587 桶（总量） / swap_price=69.06 / 状态 open / 期后事项：否
- 备注：Index taken from Note 10.
- 结论：[x] 一致  [ ] 不一致，说明：

### A-11 NORTHERN OIL & GAS, INC. 10-Q 2025-09-30（第 18 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448525000159/nog-20250930.htm
- 原文位置：Note 10 Derivative Instruments and Price Risk Management
- 原文：`NYMEX WTI - Short Call Options(1): | Volume (Bbl) | 1,095,536 | 2,701,365 | 4,420,515 | 2,602,300 ; Weighted Average Price ($/Bbl) | 80.36 | 73.18 | 79.17 | 71.39`
- 抽取：sold_call / WTI / 2026-01 至 2026-12 / 2,701,365 桶（总量） / ceiling_price=73.18 / 状态 open / 期后事项：否
- 结论：[x] 一致  [ ] 不一致，说明：

### A-12 NORTHERN OIL & GAS, INC. 10-Q 2025-09-30（第 21 行，抽取器自己标了存疑）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448525000159/nog-20250930.htm
- 原文位置：Note 10 Derivative Instruments and Price Risk Management
- 原文：`NYMEX WTI - Long Call Options(1): | Volume (Bbl) | — | 204,424 | — | — ; Weighted Average Price ($/Bbl) | — | 67.50 | — | —`
- 抽取：other / WTI / 2026-01 至 2026-12 / 204,424 桶（总量） /  / 状态 open / 期后事项：否
- 存疑原因：Purchased call is not in the instrument list.
- 备注：Purchased (long) call option with a weighted average strike of $67.50/Bbl.
- 结论：[x] 一致  [ ] 不一致，说明：

### A-13 NORTHERN OIL & GAS, INC. 10-K 2025-12-31（第 3 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448526000008/nog-20251231.htm
- 原文位置：Item 7A Commodity Price Risk；Note 12 Derivative Instruments and Price Risk Management
- 原文：`Crude Oil Contracts | Swaps(1) | 2026: | Q4 | 1,494,567 | 68.91 | 1,810,587 | 1,121,163 | 72.33 | 65.01`
- 抽取：swap / WTI / 2026-10 至 2026-12 / 1,494,567 桶（总量） / swap_price=68.91 / 状态 open / 期后事项：否
- 备注：Index from Note 12 ('NYMEX WTI - Swaps').
- 结论：[x] 一致  [ ] 不一致，说明：

### A-14 NORTHERN OIL & GAS, INC. 10-K 2025-12-31（第 14 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448526000008/nog-20251231.htm
- 原文位置：Note 12 Derivative Instruments and Price Risk Management
- 原文：`NYMEX WTI - Short Call Options(1): | Volume (Bbl) | 2,701,365 | 4,420,515 | 2,602,300 | — | Weighted Average Price ($/Bbl) | 73.18 | 79.17 | 71.39 | —`
- 抽取：sold_call / WTI / 2026-01 至 2026-12 / 2,701,365 桶（总量） / ceiling_price=73.18 / 状态 open / 期后事项：否
- 结论：[x] 一致  [ ] 不一致，说明：

### A-15 NORTHERN OIL & GAS, INC. 10-Q 2026-03-31（第 3 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448526000020/nog-20260331.htm
- 原文位置：Item 3 Quantitative and Qualitative Disclosures about Market Risk；Note 10 Derivative Instruments and Price Risk Management
- 原文：`Swaps(1) | 2027(1) | Q1 | 652,500 | 69.01 | 607,500 | 607,500 | 225,000 | 73.76 | 61.14 | 45.00`
- 抽取：swap / WTI / 2027-01 至 2027-03 / 652,500 桶（总量） / swap_price=69.01 / 状态 open / 期后事项：否
- 备注：Index from Note 10 'NYMEX WTI - Swaps'; the Note 10 annual 2027 total of 2,232,250 Bbl at 69.39 equals the sum of the Item 3 quarters.
- 结论：[x] 一致  [ ] 不一致，说明：

### A-16 NORTHERN OIL & GAS, INC. 10-Q 2026-03-31（第 14 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448526000020/nog-20260331.htm
- 原文位置：Note 10 Derivative Instruments and Price Risk Management
- 原文：`2027 | Argus WTI Midland CMA Diff - Basis Swaps: | Volume (Bbl) | 3,467,500 | Weighted Average Price ($/Bbl) | 0.80`
- 抽取：basis_swap / WTI_MIDLAND / 2027-01 至 2027-12 / 3,467,500 桶（总量） / differential=0.8 / 状态 open / 期后事项：否
- 结论：[x] 一致  [ ] 不一致，说明：

### A-17 NORTHERN OIL & GAS, INC. 10-Q 2026-03-31（第 23 行，抽取器自己标了存疑）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448526000020/nog-20260331.htm
- 原文位置：Note 10 Derivative Instruments and Price Risk Management
- 原文：`2028 | ICE Brent - Call Options (1): | Volume (Bbl) | 316,590 | Weighted Average Price ($/Bbl) | 80.00 // footnote: Call Options are crude oil and natural gas derivative contracts sold by the Company that give counterparties the option to exercise certain derivative contracts.`
- 抽取：sold_call / BRENT / 2028-01 至 2028-12 / 316,590 桶（总量） / ceiling_price=80.0 / 状态 open / 期后事项：否
- 存疑原因：The line does not say short or long; sold status is inferred from footnote (1).
- 备注：Treated as sold per footnote (1).
- 结论：[x] 一致  [ ] 不一致，说明：

### A-18 NORTHERN OIL & GAS, INC. 10-Q 2026-06-30（第 11 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448526000032/nog-20260630.htm
- 原文位置：Item 3 Commodity Price Risk
- 原文：`2029(1) | Q2 | 45,500 | 70.04 | — | — | — | — | — | —`
- 抽取：swap / WTI / 2029-04 至 2029-06 / 45,500 桶（总量） / swap_price=70.04 / 状态 open / 期后事项：否
- 备注：Index from Note 10.
- 结论：[x] 一致  [ ] 不一致，说明：

### A-19 NORTHERN OIL & GAS, INC. 10-Q 2026-06-30（第 15 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448526000032/nog-20260630.htm
- 原文位置：Note 10 Derivative Instruments and Price Risk Management
- 原文：`2027 | NYMEX WTI - Short Swaptions(1): | Volume (Bbl) | 8,034,900 | Weighted Average Price ($/Bbl) | 68.76`
- 抽取：swaption_or_extendable / WTI / 2027-01 至 2027-12 / 8,034,900 桶（总量） / swap_price=68.76 / 状态 open / 期后事项：否
- 备注：Sold swaption; counterparty option to extend swaps at $68.76/Bbl.
- 结论：[x] 一致  [ ] 不一致，说明：

### A-20 NORTHERN OIL & GAS, INC. 10-Q 2026-06-30（第 25 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448526000032/nog-20260630.htm
- 原文位置：Note 10 Derivative Instruments and Price Risk Management
- 原文：`2026 | Argus WTI Midland TMA Diff - Basis Swaps: | Volume (Bbl) | 720,858 | Weighted Average Price ($/Bbl) | 1.16`
- 抽取：basis_swap / WTI_MIDLAND / 2026-07 至 2026-12 / 720,858 桶（总量） / differential=1.16 / 状态 open / 期后事项：否
- 备注：Trade month average (TMA) differential; a separate line from the CMA basis swaps.
- 结论：[x] 一致  [ ] 不一致，说明：

### A-21 NORTHERN OIL & GAS, INC. 10-Q 2026-06-30（第 37 行，抽取器自己标了存疑）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448526000032/nog-20260630.htm
- 原文位置：Note 10 Derivative Instruments and Price Risk Management
- 原文：`2027 | NYMEX WTI - Three Way Collars: | Collar Sub Floor Volume (Bbl) | 491,250 | Weighted Average Sub Floor Price ($/Bbl) | 45.00 | Weighted Average Floor Price ($/Bbl) | 58.85 | Weighted Average Ceiling Price ($/Bbl) | 72.39`
- 抽取：three_way_collar / WTI / 2027-01 至 2027-12 / 491,250 桶（总量） / sub_floor_price=45.0，floor_price=58.85，ceiling_price=72.39 / 状态 open / 期后事项：否
- 存疑原因：Item 3 quarterly table merges collar types; annual Note 10 line used instead.
- 备注：Item 3 quarterly sub-floor volumes (225,000 + 227,500 + 38,750) sum to 491,250.
- 结论：[x] 一致  [ ] 不一致，说明：

### A-22 Kosmos Energy Ltd. 10-Q 2025-06-30（第 7 行，抽取器自己标了存疑）
- 链接：https://www.sec.gov/Archives/edgar/data/1509991/000150999125000063/kos-20250630.htm
- 原文位置：Note 7 Derivative Financial Instruments；Item 3 Commodity Price Sensitivity
- 原文：`2026: | Jan - Dec | Swaps(1) | Dated Brent | 1,000 | — | 72.46 | — | — | 80.00 // footnote: (1)Includes call option contracts sold to counterparties to enhance Swaps.`
- 抽取：sold_call / BRENT / 2026-01 至 2026-12 / 1,000,000 桶（总量） / ceiling_price=80.0 / 状态 open / 期后事项：否
- 存疑原因：Enhanced swap (swap plus sold call) printed on one line and split into swap and sold_call rows.
- 备注：Sold call leg of the enhanced swap; the strike is the $80.00 in the Ceiling column.
- 结论：[x] 一致  [ ] 不一致，说明：

### A-23 Kosmos Energy Ltd. 10-K 2025-12-31（第 0 行，抽取器自己标了存疑）
- 链接：https://www.sec.gov/Archives/edgar/data/1509991/000150999126000017/kos-20251231.htm
- 原文位置：Note 9 Derivative Financial Instruments；Item 7A
- 原文：`2026: | Jan - Jun | Two-way collars | Dated Brent | 1,000 | 1.55 | — | — | 60.00 | 74.75`
- 抽取：two_way_collar / BRENT / 2026-01 至 2026-06 / 1,000,000 桶（总量） / floor_price=60.0，ceiling_price=74.75，deferred_premium=1.55 / 状态 open / 期后事项：否
- 存疑原因：Printed as 'Two-way collars' but carries a deferred premium; it could alternatively be classed as premium_collar.
- 备注：Net deferred premium payable of $1.55/bbl printed for this line.
- 结论：[x] 一致  [ ] 不一致，说明：

### A-24 Kosmos Energy Ltd. 10-Q 2026-03-31（第 4 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1509991/000150999126000027/kos-20260331.htm
- 原文位置：Note 9 Derivative Financial Instruments；Item 3 Commodity Price Sensitivity
- 原文：`2026: | Apr - Dec | Swaps(1) | Dated Brent | 750 | — | 72.46 | — | — | 80.00 // footnote: (1)Includes option contracts sold to counterparties to enhance Swaps.`
- 抽取：swap / BRENT / 2026-04 至 2026-12 / 750,000 桶（总量） / swap_price=72.46 / 状态 open / 期后事项：否
- 备注：The same line prints an $80.00 ceiling (sold call); it is entered as a separate sold_call row.
- 结论：[x] 一致  [ ] 不一致，说明：

### A-25 Kosmos Energy Ltd. 10-Q 2026-03-31（第 7 行，抽取器自己标了存疑）
- 链接：https://www.sec.gov/Archives/edgar/data/1509991/000150999126000027/kos-20260331.htm
- 原文位置：Note 9 Derivative Financial Instruments；Item 3 Commodity Price Sensitivity
- 原文：`2026: | Apr - Dec | Swaps(1) | Dated Brent | 1,500 | — | 69.70 | 55.00 | — | — // footnote: (1)Includes option contracts sold to counterparties to enhance Swaps.`
- 抽取：sold_put / BRENT / 2026-04 至 2026-12 / 1,500,000 桶（总量） / sub_floor_price=55.0 / 状态 open / 期后事项：否
- 存疑原因：Sold put embedded in an enhanced-swap line; split from the swap row and given the line's volume.
- 备注：Sold put printed in the Sold Put column of the enhanced swap line.
- 结论：[x] 一致  [ ] 不一致，说明：

### A-26 Kosmos Energy Ltd. 10-Q 2026-03-31（第 8 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1509991/000150999126000027/kos-20260331.htm
- 原文位置：Note 9 Derivative Financial Instruments；Item 3 Commodity Price Sensitivity
- 原文：`2026: | Apr - Dec | Swaps(1) | NYMEX WTI | 1,125 | — | 64.83 | 50.00 | — | — // footnote: (1)Includes option contracts sold to counterparties to enhance Swaps.`
- 抽取：swap / WTI / 2026-04 至 2026-12 / 1,125,000 桶（总量） / swap_price=64.83 / 状态 open / 期后事项：否
- 备注：The same line prints a $50.00 sold put; it is entered as a separate sold_put row.
- 结论：[x] 一致  [ ] 不一致，说明：

### A-27 TALOS ENERGY INC. 10-K 2025-12-31（第 1 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1724965/000119312526067807/talo-20251231.htm
- 原文位置：Note 6 — Financial Instruments
- 原文：`Two-Way Collar Contracts | Crude oil: | January 2026 – December 2026 | NYMEX WTI CMA | 11,997 | 60.00 | 68.25`
- 抽取：two_way_collar / WTI / 2026-01 至 2026-12 / 11,997 桶/日 / floor_price=60.0，ceiling_price=68.25 / 状态 open / 期后事项：否
- 备注：The filing describes these as costless collars (no net premium). Volumes are average daily volumes.
- 结论：[x] 一致  [ ] 不一致，说明：

### A-28 MACH NATURAL RESOURCES LP 10-Q 2025-06-30（第 0 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1980088/000162828025038877/mnr-20250630.htm
- 原文位置：Note 7 Derivative Contracts
- 原文：`Q3 2025 | 705 | 68.41`
- 抽取：swap / WTI / 2025-07 至 2025-09 / 705,000 桶（总量） / swap_price=68.41 / 状态 open / 期后事项：否
- 备注：Volume printed as 705 Mbbl.
- 结论：[x] 一致  [ ] 不一致，说明：

### A-29 MACH NATURAL RESOURCES LP 10-Q 2025-06-30（第 2 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1980088/000162828025038877/mnr-20250630.htm
- 原文位置：Note 7 Derivative Contracts
- 原文：`Q1 2026 | 600 | 67.35`
- 抽取：swap / WTI / 2026-01 至 2026-03 / 600,000 桶（总量） / swap_price=67.35 / 状态 open / 期后事项：否
- 备注：Volume printed as 600 Mbbl.
- 结论：[x] 一致  [ ] 不一致，说明：

### A-30 MACH NATURAL RESOURCES LP 10-Q 2025-06-30（第 4 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1980088/000162828025038877/mnr-20250630.htm
- 原文位置：Note 7 Derivative Contracts
- 原文：`Q3 2026 | 266 | 66.20`
- 抽取：swap / WTI / 2026-07 至 2026-09 / 266,000 桶（总量） / swap_price=66.2 / 状态 open / 期后事项：否
- 备注：Volume printed as 266 Mbbl.
- 结论：[x] 一致  [ ] 不一致，说明：

