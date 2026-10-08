"""Measure figure geometry exactly, in the browser, instead of guessing.

`figure_readability_scan.py` estimates a label's width from a per-character
constant, which is fine for spotting a label that runs off the canvas but too
crude to trust for overlap: it reports "2" and "3" colliding when they are two
adjacent tick labels 5 px apart. This tool asks the renderer instead.

Every figure is written into one page, each <svg> pinned to its viewBox size,
and a script walks the DOM:

  * `getBBox()` gives every <text> its real ink box, so no width table is
    needed and rotated labels come out right for free;
  * `getTotalLength()` + `getPointAtLength()` turn every stroked shape into a
    polyline, so a stroke crossing a label is tested against the actual curve
    rather than against a bounding box.

The result is written to JSON and the checks are then run in Python on exact
numbers. This is the same screen as `figure_readability_scan.py`, with the
estimates replaced by measurements, so the two should agree on the shape of the
report and disagree only where the estimate was wrong.

Usage
-----
    python3 tools/figure_geometry_probe.py                 # probe and report
    python3 tools/figure_geometry_probe.py --json OUT.json # keep the geometry
    python3 tools/figure_geometry_probe.py --refresh       # ignore the cache

The probe needs headless Chrome and takes a few seconds; the geometry is cached
in /tmp so repeated reports are instant.
"""

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import validate as V  # noqa: E402

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CACHE = Path("/tmp/figure_geometry.json")
OVERLAP_MIN = 12.0
# ...and the intersection must also be this thick in BOTH directions. Two lines
# of one stacked caption sit 11 px apart at font-size 10, so their layout boxes
# -- getBBox() returns the font's full ascent-to-descent box, not the ink --
# touch by about 1 px. That is ordinary leading, not a collision, and reporting
# it made the screen cry wolf on figures that read perfectly. Real glyph
# collisions in this bank measure 2.9 px or more.
MIN_CROSS = 2.5
# A glyph box reaching this far past the viewBox is not clipped text: the box
# already carries the font's ascender and descender padding, so a 1-2 px
# overhang is layout, not ink. `figure_fit_viewbox.py` uses the same number to
# decide whether a figure needs a bigger frame, and the two must agree or one
# of them is lying.
LABEL_SLACK = 3.0
# The viewBox origin is not always (0, 0): two figures crop with
# viewBox="0 42 470 140" and viewBox="40 102 438 200". Reading only the width
# and height makes every label in those figures look off-canvas.
VIEWBOX = re.compile(
    r'viewBox="(-?[0-9.]+)[\s,]+(-?[0-9.]+)[\s,]+([0-9.]+)[\s,]+([0-9.]+)"')

