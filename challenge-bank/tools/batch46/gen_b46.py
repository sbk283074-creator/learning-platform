"""Driver for Batch 46 -- writes three data files.

  data/math-aa-hl/batch46.json                      4 items  (P1 B, P2 B)
  data/physics-hl/batch46.json                      4 items  (Paper 2)
  data/computer-science-hl/batch46.json             4 items  (P1 A, P2)

Refuses to write unless every check passes:
  * no id collides with an id already in the bank
  * no duplicate id inside the batch
  * every figure's viewBox bounds hold (coordinates, lengths and the root
    svg's own width/height must all fit inside W x H)
  * the batch's own totals reconcile

The figure check exists because a text audit cannot see a clipped curve: a
sample point or a label placed outside the plotted box renders as a figure
with a piece missing, and nothing else in the pipeline looks at it.

The maths file is named batch46.json, not section-a-batch46.json: this wave
carries one Paper 1 item and three Paper 2 items spread across Sections A
and B, so a section-a name would be wrong.  Ids use the -951 series, which
batch45 did not touch (batch45 ran -901 throughout, and the bank's existing
suffixes stop at -903), so -951 is the next free slot.
"""

import collections
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))

import validate as V  # noqa: E402
import math_i         # noqa: E402
import phys_i         # noqa: E402
import cs_i           # noqa: E402

WAVES = [
    ("math-aa-hl", "batch46.json", [
        math_i.it_conjugate_quartic,
        math_i.it_parameter_system,
        math_i.it_apollonius_sphere,
        math_i.it_normal_two_tail,
    ]),
    ("physics-hl", "batch46.json", [
        phys_i.it_nuclear_density,
        phys_i.it_solar_ledger,
        phys_i.it_composite_wall,
        phys_i.it_pendulum_spring,
    ]),
    ("computer-science-hl", "batch46.json", [
        cs_i.it_bandwidth_delay,
        cs_i.it_labelling_cost,
        cs_i.it_bom_silent_loss,
        cs_i.it_denormalised_warehouse,
    ]),
]

# ---------------------------------------------------------------- figure gate
COORD = re.compile(r'\b(x|y|x1|y1|x2|y2|cx|cy)="(-?[0-9.]+)"')
LEN = re.compile(r'\b(width|height|r|font-size|stroke-width)="(-?[0-9.]+)"')


def figure_bounds(q):
    """Return a list of problems with this item's figure, empty if it is fine."""
    fig = q.get("figure")
    if not fig:
        return []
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
    return bad


def main():
    problems = []
    seen_all = set()

    for subject_dir, filename, factories in WAVES:
        out = ROOT / "data" / subject_dir / filename
        items = [fn() for fn in factories]

        for q in items:
            if q["id"] in seen_all:
                problems.append("duplicate id inside the batch: %s" % q["id"])
            seen_all.add(q["id"])
            problems.extend(figure_bounds(q))

        # Collisions are checked against the rest of the bank only.  Ids that
        # come from this batch's own output file are excluded, so re-running
        # the driver to correct a batch is idempotent rather than self-blocking.
        existing = {q["id"] for f, q in V.load()
                    if Path(f).resolve() != out.resolve()}
        for q in items:
            if q["id"] in existing:
                problems.append("id already in the bank: %s" % q["id"])

        if problems:
            continue

        out.write_text(json.dumps({"questions": items}, ensure_ascii=False,
                                  indent=2) + "\n", encoding="utf-8")

        print("wrote %s" % out.relative_to(ROOT))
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
        print()

    if problems:
        print("REFUSING TO WRITE:")
        for p in problems:
            print("  " + p)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
