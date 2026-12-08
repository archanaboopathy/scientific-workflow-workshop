"""Efficacy waterfall: one horizontal bar per trial, earliest publication at top, from the user's updated master list.

Usage: python hiv_review/make_waterfall_1995.py <Phase_3_studies_master_list_AB_120426.xlsx>
Writes hiv_review/figures/fig5_efficacy_waterfall_1995.png

Rules (same values as fig1b, make_efficacy_1995.py; nothing extrapolated):
- One bar per plotted fig1b point (109): column L Week 48 FDA Snapshot, or where absent the other Week 48 <50,
  Week 48 <400, Week 24 or long-acting later-timepoint value. Bar pattern = endpoint; bar colour = column B drug class.
- Rows ordered by column J (publication year), earliest at top; ties by trial name. Row label = column G trial name
  and year; the CARES Week 96 point is plotted at its 2026 paper year, as in fig1b.
- X axis starts at the lowest plotted efficacy rounded down to the nearest 5%.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_efficacy_1995 import CAT_LABEL, CLASS_STYLE, efficacy_trials, short  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")


def bar_style(cat, col):
    """Bar face, edge and hatch for each endpoint category."""
    return {
        "snap": dict(facecolor=col, edgecolor="black", hatch=None),
        "alt50": dict(facecolor="white", edgecolor=col, hatch=None),
        "lt400": dict(facecolor="white", edgecolor=col, hatch="..."),
        "wk24": dict(facecolor="white", edgecolor=col, hatch="////"),
        "la": dict(facecolor=col, edgecolor="black", hatch=None, alpha=0.45),
    }[cat]


def main(path):
    pts = [d for d in efficacy_trials(path) if d["eff"] is not None]
    pts.sort(key=lambda d: (d["year"], str(d["trial"]).upper()))
    x0 = 5 * int(min(d["eff"] for d in pts) // 5)

    fig, ax = plt.subplots(figsize=(15, 0.22 * len(pts) + 3), dpi=150)
    labels = []
    for i, d in enumerate(pts):
        col = CLASS_STYLE.get(d["cls"], ("#999999", "o"))[0]
        st = bar_style(d["cat"], col)
        ax.barh(i, d["eff"] - x0, left=x0, height=0.75, linewidth=1.2, **st)
        ax.text(d["eff"] + 0.4, i, f"{d['eff']:g}%", va="center", fontsize=6.5)
        suffix = d["label"][len(short(d["trial"])):]  # e.g. " Wk96", " (<400)"
        labels.append(f"{d['trial']}{suffix} ({d['year']})")
    ax.set_yticks(range(len(pts)))
    ax.set_yticklabels(labels, fontsize=6.5)
    ax.set_ylim(len(pts) - 0.4, -0.6)  # earliest at top
    ax.set_xlim(x0, 103)
    ax.set_xlabel("HIV-1 RNA suppression (%), product arm - Week 48 unless pattern shows otherwise (as plotted in fig1b)")
    ax.xaxis.set_ticks_position("both")
    ax.tick_params(axis="x", labeltop=True)
    ax.grid(axis="x", alpha=0.3)
    ax.set_axisbelow(True)
    cnt = {k: sum(d["cat"] == k for d in pts) for k in CAT_LABEL}
    ax.set_title(f"Efficacy by trial, ordered by publication year (column J), {pts[0]['year']}-{pts[-1]['year']}\n"
                 f"{len(pts)} bars ({cnt['snap']} Week 48 FDA Snapshot, {cnt['alt50']} other Week 48 <50, "
                 f"{cnt['lt400']} Week 48 <400, {cnt['wk24']} Week 24 only, {cnt['la']} long-acting later timepoint)",
                 fontsize=11, pad=24)

    classes = [k for k in CLASS_STYLE if any(d["cls"] == k for d in pts)]
    classes += sorted({d["cls"] for d in pts} - set(CLASS_STYLE))
    h_cls = [Patch(facecolor=CLASS_STYLE.get(k, ("#999999",))[0], edgecolor="black", label=k) for k in classes]
    leg1 = ax.legend(handles=h_cls, loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=8,
                     title="Drug class (column B)", title_fontsize=8.5)
    ax.add_artist(leg1)
    h_cat = [Patch(label="Solid: " + CAT_LABEL["snap"], **bar_style("snap", "0.4")),
             Patch(label="Outline: other Week 48 <50 c/mL analysis", linewidth=1.2, **bar_style("alt50", "0.4")),
             Patch(label="Dotted: Week 48 <400 c/mL", **bar_style("lt400", "0.4")),
             Patch(label="Diagonal: Week 24 only (<50 c/mL; Study 020 <400)", **bar_style("wk24", "0.4")),
             Patch(label="Pale: long-acting CAB+RPV Month 11/12 or Week 96", **bar_style("la", "0.4"))]
    ax.legend(handles=h_cat, loc="upper left", bbox_to_anchor=(1.01, 0.70), fontsize=8,
              title="Efficacy endpoint (as fig1b)", title_fontsize=8.5)
    fig.text(0.01, 0.003,
             "AI-assisted; not scientifically validated. Source: Phase_3_studies_master_list_AB_120426.xlsx (first sheet). "
             f"Values exactly as plotted in fig1b; one bar per trial (coformulated product row). X axis starts at {x0}% "
             "(lowest value rounded down to 5%).\nEndpoints, timepoints and populations differ between trials and are not "
             "directly comparable. CARES Week 96 is shown at its 2026 paper year.", fontsize=7)
    fig.tight_layout(rect=(0, 0.01, 1, 1))
    os.makedirs(FIG, exist_ok=True)
    png = os.path.join(FIG, "fig5_efficacy_waterfall_1995.png")
    fig.savefig(png, dpi=150)
    plt.close(fig)
    print(f"bars {len(pts)}; x axis from {x0}%; {pts[0]['year']}-{pts[-1]['year']}")
    print(png)


if __name__ == "__main__":
    main(sys.argv[1])
