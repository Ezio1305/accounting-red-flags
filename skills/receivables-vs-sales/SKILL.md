---
name: receivables-vs-sales
description: Check whether trade receivables grow much faster than sales, and how days sales outstanding (DSO) move. Use to spot revenue booked early, channel stuffing or sales nobody will pay for.
---

# Check 2: Receivables vs sales growth

If customers owe the company much more each year while sales grow slowly, revenue may have been recognised before it was earned, sold to customers who cannot pay, or pushed into distributors (channel stuffing).

## Compute (each consecutive year pair)

- Sales growth = revenue_t / revenue_t−1 − 1
- Receivables growth = receivables_t / receivables_t−1 − 1
- **DSO** = receivables / revenue × 365, and its change in days

## Thresholds used

| Result | Rule |
|---|---|
| 🔴 FLAG | receivables growth exceeds sales growth by > 25 points **and** DSO up > 10 days |
| 🟡 WATCH | gap > 10 points **and** DSO up > 5 days |
| 🟢 OK | otherwise |

Status uses the worst of the last two years.

## Innocent reasons

An acquisition near year-end (its receivables arrive with only part-year sales); a new large customer on longer terms (government, export); year-end timing (a big December sale); a change in how receivables are presented. Check the notes and the segment data.

## Questions to ask

- Who are the largest debtors and how old are the balances (ageing table)?
- Did payment terms change? Any bill-and-hold or extended-terms sales?
- How much was written off, and did the bad-debt allowance keep pace?
- Are there "unbilled receivables" or "contract assets" growing alongside?
