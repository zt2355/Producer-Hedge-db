# Data Quality Log

One entry per issue: symptom, root cause, how it was detected, size, and how the pipeline
handles it. Entries are appended, never rewritten.

## DQ-01 · Submissions API acceptance time is not UTC (2026-10-11)

- **Symptom**: `acceptanceDateTime` in `data.sec.gov/submissions` is labelled `Z`, but it runs
  one Eastern-time offset ahead of true UTC (+4h under EDT, +5h under EST).
- **Detection**: compared against `ACCEPTANCE-DATETIME` in the filing header and against the
  Reg S-T 17:30 ET filing-date rule. Read as UTC, many filings would be accepted after 20:00 ET
  yet carry same-day filing dates.
- **Size**: all 204 Devon/Diamondback/EOG 10-Q/10-K filings since 2009 (122 at +4h, 82 at +5h).
- **Handling**: acceptance time is read from the filing header (`edgar.acceptance_et`) and
  asserted against the filing date (`pit.check_acceptance`; `scripts/audit_acceptance.py`).
  A 10-minute grace window after 17:30 covers submission-to-acceptance lag (2 filings).

## DQ-02 · Hedge volume units drop "per day" (2026-10-11)

- **Symptom**: hedge tables print volumes in Bbls/d, but the XBRL unit is `utr:bbl`. Some
  filers instead tag period totals (Diamondback 2017/2020, e.g., 1,840,000 bbl).
- **Detection**: probe of Devon, Diamondback, EOG 10-Qs, 2013–2026 (`scripts/probe_xbrl_history.py`),
  checked against the HTML table headers.
- **Handling**: the per-day vs total basis is taken from the table header, never from `unitRef`.

## DQ-03 · Mislabelled price units (2026-10-11)

- **Symptom**: Devon tags some $/bbl prices with unit `iso4217:USD/dvn:Customer`; EOG tags a
  natural gas swap price ($/MMBtu) with `USD/bbl`.
- **Handling**: units come from table headers; `unitRef` is a cross-check only.

## DQ-04 · Settlement period, instrument, and index live only in member names (2026-10-11)

- **Symptom**: Devon encodes everything in one member
  (`NYMEXWestTexasIntermediateThreeWayPriceCollarsOilQ3-Q42026Member`); Diamondback and EOG use
  separate axes but relative years (`DerivativeSettlementYearOneMember`). Concept names change
  over time (`DerivativeNonmonetaryNotionalAmount` in 2013, `...Volume`/`...EnergyMeasure` later).
- **Handling**: the LLM maps members plus table context to schema fields; relative years are
  resolved against the filing's period end. This is the main target of the gold standard.

## DQ-05 · Closed, offsetting, and subsequent-event positions in hedge tables (2026-10-11)

- **Symptom**: EOG tables include closed (`...ClosedMember`) and offsetting contracts;
  Diamondback 2017 tags hedges entered after period end (`SubsequentEventMember`).
- **Handling**: `status` and `subsequent_event` fields; such rows are never summed into open
  positions.

## DQ-06 · Company-level XBRL facts unusable for screening (2026-10-14)

- **Symptom**: while ranking the candidate pool:
  - `srt:ProvedDevelopedAndUndevelopedReservesProduction` (crude oil member, single dimension)
    was found for only 21 of 40 companies, and scales were wrong in both directions
    (Diamondback 181,462,000 tagged `MBbls`, i.e., barrels mislabelled as thousands; small
    gas producers looked like 100,000+ bbl/d after a magnitude "correction");
  - crude oil revenue by product dimension was found for about 17 of 40 companies, with at
    least one implausible value (California Resources $0.09B);
  - EOG, Occidental, Permian Resources, Matador, and SM Energy appeared to have no reserves
    production fact at all under the single-dimension filter.
- **Root cause**: varying member names, extra dimensions (geography), and unit errors.
- **Handling**: screening uses only non-dimensional revenue (XBRL frames) and the 2026-06-30
  10-Q filter; production for ranking is read by hand from 10-K text with citations
  (PREREG.md §2).
