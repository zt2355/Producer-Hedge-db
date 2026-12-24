# Pre-registration: Producer Hedge Database Pilot

Frozen: 2026-10-14. Changes after this date are made **only** as dated appendices at the end
of this file; the body is never edited.

## 1. Purpose

Build a point-in-time database of U.S. crude oil producers' open hedge positions from SEC
10-Q/10-K filings, using XBRL facts for numbers and an LLM to map each fact and its table
context to semantic fields. This pilot measures whether the extraction is accurate enough to
scale, against a rule-based baseline, on a gold standard labelled before extraction is run.

## 2. Universe and pilot sample

- **Candidate pool, automatic rules** (`scripts/build_universe.py`, output
  `universe/candidates_2026-10-14.csv`):
  1. EDGAR filers with SIC 1311 (Crude Petroleum & Natural Gas); integrated majors (SIC 2911)
     are therefore excluded;
  2. CY2025 revenue ≥ $1 billion (XBRL frames, maximum over four common revenue concepts);
  3. filed a 10-Q for the period ended 2026-06-30 (still a U.S. domestic filer, and the latest
     test-set quarter exists).
- **Manual exclusions, each with a recorded reason** (`universe/production_manual_2026-10-14.csv`):
  filers that do not own or operate producing oil and gas properties (refiners, midstream,
  services); and filers consolidated by another candidate (to avoid counting the same hedges
  twice).
- **Ranking**: full-year 2025 average net crude oil production including condensate,
  excluding NGLs, in bbl/d, read by hand from each FY2025 10-K with section, row label, and
  printed value recorded. XBRL was tried first and rejected: on 2026-10-14 the reserves
  roll-forward production fact was missing or mis-scaled for about half of the pool (see
  `docs/data_quality_log.md`). The author spot-checks the citations of the top 12 before the
  list is fixed (`scripts/rank_universe.py`).
- **Pilot sample**: the top 10 remaining candidates by 2025 crude production. Companies are
  not dropped for not hedging; a company with no crude hedges contributes empty outputs, which
  are evaluated (an empty filing must produce zero positions).
- **Pilot window**: every 10-Q and 10-K (and amendments) of the pilot companies with period
  end from 2024-09-30 to 2026-06-30, i.e., eight quarters.
- **Known limitation**: the pool is defined as of 2026; companies acquired before then
  (e.g., Pioneer, Marathon Oil, Endeavor) are absent. Extending history requires a dated
  universe and a CIK merger map.

## 3. Unit of observation and evaluated fields

One row = one disclosed open hedge position: company × filing × commodity × instrument ×
pricing index × settlement period. The pilot evaluates **crude oil (incl. condensate)
positions only**, including basis and roll swaps on crude. Gas and NGL rows may be extracted
but are not evaluated.

Evaluated fields:

| Field | Values / rule |
|---|---|
| `instrument` | swap, two_way_collar, three_way_collar, premium_collar, purchased_put, put_spread, sold_call, sold_put, basis_swap, roll_swap, swaption_or_extendable, other |
| `index` | normalized pricing index (e.g., WTI_NYMEX, WTI_CUSHING, WTI_MIDLAND, MEH, BRENT, WTI_BRENT_SPREAD) |
| `settle_start`, `settle_end` | first and last calendar month of the settlement period |
| `volume_bpd` | volume converted to bbl/d over the settlement period |
| `volume_basis` | per_day or total, as disclosed |
| `swap_price`, `floor_price`, `sub_floor_price`, `ceiling_price`, `differential` | $/bbl as disclosed; empty if not applicable |
| `deferred_premium` | $/bbl; empty if none |
| `status` | open, closed, offsetting |
| `subsequent_event` | true if entered after the period end and disclosed as a subsequent event |

## 4. Gold standard

- **Split by company and by time.** Pilot companies with at least one crude hedge in the
  pilot window are assigned to *dev* or *test* by a seeded shuffle (seed 20261014; dev gets the
  extra company if odd). Companies without crude hedges are split the same way.
- **Filings**:
  - dev: each dev company's 10-K for FY2024 and 10-Q for 2025-06-30;
  - test: each test company's 10-K for FY2025 and 10-Q for 2026-06-30.
  Test filings are later in time than dev filings and come from different companies.
- **Labelling**: positions are entered by reading the HTML hedge tables directly, without
  looking at XBRL-derived or pipeline outputs for that filing. Labels are written before the
  extraction pipeline is run on any gold filing. The labeller is Claude, which shares a model
  family with the extractor; this is disclosed, and the human check below is the safeguard.
- **Human check (blocking, not optional)**: the author verifies every row flagged uncertain
  plus a seeded random 30% of the remaining test rows (20% for dev). If the disagreement rate
  among verified test rows exceeds 5%, the author verifies all test rows. The disagreement
  rate is reported.
- **Sealing**: test labels are committed and their SHA-256 recorded in an appendix before the
  test set is opened.

## 5. Metrics and pass lines

- **Matching**: a predicted position matches a gold position if filing, `instrument`, `index`,
  `settle_start`, and `settle_end` agree. Numeric fields are correct if equal to the disclosed
  precision (prices within $0.005, volumes within 0.5 bbl/d).
- **Reported**: position recall and precision; per-field accuracy on matched positions; and the
  headline **fully-correct rate** FC = gold positions matched with every field correct ÷ all
  gold positions. Empty filings count as correct if no positions are predicted.
- **Baseline**: a rule-based mapper using only XBRL dimension member names, concept names, and
  regular expressions (no LLM).
- **Headline ratio**: (1 − FC_llm) / (1 − FC_rule). Below 1 means the LLM pipeline beats the
  baseline.
- **Pass lines** (set now): FC_llm ≥ 0.95 **and** ratio ≤ 0.5 on the test set.
- **Reconciliation gate**: every crude-hedge XBRL fact in a gold filing is either assigned to a
  row or listed as unmatched with a stated reason; unexplained unmatched facts must be zero.
- **Uncertainty**: raw counts are always reported. A bootstrap over filings is reported only
  after it passes a size test on synthetic data with a known answer. With about ten test
  filings, intervals will be wide; this is stated rather than hidden.

## 6. Procedure and selection discipline

1. All prompt, rule, and schema iteration uses dev filings only.
2. Before opening the test set, record in an appendix: code commit, prompt hash, model ID,
   rule-baseline commit, and test-label hash.
3. Run the test evaluation once with a script that writes results JSON with the commit hash.
4. Results are reported whether or not pass lines are met. A failed pass line is reported as
   a negative result, not re-tuned on test.
5. Any change after opening is evaluated on a fresh holdout (filings accepted after the test
   opening date, e.g., 2026Q3 10-Qs), never on the opened test set.

## 7. Reproducibility and point-in-time rules

- Acceptance time comes from the filing header (`ACCEPTANCE-DATETIME`, ET); each filing passes
  `pit.check_acceptance` against the SEC filing date. The submissions-API `acceptanceDateTime`
  is not used (it runs one ET offset ahead of true UTC).
- Amended filings are appended as new rows; original rows are never overwritten.
- LLM calls use temperature 0 and cached raw responses; a rerun from cache must reproduce the
  output table bit for bit. All iteration over sets is explicitly sorted.
- Every pipeline step logs its row count; a zero count is an error.

## Appendices

### Appendix A (2026-10-14): realised pilot list

Produced by `scripts/build_universe.py` → `scripts/rank_universe.py`; inputs and citations are in
`universe/candidates_2026-10-14.csv` and `universe/production_manual_2026-10-14.csv`.

- Automatic rules: 1,382 SIC 1311 filers → 32 with CY2025 revenue ≥ $1B → 31 with a
  2026-06-30 10-Q (Coterra dropped: acquired by Devon in 2026).
- Manual exclusions (4): Par Pacific (refiner), Hess Midstream (midstream), Atlas Energy
  Solutions (proppant/services), Viper Energy (consolidated by Diamondback as a VIE).
- Pilot (2025 net crude incl. condensate, bbl/d): 1 Occidental 728,000; 2 EOG 521,900;
  3 Diamondback 497,156; 4 Devon 389,000; 5 Continental 247,019; 6 Ovintiv 209,400;
  7 Permian Resources 181,819; 8 Chord 154,795; 9 Matador 119,723; 10 SM Energy 110,500.
  Next: 11 California Resources 109,000; 12 Crescent 104,000.
- Sensitivity notes (none changes pilot membership):
  - Ovintiv reports plant condensate under NGLs; crude only would be 142,700 (still rank 8).
  - Occidental, Crescent, and some gas producers report sales rather than production volumes.
  - The 10/11 boundary (SM 110.5 MBbl/d vs California Resources 109 MBbl/d, printed as an
    integer) was re-verified against the 10-K text in the main session.
- Pending before the list is final: author spot-check of the top-12 citations.

### Appendix B (2026-10-14): pilot list final; dev/test split

- The author spot-checked the citations of the top 12 against the 10-K text: all consistent.
  The pilot list in Appendix A is final.
- Operational definition of "company with at least one crude hedge" (§4), fixed before the
  split and using counts only: at least one crude-oil hedge XBRL fact (bbl unit, non-NGL member)
  in the 2026-06-30 10-Q (`crude_hedge_facts_latest_10q` in the candidates file). Occidental
  (1 fact) therefore counts as a hedger; EOG (0) is the only non-hedger.
- Split (`scripts/split_gold.py`, seed 20261014, output `gold/split.json`):
  - dev: Continental, Diamondback, Chord, Permian Resources, Devon (hedgers); EOG (non-hedger);
  - test: Occidental, Matador, SM Energy, Ovintiv (all hedgers).
- Consequence: the test set has no non-hedger, so the empty-output case is evaluated on dev
  only. This is a limitation of a single non-hedger, not a change of rule.
- Contamination check: before the split, only Devon, Diamondback, and EOG filings had been
  inspected (probe scripts; 2013–2023 Q2 10-Qs and 2026-06-30 10-Qs), none of them gold
  filings, and all three fell into dev. No test-company filing content has been viewed.
- Schema work (data dictionary) uses dev companies' non-gold filings only.

### Appendix C (2026-10-14): field clarifications (no change to evaluated fields or pass lines)

Set from dev companies' non-gold filings only; full rules in `docs/data_dictionary.md`.
- `instrument` describes the payoff structure only; the underlying goes in `index`
  (e.g., a WTI–Brent "basis put" is `purchased_put` with `index` = WTI_BRENT).
- `index`: NYMEX WTI and WTI Cushing are one value (`WTI`), being the same contract.
  The §3 examples `WTI_NYMEX`/`WTI_CUSHING` are merged; `MEH` is named `WTI_HOUSTON`;
  `WTI_BRENT_SPREAD` is named `WTI_BRENT`; `NYMEX_ROLL`, `WCS`, `LLS` added.
- `volume_basis`: if a table prints both totals and per-day volumes, `per_day`.
- A calendar-year settlement label containing the period end means the rest of that year.
- A position printed in several places of one filing is one row.


### Appendix D (2026-11-13): two producers omitted from the candidate pool; pilot extended to 12; holdout clarified

Written before any gold label exists and before any test-company hedge disclosure has been
viewed. Details and root causes are in `docs/data_quality_log.md` DQ-07.

**What was wrong.** A review found two large producers missing from the candidate pool:
- *APA Corp* (SIC 1311): an execution error of §2 rule 2. APA tags total revenue with a
  company-extension concept (`apa:RevenuesAndOther`, $9.22B for 2025), has no value under the
  four us-gaap concepts queried, and was dropped without a message.
- *ConocoPhillips* (SIC 2911): a design error of §2 rule 1. The rule equated SIC 2911 with
  integrated majors; ConocoPhillips is an independent producer with no refining.

**Check for further omissions** (`scripts/audit_universe.py` → `universe/audit_2026-11-13.csv`).
Screening on total assets (CY2025Q4I ≥ $2B) instead of revenue: no other SIC 1311 filer is
outside the pool except Coterra (Appendix A). Of 15 large SIC 2911 filers, ConocoPhillips is the
only independent producer; Exxon Mobil (and its holding company) and Chevron remain excluded as
integrated majors, the rest are refiners, fuel distributors, or a conglomerate. SIC codes other
than 1311 and 2911 were not searched; this is a stated limitation.

**Eligibility and ranking** (`universe/production_manual_additions_2026-11-13.csv`). Both filed
a 10-Q for 2026-06-30. 2025 net crude incl. condensate, read from the FY2025 10-K production
tables: ConocoPhillips 1,145,000 bbl/d (includes equity affiliates 12,000; excludes bitumen
133,000); APA 237,431 bbl/d (as reported, includes the Egypt noncontrolling interest of 29,267).
In the combined ranking ConocoPhillips is 1st and APA 7th; Matador and SM Energy become 11th
and 12th.

