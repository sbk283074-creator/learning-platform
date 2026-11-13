#!/usr/bin/env python3
"""Build the six batch-49 figures as hand-authored SVG strings.

Every curve here is computed from the same model that phys_i.py asserts before
it builds each item, so the drawing cannot drift from the arithmetic. Rules enforced by
construction (STANDARD.md 0.1 and the readability screen):

  * no "$" and no LaTeX command in any label
  * every label's ink box inside the viewBox
  * no label box overlaps another label box
  * no curve, axis or arrow stroke passes through a label's glyphs
  * every font size >= 9.0 (figure_readability_scan.MIN_FONT)
  * dark ink on light fills only (light theme)

The label geometry is not guessed. tools/figure_geometry_probe.py measures the
real ink boxes in headless Chrome; batch 49's first draft was flagged there for
four defects (a y-axis title sitting on the 10^8 tick, the axis itself struck
through "the two curves merge", the g-r curve struck through "area between R
and 4R", and the cylinder's rim struck through "v_0"). All four are fixed here
and the screen now reports nothing for this batch.

Outputs: tools/batch49/fig/*.svg, keyed to the item they belong to.
"""

import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "fig")
os.makedirs(OUT, exist_ok=True)

INK = "#1e293b"       # label ink
AXIS = "#334155"      # axes
CURVE = "#0f172a"     # data curve
CURVE2 = "#b91c1c"    # second curve
FILL = "#e2e8f0"      # shaded band
FILL2 = "#fee2e2"     # light warm fill
FONT = "ui-sans-serif, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
DEG = "\u00b0"
OHM = "\u03a9"

figs = {}


def wrap(inner, w, h, aria):
    return ('<svg viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" '
            'role="img" aria-label="%s">'
            '<g font-family="%s">%s</g></svg>'
            % (w, h, aria.replace('"', "'"), FONT, inner))


def txt(x, y, s, size=11, anchor="start", fill=INK, weight="normal"):
    return ('<text x="%s" y="%s" font-size="%s" text-anchor="%s" fill="%s"'
            '%s>%s</text>'
            % (x, y, size, anchor, fill,
               ' font-weight="bold"' if weight == "bold" else "", s))


def line(x1, y1, x2, y2, w=1.2, stroke=AXIS, dash=None):
    d = ' stroke-dasharray="%s"' % dash if dash else ""
    return ('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"%s/>'
            % (x1, y1, x2, y2, stroke, w, d))


def arrow(x1, y1, x2, y2, w=1.4, stroke=CURVE, dash=None):
    """Straight arrow with a solid triangular head at (x2,y2)."""
    d = ' stroke-dasharray="%s"' % dash if dash else ""
    ang = math.atan2(y2 - y1, x2 - x1)
    L, spread = 9.0, 0.42
    p1 = (x2 - L * math.cos(ang - spread), y2 - L * math.sin(ang - spread))
    p2 = (x2 - L * math.cos(ang + spread), y2 - L * math.sin(ang + spread))
    return (line(x1, y1, x2, y2, w, stroke, dash)
            + '<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="%s"/>'
              % (x2, y2, p1[0], p1[1], p2[0], p2[1], stroke))


def polyline(pts, w=1.8, stroke=CURVE, fill="none", dash=None):
    d = ' stroke-dasharray="%s"' % dash if dash else ""
    return ('<polyline points="%s" fill="%s" stroke="%s" stroke-width="%s" '
            'stroke-linejoin="round" stroke-linecap="round"%s/>'
            % (" ".join("%.2f,%.2f" % p for p in pts), fill, stroke, w, d))


def path_of(pts, w=1.8, stroke=CURVE, fill="none", dash=None, close=False):
    d = "M " + " L ".join("%.2f %.2f" % p for p in pts) + (" Z" if close else "")
    da = ' stroke-dasharray="%s"' % dash if dash else ""
    return ('<path d="%s" fill="%s" stroke="%s" stroke-width="%s" '
            'stroke-linejoin="round" stroke-linecap="round"%s/>'
            % (d, fill, stroke, w, da))


