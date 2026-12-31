# Replication package

**Financial Engineering in Luxury Markets: Pricing the Cost of Conditional Access**
This package holds all data, sources, and code behind the article. One notebook reproduces every number, table, chart, and diagram from plain-text data files. It runs in a few seconds and needs no internet connection.

## How to run it

1. Install Python 3.10 or later and the packages in `code/requirements.txt`: `pip install -r code/requirements.txt`
2. Open `code/replicate.ipynb` in Jupyter and choose *Run All*. From a terminal: `jupyter nbconvert --to notebook --execute --inplace code/replicate.ipynb`
3. Results appear in `results/`. The notebook stops with an error if a data check fails or if its results differ from the workbook.

Tested with Python 3.13, pandas 3.0 and 2.2, matplotlib 3.11 and 3.9, and openpyxl 3.1.

To see the calculations without Python, open `data/Luxury\_Allocation\_Data\_and\_Model.xlsx`. It holds the same data and computes the same results with live formulas.

To underwrite a client, open the same workbook and go to the sheet *Memo*. Fill in the yellow cells: the market price of the bag, her chance of an offer, and her list of goods, with those she wants anyway marked "Yes". The page returns the cost of access, the break-even probability, the spending limit, and a decision.

## What is in the package

|Path|Content|
|-|-|
|`code/replicate.ipynb`|The notebook, saved with its output|
|`code/diagrams.py`|Draws the two diagrams, Exhibits 1 and 12. The last cell of the notebook runs it|
|`code/requirements.txt`|Python packages|
|`data/Luxury\_Allocation\_Data\_and\_Model.xlsx`|Data, source register, and live model in one workbook. Start with the README sheet|
|`data/csv/`|The same data as plain-text files, which the notebook reads|
|`docs/data\_dictionary.csv`|Meaning of every column in every data file|
|`docs/numbers\_in\_article.csv`|Each computed number in the text, with its name in `results/numbers.csv` and its unrounded value|
|`results/`|Tables, charts, diagrams, and numbers written by the notebook|

## Where each exhibit comes from

|Article|Notebook section|Result file|Workbook sheet|
|-|-|-|-|
|Exhibit 1, two routes to the same bag|14|`exhibit\_1\_two\_routes.png`, `.svg`, `.pdf`|Basket, Break\_Even|
|Exhibit 2, evidence and its role|3, 4|record counts in `numbers.csv`|Data sheets|
|Exhibit 3, what the bag costs|3|`exhibit\_3\_price\_evidence.csv`|Price\_Benchmarks|
|Exhibit 4, chart of prices|3|`exhibit\_4\_prices.png`, `exhibit\_4\_chart\_data.csv`|Chart\_Exhibit\_4|
|Exhibit 5, resale of the other goods|4|`exhibit\_5\_recovery\_rates.png`, `exhibit\_5\_chart\_data.csv`, `exhibit\_5\_recovery.csv`|Recovery|
|Exhibit 6, basket and cost of access|5|`exhibit\_6\_basket.csv`|Basket|
|Exhibit 7, break-even probability|6|`exhibit\_7\_break\_even.csv`|Break\_Even|
|Exhibit 8, chart of the probability|6|`exhibit\_8\_break\_even\_curves.png`, `exhibit\_8\_chart\_data.csv`|Chart\_Exhibit\_8|
|Exhibit 9, largest basket|7|`exhibit\_9\_spending\_limits.csv`|Spending|
|Exhibit 10, what moves the probability|8|`exhibit\_10\_sensitivity.png`, `exhibit\_10\_sensitivity.csv`|Sensitivity|
|Exhibit 11, price needed on resale|9|`exhibit\_11\_exit\_prices.csv`|Resale|
|Exhibit 12, four steps and worked example|10, 14|`exhibit\_12\_four\_steps.png`, `.svg`, `.pdf`|Memo|
|Exhibit 13, one-page memo|10|`exhibit\_13\_memo.csv`|Memo|
|Exhibit A1, auction sample|3|`exhibit\_A1\_auction\_sample.csv`|Birkin\_Auctions|
|Response letter, Table 1|12|`bridge\_from\_first\_submission.csv`|Bridge|

