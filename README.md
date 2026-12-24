# Producer Hedge Database (pilot)

A public, point-in-time database of U.S. crude oil producers' hedge positions, extracted from
SEC 10-Q and 10-K filings with an LLM and checked against a hand-verified gold standard.

**Pilot v0.2 (2026-11-20):** 29 producers, eight quarters (period ends 2024-09-30 to
2026-06-30), 230 filings, 1,255 disclosed positions; 19 of the 29 disclose position-level
crude hedges. Public data only (EDGAR). Accuracy was measured on 14 of the companies; the
other 15 were added afterwards with the same frozen pipeline (see *Coverage*).

Author: Zhucheng Tong. Rules, pass lines, and every deviation are in [PREREG.md](PREREG.md),
frozen on 2026-10-14 and extended only by dated appendices.

## What the data look like

![Open crude price hedges by instrument](figures/hedge_book_by_instrument.png)

Price hedges open at each quarter end, averaged over the following 12 months, thousand bbl/d,
summed over the 29 companies:

| Quarter end | Swaps | Two-way collars | Three-way collars | Puts and put spreads | Total |
|---|---|---|---|---|---|
| 2024-09-30 | 229 | 168 | 52 | 193 | 643 |
| 2024-12-31 | 249 | 186 | 63 | 199 | 695 |
| 2025-03-31 | 254 | 234 | 61 | 211 | 759 |
| 2025-06-30 | 251 | 214 | 95 | 210 | 770 |
| 2025-09-30 | 233 | 158 | 120 | 222 | 733 |
| 2025-12-31 | 273 | 116 | 161 | 181 | 732 |
| 2026-03-31 | 385 | 262 | 201 | 236 | 1,084 |
| 2026-06-30 | 326 | 254 | 166 | 213 | 958 |

![Share of production hedged](figures/hedge_ratio_latest.png)

Both figures count outright price protection only: swaps, collars, three-way collars, purchased
puts and put spreads on a single price index, open at the period end. Basis swaps, roll swaps,
separately listed sold calls, and counterparty swap options are in the database but not in
these totals (`scripts/build_database.py` states the rule).

Before reading either figure as producer behaviour:

- **The series is not like-for-like.** The company list is fixed as of 2026, so an acquirer's
  book includes the target's hedges from the quarter of the deal. SM Energy's jump in 2026 Q1
  is the Civitas merger. Diversified enters only when it starts filing 10-Qs.
- **A company with zero rows may still hedge.** Diversified and Expand hold crude derivatives
  but print only totals and fair values, without prices or periods, so no position can be
  written ([DQ-13](docs/data_quality_log.md)). Their volumes are absent from the first figure.
- **The denominator of the second figure is 2025 crude production**, which includes non-U.S.
  barrels for Occidental, ConocoPhillips, APA, and Kosmos and excludes acquired production.
  It shows producers with at least 20 kb/d of crude.

## The same book in total barrels, by year of settlement

![Open crude price hedges by year of settlement](figures/hedge_book_by_settlement_year.png)

The first figure averages over the next 12 months. This one counts every barrel still to settle
after the quarter end, however far out, and splits it by the calendar year in which it settles.
Million barrels, same positions and same 29 companies:

| Quarter end | 2024 | 2025 | 2026 | 2027 | 2028 or later | Total |
|---|---|---|---|---|---|---|
| 2024-09-30 | 92 | 172 | 28 | 5 | 4 | 301 |
| 2024-12-31 | 0 | 254 | 46 | 9 | 1 | 309 |
| 2025-03-31 | 0 | 257 | 67 | 5 | 1 | 330 |
| 2025-06-30 | 0 | 192 | 163 | 21 | 1 | 377 |
| 2025-09-30 | 0 | 99 | 210 | 25 | 1 | 334 |
| 2025-12-31 | 0 | 0 | 267 | 36 | 3 | 307 |
| 2026-03-31 | 0 | 0 | 362 | 118 | 17 | 497 |
| 2026-06-30 | 0 | 0 | 252 | 173 | 19 | 444 |

A year's block grows while producers add hedges for it and shrinks once that year is under way,
because settled months drop out. At a December quarter end the current year is gone, so the
nearest block is the whole of the next year: 254 million barrels at 2024-12-31 is the 695
thousand bbl/d of the first table times 365. The caveats above apply here too; the 2026 Q1
jump includes the Civitas merger.

## Accuracy

Measured on a gold standard labelled before the extractor was run. Companies are split into
dev and test; test filings are also later in time. The test set was opened once.
A row is *fully correct* only if every evaluated field matches: instrument, index, settlement
start and end, volume, volume basis, each price, deferred premium, status, subsequent-event flag.