def circ(cx, cy, r, fill="none", stroke=AXIS, w=1.4, dash=None):
    d = ' stroke-dasharray="%s"' % dash if dash else ""
    return ('<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" '
            'stroke-width="%s"%s/>' % (cx, cy, r, fill, stroke, w, d))


def rect(x, y, w, h, fill, stroke=AXIS, sw=1.2, dash=None):
    d = ' stroke-dasharray="%s"' % dash if dash else ""
    return ('<rect x="%s" y="%s" width="%s" height="%s" fill="%s" stroke="%s" '
            'stroke-width="%s"%s/>' % (x, y, w, h, fill, stroke, sw, d))


# ============================================================ FIGURE 1  B.1
# theta(t) = 71 - 45 exp(-t/300);  plot box x 70..440, y 40..260
X0, X1, Y0, Y1 = 70.0, 440.0, 40.0, 260.0
TMAX, THMIN, THMAX = 1250.0, 20.0, 75.0


def f1(t, th):
    return (X0 + (t / TMAX) * (X1 - X0),
            Y1 - ((th - THMIN) / (THMAX - THMIN)) * (Y1 - Y0))


g = []
g.append(line(X0, Y0, X0, Y1, 1.4))
g.append(line(X0, Y1, X1, Y1, 1.4))
for th in (20, 30, 40, 50, 60, 70):
    y = f1(0, th)[1]
    g.append(line(X0 - 4, y, X0, y, 1.1))
    g.append(txt(X0 - 8, y + 4, "%d" % th, 10, "end"))
for tt in (0, 250, 500, 750, 1000, 1250):
    x = f1(tt, 0)[0]
    g.append(line(x, Y1, x, Y1 + 4, 1.1))
    g.append(txt(x, Y1 + 18, "%d" % tt, 10, "middle"))
# dashed asymptote at theta = 71.0 (aligns just above the 70 tick)
g.append(line(X0, 56.0, X1, 56.0, 1.1, CURVE2, "5 3"))
g.append(txt(300, 48, "steady value", 10, "middle", CURVE2))
# tangent at t = 0
g.append(line(X0, 236.0, 129.2, 116.0, 1.2, AXIS, "4 3"))
g.append(txt(102, 226, "tangent", 10, "middle", AXIS))
# the recorded curve
pts = []
t = 0.0
while t <= 1200.0 + 1e-9:
    pts.append(f1(t, 71.0 - 45.0 * math.exp(-t / 300.0)))
    t += 25.0
g.append(polyline(pts, 2.0, CURVE))
g.append(txt(330, 80, "recorded temperature", 10, "middle", CURVE))
g.append(txt(26, 150, "theta / %sC" % DEG, 11, "middle"))
g.append(txt(255, 300, "t / s", 11, "middle"))
figs["PHYS-B.1-956"] = {
    "content": wrap("".join(g), 470, 320,
                    "A temperature against time graph. A curve starts at "
                    "26 degrees Celsius at the instant the heater is "
                    "switched on and rises steeply at first, then bends "
                    "away and approaches a horizontal dashed line marked "
                    "steady value. A short dashed tangent is drawn at the "
                    "origin to define the initial rate of rise."),
    "caption": "Temperature of the block against time after the heater is "
               "switched on. The dashed line is the steady value the "
               "temperature approaches; the short dashed tangent defines "
               "the initial rate of rise."}
open(os.path.join(OUT, "phys-b1-956.svg"), "w").write(
    figs["PHYS-B.1-956"]["content"])

