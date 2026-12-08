# HIV-1 Phase 3 trial review: how `HIV_Phase3_Trial_Review.xlsx` was built

This folder contains the inputs, scripts and extracted results behind
`HIV_Phase3_Trial_Review.xlsx` in the repository root. The workbook was compiled with AI
assistance (GitHub Copilot agents). **It is not scientific validation.** A qualified reviewer
must check every value against its primary source before use.

## 1. Request

Identify Phase 3 trials for the HIV drugs in column C of the NIH antiretroviral table. Build a
table with the same columns plus the treatment-emergent resistance % for the treatment drug.
The focus is Week 48 efficacy by FDA Snapshot, treatment-emergent resistance, publication year
and reference manuscript. No extrapolation.

## 2. Input

- `NIH_ARV_Phase3_Master_Week48_Scatter_X_Offset.xlsx` (repo root), **first tab only**
  ("Phase 3 Master"): 63 rows, 41 products in column C. The other tabs were not used.
- `read_master.py` turns that tab into `master_rows.json` (original rows with row numbers) and
  `products.json` (the 41 products with their PubMed search terms).

## 3. Scope decisions (confirmed by the user before research started)

| Topic | Decision |
|---|---|
| Products | All 41 in column C. Empty cells get "Not applicable" or "Not reported". |
| Trials | Every Phase 3/3b adult HIV-1 treatment trial, registrational and post-approval. Pediatric-only, PrEP, HBV, PK/bioequivalence and Phase 2 trials are excluded. |
| Inclusion | The product must be the investigational intervention in at least one arm. A drug that is only background therapy in every arm does not count. |
| Population | New column: Treatment-naive / Switch / Treatment-experienced. |
| Week 48 | FDA Snapshot HIV-1 RNA <50 copies/mL. If unavailable, the endpoint the trial used, labelled with its definition. |
| Resistance | % emergent resistance to the product using two denominators (randomized/treated; resistance-tested) plus raw counts. A % is calculated only when the source states the counts. |
| Sources | Peer-reviewed paper > FDA label/review > CROI/IAS abstract > ClinicalTrials.gov posted results. Each value names its source. |
| Existing rows | Every value re-checked against primary sources; every change logged. |
| BIC, ISL, TAF | No standalone HIV product, so these rows keep their placeholder. Their trials appear under the coformulated product rows. |
| DOR/ISL 017–020 | These used islatravir 0.75 mg, which is not the approved dose (approved Idvynso is DOR 100 mg/ISL 0.25 mg). They are included and labelled "[unapproved ISL 0.75 mg dose]". |

`PROTOCOL.md` holds the full extraction rules every agent followed.

## 4. Sources and tools

Only public sources were used, through `lit.py` (Python standard library only):

| Command | Source |
|---|---|
| `abstract`, `search` | PubMed E-utilities |
| `fulltext` | Europe PMC open-access full text |
| `ctgov`, `ctresults`, `ctsearch` | ClinicalTrials.gov API v2 (registry records and posted results) |
| `label` | DailyMed current US labels (sec. 14 Clinical Studies, 12.4 Microbiology, "Initial U.S. Approval") |

Some agents also read FDA documents and CROI/IAS abstract pages directly. HTTP responses are
cached in `cache/`, which is git-ignored. `openpyxl` was used only to write the Excel file, in
a local virtual environment approved by the user. No other packages were installed.

## 5. Process

1. **Candidate search (session 2).** PubMed was searched for each product, restricted to HIV
   and Phase III publication type or "phase 3/III" in title/abstract. Pediatric, PrEP and
   HBV titles were excluded. This returned 836 unique records. Removing reviews, news,
   comments and Phase II-only records left 627. 480 of those looked like primary reports and
   147 like secondary analyses.
2. **Grouping.** The 41 products were split into 7 groups (`groups.json`). Each group was given
   to a separate research agent.
3. **Per-group extraction.** For each product, each agent did the following, following
   `PROTOCOL.md`:
   - screened the candidates, and searched ClinicalTrials.gov (`ctsearch`) and PubMed again
     (trial acronyms, "phase 3b", older trials without phase tags);
   - applied the inclusion rule;
   - extracted values from the primary publication, FDA label and ClinicalTrials.gov;
   - re-checked every existing master row;
   - logged every changed value with its source;
   - recorded excluded trials with a reason;
   - flagged anything a human must check.

   Results are one JSON file per group.
