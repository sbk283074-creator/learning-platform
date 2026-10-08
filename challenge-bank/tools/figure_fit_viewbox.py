"""Grow a figure's viewBox until every label is inside it.

The defect
----------
A label placed at a coordinate the author chose from the geometry can land
outside the viewBox. The SVG clips it, so the word is simply cut off: the
rotated y-axis title on twenty figures loses its first two letters, and long
captions lose their last words. `figure_geometry_probe.py` measures this
exactly -- 26 figures, from 8 px of overflow to 92 px.

The fix
-------
Widen the viewBox to contain the labels, with a small margin, and extend the
white background rect to match. This is the paper metaphor: the drawing was
bigger than the sheet, so use a bigger sheet.

Only *labels* are fitted. A stroke that leaves the frame is deliberate -- a
decay curve is drawn past the axes and clipped on purpose -- so strokes and
fills are ignored when computing the needed box. Fitting them would shrink
every chart with a curve that runs off the plot.

A cap
-----
Expanding the viewBox shrinks the drawing when the figure is rendered at a
fixed width. Up to a fifth smaller is a fair trade for not losing a word; past
that the label is not merely overflowing, it is misplaced, and the figure needs
a human. Those are reported and left alone.

Usage
-----
    python3 tools/figure_fit_viewbox.py --check     # report, write nothing
    python3 tools/figure_fit_viewbox.py --apply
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

VIEWBOX = re.compile(
    r'viewBox="(-?[0-9.]+)[\s,]+(-?[0-9.]+)[\s,]+([0-9.]+)[\s,]+([0-9.]+)"')
# Labels must be inside by this much, so a clipped descender gets room.
MARGIN = 6.0
# Ignore an overflow smaller than this: a hairline is not worth a rescale.
# The readability screen applies the same tolerance, so the two agree on which
# figures have a label outside the frame. Defined once, in the probe.
SLACK = P.LABEL_SLACK
# Refuse to shrink the drawing by more than this fraction.
MAX_SHRINK = 0.80


def fmt(x):
    return "%g" % round(x, 2)


def fit(content, vbx, vby, vbw, vbh, boxes):
    """(new_content, note) with the viewBox grown to hold `boxes`."""
    xs, ys = [], []
    for b in boxes:
        xs += [b[0], b[2]]
        ys += [b[1], b[3]]
    if not xs:
        return None, "no labels"
    nx0, nx1 = min(xs), max(xs)
    ny0, ny1 = min(ys), max(ys)
    # How far outside the current viewBox the labels reach, before any margin.
    over_l = max(0.0, vbx - nx0)
    over_r = max(0.0, nx1 - (vbx + vbw))
    over_t = max(0.0, vby - ny0)
    over_b = max(0.0, ny1 - (vby + vbh))
    if max(over_l, over_r, over_t, over_b) <= SLACK:
        return None, "fits"
    # Only a real overflow earns the margin; a figure that already fits is not
    # touched, or every figure would gain a border it does not need.
    left = over_l + MARGIN if over_l else 0.0
    right = over_r + MARGIN if over_r else 0.0
    top = over_t + MARGIN if over_t else 0.0
    bottom = over_b + MARGIN if over_b else 0.0

    new_w, new_h = vbw + left + right, vbh + top + bottom
    shrink = min(vbw / new_w, vbh / new_h)
    if shrink < MAX_SHRINK:
        return None, ("needs %.0f%% shrink -- misplaced label, fix by hand"
                      % (100 * (1 - shrink)))

    nvbx, nvby = vbx - left, vby - top
    old = 'viewBox="%s %s %s %s"' % (fmt(vbx), fmt(vby), fmt(vbw), fmt(vbh))
    new = 'viewBox="%s %s %s %s"' % (fmt(nvbx), fmt(nvby),
                                     fmt(new_w), fmt(new_h))
    if old not in content:
        return None, "viewBox attribute not found verbatim"
    content = content.replace(old, new, 1)

    # Keep the white background covering the whole (now larger) sheet.
    bg = re.compile(
        r'(<rect\b[^>]*?x=")%s("[^>]*?y=")%s("[^>]*?width=")%s("[^>]*?height=")%s(")'
        % tuple(re.escape(fmt(v)) for v in (vbx, vby, vbw, vbh)))
    content, n = bg.subn(
        lambda m: "".join([m.group(1), fmt(nvbx), m.group(2), fmt(nvby),
                           m.group(3), fmt(new_w), m.group(4), fmt(new_h),
                           m.group(5)]), content, count=1)
    note = ("x %.0f..%.0f -> %.0f..%.0f, y %.0f..%.0f -> %.0f..%.0f, "
            "scale %.0f%%%s"
            % (vbx, vbx + vbw, nvbx, nvbx + new_w,
               vby, vby + vbh, nvby, nvby + new_h, 100 * shrink,
               "" if n else " (no background rect)"))
    return content, note


def documents():
    out = {}
    for path in sorted(V.DATA.glob("*/*.json")):
        if path.name.startswith("_"):
            continue
        out[path] = json.loads(path.read_text(encoding="utf-8"))
    return out


def geometry():
    rows = [q for _f, q in V.load()]
    figures = [(q["id"], q["figure"]["content"]) for q in rows
               if (q.get("figure") or {}).get("type") == "svg"]
    ids = [qid for qid, _ in figures]
    if not P.CACHE.exists():
        P.run_probe(figures, keep=P.CACHE)
    geo = json.loads(P.CACHE.read_text(encoding="utf-8"))
    if len(geo) != len(figures):
        geo = P.run_probe(figures, keep=P.CACHE)
    return {ids[g["i"]]: g for g in geo}


def main(argv=None):
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--apply", action="store_true")
    args = ap.parse_args(argv)

    geo = geometry()
    docs = documents()
    fitted = skipped = 0
    for path, doc in docs.items():
        touched = 0
        for q in doc.get("questions", []):
            fig = q.get("figure") or {}
            if fig.get("type") != "svg":
                continue
            g_ = geo.get(q["id"])
            if not g_:
                continue
            content = fig.get("content") or ""
            m = VIEWBOX.search(content)
            if not m:
                print("   %-18s NO VIEWBOX" % q["id"])
                continue
            vbx, vby, vbw, vbh = (float(x) for x in m.groups())
            boxes = [(t["x"], t["y"], t["x"] + t["w"], t["y"] + t["h"])
                     for t in g_["texts"]
                     if t["x"] is not None and (t["w"] or t["h"])]
            new, note = fit(content, vbx, vby, vbw, vbh, boxes)
            if new is None:
                if note != "fits":
                    print("   %-18s SKIP  %s" % (q["id"], note))
                    skipped += 1
                continue
            print("   %-18s %s" % (q["id"], note))
            fitted += 1
            if args.apply:
                if not new.lstrip().startswith("<svg") or len(new) < len(content):
                    raise SystemExit("REFUSING: %s does not look like an SVG"
                                     % q["id"])
                fig["content"] = new
                touched += 1
        if args.apply and touched:
            path.write_text(json.dumps(doc, indent=2, ensure_ascii=False)
                            + "\n", encoding="utf-8")

    print("\n" + "-" * 74)
    print("%d figure(s) refitted, %d left for a hand fix" % (fitted, skipped))
    if not args.apply:
        print("dry run -- nothing written (pass --apply)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
