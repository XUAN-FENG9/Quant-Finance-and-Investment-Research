# Replication Package

**Benchmark Readiness for GPU Compute Futures: Pricing, Price Discovery, and Liquidity Feedback**  
Xuan Feng, EDHEC Business School  
Revised manuscript for *The Journal of Derivatives*, special issue on artificial intelligence, Winter 2027

One notebook reproduces all exhibits and all computed numbers of the paper. It runs in 6 to 12 minutes on a laptop and needs no internet connection.

## 1. Contents

| Item | Content |
|---|---|
| `README.md` | This file |
| `GPU_Compute_Futures_JOD_Replication.ipynb` | All code, from the recorded prices to the exhibits |
| `data/` | Input files (Section 2) |
| `results/` | Tables and figures behind the exhibits, as used in the paper (Section 5) |

## 2. Data

| File in `data/` | Content | Period | Source | Used for |
|---|---|---|---|---|
| `_master.csv` | Posted on-demand prices of 15 specialized cloud providers (7,751 recorded offers); daily price and number of offers on the marketplace Vast.ai | April 30 to July 29, 2026 | OpenComputePrices | All results on list prices; Vast.ai in Exhibit 6 |
| `weekly.csv` | Weekly median of advertised prices | October 6, 2025, to October 5, 2026 | GetDeploying | Exhibit 5, Panel B |
| `ornn_public_history_used.csv` | Daily transaction index for the A100, H100, H200, and B200 (368 rows) | July 7 to October 6, 2026 | Ornn Data | Exhibits 5 and 13 |
| `SiliconData_Public_Points.csv` | Five public readings of the settlement index | June to September 2026 | Silicon Data | Background table, no exhibit |

**Prices are as recorded.** `_master.csv` has one row per offer and day. The audit in the notebook (Revision A) corrects the recorded prices. Its output is in `results/`: `offer_level_audited.csv.gz` shows the decision for every offer, and `provider_day_audited.csv` holds the prices that the paper uses.

**Extract of the source file.** The source file of OpenComputePrices has 10 GB, and its repository was no longer online in December 2026. The package therefore contains an extract with all rows of the 15 providers that pass the filters of the notebook: on-demand, available, priced in U.S. dollars, within the sample dates. For Vast.ai the paper needs only the daily median and the number of offers. The extract stores them as that many rows per day, with prices that differ from the median only from the eleventh decimal on. The full file is available from the author on request. The tables behind the exhibits are identical with the extract and with the full file.

**Licensed data.** The daily history of the Silicon Data index is licensed and is not included. The paper uses published readings only.

**Optional file.** The notebook also runs without `weekly.csv`. Only the row on advertised prices in Exhibit 5, Panel B, is then missing.

**Public figures typed into the code.** They stand next to their source in these cells:

| Figures | Cell |
|---|---|
| Readings of the settlement index | E2 |
| Reported volatility of the settlement index | K5 |
| Server prices, power, hosting, maintenance, cost of capital | L1 |
| Spot rates, term rates, and forward rates | L2 |
| Tick, contract size, margin, pricing date | L3 |

## 3. How to Run

1. Install Python 3.13 with `numpy`, `pandas`, `scipy`, `statsmodels`, `matplotlib`, `openpyxl`, and Jupyter. A standard Anaconda installation includes all of them.
2. Keep the folder `data` next to the notebook.
3. Open the notebook and choose **Run → Run All Cells**.
4. Find the output in `data/JOD_outputs` and, zipped, in `data/JOD_RESULTS.zip`.

To use another data folder, edit the line `DATA_DIR = Path("data")` in the first code cell. Nothing else has to be changed.

The simulations use a fixed seed (`RANDOM_SEED = 20261007`). Runs on Windows and Linux gave the same tables. Library versions tested: numpy 2.1.3 and 2.5.5, pandas 2.2.3 and 3.1.2, scipy 1.15.3 and 1.18.1, statsmodels 0.14.4 and 0.15.0, matplotlib 3.10.0 and 3.11.2.

## 4. How to Check a Run

A complete run ends with `SUCCESS — REPLICATION NOTEBOOK FINISHED`. Section 14 of the notebook prints `AUDIT CHECK: as expected`. This line compares three counts with the paper: 205 provider-days with the price of a whole server, 67 recorded price changes, and 19 price changes after the audit.

| Number in the paper | Value | File |
|---|---|---|
| Average lag of list prices | 52 days | `TableR14a` |
| Speed at which the market rate returns to its long-run level | 1.02 per year | `TableR17g` |
| H100 futures price on May 29, 2026, contract months 1, 3, and 12 | $2.66, $2.60, $2.28 | `TableR15e` |
| Variance removed by the H100 hedge, contract months 1, 3, and 12 | 41%, 77%, 84% | `TableR16a` |
| Participation in the second H100 month, without and with feedback | 44%, 61% | `TableR17a` |

In a new folder, the comparison with an earlier run reads `no earlier run found`. This is not an error.

## 5. Exhibits and Files

File names are shortened to their number. For example, `TableR14a` stands for `TableR14a_lag_from_size_and_frequency.csv`.

