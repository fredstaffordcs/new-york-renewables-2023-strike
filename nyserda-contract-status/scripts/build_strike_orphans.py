"""Matched comparison: projects whose original NYSERDA contract (RESRFP17-1..21-1) was cancelled in the 2023-24 capital
strike and that had no replacement awarded before NYPA's Oct-2024 plan (no RESRFP22-1 or 23-1 contract), yet were
still alive in NYISO's Sep-2024 file. Compares those NYPA named in Oct-2024 with those it never named.
Contract history: NYSERDA 9/30/2026 file (any status). Cancellation by 1/30/2024 is confirmed for projects in the
crosswalk's 117-project roster; for others only that it happened by 9/30/2026 ('cancel_by_jan24' = unknown).
Projects already in service in Sep-2024 are left out. Output: data/strike_orphans.csv"""
import pandas as pd
from pathlib import Path
exec(open(Path(__file__).resolve().parent / "build_state_involvement.py").read().split("# ---- queue ----")[0])
first = pd.read_csv(D / "nypa_plan_snapshots.csv").groupby("code").plan.first()
OLD = {f"RESRFP{y}-1" for y in range(17, 22)}
n = pd.read_csv(D / "nyserda_20260930.csv", dtype=str); n = n[n.Eligibility.eq("Tier 1")]
con = {}
for qn, sol, st, nm in zip(n["Interconnection Queue Number"], n["Solicitation Name"], n["Project Status"], n["Project Name"]):
    for q in qlist(qn): con.setdefault(q, []).append((sol, st, nm))
t = pd.read_excel(D / "crosswalk.xlsx", sheet_name="Project roster (117)", header=3)
t = t[pd.to_numeric(t["#"], errors="coerce").notna()]
jan24 = {q: str(s) for qn, s in zip(t["NYISO queue"], t[t.columns[16]]) for q in qlist(qn)}
co = pd.read_csv(D / "nyiso_cohort_2023_2026.csv", dtype={"q": str}).set_index("q")
p = pd.read_csv(D / "nyiso_queue_panel_2023_2026.csv", dtype={"q": str, "stage": str})
p["stg"] = p.stage.str.extract(r"(\d+)")[0].astype(float)
L = pd.read_csv(D / "nyiso_serial_to_cluster_links.csv", dtype={"q": str})
def stage(qs, s):
    x = p[(p.snap == s) & p.q.isin(qs) & p.status.isin(["Active", "In service"])]
    return 14.0 if (x.status == "In service").any() else x.stg.max()
rows = []
for q, r in co[co["alive_2024-09"]].iterrows():
    cs = con.get(q, []); sols = {s for s, _, _ in cs}
    old = [x for x in cs if x[0] in OLD]
    if not old or any(st != "Cancelled" and not st.startswith("Cancel") for s, st, _ in old): continue
    if sols & {"RESRFP22-1", "RESRFP23-1"}: continue
    allq = {q} | set(L.loc[L.q == q, "cluster_q"])
    if stage(allq, "2024-09") == 14: continue
    code = nypa.get(q) or nypa26.get(q)
    fp = first.get(code) if code else None
    rows.append(dict(q=q, project=old[0][2], mw=r.mw, nypa_code=code, nypa_first=fp,
        cancel_by_jan24=("yes" if jan24.get(q, "").startswith("Cancelled") else "no (live Jan-2024)" if q in jan24 else "unknown"),
        stage_sep24=stage(allq, "2024-09"), stage_oct26=stage(allq, "2026-10"), alive_oct26=r["alive_2026-10"],
        won_rfp24="RESRFP24-1" in sols, won_rfp25="RESRFP25-1" in sols))
o = pd.DataFrame(rows)
o["group"] = o.nypa_first.map({"oct24": "NYPA Oct-2024", "jul25": "NYPA 2025", "dec25": "NYPA 2025", "dec26": "NYPA Dec-2026"}).fillna("Never NYPA")
o["won_new_contract"] = o.won_rfp24 | o.won_rfp25
o.to_csv(D / "strike_orphans.csv", index=False)