- **Lesson for extraction**: cross-company comparability of dimensional XBRL is poor even for
  standard concepts; the hedge pipeline must not assume consistent members or units.

## DQ-07 · Candidate-pool screen silently dropped two large producers (2026-11-13)

- **Symptom**: a review one month after the pilot list was fixed found APA Corp and
  ConocoPhillips absent from `universe/candidates_2026-10-14.csv`.
- **Root cause**:
  - APA tags total revenue with a company-extension concept (`apa:RevenuesAndOther`,
    $9.22B for 2025), so it has no CY2025 value under any of the four us-gaap revenue concepts
    queried through XBRL frames and failed the revenue floor without a message;
  - ConocoPhillips is classified under SIC 2911 (petroleum refining) although it has had no
    refining since 2012; PREREG §2 treated SIC 2911 as "integrated majors".
- **Check for further omissions** (`scripts/audit_universe.py`, output
  `universe/audit_2026-11-13.csv`): screening on `us-gaap:Assets` (CY2025Q4I ≥ $2B) instead of
  revenue finds no other SIC 1311 filer outside the pool except Coterra (no 2026-06-30 10-Q,
  already noted in Appendix A). Of the 15 large SIC 2911 filers, ConocoPhillips is the only
  independent producer; the rest are integrated majors (Exxon Mobil and its holding company,
  Chevron), refiners or fuel distributors, and one conglomerate.
- **Not checked**: producers filed under SIC codes other than 1311 and 2911. The E&P-specific
  XBRL concepts that could support a SIC-free sweep are tagged by too few filers (41 and 23
  for the two capitalized-cost concepts; DQ-06).
- **Handling**: PREREG Appendix D.
- **Lesson**: a screen that depends on a tag must report how many entities had no value, and
  the large ones among them must be looked at by hand. Same failure class as DQ-06.

## DQ-08 · Positions printed outside the financial statements carry no XBRL tags (2026-11-13)

- **Symptom**: dev XBRL coverage is 100% for Diamondback, Chord, Permian Resources, and Devon,
  but Continental's FY2024 10-K has 1 of 6 labelled numbers among hedge facts (2 among all
  facts), and its 2025-06-30 10-Q has 8 of 14 among hedge facts although all 14 are tagged.
- **Root cause**:
  - the 10-K prints its post-period-end contracts only in MD&A; XBRL tagging covers the
    financial statements and notes, not MD&A, so those numbers have no tag at all;
  - in the 10-Q some hedge numbers are tagged with concepts or dimensions that the current
    `xbrl.hedge_facts` filter does not recognise.
- **Handling**: the pipeline cannot rely on XBRL alone. Each extracted number records whether
  it came from a tagged fact or from the HTML text, and the share is reported. The hedge-fact
  filter is to be widened on dev filings only.

## DQ-09 · Put spread printed with the short put above the floor; zero-valued placeholder tags (2026-11-15)

- **Where**: Diamondback 10-Qs for 2026-03-31 and 2026-06-30 (dev company, non-gold filings),
  found when the frozen pipeline was run on all dev-company filings in the pilot window.
- **Symptom**: one row, "Jul.–Sep. 2026, Put Spread, 15,000 Bbls/d, WTI Cushing", prints Floor
  Price $50.00 and Short Put Price $55.00. `schema.validate` reports "sold put must be below
  purchased put". The XBRL tags agree with the print (`DerivativeFloorPrice` 50,
  `DerivativeShortPutPrice` 55), so this is how the filer reports it, not a reading error.
- **Handling**: the row is kept as printed (`floor_price` 50, `sub_floor_price` 55); the
  extractor flags it uncertain by itself. The validation message is recorded per filing in
  `output/filings_*.csv` and the row is not dropped. Users should treat the price ordering
  rule as a warning, not a filter.