| Exhibit | Files in `results/` | Part of the notebook |
|---|---|---|
| 1. List Prices and Benchmarks before and after the Audit | `JOD_Figure1` | A, J |
| 2. Posted GPU Prices after the Audit | `TableR1b`, `TableR1h`, `TableR3b`, `TableR4`, `TableR14a` | A, B, C, K1 |
| 3. Inputs of the Model | `TableR17g`, `TableR14a`, `TableR15h` | K1, L2, L3, N7 |
| 4. Costs at the Product Level | `TableR15a`, `TableR15b`, `TableR15i` | L1, L2, L3 |
| 5. How Far List Prices Trail the Market | `TableR14a`, `TableR14g` | K1, K5 |
| 6. The Shadow Spot Price without Lag | `JOD_Figure5`; `TableR14b`, `TableR14c`, `TableR14d`, `TableR14e`, `TableR15g` | K2, K3, L3, O |
| 7. Futures Prices and Their Anchors | `JOD_Figure6`; `TableR15d`, `TableR15e` | L3, O |
| 8. The H100 Contract Month by Month | `TableR15d`, `TableR15e`, `TableR16a`, `TableR16c` | L3, M1, M2 |
| 9. Hedging and Price Discovery by Contract Month | `JOD_Figure7`; `TableR16a`, `TableR16c`, `TableR16d`, `TableR16e` | M1, M2, O |
| 10. The Feedback Loop in the H100 Contract | `JOD_Figure8`; `TableR17a`, `TableR17c` | N1, N3, O |
| 11. Contract Months without and with the Feedback | `TableR17a`, `TableR16a` | N1 |
| 12. Index Rules and Timely Prices | Panel A: `TableR3e`, `TableR2a`, `TableR8a`, `TableR14f`; Panel B: `TableR16g` | B, F, K4, M1 |
| 13. Readiness Today and Tests with New Data | `TableR14g`, `TableR14i`, `TableR15a`, `TableR15b`, `TableR16d`, `TableR16e`, `TableR17f` | K5, L1, L2, M2, N6 |
| B1. All Price Changes after the Audit | `TableR1d` | A |
| B2. Hedge and Weights under Other Inputs | `TableR16f`, `TableR15h` | L3, M1 |
| B3. Feedback in the H100 Contract under Other Assumptions | `TableR17d` | N4 |

Numbers in the text that no exhibit shows:

| Text | Files in `results/` |
|---|---|
| Mean H100 price at the end of the sample, $4.27 and $2.99 | `provider_day_neocloud_primary.csv`, `provider_day_audited.csv` |
| Nine repricing decisions by eight providers; offers behind the audit | `TableR1f`, `TableR1c` |
| Providers with prices over the whole sample | `TableR3a` |
| Jump of the H100 median on July 1 | `TableR2b` |
| Index rules in 50 simulated market designs | `TableR12b` |
| Offers and prices on Vast.ai | `TableR14h` |
| Forward rates that are not used in the fit | `TableR15c` |
| Accuracy of the pricing formula and of the hedge formula | `TableR15f`, `TableR16b` |
| Share of timely prices that a contract month needs | `TableR17b` |
| Value of risk transfer and of price discovery | `TableR17e` |

## 6. Structure of the Notebook

| Part | Content | Equations in the paper |
|---|---|---|
| Sections 1–13 | Loading, provider types, descriptive tables of the recorded prices | |
| Revision A | Audit of every offer; list of all price changes | |
| Revisions B–J | Index rules, price gaps between providers, hedges with index changes, simulations with random repricing dates, first figures | |
| Revision K | Lag of list prices, market rate without lag, comparison with other prices | (3) |
| Revision L | Cost of supply, term rates, futures prices, cost of a futures position | (1), (2), (A1), (A2) |
| Revision M | Hedge held to settlement, price discovery, two early tests, timely prices | (4), (A3) |
| Revision N | Feedback between futures and spot liquidity, launch, value, robustness | (5), (A4) |
| Revision O | Figures of the model | |
| Sections 14–15 | Check of the audit, main results, packaging | |

## 7. Update with New Data

| New data | Where to enter them |
|---|---|
| Term rates and forward rates | `TERM_QUOTES` and `FORWARD_QUOTES` in L2 |
| Server prices and running costs | `SERVER_PRICE`, `PRICE_RANGE`, `POWER_COOLING`, and `HOSTING` in L1 |
| Pricing date and contract terms | `PRICING_DATE`, `TICK`, `CONTRACT_HOURS`, and `MARGIN` in L3 |
| Index readings and reported volatility | `SILICON_READINGS` in E2 and `REPORTED` in K5 |
| Transaction index and weekly prices | Replace the files in `data/` |
| List prices | Replace `_master.csv` and set `SAMPLE_START` and `SAMPLE_END` in the second code cell. The rules of the audit (Revision A) and the expected counts (Section 14) belong to the present sample and need a review. |
| Futures prices, once the contracts trade | Apply the two tests in M2 to the daily prices of the first and the third contract |

## 8. Contact

Please send questions about the package to the author.
