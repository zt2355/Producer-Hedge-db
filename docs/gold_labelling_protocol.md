# Gold-Standard Labelling Protocol

Fixed on 2026-11-13, before any gold filing was opened (PREREG.md §4, Appendix E). Field
definitions and mapping tables are in `docs/data_dictionary.md`; read that file first. This
file adds only what a labeller needs beyond it.

## Ground rules

1. Read the filing **only** through `scripts/gold_view.py` (plain text, all XBRL removed, every
   access logged). Do not open the filing's HTML, XBRL instance, or any pipeline output, and do
   not fetch anything from sec.gov yourself.
2. Label **crude oil (including condensate) positions only**. Natural gas, NGL, interest-rate,
   and foreign-exchange derivatives are out of scope.
3. Transcribe; do not compute. Enter numbers as printed, after applying the table's stated unit
   (e.g., "MBbl" × 1,000). `volume_bpd` is computed by code and must not be entered.
4. When a rule below does not settle a question, choose the reading you think is right, set
   `uncertain: true`, and say why in `uncertain_reason`. Uncertain rows are all checked by the
   author; an honest flag is better than a confident guess.

## What is a row

- One row per **printed line** of a table (or sentence) of derivative positions: one
  instrument × one pricing index × one settlement period, at the **finest granularity printed**.
  If a table prints quarters and an annual total, label the quarters and skip the total.
- Label every crude position the filing prints in its derivative-position disclosures: the
  notes to the financial statements, MD&A, Item 3 / Item 7A, and subsequent events.
- The same position printed in several places is **one row**; list every place in
  `source_locations`. If the printed values differ between places, use the notes value, flag
  the row uncertain, and describe the conflict.
- Two printed lines with the same instrument, index, and settlement period (e.g., two tranches
  at different prices) are **two rows**. Do not merge or average them.
- Do **not** label: fair-value or gain/loss tables, sensitivity analyses, volumes settled during
  the reporting period, physical sales contracts, or embedded derivatives without a
  volume-and-price table.

## Dates and status

- `table_as_of` (file level) is the date the main position table is stated as of.
- **Period-end tables** ("As of June 30, 2025, ..."): rows are `status: open`,
  `subsequent_event: false`.
- **Rows whose settlement period ended on or before the period end** but which the position
  table still prints (e.g., marked closed or settled): `status: closed`.
- **Rows printed as offsetting** another position (e.g., "offsetting swaps", "sold swaps" that
  close a bought position): `status: offsetting`.
