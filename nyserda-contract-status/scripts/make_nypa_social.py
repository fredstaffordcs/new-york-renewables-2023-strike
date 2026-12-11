"""
Social-media chart (4:5 portrait): NYPA's current renewables roster by technology and developer role,
with project size, expected completion and how far each date moved since the Dec-2025 plan.

Data: data/nypa_current_projects.csv (72 dashboard entries, 12/8/2026, with the Dec-2025 plan's
completion date for carried-over codes) and data/nypa_portfolio_sites.csv (101 storage sites from the
Dec-2026 draft's Appendices A-1 to A-3).
"""
import math, re
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from pathlib import Path

plt.rcParams["font.family"] = "Liberation Sans"
TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED = "#141414", "#54524c", "#8f8d85"
SURFACE, GRID, RULE = "#ffffff", "#e9e7e1", "#d8d6cf"
CODEV, SELF = "#178f7e", "#d9822b"           # teal = co-developed, amber = NYPA self-developed
GEN, STO = "#3d4f6b", "#a9b6c9"

ROOT = Path(__file__).resolve().parents[1]
d = pd.read_csv(ROOT / "data" / "nypa_current_projects.csv")
sites = pd.read_csv(ROOT / "data" / "nypa_portfolio_sites.csv")
assert len(d) == 72 and len(sites) == 101

def q(x):
    m = re.match(r"Q([1-4]) (20\d\d)", str(x))
    return int(m.group(2)) + (int(m.group(1)) - 1) / 4 + 0.125 if m else None   # centre of the quarter
d["t"] = d.cod.map(q); d["t25"] = d.cod_dec25.map(q)
# X2: two phases (150 MW Q4 2029, 100 MW Q4 2030)
x2 = d[d.code == "X2"].iloc[0]
d = pd.concat([d[d.code != "X2"],
               pd.DataFrame([dict(x2, mw=150.0, t=q("Q4 2029")), dict(x2, mw=100.0, t=q("Q4 2030"))])])
proj = d[~d.cat.eq("Battery portfolios")].copy()
assert proj.t.notna().all()
sites["t"] = sites.cod.map(q)
port = sites.groupby("t", as_index=False).mw.sum().assign(own="Co-developed with a partner", t25=None,
                                                           cat="Battery portfolios", code="")

# ---------- headline numbers ----------
TOTAL = d.mw.sum()
SELF_MW = d[d.own == "NYPA self-developed"].mw.sum(); SELF_N = (d.own == "NYPA self-developed").sum() - 0
CODEV_SHARE = 1 - SELF_MW / TOTAL
allt = pd.concat([proj[["t", "mw"]], port[["t", "mw"]]])
BY2028 = allt[allt.t < 2029].mw.sum()
car = proj[proj.t25.notna() & (proj.code != "X2")].copy(); car["slip"] = (car.t - car.t25) * 4
SLIPPED = car[car.slip > 0]
N_CAR, N_SLIP, MEAN_SLIP_Q = len(car), len(SLIPPED), SLIPPED.slip.mean()
assert abs(TOTAL - 7782.6) < 1 and N_CAR == 34 and N_SLIP == 19
N_ENTRIES = 72

# ---------- layout (inches) ----------
W, H = 8.0, 10.0
fig = plt.figure(figsize=(W, H), dpi=200); fig.patch.set_facecolor(SURFACE)
X0, X1 = 2027.0, 2034.0
AX_L, AX_W = 1.62, 6.08                       # axes left & width (in)
IN_PER_YR = AX_W / (X1 - X0)
rad = lambda mw: max(0.022, 0.0072 * math.sqrt(mw))   # bubble radius (in); area ~ MW

LANES = [("Wind", "Wind"), ("Solar", "Solar"), ("Solar + storage", "Solar + storage"),
         ("Small solar (5 MW or less)", "Small solar (\u22645 MW)"),
         ("Battery storage", "Battery storage"), ("Long-duration storage", "Long-duration storage"),
         ("Battery portfolios", "Battery portfolios")]

def pack(items):
    """Place bubbles (x_in, r) on a horizontal line; returns y offsets (in) with no overlaps."""
    placed = []
    for x, r in items:
        best = None
        for k in range(0, 200):
            for sgn in ((0,) if k == 0 else (1, -1)):
                y = sgn * k * 0.012
                if all((x - px) ** 2 + (y - py) ** 2 >= (r + pr + 0.008) ** 2 for px, py, pr in placed):
                    best = y; break
            if best is not None: break
        placed.append((x, best, r))
    return placed

lane_data = []
for key, lab in LANES:
    sub = (port if key == "Battery portfolios" else proj[proj.cat == key]).sort_values("mw", ascending=False)
    items = [((r.t - X0) * IN_PER_YR, rad(r.mw)) for r in sub.itertuples()]
    pl = pack(items)
    top = max(y + r for _, y, r in pl); bot = min(y - r for _, y, r in pl)
    lane_data.append((key, lab, sub.reset_index(drop=True), pl, top, bot))
