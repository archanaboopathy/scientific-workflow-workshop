# Methods and results: efficacy, resistance and efficacy vs resistance (1995 onward)

AI-assisted draft. **Not scientifically validated.** Every value comes from the user's master list as
stated. A qualified reviewer must check the figures, the values behind them and this text before any use.

Figures covered (all in `hiv_review/figures/`):

| # | Graph | Figure file(s) | Data file |
|---|---|---|---|
| 1 | Efficacy vs time | `fig1b_efficacy_over_time_1995_unlabelled_trend_all.png` | `fig1b_efficacy_over_time_1995_data.xlsx` |
| 2a | Resistance vs time, column T | `fig2b_resistance_pct_treated_1995.png` (+ `_unlabelled`) | `fig2bc_resistance_1995_data.xlsx` |
| 2b | Resistance vs time, column U | `fig2c_resistance_pct_tested_1995.png` (+ `_unlabelled`) | `fig2bc_resistance_1995_data.xlsx` |
| 3a | Efficacy vs resistance, column T | `fig3b_eff_vs_res_pct_treated_1995.png` (+ `_unlabelled`) | `fig3bc_eff_vs_res_1995_data.xlsx` |
| 3b | Efficacy vs resistance, column U | `fig3c_eff_vs_res_pct_tested_1995.png` (+ `_unlabelled`) | `fig3bc_eff_vs_res_1995_data.xlsx` |

## Methods

### Data source

- The source is `Phase_3_studies_master_list_AB_120426.xlsx`, first sheet ("Phase 3 Master AB 120426",
  153 data rows). It is the user's updated version of the reviewed master workbook (see `README.md`).
  The workbook is not committed.
- Columns used:
  - B: drug class, as revised by the user.
  - C: product.
  - G: trial name.
  - H: ClinicalTrials.gov ID.
  - J: peer-reviewed publication year.
  - L: Week 48 FDA Snapshot HIV-1 RNA <50 copies/mL.
  - S: treatment population.
  - T: treatment-emergent (TE) resistance to the product as a % of randomized/treated participants.
  - U: TE resistance as a % of resistance-tested participants.
  - W: resistance timepoint.
- Rows with no publication year (column J) are excluded.
- No value was imputed, extrapolated or converted between timepoints. There is one calculation:
  SWITCHMRK-1/2 state Week 24 counts (n/N) but not a percentage, so their percentages were calculated
  from those counts.
- Scripts: `make_efficacy_1995.py` (graph 1), `make_resistance_1995.py` (graph 2) and
  `make_eff_vs_res_1995.py` (graph 3). Each takes the workbook path as its argument and needs Python
  with matplotlib, numpy and openpyxl.

### Unit of analysis: one point per trial

- Rows were grouped into trials by NCT ID (column H). Where there was no NCT ID, the short trial name
  was used.
- Within a trial, the coformulated product row was used in preference to component-only rows of the
  same arm (for example, EFV/TDF/FTC rather than TDF in Study 934).
- Rows of the same trial with a different product or arm were plotted separately when their values
  differed. Examples:
  - ACTG A5257: the ATV/r arm and the DRV/r arm.
  - WAVES: the main study and its open-label extension.
- Trials comparing once-daily (QD) and twice-daily (BID) dosing plot the QD arm. The maraviroc
  trials (MERIT, MOTIVATE-1/2) plot the BID arm.
- Points are unweighted: trial size is not taken into account.

### Graph 1: efficacy vs time

- Y axis: HIV-1 RNA suppression (%) in the product arm, in this order of preference:
  1. **Week 48 FDA Snapshot <50 c/mL** (column L, the leading %): filled symbol.
  2. Where column L has no Snapshot value, another Week 48 <50 c/mL proportion stated in column L
     (TLOVR, ITT non-completer = failure, confirmed response, or ClinicalTrials.gov): hollow symbol.
     These values were hand-read from the column L text and are listed in `ALT` in
     `make_efficacy_1995.py`. Two of them (PROGRESS, ONCEMRK) use a <40 c/mL threshold.
  3. Where no <50 c/mL value is stated, Week 48 <400 (or ≤400) c/mL: large hollow symbol with a
     centre dot.
  4. Trials with only a Week 24 value: hatched symbol. These are STRIIVING, SPIRIT, SWITCHMRK-1/2 and
     Study 907 at <50 c/mL, and Study 020 at <400 c/mL.
  5. Long-acting cabotegravir + rilpivirine (CAB+RPV) later timepoints: half-filled symbol. These are
     SOLAR Month 11/12, VOLITION Month 11, and a second CARES point for Week 96, plotted at its 2026
     paper year.