4. **Two research runs.** The work was done twice because agent sessions were interrupted:
   - **Base run:** `out/g1_DTG.json` … `out/g7_ENTRY.json`, covering all 41 products and used
     as the base.
   - **Session 2:** `session2/g2.json` (BIC/LEN, LEN, FTR, IBA), `session2/g5.json` (DOR/ISL,
     DOR, EFV products) and `session2/g6.json` (DRV/c/TAF/FTC, DRV, ATV, RTV, ETR, MVC). The
     other session-2 groups were interrupted and are not used.
5. **Merge (`merge_supplement.py` → `out/g8_supplement.json`).** At the user's direction, the
   base run is the base. Trials were matched on product plus NCT ID, trial name/acronym or
   PMID. The supplement adds:
   - **11 trials** that session 2 found and the base run neither included nor excluded:
     - DOR: Opti-DOR, DORA
     - EFV: Study 020, ACTG 388
     - EFV/TDF/FTC: SWEET, ANRS 129 BKVIR
     - ATV: SWAN, Honda 2011, OREY
     - ETR: Etraswitch, Ruane 2010 pilot
   - **DOR/ISL 017, 018, 019, 020**, which the base run excluded. They are included per the
     user decision and removed from the excluded list.

   For the other **9 disagreements** where the base run excluded a trial session 2 included,
   the base decision is kept. All 13 disagreements, including the 4 overrides, are on the
   **Reconciliation** sheet. Every added row says where it came from in its Notes and Flags.
6. **Build (`build_final.py`).** The script reads `out/g*.json` and writes the workbook:
   - Columns A–R keep the original layout. The new columns have blue headers.
   - Resistance % = n emergent / N, calculated only from integers stated in the source.
   - Original rows not matched to an in-scope trial are listed on "Sources & Changes".
7. **Checks run:**
   - All JSON files parse.
   - All 169 rows of the base-run workbook appear unchanged in the merged workbook.
   - `python scripts/validate.py` passes (3 tests). These tests cover the repository's
     workshop code only, not this workbook.

## 6. Output: `HIV_Phase3_Trial_Review.xlsx`

| Sheet | Contents |
|---|---|
| Read Me | Method summary and limitations |
| Phase 3 Master | 184 rows (one per product × trial): 126 new trial rows, 53 original rows with corrected values, 5 placeholder rows. Columns A–R as original, plus 12 new columns (population, two resistance %, raw counts, resistance timepoint, end-of-trial resistance, efficacy/resistance sources, PMID, design/arms, row status, flags). |
| Sources & Changes | Each value changed in an original row (previous → new, reason, source), dropped original rows, and per-row sources |
| Excluded Trials | 203 screened trials and the reason each was excluded |
| Product Notes | Per-product notes: approval-year source, coverage and placeholder confirmations |
| Reconciliation | 13 trials where the two research runs disagreed, and which decision was kept |

Five original rows were not carried forward:
- Rows 28–30 (ABC/3TC, TAF/FTC, TDF/FTC placeholders) were replaced by the in-scope trials
  found for those products.
- Rows 50–51 (DRV POWER-1/POWER-2) are Phase 2b trials and are now on Excluded Trials.

## 7. Reproduce

```bash
cd hiv_review
python3 read_master.py          # stdlib only; regenerates master_rows.json / products.json
python3 merge_supplement.py     # stdlib only; regenerates out/g8_supplement.json
python3 build_final.py          # requires openpyxl; writes ../HIV_Phase3_Trial_Review.xlsx
```

The research step (agents using `lit.py`) cannot be replayed automatically. Its results are the
committed `out/*.json` and `session2/*.json` files.

## 8. Limitations and what still needs human review

- **Full text access:** many papers are paywalled. Values often come from abstracts,
  open-access full text, FDA labels or ClinicalTrials.gov results instead of the full paper.
  The source is named in each row.
- **Pooled data:** some trials report only pooled efficacy or resistance (for example
  DUET-1/2, MOTIVATE, and EVG/c/TAF/FTC Studies 104/111). These are marked as pooled.
- **Conflicting sources:** some sources disagree. For example, Idvynso label vs publications
  on 051/052 resistance, the ARTISTRY-1 paper vs label, and CAPELLA Week 156 counts. These are
  flagged, not resolved.
