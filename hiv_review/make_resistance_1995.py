"""Treatment-emergent resistance vs publication year (1995 onward) from the user's updated master list.

Usage: python hiv_review/make_resistance_1995.py <Phase_3_studies_master_list_AB_120426.xlsx>
Writes, in hiv_review/figures/:
  fig2b_resistance_pct_treated_1995.png (+ _unlabelled.png)  - column T, % of randomized/treated participants
  fig2c_resistance_pct_tested_1995.png  (+ _unlabelled.png)  - column U, % of resistance-tested participants
                                                               (participants with virologic failure who were tested)
  fig2bc_resistance_1995_data.xlsx                           - every trial record, plotted or not

Rules (values exactly as stated in the workbook; nothing extrapolated or recalculated):
- X axis = column J (peer-reviewed publication year). Drug class = column B as updated by the user.
- Y = the leading % of column T or U ("X% (n/N)"); "Not reported" / "Not calculable" are not plotted.
- Symbol fill = resistance timepoint from column W (first timepoint stated):
  filled = Week 48; hollow = later than Week 48 (e.g. Week 96/144, through study);
  half-filled = long-acting CAB+RPV Month 11/12; hollow with centre dot = timepoint not stated.
- One point per trial (rows sharing an NCT ID or trial name). The coformulated product row is used; a component-only
  row of the same arm (e.g. CAB from CAB/RPV, TDF from EFV/TDF/FTC) is not plotted separately. Rows of the same trial
  for a different product/arm (e.g. ACTG A5257 ATV/r and DRV/r) are each plotted.
- Exception (user decision): for CAB+RPV trials the cabotegravir (CAB) row is used instead of the CAB/RPV row, i.e.
  resistance to cabotegravir rather than to either component. If the CAB row is "Not reported" the trial is not
  plotted (CARES), even though the CAB/RPV row has a value.
"""
import os
import re
import sys
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_efficacy_1995 import CLASS_STYLE, label_all, short  # noqa: E402

# Products whose single-drug row replaces the coformulated row of the same trial: {component row: coformulated row}.
USE_COMPONENT_ROW = {"CAB": "CAB/RPV"}

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")

TP_LABEL = {
    "w48": "Week 48",
    "later": "Later than Week 48 (Week 52-213 / through study)",
    "la": "Long-acting CAB+RPV Month 11/12",
    "ns": "Timepoint not stated",
}
TP_ORDER = {"w48": 0, "la": 1, "later": 2, "ns": 3}

PANELS = [
    ("T", "TE Resistance to Product - % of Randomized/Treated (n/N)", "fig2b_resistance_pct_treated_1995",
     "ii-a) Treatment-emergent resistance to the product, % of randomized/treated participants (column T)",
     "Participants with treatment-emergent resistance to the product (% of randomized/treated)"),
    ("U", "TE Resistance to Product - % of Resistance-Tested (n/N)", "fig2c_resistance_pct_tested_1995",
     "ii-b) Treatment-emergent resistance to the product, % of resistance-tested participants with virologic failure (column U)",
     "Participants with treatment-emergent resistance to the product\n(% of participants with virologic failure who were resistance-tested)"),
]


def pct(cell):
    m = re.match(r"^\s*(\d+(?:\.\d+)?)% \((\d+)/(\d+)\)", str(cell or ""))
    return (float(m.group(1)), f"{m.group(2)}/{m.group(3)}") if m else (None, None)


def timepoint(w):
    w = str(w or "")
    if w.startswith("Month 11"):
        return "la"
    m = re.search(r"(?:Week|Weeks?)[\s-]+(\d+)|(\d+)\s+weeks", w, re.I)
    if not m:
        return "ns"
    wk = int(m.group(1) or m.group(2))
    return "w48" if wk <= 48 else "later"


def components(product):
    return {p.strip().upper() for p in re.split(r"[/+]", str(product or "")) if p.strip()}


