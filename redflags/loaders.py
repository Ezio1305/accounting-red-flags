"""Load financials from a spreadsheet (Excel/CSV) or a JSON file.

Spreadsheet layout (see templates/financials_template.xlsx):

    | Line item        | 2022 | 2023 | 2024 |
    | revenue          | ...  | ...  | ...  |
    | net_income       | ...  | ...  | ...  |

The first column holds line items: either the canonical key (``revenue``) or a
common label ("Net sales", "Trade receivables", "Profit after tax"...).
Optional rows ``company`` and ``currency`` set the name and currency.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from .model import FIELDS, Financials

ALIASES = {
    "revenue": ["revenue", "revenues", "net sales", "sales", "turnover", "total revenue",
                "net revenue", "revenue from operations"],
    "cogs": ["cost of goods sold", "cost of sales", "cost of revenue", "cogs"],
    "sga": ["sga", "sg&a", "selling general and administrative", "selling, general & administrative",
            "administrative and selling expenses", "operating expenses (sga)"],
    "depreciation": ["depreciation", "depreciation and amortisation", "depreciation and amortization",
                     "d&a"],
    "net_income": ["net income", "net profit", "profit after tax", "pat", "profit for the year",
                   "net profit after tax"],
    "cfo": ["cfo", "operating cash flow", "cash from operations", "net cash from operating activities",
            "net cash generated from operating activities", "net cash provided by operating activities"],
    "receivables": ["receivables", "accounts receivable", "trade receivables", "trade and other receivables",
                    "trade debtors", "debtors"],
    "inventory": ["inventory", "inventories", "stock"],
    "current_assets": ["current assets", "total current assets"],
    "ppe_net": ["ppe", "ppe net", "property plant and equipment", "property, plant and equipment",
                "fixed assets", "net fixed assets"],
    "securities": ["securities", "investments", "long-term investments", "long term investments"],
    "total_assets": ["total assets", "assets"],
    "current_liabilities": ["current liabilities", "total current liabilities"],
    "long_term_debt": ["long term debt", "long-term debt", "long term borrowings", "long-term borrowings",
                       "non-current borrowings"],
    "adjusted_profit": ["adjusted profit", "adjusted ebitda", "adjusted earnings", "adjusted net income",
                        "adjusted_profit"],
    "gaap_profit_for_adjusted": ["gaap profit", "official profit", "gaap_profit_for_adjusted",
                                 "reported profit"],
}


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9&]+", " ", str(s).lower()).strip()


_LOOKUP = {_norm(k): k for k in FIELDS}
for key, names in ALIASES.items():
    for n in names:
        _LOOKUP[_norm(n)] = key


def _to_number(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return None if v != v else float(v)  # NaN -> None
    s = str(v).strip().replace(",", "")
    if not s or s in {"-", "—", "n/a", "N/A"}:
        return None
    neg = s.startswith("(") and s.endswith(")")
    s = s.strip("()")
    try:
        x = float(s)
    except ValueError:
        return None
    return -x if neg else x


def load_table(path: str | Path, sheet=0) -> Financials:
    import pandas as pd

    path = Path(path)
    if path.suffix.lower() in (".csv", ".txt"):
        import csv
        with open(path, newline="", encoding="utf-8-sig") as fh:
            rows = list(csv.reader(fh))
        width = max(len(r) for r in rows)
        df = pd.DataFrame([r + [None] * (width - len(r)) for r in rows], dtype=object)
        df = df.replace("", None)
    else:
        df = pd.read_excel(path, sheet_name=sheet, header=None, dtype=object)
    df = df.dropna(how="all").dropna(axis=1, how="all").reset_index(drop=True)

    name, currency = path.stem, ""
    header_row = None
    for i, row in df.iterrows():
        label = _norm(row.iloc[0]) if row.iloc[0] is not None else ""
        if label in ("company", "company name", "name") and row.iloc[1] is not None:
            name = str(row.iloc[1]).strip()
        elif label == "currency" and row.iloc[1] is not None:
            currency = str(row.iloc[1]).strip()
        elif header_row is None and sum(
                bool(re.search(r"(19|20)\d\d", str(x))) for x in row.iloc[1:]) >= 2:
            header_row = i
    if header_row is None:
        raise ValueError("Could not find a header row with at least two years (e.g. 2023, 2024).")

    years = [re.search(r"(19|20)\d\d(-\d\d)?", str(x)) for x in df.iloc[header_row, 1:]]
    out = Financials(name=name, currency=currency or "local currency", source=str(path))
    unknown = []
    for _, row in df.iloc[header_row + 1:].iterrows():
        key = _LOOKUP.get(_norm(row.iloc[0]))
        if key is None:
            if row.iloc[0] is not None and str(row.iloc[0]).strip():
                unknown.append(str(row.iloc[0]))
            continue
        for ym, val in zip(years, row.iloc[1:]):
            if ym is None:
                continue
            num = _to_number(val)
            if num is not None:
                out.years.setdefault(ym.group(0), {})[key] = num
    out.unknown_rows = unknown  # type: ignore[attr-defined]
    return out


def load_json(path: str | Path) -> Financials:
    d = json.loads(Path(path).read_text())
    return Financials(name=d.get("name", Path(path).stem), currency=d.get("currency", "USD"),
                      source=d.get("source", str(path)), years=d["years"])


def save_json(f: Financials, path: str | Path) -> None:
    Path(path).write_text(json.dumps({"name": f.name, "currency": f.currency,
                                      "source": f.source, "years": f.years}, indent=2))


def load_any(path: str | Path) -> Financials:
    suf = Path(path).suffix.lower()
    if suf == ".json":
        return load_json(path)
    return load_table(path)
