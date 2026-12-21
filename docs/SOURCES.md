# Sources and data vintages

The analysis combines four public sources. Source data is not redistributed in this repository; see
[`data/raw/README.md`](../data/raw/README.md) for how to obtain it.

| Source | What it supplies | Vintages used |
|---|---|---|
| **NYSERDA**, [Large-scale Renewable Projects Reported by NYSERDA: Beginning 2004](https://data.ny.gov/Energy-Environment/Large-scale-Renewable-Projects-Reported-by-NYSERDA/dprp-55ye) (Open NY dataset `dprp-55ye`) | Contract status, MW, strike prices, solicitation, queue number | 1/30/2024, 3/31/2026, 6/11/2026, 9/30/2026, 12/18/2026 |
| **NYISO**, [Interconnection Queue](https://www.nyiso.com/interconnections) (monthly Excel file) | Queue status of each project, matched by queue position | 4/30/2026 through 11/30/2026 |
| **NYPA**, Renewables Dashboard (public ArcGIS feature layer) | Project codes, MW, town, developer, schedule | Re-published 12/8/2026 on a new layer (72 features), mirroring the Dec-2026 public comment draft plan; re-edited 12/11/2026 (E3 MW, AD2 completion); earlier layer edited 9/30/2026 (41 features) |
| **NYPA**, Renewables Strategic Plans: [Oct-2024 draft](https://www.nypa.gov/-/media/nypa/documents/document-library/renewables/NYPA-Renewables-Draft-Strategic-Plan), Jan-2025 plan, [Jul-2025 draft](https://www.nypa.gov/-/media/nypa/documents/document-library/renewables/Draft%20NYPA%20Renewables%20Updated%20Strategic%20Plan%20%207292025), [Dec-2025 plan](https://edge.sitecorecloud.io/newyorkpowe1810-nypa32f6-prodnewd354-e629/media/Feature/nypa-sites/Renewables-Media/2025-Updated-Strategic-Plan---12092025.pdf), [Dec-2026 draft](https://edge.sitecorecloud.io/newyorkpowe1810-nypa32f6-prodnewd354-e629/media/Feature/nypa-sites/Public-Hearings/2026-2027/NYPA-Renewables-Strategic-Plan-Public-Comment-Draft-12082026.pdf) | Projects and storage sites NYPA listed and later dropped ('Dropped by NYPA' tab of `nypa_roster.xlsx`) | Oct 2024 through 12/8/2026 |
| **EIA**, [Form 860M](https://www.eia.gov/electricity/data/eia860m/) | Construction/operating status, corroboration only | October 2026 |

Other inputs: the Public Service Commission petition and order in Case 15-E-0302 (June 2023 petition,
denied 10/12/2023); NYSERDA solicitation award fact sheets; Article 10 / ORES permit records; and public
news reporting, cited in the workbook where used.

## Reading the vintages

- **NYSERDA files are named for their download date, not their data date.** A file downloaded on
  October 1, 2026 holds data through 9/30/2026. Always read the `Data Through Date` column. The December 2026
  refresh is an exception: its `Data Through Date` is 12/18/2026, the publication day, not a quarter-end.
- The NYSERDA dataset posts roughly quarterly; NYISO posts monthly. The two registries are independent and
  only bracket events (see the README caveats).
- Column names in the NYSERDA dataset change occasionally. As of 9/30/2026 `Inflation Adjustment` became
  `Price Adjustment` with identical values. The update toolkit flags any added or removed column.
- The status label `Canceled - Other` (American spelling) appears alongside `Cancelled`.
- Records can disappear between snapshots. The 12/18/2026 data dropped the cancelled `Baron Winds` RESRFP17-1
  record (272 MW) and the queue number on the Greens Corners Solar Park RESRFP25-1 record.

## Version history

| Workbook date | Change |
|---|---|
| Oct 2026 | NYSERDA through 9/30/2026 (first RESRFP25-1 contracts); NYISO 8/31 then 9/30/2026; NYPA dashboard columns added |
| 12 Nov 2026 | Notes refreshed (EIA September 860M corroboration, re-check dates). No counts changed. |
| 9 Dec 2026 | NYISO 10/31/2026 (Mohawk withdrew; 40 / 8 / 38); EIA October 860M notes; NYPA dashboard re-published 12/8/2026 with the Dec-2026 draft plan (16 of the 86 on it; B1, N2, O1 and R3 dropped by NYPA); chart's NYPA layer updated. |
| 9 Dec 2026 (later) | NYPA review workbook: 'Dropped by NYPA' tab lists every project and storage site NYPA has dropped across its plans (30 projects, 3,112 MW; 73 portfolio sites, 353 MW); storage-portfolio labels corrected (S2.5-51; 19 / 50 / 32 sites). Main chart gains a dotted 'dropped by NYPA' segment (2,376 MW wind & solar); new companion chart of NYPA's pipeline by plan document (`nyserda-contract-status/output/nypa_pipeline_chart.png`). NYSERDA headline numbers unchanged. |
| 18 Dec 2026 | NYSERDA data through 12/18/2026 (Excelsior Operational, so 2 of the 38 RESRFP23-1/24-1 winners now operate; Baron Winds RESRFP17-1 record dropped; roster #88's 3/31-9/30 'Operational' corrected to Cancelled); NYISO 11/30/2026 (no change among the 117); NYPA dashboard re-edit of 12/11/2026 (E3 180 MW, AD2 Q4 2029). Main chart: 20,416 MW, 9% operating, 13% under construction, 21% in development, 57% cancelled. Derived CSVs: `contract_change_notes_2026_09_30` added, `award_mw_9_30_2026_dataset` renamed `award_mw_dataset`. |
| 21 Dec 2026 | NYPA pipeline chart (`nyserda-contract-status/output/nypa_pipeline_chart.png`) and the 'Dropped by NYPA' tab re-dated to NYSERDA 12/18/2026 and NYISO 11/30/2026. No dropped project changed status; Greens Corners Solar Park (B1) still Under Development, though its NYSERDA record no longer lists queue 864. NYPA dashboard unchanged since its 12/11/2026 edit. |

Latest upstream status when this was published (18 Dec 2026): the NYSERDA dataset was refreshed 12/18/2026
(data through 12/18/2026), NYISO's newest file was dated 11/30/2026, NYPA's dashboard was last edited 12/11/2026
(its public comment draft plan of 12/8/2026 takes comments through 3/12/2027), and EIA's October 860M was the latest.
Next expected: EIA's November file (12/23/2026), NYISO's 12/31 file, the next NYSERDA refresh, and NYPA's final plan
after the comment period.
