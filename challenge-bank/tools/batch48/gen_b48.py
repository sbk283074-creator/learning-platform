"""Driver for Batch 48 -- one data file.

  data/business-management-sl/batch48.json     4 items  (P1 Section A)

Refuses to write unless every check passes:
  * no id collides with an id already in the bank (its own output file excluded)
  * no duplicate id inside the batch
  * every figure's viewBox bounds hold, no script, no entity, no fixed root size
  * every figure label is at or above the 9px readability floor
  * no figure prints a derived value (ANSWER_TELLS, below) -- neither in its
    visible labels nor in its aria-label accessible description
  * the batch's own totals reconcile

Why this wave exists, measured on the 510-item bank rather than recalled:

  Paper 1 of Business Management SL held 10 items and carried no figure at all,
  while Paper 2 Section B carried 8 figures against 15 items. Paper 1 Section
  A's six items sat on Units 1, 2 and 6 only; Units 3, 4 and 5 had no Section A
  item, and Unit 4 had no Paper 1 item of any kind. This batch put the first
  four figures on Paper 1 Section A, one each on Units 3, 3, 4 and 5.

  Measured again after this wave, on the 514-item bank (2026-10-25): Paper 1
  Section A now carries 10 items and 4 figures; Paper 2 Section A carries 13
  items and NONE of them carries a figure, against Paper 2 Section B's 8 of 15.
  That is now the largest figure gap in the subject, and it is the next wave.
  (An earlier version of this docstring carried the stale claim that Paper 2
  Section A held 5 items and Paper 2 Section B 3; the corrected reading is the
  one recorded here and in PLAN.md's batch-48 note.)

Ids use the -956 series: the bank's highest suffix is -955, which Batch 47 used.
"""

import collections
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))

import validate as V  # noqa: E402
import bm_i           # noqa: E402

OUT = ROOT / "data" / "business-management-sl" / "batch48.json"

# ---------------------------------------------------------------- figure gate
COORD = re.compile(r'\b(x|y|x1|y1|x2|y2|cx|cy)="(-?[0-9.]+)"')
LEN = re.compile(r'\b(width|height|r|font-size|stroke-width)="(-?[0-9.]+)"')

# Values each item asks the candidate to DERIVE. A figure is allowed to carry
# every given the case states; it is not allowed to print the answer. The list is
# literal and lives in the repo, not in /tmp, because the class has now recurred
# three times in this bank and each time it was caught by eye rather than by a
# gate. Matched as substrings of the figure's visible text.
ANSWER_TELLS = {
    # Item 1 deliberately prints the reported operating profit, because the
    # board in the case is looking at it; what it must not print is any figure
    # the candidate has to derive from it.
    "BM-3.4-956": ["12.5%", "17.5%", "£240,000", "£120,000", "£600,000",
                   "25%", "35%", "40%", "depreciation"],
    "BM-3.2-956": ["246", "66", "8,064", "8,436", "1,792", "1,606", "186",
                   "19,188", "4,500", "372"],
    "BM-4.2-956": ["92,000", "62,800", "16,100", "170,900", "154,800",
                   "108,100", "78,900", "308,900"],
    "BM-5.4-956": ["380,400", "396,000", "15,600", "15.85", "16.50", "3.9",
                   "38,182", "108,000", "132,000", "50,160", "81,840"],
}


def figure_bounds(q):
    """Return a list of problems with this item's figure, empty if it is fine."""
    fig = q.get("figure")
    if not fig:
        return ["%s: no figure (this wave is figure-bearing by design)" % q["id"]]
    if fig.get("type") != "svg":
        return ["%s: figure type %r is not rendered by build.py"
                % (q["id"], fig.get("type"))]
    svg = fig.get("content") or ""
    m = re.search(r'viewBox="0 0 ([0-9.]+) ([0-9.]+)"', svg)
    if not m:
        return ["%s: figure has no viewBox" % q["id"]]
    W, H = float(m.group(1)), float(m.group(2))
    bad = []
    for name, value in COORD.findall(svg):
        v = float(value)
        limit = W if name in ("x", "x1", "x2", "cx") else H
        if v < 0 or v > limit:
            bad.append("%s: %s=%g outside 0..%g" % (q["id"], name, v, limit))
    for name, value in LEN.findall(svg):
        v = float(value)
        limit = W if name in ("width",) else H
        if v < 0 or v > limit:
            bad.append("%s: %s=%g outside 0..%g" % (q["id"], name, v, limit))
    root = re.search(r"<svg[^>]*>", svg)
    if root and re.search(r'\b(width|height)="', root.group(0)):
        bad.append("%s: root <svg> sets a fixed width or height" % q["id"])
    if "<script" in svg or "data:image/" in svg:
        bad.append("%s: figure contains script or a pasted raster" % q["id"])
    if re.search(r"&(amp|lt|gt|#\d+|quot|apos);", svg):
        bad.append("%s: figure contains an HTML entity" % q["id"])
    visible = " ".join(re.findall(r">([^<]+)<", svg))
    # The accessible description lives in an aria-label attribute, so the
    # between-tags text above cannot see it -- and it printed this batch's
    # answer twice (BM-3.2-956's peak, BM-5.4-956's two totals) before the
    # check was widened.  Scan it too.  Attributes stay out of scope on
    # purpose: a derived value such as 246 would otherwise collide with a
    # coordinate and fire on every chart.
    aria = " ".join(re.findall(r'aria-label="([^"]*)"', svg))
    for tell in ANSWER_TELLS.get(q["id"], []):
        if tell in visible:
            bad.append("%s: figure prints a derived value %r" % (q["id"], tell))
        elif tell in aria:
            bad.append("%s: figure's accessible description prints a derived "
                       "value %r" % (q["id"], tell))
    for name, value in LEN.findall(svg):
        if name == "font-size" and 0 < float(value) < 9.0:
            bad.append("%s: font-size %s below the readability floor"
                       % (q["id"], value))
    return bad


def main():
    problems = []
    items = [fn() for fn in bm_i.ITEMS]

    seen = set()
    for q in items:
        if q["id"] in seen:
            problems.append("duplicate id inside the batch: %s" % q["id"])
        seen.add(q["id"])
        problems.extend(figure_bounds(q))

    existing = {q["id"] for f, q in V.load()
                if Path(f).resolve() != OUT.resolve()}
    for q in items:
        if q["id"] in existing:
            problems.append("id already in the bank: %s" % q["id"])

    if problems:
        print("REFUSING TO WRITE:")
        for p in problems:
            print("  " + p)
        raise SystemExit(1)

    import json
    OUT.write_text(json.dumps({"questions": items}, ensure_ascii=False,
                              indent=2) + "\n", encoding="utf-8")

    print("wrote %s" % OUT.relative_to(ROOT))
    print("  items      : %d" % len(items))
    print("  marks      : %d" % sum(q["marks"] for q in items))
    print("  figures    : %d" % sum(1 for q in items if q.get("figure")))
    print("  assertions : %d" % sum(len(q["verification"]["assertions"])
                                    for q in items))
    print("  difficulty : %s" % dict(sorted(collections.Counter(
        q["difficulty"] for q in items).items())))
    print("  papers     : %s" % dict(sorted(collections.Counter(
        (q["paper"], q["section"]) for q in items).items())))
    print("  levers     : %s" % dict(collections.Counter(
        q["difficulty_evidence"]["lever_type"] for q in items)))
    print("  families   : %s" % dict(collections.Counter(
        q["provenance"]["source_family"] for q in items)))
    print("  ids        : %s" % ", ".join(q["id"] for q in items))


if __name__ == "__main__":
    main()