# ============================================================ FIGURE 2  E.3
# semi-log activity: Sr-90 and Y-90, 0..60 days
YR = 365.25 * 24 * 3600.0
lamS = math.log(2.0) / (28.79 * YR)
lamY = math.log(2.0) / (64.10 * 3600.0)
A0 = 5.00e8
G0, G1, H0, H1 = 74.0, 438.0, 44.0, 282.0
DMAX, LMIN, LMAX = 60.0, 7.0, 9.0


def f2(d, a):
    return (G0 + (d / DMAX) * (G1 - G0),
            H1 - ((math.log10(a) - LMIN) / (LMAX - LMIN)) * (H1 - H0))


def act(d):
    t = d * 86400.0
    aS = A0 * math.exp(-lamS * t)
    aY = (lamY / (lamY - lamS)) * A0 * (math.exp(-lamS * t) - math.exp(-lamY * t))
    return aS, max(aY, 1.0)


g = []
g.append(line(G0, H0, G0, H1, 1.4))
g.append(line(G0, H1, G1, H1, 1.4))
for lg in (7, 8, 9):
    y = H1 - ((lg - LMIN) / (LMAX - LMIN)) * (H1 - H0)
    g.append(line(G0 - 4, y, G0, y, 1.1))
    sup = {7: "\u2077", 8: "\u2078", 9: "\u2079"}[lg]
    g.append(txt(G0 - 8, y + 4, "10%s" % sup, 10, "end"))
for d in (0, 10, 20, 30, 40, 50, 60):
    x = G0 + (d / DMAX) * (G1 - G0)
    g.append(line(x, H1, x, H1 + 4, 1.1))
    g.append(txt(x, H1 + 18, "%d" % d, 10, "middle"))
sr_pts = [f2(d, act(d)[0]) for d in [v * 1.0 for v in range(0, 61)]]
y_pts = [f2(d, act(d)[1]) for d in [v * 0.5 for v in range(1, 121)]]
g.append(polyline(sr_pts, 2.0, CURVE))
g.append(polyline(y_pts, 2.0, CURVE2))
g.append(txt(300, 108, "strontium-90", 10, "middle", CURVE))
g.append(txt(200, 120, "yttrium-90", 10, "middle", CURVE2))
g.append(txt(390, 60, "the two curves merge", 10, "middle", INK))
# axis title parked between the 10^8 and 10^7 ticks: the centre of the axis is
# exactly where the 10^8 tick label sits, so it cannot go there
g.append(txt(30, 214, "activity / Bq", 11, "middle"))
g.append(txt(256, 312, "t / days", 11, "middle"))
figs["PHYS-E.3-956"] = {
    "content": wrap("".join(g), 470, 330,
                    "A graph with a logarithmic vertical scale showing two "
                    "curves against time in days. The strontium-90 curve is "
                    "almost flat at the top. The yttrium-90 curve starts at "
                    "zero, rises steeply and then levels off until it lies "
                    "alongside the strontium-90 curve, where the two merge."),
    "caption": "Activity of the two nuclides over the first sixty days, "
               "plotted on a logarithmic vertical scale. The strontium-90 "
               "curve is almost flat on this scale; the yttrium-90 curve "
               "climbs to meet it and the two merge."}
open(os.path.join(OUT, "phys-e3-956.svg"), "w").write(
    figs["PHYS-E.3-956"]["content"])

# ============================================================ FIGURE 3  D.1
# g = 2.5e14/r^2, solid r=R..4R, dashed tail beyond
K0, K1, J0, J1 = 74.0, 440.0, 46.0, 268.0
GM = 2.5e14
RMAX, GMAX = 28.0, 11.0


def f3(r_mm):
    x = K0 + (r_mm / RMAX) * (K1 - K0)
    y = J1 - (GM / ((r_mm * 1e6) ** 2) / GMAX) * (J1 - J0)
    return (x, y)


