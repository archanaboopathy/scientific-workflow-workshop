"""Week 48 efficacy vs publication year (1995 onward) from the user's updated master list.

Usage: python hiv_review/make_efficacy_1995.py <Phase_3_studies_master_list_AB_120426.xlsx>
Writes hiv_review/figures/fig1b_efficacy_over_time_1995.png (all trials labelled),
hiv_review/figures/fig1b_efficacy_over_time_1995_unlabelled.png (same plot, no trial labels),
hiv_review/figures/fig1b_efficacy_over_time_1995_unlabelled_trend.png (unlabelled, OLS lines for all points and Snapshot-only),
hiv_review/figures/fig1b_efficacy_over_time_1995_unlabelled_trend_all.png (unlabelled, all-points OLS line only) and
hiv_review/figures/fig1b_efficacy_over_time_1995_data.xlsx.

Rules (values exactly as stated in the workbook; nothing extrapolated; the only arithmetic is n/N -> % for
SWITCHMRK-1/2, whose per-trial Week 24 counts are stated but per-trial % is not):
- X axis = column J (peer-reviewed publication year). Drug class = column B as updated by the user.
- Filled symbol: Week 48 FDA Snapshot HIV-1 RNA <50 copies/mL, the % at the start of column L.
- Hollow symbol: no Snapshot value, but column L states another Week 48 <50 c/mL proportion for the
  product arm (TLOVR, ITT non-completer=failure, confirmed response, ClinicalTrials.gov secondary).
  Hand-curated in ALT below; two <40 c/mL results are included and flagged.
- Large hollow symbol with centre dot: no Week 48 <50 c/mL value stated; Week 48 <400 (or <=400) c/mL plotted instead.
- Hatched symbol (diagonal lines): Week 24-only trials with a stated Week 24 HIV-1 RNA proportion (<50 c/mL;
  Study 020 only states <400 c/mL and is labelled so).
- Half-filled symbol: long-acting CAB+RPV later-timepoint Snapshot <50 c/mL (SOLAR Month 11/12, VOLITION
  Month 11, CARES Week 96 from the Week 96 paper cited in the workbook, plotted at that paper's year 2026).
- Not plotted (listed in the data workbook only): no Week 24/48 <50 or <400 proportion stated (e.g. Week 96
  only, CD4/clinical endpoints, composite endpoints, pooled-only, threshold not stated).
- One point per trial (rows sharing an NCT ID or trial name); the coformulated product row is used.
  Rows of the same trial with different stated values (different arm/phase) are each plotted.
"""
import os
import re
import sys
from collections import defaultdict

import math

import matplotlib
import numpy as np
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")