**Decision (author, 2026-11-13).**
- The pilot is extended from 10 to 12 companies: the ten of Appendix A are unchanged, and APA
  and ConocoPhillips are added. The pilot window (§2) applies to them unchanged.
- The seeded split of Appendix B is not rerun (dev companies' non-gold filings have been
  inspected since). Both additions are assigned to **test** without a shuffle; gold filings as
  for other test companies (FY2025 10-K, 2026-06-30 10-Q). `gold/split.json` marks them `added`.
- Both have zero crude-hedge XBRL facts in the 2026-06-30 10-Q (counts only), so under the
  Appendix B definition both are non-hedgers. Gold labels are still read from the HTML: if
  either discloses positions without XBRL tags, those positions are gold rows.

**Deviations from the frozen body, stated plainly.**
- §2 says "top 10". A strict re-rank would drop Matador and SM Energy, leaving two hedgers in
  test (one of them with a single XBRL hedge fact). Keeping them is a deviation, chosen because
  it cannot improve results: no test filing has been viewed, and the test set only grows.
- §4 assigns companies by seeded shuffle. The two additions bypass it.
- To keep the effect visible, test results are reported **both** on all six test companies
  (headline) and on the original four alone.

**What has been read from the two additions.** Counts of hedge facts in the 2026-06-30 10-Q;
non-dimensional revenue facts in the FY2025 10-K instance; the FY2025 10-K production tables
(by a sub-agent with derivative-related text masked; the main session checked only the matched
number strings). No hedge disclosure of either company has been viewed.

**Holdout (§6 item 5).** The rule stands: a fresh holdout consists of filings accepted after
the test opening date. The example given (2026Q3 10-Qs) is obsolete, since those were filed in
early November 2026 before the test set is opened. The expected holdout is the FY2026 10-Ks
(due February 2027) or later filings.

**Pending.** Author spot-check of the two production citations.

### Appendix E (2026-11-13): labelling protocol (fixed before any gold filing is opened)

The protocol is `docs/gold_labelling_protocol.md`; the 24 gold filings are listed in
`gold/manifest.json`. Clarifications of §3–§5 that it relies on (no change to evaluated fields
or pass lines):

- **Access.** Gold filings are read only through `scripts/gold_view.py`, which outputs plain
  text with all XBRL removed and appends every access to `gold/access_log.csv`.
- **`volume_bpd`** is computed by code from the printed volume, its basis, and the settlement
  months (`cqlhedge.gold.to_position`); labellers transcribe and do not divide.
- **Granularity.** Rows are labelled at the finest settlement granularity printed; totals that
  aggregate labelled rows are not rows.
- **Later-dated tables.** A full position table stated as of a date after the period end is
  not labelled when a period-end table exists; explicit subsequent-event disclosures are
  labelled with `subsequent_event` = true. If the later-dated table is the only one, it is
  labelled and every row flagged uncertain.
- **Duplicate keys (§5 matching).** When several gold or predicted rows of one filing share
  `instrument`, `index`, `settle_start`, and `settle_end`, they are paired so as to maximise the
  number of fully-correct pairs; unpaired rows count as missed or spurious. The same pairing
  is used for the LLM pipeline and the rule baseline.
- **Test labels: double labelling.** Each test filing is labelled by two independent Claude
  sub-agents; a third re-reads the filing and writes the final label file, flagging every row
  on which the two disagreed as uncertain (hence checked by the author under §4). The number of
  disagreements is reported. Dev filings have one labeller; dev label errors found during
  iteration are corrected and logged in `gold/corrections.md`.
- **Isolation.** The main development session does not read test label content at any time
  before the test set is opened; it sees row counts and validation error counts only
  (`scripts/gold_check.py --summary`).
- **XBRL coverage** (share of gold numbers that carry an XBRL tag) is computed only after all
  labels are written, and for test filings only as counts.

### Appendix F (2026-11-13): labelling protocol v2, after dev labelling and before test labelling

- The 12 dev filings were labelled under Appendix E: 112 crude rows (6 flagged uncertain); both
  EOG filings have no crude positions. All files pass `scripts/gold_check.py`.
- The dev labellers reported cases the protocol did not settle. Rulings were added to
  `docs/gold_labelling_protocol.md` ("Rulings added after dev labelling"): roll swaps are always
  `roll_swap` / `NYMEX_ROLL` whatever the table prints; unspecified puts are purchased; printed
  sign for differentials; commodity follows the hedged product; side-by-side tables are split;
  bare-year rule also for subsequent-event rows; combined "period end plus later additions"
  tables are later-dated tables; a file-level uncertainty flag.
- These rulings were written **before any test filing was opened** (see `gold/access_log.csv`:
  no `test` access precedes this appendix's commit) and apply equally to test labels, the LLM
  pipeline, and the rule baseline.
- Dev labels were brought in line with v2; the two changes are logged in `gold/corrections.md`.

### Appendix G (2026-11-13): test labels written; composition; author check sample; dev XBRL coverage

- **Test labelling.** Each of the 12 test filings was labelled by two independent sub-agents
  (`gold/labels_a/`, `gold/labels_b/`). `scripts/gold_compare.py`: A 40 rows, B 40 rows; all 40
  pairs agree on every evaluated field; no row appears on one side only; `table_as_of` and the
  no-position conclusion agree for every filing.
- **Deviation from Appendix E.** With no disagreement there was nothing to adjudicate, so no
  third reader was used. The final files in `gold/labels/test/` are a mechanical merge
  (`scripts/gold_finalize_test.py`): A's rows, with a row or file flagged uncertain if either
  labeller flagged it. Result: 4 rows and 8 filings flagged.
- **Isolation held.** The main session has seen counts only. Access log: 143 accesses by
  test-A, 126 by test-B, none by anyone else. One labeller's viewer output was spilled by the
  agent harness to a file outside the repository; the main session has not opened it.
- **Test composition (counts only).** Rows per company: SM Energy 30, Ovintiv 5, Matador 4,
  Occidental 1, ConocoPhillips 0, APA 0. Three quarters of the test rows come from one
  company, and with 40 rows FC ≥ 0.95 allows at most two wrong rows. The pass lines are not
  changed. Per-company results will be reported beside the pooled figures, and this
  concentration will be stated with the result.
- **Author check (§4).** `scripts/gold_review_sheet.py`, seed 20261113, sample sizes rounded up:
  dev 6 uncertain rows + 22 of the other 106, and 2 filings at file level; test 4 uncertain
  rows + 11 of the other 36, and 8 filings at file level. Sheets are in `gold/review/`.
  Test labels are sealed (hash recorded in a later appendix) after this check.
- **XBRL coverage, dev** (`scripts/xbrl_coverage.py`; value match allowing a factor of 1,000,
  so an upper bound): of 278 labelled numbers, 267 (96%) equal a tagged hedge fact and 274
  (99%) equal some tagged fact; 103 of 112 rows have every number among hedge facts. The
  shortfall is Continental (DQ-08). Test coverage is computed at test opening, as counts.

### Appendix H (2026-11-13): rule baseline frozen; test set extended by two companies; extractor model; two forced changes

**Rule baseline.** `src/cqlhedge/rulebase.py` at commit `a896d76`, tuned on dev only: dev FC =
66/112 = 0.589. It is frozen at that commit. Its remaining dev errors are structural
(settlement periods or indexes that exist only in table text or footnotes, numbers printed
only in MD&A, total-versus-daily volume).

**Test set extension (author's decision, 2026-11-13).**
- Reason: Appendix G showed 40 test rows, 30 of them from one company. The decision rests on
  row counts only; no extraction of any kind has been run on a test filing and no test label
  content has been seen by the main session.
- Rule: add the next companies in the production ranking after the pilot, without a shuffle,
  to **test**: California Resources (13th) and Crescent Energy (14th in the combined ranking of
  Appendix D). Both are hedgers under the Appendix B definition (18 and 30 crude-hedge XBRL
  facts in the 2026-06-30 10-Q). Their production citations were among the top-12 citations
  spot-checked by the author on 2026-10-14. Gold filings as for other test companies
  (manifest entries 24–27). The pilot is now 14 companies.
- **Deviation from §4, stated plainly.** §4 says labels are written before the extraction
  pipeline is run on any gold filing. The rule baseline has already been run on the dev gold
  filings. The four new label files are therefore written after a pipeline ran on (other) gold
  filings. What still holds: labellers read only the filing text through `gold_view.py`, have
  no access to any pipeline output, and no LLM extraction has been run on anything.
- **Labellers.** All labels so far were written by Claude Fable 5.2 sub-agents. For the four
  new filings labeller A is Claude Fable 5.2 and labeller B is Claude Opus 5.5, the same model
  as the extractor (below). Any row on which they disagree is settled by a third reader
  (Fable 5.2) who re-reads the filing, and is flagged uncertain.
- **Reporting.** Test results are reported on all eight test companies (headline), on the six
  of Appendix D, and on the original four, with per-company figures.
- **Author check.** The 30% sample for the new rows is drawn separately (same seed), so the
  sample already drawn for the first 40 rows does not change.

**Extractor.** Claude Opus 5.5 (`claude-opus-5-5`) through the Anthropic API, chosen by the
author on 2026-11-13 before any LLM extraction. The model is not changed before the test set
is opened.

**Two changes forced by what was found.**
- §7 "temperature 0": `claude-opus-5-5` does not accept sampling parameters. Reproducibility is
  instead: every raw response is cached, and a rerun from cache must reproduce the output
  table bit for bit. Run-to-run variation is measured by three independent fresh runs on the
  dev gold filings and reported.
- §1 "XBRL facts for numbers": not every disclosed position is tagged (DQ-08). The LLM reads the
  filing text (the same linearised text the labellers read) and extracts the rows; XBRL facts
  are used to verify numbers. Each number records whether a tagged fact confirms it, and the
  confirmed share is reported. The reconciliation gate of §5 is unchanged.

### Appendix I (2026-11-13): extension labels written; test set composition

- The four extension filings (manifest 24–27) were labelled by labeller A (self-reported
  `claude-fable-5-2`) and labeller B (self-reported `claude-opus-5-5`), independently.
  `scripts/gold_compare.py`: A 56 rows, B 56 rows; all 56 pairs agree on every evaluated field,
  no one-sided rows, `table_as_of` agrees. No adjudication was needed; the final files are the
  mechanical merge of Appendix G (a row or file is flagged uncertain if either labeller flagged
  it). The merge left the 12 earlier final files byte-identical.
- Test set now: 16 filings, 96 rows, 18 flagged uncertain, 9 filings flagged at file level.
  Rows per company: California Resources 36, SM Energy 30, Crescent 20, Ovintiv 5, Matador 4,
  Occidental 1, ConocoPhillips 0, APA 0. With 96 rows, FC ≥ 0.95 allows at most four wrong rows.
- Crescent carries 14 of the 18 uncertain rows: both labellers reached the same reading, and
  one or both flagged it. All are checked by the author.
- Author check for the extension (`gold/review/review_test_ext.md`, same seed): 14 uncertain
  rows + 13 of the other 42, and 1 filing at file level. The sheets for dev and for the first
  40 test rows are unchanged.
- Isolation: the main session has seen counts only. Access log totals: test-A 188, test-B 163.

### Appendix J (2026-11-15): author check complete; gold labels sealed

- **Author check (§4).** On 2026-11-15 the author reported that every item on the three review
  sheets and both manually added production figures (Appendix D) had been checked against the
  filings, with no disagreement. Counts: dev 28 rows and 2 filings at file level; test 15 + 27 =
  42 rows (all 18 uncertain rows and 24 of the other 78) and 9 filings at file level.
  Disagreement rate among verified test rows: 0/42, below the 5% trigger, so the remaining 54
  test rows are not checked by the author. No label was changed; `gold/corrections.md` has no
  new entry.
- **Form of the record.** `gold/review/review_dev.md` carries the author's marks (30 of 30
  items). The two test sheets were not marked in the files; for them the record is the
  author's statement in the working session, noted here. The main session counted check marks
  only and did not open the test sheets.
- **Sealing.** `gold/test_labels.sha256` lists the SHA-256 of each of the 16 test label files
  (as committed in `a89b433`); the SHA-256 of that list is
  `92a8029ccbe6ea544e61b18afcdc112ed8f96445f9babffdecf05ed28ad3eb52`. `gold/dev_labels.sha256`
  does the same for the 12 dev files as of this appendix (list hash
  `bc7310f9bd28b228fd95f17f57c1e31d9cd7af37cd01b07ad2c4837cabb71386`); dev labels may still be
  corrected through `gold/corrections.md`, test labels may not. `tests/test_seal.py` fails if
  any test label file differs from the sealed hash.
- **Order of events, for the record.** No LLM extraction has been run on any filing as of this
  appendix; the rule baseline (frozen at `a896d76`) has been run on dev filings only.

### Appendix K (2026-11-15): dev results, pipeline frozen, record before opening the test set

**What was run on dev (12 gold filings, 112 rows).**
- Pipeline: `src/cqlhedge/llm.py`, prompt `prompts/extract_v1.md` plus the data dictionary and
  the rule sections of the labelling protocol. One request per filing: the whole linearised
  filing text with column indices (the text the labellers read), `claude-opus-5-5`,
  `output_config.effort` = `high`, JSON-schema structured output, no sampling parameters.
- First run: FC 112/112, recall 112/112, no spurious rows, both empty filings empty. Rule
  baseline on the same filings: 66/112 (Appendix H).
- **No prompt iteration was done.** The first version of the prompt is the frozen version; there
  was no error on dev to correct.
- Run-to-run variation (Appendix H): two further independent runs. All 12 filings give
  identical evaluated tables in all three runs (112/112 rows identical field by field).
- Reconciliation gate (§5), implemented in `src/cqlhedge/reconcile.py` after the first run and
  before any look at test: of 624 tagged hedge facts in the dev gold filings, 316 are assigned
  to an extracted row, 299 are out of scope (not crude), 9 are zero-valued placeholders for
  price columns that do not apply (DQ-09), 0 are unexplained. The `zero` category was added on
  dev after seeing those 9 facts.
- Share of extracted numbers confirmed by a tagged hedge fact: 274/278 (98.6%); the other four
  are Continental's MD&A-only contracts (DQ-08).

**Label-free check on dev companies' other filings.** The frozen pipeline was run on all 49
10-Q/10-K filings of the six dev companies in the pilot window (12 gold, 37 others): 455 rows,
no row failed conversion, 0 unexplained hedge facts, 1,139/1,150 numbers confirmed by tags,
every filing passed the acceptance-time assertion. Two rows failed one validation rule, both
the same printed anomaly (DQ-09), kept as printed. Nothing was changed as a result.

**How to read the dev figure.** It is in-sample in two ways and will overstate test accuracy:
the protocol rulings (Appendix F) were written to settle exactly the cases the dev filings
raised, and the dev labels were written by a model of the same family as the extractor from
the same linearised text. The independent evidence on dev is the author's check (28 rows and
2 filings, no disagreement).

