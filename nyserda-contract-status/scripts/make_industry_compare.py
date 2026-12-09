"""
Social-media chart (4:5 portrait): NYPA's slips and drops set against New York's whole pipeline.

Inputs (all in data/):
  nypa_current_projects.csv              NYPA dates, Dec-2025 plan vs Dec-2026 draft
  nypa_plan_snapshots.csv                NYPA wind/solar carried / dropped by plan document
  nyiso_queue_oct2025_oct2026.csv        every NYISO generation/storage position active in the
                                         Oct-2025 queue file, matched to the Oct-2026 file
  nyserda_delivery_year_nov2025_sep2026.csv  Tier 1 contracts Under Development in the 11/25/2025
                                         dataset (archived copy), matched to the 9/30/2026 dataset
Longer-run figures (NYISO spring 2025 -> Oct 2026, NYSERDA programme cancellations) are computed
in nyiso_year.py and make_chart.py and are entered below as constants with their sources.
"""
import re
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

plt.rcParams["font.family"] = "Liberation Sans"
TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED = "#141414", "#54524c", "#8f8d85"
SURFACE, GRID, RULE = "#ffffff", "#e9e7e1", "#d8d6cf"
NYPA_C, NYISO_C, NYSERDA_C = "#178f7e", "#3d4f6b", "#7a8aa3"
LONG_C = "#c9cfd8"

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data"

# ---------- NYPA ----------
d = pd.read_csv(D / "nypa_current_projects.csv")
def q(x):
    m = re.match(r"Q([1-4]) (20\d\d)", str(x))
    return int(m.group(2)) + (int(m.group(1)) - 1) / 4 if m else None
car = d[d.cod_dec25.notna() & (d.code != "X2") & ~d.cat.eq("Battery portfolios")].copy()
car["slip_mo"] = (car.cod.map(q) - car.cod_dec25.map(q)) * 12
assert len(car) == 34
nypa_n, nypa_s = len(car), int((car.slip_mo > 0).sum())
nypa_mean = car[car.slip_mo > 0].slip_mo.mean()
NYPA_DROP_MW, NYPA_BASE_MW = 1223, 4227          # wind/solar in Dec-2025 plan dropped by Dec-2026 draft
NYPA_ALREADY_WD = 1041                            # of which already withdrawn from the NYISO queue

# ---------- NYISO ----------
ny = pd.read_csv(D / "nyiso_queue_oct2025_oct2026.csv")
act = ny[(ny.status == "Still active") & ny.cod0.notna() & ny.cod1.notna()]
nyiso_n, nyiso_s = len(act), int((act.slip_mo > 0.5).sum())
nyiso_mean = act[act.slip_mo > 0.5].slip_mo.mean()
nyiso_wd = ny[ny.status == "Withdrawn"].mw.sum() / ny.mw.sum()
nyiso_live = int((ny.status == "In service").sum())
NYISO_17MO_WD = 21553 / 45867                     # spring-2025 file -> Oct-2026 file

# ---------- NYSERDA ----------
se = pd.read_csv(D / "nyserda_delivery_year_nov2025_sep2026.csv")
ud = se[se.status_20260930 == "Under Development"]
se_n, se_s = len(ud), int((ud.delivery_year_20260930 > ud.delivery_year_20251125).sum())
se_canc = se[se.status_20260930.str.startswith("Canc", na=False)].mw.sum() / se.mw.sum()
n_canc = int(se.status_20260930.str.startswith("Canc", na=False).sum())
# Tier 1 awards made since 2023 (RESRFP23-1, 24-1, 25-1 and BRRFP23-1), status as of 9/30/2026
cur = pd.read_csv(D / "nyserda_20260930.csv")
cur["mw"] = pd.to_numeric(cur["New Renewable Capacity (MW)"].astype(str).str.replace(",", ""), errors="coerce")
s23 = cur[cur["Solicitation Name"].isin(["RESRFP23-1", "RESRFP24-1", "RESRFP25-1", "BRRFP23-1"])]
s23_canc = s23["Project Status"].str.startswith("Canc", na=False)
S23_SHARE = s23[s23_canc].mw.sum() / s23.mw.sum()
s23_n, s23_nc, s23_op = len(s23), int(s23_canc.sum()), int((s23["Project Status"] == "Operational").sum())
assert (s23_n, s23_nc) == (63, 6)

assert (nypa_s, nyiso_s, se_s) == (19, 59, 29)
print(f"NYPA {nypa_s}/{nypa_n} mean {nypa_mean:.1f} mo | NYISO {nyiso_s}/{nyiso_n} mean {nyiso_mean:.1f} mo "
      f"wd {nyiso_wd:.3f} | NYSERDA {se_s}/{se_n} canc {se_canc:.3f}")

# ---------- figure ----------
W, H = 8.0, 10.0
fig = plt.figure(figsize=(W, H), dpi=200); fig.patch.set_facecolor(SURFACE)
L = 0.35 / W

fig.text(L, 0.972, "NEW YORK RENEWABLES  ·  WHO IS SLIPPING?", fontsize=8.5, color=TEXT_MUTED,
         fontweight="bold", va="top")
fig.text(L, 0.951, "Across New York, renewables are slipping", fontsize=19, fontweight="bold",
         color=TEXT_PRIMARY, va="top")
fig.text(L, 0.913,
         "NYPA's plan, the NYISO interconnection queue and NYSERDA's contracts are all pushing\n"
         "completion dates back, typically by more than a year, and projects are dropping out of\n"
         "all three. Most of what NYPA dropped had already left the grid queue.",
         fontsize=10.2, color=TEXT_SECONDARY, va="top", linespacing=1.45)