# Hand-curated product-arm values from column L text for rows without a Snapshot value.
# row: (value %, category, note). Categories: "alt50" (other Week 48 <50 c/mL), "lt400".
ALT = {
    6: (82, "alt50", "ITT-E missing=failure, Week 48; single-arm"),
    14: (94.5, "alt50", "CT.gov Week 48 Snapshot; comparator switched at Week 24"),
    24: (92, "alt50", "Week 48, algorithm not stated; single-arm switch"),
    25: (91.7, "alt50", "CT.gov Week 48, suppressed cohort; algorithm not stated"),
    26: (94.4, "alt50", "CT.gov Week 48 secondary; algorithm not named"),
    34: (100, "alt50", "CT.gov Week 48 secondary; single-arm"),
    37: (78.8, "alt50", "CT.gov cohort 1 Week 48; single-arm"),
    20: (85, "wk24", "Week 24 Snapshot <50 c/mL (primary; switch)"),
    42: (90.2, "la", "Long-acting: Month 11/12 Snapshot <50 (mITT-E)"),
    44: (91.0, "alt50", "Week 48, method not stated"),
    46: (88, "la", "Long-acting: Month 11 Snapshot <50; non-randomized participant choice"),
    64: (93.7, "wk24", "Week 24 Snapshot <50 c/mL (primary; switch)"),
    89: (19, "wk24", "Week 24 <50 c/mL, TDF arm (intensification vs placebo; <400 at Week 24 = 40%)"),
    112: (80.8, "wk24", "Week 24 <50 NC=F, RAL arm: 139/172 (% computed from stated n/N)"),
    113: (88.0, "wk24", "Week 24 <50 NC=F, RAL arm: 154/175 (% computed from stated n/N)"),
    142: (68.2, "wk24", "Week 24 <400 c/mL (primary; no <50 or Week 48 value stated)"),
    58: (80, "alt50", "TLOVR through Week 48"),
    59: (88, "alt50", "ITT missing=failure"),
    60: (87, "alt50", "TLOVR"),
    66: (93.9, "alt50", "CT.gov Week 48 <50 (primary endpoint <400, modified Snapshot)"),
    70: (81, "alt50", "ITT M=F, FDC QD arm"),
    77: (51, "lt400", "<=400 c/mL at Week 48 (abstract)"),
    78: (70, "alt50", "Confirmed <=50 through Week 48, ITT-exposed"),
    79: (66, "alt50", "Confirmed <50, ABC QD arm (QD vs BID trial)"),
    80: (78, "alt50", "Label: achieved and maintained confirmed <50 through Week 48"),
    81: (67, "alt50", "Label: achieved and maintained confirmed <50 through Week 48"),
    88: (59, "alt50", "ITT M=F, 3TC QD arm (QD vs BID trial)"),
    90: (80, "lt400", "<400 c/mL at Week 48, ITT (<50 values not stated)"),
    107: (59, "alt50", "TLOVR-type through Week 48, mITT"),
    108: (64.5, "alt50", "CT.gov Week 48 secondary; method not stated"),
    109: (59.6, "alt50", "CT.gov Week 48 secondary; method not stated"),
    110: (86.1, "alt50", "Non-completer=failure"),
    114: (90, "alt50", "Week 48; n not stated"),
    115: (83.2, "alt50", "<40 c/mL FDA-TLOVR (stricter threshold)"),
    116: (83, "alt50", "NC=F, RAL 800 mg QD arm (QD vs BID trial)"),
    121: (89, "alt50", "<40 c/mL FDA Snapshot (stricter threshold), RAL 1200 mg QD arm"),
    122: (70, "lt400", "Confirmed <400 through Week 48 (primary; <50 not verified)"),
    126: (78, "alt50", "ITT confirmed response, NC=F"),
    128: (77.1, "alt50", "Week 48"),
    130: (77, "lt400", "<400 c/mL at Week 48, per-protocol"),
    131: (84, "alt50", "Per-protocol TLOVR"),
    133: (72.1, "alt50", "ITT-TLOVR, once-daily arm (QD vs BID trial)"),
    136: (63.0, "alt50", "mITT, DRV/r monotherapy-based arm"),
    141: (65, "alt50", "Label responders through Week 48, EFV+ZDV+3TC arm"),
    148: (90.9, "alt50", "ITT missing=failure, VL <=50"),
    151: (47, "alt50", "MVC BID (approved dose) arm, abstract"),
    152: (45, "alt50", "MVC BID (approved dose) arm, abstract"),
    153: (65.3, "alt50", "MVC BID arm, primary analysis"),
}

CAT_LABEL = {
    "snap": "Week 48 FDA Snapshot <50 c/mL",
    "alt50": "Other Week 48 <50 c/mL analysis (TLOVR, NC=F, confirmed, CT.gov, Month 11/12)",
    "lt400": "Week 48 <400 c/mL (no <50 value stated)",
    "wk24": "Week 24 only (no Week 48 value stated)",
    "la": "Long-acting CAB+RPV later timepoint (Month 11/12 or Week 96)",
}
CAT_ORDER = {"snap": 0, "alt50": 1, "lt400": 2, "la": 3, "wk24": 4}
LABEL_TAG = {89: " (Study 907)", 142: " (<400)"}