PAD = 0.05
heights = [max(0.42, (top - bot) + 2 * PAD) for *_, top, bot in lane_data]
MAIN_H = sum(heights)
MAIN_TOP = 7.1                               # inches from bottom of figure
MAIN_BOT = MAIN_TOP - MAIN_H
assert MAIN_BOT > 2.9, MAIN_H
ax = fig.add_axes([AX_L / W, MAIN_BOT / H, AX_W / W, MAIN_H / H])
ax.set_xlim(0, AX_W); ax.set_ylim(-MAIN_H, 0); ax.axis("off")

# year grid
for yr in range(int(X0), int(X1) + 1):
    xx = (yr - X0) * IN_PER_YR
    ax.plot([xx, xx], [-MAIN_H, 0], color=GRID, lw=0.8, zorder=0)
# lanes
y_cursor = 0
for i, ((key, lab, sub, pl, top, bot), h) in enumerate(zip(lane_data, heights)):
    base = y_cursor - h / 2 - (top + bot) / 2  # lane centre line
    if i % 2 == 0:
        ax.add_patch(plt.Rectangle((0, y_cursor - h), AX_W, h, color="#f7f6f2", zorder=0, lw=0))
    n = len(sub) if key != "Battery portfolios" else 101
    mwsum = sub.mw.sum()
    unit = "sites" if key == "Battery portfolios" else ("project" if n == 1 else "projects")
    yc = (MAIN_TOP + y_cursor - h / 2) / H
    one = lab.replace("\n", " ")
    fig.text((AX_L - 0.1) / W, yc + 0.006, one, ha="right", va="bottom", fontsize=9.5, fontweight="bold",
             color=TEXT_PRIMARY)
    fig.text((AX_L - 0.1) / W, yc + 0.003, f"{n} {unit}, {mwsum:,.0f} MW", ha="right", va="top",
             fontsize=7.5, color=TEXT_SECONDARY)
    for r, (x, yo, rr) in zip(sub.itertuples(), pl):
        cy = base + yo
        col = SELF if r.own == "NYPA self-developed" else CODEV
        ax.add_patch(Circle((x, cy), rr, facecolor=col, edgecolor=SURFACE, lw=0.7, alpha=0.92, zorder=3))
        if key != "Battery portfolios":
            r_obj = r
            if r_obj.code == "D3":
                ax.add_patch(Circle((x, cy), rr + 0.035, fill=False, edgecolor=TEXT_PRIMARY, lw=1.1, zorder=4))
    y_cursor -= h

# annotations (in lane coordinates): find bubble positions by code
pos = {}
y_cursor = 0
for (key, lab, sub, pl, top, bot), h in zip(lane_data, heights):
    base = y_cursor - h / 2 - (top + bot) / 2
    for r, (x, yo, rr) in zip(sub.itertuples(), pl):
        if key != "Battery portfolios": pos.setdefault(r.code, (x, base + yo, rr))
    y_cursor -= h
def note(code, text, dx, dy, ha="left"):
    x, y, r = pos[code]
    ax.annotate(text, (x, y), xytext=(x + dx, y + dy), fontsize=7.3, color=TEXT_PRIMARY, ha=ha, va="center",
                zorder=7, linespacing=1.05,
                arrowprops=dict(arrowstyle="-", color=TEXT_MUTED, lw=0.6, shrinkA=0, shrinkB=r * 72 + 1))
note("D3", "Somers Solar (20 MW,\nNYPA-owned): under\nconstruction", -0.66, 0.36)
note("P1", "500 MW compressed-air\nstorage, Lewis County", 0.5, 0.05)
note("E9", "291 MW wind,\nSteuben County", 0.28, 0.06)
note("N1", "Rich Road Solar, 240 MW\n(NYPA taking 51%)", 0.62, 0.12)
note("M1", "Montgomery Co. solar: cut to\n64 MW, pushed back 3 years", -0.12, -0.38, ha="right")

# x axis labels on top of the main panel
for yr in range(int(X0), int(X1)):
    xx = (yr + 0.5 - X0) * IN_PER_YR
    fig.text((AX_L + xx) / W, (MAIN_TOP + 0.06) / H, str(yr), ha="center", va="bottom", fontsize=9,
             color=TEXT_SECONDARY, fontweight="bold")
fig.text((AX_L - 0.1) / W, (MAIN_TOP + 0.06) / H, "Expected completion →", ha="right", va="bottom",
         fontsize=8, color=TEXT_MUTED)