- **Related**: Diamondback tags a zero for price columns that do not apply to a row (printed
  "$—"). The reconciliation gate counts these as `zero`, not as unexplained facts.

## DQ-10 · Natural gas volumes tagged with crude sold-call members (2026-11-20)

- **Where**: California Resources 10-Qs for 2025-06-30 and 2025-09-30 (five facts each).
- **Symptom**: the reconciliation gate lists `DerivativeNonmonetaryNotionalAmountEnergyMeasure`
  facts with members such as `SoldCallsCrudeOilQ12026Member` and values (20,350; 13,250; …)
  that match no extracted crude row.
- **Root cause**: filer tagging error. The values are the MMBtu-per-day volumes of the SoCal
  Border natural gas swaps printed in the next table; the crude sold calls print 35,000 bbl/d.
  The extracted rows agree with the printed crude table.
- **Handling**: none in the data; the facts stay listed as unexplained in `output/filings.csv`.
  It is a reason not to build the database from XBRL tags alone.

## DQ-11 · Fixed price of counterparty swap options not always in `swap_price` (2026-11-20)

- **Where**: Crescent Energy, all eight filings in the window (16 swap-option rows).
- **Symptom**: for rows labelled `swaption_or_extendable` that are options on swaps, the
  extractor put the printed fixed price in `swap_price` in 6 rows and only in `notes` in 10.
  Two of the 10 are the two test-set errors (PREREG Appendix L). The reconciliation gate flags
  every one of them (17 unexplained price facts across five filings).
- **Root cause**: the data dictionary says of this instrument "none fixed; describe in notes",
  which leaves the field open. This is a pipeline weakness, not a filing problem.
- **Handling**: rows are released as extracted. Volume, period, index, and instrument are
  right; read the price from `notes` or `source_quote` when `swap_price` is empty. These rows
  are excluded from the aggregate tables and figures. The rule will be fixed in the next
  prompt version and measured on filings accepted after 2026-11-20.

## DQ-12 · Volume tagged in millions of barrels (2026-11-20)

- **Where**: SM Energy 10-Q for 2024-09-30, one subsequent-event swap ("1.9 MMBbl").
- **Symptom**: one unexplained fact with value 1.9; the extracted row has 1,900,000 barrels.
- **Root cause**: the gate compares values up to a factor of 1,000, not 1,000,000.
- **Handling**: listed as unexplained; the row is correct as printed.

## DQ-13 · Hedges disclosed as totals only: zero rows does not mean unhedged (2026-11-20)

- **Where**: Diversified Energy (all three filings in the window) and Expand Energy (six of
  eight), found in the coverage extension (PREREG Appendix N).
- **Symptom**: the filing's derivative note prints crude derivatives only as a notional volume
  and a fair value per instrument type (Diversified at 2026-06-30: oil swaps 33,585 MBbl,
  three-way collars 3,291 MBbl, sold calls 1,335 MBbl), with no prices and no settlement
  periods. The extractor returns no rows, as the protocol requires, and says why in its notes.
  The reconciliation gate lists the tagged volumes as unexplained.
- **Why it matters**: in `hedge_positions.csv` such a company looks the same as one with no
  hedges. Diversified's swap book is not small.
- **Handling**: `filings.csv` carries the extractor's notes and evidence for every filing. A
  filing with `rows` = 0 and `facts_unexplained` > 0 has tagged crude derivatives that the
  position table does not show. The second figure labels such companies instead of showing 0%.
  Recovering these books needs another source (earnings releases, investor presentations).

## DQ-14 · Northern Oil & Gas: collars with unequal put and call volumes; two tables at different granularity (2026-11-20)

- **Where**: Northern Oil & Gas, all eight filings (214 rows, the largest new filer).
- **Symptom 1**: collars print a put (floor) volume and a larger call (ceiling) volume. The
  schema has one volume per row. The extractor enters the floor volume, records the ceiling
  volume in `notes`, and flags the row uncertain; this accounts for most of the 173 uncertain
  rows in the database.
