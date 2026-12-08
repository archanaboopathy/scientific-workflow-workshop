# Manuscript draft: Methods and Results

<!--
AI-assisted draft for author revision. NOT scientifically validated.
Sources: hiv_review/METHODS_RESULTS_1995.md, hiv_review/README.md, hiv_review/PROTOCOL.md and the committed
figure data workbooks. All numbers match those files. Square-bracketed text ([ref], [confirm], [x]) marks items
the authors must complete or verify before submission (see "Items to resolve before submission" at the end).
-->

## Methods

### Study design and data sources

We conducted a structured review of published phase 3 and phase 3b clinical trials of antiretroviral
therapy (ART) in adults with HIV-1. The review covered the antiretroviral products listed in the
National Institutes of Health (NIH) adult and adolescent antiretroviral guidelines tables [ref].

We used only publicly available sources, in this order of priority:
1. peer-reviewed publications (identified through PubMed and, where available, Europe PMC open-access
   full text);
2. US Food and Drug Administration (FDA) prescribing information (DailyMed) and FDA reviews;
3. conference abstracts (CROI, IAS);
4. results posted on ClinicalTrials.gov.

The source of each extracted value was recorded.

### Eligibility criteria

Trials were eligible if they:
- were phase 3 or phase 3b interventional trials;
- enrolled adults with HIV-1 for treatment, including trials restricted to specific adult groups
  such as people with renal impairment or HIV/hepatitis B coinfection;
- evaluated the product of interest as the investigational intervention in at least one arm;
- reported primary efficacy results.

For coformulated products, the trial had to study that exact combination, either as a fixed-dose
combination or as the same components given together. For single agents, the product had to be part
of the experimental regimen under evaluation and not only background therapy in all arms.

Both registrational and post-approval trials were included. We excluded:
- paediatric-only trials;
- pre-exposure prophylaxis trials;
- hepatitis B monotherapy trials;
- pharmacokinetic or bioequivalence trials;
- phase 2 trials.

Trials of doravirine/islatravir that used the unapproved islatravir 0.75 mg dose were included and
identified as such.

### Search and data extraction

- **Search:** for each product we searched PubMed for HIV phase 3 publications and ClinicalTrials.gov
  for phase 3 HIV studies with that intervention. We added targeted searches by trial acronym, for
  "phase 3b", and for trials published before 2005 that lack phase indexing.
- **Extraction:** screening and extraction were done with the assistance of AI agents (GitHub
  Copilot) following a prespecified written protocol. The protocol required that only explicitly
  stated values be extracted: no values were imputed, complements calculated or timepoints converted.
- **Review by the authors:** the authors then reviewed and updated the resulting database,
  including the drug-class assignments. [Confirm and describe the extent of human verification against
  primary sources, e.g. dual independent extraction or source verification of all plotted values.]

For each trial and product we extracted:
- trial name and registry identifier;
- treatment population: treatment-naive, switch (virologically suppressed) or treatment-experienced;
- drug class of the regimen;
- year of the peer-reviewed publication;
- Week 48 virologic response;
- treatment-emergent resistance to the product, with raw counts and the timepoint of the resistance
  analysis.

### Outcomes

**Efficacy** was the proportion of participants in the product arm with HIV-1 RNA <50 copies/mL at
Week 48 by the FDA Snapshot algorithm. Where no Snapshot result was reported, we used the
best-available stated proportion, in this hierarchy:
1. another Week 48 <50 copies/mL analysis: time to loss of virologic response (TLOVR), non-completer =
   failure, confirmed response, or ClinicalTrials.gov results. Two trials reported <40 copies/mL.
2. Week 48 HIV-1 RNA <400 (or ≤400) copies/mL, where no <50 copies/mL result was stated.
3. Week 24 response, for trials with no stated Week 48 result.
4. For long-acting cabotegravir plus rilpivirine (CAB+RPV) trials without a Week 48 result, the
   Month 11/12 Snapshot result.

For one long-acting trial (CARES), the Week 96 Snapshot result from a later publication was shown as
an additional point at that publication's year. For two trials (SWITCHMRK-1 and -2), per-trial
percentages were calculated from the stated numerators and denominators. Trials with none of these
results were not included in the efficacy analyses.

**Treatment-emergent resistance** to the product was expressed in two ways:
- **Randomized/treated denominator:** the number of participants with treatment-emergent resistance
  divided by all randomized or treated participants in the product arm.