# ---------- bottom row: MW due each year | how far dates moved ----------
BOT_TOP, BOT_H = MAIN_BOT - 0.48, 0.95
def panel_title(x_in, text):
    fig.text(x_in / W, (BOT_TOP + 0.2) / H, text, fontsize=10, fontweight="bold", color=TEXT_PRIMARY, va="bottom")
# left: MW due each year
LW = 3.55
sb = fig.add_axes([0.35 / W, (BOT_TOP - BOT_H) / H, LW / W, BOT_H / H])
allc = pd.concat([proj[["t", "mw", "cat"]], port[["t", "mw", "cat"]]])
allc["yr"] = allc.t.astype(int)
allc["grp"] = allc.cat.map(lambda c: "sto" if c in ("Battery storage", "Long-duration storage", "Battery portfolios") else "gen")
yrs = list(range(int(X0), int(X1)))
g = allc.groupby(["yr", "grp"]).mw.sum().unstack(fill_value=0).reindex(yrs, fill_value=0)
assert abs(g.values.sum() - TOTAL) < 0.01
sb.bar(range(len(yrs)), g["gen"], width=0.7, color=GEN, lw=0)
sb.bar(range(len(yrs)), g["sto"], width=0.7, bottom=g["gen"], color=STO, lw=0)
for i, (yr, r) in enumerate(g.iterrows()):
    sb.text(i, r.sum() + 60, f"{r.sum():,.0f}", ha="center", va="bottom", fontsize=7.5, color=TEXT_SECONDARY)
sb.set_xticks(range(len(yrs))); sb.set_xticklabels([str(y) for y in yrs], fontsize=7.5, color=TEXT_SECONDARY)
sb.set_ylim(0, g.sum(axis=1).max() * 1.22); sb.set_yticks([])
for sp in ("top", "right", "left"): sb.spines[sp].set_visible(False)
sb.spines["bottom"].set_color(RULE); sb.tick_params(length=0)
panel_title(0.35, "MW due each year")
for k, (c, lab) in enumerate([(GEN, "Wind & solar"), (STO, "Storage")]):
    x = 0.35 + k * 1.05
    fig.add_artist(plt.Rectangle((x / W, (BOT_TOP + 0.05) / H), 0.1 / W, 0.1 / H, color=c, transform=fig.transFigure))
    fig.text((x + 0.14) / W, (BOT_TOP + 0.1) / H, lab, fontsize=7.5, va="center", color=TEXT_SECONDARY)

# right: how far completion dates moved between the Dec-2025 plan and now (carried-over projects)
RX = 4.35; RW = W - 0.35 - RX
sl = fig.add_axes([RX / W, (BOT_TOP - BOT_H) / H, RW / W, BOT_H / H])
mo = car.slip * 3
BUCKETS = [("Same or\nearlier", (mo <= 0)), ("1–6\nmonths", (mo > 0) & (mo <= 6)),
           ("7–12\nmonths", (mo > 6) & (mo <= 12)), ("13–24\nmonths", (mo > 12) & (mo <= 24)),
           ("25–36\nmonths", (mo > 24) & (mo <= 36))]
assert sum(m.sum() for _, m in BUCKETS) == N_CAR
cnt = [int(m.sum()) for _, m in BUCKETS]
cols = [TEXT_MUTED, "#e0a7a7", "#c97373", "#a83f3f", "#7d2626"]
sl.bar(range(len(cnt)), cnt, width=0.7, color=cols, lw=0)
for i, c in enumerate(cnt):
    sl.text(i, c + 0.4, f"{c}", ha="center", va="bottom", fontsize=8.5, color=TEXT_PRIMARY, fontweight="bold")
sl.set_xticks(range(len(cnt)))
sl.set_xticklabels([b for b, _ in BUCKETS], fontsize=7.3, color=TEXT_SECONDARY, linespacing=1.0)
sl.set_ylim(0, max(cnt) * 1.25); sl.set_yticks([])
for sp in ("top", "right", "left"): sl.spines[sp].set_visible(False)
sl.spines["bottom"].set_color(RULE); sl.tick_params(length=0)
panel_title(RX, "Completion pushed back, in one year")
fig.text(RX / W, (BOT_TOP + 0.1) / H, f"Projects in both the Dec. 2025 plan and the Dec. 2026 draft ({N_CAR})",
         fontsize=7.3, color=TEXT_SECONDARY, va="center")

# ---------- header ----------
L = 0.35 / W
fig.text(L, 0.972, "NEW YORK POWER AUTHORITY  ·  RENEWABLES PIPELINE", fontsize=8.5, color=TEXT_MUTED,
         fontweight="bold", va="top")
fig.text(L, 0.951, "NYPA's renewables are mostly years away,", fontsize=19, fontweight="bold",
         color=TEXT_PRIMARY, va="top")