fig.add_artist(plt.Line2D([L, 1 - L], [0.828, 0.828], color=RULE, lw=1, transform=fig.transFigure))

def hbars(ax_rect, rows, xmax, fmt, title, sub):
    ax = fig.add_axes(ax_rect)
    n = len(rows)
    for i, (lab, win, v, col, note) in enumerate(rows):
        y = n - 1 - i
        ax.barh(y, xmax, color=GRID, height=0.56, zorder=1)
        ax.barh(y, v, color=col, height=0.56, zorder=2)
        ax.text(v + xmax * 0.015, y, fmt(v), va="center", ha="left", fontsize=12, fontweight="bold",
                color=TEXT_PRIMARY, zorder=3)
        if note:
            ax.text(xmax * 0.995, y, note, va="center", ha="right", fontsize=7.6, color=TEXT_SECONDARY, zorder=3)
        ax.text(-xmax * 0.02, y + 0.1, lab, ha="right", va="bottom", fontsize=9.5, fontweight="bold",
                color=TEXT_PRIMARY)
        ax.text(-xmax * 0.02, y + 0.06, win, ha="right", va="top", fontsize=7.6, color=TEXT_SECONDARY)
    ax.set_xlim(0, xmax); ax.set_ylim(-0.55, n - 0.45); ax.axis("off")
    x0, top = ax_rect[0], ax_rect[1] + ax_rect[3]
    fig.text(L, top + 0.038, title, fontsize=12, fontweight="bold", color=TEXT_PRIMARY, va="bottom")
    fig.text(L, top + 0.012, sub, fontsize=8.3, color=TEXT_SECONDARY, va="bottom")
    return ax

AXL, AXW = 2.35 / W, 5.3 / W
pct = lambda v: f"{100 * v:.0f}%"

# Panel 1: share of projects pushed back, with average push
slip_rows = [
    ("NYPA plan", "Dec. 2025 plan → Dec. 2026 draft", nypa_s / nypa_n, NYPA_C,
     f"{nypa_s} of {nypa_n} · avg. {nypa_mean:.0f} months later"),
    ("NYISO queue", "Oct. 2025 → Oct. 2026 queue files", nyiso_s / nyiso_n, NYISO_C,
     f"{nyiso_s} of {nyiso_n} · avg. {nyiso_mean:.0f} months later"),
    ("NYSERDA contracts", "Nov. 2025 → Sept. 2026 datasets", se_s / se_n, NYSERDA_C,
     f"{se_s} of {se_n} · mostly one year later"),
]
hbars([AXL, 0.6, AXW, 0.15], slip_rows, 1.0, pct,
      "Share of projects whose expected completion was pushed back",
      "Projects still alive in both snapshots. Average delay among those that moved.")

# Panel 2: attrition
drop_rows = [
    ("NYPA plan", "wind & solar, Dec. 2025 → Dec. 2026", NYPA_DROP_MW / NYPA_BASE_MW, NYPA_C,
     f"{100 * NYPA_ALREADY_WD / NYPA_DROP_MW:.0f}% had already left the queue"),
    ("NYISO queue", "Oct. 2025 → Oct. 2026", nyiso_wd, NYISO_C, f"{nyiso_live} of {len(ny)} reached service"),
    ("NYISO queue", "spring 2025 → Oct. 2026 (17 months)", NYISO_17MO_WD, NYISO_C, ""),
    ("NYSERDA contracts", "Nov. 2025 → Sept. 2026", se_canc, NYSERDA_C, f"{n_canc} of {len(se)} contracts cancelled"),
    ("NYSERDA contracts", "all Tier 1 awards since 2023", S23_SHARE, LONG_C,
     f"{s23_nc} of {s23_n} contracts cancelled · {s23_op} operating"),
]
hbars([AXL, 0.19, AXW, 0.29], drop_rows, 1.0, pct,
      "Share of capacity dropped, withdrawn or cancelled",
      "By megawatts. Windows differ, so compare within each row's period.")

# ---------- footer ----------
fy = 0.142
fig.add_artist(plt.Line2D([L, 1 - L], [fy, fy], color=RULE, lw=1, transform=fig.transFigure))
foot = [
    "Sources: NYPA Renewables Strategic Plan (Dec. 2025) and Public Comment Draft (12/8/2026); NYISO Interconnection Queue",
    "files (spring 2025, 10/31/2025, 10/31/2026); NYSERDA Large-Scale Renewable Projects dataset (data through 11/25/2025, via",
    "the Internet Archive, and 9/30/2026). NYISO: generation and storage positions; queue dates are self-reported and often",
    "lag reality, so the 36% is a floor. NYSERDA: Tier 1 contracts (incl. one in Pennsylvania); dates are given only as years.",
    "NYPA: projects in both plans; dropped share counts wind and solar only. Nationally, LBNL finds 13% of 2000–19 queue MW was built.",
]
for k, line in enumerate(foot):
    fig.text(L, fy - 0.012 - 0.0135 * k, line, fontsize=7, color=TEXT_MUTED, va="top")
fig.text(L, 0.014, "Fred Stafford  ·  @fredstaffordcs  ·  PublicPowerReview.org", fontsize=9,
         fontweight="bold", color=TEXT_PRIMARY, va="bottom")
fig.text(1 - L, 0.014, "chart assembled with Claude", fontsize=7.5, color=TEXT_MUTED, va="bottom", ha="right")

out = ROOT / "output" / "ny_pipeline_comparison_social.png"
fig.savefig(out, facecolor=SURFACE, dpi=200)
print("saved", out)
