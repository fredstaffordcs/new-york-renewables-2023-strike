"""
Social-media chart (4:5 portrait): one-year outcomes of New York wind and solar queue positions by state
involvement (NYPA plan, NYSERDA contract, both, neither). Serial-study positions only, so the groups are at a
similar stage; the 26 cluster positions (2024 cluster, early stage, 3 NYPA-linked) are left out.
Input: data/nyiso_state_involvement.csv (build_state_involvement.py)
Output: output/ny_state_involvement_social.png
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
from scipy.stats import fisher_exact

plt.rcParams["font.family"] = "Liberation Sans"
TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED = "#141414", "#54524c", "#8f8d85"
SURFACE, GRID, RULE = "#ffffff", "#e9e7e1", "#d8d6cf"
COL = {"NYPA + NYSERDA": "#0f6b5e", "NYPA only": "#178f7e", "NYSERDA only": "#7a8aa3", "Neither": "#b5b2a8"}

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "nyiso_state_involvement.csv", dtype={"q": str})
s = df[df.sheet == "serial"].copy()
s["wd"] = s.status.eq("Withdrawn")
act = s[(s.status == "Still active") & s.cod0.notna() & s.cod1.notna()].copy()
act["slip"] = act.slip_mo > 0.5

GROUPS = ["NYPA + NYSERDA", "NYPA only", "NYSERDA only", "Neither"]
stats = {}
for g in GROUPS:
    a, b = s[s.group == g], act[act.group == g]
    stats[g] = dict(n=len(a), wd=int(a.wd.sum()), mw=a.mw.sum(), wd_mw=a[a.wd].mw.sum(),
                    n_act=len(b), slip=int(b.slip.sum()), avg=b[b.slip].slip_mo.mean())
state = s[s.group != "Neither"]
any_wd, any_n = int(state.wd.sum()), len(state)
nei_wd, nei_n = stats["Neither"]["wd"], stats["Neither"]["n"]
p_any = fisher_exact([[any_wd, any_n - any_wd], [nei_wd, nei_n - nei_wd]])[1]
for g in GROUPS:
    print(g, stats[g])
print(f"any state involvement {any_wd}/{any_n} vs neither {nei_wd}/{nei_n}, Fisher p={p_any:.3f}")
assert (any_wd, any_n, nei_wd, nei_n) == (7, 60, 7, 15)

# ---------- figure ----------
W, H = 8.0, 10.0
fig = plt.figure(figsize=(W, H), dpi=200); fig.patch.set_facecolor(SURFACE)
L = 0.35 / W

fig.text(L, 0.974, "NEW YORK WIND AND SOLAR  ·  GRID QUEUE, OCT. 2025 → OCT. 2026", fontsize=8.5,
         color=TEXT_MUTED, fontweight="bold", va="top")
fig.text(L, 0.954, "Projects with state backing are\nfar less likely to quit", fontsize=19, fontweight="bold",
         color=TEXT_PRIMARY, va="top", linespacing=1.15)
fig.text(L, 0.872,
         "Of the wind and solar projects in the NYISO queue's main study track, those tied to NYPA's\n"
         "plan or holding a NYSERDA contract withdrew a quarter as often as projects with neither.\n"
         "Projects with both lost none. Delays hit every group.",
         fontsize=10, color=TEXT_SECONDARY, va="top", linespacing=1.45)

# headline tiles
ty = 0.775
for k, (big, small, col) in enumerate([
        (f"{100 * any_wd / any_n:.0f}%", f"of {any_n} state-involved projects\nwithdrew ({any_wd})", "#178f7e"),
        (f"{100 * nei_wd / nei_n:.0f}%", f"of {nei_n} projects with neither\nwithdrew ({nei_wd})", "#8a877d")]):
    x = L + k * 0.47
    fig.text(x, ty, big, fontsize=34, fontweight="bold", color=col, va="top")
    fig.text(x + 0.165, ty - 0.008, small, fontsize=9, color=TEXT_SECONDARY, va="top", linespacing=1.35)
fig.add_artist(plt.Line2D([L, 1 - L], [0.705, 0.705], color=RULE, lw=1, transform=fig.transFigure))

# panels: two columns of bars, rows = groups
LABW = 2.05 / W
colx = [LABW + 0.01, LABW + 0.01 + 0.36]
colw = 0.33
top, rowh = 0.64, 0.105
fig.text(colx[0], 0.682, "Withdrew from the queue", fontsize=11.5, fontweight="bold", color=TEXT_PRIMARY, va="top")
fig.text(colx[1], 0.682, "Date pushed back", fontsize=11.5, fontweight="bold", color=TEXT_PRIMARY, va="top")
fig.text(colx[1], 0.662, "projects still active", fontsize=8, color=TEXT_SECONDARY, va="top")
fig.text(colx[0], 0.662, "share of projects", fontsize=8, color=TEXT_SECONDARY, va="top")

for i, g in enumerate(GROUPS):
    st = stats[g]
    yc = top - i * rowh - 0.03
    fig.text(L, yc + 0.012, g, fontsize=10.5, fontweight="bold", color=TEXT_PRIMARY, va="center")
    fig.text(L, yc - 0.012, f"{st['n']} projects · {st['mw']:,.0f} MW", fontsize=8, color=TEXT_SECONDARY, va="center")
    for c, (num, den, extra) in enumerate([
            (st["wd"], st["n"], ""),
            (st["slip"], st["n_act"], f" · avg. {st['avg']:.0f} mo." if st["slip"] else "")]):
        ax = fig.add_axes([colx[c], yc - 0.017, colw, 0.034])
        v = num / den
        ax.barh(0, 1, color=GRID, height=1, zorder=1)
        ax.barh(0, v, color=COL[g], height=1, zorder=2)
        ax.set_xlim(0, 1); ax.set_ylim(-0.5, 0.5); ax.axis("off")
        fig.text(colx[c] + colw * max(v, 0) + 0.008, yc, f"{100 * v:.0f}%", fontsize=12, fontweight="bold",
                 color=TEXT_PRIMARY, va="center")
        fig.text(colx[c], yc - 0.031, f"{num} of {den}{extra}", fontsize=7.8, color=TEXT_SECONDARY, va="center")

# ---------- footer ----------
fy = 0.2
fig.add_artist(plt.Line2D([L, 1 - L], [fy, fy], color=RULE, lw=1, transform=fig.transFigure))
nyo = stats["NYPA only"]
foot = [
    "How to read this: state programs pick projects they think will succeed, so these results show which projects",
    "survive, not that state involvement causes it. All seven 'neither' withdrawals were 20 MW solar sites whose earlier",
    f"NYSERDA contracts had been cancelled. By capacity, 'NYPA only' looks worse ({100 * nyo['wd_mw'] / nyo['mw']:.0f}% of MW withdrew) because of",
    "one 449 MW wind project. Groups are small; the gap between state-involved and neither is unlikely to be chance",
    f"(Fisher exact test, p = {p_any:.3f}), but differences among the three state groups are not reliable.",
    "",
    "Sources: NYISO Interconnection Queue (10/31/2025 and 10/31/2026 files), onshore wind, solar and solar + storage,",
    "serial-study positions only. NYPA: projects in NYPA's Dec. 2025 Renewables Strategic Plan, matched to queue",
    "positions by the author, mostly by inference. NYSERDA: Tier 1 contracts under development in NYSERDA's",
    "Large-Scale Renewable Projects dataset with data through 11/25/2025 (via the Internet Archive).",
]
for k, line in enumerate(foot):
    fig.text(L, fy - 0.012 - 0.0128 * k, line, fontsize=7, color=TEXT_MUTED, va="top")
fig.text(L, 0.014, "Fred Stafford  ·  @fredstaffordcs  ·  PublicPowerReview.org", fontsize=9,
         fontweight="bold", color=TEXT_PRIMARY, va="bottom")
fig.text(1 - L, 0.014, "chart assembled with Claude", fontsize=7.5, color=TEXT_MUTED, va="bottom", ha="right")

out = ROOT / "output" / "ny_state_involvement_social.png"
fig.savefig(out, facecolor=SURFACE, dpi=200)
print("saved", out.name)
