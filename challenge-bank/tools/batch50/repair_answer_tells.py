#!/usr/bin/env python3
"""Repair the two Batch 50 figures that print a scored answer.

WHAT THE GATE FOUND.  The reconstructed driver's aria-label screen (numbers the
description carries that are in the answer but nowhere the candidate is told
them) refused to write, and the four survivors were all BM-6.4-951.  Reading the
item rather than the numbers showed the real defect is a word, not a figure:

  * BM-6.4-951's description said each product "sits in the star quadrant" and
    so on.  Part (a) awards a mark for naming the four quadrants, and the
    markscheme says so in terms: "Zero for a description of the axes with no
    quadrant names."  The description was printing a scored mark.

  * Checking the other four figures against their own markschemes found the
    same class in BM-6.2-951, in the visible labels this time: each option was
    labelled "Market penetration", "Market development", "Product development"
    or "Diversification" -- and part (a) awards a mark for "the four
    classifications in the order penetration, market development, product
    development and diversification".  The figure was handing over a scored mark
    to every candidate, not only to screen-reader users.

Both are the Batch 48 class: a figure that states what the candidate is asked to
produce.  The repair states the position and keeps the classification, which is
the mark, out of the figure:

  * BM-6.2-951 loses the four strategy names.  The axes still name the market
    and the product each option sells, so the candidate reads the quadrant off
    the matrix -- the task the question asks for.  The per-option blocks move
    up so no gap is left behind.
  * BM-6.4-951's description becomes "is plotted at fourteen per cent growth
    and a share of 1.3x" -- the values that are already implied by the plotted
    bubble -- and stops naming the quadrant.  The four corner captions (Star,
    Question mark, Cash cow, Dog) are the matrix itself and stay.

This script rewrites tools/batch50/bm_j.py from the repaired data so the source
of record stays machine-generated rather than hand-edited, and gen_b50.py then
re-emits the data file.

STATUS: APPLIED 2026-11-12.  The repaired bytes are in bm_j.py and in
data/business-management-sl/batch50.json, so this script is kept for the record
only.  Re-running it aborts on the one-occurrence check -- which is the safe
outcome: it can never double-apply a repair onto already-repaired bytes.
"""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[2]  # tools/batch50 -> challenge-bank
DATA = HERE / "data" / "business-management-sl" / "batch50.json"
SRC = HERE / "tools" / "batch50" / "bm_j.py"


def encode_str(s):
    out = ['"']
    for ch in s:
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def emit(obj, indent):
    pad = " " * indent
    if isinstance(obj, dict):
        if not obj:
            return "{}"
        rows = []
        for k, v in obj.items():
            rows.append("%s    %s: %s" % (pad, encode_str(k), emit(v, indent + 4)))
        return "{\n" + ",\n".join(rows) + "\n" + pad + "}"
    if isinstance(obj, list):
        if not obj:
            return "[]"
        rows = ["%s    %s" % (pad, emit(v, indent + 4)) for v in obj]
        return "[\n" + ",\n".join(rows) + "\n" + pad + "]"
    if isinstance(obj, bool):
        return "True" if obj else "False"
    if obj is None:
        return "None"
    if isinstance(obj, (int, float)):
        return repr(obj)
    return encode_str(obj)


# --------------------------------------------------------------- the repairs
# (exact old, exact new) -- each must occur exactly once in the one figure.
FIX_62 = [
    # the four strategy names, attached to their options: delete
    ('<text x="120.0" y="94.0" font-size="11" fill="#1e293b" '
     'text-anchor="start">Market penetration</text>', None),
    ('<text x="318.0" y="94.0" font-size="11" fill="#1e293b" '
     'text-anchor="start">Market development</text>', None),
    ('<text x="120.0" y="210.0" font-size="11" fill="#1e293b" '
     'text-anchor="start">Product development</text>', None),
    ('<text x="318.0" y="210.0" font-size="11" fill="#1e293b" '
     'text-anchor="start">Diversification</text>', None),
    # the blocks that follow them move up so the quadrant is not left empty
    ('<text x="120.0" y="114.0" font-size="10" fill="#1e293b" '
     'text-anchor="start">Set-up 40k</text>',
     '<text x="120.0" y="94.0" font-size="10" fill="#1e293b" '
     'text-anchor="start">Set-up 40k</text>'),
    ('<text x="120.0" y="130.0" font-size="10" fill="#dc2626" '
     'text-anchor="start">Contribution 9k a month</text>',
     '<text x="120.0" y="110.0" font-size="10" fill="#dc2626" '
     'text-anchor="start">Contribution 9k a month</text>'),
    ('<text x="318.0" y="114.0" font-size="10" fill="#1e293b" '
     'text-anchor="start">Set-up 90k</text>',
     '<text x="318.0" y="94.0" font-size="10" fill="#1e293b" '
     'text-anchor="start">Set-up 90k</text>'),
    ('<text x="318.0" y="130.0" font-size="10" fill="#dc2626" '
     'text-anchor="start">5k a month from month four</text>',
     '<text x="318.0" y="110.0" font-size="10" fill="#dc2626" '
     'text-anchor="start">5k a month from month four</text>'),
    ('<text x="120.0" y="230.0" font-size="10" fill="#1e293b" '
     'text-anchor="start">Set-up 130k</text>',
     '<text x="120.0" y="212.0" font-size="10" fill="#1e293b" '
     'text-anchor="start">Set-up 130k</text>'),
    ('<text x="120.0" y="246.0" font-size="10" fill="#dc2626" '
     'text-anchor="start">Contribution 3k a month</text>',
     '<text x="120.0" y="228.0" font-size="10" fill="#dc2626" '
     'text-anchor="start">Contribution 3k a month</text>'),
    ('<text x="318.0" y="230.0" font-size="10" fill="#1e293b" '
     'text-anchor="start">Set-up 150k</text>',
     '<text x="318.0" y="212.0" font-size="10" fill="#1e293b" '
     'text-anchor="start">Set-up 150k</text>'),
    ('<text x="318.0" y="246.0" font-size="10" fill="#dc2626" '
     'text-anchor="start">Contribution 190k a year</text>',
     '<text x="318.0" y="228.0" font-size="10" fill="#dc2626" '
     'text-anchor="start">Contribution 190k a year</text>'),
]

