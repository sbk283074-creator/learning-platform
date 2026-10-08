"""Driver for Batch 41 -- writes one data file per subject.

  data/math-aa-hl/batch41.json
  data/physics-hl/batch41.json
  data/computer-science-hl/batch41.json

Refuses to write any file unless every check passes across the whole batch:
  * no id collides with an id already in the bank
  * no duplicate id inside the batch
  * every figure is XML-well-formed, inside its viewBox, free of HTML
    entities, free of script and free of pasted rasters
  * no item raises a validator failure before it is written

Validator *warnings* do not block. Every item of a batch that has never been
written carries an "originality not yet scanned" warning until the similarity
pass runs, and that pass runs after the write - so a driver that blocked on
warnings could never be run for the first time.

The figure check exists because a text audit cannot see a clipped curve: a
sample point or a label placed outside the plotted box renders as a figure with
a piece missing, and nothing else in the pipeline looks at it. The well-formed
check is here rather than in validate.py because validate.py reads JSON after
the fact; catching a broken figure at write time keeps one bad string from
reaching the site.
"""

import json
import re
import sys
import xml.dom.minidom as M
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))

import validate as V  # noqa: E402
import math_f  # noqa: E402
import cs_d    # noqa: E402
import phys_f  # noqa: E402

OUT = {
    "Math AA HL": ROOT / "data" / "math-aa-hl" / "batch41.json",
    "Physics HL": ROOT / "data" / "physics-hl" / "batch41.json",
    "Computer Science HL": ROOT / "data" / "computer-science-hl"
                               / "batch41.json",
}

ITEMS = math_f.ITEMS + cs_d.ITEMS + phys_f.ITEMS

COORD = re.compile(r'\b(x|y|x1|y1|x2|y2|cx|cy)="(-?[0-9.]+)"')
LEN = re.compile(r'\b(width|height|r|font-size|stroke-width)="(-?[0-9.]+)"')


def figure_problems(q):
    """Return a list of problems with this item's figure, empty if it is fine."""
    fig = q.get("figure")
    if not fig:
        return []
    if fig.get("type") != "svg":
        return ["%s: figure type %r is not rendered by build.py"
                % (q["id"], fig.get("type"))]
    svg = fig.get("content") or ""
    try:
        M.parseString(svg)
    except Exception as exc:                       # noqa: BLE001
        return ["%s: figure is not well-formed XML: %s" % (q["id"], exc)]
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
        limit = W if name == "width" else H
        if v < 0 or v > limit:
            bad.append("%s: %s=%g outside 0..%g" % (q["id"], name, v, limit))
    root = re.search(r"<svg[^>]*>", svg)
    if root and re.search(r'\b(width|height)="', root.group(0)):
        bad.append("%s: root <svg> sets a fixed width or height" % q["id"])
    if "<script" in svg or "data:image/" in svg:
        bad.append("%s: figure contains script or a pasted raster" % q["id"])
    if re.search(r"&(amp|lt|gt|#\d+|quot|apos);", svg):
        bad.append("%s: figure contains an HTML entity" % q["id"])
    return bad


def bank_medians(rows):
    """Same per-subject field medians validate.py uses for its soft targets."""
    import statistics
    out = {}
    for subj in V.SUBJECTS:
        out[subj] = {}
        for field in ("answer", "markscheme_notes", "explanation"):
            vals = [V.words(q.get(field)) for _, q in rows
                    if q.get("subject") == subj]
            if vals:
                out[subj][field] = statistics.median(vals)
    return out


def validator_problems(items, rows):
    """Run the full validator over just this batch's items, before writing.

    Returns (failures, warnings). Only the failures block the write. Every
    item in a batch that has never been written carries an "originality not
    yet scanned" warning, so a driver that refused on warnings could never be
    run for the first time - which is why this batch sat unwritten.
    """
    medians = bank_medians(rows)
    seen = set()
    fails, warns = [], []
    for q in items:
        fail, warn = V.check(q, seen, medians)
        fails.extend("%s: %s" % (q["id"], msg) for msg in fail)
        warns.extend("%s: %s" % (q["id"], msg) for msg in warn)
    return fails, warns


def main():
    items = list(ITEMS)
    rows = V.load()
    fails, warns = validator_problems(items, rows)

    seen = set()
    for q in items:
        if q["id"] in seen:
            fails.append("duplicate id inside the batch: %s" % q["id"])
        seen.add(q["id"])
        fails.extend(figure_problems(q))

    # Collisions are checked against the rest of the bank only. Ids coming from
    # this batch's own output files are excluded, so re-running the driver to
    # correct a batch is idempotent rather than self-blocking.
    outs = {p.resolve() for p in OUT.values()}
    existing = {q["id"] for f, q in rows if Path(f).resolve() not in outs}
    for q in items:
        if q["id"] in existing:
            fails.append("id already in the bank: %s" % q["id"])

    if fails:
        print("REFUSING TO WRITE:")
        for p in fails:
            print("  " + p)
        raise SystemExit(1)

    if warns:
        print("warnings (not blocking): %d" % len(warns))
        for w in warns:
            print("  " + w)

    for subject, path in OUT.items():
        group = [q for q in items if q["subject"] == subject]
        if not group:
            continue
        path.write_text(
            json.dumps({"questions": group}, ensure_ascii=False, indent=2)
            + "\n", encoding="utf-8")
        print("wrote %s" % path.relative_to(ROOT))

    import collections
    print("  items      : %d" % len(items))
    print("  marks      : %d" % sum(q["marks"] for q in items))
    print("  figures    : %d" % sum(1 for q in items if q.get("figure")))
    print("  assertions : %d" % sum(len(q["verification"]["assertions"])
                                    for q in items))
    print("  difficulty : %s" % dict(sorted(collections.Counter(
        q["difficulty"] for q in items).items())))
    print("  per subject:")
    for subject, path in OUT.items():
        group = [q for q in items if q["subject"] == subject]
        if not group:
            continue
        print("    %-22s %2d items  %3d marks  %d figures  d5 %d"
              % (subject, len(group), sum(q["marks"] for q in group),
                 sum(1 for q in group if q.get("figure")),
                 sum(1 for q in group if q["difficulty"] == 5)))
    print("  topics     : %s" % dict(collections.Counter(
        q["topic"] for q in items)))
    print("  levers     : %s" % dict(collections.Counter(
        q["difficulty_evidence"]["lever_type"] for q in items)))
    print("  families   : %s" % dict(collections.Counter(
        q["provenance"]["source_family"] for q in items)))
    print("  ids        : %s" % ", ".join(q["id"] for q in items))


if __name__ == "__main__":
    main()