- Trials with no stated Week 24/48 <50 or <400 c/mL proportion are not plotted. Reasons include
  Week 96-only results, CD4 or clinical endpoints, composite endpoints, pooled-only results and an
  unstated threshold. Each one is listed in the data workbook.
- X axis: publication year (column J), 1995–2026. Points published in the same year are spread
  evenly across ±0.38 year so they don't overlap.
- Colour and marker shape show the drug class (column B).
- Line of best fit (solid black line):
  - Unweighted ordinary least-squares (OLS) regression of efficacy on the plotted x position, using
    all plotted points and drawn only across the observed range.
  - The x position is the publication year plus the within-year spread described above.
  - The shaded band is the 95% confidence interval (CI) of the fitted mean, using a Student-t
    critical value with n−2 degrees of freedom.
  - The figure reports the slope (95% CI), R² and Spearman ρ (average ranks for ties).
  - Two-sided permutation p-values come from 10,000 shuffles of the efficacy values with a fixed
    seed (seed 1), calculated as p = (count + 1)/(10,001).
  - Calculations used numpy only.
- This report uses the version of graph 1 with only the all-points line. The other version
  (`_trend.png`) also has a dashed line fitted to Snapshot points only.

### Graph 2: resistance vs time (columns T and U)

- Y axis: the leading percentage of the column T or column U value, which has the form "X% (n/N)".
  Cells with "Not reported" or "Not calculable" are not plotted.
  - **Column T (graph 2a):** the denominator is all randomized/treated participants in the product
    arm.
  - **Column U (graph 2b):** the denominator is the participants with virologic failure who had
    resistance testing.
- Symbol fill shows the resistance timepoint, taken from the first timepoint stated in column W:
  - filled: Week 48 or earlier;
  - hollow: later than Week 48 (Week 52–213 or "through study");
  - half-filled: long-acting CAB+RPV Month 11/12;
  - large hollow with a centre dot: timepoint not stated.
- X axis, colour/marker, within-year spread and one point per trial are the same as graph 1.
- Exception for CAB+RPV trials (user decision):
  - The cabotegravir (CAB) row is used, so the point shows resistance to cabotegravir rather than to
    either component.
  - CARES is not plotted because its CAB row is "Not reported".
- Points at 0% are labelled above the point, with leader lines where needed.
- No line of best fit or test statistic is shown on graph 2.

### Graph 3: efficacy vs resistance (columns T and U)

- X axis: efficacy % exactly as plotted in graph 1, without the within-year spread. Symbol fill
  follows the graph 1 endpoint legend.
- Y axis: resistance % exactly as plotted in graph 2a (column T, graph 3a) or graph 2b (column U,
  graph 3b), including the CAB-row rule.
- Pairing:
  - Each resistance point was paired with the efficacy record from the same master row where there
    was one (45/50 pairs for column T; 25/28 for column U).
  - Otherwise it was paired with the trial's main efficacy record, matched by NCT ID or trial name.
    For example, a CAB resistance row is paired with the CAB/RPV efficacy row.
  - The extra CARES Week 96 efficacy point is not used.
- Trials with only one of the two values are not plotted. They are listed in the data workbook.
- Association: Spearman ρ with a permutation p-value (10,000 shuffles, seed 1). No regression line
  is drawn.
- Labels show the trial and its publication year.

## Results

All statistics below are descriptive. Endpoint definitions, timepoints and populations differ
between trials, and trials are unweighted. Medians and counts by period and population were computed
from the data workbooks. All other statistics are those shown on the figures.

### Graph 1: efficacy vs time

- **Trials plotted:** 109 points from 135 trial records, published 1999–2026. 26 records had no
  plottable value.
- **Endpoints:**

  | Endpoint | Points |
  |---|---|
  | Week 48 FDA Snapshot <50 c/mL | 60 |
  | Other Week 48 <50 c/mL | 36 |
  | Week 48 <400 c/mL | 4 |
  | Week 24 only | 6 |
  | Long-acting later timepoint | 3 |

  The first Snapshot value appears in 2011. Every point published before 2011 uses another endpoint.
- **Trend:** reported efficacy rose with publication year.
  - Slope: **+1.38 percentage points per year** (95% CI 1.09 to 1.67).
  - R² **0.46**; permutation p < 0.0001.
  - Spearman ρ **0.69** (p < 0.0001).
  - The fitted line runs from about 62% in 1999 to about 100% in 2026. Near 2026 the line is at or
    above most observed values, so the linear fit overstates recent efficacy. This is consistent
    with a ceiling effect.