- **Not FDA Snapshot:** older trials (pre-2008) and several investigator-led trials have no
  Snapshot result. The endpoint they used is shown and labelled.
- **Inclusion calls to confirm:** these are listed in the Flags column and on the
  Reconciliation sheet. Examples:
  - trial phase not stated;
  - small pilot trials;
  - expanded access (TMB-311);
  - HIV/HBV coinfection (ALLIANCE);
  - lenacapavir counted via coformulation trials;
  - DOR/ISL 019, which enrolled adolescents ≥12 years.
- **Agent extraction:** values were extracted by AI agents and spot-checked only through the
  automated checks above. No human has verified them against the sources.

## Figures (`make_figures.py`)

Run after `build_final.py`, using a Python environment with openpyxl and matplotlib:
`python hiv_review/make_figures.py`. This writes the PNGs to `hiv_review/figures/` and adds two sheets to the workbook, **Plot Data** and **Figures**.

- **fig1_efficacy_over_time.png**: product-arm Week 48 FDA Snapshot HIV-1 RNA <50 copies/mL (%) by publication year.
- **fig2_resistance_over_time.png**: treatment-emergent resistance to the product, as a % of randomized/treated participants, by publication year.
  - Hollow markers are resistance results that were not reported at Week 48–52.
- **fig3_efficacy_vs_resistance.png**, two panels:
  - (a) efficacy by year, with marker size showing resistance %;
  - (b) efficacy vs resistance.

Symbol colour and shape show the drug class (column B).

**fig4_efficacy_vs_resistance_BFTAF.png** is panel iii-b (efficacy vs resistance) with the B/F/TAF (BIC/TAF/FTC) trials GS-US-380-1489, -1490, -1844, -1878, -4030, -4449 and -4458 (ALLIANCE) drawn as filled maroon INSTI + NRTI symbols. Two of them need special handling:
- **Study 4030** states 0 participants with emergent resistance but gives no per-arm denominator, so it is plotted at 0% and marked *.
- **ALLIANCE** has a Week 48 Snapshot value, but the workbook row has no emergent-resistance count. It is shown in a separate "Resistance not reported" strip below the axis and marked †; no resistance value is assigned.

Each figure also has a `*_trendline.png` version with an unweighted ordinary least-squares line of best fit (one point per trial). The line is drawn only across the observed data range. The slope, R² and n are shown in the panel title. These lines are descriptive, not statistical tests. Fits through the 2026 build: efficacy +0.55 %-points/year (R² 0.14, n 64); resistance −0.09 %-points/year (R² 0.02, n 62); resistance vs efficacy −0.02 per efficacy %-point (R² 0.03, n 41). Both versions are embedded in the workbook's Figures sheet.

Rules: values are plotted only as stated in the workbook; nothing is extrapolated.
- "Not reported", "Not applicable", pooled and non-Snapshot efficacy values are not plotted.
- Resistance % is plotted only when the source states the counts.
- A trial listed under several products is plotted once, using the coformulated row.
- The x axis is the peer-reviewed publication year, not the year the trial was conducted.

Treatment population (naive, switch, experienced) strongly affects both metrics, so compare classes with caution. These figures are AI-assisted and have not been scientifically validated.

## Network plots (`network/`)

Figure-2-style network plots, modelled on Figure 2 of the RSV mAb review, built from the 'Phase 3 Master' sheet of the final master workbook (`HIV_Phase3_Trial_Review_from_GitHub_AB_110526.xlsx`). Run `python hiv_review/network/build_network.py <path-to-workbook>` with openpyxl and matplotlib installed.

- **network_1_regimen.png**: one node per full regimen (96 nodes, 122 edges).
- **network_2_anchor.png**: one node per anchor (third) agent, or per regimen for 2-drug and NRTI-sparing regimens (36 nodes, 67 edges).
- **network_3_class.png**: one node per regimen class (14 nodes, 30 edges).
- **HIV_Phase3_network_data.xlsx**: Read Me, Arms, plus the nodes and edges for each level.

Node area is proportional to total participants across included arms. Edge width and edge label give the number of trials that directly compare the two nodes; a multi-arm trial adds one edge per pair of arms. Arms in the same node (within-node comparisons) are not drawn, but each plot's caption lists them. "Continued baseline ART" is placed at the centre.

Rules:
- Only randomized trials with at least 2 arms are included (122 trials).
- Excluded:
  - single-arm studies;
  - VOLITION (participants chose their arm, so not randomized);
  - the WAVES open-label extension;
  - placeholder product rows.
