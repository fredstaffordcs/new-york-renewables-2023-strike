"""
Matched cohort: NYPA projects carried from the Dec-2025 plan to the Dec-2026 draft that are linked (Confirmed,
Plan-flagged or Strong inferred) to a NYISO queue position and/or a NYSERDA Tier 1 contract.
For each, records the date change over the same ~1-year window in each source:
  NYPA     Dec-2025 plan -> Dec-2026 draft (quarters)
  NYISO    Oct-2025 -> Oct-2026 queue files (months), positions active in both
  NYSERDA  11/25/2025 -> 9/30/2026 datasets (delivery year), contracts Under Development in both
Output: data/nypa_matched_dates.csv
"""
import re
import pandas as pd
from pathlib import Path

D = Path(__file__).resolve().parents[1] / "data"

def qtr(x):  # "Q3 2029" -> decimal year at the quarter's last month
    m = re.match(r"Q([1-4]) (20\d\d)", str(x))
    return int(m.group(2)) + (int(m.group(1)) * 3 - 1) / 12 if m else None

d = pd.read_csv(D / "nypa_current_projects.csv")
car = d[d.cod_dec25.notna() & (d.code != "X2") & ~d.cat.eq("Battery portfolios")].copy()
car["nypa_slip_mo"] = (car.cod.map(qtr) - car.cod_dec25.map(qtr)) * 12

r = pd.read_excel(D / "nypa_roster.xlsx", sheet_name="NYPA roster", header=3)
r = r.rename(columns={"NYPA code": "code", "Match confidence": "confidence",
                      "Proposed NYSERDA project(s)": "nyserda_names", "Queue position(s)": "queue_positions"})
m = car.merge(r[["code", "confidence", "nyserda_names", "queue_positions"]], on="code", how="left")
m = m[m.confidence.str.match("Confirmed|Plan-flagged|Strong inferred", na=False)]

ny = pd.read_csv(D / "nyiso_queue_oct2025_oct2026.csv", dtype={"q": str})
se = pd.read_csv(D / "nyserda_delivery_year_nov2025_sep2026.csv")

def normq(s):
    s = s.strip()
    return str(int(s)) if re.fullmatch(r"\d+", s) else s

rows = []
for x in m.itertuples():
    qs = [normq(s) for s in str(x.queue_positions).split(",")] if pd.notna(x.queue_positions) else []
    qi = ny[ny.q.isin(qs) & (ny.status == "Still active") & ny.cod0.notna() & ny.cod1.notna()]
    names = [s.strip() for s in re.split(r" / | \+ ", str(x.nyserda_names))] if pd.notna(x.nyserda_names) else []
    si = se[se.name.isin(names) & (se.status_20260930 == "Under Development")]
    rows.append(dict(
        code=x.code, confidence=x.confidence, tech=x.tech, mw=x.mw,
        nypa_cod_dec2025=x.cod_dec25, nypa_cod_dec2026=x.cod, nypa_slip_mo=x.nypa_slip_mo,
        queue_positions=",".join(qi.q),
        queue_cod_oct2025=round(qi.cod0.max(), 3) if len(qi) else None,
        queue_cod_oct2026=round(qi.cod1.max(), 3) if len(qi) else None,
        queue_slip_mo=round(qi.slip_mo.max(), 1) if len(qi) else None,
        nypa_minus_queue_oct2026_mo=round((qtr(x.cod) - qi.cod1.max()) * 12, 1) if len(qi) else None,
        nyserda_contracts=";".join(si.name),
        nyserda_year_nov2025=si.delivery_year_20251125.max() if len(si) else None,
        nyserda_year_sep2026=si.delivery_year_20260930.max() if len(si) else None,
    ))
out = pd.DataFrame(rows)
out.to_csv(D / "nypa_matched_dates.csv", index=False)
q = out[out.queue_slip_mo.notna()]
s = out[out.nyserda_year_nov2025.notna()]
print(f"with queue position: {len(q)}; NYPA moved later {(q.nypa_slip_mo > 0).sum()}, queue moved later "
      f"{(q.queue_slip_mo > 0.5).sum()}; NYPA date later than queue's by >3 mo: {(q.nypa_minus_queue_oct2026_mo > 3).sum()}, "
      f"median gap {q.nypa_minus_queue_oct2026_mo.median():.0f} mo")
print(f"with NYSERDA contract: {len(s)}; NYPA moved later {(s.nypa_slip_mo > 0).sum()}, NYSERDA moved later "
      f"{(s.nyserda_year_sep2026 > s.nyserda_year_nov2025).sum()}")
