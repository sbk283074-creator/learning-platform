#!/usr/bin/env python3
"""Screen every SVG figure for a number the candidate is asked to produce.

WHY THIS EXISTS
---------------
`build.py::question_body_html()` renders the item's `figure` inside the QUESTION
block -- its own docstring says "the question itself (stem + stimulus + figure +
parts), no answer".  The same function feeds the question page, the per-subject
paper, the paper builder and the printable PDF.  So anything a figure says is in
front of the candidate before they answer.

A figure carrying a GIVEN (the mass, the spring constant, the release height, an
axis label, the data table) is doing its job.  A figure carrying a DERIVED value
-- the number the candidate is asked to calculate -- hands them the item.

No gate sees this.  `validate.py` re-derives the item's assertions and they are
all correct, because the mathematics is right.  `difficulty_audit.py` counts the
figure and is satisfied.  `similarity_check.py` compares items with each other,
never a figure with its own answer.  The first wave to look at the rendered PNGs
found three of these by eye; the guard written then lived in a scratch script,
so the class came back in force.

This is a SCREEN, not a gate.  Precision measured 2026-10-06 on 182 figures:
43 candidates, of which the 27 read by hand were all real; the false positives
are axis ticks, binary literals and powers of two printed inside a data table.
Read every hit before acting on it, and never wire this into `ship.py`.

USAGE
    python3 tools/figure_answer_scan.py            # summary + every candidate
    python3 tools/figure_answer_scan.py --text     # also print each figure's text
    python3 tools/figure_answer_scan.py --subject "Physics HL"
"""
import argparse
import collections
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import validate as V  # noqa: E402

NUM = re.compile(r"\d+(?:[.,]\d+)?")
TAG = re.compile(r"<[^>]+>")
TEXT_NODE = re.compile(r"<text[^>]*>(.*?)</text>", re.S)


def numbers(value):
    """Every numeric token in a field, tolerating dicts (stimulus is a dict)."""
    if not isinstance(value, str):
        import json
        value = json.dumps(value, ensure_ascii=False) if value is not None else ""
    out = set()
    for m in NUM.finditer(value):
        out.add(m.group(0).replace(",", ""))
    return out


def figure_text(svg):
    """Only the visible text: the contents of <text> nodes, markup stripped."""
    return " ".join(TAG.sub(" ", m) for m in TEXT_NODE.findall(svg))


def visible_numbers(svg):
    return numbers(figure_text(svg))


def given_numbers(q):
    """Everything the candidate is told: stem, context, stimulus and the parts."""
    out = numbers(q.get("question")) | numbers(q.get("context")) | numbers(q.get("stimulus"))
    for p in q.get("parts") or []:
        out |= numbers(p.get("prompt")) | numbers(p.get("text"))
    return out


def answer_numbers(q):
    out = numbers(q.get("answer"))
    for p in q.get("parts") or []:
        out |= numbers(p.get("answer"))
    return out


def leaks(q):
    """Numbers the figure shows that the answer contains and the question does not.

    Bare integers of two digits or fewer are dropped: they are index labels,
    axis ticks, question numbering and years far more often than they are
    answers, and keeping them buries the signal.
    """
    fig = q.get("figure") or {}
    if fig.get("type") != "svg":
        return set()
    shown = visible_numbers(fig.get("content") or "")
    if not shown:
        return set()
    out = (shown & answer_numbers(q)) - given_numbers(q)
    return {d for d in out if not (d.isdigit() and len(d) <= 2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", action="store_true", help="print each figure's visible text")
    ap.add_argument("--subject", help="restrict to one exact subject name")
    args = ap.parse_args()

    rows = [q for _f, q in V.load()]
    if args.subject:
        rows = [q for q in rows if q.get("subject") == args.subject]

    svg_items = [q for q in rows if (q.get("figure") or {}).get("type") == "svg"]
    hits = [(q, leaks(q)) for q in svg_items]
    hits = [(q, d) for q, d in hits if d]

    print("SVG figures scanned : %d" % len(svg_items))
    print("candidates          : %d  (%.0f%%)" % (
        len(hits), 100.0 * len(hits) / len(svg_items) if svg_items else 0))
    by = collections.Counter(q.get("subject") for q, _d in hits)
    for subj, n in by.most_common():
        print("   %-24s %d" % (subj, n))
    print()

    for q, d in sorted(hits, key=lambda t: (t[0].get("subject") or "", t[0].get("id") or "")):
        print("%-20s %-24s %-3s d%s %2dm  %s" % (
            q.get("id"), q.get("subject"), q.get("paper"), q.get("difficulty"),
            q.get("marks"), ", ".join(sorted(d))))
        if args.text:
            txt = [t.strip() for t in TEXT_NODE.findall((q.get("figure") or {}).get("content") or "")]
            print("      %s" % " ~ ".join(t for t in txt if t)[:400])
    return 0


if __name__ == "__main__":
    sys.exit(main())
