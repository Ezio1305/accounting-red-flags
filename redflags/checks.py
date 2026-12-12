"""The red-flag checks.

Each check returns a CheckResult with a status:
  OK     nothing unusual in this check
  WATCH  worth a closer look
  FLAG   a pattern that often comes before restatements; ask questions
  N/A    not enough data

None of these prove anything. They are screens that tell a reader where to
look, the same way an auditor's analytical review does.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .model import Financials

RANK = {"N/A": 0, "OK": 1, "WATCH": 2, "FLAG": 3}


@dataclass
class CheckResult:
    check: str
    title: str
    status: str
    summary: str
    rows: list[dict] = field(default_factory=list)
    explain: str = ""


def _div(a, b):
    if a is None or b is None or b == 0:
        return None
    return a / b


def _growth(cur, prev):
    if cur is None or prev is None or prev == 0:
        return None
    return (cur - prev) / abs(prev)


def _worst(statuses):
    return max(statuses, key=lambda s: RANK[s]) if statuses else "N/A"


# ---------------------------------------------------------------- check 1
def cash_vs_profit(f: Financials) -> CheckResult:
    """Profit that does not turn into operating cash flow."""
    rows, statuses = [], []
    ys = f.sorted_years()
    for i, y in enumerate(ys):
        ni, cfo, ta = f.get(y, "net_income"), f.get(y, "cfo"), f.get(y, "total_assets")
        if ni is None or cfo is None:
            continue
        prev_ta = f.get(ys[i - 1], "total_assets") if i else None
        avg_ta = (ta + prev_ta) / 2 if ta and prev_ta else ta
        conv = _div(cfo, ni) if ni > 0 else None
        accruals = _div(ni - cfo, avg_ta)
        if ni > 0 and cfo < 0:
            s = "FLAG"
        elif conv is not None and conv < 0.5:
            s = "FLAG"
        elif conv is not None and conv < 0.8:
            s = "WATCH"
        elif accruals is not None and accruals > 0.10:
            s = "WATCH"
        else:
            s = "OK"
        statuses.append(s)
        rows.append({"year": y, "net_income": ni, "cfo": cfo,
                     "cash_conversion": conv, "accruals_ratio": accruals, "status": s})

    if not rows:
        return CheckResult("cash_vs_profit", "Profit vs operating cash flow", "N/A",
                           "Needs net income and operating cash flow.")

    # Trend test: profit up, cash down, over the whole window.
    trend = ""
    if len(rows) >= 3:
        ni0, ni1 = rows[0]["net_income"], rows[-1]["net_income"]
        c0, c1 = rows[0]["cfo"], rows[-1]["cfo"]
        if ni1 > ni0 and c1 < c0:
            trend = (f" Over {rows[0]['year']}-{rows[-1]['year']} profit rose "
                     f"while operating cash flow fell.")
            statuses.append("FLAG")
    tot_ni = sum(r["net_income"] for r in rows)
    tot_cfo = sum(r["cfo"] for r in rows)
    cum = _div(tot_cfo, tot_ni) if tot_ni > 0 else None
    # Judge the overall status on the latest 2 years + trend, not ancient history.
    status = _worst(statuses[-2:] + (["FLAG"] if trend else []))
    cum_txt = f"Cumulative cash conversion {cum:.2f}x." if cum is not None else ""
    return CheckResult(
        "cash_vs_profit", "Profit vs operating cash flow", status,
        f"{cum_txt}{trend}".strip() or "See table.", rows,
        "Cash conversion = operating cash flow / net income. Healthy businesses "
        "usually sit near or above 1.0x over several years. Profit that keeps "
        "rising while cash does not follow is the first check in the video: "
        "it is where Enron-style 'book the future today' accounting shows up.")


# ---------------------------------------------------------------- check 2
def receivables_vs_sales(f: Financials) -> CheckResult:
    """Receivables growing much faster than sales (channel stuffing, fake sales)."""
    rows, statuses = [], []
    for p, c in f.pairs():
        rev_c, rev_p = f.get(c, "revenue"), f.get(p, "revenue")
        ar_c, ar_p = f.get(c, "receivables"), f.get(p, "receivables")
        if None in (rev_c, rev_p, ar_c, ar_p) or not rev_c or not rev_p:
            continue
        g_rev, g_ar = _growth(rev_c, rev_p), _growth(ar_c, ar_p)
        dso_c, dso_p = ar_c / rev_c * 365, ar_p / rev_p * 365
        gap = None if g_ar is None or g_rev is None else g_ar - g_rev
        if gap is not None and gap > 0.25 and dso_c - dso_p > 10:
            s = "FLAG"
        elif gap is not None and gap > 0.10 and dso_c - dso_p > 5:
            s = "WATCH"
        else:
            s = "OK"
        statuses.append(s)
        rows.append({"year": c, "sales_growth": g_rev, "receivables_growth": g_ar,
                     "dso_days": dso_c, "dso_change_days": dso_c - dso_p, "status": s})
    if not rows:
        return CheckResult("receivables_vs_sales", "Receivables vs sales growth", "N/A",
                           "Needs revenue and receivables for at least two years.")
    last = rows[-1]
    return CheckResult(
        "receivables_vs_sales", "Receivables vs sales growth", _worst(statuses[-2:]),
        f"Latest year: sales {last['sales_growth']:+.0%}, receivables "
        f"{last['receivables_growth']:+.0%}, days sales outstanding "
        f"{last['dso_days']:.0f} ({last['dso_change_days']:+.0f} days).", rows,
        "If customers owe much more while sales grow slowly, revenue may have "
        "been booked before it was earned (or before anyone will pay it).")


# ---------------------------------------------------------------- check 3
def adjusted_vs_gaap(f: Financials) -> CheckResult:
    """Gap between the company's own 'adjusted' profit and the official number."""
    rows, statuses = [], []
    for y in f.sorted_years():
        adj = f.get(y, "adjusted_profit")
        gaap = f.get(y, "gaap_profit_for_adjusted")
        if gaap is None:
            gaap = f.get(y, "net_income")
        if adj is None or gaap is None:
            continue
        gap = adj - gaap
        rev = f.get(y, "revenue")
        gap_rev = _div(gap, rev)
        if adj > 0 and gaap < 0:
            s = "FLAG"  # adjusted profit, official loss: Groupon ACSOI, WeWork
        elif gap_rev is not None and gap_rev > 0.15:
            s = "FLAG"
        elif gap_rev is not None and gap_rev > 0.05:
            s = "WATCH"
        else:
            s = "OK"
        statuses.append(s)
        rows.append({"year": y, "adjusted": adj, "official": gaap, "gap": gap,
                     "gap_pct_revenue": gap_rev, "status": s})
    if not rows:
        return CheckResult(
            "adjusted_vs_gaap", "Adjusted vs official profit", "N/A",
            "No adjusted figure given. Add the company's 'adjusted' profit/EBITDA "
            "from its press release or investor deck (column adjusted_profit).",
            explain="Adjusted numbers are not in the audited statements, so they "
                    "must be read from earnings releases.")
    last = rows[-1]
    return CheckResult(
        "adjusted_vs_gaap", "Adjusted vs official profit", _worst(statuses),
        f"Latest: adjusted {last['adjusted']:,.0f} vs official {last['official']:,.0f}.",
        rows,
        "Adjusted metrics are legal, but the gap is the cost the company would "
        "rather you ignore. Adjusted profit with an official loss is the "
        "Groupon (ACSOI, 2011) and WeWork (community-adjusted EBITDA) pattern.")