# Later-timepoint points added in addition to the trial's Week 48 point:
# (master row, x year, value %, category, label suffix, note)
EXTRA = [
    (43, 2026, 97, "la", " Wk96",
     "Long-acting: Week 96 Snapshot <50, 247/255 (Nat Med 2026, PMID 41188524; column 'End-of-Trial Resistance')"),
]


# Colour families: INSTI blue/purple, NNRTI green, PI red/orange, NRTI-product grey/pink, entry brown.
CLASS_STYLE = {
    "INSTI + NRTI": ("#1f4e9c", "o"),
    "INSTI + NNRTI": ("#7b3fa0", "s"),
    "INSTI + Bgd ART": ("#4fa3e0", "D"),
    "INSTI + Boosted PI": ("#00a0a0", "v"),
    "INSTI + PI": ("#6a5acd", "<"),
    "NNRTI + NRTI": ("#2ca02c", "^"),
    "NNRTI + NRTI + Boosted PI": ("#0b5d2e", "P"),
    "NNRTI + Boosted PI": ("#9acd32", ">"),
    "Boosted PI + NRTI": ("#d62728", "s"),
    "Boosted PI + Bgd ART": ("#8b0000", "D"),
    "PI + NRTI": ("#ff7f0e", "^"),
    "PI + Bgd ART": ("#b35900", "v"),
    "NRTI": ("#7f7f7f", "o"),
    "NRTI + NRTI": ("#3a3a3a", "s"),
    "NRTI + NNRTI": ("#e377c2", "^"),
    "NRTI + NNRTI or PI": ("#a0527d", "D"),
    "NRTI + PI": ("#c49c94", "v"),
    "NRTI + Bgd ART": ("#17becf", "P"),
    "CCR5 Antagonist": ("#8c564b", "X"),
}


def snapshot(cell):
    t = str(cell or "").split(" | Endpoint used")[0].strip()
    if not t or t.lower().startswith(("not ", "pooled")) or "pooled" in t.lower()[:40]:
        return None
    m = re.match(r"^(\d+(?:\.\d+)?)%", t)
    return float(m.group(1)) if m else None


def label_all(fig, ax, pts, fontsize=6.5, ykey="eff", up_only=None):
    """Greedy label placement: each label takes the nearest free spot around its symbol (display
    coordinates), avoiding other labels, symbols and the axes edge; a thin leader line joins label
    and symbol when the label sits away from it."""
    import math
    renderer = fig.canvas.get_renderer()
    ab = ax.get_window_extent(renderer)
    xy = {id(d): ax.transData.transform((d["x"], d[ykey])) for d in pts}
    mark_r = 8
    sizes = {}
    for d in pts:
        t = ax.text(0, 0, d["label"], fontsize=fontsize)
        bb = t.get_window_extent(renderer)
        sizes[id(d)] = (bb.width + 2, bb.height + 1)
        t.remove()

    def density(d):
        px, py = xy[id(d)]
        return -sum(1 for o in pts if abs(xy[id(o)][0] - px) < 80 and abs(xy[id(o)][1] - py) < 60)

    placed = []
    angles = [0, 180, 30, 150, -30, -150, 60, 120, -60, -120, 90, -90]
    up_angles = [90, 75, 105, 60, 120, 45, 135]  # for points crowded on a floor (e.g. 0%)
    radii = [9, 20, 34, 50, 70, 95, 125, 160, 200, 250, 310, 380]

    def overlap(a, b):
        return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))

    for d in sorted(pts, key=density):
        px, py = xy[id(d)]
        w, h = sizes[id(d)]
        best = None
        for r in radii:
            for ang in (up_angles if up_only and up_only(d) else angles):
                ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                cx = px + r * ca + (w / 2) * (1 if ca > 0.3 else -1 if ca < -0.3 else 0)
                cy = py + r * sa + (h / 2) * (1 if sa > 0.3 else -1 if sa < -0.3 else 0)
                box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
                cost = sum(overlap(box, q) for q in placed)
                for o in pts:
                    ox, oy = xy[id(o)]
                    cost += overlap(box, (ox - mark_r, oy - mark_r, ox + mark_r, oy + mark_r))
                if box[0] < ab.x0 + 2 or box[2] > ab.x1 - 2 or box[1] < ab.y0 + 2 or box[3] > ab.y1 - 2:
                    cost += 1e6
                score = cost * 1000 + r
                if best is None or score < best[0]:
                    best = (score, box, cx, cy, r)
                if cost == 0:
                    break
            if best and best[0] < 1000:
                break
        _, box, cx, cy, r = best
        placed.append(box)
        tx, ty = ax.transData.inverted().transform((cx, cy))
        ax.annotate(d["label"], (d["x"], d[ykey]), xytext=(tx, ty), textcoords="data", fontsize=fontsize,
                    ha="center", va="center", zorder=5,
                    arrowprops=None if r <= 9 else dict(arrowstyle="-", color="0.25", lw=0.7, shrinkA=0, shrinkB=3.5))