**Record required by §6 before opening.**
- Model `claude-opus-5-5`, effort `high`, max output 64,000 tokens.
- Prompt hash (system prompt + output schema + model + effort), `llm.prompt_hash()`:
  `4bfcb77555409615…`; the full value is written into the results file.
- Rule baseline: `a896d76`; `rulebase.py`, `xbrl.py`, `match.py`, `schema.py`, `gold.py` are
  unchanged since that commit.
- Test label seal: list hash `92a8029c…` (Appendix J).
- Code: the commit that adds this appendix; `scripts/open_test.py` records the commit it runs
  at in `results/test_result.json`, refuses to run with a dirty tree, a changed seal, or an
  existing results file, and was rehearsed on dev (`results/dev_result.json`, 112/112 and
  66/112, matching `scripts/evaluate.py`).
- What will be reported, whatever the outcome: FC, recall, spurious rows, and the error ratio
  against the rule baseline for three scopes (8 companies, 6 without the extension, original
  4), per company, with the pass lines of §5 applied to each scope; the reconciliation counts;
  the confirmed-number share. No bootstrap interval is reported (the size test of §5 has not
  been run); raw counts are given instead.
- One run only (run 0). The test filings have not been sent to the extractor, and the main
  session has not read any test label or test review sheet.

**Cost so far.** Three dev runs $20.40, other dev-company filings $15.22; total $35.62.

### Appendix L (2026-11-20): test set opened; results

**Opening.** Authorised by the author on 2026-11-20. `scripts/open_test.py test --unsealed` ran
once at commit `eb8a024` (clean tree, seal verified), finished 2026-11-20T23:52Z, and wrote
`results/test_result.json`. Nothing was changed between Appendix K and the run.

**Headline (16 filings, 96 gold rows, 8 companies).**

| Scope | LLM FC | LLM recall | Spurious | Empty filings correct | Rule FC | Error ratio | Pass lines |
|---|---|---|---|---|---|---|---|
| 8 companies | 94/96 = 0.979 | 96/96 | 0 | 5/5 | 0/96 | 0.021 | met |
| 6 companies (no extension) | 40/40 | 40/40 | 0 | 5/5 | 0/40 | 0 | met |
| original 4 | 40/40 | 40/40 | 0 | 1/1 | 0/40 | 0 | met |

Per company (LLM): California Resources 36/36, SM Energy 30/30, Crescent 18/20, Ovintiv 5/5,
Matador 4/4, Occidental 1/1, ConocoPhillips and APA 0 rows expected and 0 returned.

**The two errors.** Both are in Crescent's FY2025 10-K, both are counterparty-exercisable swap
options (`swaption_or_extendable`). Instrument, index, settlement period, volume, status are
right; the printed fixed price ($67.03, $75.00) was written into `notes` and `swap_price` left
empty, where the gold rows carry it in `swap_price`. In Crescent's 2026-06-30 10-Q the same
kind of row was returned with `swap_price` filled and scored correct. The data dictionary says
of this instrument "none fixed; describe in notes", so the rule is under-specified and the
extractor resolved it two ways. Both gold rows were flagged uncertain by the labellers and
checked by the author. They are counted as errors.

**The rule baseline scored zero, and the ratio is therefore not informative.** The baseline
returned no row for 14 of the 16 filings and 12 unmatched rows for Crescent. Its regular
expressions read instrument and settlement period from XBRL member names, and those were
written on six dev companies; on the test companies 64 fact groups had an unreadable instrument
or period, 20 had no volume fact in the group, and 28 failed validation for a missing price.
This is a true property of the frozen baseline (it reached 0.589 on dev), not a failure to
run: the same facts are parsed and 173 of them reconcile to LLM rows. The pre-registered ratio
is met, but with a baseline at zero it says nothing beyond the absolute FC. The honest summary
is the absolute figure, 94/96, and the observation that member-name rules do not transfer
across filers.

**Reconciliation gate (§5): not met on one filing.** 173 crude hedge facts assigned, 340 out of
scope, 3 prior-period, 32 zero placeholders, **2 unexplained**. The two unexplained facts are
the two fixed prices above, in the filing where the two errors are. On the other 15 filings
the count is zero. The gate was meant to catch exactly this, and did, without labels.

**Tag confirmation.** Of 219 extracted numbers, 177 (81%) equal a fact passing the hedge-concept
filter and 219 (100%) equal some tagged fact in the filing; Matador and California Resources
tag hedge numbers with concepts the filter (written on dev) does not recognise. Of the 221
numbers in the gold labels, `scripts/xbrl_coverage.py --test` finds 179 among hedge facts and
221 among all facts (the two extra numbers are the two fixed prices the extractor left out). Matching against all facts is a loose upper bound.

**Limits on what this shows.**
- 96 rows from 8 companies, 86 of them from three (California Resources, SM Energy, Crescent).
  Rows within a filing are not independent. No interval is reported (Appendix K).
- The test labels were written independently by `claude-fable-5-2` and `claude-opus-5-5`
  (Appendix H) and were identical; the extractor is `claude-opus-5-5` reading the same
  linearised text under the same rules. Agreement between the extractor and the labels is
  therefore partly agreement of one model with itself. The independent evidence is the
  author's check of 42 of the 96 rows (all 18 uncertain ones) and 9 filings against the
  original filings, with no disagreement (Appendix J). The remaining 54 rows have not been
  verified by a human.
- Dev and test filings come from 14 large producers and eight quarters. Smaller filers and
  older filings (pre-inline-XBRL, different table layouts) are untested.

**After opening.** The prompt and pipeline are unchanged. The swaption rule will be made
explicit (fixed price of a swap option goes in `swap_price`), but that change, and any other,
can only be evaluated on filings accepted after 2026-11-20 (§6.5), not on this test set.

**Cost.** Test run $10.22 (2.32M input tokens, 47K output tokens); project total $45.84.

### Appendix M (2026-11-20): pilot database, produced by the frozen pipeline after opening

- `scripts/run_window.py test --unsealed` ran the frozen pipeline (commit `eb8a024` code, same
  prompt hash) on all 65 filings of the eight test companies in the pilot window; with the 49
  dev-company filings (Appendix K) this gives `output/hedge_positions.csv`: 14 companies,
  114 filings (112 originals and 2 amendments without financial statements), 857 rows; 82
  filings have at least one row. Every filing passed the acceptance-time assertion.
- No row failed conversion. Validation messages: the two Diamondback rows of DQ-09.
- Reconciliation over all 114 filings: 28 unexplained hedge facts, in three groups, each
  examined against the filing text: 17 fixed prices of Crescent swap options that the
  extractor left in `notes` (DQ-11, the same weakness as the two test errors); 10 natural gas
  volumes that California Resources tagged with crude members (DQ-10, filer error); 1 volume
  tagged in millions of barrels (DQ-12, gate tolerance). The gate's rules were not changed.
- Extracted numbers equal to a fact passing the hedge-concept filter: 1,884 of 2,054 (92%).
- Nothing in the pipeline was changed after opening. The only code change is a retry on SEC
  5xx responses in `edgar.fetch`, made after one download timed out; model outputs were
  already cached and are unaffected.
- Total model cost for the project: 138 calls, 14.4M input and 0.49M output tokens, $67.46.

### Appendix N (2026-11-20): review of the approach; coverage extension; two further author checks

Written after the pilot database (Appendix M) and before any of the steps below was run.

**Weaknesses found on review.**
- The author's check (Appendices G, I, J) verified that labelled rows are right. It did not
  verify that no row is missing: the review sheets list labelled rows only. "Recall 96/96" is
  recall against the labels. The XBRL reconciliation covers tagged positions; positions printed
  only outside the financial statements (DQ-08) have no independent recall check.
- One of the two test labellers is the extractor model (Appendix L). This was a design choice
  made in Appendix H and it weakens the independence of the test labels.
- The pilot takes the largest producers by volume, and large producers hedge least: three of
  the 14 disclose no crude price hedge. The sample says little about producers collectively.
- The quarterly totals are not like-for-like: the universe is defined as of 2026, so a
  company's hedge book includes acquired books from the quarter of the acquisition (SM Energy
  and Civitas in 2026 Q1). The 2025 production denominators have the same problem and include
  non-U.S. volumes for three companies.
- Commit dates of this pre-registration exist only in a local repository that had not been
  pushed when the test set was opened; an outside reader cannot verify them.

**Coverage extension (not part of the pre-registered pilot).** The frozen pipeline (same prompt
hash, same model) is run on every 10-Q/10-K in the pilot window of the 15 remaining companies
of the candidate pool (`universe/candidates_2026-10-14.csv`) that operate oil and gas
production and are not consolidated by another candidate: Murphy, Northern Oil & Gas, Talos,
Kosmos, Magnolia, Diversified, Mach, Expand, Antero, Gulfport, Range, EQT, BKV, CNX, Comstock
(116 filings). Viper stays excluded (consolidated by Diamondback). Many of these are gas
producers and are expected to return few or no crude rows. No gold labels exist for them and
none will be written. Nothing in the pipeline is changed on the basis of these outputs.

**Check A, precision on new companies (label-free).** After the run, 30 rows are drawn
uniformly without replacement (seed 20261120) from all rows of the 15 new companies, ordered
by CIK, acceptance time, and position in the filing. The author checks each against the
original filing, field by field, as in the earlier sheets. All 30 if fewer exist. The result
is reported as k/30 fully correct. It is an estimate of row precision on unseen filers, made
without any model-written label.

**Check B, recall (label-free).** Four filings with at least one extracted row are drawn with
the same seed: two from the 28 gold filings, two from the new companies. Without looking at
labels or extracted rows, the author lists every table or sentence in the filing that gives a
crude oil derivative position with volume and price, and counts its lines. The counts are then
compared with the extracted rows by location. Reported as: filings where the counts agree, and
every difference with its cause.

Neither check changes the test result of Appendix L.

