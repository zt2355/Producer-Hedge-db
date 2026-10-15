# Data Dictionary: Producer Hedge Positions

Code: `src/cqlhedge/schema.py` (`HedgePosition`, `validate`). Evaluated fields are those listed
in PREREG.md §3. Interpretation rules below were set on 2026-10-14 from dev companies'
non-gold filings only (PREREG Appendix B).

## Row definition

One row = one disclosed hedge position: company × filing × commodity × instrument × pricing
index × settlement period. The same position printed in several places of one filing (notes,
MD&A, Item 3) is **one row** with several `source_locations`. If the printed values differ
between places, the notes value is used and the conflict is logged in `notes` and the data
quality log.

## Fields

### Identification

| Field | Type | Definition |
|---|---|---|
| `cik` | int | SEC Central Index Key of the filer |
| `accession` | str | Filing accession number |
| `form` | str | 10-Q, 10-K, 10-Q/A, 10-K/A |
| `period_end` | YYYY-MM-DD | Reporting period end of the filing |
| `commodity` | enum | crude_oil, natural_gas, ngl. The pilot evaluates crude_oil only |

### Evaluated fields

| Field | Type | Definition and rules |
|---|---|---|
| `instrument` | enum | Payoff structure only; the underlying goes in `index`. See mapping table below |
| `index` | enum | Underlying price. See mapping table below |
| `settle_start`, `settle_end` | YYYY-MM | First and last settlement month (see settlement rules) |
| `volume_bpd` | float | Volume in bbl/d over the settlement period (MMBtu/d for gas). Totals are divided by the calendar days from the first day of `settle_start` to the last day of `settle_end` |
| `volume_basis` | enum | `per_day` or `total`, as printed. If the table prints both, `per_day` |
| `swap_price` | $/bbl | Weighted average fixed price of a swap |
| `floor_price` | $/bbl | Purchased put strike (the floor of a collar or put spread, or a standalone purchased put) |
| `sub_floor_price` | $/bbl | Sold put strike (three-way collar, put spread, or standalone sold put) |
| `ceiling_price` | $/bbl | Sold call strike |
| `differential` | $/bbl | Basis or roll swap differential, signed as printed (parentheses = negative) |
| `deferred_premium` | $/bbl | Premium payable at settlement; empty if none or not disclosed |
| `status` | enum | `open`; `closed` (settled or monetized but still shown); `offsetting` (entered to offset another position) |
| `subsequent_event` | bool | True if the position was entered after `period_end` and printed in a subsequent-events disclosure |

Price fields required for each instrument (all others must be empty):

| `instrument` | Required prices |
|---|---|
| swap | swap_price |
| two_way_collar, premium_collar | floor_price, ceiling_price |
| three_way_collar | sub_floor_price, floor_price, ceiling_price |
| purchased_put | floor_price |
| put_spread | sub_floor_price, floor_price |
| sold_call | ceiling_price |
| sold_put | sub_floor_price |
| basis_swap, roll_swap | differential |
| swaption_or_extendable, other | none fixed; describe in `notes` |

### Supplementary (not evaluated)

`volume_as_printed`, `index_as_printed`, `index_reference` (reference leg of a basis
instrument, e.g. WTI), `instrument_as_printed`, `settle_as_printed`, `source_locations`,
`xbrl_fact_ids`, `extraction_method` (llm / rule / manual), `notes`.

## Mapping tables

### Instrument

| Printed (examples) | `instrument` |
|---|---|
| Fixed price swaps, Price swaps, Fixed swaps | swap |
| Collars, Two-way collars, Costless collars, Price collars | two_way_collar |
| Three-way collars, Three-way price collars | three_way_collar |
| Collars with a premium paid | premium_collar |
| Puts, Purchased puts, Put options | purchased_put |
| Put spreads | put_spread |
| Sold calls, Call options sold | sold_call |
| Sold puts | sold_put |
| Basis swaps, Basis differential swaps | basis_swap |
| Roll swaps, Roll differential swaps, NYMEX roll | roll_swap |
| Swaptions, Extendable swaps | swaption_or_extendable |
| Basis puts (e.g., Diamondback WTI–Brent) | purchased_put with `index` = WTI_BRENT |

### Index

| Printed (examples) | `index` |
|---|---|
| WTI, NYMEX WTI, WTI Cushing, Argus WTI Cushing | WTI (same contract, Cushing delivery) |
| Argus WTI Midland, Midland Sweet, WTI Midland | WTI_MIDLAND |
| Argus WTI Houston, Magellan East Houston (MEH) | WTI_HOUSTON |
| ICE Brent, Brent | BRENT |
| WTI/Brent, WTI–Brent | WTI_BRENT |
| NYMEX roll, Calendar month average roll | NYMEX_ROLL |
| WCS, LLS | WCS, LLS |

For a basis swap, `index` is the location leg (e.g., WTI_MIDLAND) and `index_reference` the
reference leg (usually WTI). If the location is only in a footnote, read the footnote.

## Settlement period rules

1. Ranges are read as printed: "October 2025 – December 2025" → 2025-10 … 2025-12;
   "Q3–Q4 2026" → 2026-07 … 2026-12; "Jan.–Jun. 2027" → 2027-01 … 2027-06.
2. A calendar-year label that contains `period_end` means the **rest of that year**: "2025" in
   a 2025-09-30 filing → 2025-10 … 2025-12. A later year means the whole year.
3. Relative years in XBRL members (`YearOne`, `YearTwo`) are resolved against the calendar
   year of `period_end` (YearOne = that year), and must agree with the year printed in the
   HTML table.
4. A table labelled "remainder of year" or similar follows rule 2.

## Known disclosure patterns (from dev non-gold filings)

- Continental (2025-09-30): per-day volumes; swaps, collars, roll swaps on WTI.
- Chord (2025-09-30): total barrels per year; two- and three-way collars and swaps; the same
  subsequent-events table appears in the notes and in MD&A.
- Permian Resources (2025-09-30): prints both total and per-day volumes; basis swap location
  in a footnote; separate roll differential swaps.
- Devon, Diamondback, EOG: see `docs/data_quality_log.md` DQ-02 to DQ-05.
