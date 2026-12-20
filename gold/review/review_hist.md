# 老年报金标准抽查清单（2006–2023 财年的 10-K，开封集 18 份）

三部分：文件级核对 5 份；套保行 64 行（不确定的 46 行全部列出，其余 59 行按种子 20261220 随机抽 30% 即 18 行）；产量 18 条（每份申报一条，全部核对）。

做法：点开链接，在页面里搜"原文"里的数字找到那一行，核对"标注"是否与原文一致，在结论处把 [ ] 改成 [x]。套保字段的含义见 docs/data_dictionary.md，产量的口径见 docs/production_protocol.md。不一致的写明哪个字段、原文是什么。

## 一、文件级核对（标注者对整份申报的结论有保留）

### HF-01 PRIMEENERGY RESOURCES CORP 10-K 2008-12-31
- 链接：https://www.sec.gov/Archives/edgar/data/56868/000119312509072467/d10k.htm
- 标注结论：没有原油头寸
- 保留原因：Both labellers set file_uncertain. They disagreed on whether the aggregate sentence in Note 11 (seven crude collars, 561 Mbbl in total, floor $60.00 to $65.00, ceiling $77.40 to $86.50, no settlement period, no index) is a row: hist-A entered none and set no_crude_positions true; hist-B entered one row with the low ends of the ranges and an inferred 2009 settlement period and set no_crude_positions false. The rules exclude summary sentences 'without prices' and aggregate discussion 'without any per-position volume and price'; this sentence has a volume and price ranges, so the rules do not settle it. I decided for no row because every evaluated price and date of such a row would be inferred, not transcribed. The company did hold crude collars at the period end, so the empty file rests on a reading of scope, not on an absence of hedges.
- 依据：Note 11 Financial Instruments: "At December 31, 2008, the Company had seven cash flow hedges open: seven crude oil collar arrangements." ... "As of December 31, 2008, the oil price collars covers 561 Mbbl of production at a floor price ranging from $60.00 to $65.00, a ceiling price ranging from $77.40 to $86.50." Item 7a: "The Company is a smaller reporting company and no response is required pursuant to this item." Searched swap|collar|floor|ceiling|put|call|hedg|derivativ|NYMEX|WTI and Quantitative|market risk|Mbbl|price risk|subsequent|financial instrument|commodity: no other place prints a crude volume or price.
- 标注者备注：Not a filing without crude hedges: seven crude oil collars were open at the period end. The filing has no position table. Its only disclosure is one sentence in Note 11 giving the combined volume of the seven collars (561 Mbbl), a range of floor prices ($60.00 to $65.00) and a range of ceiling prices ($77.40 to $86.50). It prints no weighted average floor or ceiling, no settlement period and no pricing index (Note 1 says only 'various market indices'). Item 7a is omitted (smaller reporting company). MD&A, the risk factor and the hedging paragraph of Note 1 print no volumes or prices. Interest rate swaps are out of scope. No subsequent-event positions. Adjudication: hist-A entered no row; hist-B entered one row for this sentence (two_way_collar, 561,000 bbl total, the low end of each printed range as floor and ceiling, settlement 2009-01 to 2009-12 inferred from the reclassification sentence 'related to anticipated 2009 production', index WTI assumed), flagged uncertain. I dropped that row. A row is one instrument, one index and one settlement period with weighted average prices as printed (ground rule 3: transcribe, do not compute). This sentence supplies none of the floor, the ceiling, the settlement months or the index as a single printed value: the low ends of the ranges are not weighted averages, and the 2009 period is contradicted in part by the same note, which reports a $356 thousand long-term derivative receivable, so some volume settles after 2009. The nearest rule is the one for filings that discuss crude derivatives only in aggregate without any per-position volume and price, which have no rows. `no_crude_positions` is true only because the file format ties it to an empty `positions` list; it does not mean the company was unhedged.
- 结论：[ ] 同意  [ ] 不同意，说明：

### HF-02 CONOCOPHILLIPS 10-K 2007-12-31
- 链接：https://www.sec.gov/Archives/edgar/data/1163165/000095012908001094/h53977e10vk.htm
- 标注结论：没有原油头寸
- 保留原因：Both labellers set file_uncertain for the same reason: there is no explicit statement that the company holds no crude oil derivative positions; the Commercial organization uses futures, forwards, swaps and options and commodity derivatives are reported in aggregate fair value only, so the absence of rows rests on there being no per-position volume and price anywhere in the filing. File-level disagreement: `table_as_of` only (hist-A entered the period end, hist-B left it empty). The protocol does not say what to enter when there is no position table; I left it empty, as the literal reading of the definition.
- 依据：Item 7A and Note 19 (Financial Instruments and Derivative Contracts) describe commodity derivatives only in general terms and in aggregate. Item 7A / Note 19: "Generally, our policy is to remain exposed to the market prices of commodities; however, executive management may elect to use derivative instruments to hedge the price risk of our crude oil and natural gas production, as well as refinery margins." Item 7A gives only a value-at-risk statement: "The VaR for instruments held for purposes other than trading at December 31, 2007 and 2006, was also immaterial to our net income and cash flows." Note 19 gives only balance-sheet amounts in millions of dollars ("Commodity derivatives | 495 | 959 | 495 | 959"). Searched swap|collar|floor|ceiling|put|call|hedg|derivativ|NYMEX|WTI and subsequent event|commodity swaps: no table or sentence prints a crude oil derivative position with a volume and a price.
- 标注者备注：The company carries commodity derivatives (assets $495 million, liabilities $531 million at year-end 2007) but discloses them only as fair values and through VaR, so the filing has no rows. The commodity swaps assumed with the 2005 Utah / San Juan overriding royalty interests relate to natural gas production and are printed with fair values only. Interest rate and foreign currency swaps are out of scope. Adjudication: both labellers entered no rows and agreed on everything except `table_as_of` (hist-A 2007-12-31, hist-B empty). I left it empty: the field is defined as the date the main position table is stated as of, and this filing has no position table or position sentence. The aggregate fair-value and VaR disclosures from which the no-row conclusion is drawn are all stated at December 31, 2007.
- 结论：[ ] 同意  [ ] 不同意，说明：

### HF-03 XTO ENERGY INC 10-K 2007-12-31
- 链接：https://www.sec.gov/Archives/edgar/data/868809/000119312508038833/d10k.htm
- 标注结论：2 行原油头寸
- 保留原因：The crude oil table and sentence in Note 8 (Commodity Sales Commitments) carry no as-of date. I treated them as the period-end positions because they sit in the notes to the financial statements for December 31, 2007. MD&A (Hedging Activities) prints a table with the same crude oil numbers stated 'as of February 2008', so the note table could equally be a later-dated table.
- 依据：
- 标注者备注：[A] Positions are in Note 8 Commodity Sales Commitments (undated). MD&A 'Hedging Activities' prints a full table of 2008 NYMEX hedging positions 'as of February 2008, excluding basis adjustments' with the same crude oil line (January to December 2008, 30,000 Bbls per day, 74.20); as a later-dated table it is not labelled and not listed in source_locations. Item 7A prints only fair values and a 10% sensitivity. No subsequent-events disclosure of crude positions. Natural gas, natural gas liquids and gas basis swaps are out of scope. [B] Note 8 Commodity Sales Commitments prints the crude swap table (no explicit date; read as of 2007-12-31 since the note reports AOCI as of December 31, 2007) and a sentence on sweet/sour differential swaps. MD&A Hedging Activities prints a 2008 NYMEX hedging table 'as of February 2008' with the same crude line; under the later-dated table ruling it is not labelled and not listed in source_locations. Item 7A prints only fair values and sensitivity. Natural gas, NGL, gas basis and purchase basis swaps are out of scope.
- 结论：[ ] 同意  [ ] 不同意，说明：

### HF-04 CLAYTON WILLIAMS ENERGY INC /DE 10-K 2007-12-31
- 链接：https://www.sec.gov/Archives/edgar/data/880115/000088011508000004/cwei10k123107.htm
- 标注结论：8 行原油头寸
- 保留原因：Both labellers set file_uncertain. (1) Shared doubt: the same position table is printed in Item 7A and in Note 7. Item 7A gives no date other than 'periods subsequent to December 31, 2007'; Note 7 adds 'including derivatives entered into after December 31, 2007'. Both labellers treated the Item 7A table as the period-end table and the Note 7 table as a combined later-dated table, but the numbers are identical, so the Item 7A table probably also contains contracts entered after the period end; that it is a period-end table is an inference. (2) Disagreement: hist-B entered a row (instrument other, status closed) for the Note 7 sentence on fixed-price oil swaps terminated in September 2007 that covered 2008 months; hist-A did not. The rules do not settle whether a position terminated before the period end and disclosed in a sentence outside the position table is a closed row. I dropped it (reasons in labeller_notes).
- 依据：
- 标注者备注：Rows come from the Item 7A table: 3 oil collar lines and 5 oil swap lines. The unlabelled last line of each block is a column total and is skipped. Oil is the right-hand column group of each line (checked in cols mode); the left-hand group is gas. Note 7 Derivatives prints the same table with identical numbers but states that it includes derivatives entered into after December 31, 2007; under the ruling on combined tables it is not labelled and not listed in source_locations. Gas collars and swaps and the two interest rate swaps are out of scope. No subsequent-events note on derivatives. Adjudication: the two labellers agree on all 8 rows. hist-B had a ninth row that hist-A did not: the Note 7 sentence 'In September 2007, the Company also terminated certain fixed-priced oil swaps covering 270,000 barrels at a price of $78.64 from January 2008 through March 2008 and a price of $76.65 from April 2008 through December 2008, resulting in an aggregate loss of approximately $3.3 million, which will be paid to the counterparty monthly during 2008', entered by hist-B as instrument other, status closed, 270,000 bbl total over 2008-01 to 2008-12, with no price field. I dropped it. The swaps were terminated before the period end and are not in the position table, which covers open derivatives only; the protocol's closed status is for rows the position table still prints, and positions closed out during the reporting period are nearer to 'volumes settled during the reporting period', which are not labelled. The sentence also cannot be transcribed as a row: it prints one volume for two settlement periods at two prices, so a swap row would need a volume split or an averaged price that the filing does not print, and instrument other is for structures outside the instrument list, which a fixed-price swap is not. The data dictionary's wording for closed ('settled or monetized but still shown') could be read to cover this sentence, so the point is flagged at file level.
- 结论：[ ] 同意  [ ] 不同意，说明：

### HF-05 TETRA TECHNOLOGIES INC 10-K 2017-12-31
- 链接：https://www.sec.gov/Archives/edgar/data/844965/000084496518000004/tti2017123110k.htm
- 标注结论：没有原油头寸
- 保留原因：[A] The filing never states outright that there are no commodity derivative contracts. The conclusion rests on the derivative disclosures (Item 7A, Note O) listing only warrants and foreign currency forwards and on the statement that commodity price risk exposure is not significant. [B] No explicit statement that the company held no crude oil derivatives; conclusion rests on the derivative note listing only warrants and FX forwards and Item 7A describing commodity exposure as not significant.
- 依据：[A] Item 7A, Commodity Price Risk: "Prior to the disposal of Maritech in March 2018, we were exposed to the commodity price risk associated with Maritech’s oil and natural gas production on its remaining properties. Due to the minimal amount of production, such commodity price risk exposure is not significant." Note O (Market Risks and Derivative and Hedge Contracts), under 'Derivative Contracts', lists only the stock Warrants and 30-day foreign currency forward contracts; Item 7A prints only an interest rate table (no swaps) and the foreign currency forward table. Note O says only in general terms: "Our financial risk management activities may at times involve, among other measures, the use of derivative financial instruments, such as swap and collar agreements, to hedge the impact of market price risk exposures." Searched 'swap|collar|floor|ceiling|put|call|hedg|derivativ|NYMEX|WTI' and 'commodity price|commodity deriv|price risk|fixed price': no crude oil derivative position with a volume and a price anywhere in the filing. [B] Item 7A Commodity Price Risk: "Prior to the disposal of Maritech in March 2018, we were exposed to the commodity price risk associated with Maritech's oil and natural gas production on its remaining properties. Due to the minimal amount of production, such commodity price risk exposure is not significant." Note O Market Risks and Derivative and Hedge Contracts lists only stock warrants and foreign currency forward contracts; no commodity derivative is described anywhere in the filing (searched swap, collar, floor, ceiling, put, hedg, derivativ, NYMEX, WTI, crude, commodity).
- 标注者备注：[A] Oil and gas services company; its Maritech segment had negligible oil and gas production in 2017 and was sold on March 1, 2018. No crude oil derivative positions are printed. [B] Oilfield services company; its Maritech segment had negligible residual oil and gas production and was sold March 1, 2018. Derivative disclosures cover only warrants and foreign currency forwards; the interest-rate table shows no variable-to-fixed swaps.
- 结论：[ ] 同意  [ ] 不同意，说明：

## 二、套保行逐行核对

