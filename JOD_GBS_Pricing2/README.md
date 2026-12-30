# Pricing GPU-Backed Securities, Part 2: replication package

This package reproduces every exhibit of the article "Pricing GPU-Backed Securities, Part 2: Tranche Sizing, Risk Analytics, and the Next Market Quote."

## How to run

1. Unzip the package and keep the folder `data` next to the notebook.
2. Open `GBS_Structuring_Replication.ipynb` in Jupyter (Python 3.10 or later) and choose **Run All**. The first cell installs any missing package; `pip install -r requirements.txt` does the same by hand.

If the data are stored elsewhere, change one line in the first code cell: `DATA_DIR = Path("data")`.

The notebook writes its output to the folder `results`: the charts as PNG files and all tables in `Exhibits.xlsx`. The run needs about 2 GB of free memory and takes about 20 minutes on two processor cores.

## Contents

| File | Content |
|---|---|
| `GBS_Structuring_Replication.ipynb` | Notebook with saved output |
| `requirements.txt` | Python packages |
| `results/` | Charts and tables from our run; a new run replaces them |
| `data/01_gpu_specs.csv` | GPU specifications and announcement dates |
| `data/02_gpu_cloud_rental_prices.csv` | GPU rental prices of five providers, September 11, 2026 |
| `data/03_gpu_secondary_market.csv` | GPU resale prices |
| `data/04_gpu_backed_financing_transactions.csv` | Public GPU-backed loan facilities |
| `data/06_adjacent_datacenter_abs.csv` | Data-center ABS |
| `data/07_abs_tranche_benchmarks.csv` | Senior and junior classes of aircraft, engine, data-center, and fiber ABS |
| `data/FRB_H15.csv` | Treasury yields, Federal Reserve H.15 |
| `data/SOFR.xlsx` | SOFR, Federal Reserve Bank of New York |

The numbered files give the source and the retrieval date of every record.

## Where each exhibit comes from

| Exhibit | Notebook section |
|---|---|
| 1, 2 | 5. GPU evidence |
| 4 | 1. Market inputs and parameters |
| 5, 6 | 6. Structuring algorithm |
| 7 | 7. Precision |
| 8, 9 | 8. Debt capacity by type of GPU risk |
| 10 | 9. Tranche loss by number of events |
| 11, 12 | 10. Tranche report and GPU shocks; 11. Break-even levels |
| 13 | 11. Structuring grid |
| 14 | 12. Contract terms and loss limits |
| 15 | 13. Expected loss and risk premium; 14. Range left open by one loan quote |
| 16 | 15. Which quote to ask for next |
| 17 | 16. Junior classes in ABS |
| Charts 2, 3, 8, 12, 13, 15 | 17. Figures |

## Checks built into the run

- The compiled waterfall equals the waterfall of Su, Feng, and Huseynov (2027) path by path, with and without a cash sweep.
- The first batch of 60,000 paths reproduces their senior price (103.46), mezzanine price (110.92), and weight parameter (0.2647).
- At the solution, both tranches price at par and both expected losses equal their limits.
- Searches from other starting values end at the same solution.
- Key rate durations add up to the effective duration.
- The closed-form range equals the linear-programming range.
- The ranking of Proposition 1 holds at every debt level in Exhibit 8.

The random seeds are fixed, so a second run gives the same numbers.
