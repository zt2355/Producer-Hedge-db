# 核对 C：2006、2008 年老申报的抽取行（PREREG 附录 Q）

2006 和 2008 年的 6 份申报共抽取 60 行，按种子 20261208 随机抽 10 行。
做法同前：点开链接，按"原文位置"和"原文"找到那一行，逐项核对"抽取"，在结论处打勾。

## 一、没有抽出任何行的申报（请确认是否确实没有原油头寸表）

### CF-01 DEVON ENERGY CORP/DE 10-Q 2006-06-30
- 链接：https://www.sec.gov/Archives/edgar/data/1090012/000095013406014735/d38312e10vq.htm
- 抽取器的说明：No crude oil derivative position table in this filing. MD&A states all commodity hedges expired prior to the beginning of 2006. The 2005 hedge settlements (5,000 bbl/d U.S. and 3,000 bbl/d Canadian oil production, settled prior to original term) are historical, carry no prices, and are not open positions. Item 3 refers to the 2005 Form 10-K with no new position data. Derivatives mentioned are the option embedded in the Chevron exchangeable debentures (not a commodity hedge).
- 依据："The 2005 average sales prices per unit of production shown in the preceding tables include the effect of our hedging activities. All of our commodity hedges expired prior to the beginning of 2006."
- 结论：[ ] 同意  [ ] 不同意，说明：

### CF-02 DEVON ENERGY CORP/DE 10-Q 2008-06-30
- 链接：https://www.sec.gov/Archives/edgar/data/1090012/000095013408014511/d59054e10vq.htm
- 抽取器的说明：Devon held oil price collars at 2008-06-30: Note 3 shows a $46 million current liability, and MD&A shows unrealized losses. However, the filing prints no per-position volume or price for them. Item 3 says the key terms of the 2008 oil and gas swaps and collars are in the 2007 Form 10-K/A. The only volume-and-price table in this filing (Item 3) covers 2009 natural gas collars only, which are out of scope. The Item 7A/MD&A statement that 12% of estimated oil production is hedged has no prices. The July 2008 interest rate swaps are also out of scope. No crude rows were extracted.
- 依据：Item 3: "We also have various financial price collars to set minimum and maximum prices on a portion of our 2008 oil and gas production. The key terms to these 2008 price swaps and collars are included in Item 7A. 'Quantitative and Qualitative Disclosures about Market Risk' in our 2007 Annual Report on Form 10-K/A." Oil price collars appear only as fair values and gains or losses (Note 3, MD&A); the only position table (Item 3) is for 2009 gas price collars.
- 结论：[ ] 同意  [ ] 不同意，说明：

## 二、逐行核对

### C-01 APACHE CORP 10-Q 2006-06-30（第 2 行）
- 链接：https://www.sec.gov/Archives/edgar/data/6769/000095012906007725/h37926e10vq.htm
- 原文位置：Note 2 Hedging and Derivative Instruments
- 原文：`2006 | Oil Put Option | 772,800 | 28.00 | — // footnote: The natural gas and crude oil prices shown in the above table are based on the NYMEX index`
- 抽取：purchased_put / WTI / 2006-07 至 2006-12 / 772,800 桶（总量） / floor_price=28.0 / 状态 open / 期后事项：否
- 备注：The put is not stated as bought or sold, so it is treated as purchased per the ruling. Bare year 2006 is read as Jul-Dec 2006.
- 结论：[ ] 一致  [ ] 不一致，说明：

### C-02 APACHE CORP 10-Q 2008-06-30（第 1 行）
- 链接：https://www.sec.gov/Archives/edgar/data/6769/000095012908004404/h59342e10vq.htm
- 原文位置：Note 1 Derivative Instruments and Hedging Activity
- 原文：`Fixed-Price Swaps | 2009 | 368 | 67.95 | — | — | 9,321 | 63.39 | 80.14 // footnote: Crude oil prices primarily represent a weighted average of NYMEX WTI Cushing Index prices on contracts entered into on a per barrel (Bbl) basis.`
- 抽取：swap / WTI / 2009-01 至 2009-12 / 368,000 桶（总量） / swap_price=67.95 / 状态 open / 期后事项：否
- 结论：[ ] 一致  [ ] 不一致，说明：

### C-03 APACHE CORP 10-Q 2008-06-30（第 4 行）
- 链接：https://www.sec.gov/Archives/edgar/data/6769/000095012908004404/h59342e10vq.htm
- 原文位置：Note 1 Derivative Instruments and Hedging Activity
- 原文：`Fixed-Price Swaps | 2012 | 2,926 | 71.34 | 364 | 138.00 | 1,456 | 66.88 | 85.52 // footnote: Crude oil prices primarily represent a weighted average of NYMEX WTI Cushing Index prices on contracts entered into on a per barrel (Bbl) basis.`
- 抽取：swap / WTI / 2012-01 至 2012-12 / 2,926,000 桶（总量） / swap_price=71.34 / 状态 open / 期后事项：否
- 结论：[ ] 一致  [ ] 不一致，说明：

