"""Before/after cohort: onshore wind and solar positions (NYISO types S, W, CR; offshore wind removed) active in the
Oct-2023 NYISO queue file, followed to Oct-2026.

In Aug-Oct 2024 NYISO moved from serial studies to its first cluster study. Many serial positions were withdrawn and
re-entered as C24-xxx cluster positions. A serial position is linked to a cluster 'successor' when the project names
match after dropping generic words (solar, wind, energy center, LLC, numerals...) and the successor is generation of
the same family (solar/CR <-> solar/CR, wind <-> wind; storage-only successors are not counted). A project counts as
alive at a snapshot if its serial position, or any successor, is active or in service; a successor counts
once applied (Date of IR) even if a file does not list it yet, and a successor filed in the 2024 transition (by Dec-2024)
bridges the months between leaving the serial queue and re-applying.

Groups: NYPA = linked to a project in NYPA's Oct-2024 draft plan; NYPA later = first linked in Jul/Dec-2025 plans
(kept separate, not in controls); NYSERDA = any Tier 1 contract in data through 11/25/2025; none = neither.
Inputs: data/nyiso_queue_panel_2023_2026.csv (+ files read by build_state_involvement.py)
Outputs: data/nyiso_cohort_2023_2026.csv, data/nyiso_serial_to_cluster_links.csv"""
import re, pandas as pd
from pathlib import Path
exec(open(Path(__file__).resolve().parent / "build_state_involvement.py").read().split("# ---- queue ----")[0])
R = D.parent
snapsf = pd.read_csv(D / "nypa_plan_snapshots.csv")
oct24 = set(snapsf.query("plan=='oct24'").code)
p = pd.read_csv(D / "nyiso_queue_panel_2023_2026.csv", dtype={"q": str})
p["ir"] = pd.to_datetime(p.ir, errors="coerce")
SN = sorted(s for s in p.snap.unique() if s >= "2023-10")   # every snapshot from the Oct-2023 start on
SNDATE = {s: pd.Timestamp(s + "-01") + pd.offsets.MonthEnd(0) for s in SN}
st = p.pivot_table(index="q", columns="snap", values="status", aggfunc="first")
base = p[p.snap == "2023-10"].drop_duplicates("q").set_index("q")
OSW = r"offshore|ocean wind|vineyard|empire wind|sunrise|attentive|south fork|atlantic shores|bight|beacon|bluepoint"
co = base[(st["2023-10"].reindex(base.index) == "Active") & base.tech.isin(["S", "W", "CR"])]
co = co[~(co.name.astype(str).str.contains(OSW, case=False) | ((co.tech == "W") & co.zone.astype(str).str.contains("J|K")))]

GEN = r"\b(solar|wind|energy|center|farm|project|llc|park|power|plant|and|the|ii|iii|i|iv|[0-9.]+)\b"
key = lambda n: " ".join(re.sub(GEN, " ", re.sub(r"[^a-z0-9. ]", " ", str(n).lower())).split())
fam = lambda t: {"S": "solar", "CR": "solar", "W": "wind"}.get(t)
cl = p[p.q.str.startswith("C")].sort_values("snap").drop_duplicates("q", keep="last")[["q", "name", "tech", "mw", "ir"]]
cl["k"] = cl.name.map(key); cl["fam"] = cl.tech.map(fam)
cst = p[p.q.str.startswith("C")].pivot_table(index="q", columns="snap", values="status", aggfunc="first")

links = []
for q, r in co.iterrows():
    k = key(r["name"])
    if len(k) < 4: continue
    m = cl[(cl.k == k) & (cl.fam == fam(r.tech))]
    for _, c in m.iterrows():
        links.append(dict(q=q, serial_name=r["name"], serial_mw=r.mw, cluster_q=c.q, cluster_name=c["name"],
                          cluster_tech=c.tech, cluster_mw=c.mw, cluster_ir=c.ir.date() if pd.notna(c.ir) else None))
L = pd.DataFrame(links)
REJECT = {("954", "C24-249")}   # "Empire Solar" 158 MW vs "Empire" 60 MW: name too generic to trust
L = L[[(a, b) not in REJECT for a, b in zip(L.q, L.cluster_q)]]; L.to_csv(D / "nyiso_serial_to_cluster_links.csv", index=False)

CIR = cl.set_index("q").ir
def alive(q, s):
    """Serial position active/built, or the project continues as a cluster successor. A successor filed in the
    2024 transition window (by 31-Dec-2024) bridges the gap between leaving the serial queue and applying."""
    if st.loc[q].get(s) in ("Active", "In service"): return True
    for c in (L.loc[L.q == q, "cluster_q"] if len(L) else []):
        cs = cst.loc[c].get(s) if c in cst.index else None
        if cs in ("Active", "In service"): return True
        if cs == "Withdrawn": continue
        ir = CIR.get(c)
        if pd.notna(ir) and (ir <= SNDATE[s] or (s >= "2024-04" and ir <= pd.Timestamp("2024-12-31"))): return True
    return False

def grp(q):
    code = nypa.get(q)
    if code in oct24: return "NYPA (Oct-2024 plan)"
    if code: return "NYPA (added 2025)"
    return "NYSERDA contract" if q in nyserda else "No state support"

df = pd.DataFrame(index=co.index)
df["name"] = co["name"]; df["tech"] = co.tech; df["mw"] = co.mw
df["nypa_code"] = [nypa.get(q) for q in co.index]; df["grp"] = [grp(q) for q in co.index]
df["refiled_as"] = [", ".join(L.loc[L.q == q, "cluster_q"]) if len(L) else "" for q in co.index]
for s in SN:
    df["serial_" + s] = st.loc[co.index, s].reindex(co.index).fillna("absent").values if s in st.columns else "absent"
    df["alive_" + s] = [alive(q, s) for q in co.index]
df.to_csv(D / "nyiso_cohort_2023_2026.csv")
print(len(co), "positions;", len(L), "links;", df.refiled_as.ne("").sum(), "re-filed")

