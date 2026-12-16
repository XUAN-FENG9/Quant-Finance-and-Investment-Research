# Online supplement: simulation code

"Agentic AI for Systematic Strategy Research: From Research Question to Investment
Committee," *The Journal of Portfolio Management*, special issue on agentic AI.

This folder reproduces every simulated number in the article. No market data are used:
all returns are synthetic, so the true value of every signal is known. The reproduction
guide (a separate Word file in the supplement) documents the data-generating processes,
parameters, formulas and the source of each reported number.

**Labels in the code.** The scripts, their outputs and the workbook were written for an
earlier draft and keep its labels; the numbers are unchanged. In code comments, variable
names, output keys, CSV file names and workbook sheets, "Exhibits 15 and 16" are
Exhibits 14 and 15 of the article, "holdout" is the test set, "ledger" is the research
log, and "voided" means excluded. The workbook also shows the article's earlier working
title.

## How to run

```
pip install -r requirements.txt
python run_all.py                                   # about 4 to 5 minutes on a laptop
python run_all.py path/to/the_manuscript.docx       # also checks every quoted number
python make_workbook.py Supplement_Workbook.xlsx    # optional: rebuilds the workbook
```

`run_all.py` runs the scripts below in order and writes their results to `outputs/`.
The check (`check_numbers.py`) recomputes 111 numbers and table cells from the outputs,
formats them as the article does, and confirms that each appears in the manuscript next
to its context words. It reads the Word file directly (a .md or .txt copy also works),
prints one line per check, writes `outputs/number_checks.csv`, and exits with an error
if any check fails.

## Files

| File | What it does | Article |
|:--|:--|:--|
| `common.py` | Sharpe ratio; Equation 3 and the exact expected maximum; probabilistic and deflated Sharpe ratio (Equation 4); clustering; eigenvalue counts; silhouette cut; resampling under the null | all |
| `max_sharpe.py` | Best in-sample Sharpe ratio versus the number of trials, independent and correlated, with test-set ("holdout") values | Exhibit 7 |
| `case_world.py` | The simulated research project: 240 dictionary trials, 20 LLM-scored trials, the timing error, anonymization, the deflated Sharpe ratio under alternative counts, reality check, break-even counts | Exhibits 5, 6, 8, 9, 10 and the example research project |
| `lab.py` | Planted-signal laboratory: four adoption rules, base case and 13 one-at-a-time scenarios with common random numbers | Exhibits 14, 15 |
| `export_tables.py` | Writes the outputs as CSV files | — |
| `check_numbers.py` | Checks the quoted numbers against the manuscript | — |
| `make_workbook.py` | Builds the Excel workbook, with live formulas, from the outputs | — |
| `run_all.py` | Runs everything in order | — |
| `outputs/` | `case.json`, `max_sharpe.json`, `lab.json`, CSV tables, `number_checks.csv` | — |

## Conventions

* Sharpe ratios inside every formula are monthly: mean divided by standard deviation
  (`ddof = 1`). They are annualized by multiplying by √12 only when reported.
* `T` is the number of monthly returns: 180 in the development sample, 48 in the test set.
* Skewness and kurtosis are the sample moments computed by `scipy.stats` (population
  form). Kurtosis is the ordinary (non-excess) kurtosis, equal to 3 for normal returns.
  The deflated Sharpe ratio uses √(T − 1), as in Bailey and López de Prado (2014).
* Equation 3 is the approximation of Bailey and López de Prado (2014) for N ≥ 2. For
  N = 1 the code returns 0, the exact value with no selection. `expected_max_z_exact`
  computes the exact expected maximum of N independent standard normals by numerical
  integration; for every N ≥ 2 in Exhibit 7 the approximation is within 0.012 of it
  (annualized, T = 180), and within 0.015 of the simulated average.
* The Euler–Mascheroni constant is 0.5772156649.
* Dispersion inputs to Equation 3 (Exhibit 9): A is the cross-sectional standard
  deviation of the 240 valid trials' monthly Sharpe ratios (0.0544); B is the standard
  deviation of a single trial's estimate under the null, 1/√(T − 1) = 0.0747, which
  matches the √(T − 1) in Equation 4; the rule in the plan uses the standard deviation of
  the eight cluster Sharpe ratios (0.0524). Each clustering cut has its own clusters and
  therefore its own cluster dispersion (`sigma_clusters_m` in `neff_table`). Exhibit 7's
  dashed line uses 1/√T, the asymptotic value; the two differ by 0.3%.
* Clustering is average linkage on the distance √((1 − ρ)/2): two groups are joined while
  the average distance between their members is at most that of two trials with
  correlation ρ* (0.5 in the plan).
* The resampling estimates demean each trial (the null of no value), draw months with
  replacement 10,000 times, and record the best monthly Sharpe ratio. The simulated
  returns are serially independent, so months are drawn one at a time; with real,
  overlapping portfolio returns a block bootstrap should be used.
* Max-matching ("resampling" in Exhibit 9) finds the N at which Equation 3, with the
  bootstrap standard deviation of a single trial's Sharpe ratio, equals the mean of the
  bootstrap maxima (240 valid trials: N = 39.9; plus one for the LLM family, 40.9).
* The reality check uses the 260 simulated trials (240 valid plus 20 LLM-scored) and
  the 240 valid trials; the p-value is the share of bootstrap maxima at or above the
  observed best monthly Sharpe ratio of 0.248.
* In the laboratory, an adoption is false when the selected variant itself has no true
  value. `lab.json` also reports `false_share_project_level`, which counts an adoption as
  false only when its project contains no real signal.

## Reproducibility

Seeds: Exhibit 7 uses 20261129; the simulated project 73 (bootstrap seeds 2026 for the
240 valid trials and 2027 for the 260 simulated trials); the laboratory 7. Every script
draws its random numbers in a fixed order, so repeated runs give identical outputs. In
the laboratory, all scenarios share the base case's random numbers: the first 264 months
and 20 variants of every series come from the main stream, and any extra months, variants
or the common cross-family component that a scenario needs come from a second stream,
`SeedSequence([7, 1])`, that is drawn in full in every scenario.

Versions used: Python 3.13, NumPy 2.5, SciPy 1.18, scikit-learn 1.9, openpyxl 3.1.

## Runtime

`max_sharpe.py` about 15 to 30 seconds, `case_world.py` under 10 seconds, `lab.py` about
4 minutes (14 scenarios of 3,000 projects).
