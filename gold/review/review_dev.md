# 金标准抽查清单（开发集）

共 112 行：不确定 6 行全部列出；其余 106 行按种子 20261113 随机抽 20%（22 行）。另有 2 份申报需要文件级核对。

做法：点开链接，按"原文位置"找到那一行，核对"标注"是否与原文一致，在结论处打勾。字段含义见 docs/data_dictionary.md。

## 一、文件级核对（标注者对整份申报的结论有保留）

### DF-01 EOG RESOURCES INC 10-K 2024-12-31
- 链接：https://www.sec.gov/Archives/edgar/data/821189/000082118925000011/eog-20241231.htm
- 标注结论：没有原油头寸
- 保留原因：No explicit statement that there are no crude oil derivative contracts; inferred from the filing's summary of positions listing only natural gas (and NGL) contracts.
- 依据：The filing has no explicit sentence stating that there are no crude oil derivative contracts; the absence is shown by the position summary, which EOG calls comprehensive and which lists natural gas contracts only. Note 12 Risk Management Activities (viewer line 1485): "Presented below is a comprehensive summary of EOG's financial commodity derivative contracts settled during the year ended December 31, 2024 (closed) and remaining for 2025 and thereafter, as of December 31, 2024. Natural gas volumes are presented in MMBtu per day (MMBtud) and prices are presented in dollars per MMBtu ($/MMBtu)." The only tables under it are "Natural Gas Financial Price Swap Contracts" (NYMEX Henry Hub, lines 1486-1491) and "Natural Gas Basis Swap Contracts" (NYMEX Henry Hub HSC Differential, lines 1492-1498). Corroboration: Note 13 fair value table at December 31, 2024 (lines 1526-1531) lists only "Natural Gas Basis Swaps", "Brent Linked Gas Sales Contract" and "Natural Gas Swaps"; MD&A (line 644): "During 2024, EOG recognized net gains on the mark-to-market of financial commodity and other derivative contracts of $204 million, which included net cash received from settlements of natural gas financial commodity derivative contracts of $214 million."; Outlook (line 743) gives the crude oil price sensitivity without reference to derivatives, while the natural gas sensitivity is stated "Including the impact of EOG's natural gas financial derivative contracts". Searched with gold_view find for: swap, collar, hedg, derivative, put option, call option, basis, roll, floor, ceiling, subsequent, Brent, WTI, Cushing, $/Bbl, Contracts Sold, Contracts Purchased, Settlement Index, Weighted Average, offsetting, swaption, price risk; no crude oil or condensate position table or sentence with volume and price was found anywhere in the filing.
- 标注者备注：Position tables appear in two places: (1) Note 12 Risk Management Activities, as of December 31, 2024 (lines 1485-1498); (2) MD&A, Capital Resources and Liquidity, 'Financial Commodity and Other Derivative Transactions', as of February 21, 2025 (lines 719-734). Both contain natural gas price swaps and natural gas basis swaps only. Item 7A (line 809) only incorporates the MD&A sections by reference and prints no table. The later-dated MD&A table (as of February 21, 2025) was not labelled per protocol; it also has no crude rows. Not labelled: (a) all natural gas swap and basis swap rows (out of scope); (b) the 'Brent Linked Gas Sales Contract' (lines 735, 1514): a 10-year physical natural gas sales agreement commencing 2027 for 180,000 MMBtud with price indexed to Brent, accounted for as a derivative; it is a physical gas sales contract with no price printed, volume in MMBtud, and the commodity sold is natural gas, so it is not a crude position; (c) balance-sheet and fair-value tables (line 1504 caption 'Crude oil, NGLs and natural gas financial derivative contracts' is a generic caption for fair values, not a position). The absence of crude positions is inferred from the 'comprehensive summary' wording rather than from an explicit negative statement.
- 结论：[ ] 同意  [ ] 不同意，说明：

