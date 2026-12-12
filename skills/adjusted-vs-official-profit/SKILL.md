---
name: adjusted-vs-official-profit
description: Compare a company's own "adjusted" profit, EBITDA or other non-GAAP number with the official audited figure. Use when a press release, investor deck or prospectus shows adjusted numbers.
---

# Check 3: Adjusted vs official profit

Companies may show their own profit measure next to the official one. It is legal and often useful, but the gap is the cost management would rather you ignore. Examples from the video: Groupon's ACSOI in its 2011 IPO filing (about +$61m for 2010 vs a loss of about $420m by standard accounting) and WeWork's "community-adjusted EBITDA" for 2017 (+$233m vs a net loss of $933m).

## Get the numbers

Adjusted figures are **not** in the audited statements or in SEC XBRL data. Read them from the earnings press release, investor presentation or prospectus, and find the reconciliation table ("Reconciliation of GAAP to non-GAAP"), which regulators require.

Run: `python -m redflags screen --ticker XYZ --adjusted 2023=1200000000 2024=1500000000`
or put an `adjusted_profit` row (and optionally `gaap_profit_for_adjusted`, if the adjusted figure starts from operating income rather than net income) in the spreadsheet.

## Thresholds used

| Result | Rule |
|---|---|
| 🔴 FLAG | adjusted is a profit while official is a loss; or gap > 15% of revenue |
| 🟡 WATCH | gap 5–15% of revenue |
| 🟢 OK | gap ≤ 5% of revenue |

## Read the reconciliation

Classify each add-back:
- **Usually fair**: genuinely one-off items (a disposal gain or loss, one lawsuit), non-cash amortisation of acquired intangibles.
- **Question it**: stock-based compensation (it is a real cost to shareholders), "restructuring" that recurs every year, customer acquisition or marketing costs (Groupon), rent or core operating costs (WeWork).

Also check: is the adjusted measure defined the same way every year? Did the company drop or rename it after criticism?
