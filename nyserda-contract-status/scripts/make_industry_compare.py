"""
Social-media chart (4:5 portrait): NYPA's slips and drops set against New York's whole pipeline,
on matched definitions: onshore wind and solar only, about one year in each source.

Inputs (data/):
  nypa_current_projects.csv                 NYPA dates, Dec-2025 plan vs Dec-2026 draft
  nyiso_queue_oct2025_oct2026.csv           NYISO positions active in the Oct-2025 file, matched to Oct-2026
  nyserda_delivery_year_nov2025_sep2026.csv Tier 1 contracts Under Development on 11/25/2025, matched to 9/30/2026
  nypa_matched_dates.csv                    same projects across all three (build_nypa_matched.py)
NYPA dropped wind/solar MW (Dec-2025 plan -> Dec-2026 draft) comes from the 'Dropped by NYPA' tab
(see build_nypa.py); entered below as constants.
Checks done when building (Dec 2026): none of the withdrawn NYISO wind/solar positions re-entered the
Oct-2026 queue under a new position, and none of the cancelled NYSERDA contracts was re-awarded by 9/30/2026,
so withdrawals and cancellations are counted as exits.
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

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data"
WS_NYISO = ["Solar", "Land-based wind", "Solar + storage"]

def qtr(x):
    m = re.match(r"Q([1-4]) (20\d\d)", str(x))
    return int(m.group(2)) + (int(m.group(1)) - 1) / 4 if m else None

# ---------- delays ----------
d = pd.read_csv(D / "nypa_current_projects.csv")
car = d[d.cod_dec25.notna() & (d.code != "X2") & ~d.cat.eq("Battery portfolios") & d.tech.isin(["Solar", "Wind"])].copy()
car["slip"] = (car.cod.map(qtr) - car.cod_dec25.map(qtr)) * 12
nypa_n, nypa_s, nypa_mean = len(car), int((car.slip > 0).sum()), car[car.slip > 0].slip.mean()

ny = pd.read_csv(D / "nyiso_queue_oct2025_oct2026.csv", dtype={"q": str})
ny = ny[ny.tech.isin(WS_NYISO)]
act = ny[(ny.status == "Still active") & ny.cod0.notna() & ny.cod1.notna()]
nyiso_n, nyiso_s, nyiso_mean = len(act), int((act.slip_mo > 0.5).sum()), act[act.slip_mo > 0.5].slip_mo.mean()

se = pd.read_csv(D / "nyserda_delivery_year_nov2025_sep2026.csv")
se = se[se["Renewable Technology"].isin(["Solar", "Land Based Wind", "Land-based Wind"])]
ud = se[se.status_20260930 == "Under Development"]
se_n, se_s = len(ud), int((ud.delivery_year_20260930 > ud.delivery_year_20251125).sum())

# ---------- exits (share of wind/solar MW alive at start that left the pipeline) ----------
NYPA_DROP_MW, NYPA_BASE_MW, NYPA_ALREADY_WD = 1223, 4227, 1041
nyiso_wd = ny[ny.status == "Withdrawn"].mw.sum() / ny.mw.sum()
se_canc_mask = se.status_20260930.str.startswith("Canc", na=False)
se_canc = se[se_canc_mask].mw.sum() / se.mw.sum()

# ---------- matched ----------
mt = pd.read_csv(D / "nypa_matched_dates.csv")
mq = mt[mt.queue_slip_mo.notna()]
ms = mt[mt.nyserda_year_nov2025.notna()]
mq_n, mq_nypa, mq_q = len(mq), int((mq.nypa_slip_mo > 0).sum()), int((mq.queue_slip_mo > 0.5).sum())
mq_later, mq_gap = int((mq.nypa_minus_queue_oct2026_mo > 3).sum()), mq.nypa_minus_queue_oct2026_mo.median()
ms_n, ms_nypa = len(ms), int((ms.nypa_slip_mo > 0).sum())
ms_s = int((ms.nyserda_year_sep2026 > ms.nyserda_year_nov2025).sum())

print(f"delays: NYPA {nypa_s}/{nypa_n} {nypa_mean:.1f}mo | NYISO {nyiso_s}/{nyiso_n} {nyiso_mean:.1f}mo | "
      f"NYSERDA {se_s}/{se_n}\nexits: NYPA {NYPA_DROP_MW / NYPA_BASE_MW:.3f} | NYISO {nyiso_wd:.3f} | NYSERDA {se_canc:.3f} "
      f"({int(se_canc_mask.sum())} of {len(se)})\nmatched: queue {mq_nypa}/{mq_q} of {mq_n}, later {mq_later} gap {mq_gap} | "
      f"NYSERDA {ms_nypa}/{ms_s} of {ms_n}")
assert (nypa_s, nypa_n, nyiso_s, nyiso_n, se_s, se_n) == (12, 24, 32, 82, 29, 48)
assert (mq_n, mq_nypa, mq_q, ms_n, ms_nypa, ms_s) == (15, 9, 4, 8, 4, 5)

# ---------- figure ----------
W, H = 8.0, 10.0
fig = plt.figure(figsize=(W, H), dpi=200); fig.patch.set_facecolor(SURFACE)
L = 0.35 / W

fig.text(L, 0.974, "NEW YORK WIND AND SOLAR  ·  ONE YEAR, THREE PIPELINES", fontsize=8.5, color=TEXT_MUTED,
         fontweight="bold", va="top")
fig.text(L, 0.954, "Across New York, renewables are slipping", fontsize=19, fontweight="bold",
         color=TEXT_PRIMARY, va="top")
fig.text(L, 0.917,
         "Over the same year, NYPA's plan, the NYISO interconnection queue and NYSERDA's contracts\n"
         "all pushed wind and solar dates back and lost projects. For the same projects, NYPA's dates\n"
         "are usually later than the queue's and change more often.",
         fontsize=10, color=TEXT_SECONDARY, va="top", linespacing=1.45)
fig.add_artist(plt.Line2D([L, 1 - L], [0.84, 0.84], color=RULE, lw=1, transform=fig.transFigure))

AXL, AXW = 2.35 / W, 5.3 / W

def panel(top, rows, title, sub, row_h=0.047, sub_h=0.05):
    fig.text(L, top, title, fontsize=11.5, fontweight="bold", color=TEXT_PRIMARY, va="top")
    fig.text(L, top - 0.024, sub, fontsize=8.2, color=TEXT_SECONDARY, va="top", linespacing=1.35)
    h = row_h * len(rows)
    ax = fig.add_axes([AXL, top - sub_h - h, AXW, h])
    n = len(rows)
    for i, (lab, win, v, col, note) in enumerate(rows):
        y = n - 1 - i
        ax.barh(y, 1, color=GRID, height=0.6, zorder=1)
        ax.barh(y, v, color=col, height=0.6, zorder=2)
        ax.text(v + 0.015, y, f"{100 * v:.0f}%", va="center", ha="left", fontsize=11.5, fontweight="bold",
                color=TEXT_PRIMARY, zorder=3)
        if note:
            ax.text(0.995, y, note, va="center", ha="right", fontsize=7.5, color=TEXT_SECONDARY, zorder=3)
        ax.text(-0.02, y + 0.08, lab, ha="right", va="bottom", fontsize=9.2, fontweight="bold", color=TEXT_PRIMARY)
        ax.text(-0.02, y + 0.04, win, ha="right", va="top", fontsize=7.4, color=TEXT_SECONDARY)
    ax.set_xlim(0, 1); ax.set_ylim(-0.5, n - 0.5); ax.axis("off")
    return top - sub_h - h

y = panel(0.818, [
    ("NYPA plan", "Dec. 2025 plan → Dec. 2026 draft", nypa_s / nypa_n, NYPA_C,
     f"{nypa_s} of {nypa_n} · avg. {nypa_mean:.0f} months later"),
    ("NYISO queue", "Oct. 2025 → Oct. 2026 queue files", nyiso_s / nyiso_n, NYISO_C,
     f"{nyiso_s} of {nyiso_n} · avg. {nyiso_mean:.0f} months later"),
    ("NYSERDA contracts", "Nov. 2025 → Sept. 2026 datasets", se_s / se_n, NYSERDA_C,
     f"{se_s} of {se_n} · years only"),
], "Projects whose expected completion was pushed back",
   "Wind and solar projects still alive at both ends of the window.")

y = panel(y - 0.03, [
    ("NYPA plan", "dropped from plan", NYPA_DROP_MW / NYPA_BASE_MW, NYPA_C,
     f"{100 * NYPA_ALREADY_WD / NYPA_DROP_MW:.0f}% had already left the queue"),
    ("NYISO queue", "withdrawn", nyiso_wd, NYISO_C, "none re-filed"),
    ("NYSERDA contracts", "cancelled", se_canc, NYSERDA_C,
     f"{int(se_canc_mask.sum())} of {len(se)} contracts · none re-awarded"),
], "Wind and solar capacity that left each pipeline",
   "Share of megawatts alive at the start of the same windows.")

y = panel(y - 0.03, [
    ("NYPA plan", f"{mq_n} projects with live queue positions", mq_nypa / mq_n, NYPA_C,
     f"{mq_nypa} of {mq_n} moved later"),
    ("NYISO queue", "same projects", mq_q / mq_n, NYISO_C,
     f"{mq_q} of {mq_n} moved later"),
    ("NYPA plan", f"{ms_n} projects with NYSERDA contracts", ms_nypa / ms_n, NYPA_C,
     f"{ms_nypa} of {ms_n} moved later"),
    ("NYSERDA contracts", "same projects", ms_s / ms_n, NYSERDA_C,
     f"{ms_s} of {ms_n} moved later"),
], "Same projects, different sources",
   f"NYPA projects linked to a queue position or NYSERDA contract. NYPA's current date is later\n"
   f"than the queue's for {mq_later} of {mq_n} (median {mq_gap:.0f} months later).", row_h=0.04, sub_h=0.062)

# ---------- footer ----------
fy = 0.112
fig.add_artist(plt.Line2D([L, 1 - L], [fy, fy], color=RULE, lw=1, transform=fig.transFigure))
foot = [
    "Sources: NYPA Renewables Strategic Plan (Dec. 2025) and Public Comment Draft (12/8/2026); NYISO Interconnection Queue (10/31/2025,",
    "10/31/2026); NYSERDA Large-Scale Renewable Projects dataset (11/25/2025 via the Internet Archive, and 9/30/2026). Onshore wind and",
    "solar only; NYPA's small (5 MW or less) sites excluded; NYSERDA includes one Pennsylvania project. NYPA codes are matched to projects",
    "by the author, mostly by inference. Longer view: 47% of queue MW withdrew from spring 2025 to Oct. 2026; 11% of NYSERDA Tier 1 MW",
    "awarded since 2023 is cancelled.",
]
for k, line in enumerate(foot):
    fig.text(L, fy - 0.011 - 0.0128 * k, line, fontsize=6.8, color=TEXT_MUTED, va="top")
fig.text(L, 0.014, "Fred Stafford  ·  @fredstaffordcs  ·  PublicPowerReview.org", fontsize=9,
         fontweight="bold", color=TEXT_PRIMARY, va="bottom")
fig.text(1 - L, 0.014, "chart assembled with Claude", fontsize=7.5, color=TEXT_MUTED, va="bottom", ha="right")

out = ROOT / "output" / "ny_pipeline_comparison_social.png"
fig.savefig(out, facecolor=SURFACE, dpi=200)
print("saved", out.name)
