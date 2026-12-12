---
name: red-flag-screen
description: Screen a company's financial statements for accounting red flags (profit vs cash, receivables vs sales, adjusted vs official profit, Beneish M-score, footnotes). Use for a US ticker, an annual report, or an Excel/CSV of statements.
---

# Accounting red-flag screen

Run the full screen from the Ruled Margin video "How companies bend profit": five checks that tell a reader **where to look**, the way an auditor's analytical review does.

This is a **screen, not a fraud detector**. Never tell the user a company "is committing fraud" or "is cooking the books", and never give buy/sell advice. Say "this pattern needs an explanation" and list the questions to ask.

## 1. Get the numbers

Pick the first source that fits:

| Situation | Command |
|---|---|
| US-listed company (files with the SEC) | `python -m redflags screen --ticker COST` |
| Statements in Excel/CSV (any country, any currency) | `python -m redflags screen --file statements.xlsx` |
| Only a PDF annual report | Read the income statement, balance sheet and cash flow statement from the PDF, fill `templates/financials_template.xlsx` (or a CSV in the same layout), then run with `--file` |

Setup, once: `pip install git+https://github.com/Ezio1305/accounting-red-flags` (or `pip install -e .` inside a clone). SEC data needs a contact in the User-Agent: `SEC_USER_AGENT="AppName name@example.com"`. Ask the user for the e-mail; never invent one.

Useful options: `--years 5`, `--notes annual_report.pdf` (adds the footnote scan), `--adjusted 2024=1500000` (the company's own adjusted profit or EBITDA, from its earnings release), `--json`, `--out report.md`.

Not suitable: banks, insurers and other financial companies (their balance sheets break these ratios), and companies with fewer than two years of statements. Say so instead of running.

## 2. Read the result

Statuses per check: 🟢 OK, 🟡 WATCH, 🔴 FLAG, ⚪ N/A (not enough data). The overall line counts flags.

Then go through each non-OK check using its own skill for the reasoning:

- `cash-vs-profit`: profit that does not become cash
- `receivables-vs-sales`: customers owing more and more
- `adjusted-vs-official-profit`: the company's own profit measure vs the audited one
- `beneish-m-score`: 8-ratio manipulation probability model
- `footnote-scan`: where debts, side deals and estimates are disclosed

## 3. Check for innocent explanations before writing anything

For every flag, look for the ordinary reason first: an acquisition (receivables and assets jump), a new long-payment-term customer, rapid growth, seasonality, a change of fiscal year-end, a new accounting standard (ASC 606 / IFRS 15 in 2018, leases ASC 842 / IFRS 16 in 2019), a one-off tax or legal payment in operating cash flow. Read the cash-flow statement and the notes for the year that flags.

## 4. Write the answer

1. One-line overall verdict in plain words.
2. A table: check, result, the number that drove it.
3. For each WATCH/FLAG: what moved, the likely innocent explanations, and 2–3 questions to ask management or the auditor.
4. What was not checked (missing data, financial company, adjusted figure not given).
5. This line, always: *Automated screen of published numbers. Not an audit, not an accusation and not investment advice.*

Keep numbers in the company's currency and say which years were used.