- **Median efficacy by publication period:**

  | Period | Points | Median efficacy |
  |---|---|---|
  | 1999–2009 | 23 | 70.0% |
  | 2010–2017 | 42 | 88.0% |
  | 2018–2026 | 44 | 92.8% |

  For Snapshot points only, the median was 89.4% in 2010–2017 (n = 23) and 93.0% in 2018–2026
  (n = 37).
- **Low values** came mainly from treatment-experienced trials and earlier regimens:
  - Study 907, TDF intensification: 19% at Week 24.
  - MOTIVATE-1 and -2 (maraviroc): 47% and 45%.
  - CNA3005: 51% at <400 c/mL.
  - EPV20001, BENCHMRK-2 and Study 145: 59–60%.
- **High values (≥95%):** all 10 were published from 2014 onward. Most are switch studies or
  long-acting CAB+RPV studies.
- **Treatment population** is closely tied to the level of efficacy:

  | Population | Points | Median efficacy |
  |---|---|---|
  | Switch | 49 | 93.2% |
  | Treatment-naive | 48 | 84.0% |
  | Treatment-experienced | 12 | 63.8% |

  The more recent periods contain more switch trials. Some of the upward trend may therefore reflect
  changes in trial population and endpoint rather than in the regimens.

### Graph 2a: resistance vs time, column T (% of randomized/treated)

- **Trials plotted:** 54 of 134 trial records, published 2004–2026. 80 records were "Not reported".
- **Timepoints:**

  | Timepoint | Points |
  |---|---|
  | Week 48 | 41 |
  | Later than Week 48 | 11 |
  | Long-acting Month 11/12 | 2 |

- **Overall:** 29 of 54 (54%) were 0%. The median was 0.0% and the maximum was **5.1%** (Study 934,
  EFV/TDF/FTC: 13/257 at Week 144).
- **By publication period:**

  | Period | Points | Median | At 0% | Range |
  |---|---|---|---|---|
  | 2004–2009 | 5 | 2.7% | 0 | 0.5–5.1% |
  | 2010–2017 | 20 | 0.0% | 12 | 0–4.3% (STaR, RPV/TDF/FTC 17/394) |
  | 2018–2026 | 29 | 0.0% | 17 | 0–2.7% (DRIVE-AHEAD, DOR/TDF/3TC 10/364 at Week 96) |

  Every value from 2018 onward other than DRIVE-AHEAD was ≤1.1%.
- **By drug class:**
  - Values above 2% came from NNRTI, NRTI and CCR5-antagonist products (Study 934, STaR, MERIT,
    EPV20001, Study 903, DRIVE-AHEAD) and from two INSTI products: NEAT001 (raltegravir, 3.7%,
    through study) and Study 102 (EVG/c/TDF/FTC, 2.3%). Study 103 (EVG/c/TDF/FTC) was 1.4%.
  - Dolutegravir and bictegravir regimens were almost all 0%. The exceptions are SAILING
    (treatment-experienced, DTG, 1.1%) and SWORD-2 (DTG/RPV, 0.4%).
  - Long-acting CAB+RPV was 0.3–1.1%: ATLAS 0.3%, SOLAR 0.4%, VOLITION 0.8%, FLAIR 1.1% and
    ATLAS-2M 1.1%.
  - Boosted PIs were 0–0.5%.
  - Doravirine/islatravir (DOR/ISL) trials were 0–0.7%.
- **By population:**
  - Switch trials: 16 of 22 at 0%, median 0.0%.
  - Treatment-naive trials: 13 of 30 at 0%, median 0.3%.

### Graph 2b: resistance vs time, column U (% of resistance-tested)

- **Trials plotted:** 31 of 134 trial records, published 2004–2025. 102 records were "Not reported"
  and 1 was "Not calculable".
- **Overall:** 12 of 31 were 0%. The median was 14.3% and the range 0–100%.
- **Small denominators:** the three 100% values each come from 1–3 tested participants:
  - SWORD-2, DTG/RPV: 1/1.
  - FLAIR, CAB: 3/3.
  - SOLAR, CAB: 2/2.

  Other high values include STaR (85%, 17/20) and Study 934 (68.4%, 13/19).
- **By publication period:**

  | Period | Points | Median | At 0% |
  |---|---|---|---|
  | 2004–2009 | 5 | 36.4% | 0 |
  | 2010–2017 | 12 | 4.2% | 5 |
  | 2018–2025 | 14 | 7.2% | 7 |

  Column U shows no clear decline over time. The values are spread widely and depend on very small
  denominators. The only consistent change is that more recent trials more often report 0% tested
  with resistance.
