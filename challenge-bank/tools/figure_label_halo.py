"""Give every figure label a white halo so a stroke can never strike it out.

The defect
----------
Figures are hand-authored SVG strings, and labels are placed at coordinates the
author chose from the geometry. A curve, a dashed target line, an axis or the
outline of a bar therefore runs straight through the words surprisingly often:
"98.7% claimed" with the target line through it, "combined, T_eff = 4.80 d"
across three decaying curves, "e V_s = 1.60 eV" on top of a blue bar.
`tools/figure_readability_scan.py --kind crossed` finds 75 such figures. Moving
every one of those labels by hand is a large, fiddly edit that the next figure
would undo anyway.

The fix
-------
Paint the stroke *behind* the fill and make it white:

    paint-order="stroke" stroke="#ffffff" stroke-width="<0.28 x font-size>"

The label then knocks a small white gap out of whatever it sits on and stays
legible over any line, curve, bar or pale fill. This is the ordinary
cartographic solution for a label over a busy background, and it is what the
house figure library should have emitted from the start.

stroke-width is proportional to the label's own font size, so a 10 px caption
and a 13 px axis title each get a halo in proportion, and a figure scaled down
into a paper keeps its proportions.

Scope
-----
Only `<text>` elements are touched, and only those that carry neither a
`stroke` nor a `paint-order` already -- so a figure that opted out is left
alone and a second run is a no-op.

Usage
-----
    python3 tools/figure_label_halo.py --check     # report, write nothing
    python3 tools/figure_label_halo.py --apply     # rewrite the data files
"""

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import validate as V  # noqa: E402

TEXT = re.compile(r"<text\b([^>]*?)(/?)>", re.S)
SIZE = re.compile(r'font-size="([0-9.]+)"')
# Halo width as a fraction of the label's font size.
HALO_FRACTION = 0.28
MIN_HALO = 2.0


def halo_attrs(size):
    w = max(MIN_HALO, round(size * HALO_FRACTION, 2))
    return (' paint-order="stroke" stroke="#ffffff" stroke-width="%g"'
            ' stroke-linejoin="round" stroke-linecap="round"' % w)


def halo_figure(svg):
    """Add a halo to every unstroked <text>. Returns (new_svg, n, skipped)."""
    n = 0
    skipped = 0

    def one(m):
        nonlocal n, skipped
        attrs, close = m.group(1), m.group(2)
        if "stroke" in attrs or "paint-order" in attrs:
            skipped += 1
            return m.group(0)
        size = SIZE.search(attrs)
        size = float(size.group(1)) if size else 12.0
        n += 1
        return "<text%s%s%s>" % (attrs, halo_attrs(size), close)

    return TEXT.sub(one, svg), n, skipped


def documents():
    """Every data file, as a parsed document, keyed by path."""
    out = {}
    for path in sorted(V.DATA.glob("*/*.json")):
        if path.name.startswith("_"):
            continue
        out[path] = json.loads(path.read_text(encoding="utf-8"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--apply", action="store_true")
    ap.add_argument("--quiet", action="store_true",
                    help="print only the summary")
    args = ap.parse_args(argv)

    docs = documents()
    items = labels = skipped = changed_files = 0
    for path, doc in docs.items():
        touched = 0
        for q in doc.get("questions", []):
            fig = q.get("figure") or {}
            if fig.get("type") != "svg":
                continue
            content = fig.get("content") or ""
            new, n, sk = halo_figure(content)
            skipped += sk
            if not n:
                continue
            items += 1
            labels += n
            if not args.quiet:
                print("   %-18s %-2d labels  (%s)" % (q["id"], n, path.name))
            if args.apply:
                # Only <text> opening tags may change, and only by gaining
                # attributes. Assert that rather than trusting the regex.
                if not new.lstrip().startswith("<svg") or len(new) < len(content):
                    raise SystemExit(
                        "REFUSING: halo of %s does not look like an SVG "
                        "(%d -> %d bytes)" % (q["id"], len(content), len(new)))
                fig["content"] = new
                touched += 1
        if args.apply and touched:
            path.write_text(json.dumps(doc, indent=2, ensure_ascii=False)
                            + "\n", encoding="utf-8")
            changed_files += 1

    print("\n" + "-" * 74)
    print("%d figures, %d labels given a halo, %d already stroked"
          % (items, labels, skipped))
    if args.apply:
        print("wrote %d data file(s)" % changed_files)
    else:
        print("dry run -- nothing written (pass --apply)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