### H-01 XTO ENERGY INC 10-K 2007-12-31（第 0 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/868809/000119312508038833/d10k.htm
- 原文位置：Note 8 Commodity Sales Commitments, Crude Oil
- 原文：`We have entered into crude oil futures contracts and swap agreements that effectively fix prices for the production and periods shown below. | Production Period | Bbls per Day | Average NYMEX Price per Bbl | 2008 | January to December | 30,000 | 74.20`
- 标注：swap / WTI / 2008-01 至 2008-12 / 30,000 桶/日 / swap_price=74.2 / 状态 open / 期后事项：否
- 不确定原因：Note 8 table has no stated as-of date; treated as period-end. MD&A prints the same line as of February 2008.
- 备注：Printed as futures contracts and swap agreements together that fix the price; entered as swap.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-02 XTO ENERGY INC 10-K 2007-12-31（第 1 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/868809/000119312508038833/d10k.htm
- 原文位置：Note 8 Commodity Sales Commitments, Crude Oil
- 原文：`We have entered crude sweet and sour differential swaps of $4.00 per Bbl for 10,000 Bbls per day of sour crude oil production for January to December 2008.`
- 标注：basis_swap / OTHER / 2008-01 至 2008-12 / 10,000 桶/日 / differential=4.0 / 状态 open / 期后事项：否
- 不确定原因：[A] Sweet/sour quality differential swap is not in the instrument or index mapping tables; entered as basis_swap with index OTHER and no reference leg because the filing names no index. Also, Note 8 has no stated as-of date; treated as period-end. [B] Index enum has no sour crude location; entered OTHER with reference WTI (sweet). Reference leg inferred, not named.
- 备注：Differential printed as a positive $4.00 per Bbl with no sign or direction; economically it is presumably a deduction from the sweet (NYMEX) price for sour crude. The filing does not name either leg's pricing index.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-03 IVANHOE ENERGY INC 10-K 2007-12-31（第 0 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1106935/000094523408000115/o39300e10vk.htm
- 原文位置：Note 13 Financial Instruments, Derivative Instruments；Item 7 MD&A, Unrealized Loss on Derivative Instruments；Item 7A Commodity Price Risk
- 原文：`The Company entered into costless collar derivatives to minimize variability in its cash flow from the sale of up to 14,700 Bbls per month of the Company’s production from its South Midway Property in California and Spraberry Property in West Texas over a two-year period starting November 2006 and a six-month period starting November 2008. The derivatives had a ceiling price of $65.20, and $70.08, per barrel and a floor price of $63.20, and $65.00, per barrel, respectively, using WTI as the index traded on the NYMEX.`
- 标注：two_way_collar / WTI / 2006-11 至 2008-10 / 352,800 桶（总量） / floor_price=63.2，ceiling_price=65.2 / 状态 open / 期后事项：否
- 不确定原因：[A] Volume is printed per month and as a maximum ("up to ... Bbls per month"), which is neither a daily volume nor a total; volume_basis has no monthly option. Entered as a total over the settlement period: 14,700 Bbls per month x 24 months = 352,800. The settlement period is entered as printed (November 2006 to October 2008); the months before January 2008 had already settled at the period end, so only January to October 2008 was still open. [B] Volume printed only as 'up to N Bbls per month', which is neither per_day nor total; entered as a total over the settlement period (monthly maximum x number of months), a computation the protocol does not foresee. 'Up to' means a maximum, not a fixed notional. MD&A and Item 7A describe the same volume as approximately 75%/50% of estimated production. Settlement period read as printed (Nov 2006 to Oct 2008); the months up to Dec 2007 had already settled at the period end, so the remaining open part is Jan to Oct 2008.
- 备注：Printed volume: up to 14,700 Bbls per month. Item 7 and Item 7A print the same collars with the volume as a share of estimated production (approximately 75% for the U.S. properties, approximately 50% for Dagang) instead of barrels; Note 6 repeats the monthly maximum.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-04 IVANHOE ENERGY INC 10-K 2007-12-31（第 1 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1106935/000094523408000115/o39300e10vk.htm
- 原文位置：Note 13 Financial Instruments, Derivative Instruments；Item 7 MD&A, Unrealized Loss on Derivative Instruments；Item 7A Commodity Price Risk
- 原文：`The Company entered into costless collar derivatives to minimize variability in its cash flow from the sale of up to 14,700 Bbls per month of the Company’s production from its South Midway Property in California and Spraberry Property in West Texas over a two-year period starting November 2006 and a six-month period starting November 2008. The derivatives had a ceiling price of $65.20, and $70.08, per barrel and a floor price of $63.20, and $65.00, per barrel, respectively, using WTI as the index traded on the NYMEX.`
- 标注：two_way_collar / WTI / 2008-11 至 2009-04 / 88,200 桶（总量） / floor_price=65.0，ceiling_price=70.08 / 状态 open / 期后事项：否
- 不确定原因：[A] Volume is printed per month and as a maximum ("up to ... Bbls per month"), which is neither a daily volume nor a total; volume_basis has no monthly option. Entered as a total over the settlement period: 14,700 Bbls per month x 6 months = 88,200. The sentence gives one monthly volume for both periods; that it also applies to the six-month period is a reading of the sentence, not an explicit statement. [B] Volume printed only as 'up to N Bbls per month', which is neither per_day nor total; entered as a total over the settlement period (monthly maximum x number of months), a computation the protocol does not foresee. 'Up to' means a maximum, not a fixed notional. MD&A and Item 7A describe the same volume as approximately 75%/50% of estimated production. The 14,700 Bbls per month is stated once for both US collars; read as applying to each in turn.
- 备注：Printed volume: up to 14,700 Bbls per month. Item 7 and Item 7A print the same collars with the volume as a share of estimated production (approximately 75% for the U.S. properties, approximately 50% for Dagang) instead of barrels; Note 6 repeats the monthly maximum.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-05 IVANHOE ENERGY INC 10-K 2007-12-31（第 2 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1106935/000094523408000115/o39300e10vk.htm
- 原文位置：Note 13 Financial Instruments, Derivative Instruments；Item 7 MD&A, Unrealized Loss on Derivative Instruments；Item 7A Commodity Price Risk
- 原文：`The Company also entered into a costless collar derivative to minimize variability in its cash flow from the sale of up to 18,000 Bbls per month of the Company’s production from its Dagang field in China over a three-year period starting September 2007. This derivative had a ceiling price of $84.50 per barrel and a floor price of $55.00 per barrel using the WTI as the index traded on the NYMEX.`
- 标注：two_way_collar / WTI / 2007-09 至 2010-08 / 648,000 桶（总量） / floor_price=55.0，ceiling_price=84.5 / 状态 open / 期后事项：否
- 不确定原因：[A] Volume is printed per month and as a maximum ("up to ... Bbls per month"), which is neither a daily volume nor a total; volume_basis has no monthly option. Entered as a total over the settlement period: 18,000 Bbls per month x 36 months = 648,000. The settlement period is entered as printed (September 2007 to August 2010); September to December 2007 had already settled at the period end. [B] Volume printed only as 'up to N Bbls per month', which is neither per_day nor total; entered as a total over the settlement period (monthly maximum x number of months), a computation the protocol does not foresee. 'Up to' means a maximum, not a fixed notional. MD&A and Item 7A describe the same volume as approximately 75%/50% of estimated production. Settlement period read as printed (Sep 2007 to Aug 2010); Sep to Dec 2007 had already settled at the period end.
- 备注：Printed volume: up to 18,000 Bbls per month. Item 7 and Item 7A print the same collars with the volume as a share of estimated production (approximately 75% for the U.S. properties, approximately 50% for Dagang) instead of barrels; Note 6 repeats the monthly maximum.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-06 CLAYTON WILLIAMS ENERGY INC /DE 10-K 2007-12-31（第 0 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/880115/000088011508000004/cwei10k123107.htm
- 原文位置：Item 7A Quantitative and Qualitative Disclosures About Market Risk
- 原文：`Collars: | Gas | Oil | MMBtu (a) | Floor | Ceiling | Bbls | Floor | Ceiling | 1st Quarter 2008 | 434,000 | 4.00 | 5.15 | 132,000 | 23.00 | 25.07`
- 标注：two_way_collar / WTI / 2008-01 至 2008-03 / 132,000 桶（总量） / floor_price=23.0，ceiling_price=25.07 / 状态 open / 期后事项：否
- 不确定原因：The two labellers agree on every field of this row. Flag carried over from hist-A (hist-B did not flag the row but raised the same doubt at file level): Table date in doubt. Item 7A introduces this table as net positions in open commodity derivatives 'applicable to periods subsequent to December 31, 2007' with no other date. Note 7 prints the identical table and adds 'including derivatives entered into after December 31, 2007', so the rows may include contracts entered after the period end (table as of later date, date not stated). The filing does not separate them.
- 备注：Oil columns are the right-hand group of the line (Bbls, then prices); the left-hand group is gas. Index from the sentence above the table: 'The settlement prices of commodity derivatives are based on NYMEX futures prices.' Text calls the structure costless collars.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-07 CLAYTON WILLIAMS ENERGY INC /DE 10-K 2007-12-31（第 1 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/880115/000088011508000004/cwei10k123107.htm
- 原文位置：Item 7A Quantitative and Qualitative Disclosures About Market Risk
- 原文：`Collars: | Gas | Oil | MMBtu (a) | Floor | Ceiling | Bbls | Floor | Ceiling | 2nd Quarter 2008 | 426,000 | 4.00 | 5.15 | 132,000 | 23.00 | 25.07`
- 标注：two_way_collar / WTI / 2008-04 至 2008-06 / 132,000 桶（总量） / floor_price=23.0，ceiling_price=25.07 / 状态 open / 期后事项：否
- 不确定原因：The two labellers agree on every field of this row. Flag carried over from hist-A (hist-B did not flag the row but raised the same doubt at file level): Table date in doubt. Item 7A introduces this table as net positions in open commodity derivatives 'applicable to periods subsequent to December 31, 2007' with no other date. Note 7 prints the identical table and adds 'including derivatives entered into after December 31, 2007', so the rows may include contracts entered after the period end (table as of later date, date not stated). The filing does not separate them.
- 备注：Oil columns are the right-hand group of the line (Bbls, then prices); the left-hand group is gas. Index from the sentence above the table: 'The settlement prices of commodity derivatives are based on NYMEX futures prices.' Text calls the structure costless collars.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-08 CLAYTON WILLIAMS ENERGY INC /DE 10-K 2007-12-31（第 2 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/880115/000088011508000004/cwei10k123107.htm
- 原文位置：Item 7A Quantitative and Qualitative Disclosures About Market Risk
- 原文：`Collars: | Gas | Oil | MMBtu (a) | Floor | Ceiling | Bbls | Floor | Ceiling | 3rd Quarter 2008 | 419,000 | 4.00 | 5.15 | 128,000 | 23.00 | 25.07`
- 标注：two_way_collar / WTI / 2008-07 至 2008-09 / 128,000 桶（总量） / floor_price=23.0，ceiling_price=25.07 / 状态 open / 期后事项：否
- 不确定原因：The two labellers agree on every field of this row. Flag carried over from hist-A (hist-B did not flag the row but raised the same doubt at file level): Table date in doubt. Item 7A introduces this table as net positions in open commodity derivatives 'applicable to periods subsequent to December 31, 2007' with no other date. Note 7 prints the identical table and adds 'including derivatives entered into after December 31, 2007', so the rows may include contracts entered after the period end (table as of later date, date not stated). The filing does not separate them.
- 备注：Oil columns are the right-hand group of the line (Bbls, then prices); the left-hand group is gas. Index from the sentence above the table: 'The settlement prices of commodity derivatives are based on NYMEX futures prices.' Text calls the structure costless collars.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-09 CLAYTON WILLIAMS ENERGY INC /DE 10-K 2007-12-31（第 3 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/880115/000088011508000004/cwei10k123107.htm
- 原文位置：Item 7A Quantitative and Qualitative Disclosures About Market Risk
- 原文：`Swaps: | Gas | Oil | MMBtu (a) | Price | Bbls | Price | 1st Quarter 2008 | 1,800,000 | 8.26 | 380,000 | 91.85`
- 标注：swap / WTI / 2008-01 至 2008-03 / 380,000 桶（总量） / swap_price=91.85 / 状态 open / 期后事项：否
- 不确定原因：The two labellers agree on every field of this row. Flag carried over from hist-A (hist-B did not flag the row but raised the same doubt at file level): Table date in doubt. Item 7A introduces this table as net positions in open commodity derivatives 'applicable to periods subsequent to December 31, 2007' with no other date. Note 7 prints the identical table and adds 'including derivatives entered into after December 31, 2007', so the rows may include contracts entered after the period end (table as of later date, date not stated). The filing does not separate them.
- 备注：Oil columns are the right-hand pair of the line (Bbls, Price); the left-hand pair is gas. Index from the sentence above the table: 'The settlement prices of commodity derivatives are based on NYMEX futures prices.'
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-10 CLAYTON WILLIAMS ENERGY INC /DE 10-K 2007-12-31（第 4 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/880115/000088011508000004/cwei10k123107.htm
- 原文位置：Item 7A Quantitative and Qualitative Disclosures About Market Risk
- 原文：`Swaps: | Gas | Oil | MMBtu (a) | Price | Bbls | Price | 2nd Quarter 2008 | 4,650,000 | 9.20 | 330,000 | 79.84`
- 标注：swap / WTI / 2008-04 至 2008-06 / 330,000 桶（总量） / swap_price=79.84 / 状态 open / 期后事项：否
- 不确定原因：The two labellers agree on every field of this row. Flag carried over from hist-A (hist-B did not flag the row but raised the same doubt at file level): Table date in doubt. Item 7A introduces this table as net positions in open commodity derivatives 'applicable to periods subsequent to December 31, 2007' with no other date. Note 7 prints the identical table and adds 'including derivatives entered into after December 31, 2007', so the rows may include contracts entered after the period end (table as of later date, date not stated). The filing does not separate them.
- 备注：Oil columns are the right-hand pair of the line (Bbls, Price); the left-hand pair is gas. Index from the sentence above the table: 'The settlement prices of commodity derivatives are based on NYMEX futures prices.'
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-11 CLAYTON WILLIAMS ENERGY INC /DE 10-K 2007-12-31（第 5 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/880115/000088011508000004/cwei10k123107.htm
- 原文位置：Item 7A Quantitative and Qualitative Disclosures About Market Risk
- 原文：`Swaps: | Gas | Oil | MMBtu (a) | Price | Bbls | Price | 3rd Quarter 2008 | 4,200,000 | 9.15 | 310,000 | 78.96`
- 标注：swap / WTI / 2008-07 至 2008-09 / 310,000 桶（总量） / swap_price=78.96 / 状态 open / 期后事项：否
- 不确定原因：The two labellers agree on every field of this row. Flag carried over from hist-A (hist-B did not flag the row but raised the same doubt at file level): Table date in doubt. Item 7A introduces this table as net positions in open commodity derivatives 'applicable to periods subsequent to December 31, 2007' with no other date. Note 7 prints the identical table and adds 'including derivatives entered into after December 31, 2007', so the rows may include contracts entered after the period end (table as of later date, date not stated). The filing does not separate them.
- 备注：Oil columns are the right-hand pair of the line (Bbls, Price); the left-hand pair is gas. Index from the sentence above the table: 'The settlement prices of commodity derivatives are based on NYMEX futures prices.'
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-12 CLAYTON WILLIAMS ENERGY INC /DE 10-K 2007-12-31（第 6 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/880115/000088011508000004/cwei10k123107.htm
- 原文位置：Item 7A Quantitative and Qualitative Disclosures About Market Risk
- 原文：`Swaps: | Gas | Oil | MMBtu (a) | Price | Bbls | Price | 4th Quarter 2008 | 4,200,000 | 9.15 | 400,000 | 82.21`
- 标注：swap / WTI / 2008-10 至 2008-12 / 400,000 桶（总量） / swap_price=82.21 / 状态 open / 期后事项：否
- 不确定原因：The two labellers agree on every field of this row. Flag carried over from hist-A (hist-B did not flag the row but raised the same doubt at file level): Table date in doubt. Item 7A introduces this table as net positions in open commodity derivatives 'applicable to periods subsequent to December 31, 2007' with no other date. Note 7 prints the identical table and adds 'including derivatives entered into after December 31, 2007', so the rows may include contracts entered after the period end (table as of later date, date not stated). The filing does not separate them.
- 备注：Oil columns are the right-hand pair of the line (Bbls, Price); the left-hand pair is gas. Index from the sentence above the table: 'The settlement prices of commodity derivatives are based on NYMEX futures prices.'
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-13 CLAYTON WILLIAMS ENERGY INC /DE 10-K 2007-12-31（第 7 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/880115/000088011508000004/cwei10k123107.htm
- 原文位置：Item 7A Quantitative and Qualitative Disclosures About Market Risk
- 原文：`Swaps: | Gas | Oil | MMBtu (a) | Price | Bbls | Price | 2009 | 3,600,000 | 9.33 | 1,440,000 | 85.30`
- 标注：swap / WTI / 2009-01 至 2009-12 / 1,440,000 桶（总量） / swap_price=85.3 / 状态 open / 期后事项：否
- 不确定原因：The two labellers agree on every field of this row. Flag carried over from hist-A (hist-B did not flag the row but raised the same doubt at file level): Table date in doubt. Item 7A introduces this table as net positions in open commodity derivatives 'applicable to periods subsequent to December 31, 2007' with no other date. Note 7 prints the identical table and adds 'including derivatives entered into after December 31, 2007', so the rows may include contracts entered after the period end (table as of later date, date not stated). The filing does not separate them.
- 备注：Oil columns are the right-hand pair of the line (Bbls, Price); the left-hand pair is gas. Index from the sentence above the table: 'The settlement prices of commodity derivatives are based on NYMEX futures prices.'
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-14 QEP RESOURCES, INC. 10-K 2009-12-31（第 0 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1108827/000110882710000002/qmr10k4q2009.htm
- 原文位置：Note 6 Derivative Contracts
- 原文：`Questar E&P Production | Oil (Mbbl) Fixed-price Swaps | 2010 | 12 months | 913 | 60.66 // footnote: (a) The fixed-price swap and collar prices are reduced by gathering costs and adjusted for product quality to determine the net-to-the-well price.`
- 标注：swap / WTI / 2010-01 至 2010-12 / 913,000 桶（总量） / swap_price=60.66 / 状态 open / 期后事项：否
- 不确定原因：[A] The filing never names the pricing index of the oil contracts; WTI entered as the most plausible. The printed price is an estimated 'net to the well' price (contract price reduced by gathering costs and adjusted for product quality, footnote (a)), not the contract price on the index; entered as printed. [B] Index not named: the table gives prices 'net to the well', reduced by gathering costs and adjusted for quality, for production delivered into regional sales points; WTI entered as most plausible underlying.
- 备注：Quantity printed in Mbbl (913). Column head: Year | Time Periods | Quantity | Average hedge price per Mcf or Bbl, net to the well(a) (estimated)
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-15 QEP RESOURCES, INC. 10-K 2009-12-31（第 1 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1108827/000110882710000002/qmr10k4q2009.htm
- 原文位置：Note 6 Derivative Contracts
- 原文：`Questar E&P Production | Oil (Mbbl) Collars | Floor- Ceiling | 2010 | 12 months | 730 | $47.60 - $96.10 // footnote: (a) The fixed-price swap and collar prices are reduced by gathering costs and adjusted for product quality to determine the net-to-the-well price.`
- 标注：two_way_collar / WTI / 2010-01 至 2010-12 / 730,000 桶（总量） / floor_price=47.6，ceiling_price=96.1 / 状态 open / 期后事项：否
- 不确定原因：[A] The filing never names the pricing index of the oil contracts; WTI entered as the most plausible. The printed price is an estimated 'net to the well' price (contract price reduced by gathering costs and adjusted for product quality, footnote (a)), not the contract price on the index; entered as printed. [B] Index not named: the table gives prices 'net to the well', reduced by gathering costs and adjusted for quality, for production delivered into regional sales points; WTI entered as most plausible underlying.
- 备注：Quantity printed in Mbbl (730). The note text calls these costless collars.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-16 QEP RESOURCES, INC. 10-K 2009-12-31（第 2 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1108827/000110882710000002/qmr10k4q2009.htm
- 原文位置：Note 6 Derivative Contracts
- 原文：`Questar E&P Production | Oil (Mbbl) Collars | Floor- Ceiling | 2011 | 12 months | 1,095 | 51.73 - 102.10 // footnote: (a) The fixed-price swap and collar prices are reduced by gathering costs and adjusted for product quality to determine the net-to-the-well price.`
- 标注：two_way_collar / WTI / 2011-01 至 2011-12 / 1,095,000 桶（总量） / floor_price=51.73，ceiling_price=102.1 / 状态 open / 期后事项：否
- 不确定原因：[A] The filing never names the pricing index of the oil contracts; WTI entered as the most plausible. The printed price is an estimated 'net to the well' price (contract price reduced by gathering costs and adjusted for product quality, footnote (a)), not the contract price on the index; entered as printed. [B] Index not named: the table gives prices 'net to the well', reduced by gathering costs and adjusted for quality, for production delivered into regional sales points; WTI entered as most plausible underlying.
- 备注：Quantity printed in Mbbl (1,095). The note text calls these costless collars.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-17 SILVERBOW RESOURCES, INC. 10-K 2013-12-31（第 1 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/351817/000035181714000009/a2013-10k.htm
- 原文位置：Note 1 Summary of Significant Accounting Policies, Price-Risk Management Activities
- 原文：`Oil Derivatives(NYMEX WTI Settlements) | 2014 Contracts | Calls | 87,000 | 116.60`
- 标注：other / WTI / 2014-01 至 2014-12 / 87,000 桶（总量） /  / 状态 open / 期后事项：否
- 不确定原因：[A] A purchased (bought) call is not in the instrument list; entered as 'other' with the strike 116.60 in notes. It may be the upper leg of the collar printed on the next line with the same volume, but the filing does not say so. [B] Purchased call is not in the instrument list (only sold_call); entered as other with the strike in notes.
- 备注：Purchased call. Strike 116.60 printed in the column 'Purchased Call Price'. No price field entered because ceiling_price is defined as a sold call strike. Same volume as the Collars line of the same table.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-18 CRIMSON EXPLORATION INC. 10-K 2012-12-31（第 0 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/813779/000081377913000005/form10k.htm
- 原文位置：Note 6 Derivative Instruments
- 原文：`Crude Oil | Jan 2013-Dec 2013 | Swap | 14,000 Bbls | $101.25 (1) | 1,346,343 // footnote: (1) | Commodity derivative based on West Texas Intermediate crude oil prices`
- 标注：swap / WTI / 2013-01 至 2013-12 / 168,000 桶（总量） / swap_price=101.25 / 状态 open / 期后事项：否
- 不确定原因：[A] The table prints the volume per month (column head "Volume/Month"), which is neither of the two allowed bases. Entered as total barrels over the settlement period = printed monthly volume x number of months, basis total; this is a computed figure, not a transcription. The 2013 and 2014 sums agree with the MD&A sentence (297 MBbl Brent and 168 MBbl WTI for 2013, 90 MBbl for 2014). [B] Volume printed per month; schema has only per_day and total, so the monthly figure was multiplied by the number of months in the settlement period to enter a total.
- 备注：Printed volume is 14,000 Bbls per month (column head Volume/Month); 12 months; total entered 168,000 Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-19 CRIMSON EXPLORATION INC. 10-K 2012-12-31（第 1 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/813779/000081377913000005/form10k.htm
- 原文位置：Note 6 Derivative Instruments
- 原文：`Crude Oil | Jan 2013-Dec 2013 | Swap | 9,000 Bbls | $109.13 (2) | 232,424 // footnote: (2) | Commodity derivative based on Brent crude oil prices`
- 标注：swap / BRENT / 2013-01 至 2013-12 / 108,000 桶（总量） / swap_price=109.13 / 状态 open / 期后事项：否
- 不确定原因：[A] The table prints the volume per month (column head "Volume/Month"), which is neither of the two allowed bases. Entered as total barrels over the settlement period = printed monthly volume x number of months, basis total; this is a computed figure, not a transcription. The 2013 and 2014 sums agree with the MD&A sentence (297 MBbl Brent and 168 MBbl WTI for 2013, 90 MBbl for 2014). [B] Volume printed per month; schema has only per_day and total, so the monthly figure was multiplied by the number of months in the settlement period to enter a total.
- 备注：Printed volume is 9,000 Bbls per month (column head Volume/Month); 12 months; total entered 108,000 Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-20 CRIMSON EXPLORATION INC. 10-K 2012-12-31（第 2 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/813779/000081377913000005/form10k.htm
- 原文位置：Note 6 Derivative Instruments
- 原文：`Crude Oil | Jan 2013-Jun 2013 | Swap | 6,000 Bbls | $108.35 (2) | (9,626) // footnote: (2) | Commodity derivative based on Brent crude oil prices`
- 标注：swap / BRENT / 2013-01 至 2013-06 / 36,000 桶（总量） / swap_price=108.35 / 状态 open / 期后事项：否
- 不确定原因：[A] The table prints the volume per month (column head "Volume/Month"), which is neither of the two allowed bases. Entered as total barrels over the settlement period = printed monthly volume x number of months, basis total; this is a computed figure, not a transcription. The 2013 and 2014 sums agree with the MD&A sentence (297 MBbl Brent and 168 MBbl WTI for 2013, 90 MBbl for 2014). [B] Volume printed per month; schema has only per_day and total, so the monthly figure was multiplied by the number of months in the settlement period to enter a total.
- 备注：Printed volume is 6,000 Bbls per month (column head Volume/Month); 6 months; total entered 36,000 Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-21 CRIMSON EXPLORATION INC. 10-K 2012-12-31（第 3 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/813779/000081377913000005/form10k.htm
- 原文位置：Note 6 Derivative Instruments
- 原文：`Crude Oil | Jan 2013-Dec 2013 | Swap | 6,000 Bbls | $107.10 (2) | 9,047 // footnote: (2) | Commodity derivative based on Brent crude oil prices`
- 标注：swap / BRENT / 2013-01 至 2013-12 / 72,000 桶（总量） / swap_price=107.1 / 状态 open / 期后事项：否
- 不确定原因：[A] The table prints the volume per month (column head "Volume/Month"), which is neither of the two allowed bases. Entered as total barrels over the settlement period = printed monthly volume x number of months, basis total; this is a computed figure, not a transcription. The 2013 and 2014 sums agree with the MD&A sentence (297 MBbl Brent and 168 MBbl WTI for 2013, 90 MBbl for 2014). [B] Volume printed per month; schema has only per_day and total, so the monthly figure was multiplied by the number of months in the settlement period to enter a total.
- 备注：Printed volume is 6,000 Bbls per month (column head Volume/Month); 12 months; total entered 72,000 Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-22 CRIMSON EXPLORATION INC. 10-K 2012-12-31（第 4 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/813779/000081377913000005/form10k.htm
- 原文位置：Note 6 Derivative Instruments
- 原文：`Crude Oil | Jan 2013-Mar 2013 | Swap | 11,000 Bbls | $106.90 (2) | (87,050) // footnote: (2) | Commodity derivative based on Brent crude oil prices`
- 标注：swap / BRENT / 2013-01 至 2013-03 / 33,000 桶（总量） / swap_price=106.9 / 状态 open / 期后事项：否
- 不确定原因：[A] The table prints the volume per month (column head "Volume/Month"), which is neither of the two allowed bases. Entered as total barrels over the settlement period = printed monthly volume x number of months, basis total; this is a computed figure, not a transcription. The 2013 and 2014 sums agree with the MD&A sentence (297 MBbl Brent and 168 MBbl WTI for 2013, 90 MBbl for 2014). [B] Volume printed per month; schema has only per_day and total, so the monthly figure was multiplied by the number of months in the settlement period to enter a total.
- 备注：Printed volume is 11,000 Bbls per month (column head Volume/Month); 3 months; total entered 33,000 Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-23 CRIMSON EXPLORATION INC. 10-K 2012-12-31（第 5 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/813779/000081377913000005/form10k.htm
- 原文位置：Note 6 Derivative Instruments
- 原文：`Crude Oil | Apr 2013-Jun 2013 | Swap | 7,000 Bbls | $104.80 (2) | (60,153) // footnote: (2) | Commodity derivative based on Brent crude oil prices`
- 标注：swap / BRENT / 2013-04 至 2013-06 / 21,000 桶（总量） / swap_price=104.8 / 状态 open / 期后事项：否
- 不确定原因：[A] The table prints the volume per month (column head "Volume/Month"), which is neither of the two allowed bases. Entered as total barrels over the settlement period = printed monthly volume x number of months, basis total; this is a computed figure, not a transcription. The 2013 and 2014 sums agree with the MD&A sentence (297 MBbl Brent and 168 MBbl WTI for 2013, 90 MBbl for 2014). [B] Volume printed per month; schema has only per_day and total, so the monthly figure was multiplied by the number of months in the settlement period to enter a total.
- 备注：Printed volume is 7,000 Bbls per month (column head Volume/Month); 3 months; total entered 21,000 Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-24 CRIMSON EXPLORATION INC. 10-K 2012-12-31（第 6 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/813779/000081377913000005/form10k.htm
- 原文位置：Note 6 Derivative Instruments
- 原文：`Crude Oil | Jul 2013-Sep 2013 | Swap | 6,000 Bbls | $103.47 (2) | (45,781) // footnote: (2) | Commodity derivative based on Brent crude oil prices`
- 标注：swap / BRENT / 2013-07 至 2013-09 / 18,000 桶（总量） / swap_price=103.47 / 状态 open / 期后事项：否
- 不确定原因：[A] The table prints the volume per month (column head "Volume/Month"), which is neither of the two allowed bases. Entered as total barrels over the settlement period = printed monthly volume x number of months, basis total; this is a computed figure, not a transcription. The 2013 and 2014 sums agree with the MD&A sentence (297 MBbl Brent and 168 MBbl WTI for 2013, 90 MBbl for 2014). [B] Volume printed per month; schema has only per_day and total, so the monthly figure was multiplied by the number of months in the settlement period to enter a total.
- 备注：Printed volume is 6,000 Bbls per month (column head Volume/Month); 3 months; total entered 18,000 Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-25 CRIMSON EXPLORATION INC. 10-K 2012-12-31（第 7 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/813779/000081377913000005/form10k.htm
- 原文位置：Note 6 Derivative Instruments
- 原文：`Crude Oil | Oct 2013-Dec 2013 | Swap | 3,000 Bbls | $102.30 (2) | (21,320) // footnote: (2) | Commodity derivative based on Brent crude oil prices`
- 标注：swap / BRENT / 2013-10 至 2013-12 / 9,000 桶（总量） / swap_price=102.3 / 状态 open / 期后事项：否
- 不确定原因：[A] The table prints the volume per month (column head "Volume/Month"), which is neither of the two allowed bases. Entered as total barrels over the settlement period = printed monthly volume x number of months, basis total; this is a computed figure, not a transcription. The 2013 and 2014 sums agree with the MD&A sentence (297 MBbl Brent and 168 MBbl WTI for 2013, 90 MBbl for 2014). [B] Volume printed per month; schema has only per_day and total, so the monthly figure was multiplied by the number of months in the settlement period to enter a total.
- 备注：Printed volume is 3,000 Bbls per month (column head Volume/Month); 3 months; total entered 9,000 Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-26 CRIMSON EXPLORATION INC. 10-K 2012-12-31（第 8 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/813779/000081377913000005/form10k.htm
- 原文位置：Note 6 Derivative Instruments
- 原文：`Crude Oil | Jan 2014-Dec 2014 | Swap | 7,500 Bbls | $102.10 (2) | 9,304 // footnote: (2) | Commodity derivative based on Brent crude oil prices`
- 标注：swap / BRENT / 2014-01 至 2014-12 / 90,000 桶（总量） / swap_price=102.1 / 状态 open / 期后事项：否
- 不确定原因：[A] The table prints the volume per month (column head "Volume/Month"), which is neither of the two allowed bases. Entered as total barrels over the settlement period = printed monthly volume x number of months, basis total; this is a computed figure, not a transcription. The 2013 and 2014 sums agree with the MD&A sentence (297 MBbl Brent and 168 MBbl WTI for 2013, 90 MBbl for 2014). [B] Volume printed per month; schema has only per_day and total, so the monthly figure was multiplied by the number of months in the settlement period to enter a total.
- 备注：Printed volume is 7,500 Bbls per month (column head Volume/Month); 12 months; total entered 90,000 Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-27 CRIMSON EXPLORATION INC. 10-K 2012-12-31（第 9 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/813779/000081377913000005/form10k.htm
- 原文位置：Note 6 Derivative Instruments
- 原文：`We also entered into the following commodity swaps with a counterparty in our bank group on February 8, 2013: | Crude Oil | Jan 2014 – Jun 2014 | Swap | 2,000 Bbls | $108.07 (1) // footnote: (1) | Commodity derivative based on Brent crude oil prices`
- 标注：swap / BRENT / 2014-01 至 2014-06 / 12,000 桶（总量） / swap_price=108.07 / 状态 open / 期后事项：是
- 不确定原因：[A] The table prints the volume per month (column head "Volume/Month"), which is neither of the two allowed bases. Entered as total barrels over the settlement period = printed monthly volume x number of months, basis total; this is a computed figure, not a transcription. The 2013 and 2014 sums agree with the MD&A sentence (297 MBbl Brent and 168 MBbl WTI for 2013, 90 MBbl for 2014). [B] Volume printed per month; schema has only per_day and total, so the monthly figure was multiplied by the number of months in the settlement period to enter a total.
- 备注：Entered into on February 8, 2013. Printed volume is 2,000 Bbls per month (column head Volume/Month); 6 months; total entered 12,000 Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-28 CRIMSON EXPLORATION INC. 10-K 2012-12-31（第 10 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/813779/000081377913000005/form10k.htm
- 原文位置：Note 6 Derivative Instruments
- 原文：`We also entered into the following commodity swaps with a counterparty in our bank group on February 8, 2013: | Crude Oil | Jan 2014 – Dec 2014 | Swap | 6,000 Bbls | $106.40 (1) // footnote: (1) | Commodity derivative based on Brent crude oil prices`
- 标注：swap / BRENT / 2014-01 至 2014-12 / 72,000 桶（总量） / swap_price=106.4 / 状态 open / 期后事项：是
- 不确定原因：[A] The table prints the volume per month (column head "Volume/Month"), which is neither of the two allowed bases. Entered as total barrels over the settlement period = printed monthly volume x number of months, basis total; this is a computed figure, not a transcription. The 2013 and 2014 sums agree with the MD&A sentence (297 MBbl Brent and 168 MBbl WTI for 2013, 90 MBbl for 2014). [B] Volume printed per month; schema has only per_day and total, so the monthly figure was multiplied by the number of months in the settlement period to enter a total.
- 备注：Entered into on February 8, 2013. Printed volume is 6,000 Bbls per month (column head Volume/Month); 12 months; total entered 72,000 Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-29 CONTANGO OIL & GAS CO 10-K 2013-12-31（第 0 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1071993/000107199314000005/mcf-20131231x10k.htm
- 原文位置：Note 7 Derivative Instruments
- 原文：`Crude Oil | Jan 2014-Dec 2014 | Swap | 7,500 Bbls | $102.10 (4) | (558) // footnote: (1) Average volume per month for the remaining contract term // footnote: (2) Average price per unit for the remaining contract term // footnote: (4) Commodity derivative based on Brent crude oil prices`
- 标注：swap / BRENT / 2014-01 至 2014-12 / 90,000 桶（总量） / swap_price=102.1 / 状态 open / 期后事项：否
- 不确定原因：[A] Volume is printed per month, which is neither per_day nor total. I applied the per-month unit over the printed period (monthly volume times number of months) and entered the result as a total; the protocol does not settle how to enter a monthly volume. [B] Volume printed per month; no per-month volume_basis exists, so converted to a period total by multiplying by the number of months.
- 备注：Printed volume is 7,500 Bbls under the column head 'Volume/Month (1)', footnote (1) 'Average volume per month for the remaining contract term'. Entered as a total over the settlement period: 7,500 x 12 months = 90,000 Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-30 CONTANGO OIL & GAS CO 10-K 2013-12-31（第 1 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1071993/000107199314000005/mcf-20131231x10k.htm
- 原文位置：Note 7 Derivative Instruments
- 原文：`Crude Oil | Jan 2014-Jun 2014 | Swap | 2,000 Bbls | $108.07 (4) | (21) // footnote: (1) Average volume per month for the remaining contract term // footnote: (2) Average price per unit for the remaining contract term // footnote: (4) Commodity derivative based on Brent crude oil prices`
- 标注：swap / BRENT / 2014-01 至 2014-06 / 12,000 桶（总量） / swap_price=108.07 / 状态 open / 期后事项：否
- 不确定原因：[A] Volume is printed per month, which is neither per_day nor total. I applied the per-month unit over the printed period (monthly volume times number of months) and entered the result as a total; the protocol does not settle how to enter a monthly volume. [B] Volume printed per month; no per-month volume_basis exists, so converted to a period total by multiplying by the number of months.
- 备注：Printed volume is 2,000 Bbls under the column head 'Volume/Month (1)', footnote (1) 'Average volume per month for the remaining contract term'. Entered as a total over the settlement period: 2,000 x 6 months = 12,000 Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-31 CONTANGO OIL & GAS CO 10-K 2013-12-31（第 2 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1071993/000107199314000005/mcf-20131231x10k.htm
- 原文位置：Note 7 Derivative Instruments
- 原文：`Crude Oil | Jan 2014-Dec 2014 | Swap | 6,000 Bbls | $106.40 (4) | (139) // footnote: (1) Average volume per month for the remaining contract term // footnote: (2) Average price per unit for the remaining contract term // footnote: (4) Commodity derivative based on Brent crude oil prices`
- 标注：swap / BRENT / 2014-01 至 2014-12 / 72,000 桶（总量） / swap_price=106.4 / 状态 open / 期后事项：否
- 不确定原因：[A] Volume is printed per month, which is neither per_day nor total. I applied the per-month unit over the printed period (monthly volume times number of months) and entered the result as a total; the protocol does not settle how to enter a monthly volume. [B] Volume printed per month; no per-month volume_basis exists, so converted to a period total by multiplying by the number of months.
- 备注：Printed volume is 6,000 Bbls under the column head 'Volume/Month (1)', footnote (1) 'Average volume per month for the remaining contract term'. Entered as a total over the settlement period: 6,000 x 12 months = 72,000 Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-32 CONTANGO OIL & GAS CO 10-K 2013-12-31（第 3 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1071993/000107199314000005/mcf-20131231x10k.htm
- 原文位置：Note 7 Derivative Instruments
- 原文：`Crude Oil | Jan 2014-Mar 2014 | Swap | 40,000 Bbls | $97.00 (3) | (171) // footnote: (1) Average volume per month for the remaining contract term // footnote: (2) Average price per unit for the remaining contract term // footnote: (3) Commodity derivative based on NYMEX West Texas Intermediate crude oil prices`
- 标注：swap / WTI / 2014-01 至 2014-03 / 120,000 桶（总量） / swap_price=97.0 / 状态 open / 期后事项：否
- 不确定原因：[A] Volume is printed per month, which is neither per_day nor total. I applied the per-month unit over the printed period (monthly volume times number of months) and entered the result as a total; the protocol does not settle how to enter a monthly volume. [B] Volume printed per month; no per-month volume_basis exists, so converted to a period total by multiplying by the number of months.
- 备注：Printed volume is 40,000 Bbls under the column head 'Volume/Month (1)', footnote (1) 'Average volume per month for the remaining contract term'. Entered as a total over the settlement period: 40,000 x 3 months = 120,000 Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-33 CONTANGO OIL & GAS CO 10-K 2013-12-31（第 4 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1071993/000107199314000005/mcf-20131231x10k.htm
- 原文位置：Note 7 Derivative Instruments
- 原文：`Crude Oil | Apr 2014-May 2014 | Swap | 32,000 Bbls | $95.17 (3) | (142) // footnote: (1) Average volume per month for the remaining contract term // footnote: (2) Average price per unit for the remaining contract term // footnote: (3) Commodity derivative based on NYMEX West Texas Intermediate crude oil prices`
- 标注：swap / WTI / 2014-04 至 2014-05 / 64,000 桶（总量） / swap_price=95.17 / 状态 open / 期后事项：否
- 不确定原因：[A] Volume is printed per month, which is neither per_day nor total. I applied the per-month unit over the printed period (monthly volume times number of months) and entered the result as a total; the protocol does not settle how to enter a monthly volume. [B] Volume printed per month; no per-month volume_basis exists, so converted to a period total by multiplying by the number of months.
- 备注：Printed volume is 32,000 Bbls under the column head 'Volume/Month (1)', footnote (1) 'Average volume per month for the remaining contract term'. Entered as a total over the settlement period: 32,000 x 2 months = 64,000 Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-34 CONTANGO OIL & GAS CO 10-K 2013-12-31（第 5 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1071993/000107199314000005/mcf-20131231x10k.htm
- 原文位置：Note 7 Derivative Instruments
- 原文：`Crude Oil | Jun 2014-Sep 2014 | Swap | 13,000 Bbls | $93.22 (3) | (91) // footnote: (1) Average volume per month for the remaining contract term // footnote: (2) Average price per unit for the remaining contract term // footnote: (3) Commodity derivative based on NYMEX West Texas Intermediate crude oil prices`
- 标注：swap / WTI / 2014-06 至 2014-09 / 52,000 桶（总量） / swap_price=93.22 / 状态 open / 期后事项：否
- 不确定原因：[A] Volume is printed per month, which is neither per_day nor total. I applied the per-month unit over the printed period (monthly volume times number of months) and entered the result as a total; the protocol does not settle how to enter a monthly volume. [B] Volume printed per month; no per-month volume_basis exists, so converted to a period total by multiplying by the number of months.
- 备注：Printed volume is 13,000 Bbls under the column head 'Volume/Month (1)', footnote (1) 'Average volume per month for the remaining contract term'. Entered as a total over the settlement period: 13,000 x 4 months = 52,000 Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-35 CONTANGO OIL & GAS CO 10-K 2013-12-31（第 6 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1071993/000107199314000005/mcf-20131231x10k.htm
- 原文位置：Note 7 Derivative Instruments
- 原文：`Crude Oil | Oct 2014-Dec 2014 | Swap | 11,000 Bbls | $90.61 (3) | (60) // footnote: (1) Average volume per month for the remaining contract term // footnote: (2) Average price per unit for the remaining contract term // footnote: (3) Commodity derivative based on NYMEX West Texas Intermediate crude oil prices`
- 标注：swap / WTI / 2014-10 至 2014-12 / 33,000 桶（总量） / swap_price=90.61 / 状态 open / 期后事项：否
- 不确定原因：[A] Volume is printed per month, which is neither per_day nor total. I applied the per-month unit over the printed period (monthly volume times number of months) and entered the result as a total; the protocol does not settle how to enter a monthly volume. [B] Volume printed per month; no per-month volume_basis exists, so converted to a period total by multiplying by the number of months.
- 备注：Printed volume is 11,000 Bbls under the column head 'Volume/Month (1)', footnote (1) 'Average volume per month for the remaining contract term'. Entered as a total over the settlement period: 11,000 x 3 months = 33,000 Bbls.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-36 NORTHERN OIL & GAS, INC. 10-K 2011-12-31（第 9 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448512000011/form10k_12312011.htm
- 原文位置：Item 7A Quantitative and Qualitative Disclosures about Market Risk
- 原文：`Subsequent to December 31, 2011, we had entered into an additional commodity swap contract. The crude oil swap contract is for 38,942 barrels of crude oil with a settlement period in January 2012. The price on the contract is fixed at $101.00 per barrel.`
- 标注：swap / WTI / 2012-01 至 2012-01 / 38,942 桶（总量） / swap_price=101.0 / 状态 open / 期后事项：是
- 不确定原因：[A] The sentence does not name the pricing index for this contract. WTI entered because the filing's other crude swaps and collars are stated on a NYMEX basis. [B] Index not named for this subsequent-event swap; WTI assumed from the NYMEX reference used for the company's other swaps.
- 备注：Printed only in Item 7A; Note 15 does not mention it.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-37 NORTHERN OIL & GAS, INC. 10-K 2011-12-31（第 10 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448512000011/form10k_12312011.htm
- 原文位置：Item 7A Quantitative and Qualitative Disclosures about Market Risk
- 原文：`As of February 16, 2012, we had entered into three additional costless collar contracts. The crude oil collars included 1,358,706 barrels of crude oil with an average floor of $91.78 and an average ceiling of $107.95. The settlement periods are between February 2012 and December 2013.`
- 标注：two_way_collar / WTI / 2012-02 至 2013-12 / 1,358,706 桶（总量） / floor_price=91.78，ceiling_price=107.95 / 状态 open / 期后事项：是
- 不确定原因：[A] (1) The sentence does not name the pricing index; WTI entered because the filing's other collars are on a NYMEX basis. (2) The settlement periods of the three contracts are given only as lying 'between February 2012 and December 2013'; entered as one period 2012-02 to 2013-12, though the individual contracts may cover shorter spans inside it. [B] Three contracts printed only as one aggregate with averaged strikes over 'between February 2012 and December 2013'; individual settlement periods not given, so the span is used. Index not named; WTI assumed (other collars are NYMEX).
- 备注：One sentence covering three contracts with one total volume and average strikes; entered as one row because that is the finest granularity printed. Printed only in Item 7A.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-38 HESS CORP 10-K 2011-12-31（第 0 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/4447/000119312512081827/d270298d10k.htm
- 原文位置：Note 17 Risk Management and Trading Activities
- 原文：`During the fourth quarter of 2011, the Corporation entered into Brent crude oil hedges using fixed-price swap contracts to hedge the variability of expected future cash flows from 90,000 barrels per day of forecasted crude oil sales volumes for the full year of 2012. In January 2012, the Corporation entered into additional Brent crude oil hedges of 30,000 barrels per day for the full year of 2012. The average price for these hedges is $107.70 per barrel.`
- 标注：swap / BRENT / 2012-01 至 2012-12 / 90,000 桶/日 / swap_price=107.7 / 状态 open / 期后事项：否
- 不确定原因：[A] No price is printed for this tranche alone. 'The average price for these hedges is $107.70 per barrel' follows both the fourth-quarter 2011 hedges (90,000 b/d) and the January 2012 additions (30,000 b/d), and MD&A prints 120,000 boepd at $107.70, so 107.70 reads as the average of the combined 120,000 b/d; entered for each tranche as printed. [B] Price $107.70 is printed once as the average of the 90,000 b/d (entered Q4 2011) and 30,000 b/d (entered January 2012) swaps together; no separate price for each tranche is printed, so the combined average is entered on both rows.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-39 HESS CORP 10-K 2011-12-31（第 1 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/4447/000119312512081827/d270298d10k.htm
- 原文位置：Note 17 Risk Management and Trading Activities
- 原文：`In January 2012, the Corporation entered into additional Brent crude oil hedges of 30,000 barrels per day for the full year of 2012. The average price for these hedges is $107.70 per barrel.`
- 标注：swap / BRENT / 2012-01 至 2012-12 / 30,000 桶/日 / swap_price=107.7 / 状态 open / 期后事项：是
- 不确定原因：[A] No price is printed for this tranche alone. 'The average price for these hedges is $107.70 per barrel' follows both the fourth-quarter 2011 hedges (90,000 b/d) and the January 2012 additions (30,000 b/d), and MD&A prints 120,000 boepd at $107.70, so 107.70 reads as the average of the combined 120,000 b/d; entered for each tranche as printed. The instrument of the January 2012 additions is inferred, not printed in the note sentence. [B] Price $107.70 is printed once as the average of the 90,000 b/d (entered Q4 2011) and 30,000 b/d (entered January 2012) swaps together; no separate price for each tranche is printed, so the combined average is entered on both rows.
- 备注：Entered after the period end (January 2012). The sentence does not name the instrument; taken as fixed-price swaps because it says 'additional' after the fixed-price swap sentence and MD&A describes the whole 120,000 as fixed-price swap contracts.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-40 Montage Resources Corp 10-K 2018-12-31（第 3 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1600470/000156459019008021/mr-10k_20181231.htm
- 原文位置：Item 7 MD&A, Commodity Hedging Activities (contracts entered subsequent to December 31, 2018)
- 原文：`Subsequent to December 31, 2018 | Oil: | Oil Swaps: | 1,000 | July 2019 – December 2019 | 58.80`
- 标注：swap / WTI / 2019-07 至 2019-12 / 1,000 桶/日 / swap_price=58.8 / 状态 open / 期后事项：是
- 不确定原因：[A] Printed in a table of contracts entered after December 31, 2018 that 'also includes contracts assumed as a result of the BRMR Merger' (closed after the period end). The filing does not say which lines were assumed; the ruling on positions assumed through a later acquisition says to flag. [B] Subsequent table says it 'also includes contracts assumed as a result of the BRMR Merger' (closed February 28, 2019) without saying which rows were assumed and which entered; protocol flags assumed-in-acquisition rows uncertain.
- 备注：Index from the paragraph that introduces the Item 7 tables: 'We typically hedge the NYMEX Henry Hub price for natural gas, the WTI price for oil'. The tables themselves print no index.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-41 Montage Resources Corp 10-K 2018-12-31（第 4 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1600470/000156459019008021/mr-10k_20181231.htm
- 原文位置：Item 7 MD&A, Commodity Hedging Activities (contracts entered subsequent to December 31, 2018)
- 原文：`Subsequent to December 31, 2018 | Oil: | Oil Swaps: | 500 | January 2020 – December 2020 | 58.20`
- 标注：swap / WTI / 2020-01 至 2020-12 / 500 桶/日 / swap_price=58.2 / 状态 open / 期后事项：是
- 不确定原因：[A] Printed in a table of contracts entered after December 31, 2018 that 'also includes contracts assumed as a result of the BRMR Merger' (closed after the period end). The filing does not say which lines were assumed; the ruling on positions assumed through a later acquisition says to flag. [B] Subsequent table says it 'also includes contracts assumed as a result of the BRMR Merger' (closed February 28, 2019) without saying which rows were assumed and which entered; protocol flags assumed-in-acquisition rows uncertain.
- 备注：Index from the paragraph that introduces the Item 7 tables: 'We typically hedge the NYMEX Henry Hub price for natural gas, the WTI price for oil'. The tables themselves print no index.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-42 Montage Resources Corp 10-K 2018-12-31（第 5 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1600470/000156459019008021/mr-10k_20181231.htm
- 原文位置：Item 7 MD&A, Commodity Hedging Activities (contracts entered subsequent to December 31, 2018)
- 原文：`Subsequent to December 31, 2018 | Oil: | Oil Collars: | Floor purchase price (put) | 1,000 | July 2019 – December 2019 | 50.00 | Ceiling sold price (call) | 1,000 | July 2019 – December 2019 | 66.75`
- 标注：two_way_collar / WTI / 2019-07 至 2019-12 / 1,000 桶/日 / floor_price=50.0，ceiling_price=66.75 / 状态 open / 期后事项：是
- 不确定原因：[A] Printed in a table of contracts entered after December 31, 2018 that 'also includes contracts assumed as a result of the BRMR Merger' (closed after the period end). The filing does not say which lines were assumed; the ruling on positions assumed through a later acquisition says to flag. [B] Subsequent table says it 'also includes contracts assumed as a result of the BRMR Merger' (closed February 28, 2019) without saying which rows were assumed and which entered; protocol flags assumed-in-acquisition rows uncertain.
- 备注：Index from the paragraph that introduces the Item 7 tables: 'We typically hedge the NYMEX Henry Hub price for natural gas, the WTI price for oil'. The tables themselves print no index. Two printed lines (one per leg) entered as one row.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-43 Montage Resources Corp 10-K 2018-12-31（第 6 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1600470/000156459019008021/mr-10k_20181231.htm
- 原文位置：Item 7 MD&A, Commodity Hedging Activities (contracts entered subsequent to December 31, 2018)
- 原文：`Subsequent to December 31, 2018 | Oil: | Oil Collars: | Floor purchase price (put) | 500 | January 2020 – December 2020 | 50.00 | Ceiling sold price (call) | 500 | January 2020 – December 2020 | 64.00`
- 标注：two_way_collar / WTI / 2020-01 至 2020-12 / 500 桶/日 / floor_price=50.0，ceiling_price=64.0 / 状态 open / 期后事项：是
- 不确定原因：[A] Printed in a table of contracts entered after December 31, 2018 that 'also includes contracts assumed as a result of the BRMR Merger' (closed after the period end). The filing does not say which lines were assumed; the ruling on positions assumed through a later acquisition says to flag. [B] Subsequent table says it 'also includes contracts assumed as a result of the BRMR Merger' (closed February 28, 2019) without saying which rows were assumed and which entered; protocol flags assumed-in-acquisition rows uncertain.
- 备注：Index from the paragraph that introduces the Item 7 tables: 'We typically hedge the NYMEX Henry Hub price for natural gas, the WTI price for oil'. The tables themselves print no index. Two printed lines (one per leg) entered as one row.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-44 EARTHSTONE ENERGY INC 10-K 2022-12-31（第 0 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/10254/000001025423000058/este-20221231.htm
- 原文位置：Note 7 Derivative Financial Instruments；Item 7 MD&A Hedging Activities；Item 7A Commodity Price Risk, Derivative Instruments and Hedging Activity
- 原文：`2023 | Crude Oil Swap | 1,642,500 | $76.94`
- 标注：swap / WTI / 2023-01 至 2023-12 / 1,642,500 桶（总量） / swap_price=76.94 / 状态 open / 期后事项：否
- 不确定原因：[A] The filing does not name the pricing index of this row (only the basis swap footnote names WTI NYMEX as the reference); WTI entered as the most plausible value. [B] The filing never names the pricing index for this row; WTI (NYMEX) entered as most plausible since the crude basis swap footnote references WTI NYMEX.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-45 EARTHSTONE ENERGY INC 10-K 2022-12-31（第 2 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/10254/000001025423000058/este-20221231.htm
- 原文位置：Note 7 Derivative Financial Instruments；Item 7 MD&A Hedging Activities；Item 7A Commodity Price Risk, Derivative Instruments and Hedging Activity
- 原文：`Costless Collars | 2023 | Crude Oil Costless Collar | 2,080,500 | $63.33 | $82.83`
- 标注：two_way_collar / WTI / 2023-01 至 2023-12 / 2,080,500 桶（总量） / floor_price=63.33，ceiling_price=82.83 / 状态 open / 期后事项：否
- 不确定原因：[A] The filing does not name the pricing index of this row (only the basis swap footnote names WTI NYMEX as the reference); WTI entered as the most plausible value. [B] The filing never names the pricing index for this row; WTI (NYMEX) entered as most plausible since the crude basis swap footnote references WTI NYMEX.
- 备注：Column heads: Bought Floor, Sold Ceiling.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-46 EARTHSTONE ENERGY INC 10-K 2022-12-31（第 3 行，不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/10254/000001025423000058/este-20221231.htm
- 原文位置：Note 7 Derivative Financial Instruments；Item 7 MD&A Hedging Activities；Item 7A Commodity Price Risk, Derivative Instruments and Hedging Activity
- 原文：`Deferred Premium Puts | Period | Commodity | Volume(Bbls / MMBtu) | $/Bbl (Put Price) | $/Bbl (Net of Premium) | 2023 | Crude Oil | 1,931,500 | 69.53 | 64.12`
- 标注：purchased_put / WTI / 2023-01 至 2023-12 / 1,931,500 桶（总量） / floor_price=69.53 / 状态 open / 期后事项：否
- 不确定原因：[A] The filing does not name the pricing index of this row (only the basis swap footnote names WTI NYMEX as the reference); WTI entered as the most plausible value. Also: the deferred premium is not printed as its own figure, only a put price and a price net of premium; deferred_premium left empty rather than computed. [B] The filing never names the pricing index for this row; WTI (NYMEX) entered as most plausible since the crude basis swap footnote references WTI NYMEX. Also: deferred premium is printed only implicitly as a net-of-premium price, not per barrel, so deferred_premium was left empty.
- 备注：Put price 69.53 entered as floor_price. The table also prints 64.12 as the price net of premium. The premium itself is not printed per barrel, so deferred_premium is left empty; it is implied as the difference between the two printed prices.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-47 SILVERBOW RESOURCES, INC. 10-K 2013-12-31（第 0 行）
- 链接：https://www.sec.gov/Archives/edgar/data/351817/000035181714000009/a2013-10k.htm
- 原文位置：Note 1 Summary of Significant Accounting Policies, Price-Risk Management Activities
- 原文：`Oil Derivatives(NYMEX WTI Settlements) | 2014 Contracts | Swaps | 462,000 | 98.19`
- 标注：swap / WTI / 2014-01 至 2014-12 / 462,000 桶（总量） / swap_price=98.19 / 状态 open / 期后事项：否
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-48 SILVERBOW RESOURCES, INC. 10-K 2013-12-31（第 2 行）
- 链接：https://www.sec.gov/Archives/edgar/data/351817/000035181714000009/a2013-10k.htm
- 原文位置：Note 1 Summary of Significant Accounting Policies, Price-Risk Management Activities
- 原文：`Oil Derivatives(NYMEX WTI Settlements) | 2014 Contracts | Collars | 87,000 | 95.00 | 107.30`
- 标注：two_way_collar / WTI / 2014-01 至 2014-12 / 87,000 桶（总量） / floor_price=95.0，ceiling_price=107.3 / 状态 open / 期后事项：否
- 备注：95.00 sits under 'Collars / Floor Price' and 107.30 under 'Collars / Ceiling Price' (checked with cols).
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-49 NOBLE ENERGY INC 10-K 2011-12-31（第 3 行）
- 链接：https://www.sec.gov/Archives/edgar/data/72207/000114036112006454/form10k.htm
- 原文位置：Note 10 Derivative Instruments and Hedging Activities, Unsettled Derivative Instruments
- 原文：`2012 | Three-Way Collars | Dated Brent | 3,000 | - | 70.00 | 95.83 | 105.00`
- 标注：three_way_collar / BRENT / 2012-01 至 2012-12 / 3,000 桶/日 / sub_floor_price=70.0，floor_price=95.83，ceiling_price=105.0 / 状态 open / 期后事项：否
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-50 NOBLE ENERGY INC 10-K 2011-12-31（第 4 行）
- 链接：https://www.sec.gov/Archives/edgar/data/72207/000114036112006454/form10k.htm
- 原文位置：Note 10 Derivative Instruments and Hedging Activities, Unsettled Derivative Instruments
- 原文：`2013 | Swaps | Dated Brent | 3,000 | 98.03 | - | - | -`
- 标注：swap / BRENT / 2013-01 至 2013-12 / 3,000 桶/日 / swap_price=98.03 / 状态 open / 期后事项：否
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-51 NOBLE ENERGY INC 10-K 2011-12-31（第 8 行）
- 链接：https://www.sec.gov/Archives/edgar/data/72207/000114036112006454/form10k.htm
- 原文位置：Note 10 Derivative Instruments and Hedging Activities, Unsettled Derivative Instruments
- 原文：`Instruments entered into during January 1-31, 2012 | 2013 | Three-Way Collars | Dated Brent | 5,000 | - | 90.00 | 105.00 | 127.97`
- 标注：three_way_collar / BRENT / 2013-01 至 2013-12 / 5,000 桶/日 / sub_floor_price=90.0，floor_price=105.0，ceiling_price=127.97 / 状态 open / 期后事项：是
- 备注：Printed under the heading "Instruments entered into during January 1-31, 2012" at the foot of the December 31, 2011 table.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-52 NORTHERN OIL & GAS, INC. 10-K 2011-12-31（第 3 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448512000011/form10k_12312011.htm
- 原文位置：Note 15 Derivative Instruments and Price Risk Management
- 原文：`Settlement Period | Oil (Barrels) | Fixed Price | Weighted Avg NYMEX Reference Price | Oil Swaps | 01/01/12 – 6/30/12 | 60,000 | 85.50 | 99.20`
- 标注：swap / WTI / 2012-01 至 2012-06 / 60,000 桶（总量） / swap_price=85.5 / 状态 open / 期后事项：否
- 备注：swap_price is the 'Fixed Price' column; the last column is the weighted average NYMEX reference price, not a contract price. Index from the table caption and column head (NYMEX).
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-53 NORTHERN OIL & GAS, INC. 10-K 2011-12-31（第 7 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448512000011/form10k_12312011.htm
- 原文位置：Note 15 Derivative Instruments and Price Risk Management
- 原文：`Term | Oil (Barrels) | Price | Basis | Costless Collars | 01/01/13 – 12/31/13 | 760,794 | 85.00/$98.00 | NYMEX`
- 标注：two_way_collar / WTI / 2013-01 至 2013-12 / 760,794 桶（总量） / floor_price=85.0，ceiling_price=98.0 / 状态 open / 期后事项：否
- 备注：The 'Price' cell prints floor/ceiling in one cell; the lower number is taken as the floor. No premiums paid or received per the text.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-54 NORTHERN OIL & GAS, INC. 10-K 2011-12-31（第 8 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448512000011/form10k_12312011.htm
- 原文位置：Note 15 Derivative Instruments and Price Risk Management
- 原文：`Term | Oil (Barrels) | Price | Basis | Costless Collars | 01/01/12 – 12/31/13 | 420,730 | 90.00/$103.50 | NYMEX`
- 标注：two_way_collar / WTI / 2012-01 至 2013-12 / 420,730 桶（总量） / floor_price=90.0，ceiling_price=103.5 / 状态 open / 期后事项：否
- 备注：The 'Price' cell prints floor/ceiling in one cell; the lower number is taken as the floor. No premiums paid or received per the text.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-55 Montage Resources Corp 10-K 2018-12-31（第 2 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1600470/000156459019008021/mr-10k_20181231.htm
- 原文位置：Note 5 Derivative Instruments；Item 7 MD&A, Commodity Hedging Activities
- 原文：`Oil Derivatives | Oil Three-way Collars: | Floor purchase price (put) | 2,000 | January 2020 – June 2020 | 62.50 | Ceiling sold price (call) | 2,000 | January 2020 – June 2020 | 74.00 | Floor sold price (put) | 2,000 | January 2020 – June 2020 | 55.00`
- 标注：three_way_collar / WTI / 2020-01 至 2020-06 / 2,000 桶/日 / sub_floor_price=55.0，floor_price=62.5，ceiling_price=74.0 / 状态 open / 期后事项：否
- 备注：Index from the paragraph that introduces the Item 7 tables: 'We typically hedge the NYMEX Henry Hub price for natural gas, the WTI price for oil'. The tables themselves print no index. Three printed lines (one per leg) entered as one row.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-56 Coterra Energy Inc. 10-K 2021-12-31（第 0 行）
- 链接：https://www.sec.gov/Archives/edgar/data/858470/000085847022000009/cog-20211231.htm
- 原文位置：Note 5 Derivative Instruments；Items 1 and 2 Business and Properties, Risk Management；Item 7A Derivative Instruments and Risk Management Activities
- 原文：`Collars | Crude oil (WTI) | 630 | Jan. 2022-Mar. 2022 | $— | 35.00 | $45.15-$45.40 | 45.28`
- 标注：two_way_collar / WTI / 2022-01 至 2022-03 / 630,000 桶（总量） / floor_price=35.0，ceiling_price=45.28 / 状态 open / 期后事项：否
- 备注：Volume head is "Volume (Mbbl)"; multiplied by 1,000. Floor and ceiling are the weighted-average columns; the range columns are not entered.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-57 Coterra Energy Inc. 10-K 2021-12-31（第 10 行）
- 链接：https://www.sec.gov/Archives/edgar/data/858470/000085847022000009/cog-20211231.htm
- 原文位置：Note 5 Derivative Instruments；Items 1 and 2 Business and Properties, Risk Management；Item 7A Derivative Instruments and Risk Management Activities
- 原文：`Swaps | Roll Swaps | Crude oil (WTI) | 1,911 | Jan. 2022-Sep. 2022 | 0.10`
- 标注：roll_swap / NYMEX_ROLL / 2022-01 至 2022-09 / 1,911,000 桶（总量） / differential=0.1 / 状态 open / 期后事项：否
- 备注：Volume head is "Volume (Mbbl)"; multiplied by 1,000. Printed index is WTI; a roll swap is entered with index NYMEX_ROLL under the protocol ruling.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-58 Extraction Oil & Gas, Inc. 10-K 2020-12-31（第 0 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1655020/000165502021000118/xog-20201231.htm
- 原文位置：Note 9 Commodity Derivative Instruments
- 原文：`2021 | NYMEX WTI Crude Swaps: | Notional volume (Bbl) | 2,629,700 | Weighted average fixed price ($/Bbl) | 50.40`
- 标注：swap / WTI / 2021-01 至 2021-12 / 2,629,700 桶（总量） / swap_price=50.4 / 状态 open / 期后事项：否
- 备注：Volume and price are on two consecutive lines under the heading 'NYMEX WTI Crude Swaps:'; the only column head is 2021.
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-59 California Resources Corp 10-K 2020-12-31（第 0 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1609253/000160925321000047/crc-20201231.htm
- 原文位置：Note 11 Derivatives
- 原文：`Q1 2021 | Sold Calls: | Barrels per day | 19,028 | Weighted-average price per barrel | 47.88`
- 标注：sold_call / BRENT / 2021-01 至 2021-03 / 19,028 桶/日 / ceiling_price=47.88 / 状态 open / 期后事项：否
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-60 California Resources Corp 10-K 2020-12-31（第 2 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1609253/000160925321000047/crc-20201231.htm
- 原文位置：Note 11 Derivatives
- 原文：`Q3 2021 | Sold Calls: | Barrels per day | 35,202 | Weighted-average price per barrel | 49.83`
- 标注：sold_call / BRENT / 2021-07 至 2021-09 / 35,202 桶/日 / ceiling_price=49.83 / 状态 open / 期后事项：否
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-61 California Resources Corp 10-K 2020-12-31（第 11 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1609253/000160925321000047/crc-20201231.htm
- 原文位置：Note 11 Derivatives
- 原文：`January - October 2023 | Purchased Puts | Barrels per day | 17,758 | Weighted-average price per barrel | 40.00`
- 标注：purchased_put / BRENT / 2023-01 至 2023-10 / 17,758 桶/日 / floor_price=40.0 / 状态 open / 期后事项：否
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-62 California Resources Corp 10-K 2020-12-31（第 18 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1609253/000160925321000047/crc-20201231.htm
- 原文位置：Note 11 Derivatives
- 原文：`Q2 2021 | Swaps | Barrels per day | 7,574 | Weighted-average price per barrel | 44.13`
- 标注：swap / BRENT / 2021-04 至 2021-06 / 7,574 桶/日 / swap_price=44.13 / 状态 open / 期后事项：否
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-63 California Resources Corp 10-K 2020-12-31（第 20 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1609253/000160925321000047/crc-20201231.htm
- 原文位置：Note 11 Derivatives
- 原文：`Q4 2021 | Swaps | Barrels per day | 7,097 | Weighted-average price per barrel | 45.30`
- 标注：swap / BRENT / 2021-10 至 2021-12 / 7,097 桶/日 / swap_price=45.3 / 状态 open / 期后事项：否
- 结论：[ ] 一致  [ ] 不一致，说明：

