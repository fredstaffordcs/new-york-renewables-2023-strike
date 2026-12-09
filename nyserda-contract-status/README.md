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

## Inputs (`data/`)

- `nyserda_20260930.csv`: NYSERDA, *Large-scale Renewable Projects Reported by NYSERDA: Beginning 2004* (Open NY dataset dprp-55ye), data through 9/30/2026.
- `crosswalk.xlsx`: NY RES rebid crosswalk (12/9/2026). Links each cancelled award to its later rebid and carries NYISO queue status through the 10/31/2026 file.
- `nypa_roster.xlsx`: NYPA Renewables Dashboard roster matched to NYSERDA awards (dashboard re-published 12/8/2026 with NYPA's Dec-2026 public comment draft plan; 72 codes).

## Method

- **Universe:** every NYSERDA Tier 1 land-based award (including repowers, upgrades, hydro, biogas and fuel cells) plus offshore wind (OREC) awards. Tier 2, maintenance, Tier 4 transmission and offshore wind supply-chain awards are excluded.
- **Grouping:** bars are grouped by the year in the solicitation's name.
- **Rebids:** a cancelled award that was later rebid is hatched in its original round and dropped from the headline total, so each site is counted once, at its latest contract's status. The bar heights therefore double-count rebid sites (27,605 MW in total).
- **Under construction:** NYSERDA's data has no construction stage. A project counts as under construction if NYISO lists it at queue status 12 or EIA-860M lists it at status U/V/TS (October 2026; the set is unchanged from the August and September files). Excelsior (280 MW) is energized but not yet commercially operating, so it stays in this category.
- **NYPA:** strips show NYPA backing for NYSERDA contracts that are still active. The separate NYPA column shows NYPA projects with no active NYSERDA contract. Most NYPA entries are non-binding letters of intent, and most matches to NYSERDA projects are inferred. Utility-scale wind and solar only: storage and solar of 5 MW or less are excluded, except Hannacroix (5 MW), which NYPA named. The December 2026 draft added sites that already hold active NYSERDA contracts (York Run, Yellow Barn, Highbanks, ELP Granby Solar II) and ex-NYSERDA sites (Clear View, Hatchery, and probably Oxbow Hill).

## Reproduce

```
pip install pandas openpyxl matplotlib
python scripts/build_data.py
python scripts/build_nypa.py
python scripts/make_chart.py
python scripts/export_table.py
```

Outputs are written to `output/`: the chart PNG and `ny_renewable_status_by_round.csv`. Intermediate `.pkl` files also land there and need not be committed.
