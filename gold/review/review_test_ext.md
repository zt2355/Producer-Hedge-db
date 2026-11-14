# 金标准抽查清单（测试集扩充部分（附录 H））

共 56 行：不确定 14 行全部列出；其余 42 行按种子 20261113 随机抽 30%（13 行）。另有 1 份申报需要文件级核对。

做法：点开链接，按"原文位置"找到那一行，核对"标注"是否与原文一致，在结论处打勾。字段含义见 docs/data_dictionary.md。

## 一、文件级核对（标注者对整份申报的结论有保留）

### XF-01 Crescent Energy Co 10-K 2025-12-31
- 链接：https://www.sec.gov/Archives/edgar/data/1866175/000186617526000026/crgy-20251231.htm
- 标注结论：9 行原油头寸
- 保留原因：Footnote (3) of the position table reads 'Represents outstanding crude oil collar options exercisable by the counterparty until December 2026', but its marker sits on a row inside the 'Natural gas swaps (MMBtu)' block ('2027 (3) | 18,250 | $4.19', single gas-level price). Treated as a natural gas row with a misworded footnote and NOT labelled; if the footnote wording is right and the marker misplaced, a crude collar-option row would be missing from the table as printed. Author should confirm.
- 依据：
- 标注者备注：[A] Only one position table in the filing (Note 5, 'net volume positions by commodity as of December 31, 2025'); MD&A and Item 7A give only hedged percentages, aggregate notional/fair value and a sensitivity, and refer to Note 5. Note 17 Subsequent Events has no derivative disclosures. Not labelled: natural gas rows, Ridgemar and Vital contingent consideration (earn-outs), 'settlement of acquired derivative contracts' amounts. Cases the protocol does not settle: (1) rows footnoted as swap options exercisable by the counterparty are printed inside the swaps block with a bare production year and only an exercise deadline; entered as swaption_or_extendable with the printed fixed price in swap_price and the bare-year settlement rule, flagged uncertain. (2) Footnote (3) says 'crude oil collar options' but is attached to a natural gas swap row; treated as gas, not labelled, file flagged uncertain. (3) Collar prices are printed in one 'Weighted Average Fixed Price' column separated by dashes with no floor/ceiling headers; assigned in ascending order per the note's definitions (not flagged). Also: crude oil basis swap index pair is never named (protocol rule applied: most plausible value entered, row flagged). Volumes are printed '(in thousands)' and were multiplied by 1,000. [B] Only one position table (Note 5, 'net volume positions by commodity as of December 31, 2025'); Item 7A and MD&A give only notional/fair value/sensitivity and hedged-percentage summaries; Note 17 Subsequent Events has no derivative disclosures. Volumes are printed 'in thousands' of Bbls, multiplied by 1,000; all are totals. Not labelled: Ridgemar contingent consideration (WTI-linked earn-out, excluded by v2 ruling). Cases not settled by the protocol: (1) footnoted crude oil swap options (swaptions sold to counterparties) printed inside the swaps table: labelled swaption_or_extendable with strike in swap_price, flagged; (2) collar price columns lack header labels, assigned by order; (3) footnote (3) on a natural gas swaps row (MMBtu) says 'crude oil collar options' - apparent misprint; row is natural gas so not labelled.
- 结论：[ ] 同意  [ ] 不同意，说明：

## 二、逐行核对