# ---------------------------------------------------------------- check 4
BENEISH_W = {"const": -4.84, "DSRI": 0.920, "GMI": 0.528, "AQI": 0.404, "SGI": 0.892,
             "DEPI": 0.115, "SGAI": -0.172, "TATA": 4.679, "LVGI": -0.327}
BENEISH_FLAG = -1.78   # Beneish (1999) 8-variable cut-off
BENEISH_WATCH = -2.22  # commonly used, more cautious cut-off


def beneish_components(f: Financials, p: str, c: str):
    g = lambda y, k: f.get(y, k)
    need = ["revenue", "cogs", "receivables", "current_assets", "ppe_net",
            "total_assets", "net_income", "cfo"]
    if any(g(y, k) is None for y in (p, c) for k in need):
        return None, [k for k in need if g(p, k) is None or g(c, k) is None]
    sec = lambda y: g(y, "securities") or 0.0
    dep = lambda y: g(y, "depreciation")
    sga = lambda y: g(y, "sga")
    debt = lambda y: (g(y, "current_liabilities") or 0.0) + (g(y, "long_term_debt") or 0.0)
    S, R = (lambda y: g(y, "revenue")), (lambda y: g(y, "receivables"))
    gm = lambda y: (S(y) - g(y, "cogs")) / S(y)
    aq = lambda y: 1 - (g(y, "current_assets") + g(y, "ppe_net") + sec(y)) / g(y, "total_assets")
    comps, assumed = {}, []
    comps["DSRI"] = _div(R(c) / S(c), R(p) / S(p))
    comps["GMI"] = _div(gm(p), gm(c))
    comps["AQI"] = _div(aq(c), aq(p))
    comps["SGI"] = _div(S(c), S(p))
    if dep(c) is not None and dep(p) is not None:
        rate = lambda y: dep(y) / (dep(y) + g(y, "ppe_net"))
        comps["DEPI"] = _div(rate(p), rate(c))
    else:
        comps["DEPI"] = None
    if sga(c) is not None and sga(p) is not None:
        comps["SGAI"] = _div(sga(c) / S(c), sga(p) / S(p))
    else:
        comps["SGAI"] = None
    if g(c, "current_liabilities") is not None and g(p, "current_liabilities") is not None:
        comps["LVGI"] = _div(debt(c) / g(c, "total_assets"), debt(p) / g(p, "total_assets"))
    else:
        comps["LVGI"] = None
    comps["TATA"] = (g(c, "net_income") - g(c, "cfo")) / g(c, "total_assets")
    for k, v in comps.items():
        if v is None:
            comps[k] = 1.0  # missing data: treat this ratio as neutral
            assumed.append(k)
    m = BENEISH_W["const"] + sum(BENEISH_W[k] * v for k, v in comps.items())
    return {"m_score": m, **comps, "assumed_neutral": assumed}, []