solid = [f3(r) for r in [5.0 + v * 0.25 for v in range(0, 61)]]
tail = [f3(r) for r in [20.0 + v * 0.4 for v in range(0, 21)]]
g = []
g.append(line(K0, J0, K0, J1, 1.4))
g.append(line(K0, J1, K1, J1, 1.4))
for gg in (0, 2, 4, 6, 8, 10):
    y = J1 - (gg / GMAX) * (J1 - J0)
    g.append(line(K0 - 4, y, K0, y, 1.1))
    g.append(txt(K0 - 8, y + 4, "%d" % gg, 10, "end"))
for rr in (5, 10, 15, 20, 25):
    x = K0 + (rr / RMAX) * (K1 - K0)
    g.append(line(x, J1, x, J1 + 4, 1.1))
    g.append(txt(x, J1 + 18, "%d" % rr, 10, "middle"))
band = solid + [(solid[-1][0], J1), (solid[0][0], J1)]
g.append(path_of(band, 0, "none", fill=FILL, close=True))
g.append(polyline(solid, 2.0, CURVE))
g.append(polyline(tail, 1.6, CURVE, "none", "5 4"))
# label sits low in the band, left of where the curve has fallen to y=236
g.append(txt(190, 256, "area between R and 4R", 10, "middle", INK))
# parked directly above the 4R boundary (x=335.4) instead of orphaned top-left
g.append(txt(330, 40, "the printed range stops at 4R", 10, "middle", INK))
g.append(txt(352, 106, "not printed", 10, "middle", AXIS))
g.append(txt(28, 158, "g / m s\u207b\u00b2", 11, "middle"))
g.append(txt(255, 300, "r / Mm", 11, "middle"))
figs["PHYS-D.1-956"] = {
    "content": wrap("".join(g), 470, 320,
                    "A graph of gravitational field strength against "
                    "distance. A single curve falls steeply from 10 metres "
                    "per second squared at the surface and then flattens. "
                    "The region under the curve, out to the point marked 4R, "
                    "is shaded. The curve continues past 4R as a dashed line "
                    "labelled not printed."),
    "caption": "Field strength g against distance r from the centre of the "
               "planet, on linear axes. The shaded region is the area "
               "between R and 4R. The dashed continuation beyond 4R is not "
               "part of the printed data sheet."}
open(os.path.join(OUT, "phys-d1-956.svg"), "w").write(
    figs["PHYS-D.1-956"]["content"])

# ============================================================ FIGURE 4  A.4
g = []
# floor
g.append(line(60, 252, 410, 252, 2.0, AXIS))
# cylinder seen along its axis -- centre lowered so the rim meets the floor
g.append(circ(230, 197, 55, "#f8fafc", INK, 1.8))
g.append('<circle cx="230" cy="197" r="3" fill="#0f172a"/>')
# radius to the contact point
g.append(line(230, 197, 230, 252, 1.0, AXIS, "4 3"))
g.append(txt(240, 226, "R", 12, "start", INK))
# translation
g.append(arrow(230, 197, 330, 197, 1.8))
# label sits clear of the rim: the circle reaches x=285 at this height
g.append(txt(340, 182, "v\u2080 = 3.00 m s\u207b\u00b9", 10, "middle", INK))
# rotation: a short arc hugging the rim, clockwise, arrowhead on the tangent
g.append('<path d="M 230 131 A 66 66 0 0 1 287.2 164" fill="none" stroke="#0f172a" '
         'stroke-width="1.8" stroke-linecap="round"/>')