ARIA_62 = (
    'aria-label="An Ansoff matrix with one growth option in each quadrant. '
    'Option A, market penetration in the existing market with the existing '
    'product, needs a set-up of 40 thousand pounds and is expected to add a '
    'contribution of 9 thousand a month. Option B, market development, selling '
    'the existing product in a new market, needs a set-up of 90 thousand pounds '
    'and is expected to add 5 thousand a month from month four onward, after a '
    'three-month launch. Option C, product development, needs a set-up of 130 '
    'thousand pounds and is expected to add 3 thousand a month. Option D, '
    'diversification, needs a set-up of 150 thousand pounds and is expected to '
    'add a contribution of 190 thousand a year."',
    'aria-label="An Ansoff matrix with one growth option in each quadrant; the '
    'axes name the market and the product each option sells. Option A sits in '
    'the quadrant where the existing market meets the existing product, needs a '
    'set-up of 40 thousand pounds and is expected to add a contribution of 9 '
    'thousand a month. Option B sits in the quadrant where the existing product '
    'meets a new market, needs a set-up of 90 thousand pounds and is expected to '
    'add 5 thousand a month from month four onward, after a three-month launch. '
    'Option C sits in the quadrant where a new product meets the existing '
    'market, needs a set-up of 130 thousand pounds and is expected to add 3 '
    'thousand a month. Option D sits in the quadrant where a new product meets a '
    'new market, needs a set-up of 150 thousand pounds and is expected to add a '
    'contribution of 190 thousand a year."',
)

ARIA_64 = (
    'aria-label="A Boston Consulting Group matrix. The vertical axis is market '
    'growth per year from zero to twenty per cent and the horizontal axis is '
    'relative market share against the largest competitor, marked 0.2x, 0.5x, '
    '1.0x, 1.5x and 2.0x on a log scale. Chilled desserts sits in the star '
    'quadrant at a growth of fourteen per cent and a share of 1.3x, and uses '
    '2.0 million pounds of cash a year. Protein bars sits in the question mark '
    'quadrant at eighteen per cent growth and 0.8x share, and uses 1.4 million '
    'a year. Artisan loaves sits in the cash cow quadrant at two per cent '
    'growth and 1.6x share, and generates 3.2 million a year. Soups sits in the '
    'dog quadrant at three per cent growth and 0.4x share, and generates 0.3 '
    'million a year. Each bubble is proportional to the annual revenue of the '
    'product it represents."',
    'aria-label="A Boston Consulting Group matrix. The vertical axis is market '
    'growth per year from zero to twenty per cent and the horizontal axis is '
    'relative market share against the largest competitor, marked 0.2x, 0.5x, '
    '1.0x, 1.5x and 2.0x on a log scale. Chilled desserts is plotted at fourteen '
    'per cent growth and a share of 1.3x, and uses 2.0 million pounds of cash a '
    'year. Protein bars is plotted at eighteen per cent growth and 0.8x share, '
    'and uses 1.4 million a year. Artisan loaves is plotted at two per cent '
    'growth and 1.6x share, and generates 3.2 million a year. Soups is plotted '
    'at three per cent growth and 0.4x share, and generates 0.3 million a year. '
    'Each bubble is proportional to the annual revenue of the product it '
    'represents."',
)


def apply_pairs(svg, pairs, qid):
    for old, new in pairs:
        n = svg.count(old)
        if n != 1:
            print("ABORT %s: pattern occurs %d times:\n  %s" % (qid, n, old[:90]))
            raise SystemExit(1)
        svg = svg.replace(old, "" if new is None else new)
    return svg


def main():
    items = json.loads(DATA.read_text(encoding="utf-8"))["questions"]
    by_id = {q["id"]: q for q in items}

    q = by_id["BM-6.2-951"]
    q["figure"]["content"] = apply_pairs(q["figure"]["content"], FIX_62, "BM-6.2-951")
    q["figure"]["content"] = apply_pairs(q["figure"]["content"], [ARIA_62],
                                         "BM-6.2-951")
    q = by_id["BM-6.4-951"]
    q["figure"]["content"] = apply_pairs(q["figure"]["content"], [ARIA_64],
                                         "BM-6.4-951")

    # The repair is a content change, so the item's updated_at moves with it.
    for qid in ("BM-6.2-951", "BM-6.4-951"):
        by_id[qid]["updated_at"] = "2026-11-12"

    header = SRC.read_text(encoding="utf-8").split("\n\nITEMS = ", 1)[0]
    SRC.write_text("%s\nITEMS = %s\n" % (header, emit(items, 0)),
                   encoding="utf-8")
    print("rewrote %s from the repaired items" % SRC.relative_to(HERE))

    # Nothing that was in the answer may now survive in either figure.
    print("re-run gen_b50.py to re-emit the data file and prove the gate holds.")


if __name__ == "__main__":
    main()