### C-04 PIONEER NATURAL RESOURCES CO 10-Q 2006-06-30（第 0 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1038357/000103835706000092/jun0610qclean.txt
- 原文位置：Note F Derivative Financial Instruments；Item 3
- 原文：`Average daily oil production hedged: | 2006 - Swap Contracts | Volume (Bbl)........................ 5,000 5,000 5,000 | Price per Bbl....................... $ 37.20 $ 37.20 $ 37.20`
- 抽取：swap / WTI / 2006-07 至 2006-09 / 5,000 桶/日 / swap_price=37.2 / 状态 open / 期后事项：否
- 备注：Third quarter column. Item 3 prints the 2006 annual: 5,000 Bbl/d at $37.20.
- 结论：[ ] 一致  [ ] 不一致，说明：

### C-05 PIONEER NATURAL RESOURCES CO 10-Q 2006-06-30（第 3 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1038357/000103835706000092/jun0610qclean.txt
- 原文位置：Note F Derivative Financial Instruments；Item 3
- 原文：`2006 - Collar Contracts | Volume (Bbl)........................ 6,500 6,500 6,500 | Price per Bbl....................... $41.92-$66.41 $ 41.92-$66.41 $41.92-$66.41`
- 抽取：two_way_collar / WTI / 2006-10 至 2006-12 / 6,500 桶/日 / floor_price=41.92，ceiling_price=66.41 / 状态 open / 期后事项：否
- 备注：Fourth quarter column.
- 结论：[ ] 一致  [ ] 不一致，说明：

### C-06 PIONEER NATURAL RESOURCES CO 10-Q 2006-06-30（第 12 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1038357/000103835706000092/jun0610qclean.txt
- 原文位置：Note F Derivative Financial Instruments；Item 3
- 原文：`2008 - Swap Contracts | Volume (Bbl)........................ 10,000 10,000 10,000 10,000 10,000 | Price per Bbl....................... $ 30.62 $ 30.62 $ 30.62 $ 30.62 $ 30.62`
- 抽取：swap / WTI / 2008-01 至 2008-03 / 10,000 桶/日 / swap_price=30.62 / 状态 open / 期后事项：否
- 结论：[ ] 一致  [ ] 不一致，说明：

### C-07 PIONEER NATURAL RESOURCES CO 10-Q 2006-06-30（第 14 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1038357/000103835706000092/jun0610qclean.txt
- 原文位置：Note F Derivative Financial Instruments；Item 3
- 原文：`2008 - Swap Contracts | Volume (Bbl)........................ 10,000 10,000 10,000 10,000 10,000 | Price per Bbl....................... $ 30.62 $ 30.62 $ 30.62 $ 30.62 $ 30.62`
- 抽取：swap / WTI / 2008-07 至 2008-09 / 10,000 桶/日 / swap_price=30.62 / 状态 open / 期后事项：否
- 结论：[ ] 一致  [ ] 不一致，说明：

### C-08 PIONEER NATURAL RESOURCES CO 10-Q 2008-06-30（第 7 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1038357/000103835708000034/pxdjun0810q.htm
- 原文位置：Note G Derivative Financial Instruments；Item 3
- 原文：`Fourth Quarter | 2009 Collar Contracts | Volume (Bbl) | 7,000 | 7,000 | 7,000 | 7,000 | 7,000 | Price per Bbl | 90.00-$159.04 | 90.00-$159.04 | 90.00-$159.04 | 90.00-$159.04 | 90.00-$159.04`
- 抽取：two_way_collar / WTI / 2009-10 至 2009-12 / 7,000 桶/日 / floor_price=90.0，ceiling_price=159.04 / 状态 open / 期后事项：否
- 结论：[ ] 一致  [ ] 不一致，说明：

### C-09 PIONEER NATURAL RESOURCES CO 10-Q 2008-06-30（第 17 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1038357/000103835708000034/pxdjun0810q.htm
- 原文位置：Note G Derivative Financial Instruments；Item 3
- 原文：`Second Quarter | 2010 Swap Contracts | Volume (Bbl) | 4,000 | 4,000 | 4,000 | 4,000 | 4,000 | Price per Bbl | 85.21 | 85.21 | 85.21 | 85.21 | 85.21`
- 抽取：swap / WTI / 2010-04 至 2010-06 / 4,000 桶/日 / swap_price=85.21 / 状态 open / 期后事项：否
- 结论：[ ] 一致  [ ] 不一致，说明：

### C-10 PIONEER NATURAL RESOURCES CO 10-Q 2008-06-30（第 21 行）
- 链接：https://www.sec.gov/Archives/edgar/data/1038357/000103835708000034/pxdjun0810q.htm
- 原文位置：Note G Derivative Financial Instruments；Item 3
- 原文：`Second Quarter | 2011 Collar Contracts | Volume (Bbl) | 2,000 | 2,000 | 2,000 | 2,000 | 2,000 | Price per Bbl | 115.00-$170.00 | 115.00-$170.00 | 115.00-$170.00 | 115.00-$170.00 | 115.00-$170.00`
- 抽取：two_way_collar / WTI / 2011-04 至 2011-06 / 2,000 桶/日 / floor_price=115.0，ceiling_price=170.0 / 状态 open / 期后事项：否
- 结论：[ ] 一致  [ ] 不一致，说明：

