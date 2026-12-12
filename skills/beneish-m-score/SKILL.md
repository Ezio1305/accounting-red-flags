---
name: beneish-m-score
description: Calculate and explain the Beneish M-score, an 8-ratio model of the probability that a company manipulated earnings. Use when asked for an M-score or an earnings-manipulation screen.
---

# Check 4: Beneish M-score

Professor Messod Beneish (1999) compared companies later caught manipulating earnings with ordinary companies and found 8 ratios that separated them. The score is a probability screen, not proof.

## Formula (8-variable model)

M = −4.84 + 0.920·DSRI + 0.528·GMI + 0.404·AQI + 0.892·SGI + 0.115·DEPI − 0.172·SGAI + 4.679·TATA − 0.327·LVGI

| Index | Formula (t = this year, t−1 = last year) | High value suggests |
|---|---|---|
| DSRI | (Rec_t/Sales_t) / (Rec_t−1/Sales_t−1) | revenue booked early |
| GMI | GrossMargin_t−1 / GrossMargin_t | worsening margins, pressure to manage |
| AQI | [1 − (CA+PPE+Securities)/TA]_t / same_t−1 | costs capitalised into soft assets |
| SGI | Sales_t / Sales_t−1 | growth pressure |
| DEPI | DepRate_t−1 / DepRate_t, DepRate = Dep/(Dep+PPE) | slower depreciation |
| SGAI | (SGA/Sales)_t / (SGA/Sales)_t−1 | (negative weight) |
| LVGI | [(CL+LTD)/TA]_t / same_t−1 | (negative weight) |
| TATA | (Net income − CFO)_t / TA_t | profit not backed by cash |

A company with every index at 1.0 and zero accruals scores **−2.48**.

## Cut-offs used

- 🔴 FLAG: M > −1.78 (Beneish's original 8-variable cut-off)
- 🟡 WATCH: −2.22 < M ≤ −1.78 (the more cautious cut-off many analysts use)
- 🟢 OK: M ≤ −2.22

`python -m redflags screen ...` returns every index per year. If SG&A, depreciation or liabilities are missing, those indices are set to 1.0 (neutral) and listed under `assumed_neutral`; say so in the answer.

## Interpret honestly

- Explain which 1–2 indices drove the score; that is more useful than the number.
- High SGI and AQI are normal after acquisitions and in fast-growing companies: the model gives many false positives there.
- Do not use for banks, insurers or REITs.
- The model was fitted on US companies from 1982–1992; treat it as a prompt for questions everywhere else.
