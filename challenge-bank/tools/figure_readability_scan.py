"""Report every figure defect a text audit cannot see.

A figure is a hand-authored SVG string inside the question JSON. Nothing in the
pipeline reads it, so a label that runs off the canvas, a stroke through a
label, or two labels on top of each other all ship silently.

This is the one screen. It does not estimate anything: every number comes from
`figure_geometry_probe.py`, which asks the renderer for the real ink box of
every `<text>` and the real path of every stroke. An earlier version guessed a
label's width from a per-character constant; the constant was 45% too wide for
the Georgia the figures use, so it reported thirty figures as clipped that were
not clipped at all. A screen that cries wolf is worse than no screen.

Checks
------
dollar     A label contains "$" or a LaTeX backslash command. build.py inlines
           MathJax with inlineMath empty and "$...$" registered as *display*
           math, so a "$...$" inside a figure label is replaced by an
           <mjx-container>, an HTML element that cannot render inside SVG, and
           the mathematics is deleted from the figure. "svg" is now in
           skipHtmlTags, so the text survives as literal "$\\Pi_1$", which is
           still not readable. Never put math delimiters in a figure label.
offcanvas  A label's box falls outside the viewBox, so the SVG clips it. The
           viewBox origin counts -- two figures crop with a non-zero origin.
crossed    A stroke passes through the middle of a label's glyphs. A label that
           carries a halo (paint-order="stroke" plus a white stroke) is immune
           and is reported separately as `haloed`.
overlap    Two label boxes intersect.
darkfill   A dark label sits on a dark fill.
tiny       A font size below MIN_FONT.

Usage
-----
    python3 tools/figure_readability_scan.py              # report
    python3 tools/figure_readability_scan.py --kind crossed
    python3 tools/figure_readability_scan.py --json        # machine-readable
    python3 tools/figure_readability_scan.py --ids         # bare ids
    python3 tools/figure_readability_scan.py --refresh     # re-measure first
"""

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import validate as V  # noqa: E402
import figure_geometry_probe as P  # noqa: E402

MIN_FONT = 9.0
LATEX = re.compile(r"\\[a-zA-Z]+|\\[%$&#_^{}]")
KINDS = ("dollar", "crossed", "darkfill", "offcanvas", "overlap", "tiny", "haloed")


def scan():
    """{id: {kind: [message]}} for every figure with something to report."""
    rows = [q for _f, q in V.load()]
    figures = [(q["id"], q["figure"]["content"]) for q in rows
               if (q.get("figure") or {}).get("type") == "svg"]
    geo = P.geometry(figures)
    report = P.analyse_geo(geo)
    for qid, content in figures:
        probs = report.setdefault(qid, {})
        for k in KINDS:
            probs.setdefault(k, [])
        for t in geo[qid]["texts"]:
            s = t["s"]
            if "$" in s or LATEX.search(s):
                probs["dollar"].append(s)
            if t["size"] and t["size"] < MIN_FONT:
                probs["tiny"].append("%r at font-size %g" % (s, t["size"]))
    return {qid: p for qid, p in report.items() if any(p.values())}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--ids", action="store_true",
                    help="print only the flagged ids, one per line")
    ap.add_argument("--only", help="restrict to ids containing this substring")
    ap.add_argument("--kind", help="restrict the report to one check")
    ap.add_argument("--refresh", action="store_true",
                    help="re-measure the figures before reporting")
    args = ap.parse_args(argv)

    if args.refresh:
        rows = [q for _f, q in V.load()]
        figures = [(q["id"], q["figure"]["content"]) for q in rows
                   if (q.get("figure") or {}).get("type") == "svg"]
        P.geometry(figures, refresh=True)
    report = scan()
    if args.only:
        report = {k: v for k, v in report.items() if args.only in k}

    totals = {k: 0 for k in KINDS}
    for probs in report.values():
        for k in KINDS:
            if probs[k]:
                totals[k] += 1

    if args.ids:
        for qid in sorted(report):
            print(qid)
        return 1 if totals["dollar"] else 0
    if args.json:
        print(json.dumps({"totals": totals, "items": report}, indent=2,
                         ensure_ascii=False))
        return 1 if totals["dollar"] else 0

    kinds = (args.kind,) if args.kind else KINDS
    print("=" * 78)
    print("figure readability screen -- %d svg figures measured"
          % len(P.geometry()))
    print("=" * 78)
    for qid in sorted(report):
        probs = report[qid]
        if not any(probs[k] for k in kinds):
            continue
        print("\n%s" % qid)
        for kind in kinds:
            for msg in probs[kind]:
                print("   %-10s %s" % (kind, msg))
    # `haloed` is the fix, not a fault: a label the halo protects is readable.
    faults = ("dollar", "crossed", "darkfill", "offcanvas", "overlap", "tiny")
    needing = sum(1 for p in report.values() if any(p[k] for k in faults))
    print("\n" + "-" * 78)
    print("figures needing attention : %d of %d" % (needing, len(P.geometry())))
    print("   dollar labels       : %d   <- hard error, fix before shipping"
          % totals["dollar"])
    print("   stroke through text : %d   <- readability" % totals["crossed"])
    print("   text on a dark fill : %d" % totals["darkfill"])
    print("   off canvas          : %d" % totals["offcanvas"])
    print("   overlapping labels  : %d" % totals["overlap"])
    print("   font below %-4g     : %d" % (MIN_FONT, totals["tiny"]))
    print("   (absorbed by a halo : %d figures -- not a fault)"
          % totals["haloed"])
    return 1 if totals["dollar"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