### X-01 Crescent Energy Co 10-K 2025-12-31（第 1 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1866175/000186617526000026/crgy-20251231.htm
- 原文位置：Note 5 Derivatives
- 原文：`Crude oil swaps – WTI (Bbls): | 2026 (1) | 368 | $67.03 // footnote: (1) Represents outstanding crude oil swap options exercisable by the counterparty until June 2026.`
- 标注：swaption_or_extendable / WTI / 2026-01 至 2026-12 / 368,000 桶（总量） / swap_price=67.03 / 状态 open / 期后事项：否
- 不确定原因：[A] Counterparty-exercisable option, not a firm position (protocol: flag such structures). Settlement period follows the bare-year rule applied to the printed production period; the footnote gives only the exercise deadline, so the actual production months covered may be a sub-period of the printed year. Choice of price field for an option row is not fixed by the protocol. [B] Swaption structure not in instrument list; exercise window (until June 2026) lies inside the printed 2026 production period, so actual settlement months if exercised are unclear.
- 备注：Printed inside the 'Crude oil swaps – WTI' block with a footnote marking it as crude oil swap options exercisable by the counterparty. Entered as swaption_or_extendable; the printed weighted average fixed price is entered in swap_price (the fixed price of the underlying swap). Volume printed in thousands of Bbls. Exercisable until June 2026 per footnote.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-02 Crescent Energy Co 10-K 2025-12-31（第 2 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1866175/000186617526000026/crgy-20251231.htm
- 原文位置：Note 5 Derivatives
- 原文：`Crude oil swaps – WTI (Bbls): | 2027 (2) | 3,650 | $75.00 // footnote: (2) Represents outstanding crude oil swap options exercisable by the counterparty until December 2026.`
- 标注：swaption_or_extendable / WTI / 2027-01 至 2027-12 / 3,650,000 桶（总量） / swap_price=75.0 / 状态 open / 期后事项：否
- 不确定原因：[A] Counterparty-exercisable option, not a firm position (protocol: flag such structures). Settlement period follows the bare-year rule applied to the printed production period; the footnote gives only the exercise deadline, so the actual production months covered may be a sub-period of the printed year. Choice of price field for an option row is not fixed by the protocol. [B] Swaption structure not in instrument list.
- 备注：Printed inside the 'Crude oil swaps – WTI' block with a footnote marking it as crude oil swap options exercisable by the counterparty. Entered as swaption_or_extendable; the printed weighted average fixed price is entered in swap_price (the fixed price of the underlying swap). Volume printed in thousands of Bbls. Exercisable until December 2026 per footnote.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-03 Crescent Energy Co 10-K 2025-12-31（第 4 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1866175/000186617526000026/crgy-20251231.htm
- 原文位置：Note 5 Derivatives
- 原文：`Crude oil two-way collars – WTI (Bbls): | 2026 | 4,361 | $60.25 | — | $70.37`
- 标注：two_way_collar / WTI / 2026-01 至 2026-12 / 4,361,000 桶（总量） / floor_price=60.25，ceiling_price=70.37 / 状态 open / 期后事项：否
- 不确定原因：[B] Collar price columns have no header labels (only 'Weighted Average Fixed Price' heads the first price column); prices assigned to sub-floor/floor/ceiling by order and magnitude, consistent with the note's collar description.
- 备注：Prices are printed in a single 'Weighted Average Fixed Price' column separated by dashes, without separate floor/ceiling headers; assigned in ascending order per the note text (fixed subfloor < fixed floor < fixed ceiling). Volume printed in thousands of Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-04 Crescent Energy Co 10-K 2025-12-31（第 5 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1866175/000186617526000026/crgy-20251231.htm
- 原文位置：Note 5 Derivatives
- 原文：`Crude oil three-way collars – WTI (Bbls): | 2026 | 1,643 | $48.00 | — | $60.00 | — | $72.00`
- 标注：three_way_collar / WTI / 2026-01 至 2026-12 / 1,643,000 桶（总量） / sub_floor_price=48.0，floor_price=60.0，ceiling_price=72.0 / 状态 open / 期后事项：否
- 不确定原因：[B] Collar price columns have no header labels (only 'Weighted Average Fixed Price' heads the first price column); prices assigned to sub-floor/floor/ceiling by order and magnitude, consistent with the note's collar description.
- 备注：Prices are printed in a single 'Weighted Average Fixed Price' column separated by dashes, without separate floor/ceiling headers; assigned in ascending order per the note text (fixed subfloor < fixed floor < fixed ceiling). Volume printed in thousands of Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-05 Crescent Energy Co 10-K 2025-12-31（第 6 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1866175/000186617526000026/crgy-20251231.htm
- 原文位置：Note 5 Derivatives
- 原文：`Crude oil two-way collars – Brent (Bbls): | 2026 | 183 | $60.00 | — | $82.00`
- 标注：two_way_collar / BRENT / 2026-01 至 2026-12 / 183,000 桶（总量） / floor_price=60.0，ceiling_price=82.0 / 状态 open / 期后事项：否
- 不确定原因：[B] Collar price columns have no header labels (only 'Weighted Average Fixed Price' heads the first price column); prices assigned to sub-floor/floor/ceiling by order and magnitude, consistent with the note's collar description.
- 备注：Prices are printed in a single 'Weighted Average Fixed Price' column separated by dashes, without separate floor/ceiling headers; assigned in ascending order per the note text (fixed subfloor < fixed floor < fixed ceiling). Volume printed in thousands of Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-06 Crescent Energy Co 10-K 2025-12-31（第 7 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1866175/000186617526000026/crgy-20251231.htm
- 原文位置：Note 5 Derivatives
- 原文：`Crude oil basis swaps (Bbls): | 2026 | 11,309 | $1.55`
- 标注：basis_swap / WTI_HOUSTON / 2026-01 至 2026-12 / 11,309,000 桶（总量） / differential=1.55 / 状态 open / 期后事项：否
- 不确定原因：[A] The filing never names the index pair of the crude oil basis swaps (heading is only 'Crude oil basis swaps (Bbls)'; the note text says only that they fix the differential between the index price at which production is sold and the index used in the swap). WTI_HOUSTON vs WTI entered as the most plausible reading (largest operating area is the Eagle Ford, Gulf Coast pricing; positive differential); it could equally be WTI Midland or a blend of locations. [B] Filing never names the location leg of the crude oil basis swaps; WTI_HOUSTON chosen as most plausible (core Eagle Ford production, positive differential), WTI_MIDLAND also possible.
- 备注：Volume printed in thousands of Bbls. Index pair not stated anywhere in the filing; differential printed positive.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-07 Crescent Energy Co 10-Q 2026-06-30（第 2 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1866175/000186617526000114/crgy-20260630.htm
- 原文位置：Note 4 Derivatives
- 原文：`Crude oil swaps – WTI (Bbls): | 2027 (1) | 4,563 | $73.92 // footnote: (1) Represents outstanding crude oil swap options exercisable by the counterparty until December 2026 and June 2027.`
- 标注：swaption_or_extendable / WTI / 2027-01 至 2027-12 / 4,563,000 桶（总量） / swap_price=73.92 / 状态 open / 期后事项：否
- 不确定原因：[A] Counterparty-exercisable option, not a firm position (protocol: flag such structures). Settlement period follows the bare-year rule applied to the printed production period; the footnote gives only the exercise deadline, so the actual production months covered may be a sub-period of the printed year. Choice of price field for an option row is not fixed by the protocol. The single printed line apparently aggregates options with two different exercise deadlines. [B] Swaption structure not in instrument list; the June 2027 exercise date lies inside the 2027 production period, so settlement months if exercised are unclear.
- 备注：Printed inside the 'Crude oil swaps – WTI' block with a footnote marking it as crude oil swap options exercisable by the counterparty. Entered as swaption_or_extendable; the printed weighted average fixed price is entered in swap_price (the fixed price of the underlying swap). Volume printed in thousands of Bbls. Exercisable until December 2026 and June 2027 per footnote (two exercise dates printed for one line).
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-08 Crescent Energy Co 10-Q 2026-06-30（第 3 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1866175/000186617526000114/crgy-20260630.htm
- 原文位置：Note 4 Derivatives
- 原文：`Crude oil two-way collars – WTI (Bbls): | 2026 | 1,012 | $60.36 | - | $70.16`
- 标注：two_way_collar / WTI / 2026-07 至 2026-12 / 1,012,000 桶（总量） / floor_price=60.36，ceiling_price=70.16 / 状态 open / 期后事项：否
- 不确定原因：[B] Collar price columns have no header labels (only 'Weighted Average Fixed Price' heads the first price column); prices assigned to sub-floor/floor/ceiling by order and magnitude, consistent with the note's collar description.
- 备注：Prices are printed in a single 'Weighted Average Fixed Price' column separated by dashes, without separate floor/ceiling headers; assigned in ascending order per the note text (fixed subfloor < fixed floor < fixed ceiling). Volume printed in thousands of Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-09 Crescent Energy Co 10-Q 2026-06-30（第 4 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1866175/000186617526000114/crgy-20260630.htm
- 原文位置：Note 4 Derivatives
- 原文：`Crude oil three-way collars – WTI (Bbls): | 2026 | 3,036 | $48.00 | - | $60.61 | - | $74.98`
- 标注：three_way_collar / WTI / 2026-07 至 2026-12 / 3,036,000 桶（总量） / sub_floor_price=48.0，floor_price=60.61，ceiling_price=74.98 / 状态 open / 期后事项：否
- 不确定原因：[B] Collar price columns have no header labels (only 'Weighted Average Fixed Price' heads the first price column); prices assigned to sub-floor/floor/ceiling by order and magnitude, consistent with the note's collar description.
- 备注：Prices are printed in a single 'Weighted Average Fixed Price' column separated by dashes, without separate floor/ceiling headers; assigned in ascending order per the note text (fixed subfloor < fixed floor < fixed ceiling). Volume printed in thousands of Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-10 Crescent Energy Co 10-Q 2026-06-30（第 5 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1866175/000186617526000114/crgy-20260630.htm
- 原文位置：Note 4 Derivatives
- 原文：`Crude oil three-way collars – WTI (Bbls): | 2027 | 3,991 | $47.66 | - | $60.91 | - | $75.21`
- 标注：three_way_collar / WTI / 2027-01 至 2027-12 / 3,991,000 桶（总量） / sub_floor_price=47.66，floor_price=60.91，ceiling_price=75.21 / 状态 open / 期后事项：否
- 不确定原因：[B] Collar price columns have no header labels (only 'Weighted Average Fixed Price' heads the first price column); prices assigned to sub-floor/floor/ceiling by order and magnitude, consistent with the note's collar description.
- 备注：Prices are printed in a single 'Weighted Average Fixed Price' column separated by dashes, without separate floor/ceiling headers; assigned in ascending order per the note text (fixed subfloor < fixed floor < fixed ceiling). Volume printed in thousands of Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-11 Crescent Energy Co 10-Q 2026-06-30（第 6 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1866175/000186617526000114/crgy-20260630.htm
- 原文位置：Note 4 Derivatives
- 原文：`Crude oil three-way collars – WTI (Bbls): | 2027 (2) | 460 | $45.00 | - | $60.00 | - | $70.00 // footnote: (2) Represents outstanding crude oil three-way collar options exercisable by the counterparty until June 2027.`
- 标注：swaption_or_extendable / WTI / 2027-01 至 2027-12 / 460,000 桶（总量） / sub_floor_price=45.0，floor_price=60.0，ceiling_price=70.0 / 状态 open / 期后事项：否
- 不确定原因：[A] Counterparty-exercisable option on a three-way collar: not in the instrument list; swaption_or_extendable chosen over 'other' by analogy with the swap options (alternative reading: 'other'). Settlement period follows the bare-year rule on the printed production period although the option is exercisable until June 2027, so the covered months may be a sub-period of 2027. Price-field use for an option row is not fixed by the protocol. [B] Option-on-collar structure not in instrument list; collar price columns unlabelled; June 2027 exercise date lies inside the 2027 production period.
- 备注：Printed inside the 'Crude oil three-way collars – WTI' block with a footnote marking it as crude oil three-way collar options exercisable by the counterparty until June 2027. Entered as swaption_or_extendable (counterparty option to put the company into the structure); the three printed prices are the strikes of the underlying three-way collar, entered as sub_floor/floor/ceiling in ascending order. Volume printed in thousands of Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-12 Crescent Energy Co 10-Q 2026-06-30（第 7 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1866175/000186617526000114/crgy-20260630.htm
- 原文位置：Note 4 Derivatives
- 原文：`Crude oil two-way collars – Brent (Bbls): | 2026 | 92 | $60.00 | - | $82.00`
- 标注：two_way_collar / BRENT / 2026-07 至 2026-12 / 92,000 桶（总量） / floor_price=60.0，ceiling_price=82.0 / 状态 open / 期后事项：否
- 不确定原因：[B] Collar price columns have no header labels (only 'Weighted Average Fixed Price' heads the first price column); prices assigned to sub-floor/floor/ceiling by order and magnitude, consistent with the note's collar description.
- 备注：Prices are printed in a single 'Weighted Average Fixed Price' column separated by dashes, without separate floor/ceiling headers; assigned in ascending order per the note text (fixed subfloor < fixed floor < fixed ceiling). Volume printed in thousands of Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-13 Crescent Energy Co 10-Q 2026-06-30（第 8 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1866175/000186617526000114/crgy-20260630.htm
- 原文位置：Note 4 Derivatives
- 原文：`Crude oil basis swaps (Bbls): | 2026 | 10,856 | $1.34`
- 标注：basis_swap / WTI_HOUSTON / 2026-07 至 2026-12 / 10,856,000 桶（总量） / differential=1.34 / 状态 open / 期后事项：否
- 不确定原因：[A] The filing never names the index pair of the crude oil basis swaps (heading is only 'Crude oil basis swaps (Bbls)'; the note text says only that they fix the differential between the index price at which production is sold and the index used in the swap). WTI_HOUSTON vs WTI entered as the most plausible reading (largest operating area is the Eagle Ford, Gulf Coast pricing; positive differential); it could equally be WTI Midland or a blend of locations. [B] Filing never names the location leg of the crude oil basis swaps; WTI_HOUSTON chosen as most plausible (core Eagle Ford production, positive differential), WTI_MIDLAND also possible.
- 备注：Volume printed in thousands of Bbls. Index pair not stated anywhere in the filing; differential printed positive.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-14 Crescent Energy Co 10-Q 2026-06-30（第 9 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1866175/000186617526000114/crgy-20260630.htm
- 原文位置：Note 4 Derivatives
- 原文：`Crude oil basis swaps (Bbls): | 2027 | 2,459 | $1.75`
- 标注：basis_swap / WTI_HOUSTON / 2027-01 至 2027-12 / 2,459,000 桶（总量） / differential=1.75 / 状态 open / 期后事项：否
- 不确定原因：[A] The filing never names the index pair of the crude oil basis swaps (heading is only 'Crude oil basis swaps (Bbls)'; the note text says only that they fix the differential between the index price at which production is sold and the index used in the swap). WTI_HOUSTON vs WTI entered as the most plausible reading (largest operating area is the Eagle Ford, Gulf Coast pricing; positive differential); it could equally be WTI Midland or a blend of locations. [B] Filing never names the location leg of the crude oil basis swaps; WTI_HOUSTON chosen as most plausible (core Eagle Ford production, positive differential), WTI_MIDLAND also possible.
- 备注：Volume printed in thousands of Bbls. Index pair not stated anywhere in the filing; differential printed positive.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-15 California Resources Corp 10-K 2025-12-31（第 0 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1609253/000160925326000051/crc-20251231.htm
- 原文位置：Note 7 Derivatives
- 原文：`Q12026 | Sold Calls: | Barrels per day | 37,078 | Weighted-average price per barrel | 83.45 // intro: We held the following Brent-based contracts as of December 31, 2025:`
- 标注：sold_call / BRENT / 2026-01 至 2026-03 / 37,078 桶/日 / ceiling_price=83.45 / 状态 open / 期后事项：否
- 备注：Column 'Q12026' of the table; volume from the 'Barrels per day' line and price from the 'Weighted-average price per barrel' line under the heading 'Sold Calls:'.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-16 California Resources Corp 10-K 2025-12-31（第 1 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1609253/000160925326000051/crc-20251231.htm
- 原文位置：Note 7 Derivatives
- 原文：`Q22026 | Sold Calls: | Barrels per day | 36,000 | Weighted-average price per barrel | 83.51 // intro: We held the following Brent-based contracts as of December 31, 2025:`
- 标注：sold_call / BRENT / 2026-04 至 2026-06 / 36,000 桶/日 / ceiling_price=83.51 / 状态 open / 期后事项：否
- 备注：Column 'Q22026' of the table; volume from the 'Barrels per day' line and price from the 'Weighted-average price per barrel' line under the heading 'Sold Calls:'.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-17 California Resources Corp 10-K 2025-12-31（第 3 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1609253/000160925326000051/crc-20251231.htm
- 原文位置：Note 7 Derivatives
- 原文：`Q42026 | Sold Calls: | Barrels per day | 36,000 | Weighted-average price per barrel | 83.51 // intro: We held the following Brent-based contracts as of December 31, 2025:`
- 标注：sold_call / BRENT / 2026-10 至 2026-12 / 36,000 桶/日 / ceiling_price=83.51 / 状态 open / 期后事项：否
- 备注：Column 'Q42026' of the table; volume from the 'Barrels per day' line and price from the 'Weighted-average price per barrel' line under the heading 'Sold Calls:'.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-18 California Resources Corp 10-K 2025-12-31（第 4 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1609253/000160925326000051/crc-20251231.htm
- 原文位置：Note 7 Derivatives
- 原文：`2027 | Sold Calls: | Barrels per day | 2,465 | Weighted-average price per barrel | 71.06 // intro: We held the following Brent-based contracts as of December 31, 2025:`
- 标注：sold_call / BRENT / 2027-01 至 2027-12 / 2,465 桶/日 / ceiling_price=71.06 / 状态 open / 期后事项：否
- 备注：Column '2027' of the table; volume from the 'Barrels per day' line and price from the 'Weighted-average price per barrel' line under the heading 'Sold Calls:'.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-19 California Resources Corp 10-K 2025-12-31（第 6 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1609253/000160925326000051/crc-20251231.htm
- 原文位置：Note 7 Derivatives
- 原文：`Q12026 | Purchased Puts | Barrels per day | 37,078 | Weighted-average price per barrel | 61.08 // intro: We held the following Brent-based contracts as of December 31, 2025:`
- 标注：purchased_put / BRENT / 2026-01 至 2026-03 / 37,078 桶/日 / floor_price=61.08 / 状态 open / 期后事项：否
- 备注：Column 'Q12026' of the table; volume from the 'Barrels per day' line and price from the 'Weighted-average price per barrel' line under the heading 'Purchased Puts'.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-20 California Resources Corp 10-K 2025-12-31（第 8 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1609253/000160925326000051/crc-20251231.htm
- 原文位置：Note 7 Derivatives
- 原文：`Q32026 | Purchased Puts | Barrels per day | 36,000 | Weighted-average price per barrel | 61.11 // intro: We held the following Brent-based contracts as of December 31, 2025:`
- 标注：purchased_put / BRENT / 2026-07 至 2026-09 / 36,000 桶/日 / floor_price=61.11 / 状态 open / 期后事项：否
- 备注：Column 'Q32026' of the table; volume from the 'Barrels per day' line and price from the 'Weighted-average price per barrel' line under the heading 'Purchased Puts'.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-21 California Resources Corp 10-K 2025-12-31（第 11 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1609253/000160925326000051/crc-20251231.htm
- 原文位置：Note 7 Derivatives
- 原文：`2028 | Purchased Puts | Barrels per day | 1,534 | Weighted-average price per barrel | 60.00 // intro: We held the following Brent-based contracts as of December 31, 2025:`
- 标注：purchased_put / BRENT / 2028-01 至 2028-12 / 1,534 桶/日 / floor_price=60.0 / 状态 open / 期后事项：否
- 备注：Column '2028' of the table; volume from the 'Barrels per day' line and price from the 'Weighted-average price per barrel' line under the heading 'Purchased Puts'.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-22 California Resources Corp 10-K 2025-12-31（第 12 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1609253/000160925326000051/crc-20251231.htm
- 原文位置：Note 7 Derivatives
- 原文：`Q12026 | Swaps | Barrels per day | 51,861 | Weighted-average price per barrel | 69.25 // intro: We held the following Brent-based contracts as of December 31, 2025:`
- 标注：swap / BRENT / 2026-01 至 2026-03 / 51,861 桶/日 / swap_price=69.25 / 状态 open / 期后事项：否
- 备注：Column 'Q12026' of the table; volume from the 'Barrels per day' line and price from the 'Weighted-average price per barrel' line under the heading 'Swaps'.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-23 California Resources Corp 10-Q 2026-06-30（第 5 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1609253/000160925326000130/crc-20260630.htm
- 原文位置：Note 6 Derivatives
- 原文：`2028 | Sold Calls | Barrels per day | 17,534 | Weighted-average price per barrel | 81.28 // intro: We held the following Brent-based contracts for our forecasted oil production as of June 30, 2026:`
- 标注：sold_call / BRENT / 2028-01 至 2028-12 / 17,534 桶/日 / ceiling_price=81.28 / 状态 open / 期后事项：否
- 备注：Column '2028' of the table; volume from the 'Barrels per day' line and price from the 'Weighted-average price per barrel' line under the heading 'Sold Calls'.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-24 California Resources Corp 10-Q 2026-06-30（第 11 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1609253/000160925326000130/crc-20260630.htm
- 原文位置：Note 6 Derivatives
- 原文：`2028 | Purchased Puts | Barrels per day | 17,534 | Weighted-average price per barrel | 62.74 // intro: We held the following Brent-based contracts for our forecasted oil production as of June 30, 2026:`
- 标注：purchased_put / BRENT / 2028-01 至 2028-12 / 17,534 桶/日 / floor_price=62.74 / 状态 open / 期后事项：否
- 备注：Column '2028' of the table; volume from the 'Barrels per day' line and price from the 'Weighted-average price per barrel' line under the heading 'Purchased Puts'.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-25 California Resources Corp 10-Q 2026-06-30（第 14 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1609253/000160925326000130/crc-20260630.htm
- 原文位置：Note 6 Derivatives
- 原文：`Q12027 | Swaps | Barrels per day | 80,811 | Weighted-average price per barrel | 66.04 // intro: We held the following Brent-based contracts for our forecasted oil production as of June 30, 2026:`
- 标注：swap / BRENT / 2027-01 至 2027-03 / 80,811 桶/日 / swap_price=66.04 / 状态 open / 期后事项：否
- 备注：Column 'Q12027' of the table; volume from the 'Barrels per day' line and price from the 'Weighted-average price per barrel' line under the heading 'Swaps'.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-26 Crescent Energy Co 10-Q 2026-06-30（第 0 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1866175/000186617526000114/crgy-20260630.htm
- 原文位置：Note 4 Derivatives
- 原文：`Crude oil swaps – WTI (Bbls): | 2026 | 10,552 | $64.64`
- 标注：swap / WTI / 2026-07 至 2026-12 / 10,552,000 桶（总量） / swap_price=64.64 / 状态 open / 期后事项：否
- 备注：Volume printed in thousands of Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### X-27 Crescent Energy Co 10-Q 2026-06-30（第 1 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1866175/000186617526000114/crgy-20260630.htm
- 原文位置：Note 4 Derivatives
- 原文：`Crude oil swaps – WTI (Bbls): | 2027 | 5,490 | $62.40`
- 标注：swap / WTI / 2027-01 至 2027-12 / 5,490,000 桶（总量） / swap_price=62.4 / 状态 open / 期后事项：否
- 备注：Volume printed in thousands of Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