- **Symptom 2**: Item 3 / 7A prints swaps and collars by quarter, the notes print the same
  positions by year. Following the finest-granularity rule the extractor labels the quarters
  and skips the annual lines, so the annual volumes and prices tagged in the notes show up as
  unexplained facts (about 70), although nothing is missing.
- **Symptom 3**: propane swaps are tagged with members named after the price reporter
  (`OPISSwapsMember`; Gulfport: `MontBelvieuC3…`), which the gate's crude/non-crude regular
  expression does not recognise (62 facts across the two filers). They are NGL and correctly
  not extracted.
- **Handling**: none in the data. The gate was built on six companies and over-reports on new
  filers; each group above was checked against the filing text. Sold-call volume in excess of
  the put volume is not represented as a separate row.

## DQ-15 · Old 10-Qs that hold hedges but do not print them (2026-12-08)

- **Where**: Devon 10-Q for 2008-06-30, found in the history probe (PREREG Appendix Q).
- **Symptom**: the filing shows a $46 million liability for oil price collars and unrealised
  losses on them, but no volume or price. Item 3 says the terms are in the 2007 Form 10-K/A.
  The extractor returns no rows and says so in its notes.
- **Why it matters**: a quarterly panel built from 10-Qs alone will show gaps for filers that
  disclosed positions once a year and referred back to the annual report. Same reading problem
  as DQ-13: no rows, yet hedged.
- **Handling**: none yet. A backfill must include every 10-K and 10-K/A, and the panel needs a
  flag for "positions held, terms not printed in this filing".

## DQ-16 · Acceptance after 17:30 with a same-day filing date (2026-12-08)

- **Where**: Apache 10-Q for 2020-06-30, accepted 2020-07-30 18:46:27 ET, SEC filing date
  2020-07-30. The only one of the 254 filings processed so far (230 in the database, 24 in the probe) that fails `pit.check_acceptance`.
- **Symptom**: the assertion expects a filing accepted after 17:30 ET to carry the next business
  day as its filing date.
- **Root cause** (established 2026-12-19): EDGAR stopped accepting filings on the afternoon of
  2020-07-30 and the SEC kept that day's filing date for what came in once it resumed. Evidence
  from every 10-Q and 10-K with that filing date (`scripts/audit_filing_day.py`,
  `results/filing_day_audit.csv`): of 167, one was accepted between 14:00 and 17:00 and 81
  between 17:33 and 19:17, Apache among them. The first filing dated 2020-07-31 was accepted at
  19:20:19 on the 30th, so the cutoff that day sat between 19:17 and 19:20. On three comparison
  days (2020-07-29, 2020-07-31, 2020-08-06; 1,137 filings) the latest same-day acceptance was
  17:32:06 and nothing was accepted after 18:00. A registrant's 8-K of the same week states that
  "technical issues" on EDGAR delayed the acceptance of its filing of July 30
  (accession 0001193125-20-207185). No SEC notice for the day was found.
- **What it means for point-in-time use**: nothing changes. The panel is keyed on the
  acceptance time, 18:46:27 ET, which is when the filing became public. The filing date is used
  only to validate the time zone, and the market-wide pattern validates it here: an error of an
  hour or more would not put 81 acceptances in a block ending at 19:17 with the next day's
  filings starting at 19:20.
- **Handling**: the assertion and the acceptance time stay as they are; the row keeps its
  `fail` status in the probe output. In a backfill, each filing that fails the assertion is run
  through the same audit of its filing day. A failure counts as explained only if the day shows
  this pattern (a gap in acceptances followed by a block after 17:30 with the same filing date);
  anything else stops the run.

## DQ-17 · EDGAR report date equal to the filing date on some 10-Ks (2026-12-19)