### DF-02 EOG RESOURCES INC 10-Q 2025-06-30
- 链接：https://www.sec.gov/Archives/edgar/data/821189/000082118925000070/eog-20250630.htm
- 标注结论：没有原油头寸
- 保留原因：No explicit statement that there are no crude oil derivative contracts; inferred from the filing's summary of positions listing only natural gas (and NGL) contracts.
- 依据：The filing has no explicit sentence stating that there are no crude oil derivative contracts; the absence is shown by the position summaries, which EOG calls comprehensive and which list natural gas (and, for the acquired Encino contracts, NGL) contracts only. Note 10 Risk Management Activities (viewer line 529): "Presented below is a comprehensive summary of EOG's financial commodity derivative contracts settled during the six-month period ended June 30, 2025 (closed) and outstanding as of June 30, 2025. Natural gas volumes are presented in million British thermal units per day (MMBtud) and prices are presented in dollars per million British Thermal Units ($/MMBtu)." The only tables under it are "Natural Gas Financial Price Swap Contracts" (NYMEX Henry Hub, lines 530-534) and "Natural Gas Basis Swap Contracts" (NYMEX Henry Hub HSC Differential, lines 539-544). Corroboration: MD&A (line 815): "In connection with the acquisition of Encino, EOG assumed (via novation) certain natural gas and NGLs financial derivative contracts from Encino."; the Note 9 fair value table at June 30, 2025 (lines 506-509) lists only "Natural Gas Basis Swaps", "Brent Crude Oil (Brent) Linked Gas Sales Contract" and "Natural Gas Swaps". Searched with gold_view find for: swap, collar, hedg, derivative, put, call, basis, roll, floor, ceiling, subsequent, Brent, WTI, Cushing, Midland, Bbl, Contracts Sold, Contracts Purchased, Settlement Index, offsetting, swaption, price risk; no crude oil or condensate position table or sentence with volume and price was found anywhere in the filing.
- 标注者备注：Position tables appear in three places: (1) Note 10 Risk Management Activities, as of June 30, 2025 (lines 529-544): natural gas price swaps and natural gas basis swaps only; (2) MD&A, Capital Resources and Liquidity, 'Financial Commodity and Other Derivative Transactions', as of July 31, 2025 (lines 800-811): the same two natural gas tables rolled forward one month; (3) MD&A 'Encino Financial Commodity Derivative Contracts', outstanding as of August 1, 2025 (lines 815-845): ethane, butane and propane price swaps (Mont Belvieu indexes, volumes in MBbld, prices in $/Bbl), natural gas price swaps and natural gas collars (NYMEX Henry Hub). Item 3 (line 883) only cross-references Note 10 and the MD&A sections and prints no table. Note 12 Subsequent Event (lines 565-570) describes the Encino acquisition closing on August 1, 2025 and prints no derivative positions. Not labelled: (a) all natural gas rows (out of scope); (b) the Encino ethane/butane/propane swaps: these are NGL contracts, out of scope, even though their volumes are in barrels per day and prices in $/Bbl, which an extractor could mistake for crude; (c) the 'Brent Linked Gas Sales Contract' (line 813): a 10-year physical natural gas sales agreement commencing 2027 with price indexed to Brent, accounted for as a derivative; physical gas sales contract, no price printed, not a crude position; (d) balance-sheet and fair-value tables (line 552 caption 'Crude oil, NGLs and natural gas financial derivative contracts' is a generic fair-value caption, not a position); (e) the later-dated MD&A tables (July 31, 2025 and August 1, 2025) per protocol, and they contain no crude rows in any case. The absence of crude positions is inferred from the 'comprehensive summary' wording rather than from an explicit negative statement.
- 结论：[ ] 同意  [ ] 不同意，说明：

## 二、逐行核对