def build(rows, c, col):
    J, B = c["Peer-Reviewed Publication Year"], c["Drug Class"]
    recs = []
    for i, r in enumerate(rows[1:], 2):
        if not r[J]:
            continue
        v, nN = pct(r[c[col]])
        tp = timepoint(r[c["Resistance Timepoint"]])
        recs.append(dict(row=i, year=int(r[J]), cls=r[B], product=r[c["NIH Abbreviation/Components"]],
                         trial=r[c["Registrational Phase 3 Trial Name"]], nct=r[c["ClinicalTrials.gov ID"]],
                         pop=r[c["Treatment Population"]], y=v, nN=nN, raw=r[c[col]],
                         tp=tp if v is not None else "none", w=r[c["Resistance Timepoint"]],
                         label=short(r[c["Registrational Phase 3 Trial Name"]])))
    groups = defaultdict(list)
    for d in recs:
        key = d["nct"] if str(d["nct"]).startswith("NCT") else short(d["trial"]).upper()
        groups[key].append(d)
    trials = []
    for g in groups.values():
        prods = {str(d["product"]) for d in g}
        drop = {co for comp, co in USE_COMPONENT_ROW.items() if comp in prods}
        replaced = [d for d in g if str(d["product"]) in drop]
        g = [d for d in g if str(d["product"]) not in drop]
        for d in g:
            d["replaced"] = ", ".join(f"{x['row']} ({x['product']}: {x['raw']})" for x in replaced)
        g.sort(key=lambda d: (d["y"] is None, -len(components(d["product"])), TP_ORDER.get(d["tp"], 9), d["row"]))
        keep = dict(g[0])
        kept = [keep]
        for d in g[1:]:
            if d["y"] is None or any(components(d["product"]) <= components(k["product"]) for k in kept):
                continue
            kept.append(dict(d))  # different product/arm of the same trial
        for k in kept:
            k["also_rows"] = ", ".join([str(d["row"]) for d in g if all(d["row"] != x["row"] for x in kept)]
                                       + ([f"replaced: {k['replaced']}"] if k.get("replaced") else []))
            if len(kept) > 1:
                k["label"] = f"{k['label']} ({k['product']})"
        trials.extend(kept)
    return trials


def plot(trials, title, ylabel, out, labelled):
    plotted = [d for d in trials if d["y"] is not None]
    sty = {k: CLASS_STYLE.get(k, ("#999999", "o")) for k in {d["cls"] for d in trials}}
    classes = [k for k in CLASS_STYLE if any(d["cls"] == k for d in plotted)]
    classes += sorted({d["cls"] for d in plotted} - set(CLASS_STYLE))

    by_year = defaultdict(list)
    for d in plotted:
        by_year[d["year"]].append(d)
    for y, ds in by_year.items():
        ds.sort(key=lambda d: (d["cls"], str(d["trial"])))
        n = len(ds)
        for j, d in enumerate(ds):
            d["x"] = y + (0 if n == 1 else -0.38 + 0.76 * j / (n - 1))

    ymax = max(d["y"] for d in plotted)
    fig, ax = plt.subplots(figsize=(20, 12), dpi=150)
    for d in plotted:
        col, m = sty[d["cls"]]
        if d["tp"] == "w48":
            ax.scatter(d["x"], d["y"], s=60, marker=m, facecolors=col, edgecolors="black", linewidths=0.5, zorder=3)
        elif d["tp"] == "later":
            ax.scatter(d["x"], d["y"], s=60, marker=m, facecolors="none", edgecolors=col, linewidths=1.6, zorder=3)
        elif d["tp"] == "la":
            ax.plot(d["x"], d["y"], marker=m, markersize=10, fillstyle="left", color=col, markerfacecoloralt="white",
                    markeredgecolor="black", markeredgewidth=0.8, linestyle="", zorder=3)
        else:
            ax.scatter(d["x"], d["y"], s=110, marker=m, facecolors="none", edgecolors=col, linewidths=2.0, zorder=3)
            ax.scatter(d["x"], d["y"], s=18, marker=m, color=col, zorder=3)
    ax.set_xlim(1994.3, 2026.8)
    ax.set_ylim(-0.08 * ymax, ymax * 1.08)
    ax.set_xticks(range(1995, 2027))
    ax.tick_params(axis="x", labelrotation=60, labelsize=8)
    ax.set_xlabel("Peer-reviewed publication year (column J)")
    ax.set_ylabel(ylabel)
    n_zero = sum(d["y"] == 0 for d in plotted)
    ax.set_title(f"{title}\n{len(plotted)} trials plotted ({n_zero} at 0%); "
                 f"{sum(d['tp'] == 'w48' for d in plotted)} Week 48, {sum(d['tp'] == 'later' for d in plotted)} later timepoint, "
                 f"{sum(d['tp'] == 'la' for d in plotted)} long-acting Month 11/12, {sum(d['tp'] == 'ns' for d in plotted)} timepoint not stated",
                 fontsize=12)
    ax.grid(alpha=0.3)

    h_cls = [Line2D([], [], marker=sty[k][1], color=sty[k][0], markeredgecolor="black", markeredgewidth=0.5,
                    linestyle="", markersize=8, label=k) for k in classes]
    leg1 = ax.legend(handles=h_cls, loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=8,
                     title="Drug class (column B)", title_fontsize=8.5)
    ax.add_artist(leg1)
    h_tp = [
        Line2D([], [], marker="o", color="0.4", markeredgecolor="black", markeredgewidth=0.5, linestyle="", markersize=8,
               label="Filled: " + TP_LABEL["w48"]),
        Line2D([], [], marker="o", color="0.4", markerfacecolor="none", markeredgewidth=1.6, linestyle="", markersize=8,
               label="Hollow: " + TP_LABEL["later"]),
        Line2D([], [], marker="o", color="0.4", markerfacecoloralt="white", fillstyle="left", markeredgecolor="black",
               markersize=10, linestyle="", label="Half-filled: " + TP_LABEL["la"]),
        Line2D([], [], marker="o", color="0.4", markerfacecolor="none", markeredgewidth=1.6, markersize=11, linestyle="",
               label="Large hollow + centre dot: " + TP_LABEL["ns"]),
    ]
    ax.legend(handles=h_tp, loc="upper left", bbox_to_anchor=(1.01, 0.40), fontsize=8,
              title="Resistance timepoint (column W)", title_fontsize=8.5)
    fig.text(0.01, 0.005,
             "AI-assisted; not scientifically validated. Source: Phase_3_studies_master_list_AB_120426.xlsx (first sheet). Values as stated in the "
             "workbook; trials with 'Not reported'/'Not calculable' are not plotted (listed in the data workbook).\n"
             "One point per trial (coformulated product row; component-only rows of the same arm not plotted separately; different arms plotted "
             "separately and labelled with the product). CAB+RPV trials use the cabotegravir (CAB) row = resistance to cabotegravir "
             "(CARES CAB row 'Not reported', so not plotted). Timepoints and resistance definitions differ between trials.",
             fontsize=7)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    if labelled:
        label_all(fig, ax, plotted, ykey="y", up_only=lambda d: d["y"] == 0)
    os.makedirs(FIG, exist_ok=True)
    png = os.path.join(FIG, out + ("" if labelled else "_unlabelled") + ".png")
    fig.savefig(png, dpi=150)
    plt.close(fig)
    print(png)
    return plotted