- **Where**: 15 annual reports of pool companies filed from 2006 on, among them Southwestern
  Energy (filed 2006-03-06, 2007-03-01, 2012-02-28, 2018-03-01), Helix Energy Solutions
  (CIK 866829; 2014-02-21, 2015-02-18), Abraxas, Clayton Williams, Northern Oil & Gas, Geokinetics, Regency,
  Vanguard Natural Resources, Pioneer Southwest and Earthstone.
- **Symptom**: the `reportDate` field of the EDGAR submissions feed holds the filing date, or a
  date a few days before it, instead of the fiscal year end. A rule that takes the fiscal year
  from that field puts the report one year late: Southwestern's 10-K for fiscal 2005 was read as
  the one for 2006, and the real 2006 report was then hidden behind the 2007 one.
- **Found by**: checking, for every pool company-year, that the 10-K was filed between 20 and
  250 days after its period end.
- **Effect on the draft pool of the same day**: six company-years were missing (Clayton Williams
  2009, Geokinetics 2008, Helix 2013, Pioneer Southwest 2010, Southwestern 2011 and 2017) and
  two rows pointed at the report of the year before (Southwestern 2006, Helix 2014). The pool goes from 1,681 to 1,687
  company-years; the 217 companies are the same.
- **Handling**: a report date less than 15 days before the filing date is treated as missing.
  The fiscal year is then the year of the latest fiscal year end before the filing date, using
  the month and day most common among that company's other annual reports (`fiscal_year` and
  `usual_year_end` in `scripts/universe_by_year.py`, with tests). The pool files of 2026-12-19
  were rebuilt with the corrected rule.

## DQ-18 · More filings accepted after 17:30 with a same-day date; one with no acceptance time (2026-12-19)

- **Where**: the 1,687 annual reports of the pool, each run through `pit.check_acceptance`
  (`scripts/size_annual_reports.py`, `results/annual_report_sizes.csv`). 1,681 pass. Five fail
  and one has no acceptance time.

  | Filer, fiscal year | Accepted (ET) | Filing date |
  |---|---|---|
  | Patterson-UTI, 2010 | 2011-02-14 19:24:05 | 2011-02-14 |
  | Constellation Energy Partners (now Evolve Transition), 2010 | 2011-02-25 17:41:06 | 2011-02-25 |
  | Pioneer Southwest, 2010 | 2011-02-25 17:41:09 | 2011-02-25 |
  | Comstock Resources, 2015 | 2016-02-26 17:55:30 | 2016-02-26 |
  | Magnolia Oil & Gas (then a blank check company), 2017 | 2018-02-14 18:10:05 | 2018-02-14 |

- **What the filing days look like** (`scripts/audit_filing_day.py`, all 10-Qs and 10-Ks with
  that filing date, `results/filing_day_audit.csv`):

  | Filing date | 10-Q and 10-K | Accepted 14:00–17:00 | Accepted that day after 17:30 | Latest that day |
  |---|---|---|---|---|
  | 2011-02-14 | 361 | 92 | 154 | 19:28:01 |
  | 2011-02-25 | 384 | 182 | 15 | 17:41:58 |
  | 2016-02-26 | 430 | 153 | 46 | 18:06:35 |
  | 2018-02-14 | 185 | 58 | 24 | 18:16:43 |

  None of the four shows the pattern of DQ-16, an afternoon with almost nothing accepted. They
  are busy days in the annual-report season on which many filings carry that day's date and an
  acceptance time after 17:30: between 15 and 154, against 0 to 4 on the three ordinary days
  audited for DQ-16. Each failing filing was accepted before the last of them. The likely
  reading, not checked against any SEC notice: the filing date follows when a submission
  arrived and the acceptance stamp comes when EDGAR finished processing it, which ran behind on
  these days, by up to two hours on 2011-02-14.
- **What it means for point-in-time use**: nothing changes for these filings. The panel uses
  the acceptance time. A time-zone error would shift every filing of a company, and each of
  these companies has all its other annual reports passing.