### D-01 Diamondback Energy, Inc. 10-Q 2025-06-30（第 0 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1539838/000153983825000127/fang-20250630.htm
- 原文位置：Note 13 Derivatives
- 原文：`Jul. - Dec. | 2025 | Roll Swap | 50,000 | WTI Cushing | $1.09 | $— | $—`
- 标注：roll_swap / NYMEX_ROLL / 2025-07 至 2025-12 / 50,000 桶/日 / differential=1.09 / 状态 open / 期后事项：否
- 不确定原因：The Index column prints 'WTI Cushing' for this roll swap, not a roll index; index entered as NYMEX_ROLL because the data dictionary maps roll swaps to NYMEX_ROLL and the schema requires it, but that is not the printed index. The filing does not define the roll swap, so the sign convention of the $1.09 differential is also not stated (entered as printed).
- 备注：First table of Note 13; $1.09 is in the 'Weighted Average Differential' column (checked with cols mode). The filing gives no footnote or text explaining the roll swap terms.
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-02 Diamondback Energy, Inc. 10-Q 2025-06-30（第 11 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1539838/000153983825000127/fang-20250630.htm
- 原文位置：Note 13 Derivatives
- 原文：`Apr. - Jul. | 2026 | Put | 5,000 | Argus WTI Houston | $50.00 | $1.85`
- 标注：purchased_put / WTI_HOUSTON / 2026-04 至 2026-07 / 5,000 桶/日 / floor_price=50.0，deferred_premium=1.85 / 状态 open / 期后事项：否
- 不确定原因：Settlement month is printed as 'Apr. - Jul.' (four months), while every other put row is a calendar quarter; entered as printed (2026-04 to 2026-07) under settlement rule 1, but it may be a misprint for 'Apr. - Jun.'.
- 备注：Second table of Note 13 (columns: Settlement Month | Settlement Year | Type of Contract | Bbls Per Day | Index | Strike Price | Deferred Premium). Printed 'Strike Price' entered as floor_price; 'Deferred Premium' entered as deferred_premium ($/bbl).
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-03 Diamondback Energy, Inc. 10-Q 2025-06-30（第 12 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1539838/000153983825000127/fang-20250630.htm
- 原文位置：Note 13 Derivatives
- 原文：`Apr. - Jul. | 2026 | Put | 5,000 | WTI Cushing | $50.00 | $1.85`
- 标注：purchased_put / WTI / 2026-04 至 2026-07 / 5,000 桶/日 / floor_price=50.0，deferred_premium=1.85 / 状态 open / 期后事项：否
- 不确定原因：Settlement month is printed as 'Apr. - Jul.' (four months), while every other put row is a calendar quarter; entered as printed (2026-04 to 2026-07) under settlement rule 1, but it may be a misprint for 'Apr. - Jun.'.
- 备注：Second table of Note 13 (columns: Settlement Month | Settlement Year | Type of Contract | Bbls Per Day | Index | Strike Price | Deferred Premium). Printed 'Strike Price' entered as floor_price; 'Deferred Premium' entered as deferred_premium ($/bbl).
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-04 Chord Energy Corp 10-K 2024-12-31（第 5 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1486159/000148615925000005/chrd-20241231.htm
- 原文位置：Note 7 Derivative Instruments (table of contracts entered subsequent to December 31, 2024)；Item 7 MD&A, Liquidity and Capital Resources, Commodity derivative contracts (subsequent table)
- 原文：`Crude oil | 2025 | Fixed-price swaps | 2,015,000 | Bbls | 70.45`
- 标注：swap / WTI / 2025-01 至 2025-12 / 2,015,000 桶（总量） / swap_price=70.45 / 状态 open / 期后事项：是
- 不确定原因：Contracts were entered after December 31, 2024 but the table prints only the bare year "2025". Data-dictionary rule 2 (later year = whole year) gives 2025-01..2025-12, which is what is entered; the true settlement months are probably a later part of 2025 (the filing does not say which).
- 备注：Index from the paragraph introducing the table: "The Company’s crude oil contracts settle monthly based on the average NYMEX WTI".
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-05 Chord Energy Corp 10-K 2024-12-31（第 6 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1486159/000148615925000005/chrd-20241231.htm
- 原文位置：Note 7 Derivative Instruments (table of contracts entered subsequent to December 31, 2024)；Item 7 MD&A, Liquidity and Capital Resources, Commodity derivative contracts (subsequent table)
- 原文：`Crude oil | 2025 | Two-way collars | 91,000 | Bbls | 65.00 | 77.35`
- 标注：two_way_collar / WTI / 2025-01 至 2025-12 / 91,000 桶（总量） / floor_price=65.0，ceiling_price=77.35 / 状态 open / 期后事项：是
- 不确定原因：Contracts were entered after December 31, 2024 but the table prints only the bare year "2025". Data-dictionary rule 2 (later year = whole year) gives 2025-01..2025-12, which is what is entered; the true settlement months are probably a later part of 2025 (the filing does not say which). 91,000 Bbls looks like a single quarter.
- 备注：Index from the paragraph introducing the table: "The Company’s crude oil contracts settle monthly based on the average NYMEX WTI".
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-06 DEVON ENERGY CORP/DE 10-Q 2025-06-30（第 5 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1090012/000095017025103695/dvn-20250630.htm
- 原文位置：Note 3 Derivative Financial Instruments (Part I Item 1)
- 原文：`Oil Basis Swaps / Q3-Q4 2025 | NYMEX Roll | 11,484 | 1.04`
- 标注：roll_swap / NYMEX_ROLL / 2025-07 至 2025-12 / 11,484 桶/日 / differential=1.04 / 状态 open / 期后事项：否
- 不确定原因：The filing calls this a basis swap (it sits in the Oil Basis Swaps table); I classified it as roll_swap/NYMEX_ROLL because the Index column prints 'NYMEX Roll'. Instrument could alternatively be read as basis_swap with index NYMEX_ROLL; the filing does not explain the roll structure.
- 备注：Printed as a line of the 'Oil Basis Swaps' table with Index = 'NYMEX Roll' and header 'Weighted Average Differential to WTI ($/Bbl)'. Mapped to roll_swap per the data dictionary ('NYMEX roll' -> roll_swap / NYMEX_ROLL). index_reference 'WTI' copied from the column header.
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-07 CONTINENTAL RESOURCES, INC 10-K 2024-12-31（第 1 行）
- 链接：https://www.sec.gov/Archives/edgar/data/732834/000095017025025741/ck0000732834-20241231.htm
- 原文位置：Item 7 MD&A, Liquidity and Capital Resources - Derivative Instruments (table of contracts entered between January 1, 2025 and February 14, 2025)
- 原文：`January 2025 - December 2025 | Fixed Swaps - WTI | 52,000 | Bbls/day | 70.64`
- 标注：swap / WTI / 2025-01 至 2025-12 / 52,000 桶/日 / swap_price=70.64 / 状态 open / 期后事项：是
- 备注：Introduced by: 'Between January 1, 2025 and February 14, 2025 we entered into additional derivative instruments as summarized below.' Price 70.64 sits under the 'Fixed Swaps' column (cols @13 vs header @12). Printed period starts January 2025 although the contracts were entered on or after January 1, 2025; transcribed as printed. Additional to (not a restatement of) the 24,000 Bbls/day Jan-Feb 2025 swap in Note 6.
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-08 CONTINENTAL RESOURCES, INC 10-K 2024-12-31（第 2 行）
- 链接：https://www.sec.gov/Archives/edgar/data/732834/000095017025025741/ck0000732834-20241231.htm
- 原文位置：Item 7 MD&A, Liquidity and Capital Resources - Derivative Instruments (table of contracts entered between January 1, 2025 and February 14, 2025)
- 原文：`February 2025 - December 2025 | Roll Swaps - NYMEX | 51,700 | Bbls/day | 0.94`
- 标注：roll_swap / NYMEX_ROLL / 2025-02 至 2025-12 / 51,700 桶/日 / differential=0.94 / 状态 open / 期后事项：是
- 备注：Same subsequent-event table as the 52,000 Bbls/day swap. Price 0.94 sits under the 'Roll Swaps' column (cols @9 vs header @8); printed without parentheses, so positive. index_reference left empty (roll swap, not a location basis).
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-09 CONTINENTAL RESOURCES, INC 10-Q 2025-06-30（第 0 行）
- 链接：https://www.sec.gov/Archives/edgar/data/732834/000095017025101245/ck0000732834-20250630.htm
- 原文位置：Note 5. Derivative Instruments (crude oil derivatives table)
- 原文：`July 2025 - December 2025 | Fixed Swaps - WTI | 59,000 | Bbls/day | 70.63`
- 标注：swap / WTI / 2025-07 至 2025-12 / 59,000 桶/日 / swap_price=70.63 / 状态 open / 期后事项：否
- 备注：Price under 'Fixed Swaps' column (cols @13 vs header @12).
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-10 CONTINENTAL RESOURCES, INC 10-Q 2025-06-30（第 3 行）
- 链接：https://www.sec.gov/Archives/edgar/data/732834/000095017025101245/ck0000732834-20250630.htm
- 原文位置：Note 5. Derivative Instruments (crude oil derivatives table)
- 原文：`January 2026 - December 2026 | Fixed Swaps - WTI | 55,000 | Bbls/day | 62.17`
- 标注：swap / WTI / 2026-01 至 2026-12 / 55,000 桶/日 / swap_price=62.17 / 状态 open / 期后事项：否
- 备注：Price under 'Fixed Swaps' column (cols @13 vs header @12).
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-11 CONTINENTAL RESOURCES, INC 10-Q 2025-06-30（第 5 行）
- 链接：https://www.sec.gov/Archives/edgar/data/732834/000095017025101245/ck0000732834-20250630.htm
- 原文位置：Note 5. Derivative Instruments (crude oil derivatives table)
- 原文：`January 2027 - December 2027 | Fixed Swaps - WTI | 19,000 | Bbls/day | 64.52`
- 标注：swap / WTI / 2027-01 至 2027-12 / 19,000 桶/日 / swap_price=64.52 / 状态 open / 期后事项：否
- 备注：Price under 'Fixed Swaps' column (cols @13 vs header @12).
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-12 Diamondback Energy, Inc. 10-K 2024-12-31（第 3 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1539838/000153983825000021/fang-20241231.htm
- 原文位置：Note 13 Derivatives
- 原文：`Jan. - Mar. | 2025 | Put | 52,000 | Brent | $60.00 | $1.48`
- 标注：purchased_put / BRENT / 2025-01 至 2025-03 / 52,000 桶/日 / floor_price=60.0，deferred_premium=1.48 / 状态 open / 期后事项：否
- 备注：Second table of Note 13 (columns: Settlement Month | Settlement Year | Type of Contract | Bbls Per Day | Index | Strike Price | Deferred Premium). Printed 'Strike Price' entered as floor_price; 'Deferred Premium' entered as deferred_premium ($/bbl).
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-13 Diamondback Energy, Inc. 10-K 2024-12-31（第 5 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1539838/000153983825000021/fang-20241231.htm
- 原文位置：Note 13 Derivatives
- 原文：`Jan. - Mar. | 2025 | Put | 142,000 | WTI Cushing | $56.58 | $1.59`
- 标注：purchased_put / WTI / 2025-01 至 2025-03 / 142,000 桶/日 / floor_price=56.58，deferred_premium=1.59 / 状态 open / 期后事项：否
- 备注：Second table of Note 13 (columns: Settlement Month | Settlement Year | Type of Contract | Bbls Per Day | Index | Strike Price | Deferred Premium). Printed 'Strike Price' entered as floor_price; 'Deferred Premium' entered as deferred_premium ($/bbl).
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-14 Diamondback Energy, Inc. 10-K 2024-12-31（第 7 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1539838/000153983825000021/fang-20241231.htm
- 原文位置：Note 13 Derivatives
- 原文：`Apr. - Jun. | 2025 | Put | 81,000 | Argus WTI Houston | $55.12 | $1.59`
- 标注：purchased_put / WTI_HOUSTON / 2025-04 至 2025-06 / 81,000 桶/日 / floor_price=55.12，deferred_premium=1.59 / 状态 open / 期后事项：否
- 备注：Second table of Note 13 (columns: Settlement Month | Settlement Year | Type of Contract | Bbls Per Day | Index | Strike Price | Deferred Premium). Printed 'Strike Price' entered as floor_price; 'Deferred Premium' entered as deferred_premium ($/bbl).
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-15 Diamondback Energy, Inc. 10-K 2024-12-31（第 13 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1539838/000153983825000021/fang-20241231.htm
- 原文位置：Note 13 Derivatives
- 原文：`Oct. - Dec. | 2025 | Put | 30,000 | Argus WTI Houston | $55.00 | $1.64`
- 标注：purchased_put / WTI_HOUSTON / 2025-10 至 2025-12 / 30,000 桶/日 / floor_price=55.0，deferred_premium=1.64 / 状态 open / 期后事项：否
- 备注：Second table of Note 13 (columns: Settlement Month | Settlement Year | Type of Contract | Bbls Per Day | Index | Strike Price | Deferred Premium). Printed 'Strike Price' entered as floor_price; 'Deferred Premium' entered as deferred_premium ($/bbl).
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-16 Chord Energy Corp 10-K 2024-12-31（第 7 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1486159/000148615925000005/chrd-20241231.htm
- 原文位置：Note 7 Derivative Instruments (table of contracts entered subsequent to December 31, 2024)；Item 7 MD&A, Liquidity and Capital Resources, Commodity derivative contracts (subsequent table)
- 原文：`Crude oil | 2026 | Three-way collars | 730,000 | Bbls | 50.00 | 65.00 | 73.93`
- 标注：three_way_collar / WTI / 2026-01 至 2026-12 / 730,000 桶（总量） / sub_floor_price=50.0，floor_price=65.0，ceiling_price=73.93 / 状态 open / 期后事项：是
- 备注：Index from the paragraph introducing the table: "The Company’s crude oil contracts settle monthly based on the average NYMEX WTI".
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-17 Chord Energy Corp 10-K 2024-12-31（第 8 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1486159/000148615925000005/chrd-20241231.htm
- 原文位置：Note 7 Derivative Instruments (table of contracts entered subsequent to December 31, 2024)；Item 7 MD&A, Liquidity and Capital Resources, Commodity derivative contracts (subsequent table)
- 原文：`Crude oil | 2026 | Fixed-price swaps | 180,000 | Bbls | 68.67`
- 标注：swap / WTI / 2026-01 至 2026-12 / 180,000 桶（总量） / swap_price=68.67 / 状态 open / 期后事项：是
- 备注：Index from the paragraph introducing the table: "The Company’s crude oil contracts settle monthly based on the average NYMEX WTI". Printed period is the bare year 2026; whole-year rule applied although the volume suggests part of the year.
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-18 Chord Energy Corp 10-Q 2025-06-30（第 5 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1486159/000148615925000036/chrd-20250630.htm
- 原文位置：Note 6 Derivative Instruments (table as of June 30, 2025)
- 原文：`Crude oil | 2026 | Fixed price swaps | 1,275,000 | Bbls | 66.56`
- 标注：swap / WTI / 2026-01 至 2026-12 / 1,275,000 桶（总量） / swap_price=66.56 / 状态 open / 期后事项：否
- 备注：Index from the paragraph introducing the table: "The Company’s crude oil contracts settle monthly based on the average NYMEX WTI".
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-19 Chord Energy Corp 10-Q 2025-06-30（第 9 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1486159/000148615925000036/chrd-20250630.htm
- 原文位置：Note 6 Derivative Instruments (table of contracts entered subsequent to June 30, 2025)；Item 2 MD&A, Liquidity and Capital Resources, Commodity derivative contracts (subsequent table)
- 原文：`Crude oil | 2026 | Fixed-price swaps | 273,000 | Bbls | 65.75`
- 标注：swap / WTI / 2026-01 至 2026-12 / 273,000 桶（总量） / swap_price=65.75 / 状态 open / 期后事项：是
- 备注：Index from the paragraph introducing the table: "The Company’s crude oil contracts settle monthly based on the average NYMEX WTI". Printed period is the bare year 2026; whole-year rule applied although the volume suggests part of the year.
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-20 Permian Resources Corp 10-K 2024-12-31（第 6 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1658566/000165856625000014/pr-20241231.htm
- 原文位置：Note 8 Derivative Instruments
- 原文：`| July 2026 - September 2026 | 1,610,000 | 17,500 | 69.77 // footnote: (1) These crude oil swap transactions are settled based on the NYMEX WTI index price on each trading day within the specified monthly settlement period versus the contractual swap price for the volumes stipulated.`
- 标注：swap / WTI / 2026-07 至 2026-09 / 17,500 桶/日 / swap_price=69.77 / 状态 open / 期后事项：否
- 备注：Table prints both total and daily volume; Volume (Bbls) printed: 1,610,000. Table header: Period | Volume (Bbls) | Volume (Bbls/d) | Wtd. Avg. Crude Price ($/Bbl)(1)
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-21 Permian Resources Corp 10-K 2024-12-31（第 11 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1658566/000165856625000014/pr-20241231.htm
- 原文位置：Note 8 Derivative Instruments
- 原文：`| October 2025 - December 2025 | 3,956,000 | 43,000 | 1.11 // footnote: (2) These crude oil basis swap transactions are settled based on the difference between the arithmetic average of ARGUS MIDLAND WTI and ARGUS WTI CUSHING indices, during each applicable monthly settlement period.`
- 标注：basis_swap / WTI_MIDLAND / 2025-10 至 2025-12 / 43,000 桶/日 / differential=1.11 / 状态 open / 期后事项：否
- 备注：Table prints both total and daily volume; Volume (Bbls) printed: 3,956,000. Table header: Period | Volume (Bbls) | Volume (Bbls/d) | Wtd. Avg. Differential ($/Bbl)(2)
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-22 Permian Resources Corp 10-K 2024-12-31（第 13 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1658566/000165856625000014/pr-20241231.htm
- 原文位置：Note 8 Derivative Instruments
- 原文：`| April 2026 - June 2026 | 1,592,500 | 17,500 | 1.15 // footnote: (2) These crude oil basis swap transactions are settled based on the difference between the arithmetic average of ARGUS MIDLAND WTI and ARGUS WTI CUSHING indices, during each applicable monthly settlement period.`
- 标注：basis_swap / WTI_MIDLAND / 2026-04 至 2026-06 / 17,500 桶/日 / differential=1.15 / 状态 open / 期后事项：否
- 备注：Table prints both total and daily volume; Volume (Bbls) printed: 1,592,500. Table header: Period | Volume (Bbls) | Volume (Bbls/d) | Wtd. Avg. Differential ($/Bbl)(2)
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-23 Permian Resources Corp 10-K 2024-12-31（第 18 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1658566/000165856625000014/pr-20241231.htm
- 原文位置：Note 8 Derivative Instruments
- 原文：`| July 2025 - September 2025 | 3,956,000 | 43,000 | 0.42 // footnote: (3) These crude oil roll swap transactions are settled based on the difference between the arithmetic average of NYMEX WTI calendar month prices and the physical crude oil delivery month price.`
- 标注：roll_swap / NYMEX_ROLL / 2025-07 至 2025-09 / 43,000 桶/日 / differential=0.42 / 状态 open / 期后事项：否
- 备注：Table prints both total and daily volume; Volume (Bbls) printed: 3,956,000. Table header: Period | Volume (Bbls) | Volume (Bbls/d) | Wtd. Avg. Differential ($/Bbl)(3)
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-24 Permian Resources Corp 10-Q 2025-06-30（第 0 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1658566/000165856625000069/pr-20250630.htm
- 原文位置：Note 7 Derivative Instruments
- 原文：`| Crude oil swaps - NYMEX WTI | July 2025 - September 2025 | 5,244,000 | 57,000 | $72.43`
- 标注：swap / WTI / 2025-07 至 2025-09 / 57,000 桶/日 / swap_price=72.43 / 状态 open / 期后事项：否
- 备注：Table prints both total and daily volume; Volume (Bbls) printed: 5,244,000. Table header: Period | Volume (Bbls) | Volume (Bbls/d) | Wtd. Avg. Crude Price ($/Bbl)
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-25 Permian Resources Corp 10-Q 2025-06-30（第 5 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1658566/000165856625000069/pr-20250630.htm
- 原文位置：Note 7 Derivative Instruments
- 原文：`| October 2026 - December 2026 | 2,714,000 | 29,500 | 67.57`
- 标注：swap / WTI / 2026-10 至 2026-12 / 29,500 桶/日 / swap_price=67.57 / 状态 open / 期后事项：否
- 备注：Table prints both total and daily volume; Volume (Bbls) printed: 2,714,000. Table header: Period | Volume (Bbls) | Volume (Bbls/d) | Wtd. Avg. Crude Price ($/Bbl)
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-26 DEVON ENERGY CORP/DE 10-K 2024-12-31（第 0 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1090012/000095017025022844/dvn-20241231.htm
- 原文位置：Note 3 Derivative Financial Instruments (Item 8)
- 原文：`Price Swaps | Price Collars / Q1-Q4 2025 | 12,468 | 71.86 | 83,025 | 66.77 | 74.87`
- 标注：swap / WTI / 2025-01 至 2025-12 / 12,468 桶/日 / swap_price=71.86 / 状态 open / 期后事项：否
- 备注：Left half of the combined Price Swaps | Price Collars table (cols @3 volume, @7 price).
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-27 DEVON ENERGY CORP/DE 10-Q 2025-06-30（第 1 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1090012/000095017025103695/dvn-20250630.htm
- 原文位置：Note 3 Derivative Financial Instruments (Part I Item 1)
- 原文：`Price Swaps | Price Collars / Q3-Q4 2025 | 9,000 | 71.52 | 105,000 | 66.35 | 75.36`
- 标注：two_way_collar / WTI / 2025-07 至 2025-12 / 105,000 桶/日 / floor_price=66.35，ceiling_price=75.36 / 状态 open / 期后事项：否
- 备注：Right half of the combined table (cols @11 volume, @15 floor, @19 ceiling). Note text describes these as costless price collars.
- 结论：[ ] 一致  [ ] 不一致，说明：

### D-28 DEVON ENERGY CORP/DE 10-Q 2025-06-30（第 4 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1090012/000095017025103695/dvn-20250630.htm
- 原文位置：Note 3 Derivative Financial Instruments (Part I Item 1)
- 原文：`Oil Basis Swaps / Q3-Q4 2025 | Midland Sweet | 63,000 | 1.00`
- 标注：basis_swap / WTI_MIDLAND / 2025-07 至 2025-12 / 63,000 桶/日 / differential=1.0 / 状态 open / 期后事项：否
- 备注：Header: Weighted Average Differential to WTI ($/Bbl); positive as printed.
- 结论：[ ] 一致  [ ] 不一致，说明：