- **Resistance-tested denominator:** the same number divided by the participants with virologic
  failure who had resistance testing.

Percentages were used only when the source stated both the numerator and the denominator. For
coformulated products, resistance was to any component of the product. The exception was CAB+RPV
trials, where resistance to cabotegravir was used. The timepoint of the resistance analysis was
recorded as Week 48 or earlier, later than Week 48 (Week 52 to 213, or through the study),
Month 11/12, or not stated.

### Unit of analysis

The unit of analysis was the trial.
- Records for the same trial were identified by ClinicalTrials.gov identifier or, failing that, trial
  name.
- Where a trial appeared under more than one product, the coformulated product record was used.
- Separate arms evaluating different products in the same trial were analysed separately, as were
  distinct study phases (for example, an open-label extension).
- For trials comparing once-daily with twice-daily dosing, the once-daily arm was used.
- For the maraviroc trials, the approved twice-daily arm was used.
- The x-axis year was the year of the peer-reviewed primary publication, not the year the trial was
  conducted.

### Statistical analysis

All analyses were descriptive and unweighted. Each trial contributed one point regardless of sample
size.

- **Temporal trend in efficacy:**
  - We fitted an ordinary least-squares regression of efficacy on publication year.
  - The 95% confidence interval (CI) for the slope and for the fitted mean used the t distribution
    with n − 2 degrees of freedom.
  - Points published in the same year were spread evenly by up to ±0.38 years to aid display, and
    the regression used these displayed positions.
  - We also report the Spearman rank correlation coefficient (ρ), using average ranks for ties.
- **Resistance over time:** shown graphically, with medians by publication period (1999–2009,
  2010–2017, 2018–2026).
- **Association between efficacy and resistance:** assessed with Spearman ρ. Resistance values were
  paired with the efficacy value of the same trial record or, where none, of the same trial.
- **P values:** two-sided permutation p values from 10,000 random permutations of the outcome (fixed
  seed), calculated as (k + 1)/(10,000 + 1), where k is the number of permutations at least as
  extreme as the observed statistic.
- **Summaries:** medians with interquartile ranges (IQRs) by publication period and by treatment
  population.
- **Not done:** no meta-analytic pooling, weighting or adjustment for confounding.
- **Software:** analyses used Python (version 3.12) with NumPy, Matplotlib and openpyxl [confirm the
  versions used to generate the final figures].

## Results

### Included trials

The final database contained 153 product–trial records for 33 products. These corresponded to 134
trial or trial-arm records (126 distinct trials) published between 1995 and 2026 across 19 drug-class
categories. By treatment population:

| Population | Records |
|---|---|
| Treatment-naive | 58 |
| Switch | 51 |
| Treatment-experienced | 25 |

[Insert study-flow figure or numbers screened, excluded with reasons, and included.]

### Efficacy over time

**Data available:** 108 of the 134 trial records (81%) reported an eligible efficacy value. Together
with the additional CARES Week 96 point, these gave 109 data points published between 1999 and 2026
(Figures 1 and 4).

| Efficacy endpoint | Points |
|---|---|
| Week 48 FDA Snapshot | 60 |
| Other Week 48 <50 copies/mL analysis | 36 |
| Week 48 <400 copies/mL | 4 |
| Week 24 only | 6 |
| Long-acting later timepoint | 3 |

The first Snapshot result appeared in a 2011 publication, so all earlier data points used other
endpoints. The remaining 26 records were not included because they did not report a Week 24 or Week 48
proportion at a <50 or <400 copies/mL threshold.

**Trend:** reported efficacy increased with publication year.
- Slope: 1.38 percentage points per year (95% CI 1.09 to 1.67; permutation p < 0.0001).
- R² = 0.46; Spearman ρ = 0.69 (p < 0.0001).
- Near 2026 the fitted line was at or above most observed values, consistent with a ceiling effect.

**By publication period:**

| Period | Points | Median efficacy (IQR) | Snapshot points | Snapshot median |
|---|---|---|---|---|
| 1999–2009 | 23 | 70.0% (59.6–80.0) | 0 | – |
| 2010–2017 | 42 | 88.0% (82.0–92.0) | 23 | 89.4% |
| 2018–2026 | 44 | 92.8% (90.0–94.0) | 37 | 93.0% |

**Range:** efficacy ranged from 19% to 100%.
- The lowest values were in trials of treatment-experienced participants or of older regimens:
  - a Week 24 tenofovir intensification trial (Study 907), 19%;
  - the maraviroc trials MOTIVATE-1 and -2, 47% and 45%;
  - CNA3005, 51% at <400 copies/mL.