- **The rule of DQ-16 was too narrow.** It said a failure is explained only by a gap in
  acceptances followed by a block. Under that wording these five are unexplained and a backfill
  would stop. Proposed replacement, written after seeing these days and before any backfill
  run: a failure is explained if at least 10 other 10-Qs and 10-Ks with the same filing date
  were accepted after 17:30 that day and the failing filing was accepted no later than the last
  of them. All five, and the Apache filing of DQ-16, meet it. Anything else still stops the run.
  `pit.py` is unchanged and the five keep their `fail` status.
- **No acceptance time**: Ultra Petroleum's 10-K for 2008 (accession 0000950129-09-000482,
  filed 2009-02-23). The `ACCEPTANCE-DATETIME` field is empty in the EDGAR header and in the
  full submission file, and the index page shows 00:00:00. Proposed handling: where EDGAR has
  no acceptance time, the filing counts as public from the end of its filing date, 23:59:59 ET,
  and the row is marked as timed by date only.
- **Adopted 2026-12-20** (PREREG Appendix Z), with a third condition: the filer has other
  reports in the run and all of them pass. The rule is in
  `scripts/explain_acceptance_failures.py`; its verdicts are in
  `results/acceptance_failures.csv`: five explained, one timed by date only, none unexplained.

## DQ-19 · Annual reports with no HTML tables (2026-12-20)

- **Where**: ConocoPhillips' 10-Ks for fiscal 2019, 2020 and 2021 (three of the 1,509 kept
  annual reports).
- **Symptom**: the linearised text has no table rows at all. The documents are laid out with
  positioned blocks, not `<table>` elements, so every cell of a table comes out as a line of
  its own: a row label, then each number on the next lines.
- **Found by**: counting table rows in the text of every kept annual report
  (`results/annual_report_sizes.csv`, column `main_table_rows`) while testing the excerpt rule
  for the production reader.
- **What it means**: the frozen extractor has not been run on this layout, and the "@n" column
  markers it relies on are absent. Whether these three filings print crude positions has not
  been checked. The production excerpt rule treats every line of such a filing as a table row
  and widens its window (`cqlhedge.production.excerpt`).
- **Handling**: none yet. The three filings are flagged here; their extraction, when run, is
  read by hand against the filing.

## DQ-20 · Plain-text annual reports with SGML table tags lose their column layout (2026-12-20)

- **Where**: the three plain-text (`.txt`) annual reports among the kept ones, all for fiscal
  2006: Meridian Resource, Pioneer Natural Resources, and Swift Energy (later SilverBow).
- **Symptom**: `llm.filing_text` passes a plain-text filing through line by line only if it
  holds no `<html>`, `<table>` or `<td>` tag (Appendix Q). These three mark their tables with
  the old SGML `<TABLE>` tag, so they go through the HTML lineariser, which collapses white
  space. A filing of 5,500 to 12,300 lines becomes 49 to 99 very long lines, and the columns of
  its space-aligned tables run together.
- **Found by**: the same count as DQ-19, and line counts of the stored text against the raw
  file.
- **What it means**: the numbers are all still there and in reading order, but the layout that
  tells a reader which number sits under which heading is gone.