| | Filings | Gold rows | LLM fully correct | Rule baseline fully correct |
|---|---|---|---|---|
| Dev (6 companies) | 12 | 112 | 112 (three identical runs) | 66 |
| Test (8 companies) | 16 | 96 | 94 | 0 |

On test: recall 96/96, no spurious rows, all five filings without crude hedges returned empty.
The pre-registered pass lines (fully-correct rate at least 0.95, error at most half the
baseline's) are met.

How to read these numbers:

- **The baseline comparison is uninformative on test.** The baseline reads instrument and
  settlement period from XBRL member names with regular expressions written on the six dev
  companies. On the eight test companies it returns no usable row. Member-name rules do not
  transfer across filers, and a ratio against a baseline of zero says nothing about the LLM.
  Read the absolute figure, 94/96.
- **The two errors** are counterparty swap options in one Crescent 10-K: the fixed price was
  written to `notes` instead of `swap_price`. The same weakness recurs in Crescent's other
  filings ([DQ-11](docs/data_quality_log.md)).
- **Labels and extractor are not independent.** Labels were drafted by Claude models reading
  the same text under the same rules (test: two models independently, identical output; one of
  them is the extractor model). The independent evidence is the author's check against the
  original filings: 70 rows (28 dev, 42 test, including every row a labeller flagged as
  uncertain) and 11 whole-filing conclusions, with no disagreement. 54 test rows and 84 dev
  rows were not checked by a human.
- **Small and concentrated.** 86 of the 96 test rows come from three companies. No confidence
  interval is reported.
- **Scope.** Large producers and recent filings only. Smaller filers and pre-2024 filings are
  untested.

A label-free check runs on every filing: each crude hedge fact tagged in XBRL must equal a
number in some extracted row. On the test set it flagged two facts, exactly the two errors.
Across the 114 filings of the 14 measured companies it flags 28: 17 of the Crescent prices
above, 10 natural gas volumes a filer tagged as crude sold calls, and 1 volume tagged in
millions of barrels.

## Coverage

After the test set was opened, the same pipeline (unchanged prompt and model) was run on the
15 other producers of the candidate pool: 116 filings, 398 rows, most of them from Northern
Oil & Gas, Kosmos, Mach, and Talos; seven gas-weighted producers return no crude rows. There
are no gold labels for these companies. What is known about their rows:

- No row failed conversion or validation.
- The XBRL check flags 184 facts. Read against the filings, they are annual totals where the
  extractor used a quarterly table, NGL swaps the check mistakes for crude, swap-option prices
  left in `notes`, and the totals-only disclosures above. The check was written on six
  companies and over-reports on new ones.
- Two checks by the author, made directly against the filings with no model-written label in
  between ([PREREG.md](PREREG.md), Appendices N and P):
  - **Precision:** of 30 rows drawn at random from the 15 added companies, 29 were correct in
    every field. The one miss is a swap-option price left in `notes` (DQ-11). The draw follows
    row counts, so 21 of the 30 rows are Northern's.
  - **Recall:** four filings (two from the measured set, two from the added companies) were
    read from scratch and every crude position table counted, without looking at any output.
    All four agree with the extracted rows, 38 rows in all. Nothing missed, nothing extra.
    Four filings is a small sample.

## Files

| File | Content |
|---|---|
| `output/hedge_positions.csv` | One row per disclosed position. Fields in [docs/data_dictionary.md](docs/data_dictionary.md), plus `accepted_et`, `source_quote`, `uncertain`, and how many of the row's numbers a tagged fact confirms |
| `output/filings.csv` | One row per filing: URL, SEC acceptance time (ET), row count, validation messages, reconciliation counts, and the extractor's notes on the filing (why it has no rows, which table it used) |
| `output/hedge_book_next12m.csv` | Company × quarter end × instrument category, the aggregate behind the first two figures |
| `output/hedge_book_by_settlement_year.csv` | Company × quarter end × settlement year, total barrels still to settle; behind the third figure |
| `results/test_result.json`, `results/dev_result.json` | Evaluation output with commit and prompt hash |
| `gold/` | Gold labels, the author's review sheets, labelling access log |
| `docs/data_quality_log.md` | Filing and pipeline problems found, with cause and handling |

**Point in time.** A filing is public from `accepted_et`, read from the filing header and
asserted against the SEC filing date. A panel as of date *t* may use only rows with
`accepted_et` ≤ *t*. Amendments are separate filings; nothing is overwritten.

**Known issues.** Rows are released as extracted. `uncertain` marks rows the extractor itself
doubted (173 of 1,255, mostly Northern's collars), with the reason. See DQ-09 (a put spread
printed with the short put above the floor), DQ-11 (swap-option prices), DQ-13 (totals-only
disclosure), and DQ-14 (collars with unequal put and call volumes: the row carries the put
volume).

## Method

1. Each filing's primary document is linearised to plain text; table cells keep their column
   index so numbers can be aligned with headers.
2. The whole text goes to `claude-opus-5-5` in one request with the data dictionary and the
   labelling rules, and comes back as schema-constrained JSON. Volumes and prices are
   transcribed as printed; conversion to bbl/d is done in code.
3. Rows are validated, then reconciled against the filing's XBRL facts.
4. Raw responses are cached in `data/llm_cache/` (254 files, in this repository); evaluation
   reads only the cache. The model takes no temperature setting, so repeatability was measured
   instead: three independent runs on dev were identical.

The prompt was not tuned: the first version scored 112/112 on dev and was frozen.

## Reproduce

```bash
pip install anthropic matplotlib pytest
python3 -m pytest tests -q                      # includes a check that test labels match their seal
python3 scripts/evaluate.py rule                # rule baseline on dev (needs SEC_USER_AGENT)
python3 scripts/evaluate.py llm                 # LLM extraction on dev, from the cached responses
python3 scripts/run_window.py dev               # rebuild output/*_dev.csv from the cache (also: pool; test --unsealed)
python3 scripts/build_database.py && python3 scripts/make_figures.py
```

With the cache in place none of these calls the model or needs an API key; they do download
the filings from EDGAR. The outputs in `output/` are reproduced byte for byte.

Set `SEC_USER_AGENT="Your Name your@email"` (SEC rejects requests without a contact) and, for
extraction, `ANTHROPIC_API_KEY`, as environment variables or in `.env.local`. Extraction costs
about $0.46 per filing; the whole project (254 calls, including three dev runs) cost $120.

## Layout

- `src/cqlhedge/`: EDGAR download, text linearisation, XBRL parsing, schema and validation,
  LLM extraction, rule baseline, matching, reconciliation, point-in-time checks
- `scripts/`: universe construction, gold tooling, evaluation, window runs, database, figures
- `prompts/`: the extraction prompt, and the prompt of the production reader
- `gold/`, `universe/`, `docs/`, `results/`, `output/`, `figures/`, `tests/`

## Next

The first stretch of history to be read is now fixed: quarterly and annual reports for periods
ending 2015-12-31 to 2022-06-30, for a given list of companies, so that the result can be set
against an industry survey of those years that was shared privately. The survey, its numbers
and its company list are not in this repository. What is: the list of our own filings by
quarter (1,932 reports from 93 registrants, each fetched, timed and sized,
`results/window_inventory_summary.csv`), the cost estimate, and the rules of the comparison,
written before any of those filings is read (PREREG Appendix AC). One quarter has been run
as a first check, the 48 reports for the period ending 2022-06-30: of 240 company-quarters,
208 agree with the survey, and none of the 32 that differ was traced to an extraction error
(Appendices AD to AF; most of the 32 trace to earnings releases, which the survey appears to
have used and the 10-Q does not repeat). Earlier years come after.

The wider plan is unchanged. A longer history comes first. It needs a dated universe and a merger map so that totals are
like-for-like. A first draft of both is in `universe/pool_*_2026-12-19.csv` (PREREG Appendix X):
a wide pool of filers by fiscal year from 2006, and for those that stopped reporting, the other
party named in their merger filings. Each of the 217 companies has since been reviewed
(`universe/pool_company_review_2026-12-19.csv`, Appendices Y and Z): non-producers and subsidiaries that
file alongside a parent are marked, and every one of the 1,687 annual reports has been fetched,
checked for its acceptance time and sized. It is not yet cut down to crude producers; that needs
production read from each 10-K, and a separate reader for that number is defined and costed but
not yet run (Appendix AB, `docs/production_protocol.md`). Before any backfill the frozen pipeline
is to be measured on old filings: 18 annual reports for fiscal 2007 to 2022, drawn at random and
labelled twice, wait for the author's check and are then opened once, with nine more held in
reserve (Appendix AA). Then: the fix for swap-option prices, measured on new filings; a second volume
field for asymmetric collars; a source for companies that disclose totals only; gas and NGL
positions; and deltas, for comparison with swap-dealer positioning in the CFTC data.
