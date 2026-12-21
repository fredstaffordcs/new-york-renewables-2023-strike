# NYSERDA contract status by solicitation round

![NYSERDA contract status chart](output/ny_tier1_operating_chart.png)

How much of the large-scale renewable capacity NYSERDA has contracted is operating,
under construction, in development or cancelled, by solicitation round, with NYPA's
involvement shown alongside. Status as of Dec. 18, 2026.

## Headline (each site counted once)

| Status | MW | Share |
|---|---:|---:|
| Operating | 1,762 | 9% |
| Under construction | 2,672 | 13% |
| Under development | 4,299 | 21% |
| Cancelled | 11,682 | 57% |
| **Total** | **20,416** | |

Against the 9/30/2026 data: Excelsior (280 MW) moved from under construction to operating; Chasm Falls hydro (1.6 MW) moved from operating to cancelled; and NYSERDA dropped the cancelled 272 MW "Baron Winds" RESRFP17-1 record (the site lives on as Baron Winds I and II), which is why the total fell.

## Companion chart: NYPA's pipeline, plan by plan

![NYPA pipeline chart](output/nypa_pipeline_chart.png)

MW NYPA listed in each plan document, split into projects carried over and newly added, with projects dropped since the previous document below the axis. The right panel shows what became of the dropped wind and solar, using NYSERDA contract status (12/18/2026) and NYISO queue status (11/30/2026) from the crosswalk.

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

- `nyserda_20261218.csv`: NYSERDA, *Large-scale Renewable Projects Reported by NYSERDA: Beginning 2004* (Open NY dataset dprp-55ye), data through 12/18/2026 (main chart). `nyserda_20260930.csv` (data through 9/30/2026) is kept for `build_strike_orphans.py`.
- `crosswalk.xlsx`: NY RES rebid crosswalk (12/18/2026). Links each cancelled award to its later rebid and carries NYISO queue status through the 11/30/2026 file.
- `nypa_roster.xlsx`: NYPA Renewables Dashboard roster matched to NYSERDA awards (dashboard re-published 12/8/2026 with NYPA's Dec-2026 public comment draft plan and re-edited 12/11/2026; 72 codes). Its 'Dropped by NYPA' tab lists every project and storage site NYPA has dropped from its plans since October 2024.
- `nypa_plan_snapshots.csv`: MW of every project card and storage-portfolio site in four NYPA plan documents (Oct-2024 draft, Jul-2025 draft, Dec-2025 Updated Plan, Dec-2026 draft), as printed by NYPA. Totals match NYPA's own headline figures for each document (over 3.5 GW, nearly 7 GW, nearly 5.5 GW, over 7.7 GW).

## Method

- **Universe:** every NYSERDA Tier 1 land-based award (including repowers, upgrades, hydro, biogas and fuel cells) plus offshore wind (OREC) awards. Tier 2, maintenance, Tier 4 transmission and offshore wind supply-chain awards are excluded.
- **Grouping:** bars are grouped by the year in the solicitation's name.
- **Rebids:** a cancelled award that was later rebid is hatched in its original round and dropped from the headline total, so each site is counted once, at its latest contract's status. The bar heights therefore double-count rebid sites (27,333 MW in total).
- **Under construction:** NYSERDA's data has no construction stage. A project counts as under construction if NYISO lists it at queue status 12 or EIA-860M lists it at status U/V/TS (October 2026; the November file is due 12/23/2026). Excelsior (280 MW) left this category when NYSERDA's 12/18/2026 data listed it Operational.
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

### NYPA and NYSERDA involvement vs. queue survival (`scripts/make_before_after.py`)
Follows the 223 onshore wind and solar positions active in NYISO's Oct-2023 queue file through Oct-2026, grouped by state support ever received: in NYPA's Oct-2024 draft plan; added by NYPA in 2025 (shown only in the footnote); any NYSERDA Tier 1 contract; or neither. Output: `output/ny_before_after_social.png`.

- **Queue files.** `data/nyiso_queue_panel_2023_2026.csv` combines 18 NYISO files. The five from 2023-24 are Internet Archive copies of nyiso.com; the rest are NYISO's monthly files. Each is dated by its latest "Last Updated" entry, not by when it was captured. The Archive's 17-Dec-2024 capture is a stale copy of the 30-Jun-2024 file and is not used. No archived files exist for Oct-2024 to Apr-2025 (dotted on the chart). `scripts/build_queue_panel.py RAW_DIR` rebuilds the panel from the raw files.
- **Re-filed projects.** In Aug-Oct 2024 many serial positions withdrew and re-entered NYISO's first cluster study as C24 positions. `scripts/build_before_after.py` links each serial position to cluster positions with a matching name and the same technology (`data/nyiso_serial_to_cluster_links.csv`, 80 links, one rejected as too generic) and counts a project as alive while either is active or built. It writes `data/nyiso_cohort_2023_2026.csv`.
- **Offshore wind** is excluded. The 2023 files code it "W", the same as onshore wind.
- **Selection.** NYPA's partners were further along: 11 of 14 had reached stage 10 or later in Sep-2024, against 55% of NYSERDA-only and 7% of unsupported positions. The chart shows association, not NYPA's effect.

### Strike casualties with and without NYPA (`scripts/build_strike_orphans.py`)
A narrower comparison of the 52 projects whose original NYSERDA contract (RESRFP17-1 to 21-1) was cancelled, that had no RESRFP22-1 or 23-1 replacement before NYPA's Oct-2024 plan, and that were still alive in the Sep-2024 queue file. Output: `data/strike_orphans.csv`. Results to Oct-2026:
- **Survival:** NYPA's Oct-2024 picks 9 of 11, never-NYPA 11 of 31 (Fisher p = 0.01). At the same queue stage (10+), 7 of 9 against 7 of 12 (p = 0.64).
- **With a new NYSERDA contract,** nearly all survived either way: 6 of 6 against 9 of 11.
- **Without one:** NYPA 3 of 5 (Watkins Glen, North Side, Sandy Creek), never-NYPA 2 of 20 (p = 0.04).
- **Progress.** NYPA picks at stage 9-10 more often completed an interconnection agreement (stage 11): 7 of 8 against 15 of 36 NYSERDA-only (p = 0.02). With a new NYSERDA contract the rates match: 6 of 7 against 9 of 12.

`scripts/build_nypa_entry.py` writes `data/nypa_entry_vs_outcome.csv`: each NYPA-linked wind or solar project's queue status, stage and NYSERDA contracts in the last file before NYPA first listed it, and in Oct-2026. Stage key (NYISO "S" / "Project Status #"): 10 = cost allocation accepted, IA in progress; 11 = IA completed; 12 = under construction; 13-14 = in service. NYPA-to-queue links are the author's inferences.

`scripts/build_state_involvement.py` (shared helper) maps queue positions to NYPA plan codes and to every NYSERDA Tier 1 contract in the 11/25/2025 file (`data/nyserda_20251125_tier1.csv`, from an Internet Archive copy of the NYSERDA dataset). It also writes `data/nyiso_state_involvement.csv`, which groups positions active in the Oct-2025 file by support ever received. Run order: `build_queue_panel.py` (optional; the panel is committed), `build_before_after.py`, `make_before_after.py`, `build_strike_orphans.py`, `build_nypa_entry.py`.
