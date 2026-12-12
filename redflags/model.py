"""Common data model: one dict of line items per fiscal year.

Every loader (SEC EDGAR, Excel/CSV, JSON) produces a `Financials` object so
that every check works the same way whatever the source.
"""
from __future__ import annotations

from dataclasses import dataclass, field

# Canonical line items. Values are in one currency unit per company
# (USD for EDGAR, BDT or anything else for a spreadsheet). Ratios only.
FIELDS = {
    "revenue": "Revenue / net sales",
    "cogs": "Cost of goods sold / cost of revenue",
    "sga": "Selling, general & administrative expense",
    "depreciation": "Depreciation & amortisation expense",
    "net_income": "Net income (profit after tax)",
    "cfo": "Net cash from operating activities",
    "receivables": "Trade / accounts receivable (net)",
    "inventory": "Inventory",
    "current_assets": "Total current assets",
    "ppe_net": "Property, plant & equipment (net)",
    "securities": "Long-term investments / securities",
    "total_assets": "Total assets",
    "current_liabilities": "Total current liabilities",
    "long_term_debt": "Long-term debt (non-current)",
    "adjusted_profit": "Company's own 'adjusted' profit or EBITDA (optional)",
    "gaap_profit_for_adjusted": "Official profit the adjusted figure is compared to (optional)",
}


@dataclass
class Financials:
    name: str
    currency: str = "USD"
    source: str = ""
    # {fiscal_year_label: {field: value}}
    years: dict[str, dict[str, float]] = field(default_factory=dict)
    period_ends: dict[str, str] = field(default_factory=dict)

    def sorted_years(self) -> list[str]:
        return sorted(self.years)

    def get(self, year: str, key: str):
        v = self.years.get(year, {}).get(key)
        return None if v is None else float(v)

    def pairs(self):
        """Consecutive (previous, current) year pairs, oldest first."""
        ys = self.sorted_years()
        return list(zip(ys, ys[1:]))
