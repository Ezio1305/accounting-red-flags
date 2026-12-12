---
name: footnote-scan
description: Scan an annual report, 10-K or audit report for footnote disclosures where risk hides (related parties, off-balance-sheet entities, auditor issues, cash held in trust, estimate changes). Use with a PDF, HTML or text filing.
---

# Check 5: Read the notes

"Debts, side deals and big estimates live in the footnotes, not the headline." Enron's side companies (Chewco, LJM, Raptor) were disclosed, briefly, as related-party transactions. Wirecard's €1.9bn was said to sit in trust accounts, and the auditor eventually refused to sign.

## Run the scan

`python -m redflags notes annual_report.pdf` (PDF, HTML or .txt) lists every hit with context. `--json` gives structured output. Or add `--notes file` to `screen` to include it in the full report.

Categories and weights (3 = serious on its own):
- **Auditor / controls**: material weakness (3), going concern (3), restatement (3), auditor change (2), qualified opinion / emphasis of matter (2)
- **Off-balance-sheet**: variable interest / special purpose entities (3), off-balance-sheet arrangements, guarantees of others' debt
- **Related parties** (3): deals with directors, officers or their companies
- **Revenue recognition**: bill-and-hold, mark-to-market/model, percentage-of-completion, unbilled receivables, extended payment terms
- **Receivables / cash**: factoring or supply-chain finance, cash in trust or escrow (3), restricted cash
- **Estimates**: changes in estimates or accounting policy, useful lives, capitalised costs, impairment
- **Non-GAAP** and **Legal / regulatory** (investigations, whistleblowers, class actions)

## Then actually read

A hit is a place to read, not a finding: almost every large company mentions related parties and impairment. For each high-weight hit, read the whole note and answer:

1. How big is it compared with revenue, profit or equity?
2. Is it new this year, or larger than last year? (Scan last year's report too and compare.)
3. Who is on the other side? Can a third party confirm it (a bank, a customer, a registry)?
4. Did the auditor's report mention it as a key audit matter?

Report only what the notes actually say, with the note number and page. Never call it fraud.
