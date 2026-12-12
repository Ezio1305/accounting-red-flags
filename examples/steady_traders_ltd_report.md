# Red-flag screen: Steady Traders Ltd (fictional)

Source: examples/steady_traders_ltd.xlsx  
Currency: BDT (thousands) · Years: 2021, 2022, 2023, 2024 · Run: 2026-12-12

**Overall: LOW: no strong red-flag pattern in the numbers screened.**

| Check | Result | Summary |
|---|---|---|
| Profit vs operating cash flow | 🟢 OK | Cumulative cash conversion 1.16x. |
| Receivables vs sales growth | 🟢 OK | Latest year: sales +10%, receivables +10%, days sales outstanding 44 (+0 days). |
| Adjusted vs official profit | ⚪ N/A | No adjusted figure given. Add the company's 'adjusted' profit/EBITDA from its press release or investor deck (column adjusted_profit). |
| Beneish M-score | 🟢 OK | Latest M-score -2.43 (flag above -1.78, watch above -2.22). Biggest movers: SGI 1.10, AQI 1.07. |

_This is an automated screen of published numbers, not an audit, not an accusation of fraud and not investment advice. Red flags have innocent explanations surprisingly often (fast growth, acquisitions, seasonality, accounting-standard changes). Treat each flag as a question to ask, and check the original filings before drawing any conclusion._

## Profit vs operating cash flow: 🟢 OK

Cumulative cash conversion 1.16x.

> Cash conversion = operating cash flow / net income. Healthy businesses usually sit near or above 1.0x over several years. Profit that keeps rising while cash does not follow is the first check in the video: it is where Enron-style 'book the future today' accounting shows up.

| year | net_income | cfo | cash_conversion | accruals_ratio | status |
|---|---|---|---|---|---|
| 2021 | 8,000 | 9,500 | 1.19 | -0.02 | 🟢 OK |
| 2022 | 8,800 | 10,100 | 1.15 | -0.02 | 🟢 OK |
| 2023 | 9,700 | 11,200 | 1.15 | -0.02 | 🟢 OK |
| 2024 | 10,600 | 12,300 | 1.16 | -0.02 | 🟢 OK |

## Receivables vs sales growth: 🟢 OK

Latest year: sales +10%, receivables +10%, days sales outstanding 44 (+0 days).

> If customers owe much more while sales grow slowly, revenue may have been booked before it was earned (or before anyone will pay it).

| year | sales_growth | receivables_growth | dso_days | dso_change_days | status |
|---|---|---|---|---|---|
| 2022 | 0.10 | 0.10 | 43.80 | 0.00 | 🟢 OK |
| 2023 | 0.10 | 0.10 | 43.74 | -0.06 | 🟢 OK |
| 2024 | 0.10 | 0.10 | 43.91 | 0.17 | 🟢 OK |

## Adjusted vs official profit: ⚪ N/A

No adjusted figure given. Add the company's 'adjusted' profit/EBITDA from its press release or investor deck (column adjusted_profit).

> Adjusted numbers are not in the audited statements, so they must be read from earnings releases.

## Beneish M-score: 🟢 OK

Latest M-score -2.43 (flag above -1.78, watch above -2.22). Biggest movers: SGI 1.10, AQI 1.07.

> An 8-ratio model (Beneish, 1999) built from companies later caught manipulating earnings. It is a probability screen with many false positives, especially for fast-growing companies, banks and insurers (do not use it for financial companies).

| year | m_score | DSRI | GMI | AQI | SGI | DEPI | SGAI | LVGI | TATA | status | assumed_neutral |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2022 | -2.44 | 1.00 | 1.00 | 1.01 | 1.10 | 1.00 | 1.00 | 0.97 | -0.01 | 🟢 OK | – |
| 2023 | -2.44 | 1.00 | 1.00 | 1.05 | 1.10 | 1.00 | 1.00 | 0.99 | -0.02 | 🟢 OK | – |
| 2024 | -2.43 | 1.00 | 1.00 | 1.07 | 1.10 | 1.00 | 1.00 | 0.98 | -0.02 | 🟢 OK | – |