The diagrams read their amounts from `results/numbers.json`, so they always match the rest of the article. The SVG files need only the Python standard library. PNG and PDF copies are redrawn if Playwright and Chromium are installed (`pip install playwright`, then `playwright install chromium`); otherwise the copies in `results/` stay as they are.

## Data files

|File in `data/csv/`|Records|Content|
|-|-|-|
|`birkin\_auction\_sales.csv`|15|Completed auction sales of Birkin 25 bags in Togo leather, 2025-26|
|`birkin\_dealer\_sales.csv`|40|Fashionphile pages for the same model: 17 sold new, 10 sold pre-owned, 13 in stock (not used)|
|`birkin\_dealer\_older\_listings.csv`|7|Older sold listings, used only as a robustness check|
|`birkin\_asking\_prices.csv`|7|Asking prices on Sotheby's fixed-price site, November 18, 2026|
|`other\_goods\_dealer\_sales.csv`|52|Fashionphile pages for shawls, scarves, and bracelets|
|`other\_goods\_auction\_sales.csv`|21|Case Antiques and Heritage lots: 17 used, 4 not used, with reasons|
|`shawls\_christies\_2022.csv`|11|Shawl lots, Christie's Milan, June 23, 2022|
|`hermes\_retail\_us\_2026.csv`|29|Boutique prices of scarves and bracelets, November 18, 2026|
|`basket.csv`|5|The basket|
|`market\_references.csv`|17|Published figures: boutique prices, resale multiples, cross-checks|
|`model\_inputs.csv`|15|Every model input, with its basis|
|`fx\_rates.csv`|4|Federal Reserve H.10 rates on the closing dates|
|`birkin\_auction\_results\_to\_add.csv`|13|Sotheby's lots of the same model whose results are visible only to registered users (prices blank)|
|`birkin\_auction\_not\_used.csv`, `first\_submission\_not\_used.csv`|18|Records left out, with reasons|
|`source\_register.csv`|29|Address, access date, use, and check for every source|

## How the prices were collected

* **Auction sales of the bag.** A lot enters the sample if a public page identifies it as a standard Birkin 25 in Togo leather, gives the result, and dates the sale to 2025 or 2026. Special orders, limited editions, and lots whose leather is not stated are left out. Prices include the buyer's premium and exclude sales tax.
* **Dealer sales of the bag.** Fashionphile item pages for the same model with item numbers of 1,900,000 or more, found through search engines in December 2026. "Sold" means that the page is marked as sold. The price is the last one posted.
* **Other goods (shawls, scarves, and bracelets).** Fashionphile pages with item numbers of 1,800,000 or more, and the matching lots found at Case Antiques. List prices are the 2026 U.S. boutique prices of the closest current item.

Prices are facts recorded from public pages. No images or page text are included. The sites' own terms apply to further use of their content.

## What was checked, and what was not

* Every auction price of the bag and every 2022 shawl price divides back to a round winning bid once the buyer's premium is removed. The notebook repeats this test.
* Two of the 15 auction prices were read from the auction house's own page. The other 13 come from a results archive (12) and a price guide (1). Nine of them are Sotheby's lots; Sotheby's shows results only to registered users.
* Sotheby's asking prices, the boutique price list, the 2022 shawl lots, and the Heritage lot are the author's records from November 2026.
* Case Antiques applies different premiums on different bidding platforms. The data use 22% (23% in 2026). Rates of 20% or 28% would change the net medians by three points at most.
* Two Case Antiques lots, 616 (January 27, 2024, $142.50) and 767 (January 25, 2025, $1,098), have the same description. They are treated as one pair, and the later sale is kept.

## How to update it

* **January 2027 boutique price.** Enter it as `T\_actual` in `data/csv/model\_inputs.csv` and rerun the notebook. The tables, charts, and diagrams all change with it (the PNG and PDF copies of the diagrams need Playwright, as noted above). In the workbook, type it in cell B7 of the Inputs sheet, let the workbook recalculate, and save.
* **Sotheby's results.** Enter prices, premium included and in local currency, in `birkin\_auction\_results\_to\_add.csv` or in the yellow cells of the workbook sheet Results\_To\_Add. The notebook then prints the median with these lots added. The article's figures do not change until the lots are moved to `birkin\_auction\_sales.csv`.