- **Interpretation:** column U shows how often resistance developed *among the few participants who
  had virologic failure and were tested*. A high column U value can sit alongside a very low column T
  value. For example, FLAIR is 100% in column U but 1.1% in column T.

### Graph 3a: efficacy vs resistance, column T

- **Trials plotted:** 50 trials had both values. 26 were at 0% resistance.
  - Efficacy endpoints: 38 Week 48 Snapshot, 9 other Week 48 <50 c/mL, 1 <400 c/mL and 2 long-acting
    Month 11/12.
  - Not plotted: 4 trials with a resistance value but no efficacy value (ACTG A5257 ATV/r and DRV/r
    arms, NEAT001/ANRS143, ASPIRE) and 58 with an efficacy value but no column T value.
- **Association:** **Spearman ρ −0.44** (permutation p 0.0016, n 50). Trials with higher efficacy
  tended to have lower resistance.

  | Efficacy | Trials | At 0% resistance | Median resistance | Maximum resistance |
  |---|---|---|---|---|
  | ≥85% | 37 | 23 | 0.0% | 4.3% (STaR) |
  | <85% | 13 | 3 | 1.1% | 5.1% (Study 934) |

- **Confounding:** efficacy is lower and resistance higher mainly in the older trials (2004–2010:
  EPV20001, CNA30021, Study 903, Study 934, MERIT). These also use non-Snapshot endpoints. The
  association therefore overlaps with publication year (graphs 1 and 2a) and cannot be separated
  from it here.

### Graph 3b: efficacy vs resistance, column U

- **Trials plotted:** 28 trials had both values. 10 were at 0%.
  - Not plotted: 3 trials with resistance only (ACTG A5257 ×2, NEAT001) and 80 with efficacy only.
- **Association:** **Spearman ρ −0.15** (permutation p 0.45, n 28). There was no clear association.
- **Pattern:** the three 100% points (SWORD-2, FLAIR, SOLAR) are at 90–94% efficacy. Each has 1–3
  resistance-tested participants. Small denominators like these limit any interpretation of column U.

### Summary

Across 1999–2026, reported Week 48 efficacy increased. Treatment-emergent resistance as a % of
randomized/treated participants (column T) fell to mostly 0–1% after about 2015, and column T
resistance was moderately inversely associated with efficacy. Resistance as a % of resistance-tested
participants (column U) shows neither a clear time trend nor a clear association with efficacy,
because the denominators are small.

These patterns are descriptive. They are confounded by:
- publication year;
- the mix of populations (switch trials in later years);
- differing endpoint definitions (Snapshot only from 2011);
- differing resistance timepoints and definitions.

They do not support comparisons between drug classes or causal conclusions.

## Assumptions and items for human review

- Graph 1 mixes endpoint algorithms (Snapshot, TLOVR, NC=F, confirmed response, <400, <40 c/mL) and
  timepoints (Week 24, Week 48, Month 11/12, Week 96). These are not directly comparable.
- The hand-read efficacy values (`ALT` in `make_efficacy_1995.py`) and the SWITCHMRK percentages
  calculated from n/N need checking against column L and the primary sources.
- Within a trial, the efficacy and resistance timepoints can differ. For example, Study 934 has
  efficacy at Week 48 and resistance at Week 144.
- The CAB-row rule for CAB+RPV trials, the choice of arm in QD-vs-BID and maraviroc trials, and
  one-point-per-trial deduplication are analysis choices that need scientific sign-off.
- The OLS fit in graph 1 uses the publication year plus the within-year spread, not the integer
  year. With up to ±0.38 year of spread, this may change the slope slightly compared with a fit on
  integer years.
- Column U values rest on very small denominators (1–3 participants for every 100% value).
- Regressions and correlations are unweighted and treat trials as independent. They are not a
  meta-analysis.
- **Checks done for this write-up:**
  - Every plotted value in the three committed data workbooks was compared with the uploaded
    `Phase_3_studies_master_list_AB_120426.xlsx`, matched by master row: publication year,
    drug class, column L Snapshot %, and column T/U values. There were 0 mismatches.
  - The scripts were not re-run in this environment, because matplotlib, numpy and openpyxl are not
    installed. Statistics are taken from the committed figures.
  - Period and population medians were computed from the committed data workbooks.
  - Passing these checks is not scientific validation.