- All 10 values of 95% or above were published from 2014 onward. Most came from switch or long-acting
  CAB+RPV trials.

**By population:**

| Population | Points | Median efficacy |
|---|---|---|
| Switch | 49 | 93.2% |
| Treatment-naive | 48 | 84.0% |
| Treatment-experienced | 12 | 63.8% |

Switch trials made up a larger share of more recent publications.

### Treatment-emergent resistance over time

**Randomized/treated denominator (Figure 2A):**
- **Data available:** 54 of 134 trial records (40%) reported resistance with a randomized/treated
  denominator, published between 2004 and 2026. By timepoint: 41 at Week 48, 11 at a later
  timepoint, and 2 at Month 11/12.
- **Overall:** 29 trials (54%) reported no treatment-emergent resistance to the product. The median
  was 0.0% (IQR 0.0–0.8; range 0–5.1%).
- **By publication period:**

  | Period | Trials | Median (range) |
  |---|---|---|
  | 2004–2009 | 5 | 2.7% (0.5–5.1) |
  | 2010–2017 | 20 | 0.0% (0–4.3); 12 at 0% |
  | 2018–2026 | 29 | 0.0% (0–2.7); 17 at 0% |

- **Highest values:**
  - efavirenz/tenofovir disoproxil fumarate/emtricitabine in Study 934: 5.1% (13/257) at Week 144;
  - rilpivirine/tenofovir disoproxil fumarate/emtricitabine in STaR: 4.3% (17/394);
  - raltegravir in NEAT001/ANRS143: 3.7% (15/401), through study;
  - maraviroc in MERIT: 3.3% (12/360).
- **Since 2018:** every value was 1.1% or lower except DRIVE-AHEAD (doravirine/tenofovir disoproxil
  fumarate/lamivudine; 2.7%, 10/364 at Week 96).
- **By regimen:**
  - Dolutegravir- and bictegravir-based regimens were 0% except SAILING (1.1%, treatment-experienced)
    and SWORD-2 (0.4%).
  - Long-acting CAB+RPV ranged from 0.3% to 1.1%.
  - Boosted protease inhibitor regimens ranged from 0% to 0.5%.
- **By population:**
  - Switch trials: 16 of 22 at 0%, median 0.0%.
  - Treatment-naive trials: 13 of 30 at 0%, median 0.3%.

**Resistance-tested denominator (Figure 2B):**
- **Data available:** 31 trial records (23%) reported resistance among resistance-tested participants,
  published between 2004 and 2025.
- **Overall:** 12 were 0%. The median was 14.3% (IQR 0.0–37.5; range 0–100%).
- **Small denominators:** the three values of 100% were based on 1–3 tested participants each:
  - SWORD-2, 1/1;
  - FLAIR, 3/3;
  - SOLAR, 2/2.
- **By publication period:**

  | Period | Trials | Median | At 0% |
  |---|---|---|---|
  | 2004–2009 | 5 | 36.4% | 0 |
  | 2010–2017 | 12 | 4.2% | 5 |
  | 2018–2025 | 14 | 7.2% | 7 |

  There was no consistent temporal trend.

### Association between efficacy and resistance

**Randomized/treated denominator (Figure 3A):**
- **Data available:** 50 trials had both an efficacy and a randomized/treated resistance value.
- **Association:** higher efficacy was associated with lower resistance (Spearman ρ = −0.44;
  permutation p = 0.0016).

  | Efficacy | Trials | At 0% resistance | Median resistance (maximum) |
  |---|---|---|---|
  | ≥85% | 37 | 23 | 0.0% (4.3%) |
  | <85% | 13 | 3 | 1.1% (5.1%) |

- **Overlap with publication year:** the trials with lower efficacy and higher resistance were mainly
  published between 2004 and 2010.

**Resistance-tested denominator (Figure 3B):**
- **Data available:** 28 trials had both values.
- **Association:** there was no clear association (ρ = −0.15; p = 0.45).

**Unpaired trials:** four trials or trial arms had resistance data but no eligible efficacy value, and
were excluded from these analyses:
- ACTG A5257 (two arms);
- NEAT001/ANRS143;
- ASPIRE.

## Figure legends