fig.text(L, 0.921, "as dates slip across New York", fontsize=19, fontweight="bold", color=TEXT_PRIMARY, va="top")
fig.text(L, 0.884,
         f"NYPA's Dec. 2026 draft plan lists {N_ENTRIES} projects and storage portfolios, {TOTAL:,.0f} MW in all.\n"
         f"None is operating, and only {100 * BY2028 / TOTAL:.0f}% of the capacity is due by the end of 2028.",
         fontsize=10.5, color=TEXT_SECONDARY, va="top", linespacing=1.45)

tiles = [(f"{TOTAL / 1000:.1f} GW", "listed, none operating"),
         (f"{100 * CODEV_SHARE:.0f}%", "co-developed with\nprivate partners"),
         ("1 project", "under construction\n(20 MW)"),
         (f"{N_SLIP} of {N_CAR}", f"slipped ~{MEAN_SLIP_Q * 3:.0f} months in a year;\nNYISO queue slips: ~16 months")]
tw = (W - 0.7) / 4
for i, (big, small) in enumerate(tiles):
    x = 0.35 + i * tw
    fig.text(x / W, 0.828, big, fontsize=17, fontweight="bold", color=CODEV if i != 3 else TEXT_PRIMARY, va="top")
    fig.text(x / W, 0.797, small, fontsize=8, color=TEXT_SECONDARY, va="top", linespacing=1.15)
fig.add_artist(plt.Line2D([L, 1 - L], [0.768, 0.768], color=RULE, lw=1, transform=fig.transFigure))

# legend row
ly = 0.75
def dot(x, col, lab):
    fig.add_artist(Circle((x / W, ly), 0.055 / W, transform=fig.transFigure, facecolor=col, edgecolor="none"))
    fig.text((x + 0.1) / W, ly, lab, fontsize=8.5, va="center", color=TEXT_PRIMARY)
dot(0.42, CODEV, "Co-developed with a partner")
dot(2.45, SELF, "NYPA self-developed")
fig.add_artist(Circle((4.1 / W, ly), (rad(20) + 0.035) / W, transform=fig.transFigure, fill=False,
                      edgecolor=TEXT_PRIMARY, lw=1.0))
fig.add_artist(Circle((4.1 / W, ly), rad(20) / W, transform=fig.transFigure, facecolor=CODEV, edgecolor="none"))
fig.text(4.24 / W, ly, "Under construction", fontsize=8.5, va="center", color=TEXT_PRIMARY)
cx = 5.75
for mw in [20, 100, 300]:
    r = rad(mw)
    fig.add_artist(Circle(((cx + r) / W, ly), r / W, transform=fig.transFigure, facecolor="none",
                          edgecolor=TEXT_MUTED, lw=0.8))
    fig.text((cx + 2 * r + 0.04) / W, ly, f"{mw}", fontsize=7, va="center", color=TEXT_MUTED)
    cx += 2 * r + 0.3
fig.text(cx / W, ly, "MW", fontsize=7.5, va="center", color=TEXT_MUTED)

# ---------- footer ----------
fy = 0.118
fig.add_artist(plt.Line2D([L, 1 - L], [fy, fy], color=RULE, lw=1, transform=fig.transFigure))
foot = [
    "Source: NYPA Renewables Dashboard and Renewables Strategic Plan Public Comment Draft (both 12/8/2026); Dec. 2025",
    "Updated Strategic Plan for earlier dates. Dates are NYPA's own estimates; portfolio sites are grouped by quarter.",
    "Most entries are non-binding letters of intent. \u2018Co-developed\u2019 follows NYPA's labels and includes Somers (owned by",
    "NYPA's NYRED subsidiary) and Rich Road (NYRED 51%). Two other projects have begun limited early construction.",
    "One listed solar project (South Ripley, 250 MW) has lost its NYSERDA contract. Battery portfolios: 101 small sites.",
]
for k, line in enumerate(foot):
    fig.text(L, fy - 0.012 - 0.0135 * k, line, fontsize=7, color=TEXT_MUTED, va="top")
fig.text(L, 0.014, "Fred Stafford  ·  @fredstaffordcs  ·  PublicPowerReview.org", fontsize=9,
         fontweight="bold", color=TEXT_PRIMARY, va="bottom")
fig.text(1 - L, 0.014, "chart assembled with Claude", fontsize=7.5, color=TEXT_MUTED, va="bottom", ha="right")

out = ROOT / "output" / "nypa_current_projects_social.png"
fig.savefig(out, facecolor=SURFACE, dpi=200)
print("saved", out, "| main panel height", round(MAIN_H, 2), "in")
print(f"total {TOTAL:,.1f}; self {SELF_MW:,.1f}; by2028 {BY2028:,.1f}; slipped {N_SLIP}/{N_CAR} mean {MEAN_SLIP_Q:.2f} q")
print(g.round(0))