### Appendix O (2026-11-20): coverage extension run; state before the author's checks A and B

- The frozen pipeline ran on the 116 filings of the 15 remaining pool producers (Appendix N):
  398 rows, no conversion failure, no validation message, every filing passed the
  acceptance-time assertion. Rows by company: Northern Oil & Gas 214, Kosmos 72, Mach 53,
  Talos 28, Gulfport 21, Range 5, Antero 3, Magnolia 2; none for Murphy, EQT, CNX, Comstock,
  BKV, Expand, Diversified.
- Database now: 29 companies, 230 filings (227 originals, 3 amendments), 1,255 rows, 19
  companies with at least one row, 173 rows flagged uncertain by the extractor.
- Reconciliation on the 116 new filings: 184 unexplained facts. Grouped by cause after reading
  the filing text: about 70, annual totals tagged in Northern's notes where the extractor
  labelled the quarterly table (DQ-14); 62, NGL swaps whose member names the gate does not
  recognise as non-crude (DQ-14); 26, swap-option prices left in `notes` (DQ-11, now also in
  Northern); 24, crude derivatives disclosed as totals without prices by Diversified and
  Expand, for which no row can be written (DQ-13); 2, a Kosmos call-spread cap. The gate
  written on dev over-reports on new filers; it still pointed at every real issue found.
- Two things the extension showed that the pilot could not: a company can hedge and yield no
  rows (DQ-13), and one row cannot hold a collar with different put and call volumes (DQ-14).
- Check A sample (seed 20261120, uniform over the 398 rows): 21 rows Northern, 5 Kosmos,
  3 Mach, 1 Talos. Uniform sampling follows row counts, so it mostly tests Northern; this was
  fixed in Appendix N before the run and is not changed. Check B filings: SM Energy 10-Q
  2026-06-30, California Resources 10-Q 2026-06-30, Talos 10-K 2024-12-31, Kosmos 10-K
  2024-12-31. Sheets: `gold/review/check_A_precision.md`, `check_B_recall.md`,
  `check_B_key.md`. Results will be appended when the author has done them.
- `output/filings.csv` now carries each filing's URL and the extractor's file-level notes.
  The second figure is limited to producers with at least 20 kb/d of 2025 crude and labels
  totals-only disclosers. These are presentation changes; no model output changed.
- Model cost: extension $52.79; project total 254 calls, $120.25.

### Appendix P (2026-11-20): results of the author's checks A and B

Both checks were defined in Appendix N before the extension was run. The author reported the
results on 2026-11-20 and marked the sheets (`gold/review/check_A_precision.md`: 29 items
marked consistent, 1 inconsistent; `check_B_recall.md`: 4 of 4 marked as agreeing).

- **Check A (row precision on the 15 added companies, no model-written labels): 29 of 30 rows
  fully correct.** The one inconsistent row (A-02, Northern Oil & Gas 10-Q 2024-09-30) is a
  counterparty swap option whose printed price ($70.42) is in `notes` and not in `swap_price`:
  the known weakness DQ-11. Every checked row that is a firm position was right. The sample
  was 21 Northern, 5 Kosmos, 3 Mach, 1 Talos, so it says little about the smaller filers.
- **Check B (recall, filings read from scratch without looking at any output): 4 of 4 filings
  agree in row count**, with no missing and no extra row: SM Energy 10-Q 2026-06-30 (13),
  California Resources 10-Q 2026-06-30 (18), Talos 10-K 2024-12-31 (3), Kosmos 10-K 2024-12-31
  (4, one a subsequent event). 38 rows in all. The check compares counts by location, not
  fields.
- What this adds: a precision estimate on filers the pipeline had never been tuned or labelled
  on, made directly against the filings; and the first recall evidence that does not pass
  through a model-written label. What it does not change: four filings and thirty rows are
  small samples, and the test result of Appendix L stands as reported.
- Human-verified against original filings to date: 70 label rows and 11 file-level conclusions
  (Appendix J), 30 extracted rows (check A), and complete position counts for 4 filings
  (check B).

### Appendix Q (2026-12-08): history probe, defined before it is run

**Why.** On 2026-12-02 Ilia Bouchouev asked how far back the data can go. The pipeline has only
been run on filings with period ends from 2024-09-30. Before any backfill, a small probe
measures whether the frozen pipeline (same prompt hash, same model) reads older filings at all.

**What is run.** The 10-Q for the quarter ended June 30 of 2006, 2008, 2010, 2012, 2014, 2016,
2018, and 2020 for three filers, 24 filings: Devon Energy (CIK 1090012, files throughout),
Pioneer Natural Resources (CIK 1038357, acquired in 2024, last filing for 2024-03-31), and
Apache Corp (CIK 6769, the registrant before APA Corp). The three were chosen before looking
at any of these filings, for those three properties and because each was a large crude
producer over the whole period. One of the 24 (Pioneer 2006) is a plain-text filing, not HTML;
`llm.filing_text` passes such a file through line by line, with no column indices. That is
the only code change to the extraction path, and it does not touch the prompt.

**What is reported, per filing.** Rows returned; conversion and validation problems; rows the
extractor flagged uncertain; whether an XBRL instance exists, and if so the reconciliation
counts; input tokens and cost; whether the acceptance-time assertion passes. No gold labels
exist or will be written for these filings.

**Check C (author).** Ten rows are drawn uniformly without replacement (seed 20261208) from the
rows of the 2006 and 2008 filings, ordered by CIK, period end, and position in the filing; all
of them if there are fewer than ten. The author checks each against the original filing, field
by field. Reported as k/10. If a 2006 or 2008 filing returns no rows, the author also confirms
for that filing whether it really has no crude position table.

**What this can and cannot show.** It shows whether old layouts, plain-text filings, and
filings without XBRL break the pipeline, and what a backfill would cost per filing. Three
filers and ten rows do not measure accuracy on old filings. The probe is not added to
`output/hedge_positions.csv`; its output is kept in separate files.

### Appendix R (2026-12-08): history probe results; state before the author's check C

Run as defined in Appendix Q, at the commit that added it, with the unchanged prompt hash.

- **The pipeline reads old filings.** 24 of 24 filings processed; 216 rows; no conversion
  failure, no validation message. The 2006 plain-text filing (Pioneer) returned 16 rows.
  Rows by year, summed over the three filers: 2006 22, 2008 38, 2010 44, 2012 24, 2014 18,
  2016 17, 2018 28, 2020 25. Eighteen rows were flagged uncertain by the extractor.
- **Three filings returned no rows.** Apache 2016: the filing states it had no open commodity
  derivatives. Devon 2006: the filing states all commodity hedges had expired. Devon 2008: the
  company held oil collars but the 10-Q prints no terms and refers to the 10-K/A (DQ-15).
- **XBRL.** No instance for 2006 and 2008. In 2010 an instance exists but carries no usable
  hedge detail. From 2012 on hedge facts are present, and from 2014 on the reconciliation
  assigns facts in every filing that has rows. Unexplained facts: 5 in four filings, not yet
  examined. The label-free check is therefore unavailable before about 2012 and untested there.
- **Point in time.** 23 of 24 pass the acceptance-time assertion; one does not (DQ-16).
- **Cost.** 1.68M input and 0.10M output tokens, $8.80, $0.37 per filing. Project total
  $129.05.
- **Check C** (`gold/review/check_C_history.md`, seed 20261208): 10 of the 60 rows from the
  2006 and 2008 filings (3 Apache, 7 Pioneer), and the two Devon filings without rows. Pending.
- **Company list by year** (`scripts/history_universe_draft.py`, no model calls): SIC 1311
  filers with at least $1bn revenue in the calendar year, from XBRL frames, 2009 to 2025.
  74 companies appear at least once; 47 are not among the current 29. In 2013, 35 qualify and
  12 of them are in the current 29. The draft has no data before 2009, includes some
  non-producers and subsidiaries, and misses filers with custom revenue concepts or another SIC
  code. It is a size estimate for a backfill, not a universe.
- **What this does not show.** Accuracy on old filings. Three filers, one quarter per two
  years, and a ten-row check are a feasibility test.

### Appendix S (2026-12-08): result of the author's check C

Defined in Appendix Q before the probe was run. Reported by the author on 2026-12-08 and marked
in `gold/review/check_C_history.md` (10 rows marked consistent, 2 file-level items marked as
agreed, none open).

- **Rows: 10 of 10 fully correct** against the original filings (3 Apache, 7 Pioneer; 2006 and
  2008; four of the ten from the plain-text Pioneer 2006 filing).
- **Filings without rows: 2 of 2 confirmed.** Devon 2006 has no open crude hedge. Devon 2008
  holds oil collars but prints no terms in the 10-Q (DQ-15); returning no rows is right under
  the protocol.
- What it supports: the pipeline reads the oldest layouts in the probe correctly, including a
  filing with no HTML tables. What it does not: an accuracy figure for old filings. Ten rows
  from two filers cannot carry that, and there is no XBRL check before about 2012 to fall
  back on. A backfill needs its own gold sample from old filings.
- Human-verified against original filings to date: 70 label rows and 11 file-level conclusions
  (Appendix J), 30 extracted rows and complete counts for 4 filings (Appendix P), and 10
  extracted rows and 2 file-level conclusions from 2006 and 2008 (this appendix).

### Appendix T (2026-12-11): annual-report probe, defined before it is run

**Why.** On 2026-12-11 the project was given, privately, a hand-compiled spreadsheet of crude
hedge volumes by company for 2005 to 2018, as a possible cross-check for old filings. It is not
in this repository and its numbers are not reproduced here. A first look against the Appendix R
probe compared different things (a mid-year 10-Q against a year-end figure) and says nothing
about accuracy.

**What is run.** The frozen pipeline (same prompt hash, same model) on six annual reports:
Pioneer for fiscal years 2008, 2012, 2014, 2016 and Devon for 2012 and 2014. For each, the
volume hedged for the following calendar year is computed from the extracted rows with the
convention of the figures (swaps, collars, three-way collars, puts on an outright index;
sold calls, basis and roll swaps excluded), once from period-end rows alone and once including
subsequent-event rows.

**What is compared, and what would count as our error.** The spreadsheet's cell for that
company and year, and the components visible in its formula. A difference is attributed to
the extraction only if a position printed in the filing is missing from the rows or a row's
number differs from the print. To decide that, every extracted row is checked mechanically
(each of its numbers must appear in the cited line of the filing text), the filing's crude
position tables are read against the rows, and where XBRL exists the reconciliation is run.
Differences that remain are reported as differences of date or convention, with the evidence,
and are not explained away.

**Limits.** Six filings from two companies. The spreadsheet's as-of date and sources are not
known until its owner is asked. Output goes to `output/history_probe_10k_*.csv`, separate from
the database; the comparison itself is kept out of the repository.

### Appendix U (2026-12-11): annual-report probe results

Run as defined in Appendix T, with the unchanged prompt hash.

- **Extraction.** Six annual reports, 65 rows, no conversion failure, no validation message,
  all six pass the acceptance-time assertion. Cost $5.36; project total $134.41.
- **Each number traced to the print.** All 169 volumes and prices in the 65 rows appear in the
  line the row cites, and all 522 numeric cells of those cited lines appear in the filing text.
  The only cited text not found verbatim is footnote wording that the extractor shortened.
- **Reconciliation** (four filings with usable XBRL): 109 facts assigned, 8 unexplained, in
  three Pioneer filings. Read against the filing, none is a missing position: three are the
  prices of a tranche that was replaced after year end and is already inside the printed
  year-end aggregate; two are the strikes of a counterparty extension option, which the
  extractor returned as an option row with the strikes in `notes` (DQ-11); three describe a
  conversion during the year whose result is already inside the printed weighted averages.
- **Comparison with the private spreadsheet.** Its convention had to be worked out from its
  formulas, and the first attempt read its columns wrongly; the Appendix T remark about
  "later additions" was a symptom of that misreading, not a finding. The corrected comparison
  and its numbers are kept out of this repository until the spreadsheet's owner agrees to
  their being described. Nothing in the comparison attributed a difference to the extraction
  under the test set in Appendix T.
- **Limits.** Six filings, two companies. This is not an accuracy figure for old filings.

### Appendix V (2026-12-17): status columns of the output files in English

The released CSV files carried a few status messages in Chinese, the language of the code's
internal messages: `problems` in `output/filings.csv` and `output/filings_dev.csv` (two
Diamondback rows, DQ-09), and `acceptance_check` and `xbrl` in the two
`output/history_probe*_filings.csv` files. They are now written in English.

