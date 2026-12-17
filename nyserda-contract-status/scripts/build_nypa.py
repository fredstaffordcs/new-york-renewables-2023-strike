"""NYPA renewables roster (NYPA_dashboard_roster_vs_NYSERDA.xlsx, 12/9/2026 version: the dashboard NYPA
re-published on 12/8/2026 alongside its Dec-2026 public comment draft plan, 72 codes) mapped onto the
chart's NYSERDA rows. Utility-scale wind & solar only (storage, storage portfolios, CAES/CO2 storage and
distributed-scale solar of 5 MW or less are excluded; the dashboard has no hydro). Hannacroix (J1, 5 MW) is
kept because NYPA named it as a revived ex-NYSERDA site."""
import pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
D = str(ROOT / "data") + "/"
O = str(ROOT / "output") + "/"
rows = pd.read_pickle(O + "rows.pkl")
ros = pd.read_excel(D + "nypa_roster.xlsx", sheet_name="NYPA roster", header=3)
ros.columns = [str(c).strip() for c in ros.columns]
ros = ros[ros["NYPA code"].notna()].set_index("NYPA code")
assert len(ros) == 72 and ros.index.is_unique, len(ros)
ros["mw"] = pd.to_numeric(ros["MW (dashboard)"])

def rid(sol, name):
    m = rows[(rows.sol == sol) & (rows.name == name)]
    assert len(m) == 1, (sol, name, len(m)); return m.index[0]

# 1) NYPA partner on a NYSERDA contract that is still active (counted in the bars)
PARTNERED = {
    "B4": [("RESRFP24-1", "Fort Covington Solar Farm")], "B5": [("RESRFP24-1", "Two Rivers Solar Farm")],
    "C1": [("RESRFP24-1", "Mill Point Solar I")], "D3": [("RESRFP24-1", "Somers Solar")],
    "E3": [("RESRFP24-1", "Horseshoe Solar Energy Center")],
    "E9": [("RESRFP23-1", "Canisteo Wind Energy Center"), ("RESRFP25-1", "Canisteo Wind Energy Center")],
    "F3": [("RESRFP23-1", "Garnet Energy Center, LLC")], "F4": [("RESRFP23-1", "Trelina Solar Energy Center, LLC")],
    "N1": [("RESRFP25-1", "Rich Road Solar Energy Center")],
    "Q1": [("RESRFP25-1", "Hecate Energy Greene 1 LLC")], "Q2": [("RESRFP25-1", "Hecate Energy Greene 2 LLC")],
    # new codes in the 12/8/2026 dashboard / draft plan
    "AA2": [("RESRFP23-1", "ELP Granby Solar II")], "AA5": [("RESRFP24-1", "Highbanks Solar")],
    "AD1": [("RESRFP24-1", "York Run Solar")], "AD2": [("RESRFP24-1", "Yellow Barn Solar")],
}
# 2) NYPA project at a site whose only NYSERDA contract(s) were cancelled
REVIVED = {"B6": ("RESRFP21-1", "Fort Edward Solar Farm"), "C2": ("RESRFP24-1", "South Ripley Solar"),
           "F1": ("RESRFP18-1", "Watkins Glen Solar Energy Center"), "F2": ("RESRFP19-1", "North Side Energy Center"),
           "J1": ("RESRFP18-1", "Hannacroix Solar Facility"), "L1": ("RESRFP22-1", "Riverside Solar"),
           "M1": ("RESRFP18-1", "Mohawk Solar"),
           # new codes in the 12/8/2026 dashboard / draft plan
           "AA1": ("RESRFP22-1", "Clear View Solar"), "AA4": ("RESRFP22-1", "Hatchery Solar"),
           "AE1": ("RESRFP22-1", "Oxbow Hill Solar")}   # AE1 is Probable (83 MW vs 140 MW permitted)
# 3) utility-scale wind & solar with no NYSERDA award found
NEW = ["G1", "G4", "G18", "L2", "M2", "N3", "O2",
       "AA6", "AB1", "AC1", "AF1", "B7", "L3", "N4"]

assert set(ros[ros["Match confidence"] == "No NYSERDA award found"].index) == set(NEW)
assert set(ros[ros["Match confidence"].isin(["Confirmed", "Plan-flagged", "Strong inferred", "Probable"])].index) \
    == set(PARTNERED) | set(REVIVED)
rows["nypa_partner"] = False
for code, keys in PARTNERED.items():
    for k in keys:
        i = rid(*k); assert rows.loc[i, "status"] != "Cancelled", k
        rows.loc[i, "nypa_partner"] = True
for code, k in REVIVED.items():
    i = rid(*k); assert rows.loc[i, "status"] == "Cancelled" and not rows.loc[i, "replaced_later"], k

nypa = pd.DataFrame([dict(code=c, name=ros.loc[c, "Location (dashboard / plan)"], mw=ros.loc[c, "mw"],
                          kind="revived" if c in REVIVED else "new",
                          confidence=ros.loc[c, "Match confidence"]) for c in list(REVIVED) + NEW])
# 4) utility-scale wind & solar that NYPA listed in an earlier plan and has since dropped
drop = pd.read_excel(D + "nypa_roster.xlsx", sheet_name="Dropped by NYPA", header=11)
drop.columns = [str(c).strip() for c in drop.columns]
drop = drop[drop["Code"].notna() & (drop["Category"] == "Wind/solar (utility-scale)")]
assert len(drop) == 18 and abs(drop["MW (as last listed)"].sum() - 2376) < 0.01, (len(drop), drop["MW (as last listed)"].sum())
dropped = drop.rename(columns={"Dropped in": "round", "Code": "code", "MW (as last listed)": "mw",
                               "After NYPA's drop": "after"})[["round", "code", "mw", "after"]]

if __name__ == "__main__":
    print(rows[rows.nypa_partner].groupby("year").mw.sum().round(1).to_dict(),
          "total partnered", round(rows[rows.nypa_partner].mw.sum(), 1))
    print(nypa.groupby("kind").mw.sum().to_dict(), "total", nypa.mw.sum())
    print(ros.loc[list(PARTNERED)+list(REVIVED), "Match confidence"].value_counts().to_dict())
    rows.to_pickle(O + "rows_nypa.pkl"); nypa.to_pickle(O + "nypa_only.pkl")
    dropped.to_pickle(O + "nypa_dropped.pkl")
    print("dropped wind/solar", dropped.mw.sum(), dropped.groupby("round").mw.sum().to_dict())