### H-64 California Resources Corp 10-K 2020-12-31（第 22 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1609253/000160925321000047/crc-20201231.htm
- 原文位置：Note 11 Derivatives
- 原文：`January - October 2023 | Swaps | Barrels per day | 5,919 | Weighted-average price per barrel | 47.57`
- 标注：swap / BRENT / 2023-01 至 2023-10 / 5,919 桶/日 / swap_price=47.57 / 状态 open / 期后事项：否
- 结论：[ ] 一致  [ ] 不一致，说明：

## 三、产量（每份申报一条）

要核对的是：这家公司在这个财年的原油加凝析油净产量，是不是原文印的这个数、这个单位；"含 NGL"标得对不对。日均桶数是代码算的，不用核对算术。

### P-01 PRIMEENERGY RESOURCES CORP 10-K 2008-12-31
- 链接：https://www.sec.gov/Archives/edgar/data/56868/000119312509072467/d10k.htm
- 原文位置：Item 2 Properties, Oil and Gas Production
- 原文：`Oil (barrels) | 658,000 | 561,000 | 456,000`
- 标注：Oil (barrels) = 658,000 桶（全年）；口径 产量；不含 NGL；折合日均 1,798 桶
- 备注：[A] Table introduced as 'the Company's net production of crude oil and natural gas for each of the three years ended December 31, 2008', net after royalty interests. The same figure is printed in MD&A ('Barrels of Oil Produced | 658,000') and as the Production line of the reserve quantity table (658,000 bbls). No separate condensate or NGL line is printed. The figures are consolidated and include the affiliated Partnerships the company consolidates. [B] Table is introduced as the Company's net production after royalty interests. Same 658,000 appears in MD&A ('Barrels of Oil Produced') and in the reserve roll-forward Production line. Condensate not mentioned separately.
- 结论：[ ] 一致  [ ] 不一致，说明：