- **What changed.** A display layer, `src/cqlhedge/display.py`, translates the messages when a
  file is written. `scripts/run_window.py`, `scripts/probe_history.py` and
  `scripts/probe_annual.py` call it. The one failed acceptance check (DQ-16) is now printed in
  full; it used to be cut at 60 characters.
- **What did not change.** The extraction, validation and point-in-time modules, the prompt and
  its hash, the cached model responses, and every number. The four files were rebuilt from the
  cache with model calls disabled, at no cost. Compared cell by cell with the previous commit,
  the only differences are 2 `problems` cells in each of the two filings files and the
  `acceptance_check` and `xbrl` cells of the 24 and 6 probe filings. No positions file changed.
- **Guard.** `tests/test_display.py` fails if a status column of a released filings file
  contains Chinese text, or if a message the display layer does not know is about to be written.

### Appendix W (2026-12-17): a second aggregate, total barrels by year of settlement

An outside reader asked for the hedge book in total barrels, split by how far out the hedges
settle. This adds an aggregate and a figure. No extraction was run and no position row changed.

- **Rule.** Same positions as the existing aggregate (`scripts/build_database.py`): outright
  price protection on a single price index, open at the period end, not a subsequent event,
  original filings only. For each position, volume per day times the number of calendar days
  from the later of its first settlement day and the day after the period end, to its last
  settlement day, split by calendar year (`src/cqlhedge/tenor.py`). Days up to the period end
  do not count.
- **Buckets.** The figure stacks by the calendar year of settlement, with the fifth year from
  the earliest and everything later in one block. The file also carries `years_ahead`, the
  settlement year minus the year of the period end. At a December period end `years_ahead` 0 is
  empty by construction, which is why the figure uses calendar years and not relative buckets.
- **Checks.** A month-by-month recomputation that does not use `tenor.py` agrees to within a
  barrel in all 31 quarter-by-year cells. At the two December period ends the next-year block
  equals the existing 12-month average times 365 (253.7 and 267.2 million barrels). The files
  of the existing aggregate and the first two figures were regenerated and are byte-identical.
- **Limits.** The limits of the first figure carry over: the company list is fixed as of 2026,
  so the series is not like-for-like across mergers; filers that disclose totals only are
  absent. Collars with unequal put and call volumes count at the put volume (DQ-14).

### Appendix X (2026-12-19): the failed acceptance check explained; a draft pool of companies by year

Two pieces of groundwork for a longer history. No model calls, no cost, and nothing in the
extraction, validation or point-in-time modules changed. Project total stays at $134.41.

**1. The one failed acceptance check (DQ-16).** The assertion expects a filing accepted after
17:30 ET to carry the next business day as its filing date. One Apache 10-Q, accepted at
18:46:27 on 2020-07-30 and dated that day, fails it. `scripts/audit_filing_day.py` reads the
acceptance time of every 10-Q and 10-K with a given filing date (`results/filing_day_audit.csv`):

| Filing date | 10-Q and 10-K | Accepted 14:00–17:00 | Accepted that day after 17:30 | Latest same-day acceptance |
|---|---|---|---|---|
| 2020-07-29 | 149 | 65 | 2 | 17:32:06 |
| 2020-07-30 | 167 | 1 | 81 | 19:17:47 |
| 2020-07-31 | 344 | 117 | 0 | 17:26:59 |
| 2020-08-06 | 644 | 339 | 4 | 17:31:17 |

EDGAR took almost nothing in on the afternoon of the 30th and then accepted 81 filings between
17:33 and 19:17 with that day's date; the first filing dated the 31st was accepted at 19:20:19 on
the 30th. An 8-K filed that week by another registrant says "technical issues" on EDGAR delayed
the acceptance of its July 30 filing (accession 0001193125-20-207185). No SEC notice for the day
was found. The acceptance time is therefore right, and it is the time the panel uses. The
assertion and the `fail` status stay. Rule for a backfill: a filing that fails the assertion is
explained only if its filing day shows this pattern in the same audit; otherwise the run stops.

**2. A draft pool by fiscal year, 2006 to 2025** (`scripts/universe_by_year.py`,
`universe/pool_by_year_2026-12-19.csv`, `universe/pool_companies_2026-12-19.csv`). It replaces
the size estimate of Appendix R, which started in 2009 and used a $1bn revenue floor.

- **Who is in.** A filer enters the pool for fiscal year *y* if (a) its SIC code is 1311, or its
  code is 1381, 1382 or 1389 and it reports at least $100m of oil and gas properties in XBRL in
  some year, or it is one of three manual additions with a stated reason (ConocoPhillips and Hess,
  SIC 2911; Houston Exploration, SIC 1382, gone before XBRL); (b) it filed a 10-K for *y*; and
  (c) it is large enough, by the first available of: XBRL revenue for the year of at least $100m;
  year-end total assets of at least $1bn where revenue has no value; for years before the filer's
  first XBRL data, its first XBRL revenue (no later than 2012) carried back; for filers that never
  had XBRL data, the market value held by non-affiliates printed on the 10-K cover, at least
  $250m.
- **Why $100m.** The floor is meant to lose no company above 10,000 bbl/d of crude. The lowest
  annual average WTI price in the period is $39.16 in 2020 (EIA), at which 10,000 bbl/d is about
  $143m of revenue.
- **Size.** 1,681 company-years and 217 companies; from 57 companies (2025) to 117 (2014), 86 in
  2006. Size rests on revenue of the year for 1,424 company-years, carried-back revenue for 144,
  cover market value for 76 and assets for 37. The current 29 companies account for 11 of the 86
  in 2006 and 20 of the 117 in 2014.
- **What it is not.** It is not a list of crude producers. EDGAR has no reliable structured
  crude production (DQ-06), so the cut at 10,000 bbl/d, and the removal of midstream, service,
  royalty and mineral companies and of subsidiaries that file alongside their parent, need the
  production tables of the 10-Ks. A column flags 22 companies whose name suggests they do not
  operate wells.
- **Companies that stopped reporting.** 155 of the 217 no longer file a 10-K or 10-Q. For each,
  the script reads the filings around its last periodic report. The other party named on the
  index pages of merger filings (425, SC TO-T, SC 14D9, SC 13E3, DEFM14A) is found for 79, and
  for 58 of them that party is itself in the pool. A sentence naming the parties to the merger
  agreement is copied from the proxy or tender document for 71; one or the other exists for 87.
  47 have an 8-K reporting bankruptcy in the window. 27 have none of the three and need to be
  looked up by hand, among them Apache, whose successor after a holding-company reorganisation
  files under another CIK. The table records evidence. It does not say which party survived or
  whether the deal closed.
- **Known gaps.**
  - Before 2009 a producer outside SIC 1311 can be found only by name. Houston Exploration was
    found that way; there may be others. `universe/pool_review_other_sic_2026-12-19.csv` lists
    the 13 filers under SIC 1381, 1382 and 1389 that stopped reporting before XBRL and clear the
    market-value floor; by name none is a producer (drilling, seismic and service companies).
  - A company acquired before it filed a 10-K for fiscal 2006 is absent. Kerr-McGee is one: its
    last 10-K is for 2005, and it filed 10-Qs for the first two quarters of 2006.
  - Diversified parents with a producing subsidiary and filers of Form 40-F or 20-F are outside.
  - 173 company-years of 90 filers could not be sized and are listed in
    `universe/pool_unsized_2026-12-19.csv`; nearly all are partnerships, trusts and shells.
  - Carried-back revenue is from a later year and misses a company that shrank below the floor
    before its first XBRL filing.
  - Names are the current EDGAR names; earlier names are in `former_names`.
- **Not reproducible to the byte.** The pool is built from EDGAR's live filing lists and frames,
  which change as filings arrive. The files are dated; the parsing rules are covered by
  `tests/test_universe.py`.


### Appendix Y (2026-12-19): the pool reviewed company by company; every pool 10-K fetched, timed and sized

No model was called and nothing was spent. Everything here prepares a backfill and none of it
is a result about hedging.

**1. A correction to the pool of Appendix X.** EDGAR's report date is wrong on 15 annual reports
of pool companies: it holds the filing date instead of the fiscal year end (DQ-17). The pool
took the fiscal year from that field, so six company-years were missing and two rows pointed at
the report of the year before. With the corrected rule (`fiscal_year`, `usual_year_end` in
`scripts/universe_by_year.py`) the pool is 1,687 company-years, up from 1,681, of the same 217
companies; 87 in 2008, 84 in 2009, 82 in 2010, 106 in 2011, 113 in 2013 and 88 in 2017, other
years as in Appendix X. Size rests on revenue of the year for 1,429, carried-back revenue for
145, cover market value for 76 and assets for 37. The counts about companies that stopped
reporting are unchanged. The four pool files keep their date and were rebuilt.

**2. Review of the 217 companies** (`scripts/review_pool.py`,
`universe/pool_review_notes_2026-12-19.csv`, `universe/pool_company_review_2026-12-19.csv`,
`universe/pool_by_year_reviewed_2026-12-19.csv`).

- **How.** The opening of each company's business description was read, together with what the
  filings themselves show by rule: co-registrants on the 10-K, the reduced disclosure format
  that only wholly-owned subsidiaries may use, and how often the text mentions barrels and
  hedging terms. 72 companies have a hand-written note, each pointing at a filing by accession
  number. The other 145 are kept as producers by default and the table says so
  (`basis = default; not individually reviewed`); their business descriptions are in the table
  for spot checks.
- **Rule for what is out.** The rule of the main text, applied to every year: filers that do
  not own or operate producing oil and gas properties, and filers whose numbers sit inside the
  consolidated report of another pool company. Where a company is out only for some years (a
  producer before it was acquired, a subsidiary only after), only those years are dropped.
- **Result, by company-year.** 1,434 kept, 154 dropped, 99 left open.
  - Dropped: 5 midstream companies; 4 service companies; a blank check company whose
    planned merger was terminated; a vehicle that only held units of a pool company; a refiner; 13
    subsidiaries or holding companies in the years their parent or twin is in the pool (Apache
    under APA Corp from 2021, EPL under Energy XXI, Berry under Linn, EP Energy LLC, CNX Gas,
    Encore Energy Partners, Pioneer Southwest, Memorial Production Partners, Atlas Resource
    Partners, Apco, Rice Energy Operating, Alta Mesa Holdings, Denver Parent); the two Viper
    registrants, consolidated by Diamondback as in the current list; the refining years of Par
    Pacific; and the blank-check years of two companies that later bought producing assets.
  - Left open, because each is a rule to choose once and not a fact to look up: 11 royalty
    trusts (24 company-years), 5 independent mineral and royalty owners (26), 2 service
    companies that had a producing subsidiary (40), and one partnership that was both midstream
    and upstream (9).
- **The 27 companies of Appendix X with no merger or bankruptcy evidence.** All now have a
  stated end, with the filing that shows it: 6 are trusts; 6 ended voluntary filing or
  deregistered while still operating; 4 went private, sold their assets or simply stopped
  filing; 5 are registrants replaced by a successor or a parent that is in the pool; 2 were
  acquired; the other four are the blank check company, a foreign filer that moved to Form 40-F
  before it was acquired, a company that deregistered on the day it signed a restructuring
  support agreement with its lenders, and a service company.
- **What it still is not.** Not a list of crude producers. Gas producers are in, and the cut at
  10,000 bbl/d still needs production read from each 10-K. The review does not say which side
  of a merger survived beyond what the note for a company states.

**3. Every pool 10-K fetched, timed and sized** (`scripts/size_annual_reports.py`,
`results/annual_report_sizes.csv`).

- 1,687 annual reports (1,684 10-K, 3 10-KT), none failed to download. Each is linearised by
  the function the extraction uses.
- **Acceptance times.** 1,681 pass `pit.check_acceptance`. Five fail and one has no acceptance
  time in EDGAR (DQ-18). The five were accepted between 17:41 and 19:24 on four busy days of
  the annual-report season, on each of which between 15 and 154 other 10-Qs and 10-Ks carry
  the same filing date and an acceptance time after 17:30. None of the four days shows the
  outage pattern of DQ-16, so under the rule of Appendix X a backfill would have stopped.
  **Replacement rule, stated after seeing these days and before any backfill run:** a failure
  is explained if at least 10 other 10-Qs and 10-Ks with the same filing date were accepted
  after 17:30 that day and the failing filing was accepted no later than the last of them;
  anything else stops the run. A filing with no acceptance time in EDGAR counts as public from
  23:59:59 ET on its filing date and is marked as timed by date only. `pit.py` is unchanged.
