"""Free financial data for US-listed companies from SEC EDGAR (XBRL "company facts").

No API key needed. The SEC asks every automated client to send a User-Agent
that names the app and a contact e-mail, and to stay under 10 requests/second.
Set it once:

    export SEC_USER_AGENT="YourApp your-email@example.com"

Docs: https://www.sec.gov/search-filings/edgar-application-programming-interfaces
"""
from __future__ import annotations

import json
import os
import time
from datetime import date
from pathlib import Path
from urllib.request import Request, urlopen

from .model import Financials

TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
FACTS_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"
ANNUAL_FORMS = {"10-K", "10-K/A", "10-KT", "20-F", "20-F/A", "40-F", "40-F/A"}

# Canonical field -> us-gaap tags in priority order. Tags are merged per year,
# because companies switch tags over time (e.g. SalesRevenueNet -> ASC 606 tags).
TAGS = {
    "revenue": ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues",
                "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet",
                "SalesRevenueGoodsNet"],
    "cogs": ["CostOfGoodsAndServicesSold", "CostOfRevenue", "CostOfGoodsSold",
             "CostOfGoodsAndServiceExcludingDepreciationDepletionAndAmortization"],
    "sga": ["SellingGeneralAndAdministrativeExpense"],
    "depreciation": ["DepreciationDepletionAndAmortization", "DepreciationAndAmortization",
                     "DepreciationAmortizationAndAccretionNet", "Depreciation"],
    "net_income": ["NetIncomeLoss", "ProfitLoss", "NetIncomeLossAvailableToCommonStockholdersBasic"],
    "cfo": ["NetCashProvidedByUsedInOperatingActivities",
            "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"],
    "receivables": ["AccountsReceivableNetCurrent", "ReceivablesNetCurrent",
                    "AccountsNotesAndLoansReceivableNetCurrent"],
    "inventory": ["InventoryNet"],
    "current_assets": ["AssetsCurrent"],
    "ppe_net": ["PropertyPlantAndEquipmentNet",
                "PropertyPlantAndEquipmentAndFinanceLeaseRightOfUseAssetAfterAccumulatedDepreciationAndAmortization"],
    "securities": ["LongTermInvestments", "MarketableSecuritiesNoncurrent",
                   "AvailableForSaleSecuritiesDebtSecuritiesNoncurrent"],
    "total_assets": ["Assets"],
    "current_liabilities": ["LiabilitiesCurrent"],
    "long_term_debt": ["LongTermDebtNoncurrent", "LongTermDebtAndCapitalLeaseObligations"],
}
FLOW_FIELDS = {"revenue", "cogs", "sga", "depreciation", "net_income", "cfo"}

CACHE = Path(os.environ.get("REDFLAGS_CACHE", Path.home() / ".cache" / "redflags"))


def _user_agent() -> str:
    ua = os.environ.get("SEC_USER_AGENT", "").strip()
    if not ua or "@" not in ua:
        raise SystemExit(
            'SEC EDGAR needs a contact in the User-Agent. Run for example:\n'
            '  export SEC_USER_AGENT="RedFlagScreener you@example.com"   (macOS/Linux)\n'
            '  set SEC_USER_AGENT=RedFlagScreener you@example.com        (Windows cmd)')
    return ua


def _get_json(url: str, cache_name: str, max_age_h: float = 24):
    CACHE.mkdir(parents=True, exist_ok=True)
    fp = CACHE / cache_name
    if fp.exists() and time.time() - fp.stat().st_mtime < max_age_h * 3600:
        return json.loads(fp.read_text())
    req = Request(url, headers={"User-Agent": _user_agent(), "Accept-Encoding": "identity"})
    with urlopen(req, timeout=60) as r:
        data = r.read()
    fp.write_bytes(data)
    time.sleep(0.15)  # stay well under the SEC's 10 requests/second
    return json.loads(data)


def lookup_cik(ticker_or_cik: str) -> tuple[int, str]:
    s = ticker_or_cik.strip().upper()
    if s.isdigit():
        return int(s), s
    data = _get_json(TICKERS_URL, "company_tickers.json", max_age_h=24 * 7)
    for row in data.values():
        if row["ticker"].upper() == s:
            return int(row["cik_str"]), row["title"]
    raise SystemExit(f"Ticker {s} not found in SEC's list (US-listed companies only).")


def _days(a: str, b: str) -> int:
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


def parse_facts(facts: dict, years: int = 5) -> Financials:
    gaap = facts.get("facts", {}).get("us-gaap", {})
    ifrs = facts.get("facts", {}).get("ifrs-full", {})
    # {field: {end_date: (filed, value)}}
    found: dict[str, dict[str, float]] = {}
    for fld, tags in TAGS.items():
        per_end: dict[str, tuple[int, str, float]] = {}  # end -> (priority, filed, val)
        for prio, tag in enumerate(tags):
            node = gaap.get(tag)
            if not node:
                continue
            for unit, items in node.get("units", {}).items():
                if unit.upper() not in ("USD",):
                    continue
                for it in items:
                    if it.get("form") not in ANNUAL_FORMS:
                        continue
                    if fld in FLOW_FIELDS:
                        if "start" not in it or not 340 <= _days(it["start"], it["end"]) <= 380:
                            continue
                    elif "start" in it:
                        continue
                    end, filed = it["end"], it.get("filed", "")
                    cur = per_end.get(end)
                    # Prefer higher-priority tag; within a tag, the latest filing (restated).
                    if cur is None or prio < cur[0] or (prio == cur[0] and filed > cur[1]):
                        per_end[end] = (prio, filed, float(it["val"]))
        found[fld] = {e: v[2] for e, v in per_end.items()}

    # Fiscal year ends = period ends of annual revenue or net income.
    ends = sorted(set(found["net_income"]) | set(found["revenue"]))
    ends = ends[-years:]
    name = facts.get("entityName", "")
    fin = Financials(name=name, currency="USD",
                     source=f"SEC EDGAR XBRL company facts, CIK {facts.get('cik')}")
    for end in ends:
        label = f"{end[:4]}"
        if label in fin.years:  # two fiscal year ends in one calendar year (rare)
            label = end
        row = {}
        for fld, by_end in found.items():
            if end in by_end:
                row[fld] = by_end[end]
            else:  # allow a few days' slack on balance-sheet dates
                near = [e for e in by_end if abs(_days(e, end)) <= 7]
                if near:
                    row[fld] = by_end[near[0]]
        fin.years[label] = row
        fin.period_ends[label] = end
    if not fin.years and ifrs:
        fin.source += " (company reports in IFRS: use a spreadsheet instead)"
    return fin


def fetch(ticker_or_cik: str, years: int = 5) -> Financials:
    cik, _ = lookup_cik(ticker_or_cik)
    facts = _get_json(FACTS_URL.format(cik=cik), f"facts_{cik}.json")
    return parse_facts(facts, years=years)