def t_crit(df, q=0.975):
    """Student-t quantile by bisection on a numerically integrated pdf (scipy not installed)."""
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    def cdf(t):
        xs = np.linspace(0, t, 4001)
        return 0.5 + np.trapezoid(c * (1 + xs ** 2 / df) ** (-(df + 1) / 2), xs)
    lo, hi = 0.0, 10.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if cdf(mid) < q else (lo, mid)
    return (lo + hi) / 2


def trend_stats(x, y, n_perm=10000, seed=1):
    """Unweighted OLS of efficacy on year, 95% CI for slope/mean line, permutation p-values for slope and Spearman rho."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    n = len(x)
    slope, icpt = np.polyfit(x, y, 1)
    res = y - (icpt + slope * x)
    s_err = math.sqrt((res ** 2).sum() / (n - 2))
    sxx = ((x - x.mean()) ** 2).sum()
    tc = t_crit(n - 2)
    se_b = s_err / math.sqrt(sxx)
    r2 = 1 - (res ** 2).sum() / ((y - y.mean()) ** 2).sum()
    rank = lambda v: np.argsort(np.argsort(v, kind="stable"), kind="stable").astype(float)
    def avg_rank(v):
        r = rank(v)
        for u in np.unique(v):
            m = v == u
            r[m] = r[m].mean()
        return r
    rx, ry = avg_rank(x), avg_rank(y)
    rho = np.corrcoef(rx, ry)[0, 1]
    rng = np.random.default_rng(seed)
    xc = x - x.mean()
    b_obs = abs((xc * y).sum())
    perm_b = perm_r = 0
    for _ in range(n_perm):
        yp = rng.permutation(y)
        perm_b += abs((xc * yp).sum()) >= b_obs
        perm_r += abs(np.corrcoef(rx, avg_rank(yp))[0, 1]) >= abs(rho)
    return dict(n=n, slope=slope, icpt=icpt, lo=slope - tc * se_b, hi=slope + tc * se_b, r2=r2, rho=rho,
                p_slope=(perm_b + 1) / (n_perm + 1), p_rho=(perm_r + 1) / (n_perm + 1),
                s_err=s_err, sxx=sxx, xbar=x.mean(), tc=tc)


def draw_trend(ax, st, x0, x1, color, ls, band):
    xs = np.linspace(x0, x1, 200)
    yh = st["icpt"] + st["slope"] * xs
    ax.plot(xs, yh, color=color, ls=ls, lw=2, zorder=4)
    if band:
        half = st["tc"] * st["s_err"] * np.sqrt(1 / st["n"] + (xs - st["xbar"]) ** 2 / st["sxx"])
        ax.fill_between(xs, yh - half, yh + half, color=color, alpha=0.12, lw=0, zorder=1)


def short(name):
    return re.split(r" \(|,| \[", str(name))[0]


def trial_key(d):
    return d["nct"] if str(d["nct"]).startswith("NCT") else short(d["trial"]).upper()


def efficacy_trials(path):
    """All efficacy trial records (plotted or not) exactly as used for fig1b; EXTRA points carry extra=True."""
    ws = load_workbook(path, read_only=True).worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    hdr = rows[0]
    c = {h: i for i, h in enumerate(hdr) if h}
    J, B, L = c["Peer-Reviewed Publication Year"], c["Drug Class"], c["Week 48 FDA Snapshot: HIV-1 RNA <50 copies/mL"]
    recs = []
    for i, r in enumerate(rows[1:], 2):
        if not r[J]:
            continue
        v, cat, note = snapshot(r[L]), "snap", "Column L"
        if v is None and i in ALT:
            v, cat, note = ALT[i]
        recs.append(dict(row=i, year=int(r[J]), cls=r[B], product=r[c["NIH Abbreviation/Components"]],
                         trial=r[c["Registrational Phase 3 Trial Name"]], nct=r[c["ClinicalTrials.gov ID"]],
                         pop=r[c.get("Treatment Population", B)], eff=v, cat=cat if v is not None else "none",
                         note=note if v is not None else "No Week 24/48 <50/<400 proportion stated",
                         label=short(r[c["Registrational Phase 3 Trial Name"]]) + LABEL_TAG.get(i, "")))

    # One record per trial: prefer a plotted value, then coformulated product, then row order.
    groups = defaultdict(list)
    for d in recs:
        groups[trial_key(d)].append(d)
    trials = []
    for g in groups.values():
        g.sort(key=lambda d: (d["eff"] is None, CAT_ORDER.get(d["cat"], 9),
                              "/" not in str(d["product"]), d["row"]))
        keep = dict(g[0])
        extra = [d for d in g[1:] if d["eff"] is not None and d["eff"] != keep["eff"]]
        keep["also_rows"] = ", ".join(str(d["row"]) for d in g[1:] if d not in extra)
        trials.append(keep)
        for d in extra:  # different arm/phase of the same trial (e.g. WAVES vs WAVES open-label extension)
            trials.append(dict(d, also_rows=""))

    by_row = {d["row"]: d for d in recs}
    for row, yr, v, cat, tag, note in EXTRA:
        trials.append(dict(by_row[row], year=yr, eff=v, cat=cat, note=note, also_rows="",
                           label=by_row[row]["label"] + tag, extra=True))
    return trials


def main(path):
    trials = efficacy_trials(path)

    plotted = [d for d in trials if d["eff"] is not None]
    unplotted = [d for d in trials if d["eff"] is None]

    classes = [k for k in CLASS_STYLE if any(d["cls"] == k for d in plotted)]
    classes += sorted({d["cls"] for d in plotted} - set(CLASS_STYLE))
    pal = plt.get_cmap("tab20").colors
    sty = {k: CLASS_STYLE.get(k, (pal[n % 20], "o")) for n, k in enumerate(sorted({d["cls"] for d in trials}))}

    by_year = defaultdict(list)
    for d in plotted:
        by_year[d["year"]].append(d)
    for y, ds in by_year.items():
        ds.sort(key=lambda d: (d["cls"], d["trial"]))
        n = len(ds)
        for j, d in enumerate(ds):
            d["x"] = y + (0 if n == 1 else -0.38 + 0.76 * j / (n - 1))

    tr_all = trend_stats([d["x"] for d in plotted], [d["eff"] for d in plotted])
    snap_pts = [d for d in plotted if d["cat"] == "snap"]
    tr_snap = trend_stats([d["x"] for d in snap_pts], [d["eff"] for d in snap_pts])

    def fmt_p(p):
        return "< 0.0001" if p < 1e-4 else f"= {p:.4f}"

    for labelled, trend in ((True, None), (False, None), (False, "both"), (False, "all")):
        fig, ax = plt.subplots(figsize=(20, 14), dpi=150)
        for d in plotted:
            col, m = sty[d["cls"]]
            if d["cat"] == "snap":
                ax.scatter(d["x"], d["eff"], s=60, marker=m, facecolors=col, edgecolors="black", linewidths=0.5, zorder=3)
            elif d["cat"] == "alt50":
                ax.scatter(d["x"], d["eff"], s=60, marker=m, facecolors="none", edgecolors=col, linewidths=1.6, zorder=3)
            elif d["cat"] == "wk24":
                ax.scatter(d["x"], d["eff"], s=110, marker=m, facecolors="white", edgecolors=col, hatch="//////",
                           linewidths=1.4, zorder=3)
            elif d["cat"] == "la":
                ax.plot(d["x"], d["eff"], marker=m, markersize=10, fillstyle="left", color=col, markerfacecoloralt="white",
                        markeredgecolor="black", markeredgewidth=0.8, linestyle="", zorder=3)
            else:
                ax.scatter(d["x"], d["eff"], s=110, marker=m, facecolors="none", edgecolors=col, linewidths=2.0, zorder=3)
                ax.scatter(d["x"], d["eff"], s=18, marker=m, color=col, zorder=3)
        ax.set_xlim(1994.3, 2026.8)
        ax.set_ylim(15, 103)
        ax.set_xticks(range(1995, 2027))
        ax.tick_params(axis="x", labelrotation=60, labelsize=8)
        ax.set_xlabel("Peer-reviewed publication year (column J)")
        ax.set_ylabel("HIV-1 RNA suppression (%), product arm - Week 48 unless symbol shows otherwise")
        n_s = sum(d["cat"] == "snap" for d in plotted)
        n_a = sum(d["cat"] == "alt50" for d in plotted)
        n_4 = sum(d["cat"] == "lt400" for d in plotted)
        n_24 = sum(d["cat"] == "wk24" for d in plotted)
        n_la = sum(d["cat"] == "la" for d in plotted)
        ax.set_title(f"i) Efficacy over time, 1995-2026: {len(plotted)} points ({n_s} Week 48 FDA Snapshot, {n_a} other Week 48 <50 c/mL, "
                     f"{n_4} Week 48 <400 c/mL, {n_24} Week 24 only, {n_la} long-acting later timepoint)", fontsize=12)
        ax.grid(alpha=0.3)
        if trend:
            xs_all = [d["x"] for d in plotted]
            draw_trend(ax, tr_all, min(xs_all), max(xs_all), "black", "-", True)
            txt = (f"All {tr_all['n']} points (solid black, shaded 95% CI of the line):\n"
                   f"  +{tr_all['slope']:.2f} %/year (95% CI {tr_all['lo']:.2f} to {tr_all['hi']:.2f}), R\u00b2 = {tr_all['r2']:.2f}, "
                   f"permutation p {fmt_p(tr_all['p_slope'])}\n"
                   f"  Spearman \u03c1 = {tr_all['rho']:.2f} (p {fmt_p(tr_all['p_rho'])})\n")
            if trend == "both":
                xs_s = [d["x"] for d in snap_pts]
                draw_trend(ax, tr_snap, min(xs_s), max(xs_s), "#1f4e9c", "--", False)
                txt += (f"Week 48 FDA Snapshot only, {tr_snap['n']} points (dashed blue, {min(d['year'] for d in snap_pts)}-{max(d['year'] for d in snap_pts)}):\n"
                        f"  +{tr_snap['slope']:.2f} %/year (95% CI {tr_snap['lo']:.2f} to {tr_snap['hi']:.2f}), R\u00b2 = {tr_snap['r2']:.2f}, "
                        f"permutation p {fmt_p(tr_snap['p_slope'])}\n")
            txt += ("Unweighted OLS, one point per trial (not weighted by sample size); permutation p from 10,000 shuffles.\n"
                    "Descriptive only - mixes endpoints/timepoints and populations; not a meta-analysis.")
            ax.text(0.985, 0.03, txt, transform=ax.transAxes, fontsize=9, va="bottom", ha="right", multialignment="left",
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
            ax.scatter([], [], s=110, marker="o", facecolors="white", edgecolors="0.4", hatch="//////", linewidths=1.4,
                       label="Hatched: Week 24 only (<50 c/mL; Study 020 <400)"),
            Line2D([], [], marker="o", color="0.4", markerfacecoloralt="white", fillstyle="left", markeredgecolor="black",
                   markersize=10, linestyle="", label="Half-filled: long-acting CAB+RPV Month 11/12 or Week 96"),
        ]
        ax.legend(handles=h_cat, loc="upper left", bbox_to_anchor=(1.01, 0.34), fontsize=8, title="Endpoint", title_fontsize=8.5)
        fig.text(0.01, 0.005,
                 "AI-assisted; not scientifically validated. Source: Phase_3_studies_master_list_AB_120426.xlsx (first sheet). Values as stated in column L; "
                 "hollow/<400 values hand-read from column L 'Endpoint used' text and differ in algorithm from FDA Snapshot, so are not directly comparable.\n"
                 "One point per trial (coformulated product row preferred). Two hollow points use <40 c/mL (PROGRESS, ONCEMRK). "
                 "QD-vs-BID trials plot the new once-daily arm; MOTIVATE/MERIT plot the MVC BID arm. "
                 "Week 24 and long-acting later-timepoint values are a different timepoint from Week 48. SWITCHMRK % computed from stated n/N; "
                 "CARES Week 96 plotted at its paper year (2026).",
                 fontsize=7)
        fig.tight_layout(rect=(0, 0.04, 1, 1))
        if labelled:
            label_all(fig, ax, plotted)
        os.makedirs(FIG, exist_ok=True)
        png = os.path.join(FIG, "fig1b_efficacy_over_time_1995" + ("" if labelled else "_unlabelled")
                           + {None: "", "both": "_trend", "all": "_trend_all"}[trend] + ".png")
        fig.savefig(png, dpi=150)
        plt.close(fig)

    wb = Workbook()
    ws1 = wb.active
    ws1.title = "Plot Data"
    cols = ["Master row", "Publication year (J)", "Drug class (B)", "Product (C)", "Trial", "NCT ID",
            "Treatment population", "Efficacy (%)", "Endpoint category", "How the value was taken", "Other rows for same trial"]
    ws1.append(cols)
    for cell in ws1[1]:
        cell.font = Font(bold=True)
    for d in sorted(trials, key=lambda d: (d["year"], d["cls"], str(d["trial"]))):
        ws1.append([d["row"], d["year"], d["cls"], d["product"], d["trial"], d["nct"], d["pop"], d["eff"],
                    CAT_LABEL.get(d["cat"], "Not plotted"), d["note"], d["also_rows"]])
    for col_letter, w in zip("ABCDEFGHIJK", (10, 10, 24, 16, 40, 14, 18, 12, 44, 60, 16)):
        ws1.column_dimensions[col_letter].width = w
    ws2 = wb.create_sheet("Read Me")
    for line in (__doc__ or "").strip().splitlines():
        ws2.append([line])
    ws2.column_dimensions["A"].width = 120
    xlsx = os.path.join(FIG, "fig1b_efficacy_over_time_1995_data.xlsx")
    wb.save(xlsx)
    print(f"points {len(trials)}; plotted {len(plotted)} (snap {n_s}, alt50 {n_a}, lt400 {n_4}, wk24 {n_24}, la {n_la}); not plotted {len(unplotted)}")
    for nm, t in (("all", tr_all), ("snapshot", tr_snap)):
        print(f"trend {nm}: n={t['n']} slope={t['slope']:.3f} (95% CI {t['lo']:.3f}, {t['hi']:.3f}) r2={t['r2']:.3f} "
              f"p={t['p_slope']:.5f} rho={t['rho']:.3f} p_rho={t['p_rho']:.5f}")
    print("earliest year", min(d["year"] for d in trials), "| earliest plotted", min(d["year"] for d in plotted))
    print("classes", len(classes))
    print(png, xlsx, sep="\n")


if __name__ == "__main__":
    main(sys.argv[1])
