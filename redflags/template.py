"""Write the blank Excel template that small firms fill in."""
from __future__ import annotations

from .model import FIELDS


def write_template(path: str, years=("2022", "2023", "2024")) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill

    wb = Workbook()
    ws = wb.active
    ws.title = "Financials"
    ws.append(["company", "Your Company Ltd"])
    ws.append(["currency", "BDT"])
    ws.append([])
    ws.append(["Line item", *years, "What to enter"])
    for c in ws[4]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1F3A5F")
    for key, desc in FIELDS.items():
        ws.append([key, None, None, None, desc])
    ws.column_dimensions["A"].width = 28
    for col in "BCD":
        ws.column_dimensions[col].width = 16
    ws.column_dimensions["E"].width = 60

    h = wb.create_sheet("How to fill")
    for line in [
        "Copy the numbers from the audited annual accounts, one column per financial year.",
        "Use the same unit everywhere (e.g. BDT, or BDT in thousands). Losses and outflows are negative.",
        "You can add more year columns. Leave a cell empty if the number is not in the accounts.",
        "Minimum for most checks: revenue, net_income, cfo, receivables, total_assets.",
        "The Beneish M-score also needs cogs, current_assets, ppe_net (and ideally sga, depreciation,",
        "current_liabilities, long_term_debt). adjusted_profit is only for companies that publish one.",
        "Labels like 'Turnover', 'Trade receivables' or 'Profit after tax' are also understood.",
    ]:
        h.append([line])
    h.column_dimensions["A"].width = 110
    wb.save(path)