**Figure 1. Virologic efficacy of the product arm in phase 3 HIV-1 trials by year of publication,
1999–2026.**
- **What is plotted:** each symbol is one trial (n = 109 points). The y axis is the proportion of
  participants with HIV-1 RNA <50 copies/mL at Week 48 by FDA Snapshot.
- **Symbols:**
  - Colour and shape: drug class.
  - Filled: FDA Snapshot.
  - Hollow: other Week 48 <50 copies/mL analyses.
  - Large hollow with a centre dot: Week 48 <400 copies/mL.
  - Hatched: Week 24 only.
  - Half-filled: long-acting CAB+RPV at Month 11/12 or Week 96.
- **Trend line:** the solid line is an unweighted ordinary least-squares fit with its 95% CI (shaded).
- Endpoints, timepoints and populations differ between trials.

**Figure 2. Treatment-emergent resistance to the product by year of publication.**
- (A) Percentage of randomized/treated participants (n = 54 trials).
- (B) Percentage of participants with virologic failure who had resistance testing (n = 31 trials).
- **Symbols:**
  - Colour and shape: drug class.
  - Filled: resistance assessed at Week 48.
  - Hollow: later timepoint.
  - Half-filled: Month 11/12.
  - Large hollow with a centre dot: timepoint not stated.
- For CAB+RPV trials, resistance to cabotegravir is shown.

**Figure 3. Efficacy versus treatment-emergent resistance by trial.**
- (A) Resistance as a percentage of randomized/treated participants (n = 50).
- (B) Resistance as a percentage of resistance-tested participants (n = 28).
- **Axes and symbols:**
  - x axis: efficacy as in Figure 1. Symbol fill indicates the efficacy endpoint.
  - y axis: resistance as in Figure 2.
  - Colour and shape: drug class.
- Spearman ρ and permutation p values are shown. Efficacy and resistance timepoints may differ within
  a trial.

**Figure 4. Efficacy by trial ordered by year of publication.**
- **What is plotted:** horizontal bars show the efficacy of the product arm for each trial (n = 109
  points), as in Figure 1. The earliest publication is at the top.
- **Bars:**
  - Colour: drug class.
  - Solid: FDA Snapshot.
  - Outline: other Week 48 <50 copies/mL analysis.
  - Dotted: Week 48 <400 copies/mL.
  - Diagonal hatching: Week 24 only.
  - Pale fill: long-acting later timepoint.
- The x axis starts at 15%.

Source files: Figure 1 = `fig1b_efficacy_over_time_1995_unlabelled_trend_all.png`; Figure 2A/B =
`fig2b_resistance_pct_treated_1995(_unlabelled).png` / `fig2c_resistance_pct_tested_1995(_unlabelled).png`;
Figure 3A/B = `fig3b_eff_vs_res_pct_treated_1995(_unlabelled).png` /
`fig3c_eff_vs_res_pct_tested_1995(_unlabelled).png`; Figure 4 = `fig5_efficacy_waterfall_1995.png`
(all in `hiv_review/figures/`). Delete this paragraph before submission.

## Items to resolve before submission

- **Source verification:** the AI-assisted extraction has not been verified against primary sources.
  Describe the human verification done and report it in the Methods.
- **Screening flow:** add a study-flow diagram with the final screening numbers. The numbers in the
  build log (836 PubMed records; 203 excluded trials) refer to an earlier build and may not match the
  updated database.
- **Analysis choices:** confirm and justify the hierarchy of alternative efficacy endpoints, the
  cabotegravir-only resistance rule for CAB+RPV, the choice of arm in once-daily vs twice-daily and
  maraviroc trials, and the inclusion of the unapproved islatravir dose.
- **Trend fit:** the efficacy trend was fitted on the spread display positions, not the integer
  publication years. Consider re-fitting on integer years (the slope change is expected to be small).
- **Confounding:** consider a sensitivity analysis restricted to Week 48 FDA Snapshot results. The
  existing Snapshot-only fit was +0.59 percentage points per year (95% CI 0.23 to 0.94; R² 0.16; n 60).
  Also consider stratifying by treatment population, since the population mix changes over time.
- **References:** add citations ([ref]) for the NIH guidelines, the FDA Snapshot algorithm and the
  individual trials, and a statement on the use of AI tools consistent with the target journal's
  policy.
- **Limitations (Discussion):** cover the mixed endpoints and timepoints, the small
  resistance-tested denominators, publication year rather than conduct year on the x axis, unweighted
  analysis, and the lack of a formal meta-analysis.
