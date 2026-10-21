"""Render figures into contact sheets so a human can look at them.

A text audit cannot see a clipped curve, a label sitting on top of another
label, or a figure that prints its own answer. The only reliable check is to
put the figures on a page and look at them, which is what this does: it writes
one HTML grid, screenshots it with headless Chrome, and leaves a PNG per sheet.

The cell is sized from the figure's own viewBox -- an inline SVG that has a
viewBox and no width collapses to 300x150 in some contexts, so the sheet sets
the size explicitly rather than trusting the default.

Usage
-----
    # every figure carrying a "$" label (the ones MathJax was eating)
    python3 tools/figure_contact_sheet.py --dollar

    # specific items
    python3 tools/figure_contact_sheet.py --ids PHYS-E.5-801,MATH-AHL3.18-802

    # everything the readability screen flagged
    python3 tools/figure_contact_sheet.py --flagged

    # all svg figures
    python3 tools/figure_contact_sheet.py --all

Sheets land in --out (default /tmp/figsheet). Read them; do not trust the
screen alone.
"""

import argparse
import html
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import validate as V  # noqa: E402
import figure_readability_scan as R  # noqa: E402

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CELL_W, CELL_H = 620, 330


def pick(rows, mode, ids):
    want = {s.strip() for s in (ids or "").split(",") if s.strip()}
    # The screen measures every figure once; asking it per figure would re-probe
    # the renderer a hundred and eighty times.
    flagged = R.scan() if mode == "flagged" else {}
    out = []
    for q in rows:
        fig = q.get("figure") or {}
        if fig.get("type") != "svg":
            continue
        if mode == "ids" and q["id"] not in want:
            continue
        if mode == "dollar" and "$" not in (fig.get("content") or ""):
            continue
        if mode == "flagged" and q["id"] not in flagged:
            continue
        out.append(q)
    return out


def sheet_html(items):
    cells = []
    for q in items:
        svg = (q["figure"].get("content") or "")
        cells.append(
            "<figure><figcaption>%s</figcaption>"
            "<div class='cell'>%s</div></figure>"
            % (html.escape(q["id"]), svg))
    return ("<!doctype html><meta charset='utf-8'><style>"
            "body{margin:0;background:#fff;font:13px ui-sans-serif,system-ui;"
            "display:grid;grid-template-columns:repeat(2,%dpx);gap:10px;"
            "padding:10px}"
            "figure{margin:0;border:1px solid #e2e8f0;border-radius:6px;"
            "padding:6px}"
            "figcaption{color:#0f172a;font-weight:600;padding:2px 0 6px}"
            ".cell{width:%dpx;height:%dpx;display:flex;align-items:center}"
            ".cell svg{width:100%%;height:auto;max-height:%dpx;display:block}"
            "</style><body>%s</body>"
            % (CELL_W, CELL_W, CELL_H, CELL_H, "".join(cells)))


def main(argv=None):
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--all", action="store_true")
    g.add_argument("--dollar", action="store_true")
    g.add_argument("--flagged", action="store_true")
    g.add_argument("--ids")
    ap.add_argument("--per-sheet", type=int, default=6)
    ap.add_argument("--out", default="/tmp/figsheet")
    args = ap.parse_args(argv)

    mode = ("ids" if args.ids else "dollar" if args.dollar
            else "flagged" if args.flagged else "all")
    items = pick([q for _f, q in V.load()], mode, args.ids)
    if not items:
        print("nothing to render")
        return 1

    out = Path(args.out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    sheets = [items[i:i + args.per_sheet]
              for i in range(0, len(items), args.per_sheet)]
    print("%d figures -> %d sheet(s) in %s" % (len(items), len(sheets), out))
    for n, group in enumerate(sheets, 1):
        page = out / ("sheet-%02d.html" % n)
        page.write_text(sheet_html(group), encoding="utf-8")
        png = out / ("sheet-%02d.png" % n)
        rows = (len(group) + 1) // 2
        subprocess.run(
            [CHROME, "--headless", "--disable-gpu", "--hide-scrollbars",
             "--force-device-scale-factor=1",
             "--window-size=%d,%d" % (2 * CELL_W + 40, rows * (CELL_H + 40) + 30),
             "--virtual-time-budget=4000",
             "--screenshot=%s" % png, "file://%s" % page],
            check=False, capture_output=True)
        print("  %s  %s" % (png.name, " ".join(q["id"] for q in group)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
