# Reading Annual Crude Oil Production from a 10-K

Fixed on 2026-12-20 (PREREG.md Appendix AB), before any label was written and before the
reader was run on any filing. Human labellers and the model follow the same rules.

## What is read

One figure per fiscal year: the company's **net crude oil and condensate production** for
the fiscal year the 10-K covers, as the filing prints it. It is used to rank companies by
size and to apply a production threshold. It is not a hedge position and has nothing to do
with derivative tables.

- **Company-wide.** All countries and segments together: the line the filing prints as the
  company's total.
- **Net.** The company's share after royalties, which is what filings call "net production".
  If the filing prints only gross (8/8ths) volumes, enter them and flag the record uncertain.
- **Crude oil and condensate together, without NGLs.** Natural gas liquids, natural gas,
  bitumen, and synthetic crude oil are left out when the filing prints them on their own
  lines.

## Rules

1. **Transcribe; do not compute.** Enter each number exactly as printed and choose its unit
   from the list below. Do not multiply by 1,000, divide by 365, or add lines together; code
   does all of that.
2. **Take the printed total.** If the table has a company total for oil, that one line is the
   only component. If it prints oil only by country, segment, or area with no total, enter
   every such line as a component; code adds them.
3. **Oil and condensate on separate lines** are entered as separate components.
4. **Daily before annual.** If the filing prints both a daily average and an annual total for
   the same year, enter the daily average and mention the annual total in `notes`.
5. **Production before sales.** If the filing prints production volumes, use them
   (`measure` = `production`). If it prints only volumes sold, use those (`measure` = `sales`).
6. **Which table.** Use the operating table that states the year's volumes by product, in
   Item 1 or 2 (Business, Properties) or in Item 7 (MD&A). If no such table exists, use the
   "Production" line of the reserve quantity roll-forward in the supplemental oil and gas
   information. If two places print different figures for the same thing, use the operating
   table and describe the difference in `notes`.
7. **Oil and NGLs printed only as one figure** ("liquids", "oil and NGLs", "crude oil,
   condensate and NGLs"): enter that figure and set `includes_ngl` to true. This is a property
   of the filing and not, by itself, a reason to flag.
8. **Equity affiliates and noncontrolling interests** are taken as the printed total takes
   them. If the table prints consolidated operations and equity affiliates on separate lines
   and then a total, use the total, and say in `notes` what it includes. If there is no such
   total, enter the consolidated line alone and say so in `notes`.
9. **Discontinued operations** are included only if the printed total includes them.
10. **A fiscal year split into predecessor and successor periods**, or a filing that covers
    fewer or more than twelve months: enter what is printed for each part as components where
    that is possible, and flag the record uncertain with the reason.
11. **Earlier years.** If the same table prints the one or two fiscal years before, the model
    returns them too, with `year_offset` −1 and −2. Labellers enter only the fiscal year of
    the filing (`year_offset` 0).
12. **No oil.** If the company produced no crude oil or condensate in the year, or is not an
    oil and gas producer, set `status` to `no_oil_production` and quote the evidence. If it
    produces oil but the filing prints no figure for oil alone or for liquids (for example
    only barrels of oil equivalent), set `status` to `not_disclosed` and say what was printed.
13. **When a rule does not settle the case,** enter the reading you think is right, set
    `uncertain` to true, and say why.

## Units

| `unit` | Printed as (examples) |
|---|---|
| `bbl` | Bbls, barrels (a total for the year) |
| `mbbl` | MBbls, thousand barrels, "in thousands" (a total for the year) |
| `mmbbl` | MMBbls, million barrels (a total for the year) |
| `bbl_per_day` | Bbl/d, BOPD, b/d, barrels per day |
| `mbbl_per_day` | MBbl/d, MBD, MBOPD, thousand barrels per day |

The unit is the one that applies to the printed number, including a "(in thousands)" in the
table caption or column head. Totals for the year are divided by the number of days in the
fiscal year by code.

## The record

```json
{
  "status": "reported",
  "evidence": "",
  "years": [
    {
      "year_offset": 0,
      "period_as_printed": "2007",
      "measure": "production",
      "includes_ngl": false,
      "components": [
        {"label_as_printed": "Oil (MBbls)", "value_as_printed": 4583, "unit": "mbbl"}
      ],
      "source_section": "Item 2 Properties, Production, Prices and Costs",
      "source_quote": "Oil (MBbls) | 4,583 | 4,120 | 3,877"
    }
  ],
  "notes": "",
  "uncertain": false,
  "uncertain_reason": ""
}
```

- `status`: `reported`, `no_oil_production`, or `not_disclosed`. `years` is empty unless the
  status is `reported`; `evidence` is required when it is empty.
- `year_offset`: 0 for the fiscal year of the filing, −1 and −2 for the years before.
- `period_as_printed`: the column head ("2007", "Year ended June 30, 2009").
- `label_as_printed`: the row label, with the heading above it if the row label alone does
  not say oil (for example "Oil (MBbl/d) – Total").
- `source_quote`: the printed line or lines, copied verbatim, so that a person can find the
  number in under a minute.

## For labellers: tools and files

- Read the filing only through `scripts/gold_view.py` (see `docs/gold_labelling_protocol.md`,
  ground rule 1). `find 'production|sales volumes|Bbl'` is a good start.
- Write one file per filing at `gold/production_<a|b>/<set>/<cik>_<period_end>_<form>.json`:
  the record above plus the header keys `cik`, `company`, `set`, `form`, `period_end`,
  `accession`, `labeller`, `labelled_on`.
- Run `python3 scripts/production_gold.py check FILE` until it prints "通过".