- **Financial statements in an exhibit.** 11 reports carry an EX-13 (Murphy Oil 2006 to 2014,
  Anadarko 2006 and 2007), small next to the main document. The worry that old 10-Ks keep the
  hedge tables in an exhibit the pipeline does not read does not apply to this pool.
- **Size.** Median 173,000 input tokens, 90th percentile 225,000, largest 406,000, against a
  context window of 1,000,000 for the model in use.

**4. Cost estimate for reading the 10-Ks** (`scripts/backfill_cost_estimate.py`,
`results/backfill_cost_estimate.csv`). Calibrated on the 260 calls already paid for: input
tokens ≈ 16,030 + characters / 2.91; over the 65 annual reports among them the prediction is
within 0.3% of the actual total, and for single filings the 5th to 95th percentile of the error
is −9% to +10%. Output is taken as the mean of those 65 reports, 2,872 tokens; it is the
weaker half of the estimate, though input is over 90% of the cost.

| Set | 10-Ks | Input tokens (m) | Standard price | Batch price |
|---|---|---|---|---|
| Kept | 1,434 | 253 | $1,096 | $548 |
| Kept and open | 1,533 | 270 | $1,168 | $584 |
| Whole pool | 1,687 | 294 | $1,274 | $637 |

About $0.76 a report. This covers the hedge extraction of annual reports only. It leaves out
the quarterly reports, the gold standard for old filings, and reading production. A second
pass over the same documents for production would cost about as much again unless it shares
the document with the first call. An estimate, not a quote, and not a decision to spend.

### Appendix Z (2026-12-20): the open pool questions closed; the rule for failed acceptance checks adopted

Decided before any backfill extraction. No model was called and nothing was spent.

**1. The 99 company-years left open in Appendix Y.** The principle: no new exclusion where the
two rules of the main text already give an answer. A filer is out if it does not own or operate
producing oil and gas properties, or if a pool company consolidates it. Whatever is read carries
its `kind`, so a total can be computed with or without it; what is not read cannot be added
back without another run.

- **Royalty trusts: out (11 trusts, 24 company-years).**
  - 12 company-years fall under the existing rule. SandRidge Energy's 10-Ks for fiscal 2011 to
    2015 say it is the primary beneficiary of its three royalty trusts and consolidates them.
    Chesapeake's 10-Ks for fiscal 2012 to 2014 list the Chesapeake Granite Wash Trust as a
    consolidated variable interest entity.
  - The other 12 (seven trusts) are out under a clarification added here: a trust that only
    holds a net profits or royalty interest carved out of a sponsor's properties is not counted
    as a producer. What their 10-Ks show: in five the hedge contracts were entered into by the
    sponsor and the trust receives a share of the settlements (MV Oil, VOC Energy, Pacific
    Coast Oil, Whiting USA Trust II, Permianville); one mentions no hedge contracts (Gulf Coast
    Ultra Deep); one is itself a party to hedges, natural gas only (ECA Marcellus Trust I).
  - Cost: the contracts of four sponsors outside the pool, seen only through these trusts,
    are not in the database. One sponsor, Whiting, is a pool company and is read from its own
    reports.
- **Independent mineral and royalty owners: in (5 companies, 26 company-years).** They own
  interests in producing properties and no pool company consolidates them. Three hedge on
  their own account: Black Stone and Kimbell print tables of open oil swaps, and Sitio entered
  into swaps and collars in 2022. Brigham Minerals had no contracts in place at the end of
  either of its two pool years, and Dorchester says it does not plan to hedge; for those two
  the expected result is zero rows, which is itself the answer for an unhedged company. The two Viper registrants stay out, as before, because Diamondback
  consolidates them. Their volumes are royalty volumes, not operated production.