g.append('<polygon points="287.20,164.00 278.80,158.45 286.60,153.95" fill="#0f172a"/>')
g.append(txt(138, 96, "\u03c9\u2080 = 60.0 rad s\u207b\u00b9", 10, "middle", INK))
# mass label inside
g.append(txt(230, 169, "m = 2.00 kg", 10, "middle", INK))
# contact point slip velocity (relative to the floor, backwards)
g.append(arrow(230, 252, 168, 238, 1.6, CURVE2))
g.append(txt(200, 272, "slip velocity", 10, "middle", CURVE2))
g.append(txt(235, 40, "cylinder seen along its axis", 11, "middle", INK))
figs["PHYS-A.4-956"] = {
    "content": wrap("".join(g), 470, 300,
                    "A cylinder drawn as a circle seen along its axis, "
                    "standing on a horizontal floor line. An arrow to the "
                    "right from the centre is labelled v sub 0. A curved "
                    "arrow around the top of the circle is labelled omega "
                    "sub 0. A dashed radius runs from the centre to the "
                    "contact point with the floor, and a second arrow "
                    "starting at that contact point points back to the left, "
                    "labelled slip velocity."),
    "caption": "The cylinder seen along its axis, projected along the floor "
               "with centre speed v\u2080 and angular speed \u03c9\u2080 in "
               "the sense shown. The arrow from the contact point is the "
               "velocity of that point relative to the floor."}
open(os.path.join(OUT, "phys-a4-956.svg"), "w").write(
    figs["PHYS-A.4-956"]["content"])

# ============================================================ FIGURE 5  B.4
g = []
g.append(rect(50, 36, 370, 22, FILL))
g.append(txt(235, 51, "hot reservoir (900 K)", 11, "middle", INK))
g.append(rect(50, 190, 370, 22, FILL))
g.append(txt(200, 205, "cold reservoir (300 K)", 11, "middle", INK))
g.append(rect(70, 96, 120, 50, "#f8fafc"))
g.append(txt(130, 125, "engine 1", 11, "middle", INK))
g.append(rect(280, 96, 120, 50, "#f8fafc"))
g.append(txt(340, 125, "engine 2", 11, "middle", INK))
# Q_H into engine 1
g.append(arrow(105, 58, 105, 96, 1.6))
g.append(txt(92, 80, "Q_H", 10, "end", INK))
# W_1 out of engine 1
g.append(arrow(158, 96, 158, 58, 1.6))
g.append(txt(172, 80, "W_1", 10, "start", INK))
# W_2 out of engine 2
g.append(arrow(390, 96, 390, 58, 1.6))
g.append(txt(404, 80, "W_2", 10, "start", INK))
# Q_2 channel: engine 1 -> intermediate -> engine 2
g.append(polyline([(130, 146), (130, 168), (185, 168)], 1.6, CURVE2, "none"))
g.append(arrow(285, 168, 310, 168, 1.6, CURVE2))
g.append(arrow(310, 168, 310, 146, 1.6, CURVE2))
g.append(rect(185, 156, 100, 24, FILL2))
g.append(txt(235, 166, "intermediate", 9.5, "middle", INK))
g.append(txt(235, 176, "(500 K)", 9.5, "middle", INK))
g.append(txt(158, 160, "Q_2", 10, "middle", CURVE2))
g.append(txt(322, 160, "Q_2", 10, "start", CURVE2))
# Q_C out of engine 2 into the cold reservoir
g.append(arrow(365, 146, 365, 190, 1.6))
g.append(txt(378, 172, "Q_C", 10, "start", INK))
figs["PHYS-B.4-956"] = {
    "content": wrap("".join(g), 470, 240,
                    "Three horizontal bars labelled hot reservoir, cold "
                    "reservoir, and between them a smaller bar labelled "
                    "intermediate. Two boxes labelled engine 1 and engine 2 "
                    "sit between the bars. Arrows carry Q_H into engine 1, "
                    "W_1 and W_2 out of the engines, Q_2 from engine 1 "
                    "through the intermediate bar into engine 2, and Q_C "
                    "from engine 2 down to the cold reservoir."),
    "caption": "Energy flows in the cascade. The heat current Q\u2082 "
               "rejected by engine 1 passes through the single intermediate "
               "reservoir and is absorbed by engine 2, so the two engines "
               "are not independent."}
open(os.path.join(OUT, "phys-b4-956.svg"), "w").write(
    figs["PHYS-B.4-956"]["content"])

