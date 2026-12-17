"""For every NYPA-linked onshore wind/solar project: condition when NYPA first listed it vs. what happened after.
Entry = first NYPA plan listing it (Oct-2024 draft, Jul-2025 draft, Dec-2025 plan, Dec-2026 draft). 'Before' = last
NYISO file before that plan; 'latest' = Oct-2026 file. Stage = highest NYISO LFIP status across the project's serial
position(s) and linked cluster positions (10 = cost allocation accepted / IA in progress, 11 = IA completed,
12 = under construction, 13-14 = in service). NYSERDA contract history from the 11/25/2025 Tier 1 file and the
1/30/2024 snapshot in data/crosswalk.xlsx (contract-execution months: RESRFP23-1 Dec-2024, RESRFP24-1 May-2025,
RESRFP25-1 awards Sep-2026).
Output: data/nypa_entry_vs_outcome.csv"""
import re, pandas as pd
from pathlib import Path
exec(open(Path(__file__).resolve().parent / "build_state_involvement.py").read().split("# ---- queue ----")[0])
ENTRY = {"oct24": ("2024-10-08", "2024-09"), "jul25": ("2025-07-01", "2025-06"),
         "dec25": ("2025-12-15", "2025-11"), "dec26": ("2026-12-08", "2026-10")}
snaps = pd.read_csv(D / "nypa_plan_snapshots.csv")
first = snaps.groupby("code").plan.first()
cat = snaps.groupby("code").category.last()
p = pd.read_csv(D / "nyiso_queue_panel_2023_2026.csv", dtype={"q": str, "stage": str})
L = pd.read_csv(D / "nyiso_serial_to_cluster_links.csv", dtype={"q": str})
def num(s):
    if not isinstance(s, str): return None
    m = re.match(r"(\d+)", s); return int(m.group(1)) if m else None
p["stg"] = p.stage.map(num)
codes = {}
for q, c in list(nypa.items()) + list(nypa26.items()):
    codes.setdefault(c, set()).add(q)
for c, qs in codes.items():
    for q in list(qs): qs.update(L.loc[L.q == q, "cluster_q"])
def state(qs, snap):
    x = p[(p.snap == snap) & p.q.isin(qs)]
    act = x[x.status.isin(["Active", "In service"])]
    if len(act): return ("In service" if (act.status == "In service").any() else "Active"), act.stg.max()
    return ("Withdrawn" if len(x) else "not listed"), None
rows = []
for c, qs in sorted(codes.items()):
    if c not in first.index or "Wind/solar" not in str(cat.get(c, "")): continue
    plan = first[c]; when, before = ENTRY[plan]
    sb, gb = state(qs, before); sa, ga = state(qs, "2026-10")
    con = sorted({s for q in qs for s in nyserda.get(q, [])})
    rows.append(dict(code=c, first_plan=plan, plans=",".join(snaps[snaps.code == c].plan), queue=", ".join(sorted(qs)),
                     status_before=sb, stage_before=gb, status_oct26=sa, stage_oct26=ga,
                     nyserda_contracts_nov25="; ".join(con)))
out = pd.DataFrame(rows)
out.to_csv(D / "nypa_entry_vs_outcome.csv", index=False)
print(out.to_string())