PROBE_JS = r"""
(function () {
  // Pin every <svg> to exactly its viewBox size. The figures carry no
  // width/height attribute, so left alone each one renders at the CSS default
  // and getCTM() then folds in the viewBox-to-viewport scale -- which puts the
  // measured boxes in screen pixels, not viewBox units, and silently shifted
  // every number by the scale factor. At viewBox size the only residue is a
  // translate of the viewBox origin, which `box` adds back.
  document.querySelectorAll("svg").forEach(function (svg) {
    const vb = svg.viewBox.baseVal;
    if (vb && vb.width) {
      svg.setAttribute("width", vb.width);
      svg.setAttribute("height", vb.height);
    }
  });

  // getBBox() is measured in the element's OWN user space, so a label with
  // transform="rotate(-90 ...)" comes back lying on its side. Map the four
  // corners through getCTM() -- which does include the element's own transform
  // -- to get the box in the space the viewBox is quoted in.
  function box(el) {
    let b = null;
    try { b = el.getBBox(); } catch (e) { return null; }
    const m = el.getCTM();
    const svg = el.ownerSVGElement;
    const o = svg ? svg.viewBox.baseVal : { x: 0, y: 0 };
    const ox = o ? o.x : 0, oy = o ? o.y : 0;
    if (!m) return { x: b.x + ox, y: b.y + oy, w: b.width, h: b.height };
    const pts = [[b.x, b.y], [b.x + b.width, b.y],
                 [b.x + b.width, b.y + b.height], [b.x, b.y + b.height]];
    const xs = pts.map(function (p) { return m.a * p[0] + m.c * p[1] + m.e + ox; });
    const ys = pts.map(function (p) { return m.b * p[0] + m.d * p[1] + m.f + oy; });
    const x0 = Math.min.apply(null, xs), x1 = Math.max.apply(null, xs);
    const y0 = Math.min.apply(null, ys), y1 = Math.max.apply(null, ys);
    return { x: x0, y: y0, w: x1 - x0, h: y1 - y0 };
  }

  const out = [];
  document.querySelectorAll("svg").forEach(function (svg, si) {
    const vb = svg.viewBox.baseVal;
    const texts = [];
    svg.querySelectorAll("text").forEach(function (t) {
      const b = box(t);
      texts.push({
        s: t.textContent,
        x: b ? b.x : null, y: b ? b.y : null,
        w: b ? b.w : null, h: b ? b.h : null,
        size: parseFloat(getComputedStyle(t).fontSize) || 0,
        fill: getComputedStyle(t).fill,
        halo: t.hasAttribute("paint-order")
      });
    });
    const strokes = [];
    svg.querySelectorAll("line,path,polyline,polygon,rect,circle,ellipse").forEach(
      function (e) {
        const cs = getComputedStyle(e);
        const sw = parseFloat(cs.strokeWidth) || 0;
        if (cs.stroke === "none" || sw === 0) return;
        const m = e.getCTM();
        const ox = vb.x, oy = vb.y;
        function w(px, py) {
          return m ? [m.a * px + m.c * py + m.e + ox,
                      m.b * px + m.d * py + m.f + oy] : [px + ox, py + oy];
        }
        const pts = [];
        try {
          if (e.tagName === "line") {
            pts.push(w(+e.getAttribute("x1"), +e.getAttribute("y1")));
            pts.push(w(+e.getAttribute("x2"), +e.getAttribute("y2")));
          } else {
            const L = e.getTotalLength();
            const n = Math.max(2, Math.ceil(L / 5));
            for (let i = 0; i <= n; i++) {
              const p = e.getPointAtLength(L * i / n);
              pts.push(w(p.x, p.y));
            }
          }
        } catch (err) { return; }
        if (pts.length > 1) strokes.push({ tag: e.tagName, pts: pts, sw: sw });
      });
    const fills = [];
    svg.querySelectorAll("rect,circle,ellipse,polygon,path").forEach(function (e) {
      const cs = getComputedStyle(e);
      if (cs.fill === "none" || cs.fillOpacity === "0") return;
      const b = box(e);
      if (!b) return;
      const alpha = (parseFloat(cs.fillOpacity) || 1) *
                    (parseFloat(cs.opacity) || 1);
      fills.push({ tag: e.tagName, x: b.x, y: b.y, w: b.w, h: b.h,
                   fill: cs.fill, alpha: alpha });
    });
    out.push({ i: si, vb: [vb.x, vb.y, vb.width, vb.height], texts: texts,
               strokes: strokes, fills: fills });
  });
  const el = document.createElement("pre");
  el.id = "probe-out";
  el.textContent = JSON.stringify(out);
  document.body.appendChild(el);
})();
"""


def build_page(figures):
    """One HTML page holding every figure at its natural size."""
    parts = []
    for qid, content in figures:
        m = VIEWBOX.search(content)
        w, h = (m.group(3), m.group(4)) if m else ("680", "300")
        parts.append(
            "<div style='width:%spx;height:%spx;background:#fff'>%s</div>"
            % (w, h, content))
    return ("<!doctype html><meta charset='utf-8'>"
            "<body style='margin:0;background:#fff'>"
            + "".join(parts)
            + "<script>" + PROBE_JS + "</script></body>")