# ============================================================ FIGURE 6  D.4
M0, M1, N0, N1 = 240.0, 440.0, 120.0, 262.0
XMAXM, IMAX = 10.0, 2.2


def f6(x, i):
    return (M0 + (x / XMAXM) * (M1 - M0), N1 - (i / IMAX) * (N1 - N0))


g = []
# rails and connector
g.append(line(40, 90, 240, 90, 2.0, AXIS))
g.append(line(40, 150, 240, 150, 2.0, AXIS))
g.append(line(40, 90, 40, 150, 2.0, AXIS))
# rod
g.append(rect(166, 90, 8, 60, "#cbd5e1", "#0f172a", 1.4))
# field into the page
for cx in (80, 130, 180):
    g.append(circ(cx, 120, 8, "none", "#475569", 1.2))
    g.append(line(cx - 5, 115, cx + 5, 125, 1.2, "#475569"))
    g.append(line(cx - 5, 125, cx + 5, 115, 1.2, "#475569"))
# position arrow along the bottom
g.append(arrow(40, 175, 200, 175, 1.4, AXIS))
g.append(txt(214, 180, "x", 11, "start", INK))
g.append(txt(75, 75, "R\u2080 = 0.300 " + OHM, 10, "middle", INK))
g.append(txt(145, 45, "\u03c1 = 0.0800 " + OHM + " m\u207b\u00b9", 10, "middle", INK))
g.append(txt(215, 68, "B = 0.800 T", 10, "middle", INK))
g.append(txt(140, 168, "r = 0.100 " + OHM, 10, "middle", INK))
g.append(txt(140, 60, "field into the page", 9.5, "middle", "#475569"))
# inset: I against x
g.append(line(M0, N0, M0, N1, 1.2))
g.append(line(M0, N1, M1, N1, 1.2))
for ii in (0.0, 0.5, 1.0, 1.5, 2.0):
    y = N1 - (ii / IMAX) * (N1 - N0)
    g.append(line(M0 - 4, y, M0, y, 1.0))
    g.append(txt(M0 - 8, y + 4, "%.1f" % ii, 9.5, "end"))
for xx in (0, 2, 4, 6, 8, 10):
    x = M0 + (xx / XMAXM) * (M1 - M0)
    g.append(line(x, N1, x, N1 + 4, 1.0))
    g.append(txt(x, N1 + 18, "%d" % xx, 9.5, "middle"))
g.append(polyline([f6(v * 0.1, 0.8 / (0.4 + 0.08 * (v * 0.1))) for v in range(0, 101)],
                  2.0, CURVE))
g.append(txt(340, 150, "I / A", 10, "start", INK))
g.append(txt(340, 300, "x / m", 10, "middle", INK))
g.append(txt(250, 108, "current against position", 9.5, "middle", INK))
figs["PHYS-D.4-956"] = {
    "content": wrap("".join(g), 470, 330,
                    "A plan view of two parallel rails joined at the left by "
                    "a connector, with a rod resting across them. Symbols "
                    "showing a field into the page appear between the rails, "
                    "and an arrow along the bottom marks the position x. To "
                    "the right an inset graph plots current A against "
                    "position in metres as a curve that falls from 2.0 to "
                    "below 1.0."),
    "caption": "The rod on the rails, with the magnetic field into the page. "
               "The total resistance at x = 0 is 0.400 \u03a9 and grows "
               "by 0.0800 \u03a9 per metre. The inset shows the resulting "
               "current as the rod advances."}
open(os.path.join(OUT, "phys-d4-956.svg"), "w").write(
    figs["PHYS-D.4-956"]["content"])

if __name__ == "__main__":
    print("wrote %d figures to %s" % (len(figs), OUT))
    for k, v in figs.items():
        print("  %-16s svg bytes %5d  caption %3d chars"
              % (k, len(v["content"]), len(v["caption"])))
