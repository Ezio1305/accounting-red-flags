# Accounting Red Flags

**A free, open-source screener that shows where a company's accounts need a closer look**, plus a set of Claude skills that explain every result in plain words.

It turns the three checks from the Ruled Margin video *How companies bend profit* (Enron, Groupon, WeWork, Wirecard) into code, and adds two standard forensic-accounting screens:

| # | Check | What it catches | Skill |
|---|---|---|---|
| 1 | Profit vs operating cash flow | Profit that never turns into cash | [`cash-vs-profit`](skills/cash-vs-profit/SKILL.md) |
| 2 | Receivables vs sales growth | Customers owing more and more; sales booked early | [`receivables-vs-sales`](skills/receivables-vs-sales/SKILL.md) |
| 3 | Adjusted vs official profit | "Adjusted" profit hiding an official loss | [`adjusted-vs-official-profit`](skills/adjusted-vs-official-profit/SKILL.md) |
| 4 | Beneish M-score | 8-ratio earnings-manipulation probability model | [`beneish-m-score`](skills/beneish-m-score/SKILL.md) |
| 5 | Footnote scan | Related parties, off-balance-sheet entities, auditor issues, cash in trust | [`footnote-scan`](skills/footnote-scan/SKILL.md) |

[`red-flag-screen`](skills/red-flag-screen/SKILL.md) runs everything and writes the report.

> **This is a screen, not a fraud detector.** It flags patterns that deserve questions, the way an auditor's analytical review does. Flags often have innocent explanations (growth, acquisitions, new accounting standards). Nothing here is an audit, an accusation, or investment advice.

## Quick start

```bash
pip install "accounting-red-flags[pdf] @ git+https://github.com/Ezio1305/accounting-red-flags"

# Any company, any country: fill in the Excel template
redflags template --out my_company.xlsx
redflags screen --file my_company.xlsx

# US-listed companies: free data straight from SEC EDGAR (no API key)
export SEC_USER_AGENT="YourApp you@example.com"     # SEC asks for a contact
redflags screen --ticker COST --years 5

# Add the footnote scan and a company's own "adjusted" profit
redflags screen --file my_company.xlsx --notes annual_report.pdf --adjusted 2024=32000
```

`python -m redflags ...` works the same if the `redflags` command is not on your PATH. Add `--json` for machine-readable output or `--out report.md` to save.

Try it on the two fictional examples:

```bash
redflags screen --file examples/steady_traders_ltd.xlsx     # all green
redflags screen --file examples/fast_growth_ltd.xlsx --notes examples/sample_notes.txt   # several flags
```

Sample outputs: [steady_traders_ltd_report.md](examples/steady_traders_ltd_report.md), [fast_growth_ltd_report.md](examples/fast_growth_ltd_report.md).

## Use the skills in Claude

**Claude Code** (plugin):

```
/plugin marketplace add Ezio1305/accounting-red-flags
/plugin install accounting-red-flags@ruled-margin
```

Then ask: *"Screen Costco for accounting red flags"* or *"Run a red-flag screen on this annual report"* and attach the PDF.

**Claude.ai / Claude Desktop**: zip any folder in [`skills/`](skills/) and upload it under Settings → Capabilities → Skills.

## For small firms (Bangladesh and elsewhere)

Most small companies are not on the SEC. Copy the numbers from the audited accounts into [`templates/financials_template.xlsx`](templates/financials_template.xlsx), one column per year, in any currency (BDT is fine). Common labels such as *Turnover*, *Trade receivables*, *Profit after tax* and *Net cash generated from operating activities* are recognised automatically, and bracketed numbers like `(1,200)` are read as negatives.

Minimum data: revenue, net income, operating cash flow, receivables and total assets for two or more years. The M-score also needs cost of sales, current assets and net fixed assets.

## How the thresholds work

| Check | 🟡 WATCH | 🔴 FLAG |
|---|---|---|
| Cash conversion (CFO ÷ net income) | below 0.8x, or accruals > 10% of assets | below 0.5x, negative CFO with a profit, or profit up while CFO falls over 3+ years |
| Receivables vs sales | receivables grow 10+ pts faster and DSO +5 days | 25+ pts faster and DSO +10 days |
| Adjusted vs official | gap 5–15% of revenue | adjusted profit with an official loss, or gap > 15% of revenue |
| Beneish M-score | above −2.22 | above −1.78 |
| Footnotes | lists passages to read, weighted by seriousness | — |

All logic is in [`redflags/checks.py`](redflags/checks.py); the tests in [`tests/`](tests/) pin the formulas (e.g. a perfectly steady company scores exactly −2.48 on the M-score).

## Not suitable for

Banks, insurers and other financial companies; start-ups with under two years of accounts; comparing companies in different currencies (all checks are ratios within one company).

## Roadmap

- [x] Core checks, Excel/CSV/SEC input, Markdown/JSON reports, Claude skills
- [ ] Web app: upload a spreadsheet or pick a ticker, get the report
- [ ] Year-over-year footnote diff (what is new in this year's notes)
- [ ] IFRS filers on EDGAR (20-F), Dhaka Stock Exchange annual reports
- [ ] Industry benchmarks for DSO and cash conversion

## Contributing

Issues and pull requests welcome. Run `pip install -e ".[dev,pdf]"` and `pytest` before opening a PR.

## Credits

Made by [Ruled Margin](https://www.youtube.com/@RuledMarginHQ), a channel about how companies make money. Beneish M-score: M. D. Beneish, "The Detection of Earnings Manipulation", *Financial Analysts Journal*, 1999. Data: [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces).

MIT licence.
