"""Footnote scan: find the phrases where debts, side deals and big estimates hide.

Works on plain text, HTML or PDF of an annual report / 10-K. It does not judge
anything: it lists where to read, with surrounding context, so a human (or
Claude, using the footnote-scan skill) reads those passages first.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

# (category, weight, regex). Weight 3 = serious on its own, 1 = context.
PATTERNS = [
    ("Auditor / controls", 3, r"material weakness(es)?"),
    ("Auditor / controls", 3, r"going concern"),
    ("Auditor / controls", 3, r"restate(d|ment)"),
    ("Auditor / controls", 2, r"(dismiss(ed)?|change(d)? in|resignation of) (our |the )?(independent )?(registered public accounting firm|auditors?)"),
    ("Auditor / controls", 2, r"qualified opinion|emphasis of matter|disclaimer of opinion"),
    ("Off-balance-sheet", 3, r"variable interest entit(y|ies)|special purpose (entity|vehicle)"),
    ("Off-balance-sheet", 2, r"off-balance[- ]sheet"),
    ("Off-balance-sheet", 2, r"guarantee(s|d)? (of|for) (the )?(debt|obligations|indebtedness)"),
    ("Off-balance-sheet", 1, r"unconsolidated (subsidiar|entit|affiliate)"),
    ("Related parties", 3, r"related[- ]part(y|ies)"),
    ("Related parties", 2, r"(chief executive|chief financial|director|officer)s? .{0,60}(own(s|ed)?|holds?|controls?|interest in)"),
    ("Revenue recognition", 2, r"bill[- ]and[- ]hold"),
    ("Revenue recognition", 2, r"mark[- ]to[- ](market|model)"),
    ("Revenue recognition", 2, r"percentage[- ]of[- ]completion|over time .{0,40}input method"),
    ("Revenue recognition", 1, r"unbilled (receivables|revenue)|contract assets"),
    ("Revenue recognition", 2, r"(extended|longer) payment terms|channel (inventory|partners?) .{0,40}(return|rebate)"),
    ("Receivables / cash", 2, r"factor(ing|ed) (of )?(receivables|accounts)|sale of receivables|supply[- ]chain financ"),
    ("Receivables / cash", 3, r"(trust|escrow) accounts?"),
    ("Receivables / cash", 2, r"restricted cash"),
    ("Estimates", 2, r"change(s)? in (accounting )?estimates?"),
    ("Estimates", 2, r"change(s)? in accounting polic(y|ies)|change in accounting principle"),
    ("Estimates", 1, r"useful li(fe|ves)"),
    ("Estimates", 1, r"capitali[sz]ed (software|development|costs|interest)"),
    ("Estimates", 2, r"impairment"),
    ("Non-GAAP", 1, r"non-gaap|adjusted ebitda|adjusted (net )?(income|earnings|profit)"),
    ("Legal / regulatory", 2, r"(sec|securities and exchange commission|bafin|regulator)\b.{0,60}(investigation|inquiry|subpoena|wells notice)"),
    ("Legal / regulatory", 2, r"class action|whistleblower"),
]
_COMPILED = [(c, w, re.compile(p, re.I)) for c, w, p in PATTERNS]


def load_text(path: str | Path) -> str:
    path = Path(path)
    suf = path.suffix.lower()
    if suf == ".pdf":
        try:
            import pdfplumber
        except ImportError as e:  # pragma: no cover
            raise SystemExit("pip install pdfplumber to read PDFs") from e
        with pdfplumber.open(path) as pdf:
            return "\n".join((p.extract_text() or "") for p in pdf.pages)
    raw = path.read_text(encoding="utf-8", errors="ignore")
    if suf in (".htm", ".html", ".xml") or "<html" in raw[:2000].lower():
        raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
        raw = re.sub(r"(?s)<[^>]+>", " ", raw)
        raw = html.unescape(raw)
    return re.sub(r"[ \t\r\f\v]+", " ", raw)


def scan(text: str, context: int = 160, max_per_pattern: int = 5) -> dict:
    hits = []
    for cat, w, rx in _COMPILED:
        for n, m in enumerate(rx.finditer(text)):
            if n >= max_per_pattern:
                break
            a, b = max(0, m.start() - context), min(len(text), m.end() + context)
            snippet = text[a:b].replace("\n", " ").strip()
            hits.append({"category": cat, "weight": w, "term": m.group(0),
                         "position": m.start(), "context": "..." + snippet + "..."})
    by_cat: dict[str, dict] = {}
    for h in hits:
        d = by_cat.setdefault(h["category"], {"hits": 0, "score": 0, "terms": set()})
        d["hits"] += 1
        d["score"] += h["weight"]
        d["terms"].add(h["term"].lower())
    summary = {k: {**v, "terms": sorted(v["terms"])} for k, v in by_cat.items()}
    return {"hits": hits, "by_category": summary,
            "total_score": sum(h["weight"] for h in hits)}
