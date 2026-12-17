"""Chart: share of Nov-2023 onshore wind/solar queue positions still alive (serial position or re-filed cluster
successor active or built) by state-support group. Run build_before_after.py first.
Input: data/nyiso_cohort_2023_2026.csv   Output: output/ny_before_after_social.png"""
import pandas as pd
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import fisher_exact
R = Path(__file__).resolve().parents[1]
d = pd.read_csv(R / "data/nyiso_cohort_2023_2026.csv", dtype={"q": str})
SN = sorted(c[6:] for c in d.columns if c.startswith("alive_"))
X = [pd.Timestamp(s + "-01") + pd.offsets.MonthEnd(0) for s in SN]   # plotted at each file's data date
G = {"NYPA (Oct-2024 plan)": ("NYPA partner projects", "#0b6e4f"),
     "NYSERDA contract": ("NYSERDA contract, not NYPA", "#d08a00"),
     "No state support": ("No state support", "#8a8f98")}
a = d[d["alive_2024-09"]]; dead = ~a["alive_2026-10"]
cnt = {g: (dead[a.grp == g].sum(), (a.grp == g).sum()) for g in d.grp.unique()}
T = a.grp == "NYPA (Oct-2024 plan)"; N = a.grp == "NYSERDA contract"
p_ = fisher_exact([[dead[T].sum(), (~dead[T]).sum()], [dead[N].sum(), (~dead[N]).sum()]])[1]

plt.rcParams["font.family"] = "Liberation Sans"
fig, ax = plt.subplots(figsize=(8, 10), dpi=200)
ax.axvspan(pd.Timestamp("2024-04-01"), pd.Timestamp("2024-09-30"), color="#ececf1", zorder=0)
ax.text(pd.Timestamp("2024-04-10"), 104, "2024 queue\npurge", fontsize=9.5, color="#555", va="bottom")
ax.axvline(pd.Timestamp("2024-10-08"), color="#444", ls="--", lw=1)
ax.text(pd.Timestamp("2024-10-25"), 4, "NYPA's first\nplan, Oct 2024", fontsize=9.5, color="#444")
for g, (lab, c) in G.items():
    s = d[d.grp == g]; y = [100 * s["alive_" + k].mean() for k in SN]
    gap = SN.index("2025-05")   # no files between Sep-2024 and May-2025: draw that stretch dotted
    ax.plot(X[:gap], y[:gap], color=c, lw=3.2, marker="o", ms=5, zorder=3)
    ax.plot(X[gap - 1:gap + 1], y[gap - 1:gap + 1], color=c, lw=2, ls=(0, (1, 2.5)), zorder=2)
    ax.plot(X[gap:], y[gap:], color=c, lw=3.2, marker="o", ms=5, zorder=3)
    ax.text(X[-1] + pd.Timedelta(days=25), y[-1], f"{y[-1]:.0f}%", color=c, va="center", fontsize=14, fontweight="bold")
    ax.text(X[-1] + pd.Timedelta(days=25), y[-1] - 4.5, f"of {len(s)}", color=c, va="center", fontsize=9.5)
T_ = [pd.Timestamp(f"{y}-{m:02d}-01") for y in (2024, 2025, 2026) for m in (1, 7)] + [pd.Timestamp("2027-01-01")]
ax.set_xticks(T_); ax.set_xticklabels([t.strftime("%b\n%Y") for t in T_], fontsize=10.5)
ax.set_ylim(0, 113); ax.set_xlim(pd.Timestamp("2023-09-01"), pd.Timestamp("2027-04-15")); ax.set_yticks(range(0, 101, 20))
ax.set_yticklabels([f"{v}%" for v in range(0, 101, 20)], fontsize=10)
for s_ in ("top", "right"): ax.spines[s_].set_visible(False)
fig.text(0.06, 0.955, "State-backed projects outlasted\nthe rest of New York's queue", fontsize=21, fontweight="bold", va="top")
fig.text(0.06, 0.865, "Onshore wind and solar projects in NYISO's queue in Oct 2023: share still in the\nqueue (including re-filed into the new cluster study) or built", fontsize=11.5, color="#333", va="top")
y0 = 0.315
for i, (g, (lab, c)) in enumerate(G.items()):
    fig.text(0.07, y0 - i * 0.027, "● " + lab, color=c, fontsize=12, fontweight="bold")
fig.text(0.07, 0.235,
    "NYPA's partners were strong before NYPA named them: none had left the queue by Sep 2024.\n"
    "After Sep 2024: NYPA partners %d of %d gone, NYSERDA-only %d of %d, no support %d of %d.\n"
    "The NYPA vs NYSERDA-only gap is not statistically clear (Fisher p = %.2f)." % (
        *cnt["NYPA (Oct-2024 plan)"], *cnt["NYSERDA contract"], *cnt["No state support"], p_),
    fontsize=9.8, color="#222", va="top", linespacing=1.4)
fig.text(0.07, 0.15,
    "NYPA = matched to a project in NYPA's Oct-2024 draft (author's inference). Projects NYPA added in 2025 (15)\n"
    "are not shown: of those still active in Sep 2024, %d left later, similar to NYSERDA-only. NYSERDA = any Tier 1 contract by 11/25/2025.\n"
    "Re-filed = serial position matched by name to a same-technology cluster position. Offshore wind excluded.\n"
    "Dots are queue files at their data dates. Dotted: no archived files exist for Oct 2024-Apr 2025.\nSource: NYISO queue files (2023-24 via Internet Archive), NYPA plans, NYSERDA open data" % cnt["NYPA (added 2025)"][0],
    fontsize=8.3, color="#555", va="top", linespacing=1.35)
fig.text(0.07, 0.035, "Fred Stafford · @fredstaffordcs · PublicPowerReview.org      chart assembled with Claude", fontsize=9, color="#555")
fig.subplots_adjust(left=0.1, right=0.92, top=0.8, bottom=0.39)
fig.savefig(R / "output/ny_before_after_social.png")
print(cnt, "p=%.3f" % p_)
