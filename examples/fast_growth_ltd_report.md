# Red-flag screen: Fast Growth Ltd (fictional)

Source: examples/fast_growth_ltd.xlsx  
Currency: BDT (thousands) · Years: 2021, 2022, 2023, 2024 · Run: 2026-12-12

**Overall: HIGH: several checks flag. Read the notes and ask management questions before relying on these numbers.**

| Check | Result | Summary |
|---|---|---|
| Profit vs operating cash flow | 🔴 FLAG | Cumulative cash conversion 0.34x. Over 2021-2024 profit rose while operating cash flow fell. |
| Receivables vs sales growth | 🔴 FLAG | Latest year: sales +18%, receivables +57%, days sales outstanding 104 (+26 days). |
| Adjusted vs official profit | 🟡 WATCH | Latest: adjusted 32,000 vs official 17,500. |
| Beneish M-score | 🔴 FLAG | Latest M-score -1.30 (flag above -1.78, watch above -2.22). Biggest movers: DSRI 1.33, AQI 1.18. |
| Footnote scan | 🟡 READ | 8 passages in 4 categories to read |

_This is an automated screen of published numbers, not an audit, not an accusation of fraud and not investment advice. Red flags have innocent explanations surprisingly often (fast growth, acquisitions, seasonality, accounting-standard changes). Treat each flag as a question to ask, and check the original filings before drawing any conclusion._

## Profit vs operating cash flow: 🔴 FLAG

Cumulative cash conversion 0.34x. Over 2021-2024 profit rose while operating cash flow fell.

> Cash conversion = operating cash flow / net income. Healthy businesses usually sit near or above 1.0x over several years. Profit that keeps rising while cash does not follow is the first check in the video: it is where Enron-style 'book the future today' accounting shows up.

| year | net_income | cfo | cash_conversion | accruals_ratio | status |
|---|---|---|---|---|---|
| 2021 | 8,000 | 8,500 | 1.06 | -0.01 | 🟢 OK |
| 2022 | 10,500 | 7,000 | 0.67 | 0.04 | 🟡 WATCH |
| 2023 | 13,500 | 4,000 | 0.30 | 0.09 | 🔴 FLAG |
| 2024 | 17,500 | -2,500 | -0.14 | 0.14 | 🔴 FLAG |

## Receivables vs sales growth: 🔴 FLAG

Latest year: sales +18%, receivables +57%, days sales outstanding 104 (+26 days).

> If customers owe much more while sales grow slowly, revenue may have been booked before it was earned (or before anyone will pay it).

| year | sales_growth | receivables_growth | dso_days | dso_change_days | status |
|---|---|---|---|---|---|
| 2022 | 0.18 | 0.58 | 58.77 | 14.97 | 🔴 FLAG |
| 2023 | 0.19 | 0.58 | 78.21 | 19.44 | 🔴 FLAG |
| 2024 | 0.18 | 0.57 | 103.97 | 25.76 | 🔴 FLAG |

## Adjusted vs official profit: 🟡 WATCH

Latest: adjusted 32,000 vs official 17,500.

> Adjusted metrics are legal, but the gap is the cost the company would rather you ignore. Adjusted profit with an official loss is the Groupon (ACSOI, 2011) and WeWork (community-adjusted EBITDA) pattern.

| year | adjusted | official | gap | gap_pct_revenue | status |
|---|---|---|---|---|---|
| 2023 | 24,000 | 13,500 | 10,500 | 0.07 | 🟡 WATCH |
| 2024 | 32,000 | 17,500 | 14,500 | 0.09 | 🟡 WATCH |

## Beneish M-score: 🔴 FLAG

Latest M-score -1.30 (flag above -1.78, watch above -2.22). Biggest movers: DSRI 1.33, AQI 1.18.

> An 8-ratio model (Beneish, 1999) built from companies later caught manipulating earnings. It is a probability screen with many false positives, especially for fast-growing companies, banks and insurers (do not use it for financial companies).