def main(path):
    ws = load_workbook(path, read_only=True).worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    c = {h: i for i, h in enumerate(rows[0]) if h}
    wb = Workbook()
    wb.remove(wb.active)
    for letter, col, out, title, ylabel in PANELS:
        trials = build(rows, c, col)
        for labelled in (True, False):
            plotted = plot(trials, title, ylabel, out, labelled)
        print(f"column {letter}: trials {len(trials)}; plotted {len(plotted)} "
              f"(zero {sum(d['y'] == 0 for d in plotted)}, max {max(d['y'] for d in plotted)}%)")
        sh = wb.create_sheet(f"Column {letter}")
        cols = ["Master row", "Publication year (J)", "Drug class (B)", "Product (C)", "Trial", "NCT ID",
                "Treatment population", f"Resistance % (column {letter})", "n/N", "Column value as stated",
                "Resistance timepoint (W)", "Timepoint category", "Other rows for same trial (not plotted)"]
        sh.append(cols)
        for cell in sh[1]:
            cell.font = Font(bold=True)
        for d in sorted(trials, key=lambda d: (d["year"], d["cls"], str(d["trial"]))):
            sh.append([d["row"], d["year"], d["cls"], d["product"], d["trial"], d["nct"], d["pop"], d["y"], d["nN"],
                       d["raw"], d["w"], TP_LABEL.get(d["tp"], "Not plotted"), d["also_rows"]])
        for cl, wd in zip("ABCDEFGHIJKLM", (10, 10, 24, 16, 40, 14, 18, 12, 10, 18, 50, 30, 18)):
            sh.column_dimensions[cl].width = wd
    rm = wb.create_sheet("Read Me")
    for line in (__doc__ or "").strip().splitlines():
        rm.append([line])
    rm.column_dimensions["A"].width = 120
    xlsx = os.path.join(FIG, "fig2bc_resistance_1995_data.xlsx")
    wb.save(xlsx)
    print(xlsx)


if __name__ == "__main__":
    main(sys.argv[1])
