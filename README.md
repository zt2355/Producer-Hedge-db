# Producer Hedge Database (pilot)

A public, point-in-time database of U.S. crude oil producers' hedge positions, extracted from
SEC 10-Q and 10-K filings with an LLM and checked against a hand-verified gold standard.

**Pilot v0.1 (2026-11-20):** 14 producers, eight quarters (period ends 2024-09-30 to
2026-06-30), 114 filings, 857 disclosed positions. Public data only (EDGAR).

Author: Zhucheng Tong. Rules, pass lines, and every deviation are in [PREREG.md](PREREG.md),
frozen on 2026-10-14 and extended only by dated appendices.

## What the data look like

![Open crude price hedges by instrument](figures/hedge_book_by_instrument.png)

Price hedges open at each quarter end, averaged over the following 12 months, thousand bbl/d,
summed over the 14 companies:

| Quarter end | Swaps | Two-way collars | Three-way collars | Puts and put spreads | Total |
|---|---|---|---|---|---|
| 2024-09-30 | 166 | 141 | 46 | 192 | 545 |
| 2024-12-31 | 179 | 153 | 63 | 199 | 593 |
| 2025-03-31 | 195 | 205 | 57 | 211 | 667 |
| 2025-06-30 | 199 | 174 | 89 | 210 | 672 |
| 2025-09-30 | 179 | 121 | 114 | 222 | 635 |
| 2025-12-31 | 221 | 83 | 156 | 181 | 641 |
| 2026-03-31 | 339 | 226 | 189 | 236 | 990 |
| 2026-06-30 | 293 | 224 | 151 | 213 | 881 |

![Share of production hedged](figures/hedge_ratio_latest.png)

Both figures count outright price protection only: swaps, collars, three-way collars, purchased
puts and put spreads on a single price index, open at the period end. Basis swaps, roll swaps,
separately listed sold calls, and counterparty swap options are in the database but not in
these totals (`scripts/build_database.py` states the rule). The denominator of the second
figure is 2025 crude production, so a company that grew by acquisition in 2026 (SM Energy)
looks more hedged than it is. ConocoPhillips, EOG, and APA disclose no crude price hedges.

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

What these numbers do and do not show:

- **The baseline comparison is uninformative on test.** The baseline reads instrument and
  settlement period from XBRL member names with regular expressions written on the six dev
  companies. On the eight test companies it returns no usable row. That is a finding about
  member-name rules (they do not transfer across filers), not a measure of how much better the
  LLM is. Read the absolute figure, 94/96.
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
Across all 114 filings it flags 28: 17 of the Crescent prices above, 10 natural gas volumes a
filer tagged as crude sold calls, and 1 volume tagged in millions of barrels.

## Files

| File | Content |
|---|---|
| `output/hedge_positions.csv` | One row per disclosed position. Fields in [docs/data_dictionary.md](docs/data_dictionary.md), plus `accepted_et`, `source_quote`, `uncertain`, and how many of the row's numbers a tagged fact confirms |
| `output/filings.csv` | One row per filing: SEC acceptance time (ET), row count, validation messages, reconciliation counts |
| `output/hedge_book_next12m.csv` | Company × quarter end × instrument category, the aggregate behind the figures |
| `results/test_result.json`, `results/dev_result.json` | Evaluation output with commit and prompt hash |
| `gold/` | Gold labels, the author's review sheets, labelling access log |
| `docs/data_quality_log.md` | Filing and pipeline problems found, with cause and handling |

**Point in time.** A filing is public from `accepted_et`, read from the filing header and
asserted against the SEC filing date. A panel as of date *t* may use only rows with
`accepted_et` ≤ *t*. Amendments are separate filings; nothing is overwritten.

**Known issues.** Rows are released as extracted. `uncertain` marks rows the extractor itself
doubted (54 of 857), with the reason. See DQ-09 (a put spread printed with the short put above
the floor) and DQ-11 (swap-option prices).

## Method

1. Each filing's primary document is linearised to plain text; table cells keep their column
   index so numbers can be aligned with headers.
2. The whole text goes to `claude-opus-5-5` in one request with the data dictionary and the
   labelling rules, and comes back as schema-constrained JSON. Volumes and prices are
   transcribed as printed; conversion to bbl/d is done in code.
3. Rows are validated, then reconciled against the filing's XBRL facts.
4. Raw responses are cached; evaluation reads only the cache. The model takes no temperature
   setting, so repeatability was measured instead: three independent runs on dev were identical.

The prompt was not tuned: the first version scored 112/112 on dev and was frozen.

## Reproduce

```bash
pip install anthropic matplotlib pytest
python3 -m pytest tests -q                      # includes a check that test labels match their seal
python3 scripts/evaluate.py rule                # rule baseline on dev (needs SEC_USER_AGENT)
python3 scripts/run_window.py dev --list        # filings and token estimate, no model calls
```

Set `SEC_USER_AGENT="Your Name your@email"` (SEC rejects requests without a contact) and, for
extraction, `ANTHROPIC_API_KEY`, as environment variables or in `.env.local`. Re-extracting all
114 filings costs about $55 (about $0.47 per filing); the whole project, with three dev runs,
cost $67.

## Layout

- `src/cqlhedge/`: EDGAR download, text linearisation, XBRL parsing, schema and validation,
  LLM extraction, rule baseline, matching, reconciliation, point-in-time checks
- `scripts/`: universe construction, gold tooling, evaluation, window runs, database, figures
- `prompts/`: the extraction prompt
- `gold/`, `universe/`, `docs/`, `results/`, `output/`, `figures/`, `tests/`

## Next

More producers and a longer history (which needs a dated universe and a merger map), the fix
for swap-option prices measured on new filings, gas and NGL positions, and deltas for
comparison with swap-dealer positioning in the CFTC data.