| year | m_score | DSRI | GMI | AQI | SGI | DEPI | SGAI | LVGI | TATA | status | assumed_neutral |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2022 | -1.65 | 1.34 | 1.04 | 1.39 | 1.18 | 1.03 | 0.90 | 1.02 | 0.04 | 🔴 FLAG | – |
| 2023 | -1.47 | 1.33 | 1.06 | 1.32 | 1.19 | 1.06 | 0.87 | 1.06 | 0.08 | 🔴 FLAG | – |
| 2024 | -1.30 | 1.33 | 1.07 | 1.18 | 1.18 | 1.06 | 0.87 | 1.07 | 0.13 | 🔴 FLAG | – |

## Footnote scan

Where to read first. A hit is not a problem by itself; it is where debts, side deals and big estimates are described.

- **Related parties** (2 hits): director holds, related party
- **Revenue recognition** (3 hits): bill-and-hold, extended payment terms, unbilled receivables
- **Receivables / cash** (1 hits): escrow accounts
- **Estimates** (2 hits): change in accounting estimates, useful life

**Related parties · “Related party”**

> ...hree largest distributors from 60 to 150 days. Unbilled receivables of BDT 6,200 thousand relate to goods delivered under bill-and-hold arrangements.  Note 14. Related party transactions. The company purchased raw materials worth BDT 18,000 thousand from Horizon Supplies Ltd, a company in which the managing director holds a 40% int...

**Receivables / cash · “escrow accounts”**

> ...machinery was revised from 8 to 12 years, reducing the depreciation charge for the year.  Note 21. Cash and cash equivalents include BDT 9,000 thousand held in escrow accounts pending completion of an export contract....

**Related parties · “director holds”**

> ...Note 14. Related party transactions. The company purchased raw materials worth BDT 18,000 thousand from Horizon Supplies Ltd, a company in which the managing director holds a 40% interest.  Note 17. Change in accounting estimates. The useful life of plant and machinery was revised from 8 to 12 years, reducing the depreciation char...

**Revenue recognition · “bill-and-hold”**

> ...ompany extended payment terms to its three largest distributors from 60 to 150 days. Unbilled receivables of BDT 6,200 thousand relate to goods delivered under bill-and-hold arrangements.  Note 14. Related party transactions. The company purchased raw materials worth BDT 18,000 thousand from Horizon Supplies Ltd, a company in which...

**Revenue recognition · “extended payment terms”**

> ...FAST GROWTH LTD (FICTIONAL) - EXTRACT FROM NOTES TO THE FINANCIAL STATEMENTS  Note 9. Trade receivables. During the year the company extended payment terms to its three largest distributors from 60 to 150 days. Unbilled receivables of BDT 6,200 thousand relate to goods delivered under bill-and-hold arrangements....

**Estimates · “Change in accounting estimates”**

> ...e company purchased raw materials worth BDT 18,000 thousand from Horizon Supplies Ltd, a company in which the managing director holds a 40% interest.  Note 17. Change in accounting estimates. The useful life of plant and machinery was revised from 8 to 12 years, reducing the depreciation charge for the year.  Note 21. Cash and cash equivalents incl...

**Revenue recognition · “Unbilled receivables”**

> ...THE FINANCIAL STATEMENTS  Note 9. Trade receivables. During the year the company extended payment terms to its three largest distributors from 60 to 150 days. Unbilled receivables of BDT 6,200 thousand relate to goods delivered under bill-and-hold arrangements.  Note 14. Related party transactions. The company purchased raw materials wor...

**Estimates · “useful life”**

> ...rth BDT 18,000 thousand from Horizon Supplies Ltd, a company in which the managing director holds a 40% interest.  Note 17. Change in accounting estimates. The useful life of plant and machinery was revised from 8 to 12 years, reducing the depreciation charge for the year.  Note 21. Cash and cash equivalents include BDT 9,000 tho...