- **Explicit subsequent-event disclosures** ("Subsequent to June 30, 2025, the Company entered
  into ...") with their own volumes and prices: separate rows with `subsequent_event: true`.
- **A full position table stated as of a later date** (e.g., Item 3 "as of July 28, 2025"):
  - if the filing also has a period-end table, do **not** label the later table; mention it in
    `labeller_notes`;
  - if it is the only table, label it with `subsequent_event: false`, set `table_as_of` to its
    date, and flag every row uncertain with reason "table as of later date".

## Field notes

- `settle_start`, `settle_end`: apply the settlement-period rules of the data dictionary.
  A bare year that contains the period end means the remaining months of that year.
- `volume_as_printed`: barrels per day if the table prints a daily volume (`volume_basis:
  per_day`), otherwise total barrels over the settlement period (`total`). If both are printed,
  enter the daily volume. Apply the unit multiplier.
- Prices: weighted averages in $/bbl exactly as printed. For which strike goes in which field,
  see the data dictionary table "Price fields required for each instrument". Use the `cols`
  mode of `gold_view.py` to assign numbers to header columns; empty cells are dropped from the
  text, so position alone is not reliable.
- `differential`: signed as printed; parentheses mean negative.
- `index`: as stated in the table, its caption, a footnote, or the paragraph introducing the
  table. If the filing never names the index for a row, enter the most plausible value and
  flag the row uncertain.
- `index_reference`: for basis instruments, the reference leg (usually `WTI`); otherwise "".
- `deferred_premium`: only if printed per barrel for that row.
- `instrument_as_printed`, `index_as_printed`, `settle_as_printed`: the printed labels.
- `source_quote`: the printed table line (and footnote text if you relied on it), copied
  verbatim, so that a human can find and check the row in under a minute.
- `source_locations`: e.g., `["Note 5 Derivative Instruments", "Item 3"]`.
- A structure not in the instrument list goes under `other` (or `swaption_or_extendable`) with
  the terms described in `notes`, flagged uncertain.

## Filings with no crude positions

Set `no_crude_positions: true`, leave `positions` empty, and copy into `no_position_evidence`
the sentence(s) showing it (e.g., "The Company had no outstanding commodity derivative
contracts at ..."), or describe what was searched if the filing is silent. A filing that
discusses crude derivatives only in aggregate (fair values, notional exposure limits) without
any per-position volume and price has no rows; say so in `labeller_notes`.

## File format

One JSON file per filing at the path given by `gold/manifest.json` entry *N*:
`gold/labels/<set>/<cik>_<period_end>_<form>.json`.

```json
{
  "cik": 1486159, "company": "Chord Energy Corp", "set": "dev",
  "form": "10-Q", "period_end": "2025-06-30", "accession": "...", "url": "...",
  "labeller": "labeller-A", "labelled_on": "2026-11-13",
  "table_as_of": "2025-06-30",
  "no_crude_positions": false, "no_position_evidence": "",
  "labeller_notes": "",
  "positions": [
    {
      "instrument": "three_way_collar", "index": "WTI",
      "settle_start": "2026-01", "settle_end": "2026-12",
      "volume_as_printed": 4230000, "volume_basis": "total",
      "sub_floor_price": 51.07, "floor_price": 65.80, "ceiling_price": 77.51,
      "status": "open", "subsequent_event": false,
      "instrument_as_printed": "Three-way collar", "index_as_printed": "NYMEX WTI",
      "settle_as_printed": "2026", "index_reference": "",
      "source_locations": ["Note 6 Derivative Instruments"],
      "source_quote": "Crude oil | 2026 | Three-way collar | 4,230,000 | Bbls | 51.07 | 65.80 | 77.51",
      "notes": "",
      "uncertain": false, "uncertain_reason": ""
    }
  ]
}
```

Price fields that do not apply are omitted (or `null`). Before finishing, run
`python3 scripts/gold_check.py <file>` until it prints "通过" (pass).

## Independence and review

- Dev filings: one labeller per company. Errors found later during dev iteration are corrected
  in place and logged in `gold/corrections.md`.
- Test filings: two labellers work independently (`gold/labels_a/`, `gold/labels_b/`); an
  adjudicator who re-reads the filing writes the final file in `gold/labels/` and flags every
  row on which the two disagreed as uncertain. The main development session never reads test
  labels; it sees only row counts.
- The author's blocking check (PREREG §4) applies to the final files.

## Rulings added after dev labelling (v2, 2026-11-13, before any test filing was opened)

The six dev labellers reported cases the text above did not settle. These rulings bind test
labelling and the extraction pipeline alike.

**Instrument and index**
- A line printed as a roll (NYMEX roll, roll swap, roll differential swap) is `roll_swap` with
  `index` = `NYMEX_ROLL`, whichever table it sits in and whatever index the table prints
  (some filers print it inside "basis swaps" or with index "WTI Cushing"). The printed index
  goes in `index_as_printed`; `index_reference` is "". This alone is not a reason to flag.
- "Collars" with a floor and a ceiling and no premium are `two_way_collar`.
- "Puts" printed without saying bought or sold are `purchased_put`. A "Strike Price" column
  goes to `floor_price` for purchased puts, `ceiling_price` for sold calls, `sub_floor_price`
  for sold puts.
- `differential` records the printed sign only. If the text describes the direction differently
  (e.g., a positive number called a "deduction"), say so in `notes`; do not flag.
- Commodity follows what is hedged, as the filing classifies it, not the pricing index or the
  unit. NGL products quoted in barrels (ethane, propane, butane, natural gasoline) are not
  crude. A gas sales contract priced off Brent is not crude. Condensate grouped by the filing
  with oil is crude.
- Not positions: contingent consideration or earn-outs linked to oil prices; expired transport
  or buy/sell derivative contracts; summary sentences giving only total hedged volumes or
  percentages without prices.

**Rows**
- One printed line that carries two instruments side by side (e.g., swaps on the left, collars
  on the right) is split into one row per instrument.
- If both a total and a daily volume are printed, enter the daily volume and put the printed
  total in the row's `notes`.
- Printed labels that differ in spelling between places: use the notes' spelling.

**Dates**
- "Q1–Q4 2025", "Q3–Q4 2025" and the like are read literally.
- The bare-year rule applies to subsequent-event rows too: a year containing the period end
  means the remaining months, a later year the whole year, even if the contracts were entered
  part-way through. Volumes printed as totals are spread over that period; the resulting
  daily volume can understate the true rate, which is a property of the disclosure, not an
  error. Do not flag for this alone.
- A settlement label that looks like a misprint (e.g., a four-month "quarter") is entered as
  printed and flagged uncertain.

**Subsequent events and later-dated tables**
- An explicit disclosure of positions entered after the period end, with their own volumes and
  prices, is labelled with `subsequent_event: true` wherever it is printed (notes, MD&A,
  Item 3 / 7A).
- A table that combines period-end positions with later additions ("as of June 30 and
  additional contracts entered into through July 31") is a later-dated table: not labelled
  when a period-end table exists. Do not derive rows by subtracting one table from the other.
  Do not list it in `source_locations`, even where its numbers equal the period-end table.
- Positions assumed through an acquisition closed after the period end and printed in their own
  table are labelled with `subsequent_event: true` and flagged uncertain.

**File level**
- `file_uncertain` (true/false) and `file_uncertain_reason` are added to the file header. Set
  it when the conclusion about the filing as a whole rests on inference: no explicit statement
  that there are no crude positions, or doubt about whether a table is in scope. The author
  checks every file flagged this way.
- `company` is the name in `gold/manifest.json`.

**`source_quote`**
- Copy the printed line. If the period or the instrument is printed on a heading line above,
  prepend that heading joined by " | ". If you relied on a footnote, append
  " // footnote: " and its text.