- Arm N is taken as stated in the workbook. Where the per-arm N is not stated, the arm counts as 0 and the node label is marked `*`. A few arm Ns are derived as a stated total minus a stated arm N (TITAN, ARTEMIS, DUET-2).

These need human review:
- how regimens are mapped to anchors and classes;
- including strategy and non-registrational trials;
- the analysis populations used for Ns (DolPHIN-2, MANET at Week 24, SOLAR mITT-E).

## Pipeline schematic (`make_schematic.py`)

`figures/schematic_pipeline.png` is a one-page flowchart of the whole pipeline. It covers:
- building the master workbook, including the 7 research sub-agents, one per ARV-class group;
- the efficacy and resistance figures (`make_figures.py`);
- network Figure 1 (`network/build_network.py`).

Regenerate it with `python hiv_review/make_schematic.py` (requires matplotlib).

## Efficacy over time from 1995 (`make_efficacy_1995.py`)

`python hiv_review/make_efficacy_1995.py <Phase_3_studies_master_list_AB_120426.xlsx>`

- Input: the user's updated master list (first sheet; column B drug classes revised by the user, column J publication year). The workbook itself is not committed.
- Output: `figures/fig1b_efficacy_over_time_1995.png` (every trial labelled, leader lines where needed), `figures/fig1b_efficacy_over_time_1995_unlabelled.png` (same plot without trial labels), `figures/fig1b_efficacy_over_time_1995_unlabelled_trend.png` (unlabelled, with both lines of best fit), `figures/fig1b_efficacy_over_time_1995_unlabelled_trend_all.png` (unlabelled, all-points line only) and `figures/fig1b_efficacy_over_time_1995_data.xlsx` (all trial records, plotted or not, with how each value was taken).
- X axis: column J, 1995-2026. Colour and marker: column B drug class.
- Symbol fill shows the endpoint:
  - Filled: Week 48 FDA Snapshot <50 c/mL (column L).
  - Hollow: other stated Week 48 <50 c/mL analysis (TLOVR, NC=F, confirmed, CT.gov). Includes 2 at <40 c/mL.
  - Large hollow with a centre dot: Week 48 <400 c/mL, used only when no <50 value is stated.
  - Hatched: Week 24-only trials (STRIIVING, SPIRIT, SWITCHMRK-1/2, Study 907 <50 c/mL; Study 020 <400 c/mL).
  - Half-filled: long-acting CAB+RPV later timepoints (SOLAR Month 11/12, VOLITION Month 11, CARES Week 96 placed at its 2026 paper year).
- One point per trial; the coformulated product row is used. Trials with no stated Week 24/48 proportion are listed as "Not plotted", with the reason, in the data workbook.
- Trend version:
  - Unweighted OLS of efficacy on publication year, one point per trial.
  - Solid black line: all points, with a shaded 95% CI of the line. Dashed blue line (`_trend.png` only): Week 48 FDA Snapshot points only.
  - Box shows slope (%/year, 95% CI), R², a permutation p-value (10,000 seeded shuffles) and Spearman ρ.
  - Computed with numpy only. Descriptive; not a meta-analysis.
- Human review:
  - Endpoints differ in algorithm and timepoint, so they are not directly comparable.
  - The SWITCHMRK percentages were calculated from the stated n/N.
  - QD-vs-BID trials plot the once-daily arm; the MVC trials plot the BID arm.

## Resistance over time from 1995 (`make_resistance_1995.py`)

`python hiv_review/make_resistance_1995.py <Phase_3_studies_master_list_AB_120426.xlsx>`

- Input: the same updated master list as the 1995 efficacy graph (first sheet). X axis: column J; colour and marker: column B.
- Outputs, each as a labelled `.png` plus an `_unlabelled.png`:
  - `figures/fig2b_resistance_pct_treated_1995.png`: column T, treatment-emergent resistance to the product as a % of randomized/treated participants.
  - `figures/fig2c_resistance_pct_tested_1995.png`: column U, the same as a % of resistance-tested participants (those with virologic failure who were tested).
  - `figures/fig2bc_resistance_1995_data.xlsx`: one sheet per column listing every trial, plotted or not, with n/N and timepoint.
