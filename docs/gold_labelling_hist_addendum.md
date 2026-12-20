# Labelling Old Annual Reports: Practical Notes

Written 2026-12-20 (PREREG.md Appendix AA), before any of the sampled filings was opened.

**This file adds no rule.** `docs/gold_labelling_protocol.md` and `docs/data_dictionary.md`
apply exactly as they stand, including the rulings at the end of the protocol. They were
written from filings of 2024 to 2026 and are frozen: the extraction prompt quotes them, and
the point of this sample is to measure how the frozen pipeline does on older filings under
the same rules. Where an old filing raises a case those rules do not settle, do what ground
rule 4 says: enter the reading you think is right, set `uncertain` to true, and give the
reason. Do not invent a convention and apply it silently.

## The filings

- 27 annual reports for fiscal years 2006 to 2023, entries 28 to 54 of `gold/manifest.json`.
  Entries with `set` = `hist` are labelled now. Entries with `set` = `hist_reserve` are not
  opened by anyone until a later appendix says so.
- Read them only through `scripts/gold_view.py N ...`, with `GOLD_VIEWER` set to your
  labeller name (`hist-A` or `hist-B`).
- An annual report is several times longer than a quarterly one. Hedge positions are usually
  in Item 7A (Quantitative and Qualitative Disclosures About Market Risk), in a note to the
  financial statements called derivative, hedging, or financial instruments, sometimes in
  Item 7 (MD&A) under liquidity or commodity price risk, and in a subsequent-events note.
  Search for all of them before deciding what the rows are:
  `find 'swap|collar|floor|ceiling|put|call|hedg|derivativ|NYMEX|WTI'`.
- Old filings often state the position table as of a date in February or March, after the
  fiscal year end. The existing rule on later-dated tables covers this.

## The files

- Hedge labels: `gold/labels_a/hist/<cik>_<period_end>_<form>.json` for labeller A,
  `gold/labels_b/hist/...` for labeller B, in the format of the protocol, with `"set": "hist"`.
  Check each with `python3 scripts/gold_check.py FILE`.
- Production labels (a separate, much smaller task on the same filing; rules in
  `docs/production_protocol.md`): `gold/production_a/hist/...` or `gold/production_b/hist/...`.
  Check each with `python3 scripts/production_gold.py check FILE`.

## Independence

Labellers A and B do not read each other's files, any file under `gold/labels/`,
`gold/production/`, `gold/compare/`, or `gold/review/`, any pipeline output (`output/`,
`results/`, `data/`), or the filing from any source other than `gold_view.py`.