### P-02 CONOCOPHILLIPS 10-K 2007-12-31（不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1163165/000095012908001094/h53977e10vk.htm
- 原文位置：Item 7 MD&A, Segment Results, E&P, Operating Statistics
- 原文：`Thousands of Barrels Daily | Crude oil produced | Total consolidated | 770 | 856 | 786 | Equity affiliates* | Canada | 27 | - | - | Russia and Caspian | 15 | 15 | 15 | Venezuela | 42 | 101 | 106 | 854 | 972 | 907 // footnote: *Excludes our equity share of LUKOIL, which is reported in the LUKOIL Investment segment.`
- 标注：Crude oil produced (Thousands of Barrels Daily) – unlabelled total after Total consolidated and Equity affiliates = 854 千桶/日；口径 产量；不含 NGL；折合日均 854,000 桶
- 不确定原因：[A] The printed E&P total (854) leaves out the company's equity share of LUKOIL crude production (401), which the filing reports in a different segment table; no line in the filing prints a company-wide total across both segments. The rules do not say whether the LUKOIL segment figure should be a second component. The total line entered also carries no row label. [B] Company-wide figure is ambiguous: the E&P total excludes the equity share of LUKOIL (401 MBD, a separate segment with no combined total printed), and the Canada equity-affiliate line (27) is likely FCCL SAGD bitumen though printed under crude oil produced.
- 备注：[A] The E&P operating table prints consolidated crude oil (770) and equity affiliates (Canada 27, Russia and Caspian 15, Venezuela 42) and then an unlabelled total of 854, which is entered (rule 8). That total includes E&P equity affiliates and excludes the equity share of LUKOIL. The LUKOIL Investment segment table in the same Item 7 prints separately "Net crude oil production (thousands of barrels daily) | 401 | 360 | 235", not entered. The supplemental oil and gas statistics print Total consolidated 770 and Total equity affiliates 485 (Russia and Caspian 416, which includes LUKOIL) with no grand total. Syncrude produced (23) is printed on its own line under mining operations and is left out. Natural gas liquids (155) are on their own lines and left out. [B] Total 854 MBD = consolidated 770 plus equity affiliates (Canada 27, Russia and Caspian 15, Venezuela 42), as printed. It excludes the LUKOIL Investment segment, printed separately in MD&A as 'Net crude oil production (thousands of barrels daily) 401' for 2007 (company's estimated net share of LUKOIL), and excludes Syncrude mining (23 MBD, printed on its own line). NGLs (155 MBD) printed on separate lines and excluded.
- 结论：[ ] 一致  [ ] 不一致，说明：

### P-03 XTO ENERGY INC 10-K 2007-12-31
- 链接：https://www.sec.gov/Archives/edgar/data/868809/000119312508038833/d10k.htm
- 原文位置：Items 1 and 2 Business and Properties, Oil and Gas Production, Sales Prices and Production Costs
- 原文：`Average Daily Production: | Oil (Bbls) | 47,047 | 45,041 | 39,051`
- 标注：Average Daily Production: Oil (Bbls) = 47,047 桶/日；口径 产量；不含 NGL；折合日均 47,047 桶
- 备注：[A] The same table prints the annual total: Total Production: Oil (Bbls) 17,172,191 for 2007. Natural gas liquids are on their own line and left out. [B] Same table prints Total Production Oil (Bbls) 17,172,191 for 2007; daily average entered per rule 4. NGLs printed on their own line and excluded.
- 结论：[ ] 一致  [ ] 不一致，说明：

### P-04 IVANHOE ENERGY INC 10-K 2007-12-31
- 链接：https://www.sec.gov/Archives/edgar/data/1106935/000094523408000115/o39300e10vk.htm
- 原文位置：Supplementary Disclosures About Oil and Gas Production Activities, changes in net proved oil and gas reserves
- 原文：`Oil (MBbl) | Gas (MMcf) | U.S. | China | Total | U.S. | Production | (192) | (483) | (675) | (31)`
- 标注：Oil (MBbl) – Total – Production = 675 千桶（全年）；口径 产量；不含 NGL；折合日均 1,849 桶
- 备注：[A] No operating table states volumes by product: Item 1/2 refers to the supplementary disclosures, and Item 7 prints net production only in Boe (682,429 Boe; 1,870 Boe/d for 2007). Under rule 6 the Production line of the reserve roll-forward is used. It is printed in parentheses as a deduction, (675) in the Total column (U.S. (192), China (483)); entered as a positive number. [B] Operating tables in Items 1, 2 and 7 print production only in Boe (682,429 net Boe, 1,870 Boe/d for 2007), with no oil line, so the reserve roll-forward Production line is used per rule 6. Printed in parentheses as a deduction; entered as 675. Gas production 31 MMcf.
- 结论：[ ] 一致  [ ] 不一致，说明：

### P-05 CLAYTON WILLIAMS ENERGY INC /DE 10-K 2007-12-31
- 链接：https://www.sec.gov/Archives/edgar/data/880115/000088011508000004/cwei10k123107.htm
- 原文位置：Item 7 MD&A, Supplemental Information
- 原文：`Average Daily Production: | Oil (Bbls): | Total | 6,351 | 5,948 | 6,186`
- 标注：Average Daily Production: Oil (Bbls): Total = 6,351 桶/日；口径 产量；不含 NGL；折合日均 6,351 桶
- 备注：[A] Daily average taken under rule 4. The annual total is printed as 'Oil (MBbls) | 2,318 | 2,171 | 2,258' in Item 2 (Volumes, Prices and Production Costs) and again in the Item 7 Supplemental Information table. Natural gas liquids are on their own lines (222 MBbls; 608 Bbls per day) and are left out. The daily table also prints oil by area (Permian Basin, North Louisiana, South Louisiana, Austin Chalk (Trend), Other) above the total. [B] Annual total also printed: Oil (MBbls) 2,318 for 2007 (Item 2 Volumes, Prices and Production Costs). NGLs printed separately and excluded.
- 结论：[ ] 一致  [ ] 不一致，说明：

### P-06 QEP RESOURCES, INC. 10-K 2009-12-31（不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1108827/000110882710000002/qmr10k4q2009.htm
- 原文位置：Items 1 and 2 Business and Properties, Exploration and Production, Production
- 原文：`Questar E&P | Volumes produced and sold | Oil and NGL (MMbbl) | 3.5 | 3.3 | 3.0 // Cost-of-Service | Volumes produced | Oil and NGL (MMbbl) | 0.4 | 0.4 | 0.4`
- 标注：Questar E&P - Volumes produced and sold - Oil and NGL (MMbbl) = 3.5 百万桶（全年）；Cost-of-Service - Volumes produced - Oil and NGL (MMbbl) = 0.4 百万桶（全年）；口径 产量；含 NGL；折合日均 10,685 桶
- 不确定原因：[A] Whether the Cost-of-Service (Wexpro) volumes belong in the company figure is not settled by the rules: Wexpro is a subsidiary and sells its crude oil at market prices, but it produces under the Wexpro Agreement for the affiliate Questar Gas and the filing reports it apart from Questar E&P with no total. Entered both blocks as components under rule 2.
- 备注：[A] Filer is Questar Market Resources, Inc. The table is introduced as 'net production volumes'. Oil and NGL are printed only as one figure. No company total is printed: Questar E&P and Cost-of-Service (Wexpro) are separate blocks, entered as two components. The MD&A operating statistics and the reserve roll-forwards print the same figures (3.5 for Questar E&P; 0.4 for cost-of-service). [B] Net production table prints oil and NGL only as one figure, by segment (Questar E&P and Wexpro cost-of-service) with no company total; both entered as components. Reserve roll-forwards print the same 3.5 and 0.4 production lines.
- 结论：[ ] 一致  [ ] 不一致，说明：

### P-07 SILVERBOW RESOURCES, INC. 10-K 2013-12-31
- 链接：https://www.sec.gov/Archives/edgar/data/351817/000035181714000009/a2013-10k.htm
- 原文位置：Item 7 MD&A, Revenues, table of oil and gas sales by quarter
- 原文：`Production Volume | Oil | (MBbl) | 2013 | Total | 3,926 | 2,320 | 31.9 | 11,746 | $103.42 | $31.39 | $3.32`
- 标注：Production Volume - Oil (MBbl) - 2013 Total = 3,926 千桶（全年）；口径 产量；不含 NGL；折合日均 10,756 桶
- 备注：[A] Two operating tables print the same oil figure. Item 2 Properties prints it under 'Net Sales Volume' ('Oil (MBbls) | 3,926 | 3,774 | 3,865', all fields, continuing operations); the MD&A quarterly table prints it under 'Production Volume' (2013 Total 3,926 MBbl). Rule 5 (production before sales) decides for the MD&A table. NGLs are on their own line (2,320 MBbl) and left out. The reserve roll-forward prints Production of 3,926,323 Bbls of oil for 2013. Continuing operations only (New Zealand discontinued since 2007). [B] MD&A table is headed 'Production Volume'; Item 2 table prints the same 3,926 MBbls as 'Net Sales Volume: Oil (MBbls)' for continuing operations. Reserve roll-forward Production line prints oil 3,926,323 Bbls. NGLs printed on their own line and left out. The glossary says condensate is used synonymously with oil.
- 结论：[ ] 一致  [ ] 不一致，说明：

### P-08 CRIMSON EXPLORATION INC. 10-K 2012-12-31（不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/813779/000081377913000005/form10k.htm
- 原文位置：Item 7 MD&A, Results of Operations, Production
- 原文：`Sales volumes: | Crude oil (Bbl) | 753,980 | 396,760 | 357,220 | 90.0%`
- 标注：Sales volumes: Crude oil (Bbl) = 753,980 桶（全年）；口径 销量；不含 NGL；折合日均 2,060 桶
- 不确定原因：[B] Measure: the operating table labels the row 'Sales volumes' under a 'Production' heading; entered as production because the heading, the text and the reserve roll-forward production line all agree with the figure.
- 备注：[A] Item 2 "Production, Price and Cost History" refers to Item 7. The Item 7 table sits under the heading "Production" and labels the rows "Sales volumes"; entered as sales. Natural gas liquids (300,435 Bbl) are on their own line and left out. The reserve roll-forward in the supplemental information prints Production (754) MBbls for crude oil in 2012, consistent with the operating table. [B] Operating table sits under the heading 'Production' but its rows are labelled 'Sales volumes'; the text below calls the same totals production ('Production was approximately 14.1 Bcfe in 2012'). The reserve roll-forward prints 'Production (754)' MBbls of crude oil for 2012, consistent. NGLs (300,435 Bbl) printed on their own line and excluded. All production in the United States.
- 结论：[ ] 一致  [ ] 不一致，说明：

### P-09 CONTANGO OIL & GAS CO 10-K 2013-12-31（不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1071993/000107199314000005/mcf-20131231x10k.htm
- 原文位置：Item 7 MD&A, Results of Operations, Six Months Ended December 31, 2013 Compared to Six Months Ended December 31, 2012
- 原文：`Daily Production: | Oil and condensate (thousand barrels per day) | Total oil and condensate | 3.6 | 1.1 | 114%`
- 标注：Daily Production: Oil and condensate (thousand barrels per day) - Total oil and condensate = 3.6 千桶/日；口径 产量；不含 NGL；折合日均 3,600 桶
- 不确定原因：[A] The filing is a transition report covering six months (July 1 to December 31, 2013), not a twelve-month fiscal year (rule 10). Also the printed daily total of 3.6 thousand barrels per day does not match the printed six-month total of 425 thousand barrels over 184 days (about 2.3); the daily total looks like the sum of field rates, with the fields acquired in the October 1, 2013 merger averaged over the December quarter only. I entered the daily figure under rule 4. [B] Filing covers a six-month transition period, not a twelve-month fiscal year (rule 10); the printed daily total mixes 184-day and 92-day averages, so it differs from 425 MBbl over 184 days.
- 备注：[A] The same table prints the period total under the heading 'Annual Production: Oil and condensate (thousand barrels)': Total oil and condensate 425 for the six months ended December 31, 2013; the reserve roll-forward also prints Production (425) MBbls. The table is stated to be from continuing operations. Natural gas liquids are on their own lines and left out. MD&A text repeats 'net oil production increased from 1,100 barrels per day to 3,600 barrels per day' for the six months. [B] Transition-period 10-K covering July 1 to December 31, 2013 (fiscal year changed from June 30 to December 31). Same table prints 'Annual Production' Total oil and condensate 425 thousand barrels for the six months. Crimson (merged October 1, 2013) fields are averaged over 92 days and Contango's offshore fields over 184 days (Item 1 footnote), so the 3.6 daily total sums rates over different day bases. NGLs on separate lines, excluded. Continuing operations only.
- 结论：[ ] 一致  [ ] 不一致，说明：

### P-10 NOBLE ENERGY INC 10-K 2011-12-31（不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/72207/000114036112006454/form10k.htm
- 原文位置：Items 1 and 2 Business and Properties, Sales Volumes, Price and Cost Data
- 原文：`Sales Volumes | Crude Oil & Condensate MBbl/d | Year Ended December 31, 2011 | Total Consolidated Operations | 64 | 811 | 15 | 100.93 | 3.04 | 48.35 | 5.07 | Equity Investee (3) | 2 | - | 5 | 108.76 | - | 72.71 | Total | 66 | 811 | 20 | 101.13 | 3.04 | 54.84`
- 标注：Sales Volumes – Crude Oil & Condensate MBbl/d – Total = 66 千桶/日；口径 销量；不含 NGL；折合日均 66,000 桶
- 不确定原因：[B] Rule 5 (production before sales) and rule 6 (operating table first) pull apart: the only production figure is the reserve roll-forward line, which includes NGLs and is in MMBbls; the operating table with oil alone prints sales. Used the operating-table sales total. The crude column also includes some LPG from the Alba plant per footnotes, and the total includes the equity investee.
- 备注：[A] The filing prints sales volumes, not production volumes, in its operating tables. The Total line (66 MBbl/d) is Total Consolidated Operations (64) plus Equity Investee (2); footnote (3) says the equity investee volumes are sales of condensate and LPG from the LPG plant in Equatorial Guinea, with the condensate in the crude oil column and the LPG in the NGLs column. NGLs are a separate column and are left out. The same figures are printed in Item 7 (average daily sales volumes: Total Consolidated Operations 64, Equity Investees 2, Total 66); Item 6 prints Consolidated Crude Oil Sales (MBbl/d) 64. The reserve roll-forward prints production only for crude oil, condensate and NGLs combined. [B] Operating tables (Items 1-2 and MD&A) print only sales volumes by product; same figures in both. The printed Total (66 MBbl/d) includes the equity investee line (2 MBbl/d; footnote: sales of condensate and LPG from the Alba LPG plant); consolidated operations alone are 64 MBbl/d. Footnote (2) says LPG plant volumes are included in the crude oil information for Alba. The reserve roll-forward prints Production only for 'Crude Oil, Condensate and NGLs (MMBbls)': (32) total for 2011.
- 结论：[ ] 一致  [ ] 不一致，说明：

### P-11 NORTHERN OIL & GAS, INC. 10-K 2011-12-31
- 链接：https://www.sec.gov/Archives/edgar/data/1104485/000110448512000011/form10k_12312011.htm
- 原文位置：Item 7 MD&A, Results of Operations (production table)
- 原文：`Average daily production(1) | Crude oil (Bbl) | 4,910 | 2,328 | 752`
- 标注：Average daily production(1) – Crude oil (Bbl) = 4,910 桶/日；口径 产量；不含 NGL；折合日均 4,910 桶
- 备注：[A] Daily average taken under rule 4. The annual total is printed in the same table as 'Production(1) | Crude oil (Bbl) | 1,791,979 | 849,845 | 274,328' and in Item 2 as 'Net Production: Crude Oil (Bbl) | 1,791,979'. Footnote (1): 'Represents volumes produced.' NGLs are grouped with natural gas in Mcf ('Natural gas and NGL (Mcf)'), not with crude oil. [B] Annual total also printed: Crude oil (Bbl) 1,791,979 for 2011 (MD&A table and Item 2 Production History 'Net Production'). Footnote (1): represents volumes produced. NGLs grouped with natural gas in Mcf, not with oil.
- 结论：[ ] 一致  [ ] 不一致，说明：

### P-12 HESS CORP 10-K 2011-12-31
- 链接：https://www.sec.gov/Archives/edgar/data/4447/000119312512081827/d270298d10k.htm
- 原文位置：Items 1 and 2 Business and Properties, Exploration and Production, worldwide production table
- 原文：`Crude oil (thousands of barrels per day) | Total | 249 | 289 | 279`
- 标注：Crude oil (thousands of barrels per day) - Total = 249 千桶/日；口径 产量；不含 NGL；折合日均 249,000 桶
- 备注：[A] Natural gas liquids are printed on their own lines (total 17) and left out. The MD&A table of 'net daily worldwide production' prints the same crude oil total (249, in thousands of barrels per day). The Item 1 and 2 table is headed 'Worldwide crude oil, natural gas liquids and natural gas production'; the word 'net' appears in the MD&A caption. [B] NGLs printed separately (Total 17 thousand b/d) and excluded. MD&A 'net daily worldwide production' table prints the same crude oil Total 249.
- 结论：[ ] 一致  [ ] 不一致，说明：

### P-13 Montage Resources Corp 10-K 2018-12-31
- 链接：https://www.sec.gov/Archives/edgar/data/1600470/000156459019008021/mr-10k_20181231.htm
- 原文位置：Item 2 Properties, Production and Price History
- 原文：`Average daily production volumes(1): | Oil (Bbls/d) | 6,515 | 4,445 | 3,672`
- 标注：Average daily production volumes: Oil (Bbls/d) = 6,515 桶/日；口径 产量；不含 NGL；折合日均 6,515 桶
- 备注：[A] Table introduced as 'net production of natural gas, NGLs and oil'. The same table prints the annual total 'Oil (MBbls) | 2,378.0 | 1,622.4 | 1,343.8'; the daily average is entered under rule 4. NGLs are on their own line (9,598 Bbls/d) and left out. MD&A prints the same oil figures (2,378.0 Mbbls; 6,515 Bbls/d). The filing does not print condensate separately from oil. [B] Table introduced as net production of natural gas, NGLs and oil. Annual total printed as Oil (MBbls) 2,378.0 in the same table and in MD&A; reserve roll-forward Production line prints 2,377.8 MBbls. NGLs on their own line, left out. Fiscal year precedes the BRMR Merger (closed 2019-02-28).
- 结论：[ ] 一致  [ ] 不一致，说明：

### P-14 EARTHSTONE ENERGY INC 10-K 2022-12-31
- 链接：https://www.sec.gov/Archives/edgar/data/10254/000001025423000058/este-20221231.htm
- 原文位置：Item 2 Properties, Net Oil, Natural Gas and Natural Gas Liquid Production, Average Price and Average Production Cost
- 原文：`Sales Volumes: | Oil (MBbl) | 11,866 | 4,381 | 3,180`
- 标注：Sales Volumes: Oil (MBbl) = 11,866 千桶（全年）；口径 销量；不含 NGL；折合日均 32,510 桶
- 备注：[A] The table is introduced as "net quantities of oil, natural gas and natural gas liquids produced and sold" and labels the rows "Sales Volumes"; entered as sales. Natural gas liquids (7,599 MBbl) are on their own line and left out. Item 7 Results of Operations prints the same figure (Sales volumes: Oil (MBbl) 11,866). No daily oil figure is printed (only Boe per day). [B] Table captioned 'The consolidated net quantities of oil, natural gas and natural gas liquids produced and sold by us'; row block headed 'Sales Volumes'. Same figure in MD&A Results of Operations and in the reserve roll-forward 'Production (11,866)'. Only Boe per day printed as a daily figure (78,167), so the annual oil total is used. NGLs (7,599 MBbl) on their own line, excluded. Area breakdown tables below sum to the total and are not used.
- 结论：[ ] 一致  [ ] 不一致，说明：

### P-15 TETRA TECHNOLOGIES INC 10-K 2017-12-31（不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/844965/000084496518000004/tti2017123110k.htm
- 标注：有产量但年报没有单独印出原油数字
- 依据：No production volume of any kind is printed. Item 1: "Since the sales of its proved reserves, Maritech’s remaining oil and gas reserves and production were negligible." Item 7A: "Prior to the disposal of Maritech in March 2018, we were exposed to the commodity price risk associated with Maritech’s oil and natural gas production on its remaining properties. Due to the minimal amount of production, such commodity price risk exposure is not significant." Note R (Supplemental Oil and Gas Disclosures) prints only dollar results: "Oil and gas sales revenues | 538 | 751 | 2,438" (in thousands) and states that reserve quantities "have not been presented, as such information is immaterial".
- 不确定原因：[A] Rule 12 does not cleanly settle this. The filing says Maritech had minimal 'oil and natural gas production' and prints no volumes, which I read as not_disclosed. It could also be read as no_oil_production: the company says the 2011-2012 property sales 'essentially removed us from the oil and gas exploration and production business', and the filing never says whether the remaining production included crude oil as opposed to natural gas only. [B] Choice between not_disclosed and no_oil_production: the filing says the company is essentially out of E&P but still had negligible oil and gas production and revenue, with no volume printed.
- 备注：[A] TETRA is an oil and gas services company. Its Maritech segment still had a small amount of oil and natural gas production in 2017 (oil and gas sales revenues of $538 thousand) but the filing prints no barrels, Mcf, or equivalent volumes, and no reserve quantity roll-forward. [B] Company is an oilfield services firm; the oil and gas segment (Maritech) was sold March 1, 2018.
- 结论：[ ] 一致  [ ] 不一致，说明：

### P-16 Coterra Energy Inc. 10-K 2021-12-31（不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/858470/000085847022000009/cog-20211231.htm
- 原文位置：Items 1 and 2 Business and Properties, Production, Sales Price and Production Costs
- 原文：`Year Ended December 31, | 2021(1) | 2020 | 2019 | Production Volumes | Oil (Mbbl) | 8,150 | — | — | Average Daily Production Volumes | Oil (Mbbl) | 89 | — | — // footnote: (1)On October 1, 2021, we completed the Merger. The production information presented in this table includes Cimarex production for the period subsequent to that date and not Cimarex production for the entire year.`
- 标注：Average Daily Production Volumes – Oil (Mbbl) = 89 千桶/日；口径 产量；不含 NGL；折合日均 89,000 桶
- 不确定原因：[A] The two printed figures do not describe the same thing. Oil production began with the merger on October 1, 2021 (footnote 1), and the printed daily average of 89 Mbbl matches the annual total of 8,150 Mbbl spread over the 92 days after the merger, not over the fiscal year; over 365 days the annual total is about 22 Mbbl per day. Rule 4 says to enter the daily average, so 89 is entered, but for a fiscal-year figure the annual total of 8,150 Mbbl may be the right one. The case also resembles rule 10 (a year in which the production covers fewer than twelve months). [B] The daily figure (89 Mbbl/d) appears to be averaged over the post-merger days only (8,150 / 89 is about 92 days), not over the fiscal year, so daily and annual give very different full-year rates (about 22 Mbbl/d from the total). Entered the daily figure per rule 4; the year is effectively a partial period for oil (rule 10).
- 备注：[A] The table prints both an annual total, Production Volumes Oil (Mbbl) 8,150, and a daily average, Average Daily Production Volumes Oil (Mbbl) 89. Under rule 4 the daily average is entered. The reserve roll-forward prints Production (8,150) Mbbl of oil for 2021, the same as the annual total. NGL is a separate line (7,104 Mbbl; 77 daily) and is left out. The company had no oil production line in 2020 or 2019 (printed as a dash). [B] Same table prints Production Volumes Oil (Mbbl) 8,150 for 2021 (annual total); daily entered per rule 4. Oil appears only after the October 1, 2021 Cimarex merger; 2020 and 2019 show no oil.
- 结论：[ ] 一致  [ ] 不一致，说明：

### P-17 Extraction Oil & Gas, Inc. 10-K 2020-12-31（不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1655020/000165502021000118/xog-20201231.htm
- 原文位置：Item 7 MD&A, Historical Results of Operations and Operating Expenses (operating data table)
- 原文：`Oil sales (Bbl/d) | 34,270 | 42,291`
- 标注：Oil sales (Bbl/d) = 34,270 桶/日；口径 销量；不含 NGL；折合日均 34,270 桶
- 不确定原因：[A] Only the `measure` field is in doubt, not the number. Rule 6 points to the operating table, which prints oil volumes as 'sales'; rule 5 says to use production volumes if the filing prints them, and the reserve roll-forward does print a 'Production' line with the same oil figure. I entered measure = sales from the operating table. [B] Rule 5 (production before sales) and rule 6 (operating table before reserve roll-forward) point to different sources: operating table gives sales only, roll-forward gives production. Chose the operating table's daily sales; the two give the same annual volume.
- 备注：[A] Daily average taken under rule 4. Annual total printed in the same table as 'Oil sales (MBbl) | 12,543 | 15,436' and in the Item 7 'Sales Volumes' table as 'Oil (MBbl) | 12,543 | 15,436'. NGL is on its own lines (7,945 MBbl; 21,708 Bbl/d) and is left out. The operating tables label all volumes as sales. The reserve roll-forward in the supplemental oil and gas information prints 'Production | (12,543)' in the Crude Oil Mbbls column, the same figure as annual oil sales, and Item 1 calls the BOE/d sales figure 'average net daily production'. The whole fiscal year 2020 falls in the predecessor period (emergence from Chapter 11 on January 20, 2021), so there is no split year. [B] Operating tables print only sales volumes: Oil sales (MBbl) 12,543 for 2020 (MD&A Sales Volumes and Results of Operations). The reserve roll-forward (Note 19) prints a Production line of (12,543) Mbbls crude oil for 2020, equal to the sales figure. NGLs printed separately and excluded. Company emerged from Chapter 11 on January 20, 2021, after the fiscal year; 2020 is a full twelve-month period.
- 结论：[ ] 一致  [ ] 不一致，说明：

### P-18 California Resources Corp 10-K 2020-12-31（不确定）
- 链接：https://www.sec.gov/Archives/edgar/data/1609253/000160925321000047/crc-20201231.htm
- 原文位置：Items 1 and 2 Business and Properties, Operations, Production, Price and Cost History
- 原文：`Successor November 1, 2020 - December 31, 2020 | Predecessor January 1, 2020 - October 31, 2020 | Combined Year Ended December 31, 2020 | Year Ended December 31, 2019 | Year Ended December 31, 2018 // Average daily production | Oil (MBbl/d) | 63 | 70 | 69 | 80 | 82`
- 标注：Average daily production - Oil (MBbl/d) = 69 千桶/日；口径 产量；不含 NGL；折合日均 69,000 桶
- 不确定原因：[A] Fiscal year split into predecessor and successor periods (rule 10). The parts are printed only as daily averages (63 and 70 MBbl/d), which cannot be added as components, so the printed Combined-year daily average (69 MBbl/d) is entered as the single component instead of one component per part. [B] Predecessor/successor split (rule 10). Parts are daily averages over different lengths, so entering them as components would be summed by code to a wrong annual rate; entered the printed Combined 2020 full-year figure instead.
- 备注：[A] Fresh start accounting at October 31, 2020 splits the fiscal year: the table prints Successor (November 1 - December 31, 2020) 63 MBbl/d, Predecessor (January 1 - October 31, 2020) 70 MBbl/d, and a Combined year column 69 MBbl/d. NGLs are on their own line (13) and left out. The MD&A table of average net production by basin prints the same oil totals (63 | 70 | 69) under 'Oil (MBbl/d) | Total'. The filing describes these as average net production volumes. [B] Fiscal 2020 split into Predecessor (Jan 1 - Oct 31, 2020: 70 MBbl/d) and Successor (Nov 1 - Dec 31, 2020: 63 MBbl/d) after emergence from Chapter 11; the filing also prints a Combined 2020 column (69 MBbl/d). Item 2 Production, Price and Cost History prints the same figures. NGLs on their own line, excluded.
- 结论：[ ] 一致  [ ] 不一致，说明：

