# NYSERDA contract status by solicitation round

![NYSERDA contract status chart](output/ny_tier1_operating_chart.png)

How much of the large-scale renewable capacity NYSERDA has contracted is operating,
under construction, in development or cancelled, by solicitation round, with NYPA's
involvement shown alongside. Status as of Sept. 30, 2026.

## Headline (each site counted once)

| Status | MW | Share |
|---|---:|---:|
| Operating | 1,484 | 7% |
| Under construction | 2,952 | 14% |
| Under development | 4,299 | 21% |
| Cancelled | 11,953 | 58% |
| **Total** | **20,688** | |

## Companion chart: NYPA's pipeline, plan by plan

![NYPA pipeline chart](output/nypa_pipeline_chart.png)

MW NYPA listed in each plan document, split into projects carried over and newly added, with projects dropped since the previous document below the axis. The right panel shows what became of the dropped wind and solar, using NYSERDA contract status (9/30/2026) and NYISO queue status (10/31/2026) from the crosswalk.

| Wind & solar (MW) | Oct 2024 draft | Jul 2025 draft | Dec 2025 plan | Dec 2026 draft |
|---|---:|---:|---:|---:|
| Listed | 3,193 | 5,002 | 4,227 | 4,302 |
| Newly added | 3,193 | 2,276 | 0 | 1,337 |
| Dropped since previous | | 379 | 774 | 1,223 |

The January 2025 plan (37 projects) isn't shown separately: its three drops (D1, D2, E1) fall in the October 2024 to July 2025 step.

## Social chart: NYPA's current projects

![NYPA current projects](output/nypa_current_projects_social.png)

A 4:5 image (1600 x 2000 px) of the 72 entries on NYPA's dashboard (12/8/2026) by technology and developer role, sized by MW at NYPA's estimated completion date, with MW due each year and how far completion dates moved since the December 2025 plan. Built by `scripts/make_nypa_social.py` from `data/nypa_current_projects.csv` and `data/nypa_portfolio_sites.csv`.

## Inputs (`data/`)

- `nyserda_20260930.csv`: NYSERDA, *Large-scale Renewable Projects Reported by NYSERDA: Beginning 2004* (Open NY dataset dprp-55ye), data through 9/30/2026.
- `crosswalk.xlsx`: NY RES rebid crosswalk (12/9/2026). Links each cancelled award to its later rebid and carries NYISO queue status through the 10/31/2026 file.
- `nypa_roster.xlsx`: NYPA Renewables Dashboard roster matched to NYSERDA awards (dashboard re-published 12/8/2026 with NYPA's Dec-2026 public comment draft plan; 72 codes). Its 'Dropped by NYPA' tab lists every project and storage site NYPA has dropped from its plans since October 2024.
- `nypa_plan_snapshots.csv`: MW of every project card and storage-portfolio site in four NYPA plan documents (Oct-2024 draft, Jul-2025 draft, Dec-2025 Updated Plan, Dec-2026 draft), as printed by NYPA. Totals match NYPA's own headline figures for each document (over 3.5 GW, nearly 7 GW, nearly 5.5 GW, over 7.7 GW).

## Method

- **Universe:** every NYSERDA Tier 1 land-based award (including repowers, upgrades, hydro, biogas and fuel cells) plus offshore wind (OREC) awards. Tier 2, maintenance, Tier 4 transmission and offshore wind supply-chain awards are excluded.
- **Grouping:** bars are grouped by the year in the solicitation's name.
- **Rebids:** a cancelled award that was later rebid is hatched in its original round and dropped from the headline total, so each site is counted once, at its latest contract's status. The bar heights therefore double-count rebid sites (27,605 MW in total).
- **Under construction:** NYSERDA's data has no construction stage. A project counts as under construction if NYISO lists it at queue status 12 or EIA-860M lists it at status U/V/TS (October 2026; the set is unchanged from the August and September files). Excelsior (280 MW) is energized but not yet commercially operating, so it stays in this category.
- **NYPA:** strips show NYPA backing for NYSERDA contracts that are still active. The separate NYPA column shows NYPA projects with no active NYSERDA contract. Most NYPA entries are non-binding letters of intent, and most matches to NYSERDA projects are inferred. Utility-scale wind and solar only: storage and solar of 5 MW or less are excluded, except Hannacroix (5 MW), which NYPA named. A dotted segment above the NYPA column shows the 2,376 MW of utility-scale wind and solar that NYPA listed in a plan since October 2024 and later dropped (18 projects, MW as last listed); some of those projects continue without NYPA. The December 2026 draft added sites that already hold active NYSERDA contracts (York Run, Yellow Barn, Highbanks, ELP Granby Solar II) and ex-NYSERDA sites (Clear View, Hatchery, and probably Oxbow Hill).

## Reproduce

```
pip install pandas openpyxl matplotlib
python scripts/build_data.py
python scripts/build_nypa.py
python scripts/make_chart.py
python scripts/export_table.py
python scripts/make_nypa_chart.py
python scripts/make_nypa_social.py
```

Outputs are written to `output/`: the chart PNG, `ny_renewable_status_by_round.csv`, and the companion NYPA chart (`nypa_pipeline_chart.png`, with `nypa_pipeline_flows.csv`). Intermediate `.pkl` files also land there and need not be committed.

### Industry comparison (`scripts/make_industry_compare.py`)
Sets NYPA against the NYISO queue and NYSERDA Tier 1 contracts on matched definitions: onshore wind and solar only (NYPA's sites of 5 MW or less excluded), about one year in each source: NYPA Dec-2025 plan vs Dec-2026 draft; NYISO Oct-2025 vs Oct-2026 queue files (`data/nyiso_queue_oct2025_oct2026.csv`); NYSERDA 11/25/2025 dataset (Internet Archive copy) vs 9/30/2026 (`data/nyserda_delivery_year_nov2025_sep2026.csv`). Exits count projects that left each pipeline; no withdrawn queue position was re-filed and no cancelled contract was re-awarded in the window. A third panel follows the same NYPA projects across sources (`scripts/build_nypa_matched.py` -> `data/nypa_matched_dates.csv`). Output: `output/ny_pipeline_comparison_social.png`.
