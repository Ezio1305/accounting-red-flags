---
name: cash-vs-profit
description: Compare net income with operating cash flow to spot profit that is not turning into cash (check 1 from the accounting-tricks video). Use when judging earnings quality or accruals.
---

# Check 1: Profit vs operating cash flow

"Profit is an opinion. Cash is a fact." Under accrual accounting, sales count when earned and costs are spread over years, so profit rests on estimates. Operating cash flow (CFO) does not. When they drift apart for years, the estimates are doing the work.

## Compute (per year)

- **Cash conversion** = CFO / net income (only when net income > 0)
- **Accruals ratio** = (net income − CFO) / average total assets
- **Trend**: did net income rise over the window while CFO fell?

`python -m redflags screen ...` computes all three; the `cash_vs_profit` section has the table.

## Thresholds used

| Result | Rule |
|---|---|
| 🔴 FLAG | profit positive but CFO negative; or conversion < 0.5x; or profit up and CFO down over 3+ years |
| 🟡 WATCH | conversion 0.5–0.8x; or accruals ratio > 10% of assets |
| 🟢 OK | otherwise |

The overall status uses the last two years plus the trend. Judge several years together: one weak year is common.

## Innocent reasons

Fast growth that ties cash up in inventory and receivables; a big one-off tax, legal or pension payment; a supplier paid early; seasonality around year-end; a business model that bills in arrears (construction, government contracts).

## Not-so-innocent patterns

Long contracts whose whole estimated profit is booked up front (Enron's mark-to-market, 1992 onward); capitalising ordinary costs; receivables sold or factored just before year-end to flatter CFO (look for "factoring" or "supply-chain finance" in the notes). Note that factoring can make CFO look **better**, so a clean result is not proof either.

## Questions to ask

- Which balance-sheet lines absorbed the gap (receivables, inventory, contract assets, capitalised costs)?
- Are receivables being sold, factored or financed?
- What estimates changed this year (useful lives, provisions, revenue timing)?
