#!/usr/bin/env python3
"""Repair the four Batch 50 figures that carry a stroke through a label.

WHAT THE SCREEN FOUND.  tools/figure_readability_scan.py --refresh, which
re-measured every SVG with headless Chrome now that the disk has room again,
reports 48 of 275 bank figures with a fault.  Four of the five in this batch
are among them, and every one is the "crossed" kind -- a stroke running through
the middle of a label's glyphs:

  BM-3.7-951   '90' and '190', each struck 27% through by a chart gridline that
               falls exactly where the value labels sit five pixels above their
               bar tops.
  BM-5.4-951   'fixed 520', struck 76% through by the gridline at y=214.2 --
               the label's baseline is 215.1, so the line runs along the feet
               of the glyphs.
  BM-6.4-951   'Chilled desserts', 'cash -2.0m', 'Artisan loaves' and
               'cash +3.2m', each struck 50% through by the dashed quadrant
               boundary at x=381.6.  All four are anchored so that their right
               edge sits 1.5 px to the right of that line.
  BM-6.6-951   seven labels -- two branch costs, two probabilities, a pilot
               cost, two node captions -- struck by the tree's own connectors.

WHAT WAS MEASURED, NOT GUESSED.  The crossing geometry comes from
tools/figure_geometry_probe.py's cache: every <text> ink box and every stroke
polyline, as the renderer lays them out.  Each repair below was checked against
those boxes before being written -- the moved labels clear the strokes by at
least 7 px, and the haloed ones are the labels that sit among the tree's
connectors by necessity, where no move exists that does not cost more than it
saves.

TWO REMEDIES, ON PURPOSE.  Moving a label is the cleaner repair, and it is used
wherever there is room (BM-5.4-951 and BM-6.4-951).  A white halo
(paint-order="stroke" plus a white stroke, the exact attribute set
CS-P1A-401 uses) is the bank's own documented remedy for a label that has to
sit where a stroke runs -- "the fix, not the defect", 91 figures carry one --
and it is used for the tree's seven labels and the chart's two value labels,
where moving them either breaks the association with their bar or their node.

After this, gen_b50.py re-emits the data file and the readability scan must
report nothing for any of the five figures.

STATUS: APPLIED 2026-11-13.  The repaired bytes are in bm_j.py and in
data/business-management-sl/batch50.json, so this script is kept for the record
only.  Re-running it aborts on the one-occurrence check -- which is the safe
outcome: it can never double-apply a repair onto already-repaired bytes.
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parents[2]  # tools/batch50 -> challenge-bank
DATA = HERE / "data" / "business-management-sl" / "batch50.json"
SRC = HERE / "tools" / "batch50" / "bm_j.py"

# The bank's halo: white stroke painted under the fill, so the stroke behind
# the label is knocked out.  CS-P1A-401 carries the identical attribute set.
HALO = (' paint-order="stroke" stroke="#ffffff" stroke-width="3.5"'
        ' stroke-linejoin="round" stroke-linecap="round"')

# (figure id, exact old text, exact new text) -- each must occur once.
EDITS = [
    # ---- BM-3.7-951: the two value labels a gridline runs through.
    ("BM-3.7-951",
     '<text x="229.8" y="152.3" font-size="9" fill="#1e293b" '
     'text-anchor="middle">90</text>',
     '<text x="229.8" y="152.3" font-size="9" fill="#1e293b" '
     'text-anchor="middle"%s>90</text>' % HALO),
    ("BM-3.7-951",
     '<text x="443.8" y="49.3" font-size="9" fill="#1e293b" '
     'text-anchor="middle">190</text>',
     '<text x="443.8" y="49.3" font-size="9" fill="#1e293b" '
     'text-anchor="middle"%s>190</text>' % HALO),

    # ---- BM-5.4-951: 'fixed 520' up ten pixels, off the 214.2 gridline and
    # still inside its own segment (156.1..268) and clear of the label above.
    ("BM-5.4-951",
     '<text x="100.0" y="215.1" font-size="10" fill="#1e293b" '
     'text-anchor="start">fixed 520</text>',
     '<text x="100.0" y="205.1" font-size="10" fill="#1e293b" '
     'text-anchor="start">fixed 520</text>'),

    # ---- BM-6.4-951: the four product labels end 1.5 px right of the dashed
    # quadrant boundary at x=381.6.  Ending them at 374.0 clears the line's
    # ink (381.1..382.1) by 7 px, keeps them aligned with their bubbles and
    # touches nothing else: the nearest label is 'cash +0.3m' at x<=245 and the
    # nearest bubble edge is at x=391.1, 17 px away.
    ("BM-6.4-951",
     '<text x="383.1" y="104.8" font-size="10" fill="#1e293b" '
     'text-anchor="end" font-weight="bold">Chilled desserts</text>',
     '<text x="374.0" y="104.8" font-size="10" fill="#1e293b" '
     'text-anchor="end" font-weight="bold">Chilled desserts</text>'),
    ("BM-6.4-951",
     '<text x="383.1" y="117.8" font-size="10" fill="#1e293b" '
     'text-anchor="end">cash -2.0m</text>',
     '<text x="374.0" y="117.8" font-size="10" fill="#1e293b" '
     'text-anchor="end">cash -2.0m</text>'),
    ("BM-6.4-951",
     '<text x="407.5" y="258.4" font-size="10" fill="#1e293b" '
     'text-anchor="end" font-weight="bold">Artisan loaves</text>',
     '<text x="374.0" y="258.4" font-size="10" fill="#1e293b" '
     'text-anchor="end" font-weight="bold">Artisan loaves</text>'),
    ("BM-6.4-951",
     '<text x="407.5" y="271.4" font-size="10" fill="#1e293b" '
     'text-anchor="end">cash +3.2m</text>',
     '<text x="374.0" y="271.4" font-size="10" fill="#1e293b" '
     'text-anchor="end">cash +3.2m</text>'),

    # ---- BM-6.6-951: seven labels the tree's own connectors run through.
    # They sit between the nodes they name and the branches they measure, so
    # they are haloed rather than moved.
    ("BM-6.6-951",
     '<text x="118.0" y="112.0" font-size="10" fill="#1e293b" '
     'text-anchor="start">set-up 240k</text>',
     '<text x="118.0" y="112.0" font-size="10" fill="#1e293b" '
     'text-anchor="start"%s>set-up 240k</text>' % HALO),
    ("BM-6.6-951",
     '<text x="186.0" y="60.0" font-size="10" fill="#1e293b" '
     'text-anchor="middle">National demand</text>',
     '<text x="186.0" y="60.0" font-size="10" fill="#1e293b" '
     'text-anchor="middle"%s>National demand</text>' % HALO),
    ("BM-6.6-951",
     '<text x="212.0" y="108.0" font-size="10" fill="#1e293b" '
     'text-anchor="start">0.55</text>',
     '<text x="212.0" y="108.0" font-size="10" fill="#1e293b" '
     'text-anchor="start"%s>0.55</text>' % HALO),
    ("BM-6.6-951",
     '<text x="114.0" y="222.0" font-size="10" fill="#1e293b" '
     'text-anchor="start">pilot cost 25k</text>',
     '<text x="114.0" y="222.0" font-size="10" fill="#1e293b" '
     'text-anchor="start"%s>pilot cost 25k</text>' % HALO),
    ("BM-6.6-951",
     '<text x="332.0" y="166.0" font-size="10" fill="#1e293b" '
     'text-anchor="start">set-up 240k</text>',
     '<text x="332.0" y="166.0" font-size="10" fill="#1e293b" '
     'text-anchor="start"%s>set-up 240k</text>' % HALO),
    ("BM-6.6-951",
     '<text x="374.0" y="112.0" font-size="10" fill="#1e293b" '
     'text-anchor="middle">National demand</text>',
     '<text x="374.0" y="112.0" font-size="10" fill="#1e293b" '
     'text-anchor="middle"%s>National demand</text>' % HALO),
    ("BM-6.6-951",
     '<text x="392.0" y="186.0" font-size="10" fill="#1e293b" '
     'text-anchor="start">0.25</text>',
     '<text x="392.0" y="186.0" font-size="10" fill="#1e293b" '
     'text-anchor="start"%s>0.25</text>' % HALO),
]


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
        rows = ["%s    %s: %s" % (pad, encode_str(k), emit(v, indent + 4))
                for k, v in obj.items()]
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


def main():
    items = json.loads(DATA.read_text(encoding="utf-8"))["questions"]
    by_id = {q["id"]: q for q in items}
    applied = []

    for qid, old, new in EDITS:
        svg = by_id[qid]["figure"]["content"]
        n = svg.count(old)
        if n != 1:
            print("ABORT %s: pattern occurs %d times:\n  %s" % (qid, n, old[:90]))
            raise SystemExit(1)
        by_id[qid]["figure"]["content"] = svg.replace(old, new)
        applied.append("%s %s" % (qid, new.split(">")[-2].rstrip(">").split("<")[-1]))

    for qid in sorted({e[0] for e in EDITS}):
        by_id[qid]["updated_at"] = "2026-11-12"

    header = SRC.read_text(encoding="utf-8").split("\n\nITEMS = ", 1)[0]
    SRC.write_text("%s\nITEMS = %s\n" % (header, emit(items, 0)),
                   encoding="utf-8")
    print("rewrote %s with %d geometry repairs" % (SRC.relative_to(HERE),
                                                   len(EDITS)))
    for a in applied:
        print("   " + a)


if __name__ == "__main__":
    main()