- Values are the leading `X% (n/N)` as stated. "Not reported" and "Not calculable" values are not plotted.
- Symbol fill shows the resistance timepoint (column W): filled = Week 48; hollow = later (Week 52-213 or through study); half-filled = long-acting CAB+RPV Month 11/12; large hollow with a centre dot = not stated.
- One point per trial, using the coformulated product row. Component-only rows of the same arm (e.g. TDF from EFV/TDF/FTC) are not plotted separately. Different arms (ACTG A5257 ATV/r and DRV/r) are plotted separately.
- CAB+RPV trials use the cabotegravir (CAB) row, i.e. resistance to cabotegravir (user decision):
  - ATLAS: T 0.3% (1/308), U 33.3% (1/3).
  - ATLAS-2M: T 1.1% (6/522).
  - CARES: not plotted, because its CAB row is "Not reported".
  - The CAB/RPV row values are kept in the data workbook for reference.
- Labels for 0% points are placed above the point, with leader lines.
- Human review:
  - Column U denominators are often very small (e.g. 2/2 = 100%).
  - Timepoints and resistance definitions differ between trials.
  - Study 934 uses the coformulated EFV/TDF/FTC Week 144 value rather than the TDF-only Week 48 row.

## Efficacy vs resistance from 1995 (`make_eff_vs_res_1995.py`)

`python hiv_review/make_eff_vs_res_1995.py <Phase_3_studies_master_list_AB_120426.xlsx>`

- X axis: efficacy %, exactly the fig1b values. This is the column L Week 48 Snapshot or, where that is absent, another Week 48 <50, Week 48 <400, Week 24 or long-acting Month 11/12 value. Symbol fill follows the fig1b endpoint legend.
- Y axis: resistance %, exactly the fig2b/fig2c values (column T or U), including the CAB-row rule for CAB+RPV trials. Colour and marker show column B.
- Outputs, each as a labelled `.png` (labels show trial and publication year) plus an `_unlabelled.png`:
  - `figures/fig3b_eff_vs_res_pct_treated_1995.png`: column T. 50 trials; Spearman ρ −0.44, permutation p 0.0016.
  - `figures/fig3c_eff_vs_res_pct_tested_1995.png`: column U. 28 trials; ρ −0.15, p 0.45.
  - `figures/fig3bc_eff_vs_res_1995_data.xlsx`: one sheet per column with the paired values and both master rows. It also lists trials that have only one of the two values.
- Pairing is by trial (NCT ID, else trial name). The same master row is preferred; otherwise the trial's main efficacy row is used (e.g. a CAB resistance row is paired with the CAB/RPV efficacy row). The CARES Week 96 extra efficacy point is not used.
- ACTG A5257 (both arms), NEAT001 and ASPIRE have resistance values but no fig1b efficacy value, so they are not plotted.
- Human review:
  - Efficacy and resistance timepoints often differ within a trial (e.g. Study 934 efficacy Week 48, resistance Week 144).
  - Column U denominators are small.
  - Spearman ρ is descriptive only.

## Efficacy waterfall from 1995 (`make_waterfall_1995.py`)

`python hiv_review/make_waterfall_1995.py <Phase_3_studies_master_list_AB_120426.xlsx>`

- Output: `figures/fig5_efficacy_waterfall_1995.png`.
- Values: the 109 fig1b efficacy points (column L Week 48 FDA Snapshot or, where absent, the fig1b alternative endpoint), one horizontal bar per trial.
- Rows: labelled with the column G trial name and the column J year, ordered by year with the earliest at the top (ties by trial name). The CARES Week 96 bar sits at its 2026 paper year, as in fig1b.
- Colour: column B drug class.
- Pattern shows the endpoint:
  - solid: Snapshot;
  - outline: other Week 48 <50 c/mL;
  - dotted: Week 48 <400 c/mL;
  - diagonal: Week 24 only;
  - pale: long-acting CAB+RPV later timepoint.
- X axis: starts at 15%, the lowest value (19%, Study 907 at Week 24) rounded down to the nearest 5%.
- Human review: endpoints, timepoints and populations differ between trials, so bars are not directly comparable.

## Manuscript draft (`MANUSCRIPT_METHODS_RESULTS.md`)

`MANUSCRIPT_METHODS_RESULTS.md` is a journal-style Methods and Results draft, with figure legends and a list of items to resolve before submission. It is based on `METHODS_RESULTS_1995.md` and covers figures 1b, 2b/2c, 3b/3c and the fig5 waterfall.
