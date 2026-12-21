"""
Companion chart: how NYPA's renewables pipeline has changed from plan to plan.

Data:
  data/nypa_plan_snapshots.csv - MW of every project card and portfolio site in four NYPA plan documents
      (Oct-2024 draft, Jul-2025 draft, Dec-2025 Updated Plan, Dec-2026 draft), as printed by NYPA.
  output/nypa_dropped.pkl (build_nypa.py) - utility-scale wind & solar NYPA has dropped, with what became
      of each project afterwards ('Dropped by NYPA' tab of data/nypa_roster.xlsx).
Run after build_nypa.py.
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

plt.rcParams["font.family"] = "Liberation Sans"
plt.rcParams["hatch.linewidth"] = 1.0
TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED = "#141414", "#54524c", "#8f8d85"
SURFACE, GRID, RULE = "#ffffff", "#e9e7e1", "#d8d6cf"
NYPA, NYPA_LIGHT = "#178f7e", "#8fd0c4"
OPERATING, CANCELLED, UNDERDEV = "#1c5cab", "#a83f3f", "#dcdad3"

ROOT = Path(__file__).resolve().parents[1]
snap = pd.read_csv(ROOT / "data" / "nypa_plan_snapshots.csv")
dropped = pd.read_pickle(ROOT / "output" / "nypa_dropped.pkl")

PLANS = ["oct24", "jul25", "dec25", "dec26"]
LABELS = ["Oct. 2024\ndraft", "July 2025\ndraft", "Dec. 2025\nplan", "Dec. 2026\ndraft"]
assert set(snap.plan) == set(PLANS)

def flows(cat):
    out = []
    for i, p in enumerate(PLANS):
        cur = snap[(snap.plan == p) & (snap.category == cat)].set_index("code").mw
        if i == 0:
            out.append(dict(total=cur.sum(), carried=0.0, added=cur.sum(), dropped=0.0)); continue
        prev = snap[(snap.plan == PLANS[i - 1]) & (snap.category == cat)].set_index("code").mw
        added = cur[~cur.index.isin(prev.index)].sum()
        out.append(dict(total=cur.sum(), carried=cur.sum() - added, added=added,
                        dropped=prev[~prev.index.isin(cur.index)].sum()))
    return pd.DataFrame(out, index=PLANS)

WS, ST = flows("Wind/solar"), flows("Storage")
# checks against NYPA's own headline totals (all categories) and the dropped-projects tab
tot = snap.groupby("plan").mw.sum()
assert 3500 < tot["oct24"] < 3700 and 6900 < tot["jul25"] < 7000 and 5400 < tot["dec25"] < 5500 and 7700 < tot["dec26"] < 7800, tot
assert abs(WS.dropped.sum() - dropped.mw.sum()) < 0.01, (WS.dropped.sum(), dropped.mw.sum())
DROP_WS = WS.dropped.sum()
EVER_WS = WS.added.sum()                      # every wind/solar MW ever newly listed (first-listed MW)

fig = plt.figure(figsize=(11, 7.4), dpi=300)
fig.patch.set_facecolor(SURFACE)
YMIN, YMAX = -1500, 5500
axes = [fig.add_axes([0.085, 0.215, 0.30, 0.44]), fig.add_axes([0.415, 0.215, 0.30, 0.44])]

def panel(ax, df, title, show_y):
    ax.set_facecolor(SURFACE)
    for gy in range(-1000, YMAX + 1, 1000):
        ax.axhline(gy, color=GRID, linewidth=1, zorder=0)
    ax.axhline(0, color=RULE, linewidth=1.2, zorder=4)
    x = range(len(df)); w = 0.62
    ax.bar(x, df.carried, width=w, color=NYPA, zorder=3, edgecolor=SURFACE, linewidth=1)
    ax.bar(x, df.added, width=w, bottom=df.carried, color=NYPA_LIGHT, zorder=3, edgecolor=SURFACE, linewidth=1)
    ax.bar(x, -df.dropped, width=w, color=SURFACE, hatch="..", edgecolor=TEXT_MUTED, linewidth=0, zorder=3)
    ax.bar(x, -df.dropped, width=w, fill=False, edgecolor=TEXT_MUTED, linewidth=1.1,
           linestyle=(0, (3, 2)), zorder=3.5)
    for i, (_, r) in enumerate(df.iterrows()):
        ax.text(i, r.total + 80, f"{r.total:,.0f}", ha="center", va="bottom", fontsize=9.5, color=TEXT_SECONDARY)
        if r.added > 250 and i > 0:
            ax.text(i, r.carried + r.added / 2, f"+{r.added:,.0f}", ha="center", va="center", fontsize=8.5,
                    color=TEXT_PRIMARY, fontweight="bold", zorder=6)
        if r.dropped > 0:
            ax.text(i, -r.dropped - 70, f"−{r.dropped:,.0f}", ha="center", va="top", fontsize=8.5,
                    color=TEXT_SECONDARY, fontweight="bold")
    ax.set_xticks(list(x)); ax.set_xticklabels(LABELS, fontsize=9, color=TEXT_PRIMARY)
    ax.set_ylim(YMIN, YMAX * 1.04); ax.set_xlim(-0.55, len(df) - 0.45)
    ticks = list(range(-1000, YMAX + 1, 1000))
    ax.set_yticks(ticks)
    ax.set_yticklabels([f"{abs(v):,}" for v in ticks] if show_y else [], fontsize=9, color=TEXT_SECONDARY)
    for side in ("top", "right", "left"): ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_visible(False); ax.tick_params(length=0)
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold", color=TEXT_PRIMARY, pad=8)

panel(axes[0], WS, "Utility-scale wind & solar", True)
panel(axes[1], ST, "Energy storage", False)
axes[0].set_ylabel("MW listed (above 0) / dropped since\nthe previous document (below 0)", fontsize=9.5,
                   color=TEXT_SECONDARY, labelpad=8)

# ---- right panel: what became of the dropped wind & solar ----
ax = fig.add_axes([0.765, 0.215, 0.205, 0.44]); ax.set_facecolor(SURFACE)
confirmed_alive = dropped[dropped.code.isin(["B1", "O1"])].mw.sum()
GROUPS = [
    ("Continues without NYPA:\nactive NYSERDA contract", confirmed_alive, OPERATING),
    ("Possibly continues (if E1 is\nAlle-Catt Wind, now building)", dropped[dropped.code == "E1"].mw.sum(), "#a9c5ea"),
    ("Dead: contract cancelled\nand queue withdrawn", dropped[dropped.after.str.startswith("Dead")].mw.sum(), CANCELLED),
    ("No NYSERDA award;\nqueue position withdrawn", dropped[dropped.after.str.startswith("No NYSERDA award")].mw.sum(), "#d9a3a3"),
    ("Not yet traced\n(Forward Power solar)", dropped[dropped.after.str.startswith("Unknown")].mw.sum(), UNDERDEV),
    ("Unclear (D1, D2: 3 candidates)", dropped[dropped.after.str.startswith("Candidates")].mw.sum(), "#efeee9"),
]
assert abs(sum(g[1] for g in GROUPS) - DROP_WS) < 0.01
STEP = 1.7
ys = [STEP * i for i in range(len(GROUPS))][::-1]
for y, (lab, v, c) in zip(ys, GROUPS):
    ax.barh(y, v, height=0.55, color=c, zorder=3)
    ax.text(v + 25, y, f"{v:,.0f}", va="center", ha="left", fontsize=9, color=TEXT_SECONDARY)
    ax.text(0, y + 0.36, lab, va="bottom", ha="left", fontsize=8, color=TEXT_PRIMARY, linespacing=1.05)
ax.set_xlim(0, 900); ax.set_ylim(-0.5, STEP * (len(GROUPS) - 1) + 1.35)
ax.axis("off")
ax.set_title(f"What became of the {DROP_WS:,.0f} MW\nof dropped wind & solar", loc="left", fontsize=11,
             fontweight="bold", color=TEXT_PRIMARY, pad=8)

# ---- legend ----
def swatch(x, y, kind, label):
    if kind == "dotted":
        fig.add_artist(plt.Rectangle((x, y), 0.018, 0.022, transform=fig.transFigure, facecolor=SURFACE,
                                     hatch="..", edgecolor=TEXT_MUTED, linewidth=1, linestyle=(0, (3, 2))))
    else:
        fig.add_artist(plt.Rectangle((x, y), 0.018, 0.022, transform=fig.transFigure, color=kind, linewidth=0))
    fig.text(x + 0.025, y + 0.011, label, fontsize=10, color=TEXT_PRIMARY, va="center")
swatch(0.085, 0.705, NYPA, "Carried over from the previous document")
swatch(0.38, 0.705, NYPA_LIGHT, "Newly added")
swatch(0.53, 0.705, "dotted", "Dropped since the previous document")

# ---- header ----
fig.text(0.085, 0.965, "NYPA RENEWABLES PIPELINE  ·  NEW YORK STATE", fontsize=9, color=TEXT_MUTED,
         ha="left", va="top", fontweight="bold")
fig.text(0.97, 0.965, "DATA AS OF", fontsize=9, color=TEXT_MUTED, ha="right", va="top", fontweight="bold")
fig.text(0.97, 0.9455, "NYPA: 12/08/26", fontsize=9, color=TEXT_MUTED, ha="right", va="top")
fig.text(0.97, 0.929, "NYSERDA: 12/18/26", fontsize=9, color=TEXT_MUTED, ha="right", va="top")
fig.text(0.97, 0.9125, "NYISO: 11/30/26", fontsize=9, color=TEXT_MUTED, ha="right", va="top")
fig.text(0.085, 0.935, "NYPA's renewables list keeps turning over", fontsize=18, fontweight="bold",
         color=TEXT_PRIMARY, ha="left", va="top")
share = round(100 * DROP_WS / EVER_WS)
subtitle = (
    f"Across four plan documents since October 2024, NYPA has listed {EVER_WS:,.0f} MW of utility-scale wind and solar and\n"
    f"dropped {DROP_WS:,.0f} MW of it ({share}%). Its December 2026 draft lists {WS.total['dec26']:,.0f} MW of wind and solar and "
    f"{ST.total['dec26']:,.0f} MW of storage,\nafter dropping {WS.dropped['dec26']:,.0f} MW and {ST.dropped['dec26']:,.0f} MW "
    f"respectively and adding {ST.added['dec26']:,.0f} MW of new storage."
)
fig.text(0.085, 0.885, subtitle, fontsize=11.5, color=TEXT_SECONDARY, ha="left", va="top", linespacing=1.6)
fig.add_artist(plt.Line2D([0.085, 0.97], [0.765, 0.765], color=RULE, linewidth=1, transform=fig.transFigure))

# ---- footer ----
fig.add_artist(plt.Line2D([0.085, 0.97], [0.125, 0.125], color=RULE, linewidth=1, transform=fig.transFigure))
fig.text(0.085, 0.107, "By Fred Stafford, @fredstaffordcs, PublicPowerReview.org  •  chart assembled with Claude",
         fontsize=9, color=TEXT_MUTED, ha="left")
foot = [
    "Sources: NYPA Renewables Strategic Plan drafts (10/8/2024, 7/29/2025, 12/8/2026) and Updated Plan (12/9/2025); MW as printed on each "
    "project card, storage portfolios by site.",
    "The Jan. 2025 plan (37 projects) is not shown separately: its three drops (D1, D2, E1) fall in the Oct. 2024 to July 2025 step. "
    "Distributed solar (under 47 MW in every document) excluded.",
    "Wind & solar includes hybrid solar-plus-storage projects at their listed MW. Entries are mostly non-binding letters of intent. "
    "Net change also reflects resized projects.",
    "Right panel: NYSERDA contract status 12/18/2026 and NYISO queue 11/30/2026, matched through the NY RES rebid crosswalk; "
    "E1 = Alle-Catt is a possible match only.",
]
for k, line in enumerate(foot):
    fig.text(0.085, 0.088 - 0.0175 * k, line, fontsize=7.5, color=TEXT_MUTED, ha="left")

out = ROOT / "output" / "nypa_pipeline_chart.png"
fig.savefig(out, facecolor=SURFACE, dpi=300)
WS.round(1).assign(category="Wind/solar").to_csv(ROOT / "output" / "nypa_pipeline_flows.csv", mode="w")
ST.round(1).assign(category="Storage").to_csv(ROOT / "output" / "nypa_pipeline_flows.csv", mode="a", header=False)
print("saved", out); print(WS.round(1)); print(ST.round(1)); print("ever listed wind/solar", EVER_WS, "share dropped", share)