- **Service companies with a producing segment, and one midstream and upstream partnership: in
  (3 companies, 49 company-years).** Helix and TETRA owned producing properties through a
  subsidiary for part of their history and hedged its production (Helix's 10-K for 2006
  prints an oil collar; TETRA's for 2008 says its subsidiary hedged). All their pool years are
  read; picking the years by
  hand would add a judgment, and years without the segment should yield no crude rows. Eagle
  Rock owned producing properties alongside its midstream business.
- **Result.** 1,509 company-years kept, 178 dropped, none open. Of those kept, 1,434 are
  producers and 75 are the three kinds above (`mineral_or_royalty_owner`, `oilfield_services`,
  `midstream_and_upstream`). Kept per year: 80 in 2006, 100 in 2014, 51 in 2025.
  `universe/pool_by_year_reviewed_2026-12-19.csv` now has the `kind` column, and any total built
  on this pool is reported with and without the 75.
- **What these choices were made on.** The filings' own statements and counts of hedging terms
  in the downloaded text. No extraction result existed for any of these filings.

**2. Failed acceptance checks: rule adopted.** It replaces the rule of Appendix X and the
proposal of Appendix Y, with one condition added. A filing that fails `pit.check_acceptance`
is explained only if all three hold:

1. at least 10 other 10-Qs and 10-Ks with the same filing date were accepted after 17:30 ET
   that day;
2. at least one filing with that date was accepted later than it;
3. the filer has other reports in the run and all of them pass.

Anything else stops the run. A filing for which EDGAR holds no acceptance time is public from
23:59:59 ET on its filing date and marked `date_only`; this can only be late. The rule is code:
`scripts/explain_acceptance_failures.py`, with tests, output in
`results/acceptance_failures.csv`. On the 1,687 annual reports: five explained, one `date_only`,
none unexplained. `pit.py` is unchanged and the five keep their `fail` status.

The rule was written after these days were seen, and the threshold of 10 has no basis beyond
them: the quietest of the four days has 14 other filings. The rule affects no number in the
database, only whether a run stops. The acceptance time, which is what the panel uses, is never
changed. The threshold is now fixed. Failures met in later runs are out of sample for it, and
one that misses the threshold stops the run and is reported; the threshold is not moved.

**3. Cost estimate, updated for the kept set** (method of Appendix Y).

| Set | 10-Ks | Input tokens (m) | Standard price | Batch price |
|---|---|---|---|---|
| Kept | 1,509 | 267 | $1,155 | $577 |
| of which producers | 1,434 | 253 | $1,096 | $548 |
| of which the three other kinds | 75 | 14 | $59 | $30 |

Still an estimate for the hedge extraction of annual reports only, and not a decision to spend.

### Appendix AA (2026-12-20): a gold sample from old annual reports, drawn and labelled before any backfill

**Why.** Appendix S ended with: a backfill needs its own gold sample from old filings. The
pilot gold standard covers annual reports for fiscal 2024 and 2025 and two quarters after
them. The probes of Appendices R and U showed that the frozen pipeline reads old filings; they
did not measure how well. This appendix draws the sample, records how it was labelled, and
fixes what its opening will decide. No model extraction was run on any of these filings, and
nothing was spent on the API.

**Frame.** The kept annual reports of Appendix Z for fiscal 2006 to 2023, less: 6 for which a
cached model response exists (the Appendix U probe); 11 whose financial statements sit in an
EX-13 exhibit, which neither the labelling viewer nor the frozen extractor reads; 6 whose
EDGAR report date is wrong (DQ-17), since the labels and the extractor both use it. That
leaves 1,382 filings in three eras, cut where the Appendix R probe found the XBRL situation
to change: A, fiscal 2006–2009, no XBRL (305 filings); B, 2010–2013, XBRL without usable hedge
detail or only partly (352); C, 2014–2023, reconciliation available (725).

**Draw** (`scripts/hist_gold_sample.py`, seed 20261220, run once). The frame is shuffled and
read in order; a company is taken at most once; each era is filled to nine. The first six of
an era are the **open set** (`hist`, 18 filings), the next three the **reserve**
(`hist_reserve`, 9 filings). The 27 are entries 28 to 54 of `gold/manifest.json` and are
listed in `gold/hist_sample_2026-12-20.csv`. Equal numbers per era oversample the old years
on purpose. 26 of the 27 are producers and one is a service company with a producing
subsidiary; 4 are companies of the current 29, in years the pipeline has not read. The draw
used no information about what the filings contain.

**Rules: unchanged.** The labelling protocol and the data dictionary are quoted by the frozen
prompt, so editing them would change the extractor. They were applied as they stand.
`docs/gold_labelling_hist_addendum.md` holds practical notes for long annual reports and says
in its first line that it adds no rule. Where an old filing raises a case the rules do not
settle, labellers flag the row, as ground rule 4 already requires.

**Labelling of the open set.** Two labellers per filing, working apart and reading only
through `scripts/gold_view.py`: labeller A, six Claude Fable 5.2 sub-agents; labeller B, six
sub-agents that reported themselves as Claude Opus 5.5, the model of the extractor, as in
Appendix H. Access log: 271 viewer calls by A, 195 by B, 28 by the third reader. The same labellers read each filing's
annual crude production for Appendix AB.
- `scripts/gold_compare.py hist`: A 105 rows, B 107 rows. 105 pairs agree on every evaluated
  field. Two rows appear on B's side only, in two filings; in a third filing the two agree on
  zero rows and differ on `table_as_of`.
- Those three filings went to a third reader (Fable 5.2), who re-read each filing and wrote
  its final file. It kept neither of the one-sided rows, settled the date, and flagged all
  three filings at file level for the author. The other 15 are the mechanical merge of Appendix G.
- Final open set: 105 rows in 18 filings (16 in era A, 43 in B, 46 in C), 46 flagged
  uncertain, 5 filings flagged at file level, 3 filings with no rows.
- The share of flagged rows, 46 of 105, is far above the pilot's 18 of 96. The labellers' reports say
  why, in words: three filings print volumes per month, which the schema cannot hold without
  arithmetic (DQ-21); several old tables never name the pricing index; one position table
  carries no date. These are what old filings look like under rules written for new ones.

**What the main session has seen.** Row counts, flag counts, and the labellers' descriptions
of the cases they could not settle. No volume, price or instrument of any label. One viewer
call by the main session on a reserve filing, a search with no matches made while testing the
tool, is in the access log; the viewer now refuses reserve filings.

**Deviation from §4, as in Appendix H.** §4 says labels are written before the pipeline is
run on any gold filing. The pipeline has been run on other filings since October. It has not
been run on any of these 27, and `cqlhedge.holdback` makes any model call on them fail until
they are opened or released.

**Author's check, blocking (§4).** `scripts/hist_review_sheet.py`, seed 20261220, writes
`gold/review/review_hist.md`: every row flagged uncertain, 30% of the rest, every filing
flagged at file level, and all 18 production figures. That is 46 flagged rows, 18 of the
other 59, 5 filings and 18 figures, 87 items. If more than 5% of the checked rows are wrong,
the author checks every row. Corrections go to `gold/corrections.md`. The
labels are sealed by hash in a later appendix after this check.

**What the opening measures, fixed now.**
- The frozen pipeline (prompt hash `4bfcb77555409615`, `claude-opus-5-5`) is run once on the
  18 filings. Metrics as in §5: recall, precision, per-field accuracy, and the fully-correct
  rate FC over all gold rows; empty filings count as correct if nothing is returned.
- Headline: FC pooled over the 18 filings, with the first pass line of §5, FC ≥ 0.95. Per-era
  figures are reported and carry no pass line; era A has 16 rows, all of them flagged.
- The rule baseline is run on the same filings and the ratio (1 − FC_llm) / (1 − FC_rule) is
  reported. In era A there is no XBRL and the baseline has nothing to read; that is stated
  with the ratio and not counted as a win.
- Reported with and without the three per-month filings of DQ-21.
- Estimated cost of the run: $13, or $14 with output at its 90th percentile (Appendix Y
  method). $15.59 of the $150 cap is unspent.

**What follows from the result.**
- If the pass line is met: the annual-report backfill uses the frozen pipeline as it is, and
  the reserve is released into it unlabelled.
- If it is not met: the result is reported as it is. The 18 opened filings become the dev set
  for old filings. Any changed pipeline is tested once on the reserve, which is labelled and
  sealed first. §6 item 5 asks for a holdout of filings accepted after the opening; no old
  filing can be, so for old filings "fresh" means never read by a model and sealed. The
  reserve is small, nine filings from nine other companies, and that is its limit.

**Not covered.** Old 10-Qs: they need a sample of their own once the list of quarterly
filings exists, and DQ-15 shows they can differ in kind. The 11 EX-13 filers. The layouts of
DQ-19 and DQ-20. With 18 filings and 105 rows this is the size of the pilot test set, with the
same wide intervals.

**A correction to Appendices Q and R, found while preparing this.** They say the plain-text
filing of the history probe was passed to the extractor line by line. It was not; it reached
the extractor with its white space collapsed, and so will the three plain-text annual reports
in the pool. The probe's results stand, as results on collapsed text. Details in DQ-20.

### Appendix AB (2026-12-20): a second reader, for annual crude oil production; defined before it is run

**Why.** The pool of Appendix Z is oil and gas producers of every size and mix, gas companies
included. Cutting it to crude producers above a production threshold needs each company's
crude production in each year. EDGAR has no reliable structured figure (§2, DQ-07), and nobody
can read 1,509 annual reports by hand. This appendix defines a reader for that one number. No
model was called for anything in it.

**Kept apart from the hedge extractor.** The extraction prompt, schema and request were frozen
before the test set was opened and are not touched (`llm.prompt_hash()` is still
`4bfcb77555409615`). The production reader is a separate call with its own prompt
(`prompts/production_v1.md`), rules (`docs/production_protocol.md`), schema and cache
(`src/cqlhedge/production.py`).

**What is read.** Net crude oil and condensate production of the fiscal year, company-wide, as
printed: the same quantity that was read by hand for the pilot ranking (§2). The rules settle
which figure to take when a filing prints several (the printed total; daily before annual;
production before sales; NGLs left out, or flagged when only a combined figure exists). The
reader transcribes the number and its unit; code converts to barrels per day
(`production.to_bpd`). It also returns the one or two earlier years printed in the same
table.

**Only excerpts are sent.** Production sits in a few tables of a long report. A fixed keyword
rule (`production.excerpt`, no model) picks out table rows that mention oil near a production
word and a barrel unit, with the lines around them. The excerpt is a median 12% of the text
over the 1,509 kept reports. If the rule finds nothing, or the model answers that the passages
do not hold the table, the whole filing is sent. The rule was tuned on the dev figures below
and, structurally, on counts of table rows across the pool (DQ-19, DQ-20); it has not been
tuned on the test labels.

**Dev set.** The 30 figures for fiscal 2025 read by hand for the pilot ranking
(`universe/production_manual_2026-10-14.csv` and the additions file; Appendices A and D).
The main session knows these, and the prompt, the excerpt rule, the model and the effort
setting may be changed on them. Excerpt rule on dev, no model call: the printed figure is
inside the excerpt for 30 of 30 (`scripts/production_excerpt_recall.py`).

**Test set.** The 18 annual reports of the old-filing gold sample (Appendix AA), fiscal 2007 to
2022. Each was read for production by the same two independent labellers who labelled its
hedges, under `docs/production_protocol.md`, before any reader was run on it.
`scripts/production_gold.py compare`: the two agree on all 18 (same status, barrels per day
within 0.5%, same NGL flag). 17 report a figure and one is marked not disclosed; 9 are flagged
uncertain by at least one labeller, and the author checks all 18 against the filings
(`gold/review/review_hist.md`, part three). The main session has seen counts only. Excerpt
rule on these labels, counts only: the figure is inside the excerpt for 16 of the 17. The miss
is the longest filing of the sample, where the excerpt runs into its size cap. The rule is
left as it is; that filing depends on the model saying the table is missing.

**Evaluation, fixed now.**
- A filing is correct if the status equals the label's and, where a figure is reported, the
  computed barrels per day are within 0.5% of the label's and the NGL flag is equal.
- The reader's settings (prompt, rules, schema, model, effort, excerpt parameters) are hashed
  together by `production.prompt_hash()`; today it is `217a0fcfcb0793b0`. The hash at freeze is recorded
  in an appendix before the test labels are opened, and the test set is opened once.
- Pass line: at least 17 of the 18 correct, and none on the wrong side of 10,000 bbl/d.
  With 18 filings this is coarse, and it is said so here and not hidden.
- Reported besides: accuracy on dev; how often the whole filing had to be sent; and a check
  that needs no labels. The same company-year is printed in up to three annual reports, as
  the current year in one and as an earlier year in the next two. The share of such pairs
  that agree within 1% is reported, and the disagreements are listed; restatements and
  divestitures make some of them legitimate.

**How the figure would be used (proposal, for the author to confirm before the run).**
- Threshold: 10,000 bbl/d of crude and condensate in the fiscal year.
- A company-year is in the crude-producer panel if that year's figure is at or above the
  threshold. The figure comes from that year's own annual report, so membership is known at
  the same moment as the hedge book it is attached to.
- Hedge extraction is run on every pool year of any company that reaches the threshold in at
  least one year. Which filings get read therefore uses hindsight; which rows count in a
  given year does not. Both columns are released, so a user can apply another rule.
- Company-years whose only figure includes NGLs are kept and flagged.
- Order of work: production first, because it is cheap and decides how many annual reports
  the hedge extractor has to read.

**Cost estimate** (`scripts/production_cost_estimate.py`, `results/production_cost_estimate.csv`).
Input: 34 million tokens of excerpts, plus 16 million for whole filings on the assumption
that 5% need them, added to the 19 reports with an empty excerpt (old gas and coal filers, a
service company after it sold its producing subsidiary). Output tokens are unmeasured:

| Output tokens per report (assumed) | Standard price | Batch price |
|---|---|---|
| 1,500 | $248 | $124 |
| 4,000 | $327 | $164 |

Reading production from whole filings in a second pass would cost about as much as the hedge
extraction itself, $1,155. The characters-per-token figure is the one calibrated for the hedge
extractor; excerpts are denser in numbers, so the input may run somewhat higher.

**Limits.** The reader's code path to the API has been exercised with a stand-in client only
(`tests/test_production.py`). Dev is one fiscal year of 30 large companies; test is 18 filings.
"Net crude oil and condensate as printed" is not one quantity across companies: some totals
include equity affiliates or noncontrolling interests, some filers print sales and not
production, and one test filing covers six months. The record says which, in `measure`,
`includes_ngl` and `notes`, and does not adjust.

### Appendix AC (2026-12-20): a first target for the backfill, reports for 2015 to mid-2022; the filing list and the comparison rules, fixed before any filing in that window is read

An outside reader shared, privately, an industry survey of producer hedging and proposed its
aggregate oil hedge book as the first benchmark for the backfill. The survey is not public.
At the request of the person who shared it, the document, its numbers and its company list stay
out of this repository; what is recorded here is the procedure, counts of our own filings and
a hash of the company list. No model was called and nothing was spent.

**1. Change of order.** The backfill now starts with reports for periods ending 2015-12-31 to
2022-06-30, 27 quarter ends, for the survey's companies. If that reproduces the benchmark, the
series is extended forward to the present. Fiscal 2006 to 2014 comes after that, if at all.
Appendices AA and AB stand as written; the old-filing gold sample still gates any annual report
it holds back, and the production reader is not needed for this stage, because the company list
is given and is not cut by size.

**2. What the benchmark is.** A third party's hand-collected series, described in its own text
in a few sentences: one snapshot of each company's hedge book per quarter, on a date that varies
by company and often falls after the period end; crude oil hedged at a fixed price or with
options, on WTI, Brent and domestic grades; pure basis hedges and NGLs kept apart. It is a
benchmark and not a set of labels. Agreement with it is evidence that the two collections
describe the same thing; disagreement has to be traced to a cause before it means anything.
The accuracy of the extraction continues to rest on gold labels (§4, Appendix AA) and on
nothing in this appendix.

**3. The company list.** Kept in a file outside the repository; SHA-256 of that file:
`1faaf3d2b7a19ce33389c120a766f9a4711f9f7338c2555f97af93415a97aa76`. The survey names 92 companies once renamed and reorganised
companies are written out. Mapped to EDGAR by hand, they are 96 registrants: 94 counted and 2
listed only because they file a second report on a hedge book already counted through a parent.
Three registrants are marked as succeeded by another (a holding company placed on top, a
successor after a reorganisation, a redomiciled parent); in a quarter where the successor
files, the predecessor's report is not counted.

- 88 of the 92 names were already in the pool of Appendices X to Z, which was built from EDGAR
  without this list. The four that were not: a mineral owner below the pool's revenue floor, a
  small producer below it, a utility holding company whose producing subsidiary the survey
  names, and a foreign filer.
- The list is wider than the pool's definition of a crude oil producer: it includes gas
  producers and mineral owners with a few thousand barrels a day. It is followed as given.
- Out of reach: the foreign filer files Form 40-F throughout the window, and one other company
  did so for the first four quarters of it. This project reads 10-Q and 10-K only, so those quarters
  are missing from our side of the comparison and are subtracted from neither side.

**4. The filing list** (`scripts/window_inventory.py`; detail in `data/`, not committed,
because it would reveal the list; `results/window_inventory_summary.csv` by quarter).

- **Counts.** 1,960 original reports fall on the 27 quarter ends; 89 amended reports are not
  listed. 1,932 are counted: 499 annual (one of them a transition report) and 1,433 quarterly,
  from 93 registrants. 28 are not counted: 27 from a second registrant on a hedge book already
  counted, and one second copy of a quarterly report filed twice with identical text, where the
  earliest accepted is kept, as the database has always done. Registrants per quarter: 78 at
  the first, 86 at the most (2018Q2), 48 at the last. No registrant has a missing quarter
  between its first and last report.
- **Quarter assignment.** For three reports EDGAR records the filing date as the period end;
  they are assigned to the last quarter end at least 15 days before filing, the rule already
  used for annual reports. One of them is an annual report that would otherwise land a quarter
  late. One registrant changed its fiscal year and filed a November quarter and a transition
  report to December; the aggregate uses the report that ends on the quarter end.
- **Size.** Every report was fetched and linearised with the extractor's own function. Input
  tokens: median 78,000, 90th percentile 193,000, largest 291,000. The layout of DQ-19, a
  report with no HTML tables, occurs in nine of them, six quarterly.
- **Gold.** Six annual reports in the window belong to the old-filing gold sample, four to the
  open set and two to the reserve. They are held back.
- **Acceptance times.** 1,925 of the 1,932 pass `pit.check_acceptance`. Seven fail. Under the
  rule of Appendix Z, after auditing five more filing days (`results/filing_day_audit.csv`),
  three are explained and four are not (DQ-22). The four are quarterly reports whose acceptance
  time is later than their recorded filing date allows: three accepted in the evening and dated
  that day, on days when no or almost no other report was, and one accepted the next morning.
  EDGAR's own records point to the filing date having been moved back afterwards: three of the
  four headers carry a date of filing-date change 3 to 13 days later, and for three of the four
  the daily index of the following day lists the report under that following day. The rule is
  not changed here. As it stands, these four stop a run; none is in the stage 1 quarter. What
  to do with them is for the author to decide before stage 2. The panel keys on acceptance
  time, which in all four is the later of the two.
- **Cost** (method of Appendix Y, calibrated on 260 paid calls). Ten of the reports were
  already extracted in the history probe and are left out.

| Set | Reports | Input tokens (m) | Standard price | Batch price |
|---|---|---|---|---|
| Whole window, still to read | 1,922 | 195 | $898 | $449 |
| of which annual | 498 | | $399 | |
| of which quarterly | 1,424 | | $499 | |
| Stage 1, period ending 2022-06-30 | 48 quarterly | 3.4 | $17 | $8 |

  About $0.80 per annual report and $0.35 per quarterly report. An estimate, not a decision to
  spend: $15.59 remains under the current cap of $150, so stage 1 at the standard price needs
  the cap raised. The batch price assumes a wrapper that sends the frozen request through the
  batch endpoint; that wrapper does not exist yet and `llm.py` is not to be changed.

**5. How our series is built for the comparison.** Fixed now.

- **Rows.** Same as the existing aggregates (`scripts/build_database.py`, Appendix W): crude
  oil; swap, two-way collar, premium collar, three-way collar, purchased put, put spread; a
  single outright price index; status open; original filings only. Basis swaps, roll swaps,
  sold calls and sold puts printed on their own, and swaptions are left out.
- **Unit.** Total barrels from the day after the snapshot date to the last settlement day,
  split by calendar year of settlement (`src/cqlhedge/tenor.py`).
- **Snapshot date, two variants, both reported.** *Period end*: rows that are not subsequent
  events, counted from the day after the period end. This is the definition used so far.
  *Latest*: all open rows including subsequent events, counted from the day after the later of
  the period end and the filing's `table_as_of`. The survey's dating matches the second more
  closely, so the second is the one compared first; the gap between the two is reported, since
  it is itself a finding about how much is added between the balance sheet date and the filing.
- **One hedge book, one registrant.** Per item 3.
- **Quarter labels.** One of the survey's figures labels a snapshot by the calendar quarter in
  which it was taken, another by the reporting quarter. This is inferred from the figures (the
  first has one more point than the second, and a calendar year's hedges last four snapshots in
  it), and is not stated in the text. Our series is keyed by period end.

**6. Stage 1: one quarter, company by company.** Reports for the period ending 2022-06-30. The
survey prints, for that snapshot, each surviving company's hedged share of a baseline output
for each of the next five quarters, and the baseline. Share times baseline gives barrels per
day per company per quarter, to the precision of two rounded figures.

- For every company and quarter: our barrels per day, the survey's implied figure, the ratio.
- Reported: how many company-quarters agree within 10%, how many are zero on both sides, and
  for every other one a cause from this list, assigned after looking at the filing:
  snapshot date; instrument scope (for example sold options, swaptions); index scope; a source
  other than the 10-Q; rounding of a small baseline; the survey's figure not reproducible from
  the filing; an extraction error; not determined.
- An extraction error found this way is logged in the data quality log with the filing and the
  row. It does not change the frozen pipeline. Any change it later motivates is evaluated only
  as §6.5 allows.
- No pass mark is set on agreement with the survey, because the survey is not ground truth.
  What is fixed in advance is what gets reported and how a difference is classified.

**7. Stage 2: the full window.** Run only after stage 1 has been read and a budget set.

- The aggregate by snapshot and settlement year, both variants, against the survey's two
  aggregate figures, read off the page.
- Composition: the survey's totals may or may not include companies that left its sample. Both
  versions of our total are computed.
- The annual reports in the window that belong to the old-filing gold sample stay held back
  until Appendix AA's set is opened or released; `cqlhedge.holdback` enforces it.
- Proposed, for the author to confirm: before stage 2, a gold sample of quarterly reports drawn
  from this filing list and labelled under the unchanged protocol. The frozen extractor has
  been tested on 10-Qs from 2024 on and probed on 30 older filings (Appendices Q, R); no
  labelled 10-Q from 2016 to 2022 exists.

**8. What is published.** Our own series and the method. The survey's numbers are not, and
neither is any statistic from which they could be recovered given our public series: no
quarter-by-quarter ratios. Published summaries are limited to counts and shares (how many
company-quarters agree, the split of causes) and to the range of the aggregate ratio. The
detailed comparison stays outside the repository.

**Limits.** The mapping from names to registrants was made by hand and by one reader. The
survey's method is known only from its own short description. A match on the aggregate can
hide offsetting differences, which is why stage 1 is company by company. Quarters reported on
Form 40-F are missing. Fiscal years that end off the calendar quarter are assigned to the
nearest calendar quarter end.

### Appendix AD (2026-12-20): stage 1 of Appendix AC run; one quarter set against the survey, company by company

**What was run.** The frozen pipeline (prompt hash `4bfcb77555409615`, unchanged) on the 48
quarterly reports for the period ending 2022-06-30 that the filing list of Appendix AC counts,
one call each, none repeated (`scripts/run_inventory_quarter.py`). Cost $17.06 against an
estimate of $16.54; $151.47 spent in total, under a cap the author raised to $170 for this run.
The rows and the raw responses are kept outside the repository for now, because accession
numbers would give away the company list; whether they can be published is an open question
and a limit on how far this appendix can be checked from outside.

**What came back.** 350 rows from 37 reports; 11 reports with no crude oil position. No row
failed validation. The extractor flagged 55 rows and 9 whole reports as uncertain. 16 rows in
three reports are subsequent events. Of 836 printed numbers, 767 (91.7%) equal an XBRL fact in
the same filing. 41 hedge-related XBRL facts in 13 reports are not matched to a row; §5 asks
for none, and these have not been examined yet.

**The comparison**, by the rules of Appendix AC item 6, with the *latest* snapshot variant.
The survey lists 49 companies for this snapshot; 48 are read, the other files Form 40-F. Five
quarters each gives 240 company-quarters.

| | Company-quarters | Share |
|---|---|---|
| Zero on both sides | 77 | 32.1% |
| Within 10% | 123 | 51.3% |
| Outside 10% but inside the rounding of the survey's two printed figures | 8 | 3.3% |
| Differ | 32 | 13.3% |

Leaving out the cells that are zero on both sides, 131 of 163 agree. 36 of the 48 companies
agree in all five quarters. Summed over the 48, our barrels per day divided by the survey's
range from 0.87 to 1.05 across the five quarters (0.85 to 1.01 with the period-end variant).
Our own total for these 48 reports, in barrels after the snapshot date: 409 million with the
latest variant, 396 million with the period-end variant.

**The 32 cells that differ**, each traced to the filing and the extracted rows:

| Cause | Cells | Companies |
|---|---|---|
| A source other than the 10-Q | 20 | 6 |
| Instrument scope | 3 | 1 |
| The survey's figure not reproducible from the filing | 3 | 1 |
| Not determined | 3 | 1 |
| Our aggregation rule (not on the list fixed in advance) | 1 | 1 |
| Snapshot date | 1 | 1 |
| Rounding of a small baseline | 1 | 1 |
| Extraction error | 0 | 0 |

- *A source other than the 10-Q.* One company's report gives oil derivatives only as a
  notional total per instrument type, with no settlement periods or prices, so under the
  labelling rules it yields no rows; this is the largest single gap. Five reports print one
  figure for a calendar year, which we spread evenly over it, while the survey's quarters within
  that year are uneven. For those five the disagreement is about shape within the year.
- *Instrument scope.* The survey's figure matches ours once swaptions are added. We leave them
  out as the counterparty's option.
- *Not reproducible.* The report prints four swap lines; the survey's figure equals two of them.
- *Not determined.* Swaptions and sold calls, which we leave out, cover most of the gap, and the
  survey's snapshot is a month later. The two cannot be separated from the filing.
- *Our aggregation rule.* The extraction is right: the report shows a quarter's swaps fully
  offset by opposite contracts, and the rows carry `status` `offsetting`. The aggregate counts
  `open` rows and ignores `offsetting` ones, so it reports a hedge where the net is zero. See
  finding 1.
- *Snapshot date.* See finding 2.

No extraction error was found, but this is weaker than it sounds. Cells that agree were not
checked against the filings, a cell can agree by offsetting errors, and the survey is not
ground truth. It is one quarter of recent, well-formatted reports.

**Three findings about method.**

1. **Offsetting positions are not netted** (DQ-23). The aggregate of `scripts/build_database.py`
   and Appendix W should subtract `offsetting` rows from `open` rows of the same kind and
   period. The published database has no offsetting row (all 1,255 rows are open), so no
   published number is affected. This run has nine, in two reports. The numbers above are as the
   rule fixed in advance gives them. A netting rule is proposed for stage 2 and for the
   database; it is written after seeing this comparison and is the author's to adopt.
2. **A full table dated after the period end is not read.** The labelling rules say to label
   the period-end table when a report prints both. So the *latest* variant picks up hedges
   reported as subsequent events, and not a later table that restates the whole book. At least
   two of the 48 reports print such a table, and the survey used it. The two variants differ by
   3% in total barrels here. Reading the later table would be a change to the rules the frozen
   prompt quotes, which §6.5 governs.
3. **Annual and total-only disclosure.** A database built from 10-Qs cannot give the quarterly
   shape inside a year for filers that print one figure per year, and gives nothing for a filer
   that prints totals only. The stage 2 comparison is by calendar year of settlement, which
   the first of these does not affect.

**Not done.** Stage 2 has not been run and no budget is set for it. Still open from Appendix
AC: the four unexplained acceptance checks (DQ-22) and whether to label a gold sample of
quarterly reports from the window first.

### Appendix AE (2026-12-23): the 41 unmatched XBRL facts of Appendix AD, examined

Appendix AD left 41 hedge-related XBRL facts in 13 reports that no extracted row accounts for.
§5 asks for none. Each was traced to the filing text and the rows. No model was called.

| What the fact is | Facts | Reports |
|---|---|---|
| A subtotal of rows we have, or the average price of one; the rows add up to it exactly | 8 | 3 |
| Not crude oil: propane swaps, and natural gas the filer tagged in barrels under an oil member | 8 | 3 |
| The low and high of a price range printed beside the average we record | 8 | 1 |
| The same volume in another unit: a monthly average, or a period total beside a daily rate | 6 | 2 |
| A price the schema has no field for, kept in the row's notes: a swaption strike, a put price net of premium | 6 | 4 |
| Notional totals per instrument type in the report that yields no rows (Appendix AD) | 4 | 1 |
| Not a derivative: a ceiling-test price caught by the concept filter | 1 | 1 |

None points to a missing or a wrong row, apart from the four that belong to the total-only
report already counted in Appendix AD. The check of `reconcile.py` is one-sided here: it
flagged 41 facts and all 41 are explained by how filers tag, which says the rows cover what
XBRL holds and says nothing about table cells a filer did not tag.

Two things it does show. The out-of-scope filter of `reconcile.py` treats a fact in barrels
priced at $20 or more as crude oil, so propane passes, and it trusts the filer's member, so
gas tagged under an oil member passes. And the schema records no price for a swaption; the
strike is in `notes` only. Neither is changed here.

### Appendix AF (2026-12-23): follow-up to stage 1; a spot check, a correction to Appendix AD, earnings releases as a source, and the aggregation script

No model was called for any of this.

**1. Spot check of cells that agree.** Appendix AD checked only the cells that differ. Of the
131 agreeing cells that are not zero on both sides, 20 were drawn with a fixed seed before any
was looked at (15 reports). The 27 counted rows behind them were read against the position
tables in the filing text: volume, prices and settlement period match in all 27, and no
in-scope crude line for those quarters is missing from the rows. Zero errors in 20 puts the
share of agreeing cells with a wrong row below about 14% at 95% confidence, no tighter. The
reader was the session that ran the comparison, reading linearised text.

**2. Correction to Appendix AD.** Two of its cause assignments were wrong or incomplete. Both
were settled by reading the companies' earnings releases (8-K, Exhibit 99), which had not
been opened when AD was written.

- The three cells put under *instrument scope* belong under *a source other than the 10-Q*.
  The 10-Q shows a swaption for the following year; the release, with a table dated a month
  after the period end, shows no such swaption and a three-way collar of the same volume. The
  survey's snapshot date for this company is the date of the release's table. Adding the
  swaption to our figure matched the survey only because the two volumes are equal.
- The three cells put under *not determined* are determined: the survey's figure equals the
  release's swaps and collars, the collars being absent from the 10-Q, plus the swaptions we
  leave out. Two causes at once.

| Cause, corrected | Cells | Companies |
|---|---|---|
| A source other than the 10-Q | 23 | 7 |
| A source other than the 10-Q, and instrument scope | 3 | 1 |
| The survey's figure not reproducible from the filing | 3 | 1 |
| Our aggregation rule | 1 | 1 |
| Snapshot date | 1 | 1 |
| Rounding of a small baseline | 1 | 1 |
| Instrument scope alone; not determined; extraction error | 0 | 0 |

The counts of cells that agree and differ are unchanged.

**3. Earnings releases.** For the nine companies behind the first, second and fifth rows of
that table, the release filed for the same quarter was read.

- In five, the release text has a crude oil hedge table. In two of them the table is by
  quarter where the 10-Q prints one figure for the year, and the survey's quarterly figures
  equal the release's. In one it is by quarter for the current year only. In two it is dated
  about a month after the period end and differs from the 10-Q's.
- In four, the release text has no hedge table; one attaches slides as images. Where the
  survey got its quarterly shape for these is not known.
- For the five, the survey's snapshot date equals the date of the release's table. The
  survey's main source is likely the release, not the 10-Q.
- The releases were accepted by EDGAR on the same day as the 10-Q or the day before.
- A rough text screen over all 48 companies finds a crude hedge table in the release of about
  20 of the 47 that filed one in the window. The screen was not checked company by company;
  it missed two tables that had been read by hand before a looser version found them.

So a second public, timestamped source exists for part of what the 10-Q lacks: quarterly
shape and a later snapshot. It does not cover every company. Reading it would be a new
extraction task on a different kind of document, with its own gold sample; nothing is decided.

**4. Aggregation script.** `scripts/window_aggregate.py` builds the series of Appendix AC item
5 from the per-quarter runs: total barrels after the snapshot, by calendar year of settlement,
for both snapshot variants. It also computes the netting proposed in DQ-23 next to the rule
fixed in advance: within one filing, instrument class, index and settlement month, open
volume less offsetting volume, not below zero. On the stage 1 quarter it reproduces Appendix
AD (396 and 409 million barrels); with netting these are 387 and 399. The netting rule is
still a proposal.
