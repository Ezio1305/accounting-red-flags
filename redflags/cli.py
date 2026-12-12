"""Command line: python -m redflags ...

  python -m redflags screen --ticker AAPL
  python -m redflags screen --file my_company.xlsx --notes annual_report.pdf
  python -m redflags notes annual_report.pdf
  python -m redflags fetch --ticker AAPL --out aapl.json
  python -m redflags template --out financials_template.xlsx
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import checks, footnotes, loaders, report


def _load(args):
    if args.ticker:
        from . import edgar
        return edgar.fetch(args.ticker, years=args.years)
    if args.file:
        return loaders.load_any(args.file)
    raise SystemExit("Give --ticker (US-listed) or --file (Excel/CSV/JSON).")


def _apply_adjusted(fin, pairs):
    for item in pairs or []:
        year, _, val = item.partition("=")
        fin.years.setdefault(year, {})["adjusted_profit"] = float(val.replace(",", ""))


def cmd_screen(args):
    fin = _load(args)
    _apply_adjusted(fin, args.adjusted)
    results = checks.run_all(fin)
    notes = footnotes.scan(footnotes.load_text(args.notes)) if args.notes else None
    text = report.to_json(fin, results, notes) if args.json else report.to_markdown(fin, results, notes)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"Wrote {args.out}")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(text)


def cmd_fetch(args):
    fin = _load(args)
    loaders.save_json(fin, args.out)
    print(f"Wrote {args.out} ({', '.join(fin.sorted_years())})")


def cmd_notes(args):
    res = footnotes.scan(footnotes.load_text(args.path))
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(res, indent=2) if args.json else
          "\n".join(f"[{h['category']}] {h['term']}: {h['context']}" for h in res["hits"]))


def cmd_template(args):
    from .template import write_template
    write_template(args.out)
    print(f"Wrote {args.out}")


def main(argv=None):
    p = argparse.ArgumentParser(prog="redflags", description="Accounting red-flag screener")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("screen", help="run all checks and print a report")
    s.add_argument("--ticker"), s.add_argument("--file"), s.add_argument("--notes")
    s.add_argument("--years", type=int, default=5)
    s.add_argument("--adjusted", nargs="*", metavar="YEAR=VALUE",
                   help="company's adjusted profit/EBITDA, e.g. 2024=1500000")
    s.add_argument("--json", action="store_true"), s.add_argument("--out")
    s.set_defaults(func=cmd_screen)

    f = sub.add_parser("fetch", help="download SEC data to JSON")
    f.add_argument("--ticker", required=True), f.add_argument("--years", type=int, default=5)
    f.add_argument("--out", required=True), f.set_defaults(func=cmd_fetch, file=None)

    n = sub.add_parser("notes", help="scan an annual report for footnote red flags")
    n.add_argument("path"), n.add_argument("--json", action="store_true")
    n.set_defaults(func=cmd_notes)

    t = sub.add_parser("template", help="write a blank Excel template")
    t.add_argument("--out", default="financials_template.xlsx"), t.set_defaults(func=cmd_template)

    args = p.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