def run_probe(figures, keep=None):
    html = build_page(figures)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False,
                                     encoding="utf-8") as fh:
        fh.write(html)
        tmp = Path(fh.name)
    try:
        res = subprocess.run(
            [CHROME, "--headless", "--disable-gpu", "--virtual-time-budget=20000",
             "--dump-dom", "file://" + str(tmp)],
            capture_output=True, text=True, timeout=300)
        dom = res.stdout
    finally:
        tmp.unlink(missing_ok=True)
    m = re.search(r'<pre id="probe-out">(.*?)</pre>', dom, re.S)
    if not m:
        raise SystemExit("probe produced no output -- is Chrome installed?")
    raw = m.group(1)
    # --dump-dom escapes the JSON payload inside the <pre>
    for a, b in (("&amp;", "&"), ("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"')):
        raw = raw.replace(a, b)
    geo = json.loads(raw)
    if keep:
        Path(keep).write_text(json.dumps(geo), encoding="utf-8")
    return geo


def rect_overlap(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return w * h if w > 0 and h > 0 else 0.0


def seg_rect_cut(p, q, box):
    """(length, fraction down the box) of segment p-q inside box, or None."""
    x1, y1 = p
    x2, y2 = q
    xmin, ymin, xmax, ymax = box
    dx, dy = x2 - x1, y2 - y1
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, x1 - xmin), (dx, xmax - x1),
                   (-dy, y1 - ymin), (dy, ymax - y1)):
        if pp == 0:
            if qq < 0:
                return None
            continue
        r = qq / pp
        if pp < 0:
            if r > t1:
                return None
            t0 = max(t0, r)
        else:
            if r < t0:
                return None
            t1 = min(t1, r)
    if t0 > t1:
        return None
    ax, ay = x1 + t0 * dx, y1 + t0 * dy
    bx, by = x1 + t1 * dx, y1 + t1 * dy
    length = ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5
    h = ymax - ymin
    return length, (((ay + by) / 2.0 - ymin) / h if h else 0.0)


def luminance(colour, alpha=1.0):
    """Perceived lightness of a fill, composited over white.

    alpha matters: #b45309 at 16% opacity is a pale peach on a white page, not
    a dark brown, and a label on it is perfectly legible. Reading the hex alone
    turns every tint into a false alarm.
    """
    m = re.fullmatch(r"rgba?\(([^)]*)\)", (colour or "").strip())
    if not m:
        return None
    parts = [p.strip() for p in m.group(1).split(",")]
    if len(parts) < 3:
        return None
    try:
        r, g, b = (float(p) / 255.0 for p in parts[:3])
    except ValueError:
        return None
    if len(parts) > 3:
        try:
            alpha *= float(parts[3])
        except ValueError:
            pass
    r = r * alpha + (1 - alpha)
    g = g * alpha + (1 - alpha)
    b = b * alpha + (1 - alpha)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def analyse(geo, ids):
    """Report on a raw probe list -- the CLI entry point."""
    return analyse_geo({ids[g["i"]]: g for g in geo})


def analyse_geo(geo):
    """{id: {kind: [message]}} for the measured overlaps, crossings and clips."""
    report = {}
    for qid, fig in geo.items():
        vbx, vby, vbw, vbh = fig["vb"]
        probs = {k: [] for k in ("overlap", "crossed", "darkfill", "offcanvas",
                                "haloed")}
        boxes = []
        for t in fig["texts"]:
            if t["x"] is None or not (t["w"] or t["h"]):
                continue
            box = (t["x"], t["y"], t["x"] + t["w"], t["y"] + t["h"])
            boxes.append((t, box))
            if (box[0] < vbx - LABEL_SLACK or box[2] > vbx + vbw + LABEL_SLACK
                    or box[1] < vby - LABEL_SLACK
                    or box[3] > vby + vbh + LABEL_SLACK):
                probs["offcanvas"].append(
                    "%r box x %.0f..%.0f y %.0f..%.0f outside %.0f..%.0f x %.0f..%.0f"
                    % (t["s"], box[0], box[2], box[1], box[3],
                       vbx, vbx + vbw, vby, vby + vbh))
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                a = rect_overlap(boxes[i][1], boxes[j][1])
                w = (min(boxes[i][1][2], boxes[j][1][2])
                     - max(boxes[i][1][0], boxes[j][1][0]))
                h = (min(boxes[i][1][3], boxes[j][1][3])
                     - max(boxes[i][1][1], boxes[j][1][1]))
                if a > OVERLAP_MIN and min(w, h) >= MIN_CROSS:
                    probs["overlap"].append(
                        "%r and %r overlap by %.0f px^2"
                        % (boxes[i][0]["s"], boxes[j][0]["s"], a))
        for st in fig["strokes"]:
            pts = st["pts"]
            for t, box in boxes:
                best = None
                for k in range(len(pts) - 1):
                    cut = seg_rect_cut(pts[k], pts[k + 1], box)
                    if cut and (best is None or cut[0] > best[0]):
                        best = cut
                if best and 0.15 <= best[1] <= 0.85:
                    # A label with a white halo painted behind its fill knocks
                    # the stroke out and stays readable: that is the fix, not
                    # the defect. Still counted, so the total says how much the
                    # halo is carrying.
                    kind = "haloed" if t.get("halo") else "crossed"
                    probs[kind].append(
                        "%r struck through by a %s (%.0f px at %.0f%%)"
                        % (t["s"], st["tag"].lower(), best[0], 100 * best[1]))
        # A label is lost only if the ink and the thing behind it are both
        # dark. Two traps: white ink on a coloured bar is deliberate and fine,
        # and a bar drawn as a dark rect with a lighter overlay on top shows
        # the overlay, so the topmost covering fill is the one that counts.
        for t, box in boxes:
            cx = (box[0] + box[2]) / 2.0
            cy = (box[1] + box[3]) / 2.0
            tlum = luminance(t.get("fill") or "")
            if tlum is not None and tlum >= 0.45:
                continue
            top = None
            for fl in fig["fills"]:
                if (fl["x"] <= cx <= fl["x"] + fl["w"]
                        and fl["y"] <= cy <= fl["y"] + fl["h"]):
                    top = fl
            if top is None:
                continue
            lum = luminance(top["fill"], top.get("alpha", 1.0))
            if lum is not None and lum < 0.45:
                probs["darkfill"].append(
                    "%r (%s ink) sits on a %s fill %s"
                    % (t["s"], t.get("fill"), top["tag"], top["fill"]))
        if any(probs.values()):
            report[qid] = probs
    return report


def geometry(figures=None, refresh=False):
    """{id: geometry} for every svg figure, probing Chrome if the cache is cold.

    Imported by the other figure tools so that there is exactly one measurement
    of what a figure looks like. An estimate that disagrees with the renderer is
    worse than no screen at all: it reports defects that are not there and the
    reader stops believing the ones that are.
    """
    if figures is None:
        rows = [q for _f, q in V.load()]
        figures = [(q["id"], q["figure"]["content"]) for q in rows
                   if (q.get("figure") or {}).get("type") == "svg"]
    ids = [qid for qid, _ in figures]
    geo = None
    if CACHE.exists() and not refresh:
        try:
            geo = json.loads(CACHE.read_text(encoding="utf-8"))
        except ValueError:
            geo = None
        if geo is not None and len(geo) != len(figures):
            geo = None
    if geo is None:
        geo = run_probe(figures, keep=CACHE)
    return {ids[g["i"]]: g for g in geo}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true",
                    help="re-probe even if a cached geometry exists")
    ap.add_argument("--json", help="also write the raw geometry here")
    ap.add_argument("--kind", help="restrict the report to one check")
    args = ap.parse_args(argv)

    rows = [q for _f, q in V.load()]
    figures = [(q["id"], q["figure"]["content"]) for q in rows
               if (q.get("figure") or {}).get("type") == "svg"]
    ids = [qid for qid, _ in figures]

    if CACHE.exists() and not args.refresh:
        geo = json.loads(CACHE.read_text(encoding="utf-8"))
        if len(geo) != len(figures):
            geo = None
    else:
        geo = None
    if geo is None:
        print("probing %d figures in headless Chrome ..." % len(figures))
        geo = run_probe(figures, keep=args.json or CACHE)

    report = analyse(geo, ids)
    kinds = ("overlap", "crossed", "darkfill", "offcanvas", "haloed")
    if args.kind:
        kinds = (args.kind,)

    totals = {k: 0 for k in ("overlap", "crossed", "darkfill", "offcanvas",
                             "haloed")}
    for qid in sorted(report):
        probs = report[qid]
        if not any(probs[k] for k in kinds):
            continue
        print("\n%s" % qid)
        for kind in kinds:
            for msg in probs[kind]:
                print("   %-10s %s" % (kind, msg))
    for qid, probs in report.items():
        for k in totals:
            if probs[k]:
                totals[k] += 1

    print("\n" + "-" * 78)
    print("exact geometry, %d svg figures measured" % len(figures))
    print("   figures with a problem : %d" % len(report))
    for k in ("crossed", "haloed", "overlap", "darkfill", "offcanvas"):
        print("   %-22s : %d" % (k, totals[k]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
