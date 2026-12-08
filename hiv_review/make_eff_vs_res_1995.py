"""Efficacy vs treatment-emergent resistance, one point per trial, from the user's updated master list.

Usage: python hiv_review/make_eff_vs_res_1995.py <Phase_3_studies_master_list_AB_120426.xlsx>
Writes, in hiv_review/figures/:
  fig3b_eff_vs_res_pct_treated_1995.png (+ _unlabelled.png)  - resistance from column T (% of randomized/treated)
  fig3c_eff_vs_res_pct_tested_1995.png  (+ _unlabelled.png)  - resistance from column U (% of resistance-tested)
  fig3bc_eff_vs_res_1995_data.xlsx                           - every resistance point with its matched efficacy value

Rules (values exactly as stated; nothing extrapolated or recalculated):
- X = efficacy % exactly as plotted in fig1b (make_efficacy_1995.py): column L Week 48 FDA Snapshot, or where absent the
  other Week 48 <50, Week 48 <400, Week 24 or long-acting Month 11/12 value. Symbol fill = efficacy endpoint, as fig1b.
- Y = resistance % exactly as plotted in fig2b/fig2c (make_resistance_1995.py), incl. the CAB-row rule for CAB+RPV trials.
- Pairing: by trial (NCT ID, else trial name). The efficacy record from the same master row is used; otherwise the
  trial's main efficacy record (e.g. CAB resistance row paired with the CAB/RPV efficacy row). The extra CARES Week 96
  efficacy point is not used. Trials with only one of efficacy/resistance are not plotted (listed in the data workbook).
- Efficacy and resistance timepoints can differ within a trial (resistance timepoint from column W is in the data workbook).
- Spearman rho with a permutation p (10,000 shuffles) is descriptive only.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_efficacy_1995 import CAT_LABEL, CLASS_STYLE, efficacy_trials, label_all, trend_stats, trial_key  # noqa: E402
from make_resistance_1995 import TP_LABEL, build  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")

PANELS = [
    ("T", "TE Resistance to Product - % of Randomized/Treated (n/N)", "fig3b_eff_vs_res_pct_treated_1995",
     "iii-a) Efficacy vs treatment-emergent resistance, % of randomized/treated participants (column T)",
     "Participants with treatment-emergent resistance to the product (% of randomized/treated, column T)"),
    ("U", "TE Resistance to Product - % of Resistance-Tested (n/N)", "fig3c_eff_vs_res_pct_tested_1995",
     "iii-b) Efficacy vs treatment-emergent resistance, % of resistance-tested participants with virologic failure (column U)",
     "Participants with treatment-emergent resistance to the product\n(% of participants with virologic failure who were resistance-tested, column U)"),
]


def pair(eff, res):
    """Join resistance points to efficacy points; returns (pairs, resistance-only, efficacy-only)."""
    eff = [d for d in eff if not d.get("extra")]
    by_key, by_row = {}, {}
    for d in eff:
        by_key.setdefault(trial_key(d), d)  # first record = trial's main (deduplicated) efficacy record
        by_row[d["row"]] = d
    pairs, res_only, used = [], [], set()
    for r in res:
        if r["y"] is None:
            continue
        e = by_row.get(r["row"]) or by_key.get(trial_key(r))
        if e is None or e["eff"] is None:
            res_only.append(r)
            continue
        used.add(id(e))
        pairs.append(dict(r, eff=e["eff"], cat=e["cat"], eff_row=e["row"], eff_note=e["note"], res=r["y"],
                          x=e["eff"], label=f"{r['label']} ({r['year']})"))
    eff_only = [d for d in eff if d["eff"] is not None and id(d) not in used]
    return pairs, res_only, eff_only


def plot(pts, title, ylabel, out, labelled):
    sty = {k: CLASS_STYLE.get(k, ("#999999", "o")) for k in {d["cls"] for d in pts}}
    classes = [k for k in CLASS_STYLE if any(d["cls"] == k for d in pts)]
    classes += sorted({d["cls"] for d in pts} - set(CLASS_STYLE))
    ymax = max(d["res"] for d in pts)
    fig, ax = plt.subplots(figsize=(20, 12), dpi=150)
    for d in pts:
        col, m = sty[d["cls"]]
        x, y = d["x"], d["res"]
        if d["cat"] == "snap":
            ax.scatter(x, y, s=60, marker=m, facecolors=col, edgecolors="black", linewidths=0.5, zorder=3)
        elif d["cat"] == "alt50":
            ax.scatter(x, y, s=60, marker=m, facecolors="none", edgecolors=col, linewidths=1.6, zorder=3)
        elif d["cat"] == "wk24":
            ax.scatter(x, y, s=110, marker=m, facecolors="white", edgecolors=col, hatch="//////", linewidths=1.4, zorder=3)
        elif d["cat"] == "la":
            ax.plot(x, y, marker=m, markersize=10, fillstyle="left", color=col, markerfacecoloralt="white",
                    markeredgecolor="black", markeredgewidth=0.8, linestyle="", zorder=3)
        else:
            ax.scatter(x, y, s=110, marker=m, facecolors="none", edgecolors=col, linewidths=2.0, zorder=3)
            ax.scatter(x, y, s=18, marker=m, color=col, zorder=3)
    xmin = min(d["x"] for d in pts)
    ax.set_xlim(5 * int((xmin - 4) // 5), 100)
    ax.set_ylim(-0.08 * ymax, ymax * 1.08)
    ax.set_xlabel("HIV-1 RNA suppression (%), product arm - Week 48 unless symbol shows otherwise (as plotted in fig1b)")
    ax.set_ylabel(ylabel)
    cnt = {k: sum(d["cat"] == k for d in pts) for k in CAT_LABEL}
    ax.set_title(f"{title}\n{len(pts)} trials with both values ({sum(d['res'] == 0 for d in pts)} at 0% resistance): "
                 f"{cnt['snap']} Week 48 FDA Snapshot, {cnt['alt50']} other Week 48 <50, {cnt['lt400']} Week 48 <400, "
                 f"{cnt['wk24']} Week 24 only, {cnt['la']} long-acting Month 11/12", fontsize=12)
    ax.grid(alpha=0.3)
    st = trend_stats([d["x"] for d in pts], [d["res"] for d in pts])
    p = "< 0.0001" if st["p_rho"] < 1e-4 else f"= {st['p_rho']:.4f}"
    ax.text(0.015, 0.97, f"Spearman \u03c1 = {st['rho']:.2f} (permutation p {p}), n = {st['n']}\n"
            "Descriptive only - mixed endpoints, timepoints and populations; not a meta-analysis.",
            transform=ax.transAxes, fontsize=9, va="top", ha="left",
            bbox=dict(boxstyle="round", fc="white", ec="0.6", alpha=0.95), zorder=6)

    h_cls = [Line2D([], [], marker=sty[k][1], color=sty[k][0], markeredgecolor="black", markeredgewidth=0.5,
                    linestyle="", markersize=8, label=k) for k in classes]
    leg1 = ax.legend(handles=h_cls, loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=8,
                     title="Drug class (column B)", title_fontsize=8.5)
    ax.add_artist(leg1)
    h_cat = [
        Line2D([], [], marker="o", color="0.4", markeredgecolor="black", markeredgewidth=0.5, linestyle="", markersize=8, label="Filled: " + CAT_LABEL["snap"]),
        Line2D([], [], marker="o", color="0.4", markerfacecolor="none", markeredgewidth=1.6, linestyle="", markersize=8, label="Hollow: other Week 48 <50 c/mL analysis"),
        Line2D([], [], marker="o", color="0.4", markerfacecolor="none", markeredgewidth=1.6, markersize=11, linestyle="", label="Large hollow + centre dot: Week 48 <400 c/mL"),
        ax.scatter([], [], s=110, marker="o", facecolors="white", edgecolors="0.4", hatch="//////", linewidths=1.4, label="Hatched: Week 24 only"),
        Line2D([], [], marker="o", color="0.4", markerfacecoloralt="white", fillstyle="left", markeredgecolor="black",
               markersize=10, linestyle="", label="Half-filled: long-acting CAB+RPV Month 11/12"),
    ]
    ax.legend(handles=h_cat, loc="upper left", bbox_to_anchor=(1.01, 0.40), fontsize=8,
              title="Efficacy endpoint (as fig1b)", title_fontsize=8.5)
    fig.text(0.01, 0.005,
             "AI-assisted; not scientifically validated. Source: Phase_3_studies_master_list_AB_120426.xlsx (first sheet). Efficacy = fig1b value (column L, "
             "or other Week 48/<400/Week 24/long-acting value where no Snapshot); resistance = fig2b/2c value (columns T/U, timepoint per column W, "
             "often later than the efficacy timepoint).\nPaired by trial; CAB+RPV resistance uses the cabotegravir row (CARES CAB row 'Not reported'). "
             "Labels show trial (publication year, column J). Trials with only one of the two values are not plotted (see data workbook).",
             fontsize=7)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    if labelled:
        label_all(fig, ax, pts, ykey="res", up_only=lambda d: d["res"] == 0)
    png = os.path.join(FIG, out + ("" if labelled else "_unlabelled") + ".png")
    fig.savefig(png, dpi=150)
    plt.close(fig)
    print(png)
    return st


def main(path):
    eff = efficacy_trials(path)
    ws = load_workbook(path, read_only=True).worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    c = {h: i for i, h in enumerate(rows[0]) if h}
    wb = Workbook()
    wb.remove(wb.active)
    os.makedirs(FIG, exist_ok=True)
    for letter, col, out, title, ylabel in PANELS:
        pts, res_only, eff_only = pair(eff, build(rows, c, col))
        for labelled in (True, False):
            st = plot(pts, title, ylabel, out, labelled)
        print(f"column {letter}: paired {len(pts)}; resistance without efficacy {len(res_only)}; "
              f"efficacy without resistance {len(eff_only)}; rho {st['rho']:.2f} p {st['p_rho']:.4f}")
        sh = wb.create_sheet(f"Column {letter}")
        sh.append(["Status", "Resistance master row", "Efficacy master row", "Publication year (J)", "Drug class (B)",
                   "Product (C)", "Trial", "NCT ID", "Efficacy %", "Efficacy endpoint", "Efficacy note",
                   f"Resistance % (column {letter})", "n/N", "Resistance timepoint (W)", "Resistance timepoint category"])
        for cell in sh[1]:
            cell.font = Font(bold=True)
        for d in sorted(pts, key=lambda d: (d["year"], str(d["trial"]))):
            sh.append(["Plotted", d["row"], d["eff_row"], d["year"], d["cls"], d["product"], d["trial"], d["nct"], d["eff"],
                       CAT_LABEL[d["cat"]], d["eff_note"], d["res"], d["nN"], d["w"], TP_LABEL.get(d["tp"])])
        for d in sorted(res_only, key=lambda d: (d["year"], str(d["trial"]))):
            sh.append(["Not plotted: no efficacy value", d["row"], None, d["year"], d["cls"], d["product"], d["trial"],
                       d["nct"], None, None, None, d["y"], d["nN"], d["w"], TP_LABEL.get(d["tp"])])
        for d in sorted(eff_only, key=lambda d: (d["year"], str(d["trial"]))):
            sh.append([f"Not plotted: no column {letter} value", None, d["row"], d["year"], d["cls"], d["product"],
                       d["trial"], d["nct"], d["eff"], CAT_LABEL[d["cat"]], d["note"], None, None, None, None])
        for cl, wd in zip("ABCDEFGHIJKLMNO", (30, 10, 10, 10, 24, 16, 40, 14, 10, 34, 40, 12, 10, 40, 30)):
            sh.column_dimensions[cl].width = wd
    rm = wb.create_sheet("Read Me")
    for line in (__doc__ or "").strip().splitlines():
        rm.append([line])
    rm.column_dimensions["A"].width = 120
    xlsx = os.path.join(FIG, "fig3bc_eff_vs_res_1995_data.xlsx")
    wb.save(xlsx)
    print(xlsx)


if __name__ == "__main__":
    main(sys.argv[1])
