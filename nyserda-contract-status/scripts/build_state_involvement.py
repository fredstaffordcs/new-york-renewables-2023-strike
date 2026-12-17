"""
Tag every onshore wind/solar NYISO queue position active in the Oct-2025 queue file by whether it had EVER
received NYPA or NYSERDA support by the start of the window, and record its outcome in the Oct-2026 file.

  NYPA (ever)     listed in any NYPA renewables plan up to and including the Dec-2025 Updated Plan (Oct-2024
                  draft, Jan-2025 plan, Jul-2025 draft, Dec-2025 plan), including projects NYPA later dropped.
                  Links: 'NYPA roster' and 'Plan codes not on dashboard' tabs (queue positions), and the
                  'Dropped by NYPA' tab (matched NYSERDA project -> its queue number) of data/nypa_roster.xlsx.
                  Only Confirmed, Plan-flagged, Strong inferred and Probable matches are used; most are the
                  author's inferences, not NYPA's.
  NYSERDA (ever)  the queue number of any Tier 1 contract (any status, so including contracts later cancelled)
                  in the NYSERDA dataset with data through 11/25/2025 (data/nyserda_20251125_tier1.csv,
                  extracted from an Internet Archive copy).
  Also recorded: nypa_2026 = first listed by NYPA in its Dec-2026 draft (after the window started); these
  count as not NYPA in the main grouping.

Inputs: data/nyiso_queue_oct2025_oct2026.csv, data/nypa_roster.xlsx, data/nypa_current_projects.csv,
        data/nyserda_20251125_tier1.csv
Output: data/nyiso_state_involvement.csv
"""
import re
import pandas as pd
from pathlib import Path

D = Path(__file__).resolve().parents[1] / "data"
OK = r"Confirmed|Plan-flagged|Strong inferred|Probable"

def qlist(x):
    out = []
    for s in re.split(r"[,;]", str(x)):
        s = s.strip()
        if re.fullmatch(r"\d+", s):
            out.append(str(int(s)))
        elif re.match(r"C\d", s):
            out.append(s.upper())
    return out

# ---- NYSERDA: any Tier 1 contract by 11/25/2025 ----
se = pd.read_csv(D / "nyserda_20251125_tier1.csv", dtype=str)
nyserda, q_by_project = {}, {}
for proj, qn, st, sol in zip(se.project, se.queue_number, se.status, se.solicitation):
    for q in qlist(qn):
        nyserda.setdefault(q, []).append(f"{proj} ({sol}, {st})")
        q_by_project.setdefault(proj.strip(), set()).add(q)

# ---- NYPA: any plan through Dec-2025 ----
dec25 = set(pd.read_csv(D / "nypa_current_projects.csv").query("cod_dec25.notna()", engine="python").code)
nypa, nypa26 = {}, {}
t = pd.read_excel(D / "nypa_roster.xlsx", sheet_name="NYPA roster", header=3)
for code, qp in zip(t["NYPA code"], t["Queue position(s)"]):
    for q in qlist(qp):
        (nypa if code in dec25 else nypa26)[q] = code
t = pd.read_excel(D / "nypa_roster.xlsx", sheet_name="Plan codes not on dashboard", header=3)
for code, qp in zip(t["NYPA code"], t["Queue position(s)"]):
    for q in qlist(qp):
        nypa[q] = code
t = pd.read_excel(D / "nypa_roster.xlsx", sheet_name="Dropped by NYPA", header=11)
t = t[(t.Level == "Project") & t["Match confidence"].astype(str).str.match(OK)]
for code, names in zip(t.Code, t["Matched NYSERDA project"]):
    first = re.split(r" / | \+ | \(or ", str(names))[0].strip()   # Probable "X (or Y)": take X
    for q in q_by_project.get(first, []):
        nypa.setdefault(q, code)

# ---- queue ----
ny = pd.read_csv(D / "nyiso_queue_oct2025_oct2026.csv", dtype={"q": str})
ny = ny[ny.tech.isin(["Solar", "Land-based wind", "Solar + storage"])].copy()
ny["nypa_code"] = ny.q.map(nypa)
ny["nypa_2026_code"] = ny.q.map(nypa26)
ny["nyserda_contracts"] = ny.q.map(lambda q: "; ".join(nyserda.get(q, [])))
ny["nypa"] = ny.nypa_code.notna()
ny["nyserda"] = ny.nyserda_contracts.ne("")
ny["group"] = [{(True, True): "NYPA + NYSERDA", (True, False): "NYPA only",
                (False, True): "NYSERDA only", (False, False): "Neither"}[k] for k in zip(ny.nypa, ny.nyserda)]
ny.to_csv(D / "nyiso_state_involvement.csv", index=False)
print(ny.groupby(["sheet", "group"]).size())
print(ny[ny.nypa & ~ny.q.isin([q for q in nypa if nypa[q] in dec25])][["q", "name", "nypa_code", "status"]])
