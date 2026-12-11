"""
Tag every onshore wind/solar NYISO queue position active in the Oct-2025 queue file by state involvement at
the start of the window, and record its outcome in the Oct-2026 file.

  NYPA     linked to a project in NYPA's Dec-2025 Renewables Strategic Plan (including projects NYPA dropped
           in its Dec-2026 draft). Links come from the 'NYPA roster' and 'Plan codes not on dashboard' tabs of
           data/nypa_roster.xlsx; most are the author's inferences, not NYPA's. Projects NYPA added only in
           2026 count as not NYPA here, because they were not NYPA projects during the window.
  NYSERDA  the queue number of a Tier 1 contract Under Development in the NYSERDA dataset with data through
           11/25/2025 (data/nyserda_20251125_under_development.csv, extracted from an Internet Archive copy).

Inputs: data/nyiso_queue_oct2025_oct2026.csv, data/nypa_roster.xlsx, data/nypa_current_projects.csv,
        data/nyserda_20251125_under_development.csv
Output: data/nyiso_state_involvement.csv
"""
import re
import pandas as pd
from pathlib import Path

D = Path(__file__).resolve().parents[1] / "data"

def qlist(x):
    out = []
    for s in str(x).split(","):
        s = s.strip()
        if re.fullmatch(r"\d+", s):
            out.append(str(int(s)))
        elif re.match(r"C\d", s):
            out.append(s.upper())
    return out

dec25 = set(pd.read_csv(D / "nypa_current_projects.csv").query("cod_dec25.notna()", engine="python").code)
nypa = {}
for sheet, all_dec25 in [("NYPA roster", False), ("Plan codes not on dashboard", True)]:
    t = pd.read_excel(D / "nypa_roster.xlsx", sheet_name=sheet, header=3)
    for code, qp in zip(t["NYPA code"], t["Queue position(s)"]):
        if all_dec25 or code in dec25:
            for q in qlist(qp):
                nypa[q] = code

se = pd.read_csv(D / "nyserda_20251125_under_development.csv", dtype=str)
nyserda = {}
for proj, qn in zip(se.project, se.queue_number):
    for q in qlist(qn):
        nyserda.setdefault(q, []).append(proj)
# The RESRFP24-1 Flat Creek Solar contract (300 MW) lists only q1089 (200 MW); its other 100 MW is q1115.
nyserda.setdefault("1115", ["Flat Creek Solar"])

ny = pd.read_csv(D / "nyiso_queue_oct2025_oct2026.csv", dtype={"q": str})
ny = ny[ny.tech.isin(["Solar", "Land-based wind", "Solar + storage"])].copy()
ny["nypa_code"] = ny.q.map(nypa)
ny["nyserda_contract"] = ny.q.map(lambda q: "; ".join(nyserda.get(q, [])))
ny["nypa"] = ny.nypa_code.notna()
ny["nyserda"] = ny.nyserda_contract.ne("")
ny["group"] = [{(True, True): "NYPA + NYSERDA", (True, False): "NYPA only",
                (False, True): "NYSERDA only", (False, False): "Neither"}[k] for k in zip(ny.nypa, ny.nyserda)]
ny.to_csv(D / "nyiso_state_involvement.csv", index=False)
print(ny.groupby(["sheet", "group"]).size())