- **Correction to Appendices Q and R.** They say the one plain-text filing of the history probe
  (Pioneer's 10-Q for 2006-06-30) was passed through line by line. It was not: it carries the
  same tag, and its 4,037 lines reached the extractor as 49. The cached response of that run
  has the request hash of the collapsed text (`443f7380288b9a62`), recomputed on 2026-12-20.
  The results reported for it stand as results on collapsed text: 16 rows returned, and the
  four of them drawn for the author's check C were all correct. So the extractor has read one
  such filing well, and the pass-through branch of `llm.filing_text` has never run on a real
  filing. `llm.py` is frozen and unchanged.
- **Handling**: none yet. Options for the backfill, to be decided before these three are run:
  pass the raw lines to the extractor through its `text` argument, which changes the input and
  not the prompt, or read the three by hand. Either way their rows are checked against the
  filing. The old-filing gold sample (Appendix AA) does not contain this layout.

## DQ-21 · Old filings that print hedge volumes per month (2026-12-20)

- **Where**: three of the 18 annual reports in the old-filing gold sample (fiscal 2007, 2012
  and 2013), as reported by both labellers of each filing.
- **Symptom**: the position table gives a volume per month. `volume_basis` allows `per_day`
  and `total` only, and the labelling rules, written from filings of 2024 to 2026, say to
  transcribe and not to compute. Neither value fits without arithmetic.
- **What the labellers did**: each of the six, independently, entered the monthly volume times
  the number of months as a total and flagged every such row uncertain, as ground rule 4 asks.
  The two labellers of each filing arrived at the same rows.
- **What it means**: the frozen extractor has no rule for this either. If it enters the monthly
  figure as a total, the row's volume is wrong by the number of months. This was known before
  the gold sample is opened and is one of the things the opening will measure; results are
  reported with and without these three filings.
- **Handling**: none before opening. The rules are quoted by the frozen prompt and are not
  changed.

## DQ-22 · Filing dates moved back after acceptance (2026-12-20)

- **Where**: four quarterly reports of three registrants among the 1,932 reports listed for the
  2015 to 2022 window (Appendix AC). Periods ending 2016-03-31, 2019-09-30 (two) and 2020-06-30.
- **Symptom**: `pit.check_acceptance` fails. Three were accepted at 18:18, 19:00 and 20:20 ET
  and carry that day as filing date; one was accepted at 08:56 ET and carries the day before.
  They do not meet the rule of Appendix Z: on the two 2019 days no other 10-Q or 10-K dated
  that day was accepted after 17:30, on the 2016 day none was accepted later than this one, and
  the fourth is the other kind of failure, which the rule does not cover.
- **What EDGAR shows**: in three of the four headers the date of filing-date change is later
  than the filing date, by 3, 5 and 13 days; an ordinary filing has the two equal. For the two
  2019 reports and the 2020 one, the daily index of the following day lists the report under
  that following day, which is the date the 17:30 rule expects; the submissions list and the
  header now carry the earlier date. For the 2016 report the following day's index already
  carries the earlier date. The 2020 report is dated 2020-07-30, the day of the EDGAR outage of
  DQ-16. The plain reading is that the filer asked for and got an earlier filing date after
  the fact. The acceptance time is not in doubt: the same registrants' other reports in the
  window, 25 or more each, pass.
- **Handling**: none yet. The panel uses the acceptance time, which is the later of the two in
  all four. The rule for failed checks is not changed; under it these four stop a run, and the
  author decides before the full window is extracted. A candidate addition, written after
  seeing them: accept a failure when the header's date of filing-date change is later than the
  filing date. It would cover three of the four.
- **Also here**: the layout of DQ-19 (no HTML tables, one cell per line) occurs in nine reports
  of this window, six of them quarterly.

## DQ-23 · Offsetting positions counted as hedged in the aggregate (2026-12-20)

- **Where**: the aggregates of `scripts/build_database.py` (hedge book over the next 12 months,
  and total barrels by settlement year). Found in the first run on 2022 reports (Appendix AD):
  one report shows a quarter of swaps and an equal volume of contracts entered to offset them.
- **Symptom**: the rows are right, one `open` and one `offsetting` for the same period. The
  aggregate keeps rows with `status` `open` and drops the rest, so the offset volume is counted
  as hedged when the net exposure is zero. In that report it is 87,000 barrels a day for one
  quarter.
- **Reach**: `output/hedge_positions.csv` has no `offsetting` row, so the published aggregates
  and figures are not affected. The 2022 run has nine such rows in two reports.
- **Handling**: none yet. Proposed: subtract `offsetting` rows from `open` rows of the same
  instrument class and settlement period before aggregating. To be decided by the author before
  the full window is aggregated; the position rows themselves do not change.
