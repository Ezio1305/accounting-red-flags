"""Turn check results into a Markdown report (and JSON)."""
from __future__ import annotations

import json
from datetime import date

from .checks import RANK, CheckResult
from .model import Financials

ICON = {"OK": "🟢 OK", "WATCH": "🟡 WATCH", "FLAG": "🔴 FLAG", "N/A": "⚪ N/A"}

DISCLAIMER = (
    "_This is an automated screen of published numbers, not an audit, not an "
    "accusation of fraud and not investment advice. Red flags have innocent "
    "explanations surprisingly often (fast growth, acquisitions, seasonality, "
    "accounting-standard changes). Treat each flag as a question to ask, and "
    "check the original filings before drawing any conclusion._")


def _fmt(v):
    if v is None:
        return "–"
    if isinstance(v, list):
        return ", ".join(v) or "–"
    if isinstance(v, str):
        return v
    if abs(v) >= 1000:
        return f"{v:,.0f}"
    return f"{v:.2f}"


def _table(rows: list[dict]) -> str:
    if not rows:
        return ""
    cols = [c for c in rows[0] if c != "assumed_neutral"] + (
        ["assumed_neutral"] if "assumed_neutral" in rows[0] else [])
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        out.append("| " + " | ".join(ICON.get(r[c], _fmt(r[c])) if c == "status"
                                     else _fmt(r.get(c)) for c in cols) + " |")
    return "\n".join(out)


def overall(results: list[CheckResult]) -> str:
    flags = sum(r.status == "FLAG" for r in results)
    watches = sum(r.status == "WATCH" for r in results)
    if flags >= 2:
        return "HIGH: several checks flag. Read the notes and ask management questions before relying on these numbers."
    if flags == 1 or watches >= 2:
        return "ELEVATED: at least one pattern needs an explanation."
    if all(r.status == "N/A" for r in results):
        return "UNKNOWN: not enough data."
    return "LOW: no strong red-flag pattern in the numbers screened."


def to_markdown(f: Financials, results: list[CheckResult], footnotes: dict | None = None) -> str:
    md = [f"# Red-flag screen: {f.name}", "",
          f"Source: {f.source}  ",
          f"Currency: {f.currency} · Years: {', '.join(f.sorted_years())} · Run: {date.today()}", "",
          f"**Overall: {overall(results)}**", "",
          "| Check | Result | Summary |", "|---|---|---|"]
    for r in results:
        md.append(f"| {r.title} | {ICON[r.status]} | {r.summary} |")
    if footnotes is not None:
        cats = footnotes["by_category"]
        md.append(f"| Footnote scan | {'🟡 READ' if cats else '🟢 OK'} | "
                  f"{len(footnotes['hits'])} passages in {len(cats)} categories to read |")
    md += ["", DISCLAIMER, ""]
    for r in results:
        md += [f"## {r.title}: {ICON[r.status]}", "", r.summary, ""]
        if r.explain:
            md += [f"> {r.explain}", ""]
        t = _table(r.rows)
        if t:
            md += [t, ""]
    if footnotes is not None:
        md += ["## Footnote scan", "",
               "Where to read first. A hit is not a problem by itself; it is where "
               "debts, side deals and big estimates are described.", ""]
        for cat, d in sorted(footnotes["by_category"].items(), key=lambda kv: -kv[1]["score"]):
            md.append(f"- **{cat}** ({d['hits']} hits): {', '.join(d['terms'])}")
        md.append("")
        for h in sorted(footnotes["hits"], key=lambda h: -h["weight"])[:15]:
            md += [f"**{h['category']} · “{h['term']}”**", "", f"> {h['context']}", ""]
    return "\n".join(md)


def to_json(f: Financials, results: list[CheckResult], footnotes: dict | None = None) -> str:
    return json.dumps({
        "company": f.name, "currency": f.currency, "source": f.source,
        "years": f.years, "overall": overall(results),
        "checks": [r.__dict__ for r in results],
        "footnotes": footnotes,
    }, indent=2, default=str)


__all__ = ["to_markdown", "to_json", "overall", "RANK"]