def beneish_m_score(f: Financials) -> CheckResult:
    rows, statuses, missing = [], [], set()
    for p, c in f.pairs():
        res, miss = beneish_components(f, p, c)
        if res is None:
            missing.update(miss)
            continue
        m = res["m_score"]
        s = "FLAG" if m > BENEISH_FLAG else "WATCH" if m > BENEISH_WATCH else "OK"
        statuses.append(s)
        rows.append({"year": c, **res, "status": s})
    if not rows:
        return CheckResult("beneish_m_score", "Beneish M-score", "N/A",
                           "Needs two years of: " + ", ".join(sorted(missing)))
    last = rows[-1]
    drivers = sorted(((k, last[k]) for k in ("DSRI", "GMI", "AQI", "SGI", "TATA")),
                     key=lambda kv: -abs(kv[1] - (0 if kv[0] == "TATA" else 1)))[:2]
    return CheckResult(
        "beneish_m_score", "Beneish M-score", statuses[-1],
        f"Latest M-score {last['m_score']:.2f} (flag above {BENEISH_FLAG}, "
        f"watch above {BENEISH_WATCH}). Biggest movers: "
        + ", ".join(f"{k} {v:.2f}" for k, v in drivers) + ".",
        rows,
        "An 8-ratio model (Beneish, 1999) built from companies later caught "
        "manipulating earnings. It is a probability screen with many false "
        "positives, especially for fast-growing companies, banks and insurers "
        "(do not use it for financial companies).")


ALL_CHECKS = [cash_vs_profit, receivables_vs_sales, adjusted_vs_gaap, beneish_m_score]


def run_all(f: Financials) -> list[CheckResult]:
    return [c(f) for c in ALL_CHECKS]
