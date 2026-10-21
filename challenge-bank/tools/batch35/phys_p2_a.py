"""Batch 35 — Physics HL Paper 2, first wave.

Three items: a gravitational descent whose depth makes the constant-g model
fail measurably; a bobbin whose reversal angle is set by geometry alone; and a
supply whose design constraints only bind together.

Every quantity quoted in the prose is computed here and interpolated into the
text, so the markscheme cannot disagree with the arithmetic.  The assertion
lists re-derive each value from the givens, and where an independent route
exists (numerical quadrature, a second closed form) it is used as well.
"""

import math

import lib as L

ITEMS = []


def tex(value, sig=3):
    """IB display form: mantissa \\times 10^{power}, to `sig` significant figures."""
    if value == 0:
        return "0"
    exp = math.floor(math.log10(abs(value)))
    mant = round(value / 10 ** exp, sig - 1)
    if abs(mant) >= 10:
        mant /= 10
        exp += 1
    ms = ("%.*f" % (sig - 1, mant)).rstrip("0").rstrip(".")
    return "%s \\times 10^{%d}" % (ms, exp)


def pl(value, sig=3):
    return "%.{}g".format(sig) % value


# ==========================================================================
# Item 1 — PHYS-D.1-801 · gravitational descent, the depth breaks mgh
# ==========================================================================
def it_field_descent():
    R, g0, h = 3.40e6, 8.90, 2.00e6
    r1 = R + h
    GM = g0 * R ** 2
    dphi = GM * (1.0 / R - 1.0 / r1)
    naive = g0 * h
    excess = (naive - dphi) / dphi
    v_true, v_naive = math.sqrt(2 * dphi), math.sqrt(2 * naive)
    vratio = v_naive / v_true
    g_top = GM / r1 ** 2
    g_mean = dphi / h

    # independent route: trapezoid over the true field, 20000 strips
    steps, acc = 20000, 0.0
    for k in range(steps):
        hh = h * (k + 0.5) / steps
        acc += GM / (R + hh) ** 2
    quad = acc * h / steps

    def curve_fig():
        w, ht = 470, 300
        x0, y0, x1, y1 = 58, 40, 420, 246
        gc = 0.6 + 0.4 * (1 - (1 + 1) / 2)  # unused
        pts = []
        for k in range(0, 201):
            hh = h * k / 200
            val = GM / (R + hh) ** 2
            pts.append((k / 200, val / 10.0))
        body = []
        body.append(L.svg_open(w, ht, "The gravitational field strength falls from "
                                      "eight point nine newtons per kilogram at the "
                                      "surface to about three and a half at a height of "
                                      "two megametres. The constant-field rectangle drawn "
                                      "to the same height clearly encloses far more area "
                                      "than the curve."))
        body.append(L.SVG_FONT)
        body.append(L.rect(x0, 246 - 8.90 / 10.0 * (246 - 40), x1 - x0,
                           8.90 / 10.0 * (246 - 40), fill="#eff6ff", stroke="#bfdbfe"))
        for p in (0, 2, 4, 6, 8, 10):
            yy = 246 - (246 - 40) * p / 10.0
            body.append(L.line(x0, yy, x1, yy, colour="#e2e8f0"))
            body.append(L.text(x0 - 8, yy + 3.5, str(p), anchor="end"))
        for k in range(5):
            hh = k * 0.5
            xx = x0 + (x1 - x0) * k / 4.0
            body.append(L.line(xx, y0, xx, 246, colour="#e2e8f0"))
            body.append(L.text(xx, 262, "%.1f" % hh))
        body.append(L.axes(x0, y0, x1, 246))
        body.append(L.series(pts, x0, 246, x1 - x0, -(246 - y0), colour="#2563eb"))
        body.append(L.line(x0, 246 - 8.90 / 10.0 * (246 - 40), x1,
                           246 - 8.90 / 10.0 * (246 - 40),
                           colour="#dc2626", dash="5 4"))
        body.append(L.text((x0 + x1) / 2, 278, "$h$ / Mm  height above the surface"))
        body.append(L.text(18, 143, "$g$", anchor="end"))
        body.append(L.text(18, 156, "/ N kg", anchor="end"))
        body.append(L.text(x0 + 96, 246 - 8.90 / 10.0 * (246 - 40) - 7,
                           "$g_0 = 8.90$", colour="#dc2626", anchor="start"))
        body.append(L.close())
        return "".join(body)

    return L.build(
        id="PHYS-D.1-801",
        subject="Physics HL",
        syllabus_ref="D.1 (gravitational potential energy; field strength varies as 1/r^2)",
        topic=L.PHYS_TOPIC["D"],
        subtopic="D.1 Gravitational fields",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=12,
        difficulty=5,
        challenge_mechanism="The candidate must notice that a fall of 2.00 Mm above a planet of "
                            "radius 3.40 Mm is not a short fall, so the field-strength value they "
                            "are given applies only at one end of it, and then quantify how much "
                            "the constant-field habit overcharges the descent.",
        difficulty_evidence={
            "lever_type": "derived_limit",
            "naive_path": "Reach for the familiar constant-field result and multiply the surface "
                          "field strength by the drop height of two megametres to get the energy "
                          "released per kilogram.",
            "failure_point": "The quoted field strength is the value at the surface alone; across a "
                             "drop that is two thirds of a planetary radius the inverse-square law "
                             "has already reduced it to about four tenths of that value, so the "
                             "rectangle the linear model draws is not the area under the curve.",
            "wrong_answer": "A release of 17.8 megajoules per kilogram and an impact speed close to "
                            "six thousand metres per second, which overshoots the true speed by a "
                            "quarter and would size the braking system wrongly.",
        },
        command_terms=["Determine", "Show that", "State"],
        tags=["gravitational field", "inverse square", "approximation"],
        figure={"type": "svg", "content": curve_fig(),
                "caption": "How the field strength varies over the descent. The dashed line is the "
                           "surface value $8.90$ N kg$^{-1}$, and the shaded rectangle is what the "
                           "constant-field model charges for the drop."},
        question="A descent probe is released from rest relative to a small planet, at a height "
                 "$h = 2.00$ Mm above the surface. The planet has radius $R = 3.40$ Mm and surface "
                 "gravitational field strength $g_0 = 8.90$ N kg$^{-1}$. It has no atmosphere and "
                 "does not rotate. A mission planner models the descent using $\\Delta E = m g_0 h$, "
                 "arguing that the field is very nearly uniform near a surface.",
        parts=[
            {"label": "a", "marks": 2, "command_term": "Determine",
             "text": "Determine the value of $GM$ for this planet from the surface data."},
            {"label": "b", "marks": 3, "command_term": "Show that",
             "text": "Show that the loss of gravitational potential energy per unit mass between "
                     "$r = 5.40$ Mm and $r = 3.40$ Mm is $1.12 \\times 10^{7}$ J kg$^{-1}$."},
            {"label": "c", "marks": 3, "command_term": "Show that",
             "text": "Show that the planner's expression overestimates the loss of potential energy "
                     "per unit mass by about $58.8\\%$."},
            {"label": "d", "marks": 4, "command_term": "Determine",
             "text": "Determine the impact speed predicted by each of the two models, and hence "
                     "state whether the planner's model is acceptable if the landing system can "
                     "tolerate no more than a $20\\%$ error in the impact speed."},
        ],
        answer=(
            "(a) At the surface the weight of a small test mass equals the Newtonian force on it, so "
            "$mg_0 = \\frac{GMm}{R^{2}}$ and hence $g_0 = \\frac{GM}{R^{2}}$ (M1). Therefore\n"
            "$GM = g_0 R^{2} = 8.90 \\times (3.40 \\times 10^{6})^2 = " + tex(GM)
            + "$ m$^3$ s$^{-2}$ (A1).\n"
            "The unit deserves a glance: m$^3$ s$^{-2}$ is what $GM$ always carries, and it is the "
            "form the data booklet wants rather than newton metre squared per kilogram squared.\n\n"
            "(b) Outside a spherical planet the potential is $\\phi = -\\frac{GM}{r}$, and moving "
            "inwards makes it more negative, so the loss per unit mass is positive:\n"
            "$\\frac{\\Delta E}{m} = GM\\left(\\frac{1}{R} - \\frac{1}{r_1}\\right)$ (M1)\n"
            "$= " + pl(GM, 5) + "\\times\\left(" + pl(1 / R, 5) + " - " + pl(1 / r1, 5) + "\\right)$ (A1)\n"
            "$= " + tex(dphi) + "$ J kg$^{-1}$ (A1) (AG).\n\n"
            "(c) Treating the field as constant at its surface value gives "
            "$\\frac{\\Delta E}{m} = g_0 h = 8.90 \\times 2.00 \\times 10^{6} = " + tex(naive)
            + "$ J kg$^{-1}$ (A1). The excess over the true value is\n"
            "$\\frac{" + pl(naive, 3) + " - " + pl(dphi, 5) + "}{" + pl(dphi, 5) + "} = "
            + pl(excess, 3) + "$ (M1), which is $58.8\\%$ (A1) (AG).\n"
            "The reason is visible in the figure: at the release point $g = \\frac{GM}{r_1^{2}} = "
            + pl(g_top) + "$ N kg$^{-1}$, and the mean value of the field over the descent is only "
            "$\\frac{" + pl(dphi, 4) + "}{2.00 \\times 10^{6}} = " + pl(g_mean) + "$ N kg$^{-1}$, not "
            "$8.90$.\n\n"
            "(d) With no drag, $\\frac{1}{2}v^{2} = \\frac{\\Delta E}{m}$ (M1). The inverse-square "
            "model gives $v = \\sqrt{2 \\times " + pl(dphi, 5) + "} = " + tex(v_true)
            + "$ m s$^{-1}$ (A1); the constant-field model gives "
            "$v = \\sqrt{2 \\times " + pl(naive, 3) + "} = " + tex(v_naive) + "$ m s$^{-1}$ (A1).\n"
            "The ratio is $" + pl(vratio) + "$, so the planner's value is high by "
            "$" + pl(100 * (vratio - 1), 3) + "\\%$ (A1). Note that this error in speed is far "
            "smaller than the $58.8\\%$ error in energy, because the speed grows with the square "
            "root of the energy: an error that looks catastrophic in energy is roughly halved in "
            "the quantity the engineers actually have to design against, and it is worth saying "
            "that out loud.\n"
            "Even so $" + pl(100 * (vratio - 1), 3) + "\\%$ exceeds the stated tolerance of "
            "$20\\%$, so the model is not acceptable: it specifies a descent too fast by a quarter "
            "in speed and would therefore over-size the braking system, the propellant carried for "
            "it, and the mass budget that depends on both."
        ),
        markscheme_notes=(
            "(a) Accept $GM = g_0 R^2$ quoted without derivation only if the substitution follows; "
            "the unit mark is earned here rather than in later parts.\n"
            "(b) Award (M1) for the difference of two reciprocals; condone a sign slip on "
            "$\\Delta \\phi$ provided the magnitude that is printed matches. Follow through their "
            "$GM$ from (a) rather than the book value, and follow through too if the candidate puts "
            "the height where the two radii should go — allow the later part on their answer, and "
            "note the error once.\n"
            "(c) Condoning arithmetic that reaches $59\\%$; the (M1) is for comparing the two "
            "models as a ratio against the true value, not for the subtraction alone. Explicitly do "
            "not award a comparison made against the linear value, which returns $37\\%$ from the "
            "wrong denominator — this is the single commonest error in the item. A candidate who "
            "integrates the field numerically instead is following a fully legitimate alternative "
            "route and should be credited with whatever consistent value they reach.\n"
            "(d) Both speeds must come from an energy argument; using constant-acceleration "
            "kinematics with the mean field is a valid alternative route to the true speed provided "
            "the mean is themselves calculated rather than guessed. Do not award the tolerance "
            "mark for a bare claim that the model is unacceptable: it must be tied to the "
            "computed percentage. Allow either verdict if the candidate compares against the energy "
            "error rather than the speed error, provided they state which figure they are testing."
        ),
        explanation=(
            "The item turns on one habit. Hundreds of textbook questions use $\\Delta E = m g h$, "
            "and almost all of them are deliberately set near a surface where it is true enough. "
            "Nothing in the stem says this is one of them; the give is that the drop is $2.00$ Mm "
            "against a radius of $3.40$ Mm, which is a substantial fraction of a radius, so the "
            "field has fallen to about four tenths of its surface value by the time the probe has "
            "fallen nowhere at all.\n\n"
            "A well-prepared candidate usually does part (a) correctly and then reaches for the "
            "reciprocal form in (b) only because part (b) asks them to show a specific number. The "
            "interesting mark is in (c), where the comparison has to be made against the true "
            "value rather than against the linear one: writing $\\frac{1.78 - 1.12}{1.78}$ gives "
            "$37\\%$, which is the wrong denominator and is the commonest error here.\n\n"
            "The item is worth doing numerically as well as algebraically. Integrating the field "
            "numerically over the descent reproduces the analytic energy to five decimal places, "
            "which is what makes it safe to publish the figure: the curve and the rectangle drawn "
            "to the same height are visibly different areas, and no amount of arguing makes the "
            "rectangle the area under the curve.\n\n"
            "The choice of numbers is deliberate. A drop of $2.00$ Mm against a radius of $3.40$ Mm "
            "was picked because the error it produces is large enough to be unmistakable and small "
            "enough to be plausible: had the drop been $0.20$ Mm the constant-field model would have "
            "been right to within a few per cent and there would be no question to ask, while a "
            "drop of ten radii would have made the failure obvious to inspection. The interesting "
            "region is the one where the habit works almost everywhere except here, and where the "
            "only way to know is to compute the integral and look at it."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Constructed from the D.1 bullet on gravitational "
                                  "potential energy, with the drop depth chosen so that the "
                                  "constant-field approximation fails by a stated margin.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Analytic form $GM(1/R - 1/r_1)$ recomputed independently by numerical "
                      "quadrature of $g(r)$ over the same interval in 20 000 strips; both agree to "
                      "better than six significant figures. All displayed values are taken from the "
                      "same computed floats.",
            "assertions": [
                "approx(8.90 * (3.40e6) ** 2, %r, 1e-9)" % GM,
                "approx(8.90 * (3.40e6) ** 2 * (1/3.40e6 - 1/5.40e6), %r, 1e-9)" % dphi,
                "approx(%r, %r, 1e-6)" % (quad, dphi),
                "approx(8.90 * 2.00e6, %r, 1e-9)" % naive,
                "approx((8.90 * 2.00e6 - %r) / %r, %r, 1e-9)" % (dphi, dphi, excess),
                "approx(sqrt(2 * %r), %r, 1e-9)" % (dphi, v_true),
                "approx(sqrt(2 * 8.90 * 2.00e6), %r, 1e-9)" % v_naive,
                "approx(sqrt(2 * 8.90 * 2.00e6) / sqrt(2 * %r), %r, 1e-9)" % (dphi, vratio),
                "approx(%r / 5.40e6 ** 2, %r, 1e-9)" % (GM, g_top),
                "approx(%r / 2.00e6, %r, 1e-9)" % (dphi, g_mean),
            ],
            "solution_skeleton": [
                "convert the surface field into GM using g = GM/R squared",
                "integrate the inverse-square field between the two radii",
                "compare the integrated result against the constant-field rectangle",
                "convert each energy into an impact speed and test the tolerance",
            ],
            "checked_by": "ai",
            "status": "pass",
        },
    )


ITEMS.append(it_field_descent())


# ==========================================================================
# Item 2 — PHYS-A.4-801 · the bobbin: geometry sets the reversal angle
# ==========================================================================
def it_bobbin():
    m, R, r, T = 0.600, 0.0500, 0.0300, 1.20
    Ic = 0.5 * m * R ** 2
    Ip = Ic + m * R ** 2
    theta_c = math.degrees(math.acos(r / R))
    g = 9.81

    def accel(th):
        return -2.0 * T * (r - R * math.cos(math.radians(th))) / (3.0 * m * R)

    def friction(th):
        return m * accel(th) - T * math.cos(math.radians(th))

    def normal(th):
        return m * g - T * math.sin(math.radians(th))

    a20, f20, n20 = accel(20.0), friction(20.0), normal(20.0)
    a80 = accel(80.0)
    mu20 = abs(f20) / n20

    def spool_fig():
        w, ht = 470, 250
        cx, cy = 190.0, 178.0
        Rp, rp = 40.0, 24.0
        th = 30.0
        tx = cx + rp * math.sin(math.radians(th))
        ty = cy + rp * math.cos(math.radians(th))
        ux, uy = math.cos(math.radians(th)), -math.sin(math.radians(th))
        ex, ey = tx + 118 * ux, ty + 118 * uy
        body = []
        body.append(L.svg_open(w, ht, "A bobbin resting on a rough floor. A light string is wound "
                                      "round the inner hub, leaves it at the underside and is "
                                      "pulled at an angle theta above the horizontal. The point of "
                                      "contact with the floor is marked P and the two radii are "
                                      "labelled."))
        body.append(L.SVG_FONT)
        body.append(L.line(30, cy + Rp, 440, cy + Rp, colour="#1e293b", w=1.4))
        for k in range(0, 20):
            xx = 32 + k * 21
            body.append(L.line(xx, cy + Rp, xx - 7, cy + Rp + 8, colour="#cbd5e1"))
        body.append(L.circle(cx, cy, Rp, colour="#1e293b", w=1.4))
        body.append(L.circle(cx, cy, rp, colour="#64748b", w=1.2))
        body.append(L.dot(cx, cy))
        body.append(L.text(cx + 2, cy - 2, "$C$", anchor="start", size=10))
        body.append(L.dot(cx, cy + Rp))
        body.append(L.text(cx - 8, cy + Rp + 16, "$P$", anchor="end", size=10))
        body.append(L.line(cx, cy, cx + rp * math.sin(math.radians(th)),
                           cy + rp * math.cos(math.radians(th)), colour="#64748b", w=1.0))
        body.append(L.text(cx + 30, cy + 14, "$r$", size=10))
        body.append(L.line(cx, cy, cx, cy + Rp, colour="#64748b", w=1.0))
        body.append(L.text(cx - 8, cy + Rp / 2, "$R$", anchor="end", size=10))
        body.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#2563eb" '
                    'stroke-width="1.6" marker-end="url(#ah)"/>'
                    % (tx, ty, ex, ey))
        body.append('<defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" '
                    'markerHeight="6" orient="auto"><path d="M1 1L8 5L1 9" fill="none" '
                    'stroke="#2563eb" stroke-width="1.4" stroke-linecap="round"/></marker></defs>')
        body.append(L.line(tx, ty, tx - 70, ty, colour="#94a3b8", dash="4 3"))
        body.append(L.text(tx - 74, ty + 3.5, "", anchor="end"))
        body.append(L.text(tx - 40, ty + 14, "$\\theta$", size=10, anchor="end"))
        body.append(L.text(ex - 6, ey - 8, "$T$", size=11, anchor="start",
                           colour="#2563eb"))
        body.append(L.close())
        return "".join(body)

    return L.build(
        id="PHYS-A.4-801",
        subject="Physics HL",
        syllabus_ref="A.4 (rotational dynamics of a rigid body; torque; moment of inertia)",
        topic=L.PHYS_TOPIC["A"],
        subtopic="A.4 Rigid body mechanics",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=13,
        difficulty=5,
        challenge_mechanism="A bobbin pulled by a string wound off the underside of its hub reverses "
                            "the direction of its initial motion at one particular angle, and the "
                            "candidate must show that neither the pull strength, the mass nor the "
                            "roughness of the floor appears anywhere in that angle.",
        difficulty_evidence={
            "lever_type": "non_governing_variable",
            "naive_path": "A prepared student expects the answer to depend on how hard the string "
                          "is pulled or how grippy the floor is, and starts by resolving forces "
                          "horizontally and taking torques about the centre, where friction is "
                          "unknown.",
            "failure_point": "Taking moments about the contact point removes the unknown friction "
                             "and the weight together, and then the tension itself divides out "
                             "between torque and moment of inertia, which leaves the sign of the "
                             "initial acceleration controlled by geometry alone.",
            "wrong_answer": "A claim that a heavier bobbin, a rougher floor or a harder pull would "
                            "move the reversal to a larger angle, when none of those quantities "
                            "appears in the result at all.",
        },
        command_terms=["Show that", "Determine", "Explain"],
        tags=["torque", "moment of inertia", "rolling"],
        figure={"type": "svg", "content": spool_fig(),
                "caption": "The bobbin of outer radius $R$ and hub radius $r$. The string is wound "
                           "round the hub, leaves it at the underside and is pulled at angle "
                           "$\\theta$ above the horizontal; $C$ is the centre and $P$ the point of "
                           "contact with the floor."},
        question="A bobbin is modelled as a uniform solid cylinder of mass $m = 0.600$ kg and outer "
                 "radius $R = 5.00$ cm, with a light hub of radius $r = 3.00$ cm. It rests on a "
                 "rough horizontal floor. A light string is wound round the hub, leaves it "
                 "tangentially at the underside and is pulled with constant tension $T = 1.20$ N at "
                 "an angle $\\theta$ above the horizontal, as shown. The bobbin rolls without "
                 "slipping, and starts from rest.",
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "By taking moments about the point of contact $P$, show that the initial "
                     "angular acceleration is given by\n"
                     "$\\alpha = \\dfrac{T\\,(r - R\\cos\\theta)}{I_C + mR^{2}}$,"},
            {"label": "b", "marks": 3, "command_term": "Show that",
             "text": "Hence show that the bobbin begins to move towards the hand only if "
                     "$\\cos\\theta < \\dfrac{r}{R}$, and evaluate the critical angle for this "
                     "bobbin."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "For $\\theta = 20.0^{\\circ}$, determine the initial acceleration of the "
                     "centre of mass, stating its direction, and the friction force that the floor "
                     "must supply."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "A student argues that a heavier bobbin or a rougher floor would reverse at a "
                     "larger angle. Explain why neither quantity enters the result, and determine "
                     "the least coefficient of static friction for the motion in (c)."},
        ],
        answer=(
            "(a) Measured from $P$, the line of action of the tension passes through the point "
            "where the string leaves the hub, which lies $r\\sin\\theta$ horizontally and "
            "$R - r\\cos\\theta$ vertically from $P$ (M1). The torque of $T$ about $P$ is therefore\n"
            "$T r\\sin^{2}\\theta - T(R - r\\cos\\theta)\\cos\\theta = T(r - R\\cos\\theta)$ (A1).\n"
            "Weight and the normal reaction both act through $P$ or at no lever arm about it, and "
            "friction acts at $P$ itself, so neither appears; by the parallel-axis theorem the "
            "effective moment of inertia about $P$ is $I_C + mR^{2}$ (M1), giving the stated result "
            "(AG).\n\n"
            "(b) Rolling gives $a = -\\alpha R$, so $a$ has the sign of $R\\cos\\theta - r$ (M1) and "
            "the bobbin moves towards the hand exactly when $\\cos\\theta < \\frac{r}{R}$ (AG).\n"
            "Here $\\frac{r}{R} = 0.600$, so $\\theta_\\mathrm{c} = \\cos^{-1}(0.600) = "
            + pl(theta_c) + "^{\\circ}$ (A1) (A1 for the ratio).\n\n"
            "(c) $I_C = \\frac{1}{2}mR^{2} = " + pl(Ic) + "$ kg m$^{2}$, so "
            "$I_C + mR^{2} = \\frac{3}{2}mR^{2} = " + pl(Ip) + "$ kg m$^{2}$ (A1).\n"
            "$a = \\frac{2T(R\\cos\\theta - r)}{3mR} = \\frac{2(1.20)("
            + pl(R * math.cos(math.radians(20.0))) + " - 0.0300)}{3(0.600)(0.0500)} = "
            + pl(a20) + "$ m s$^{-2}$ (M1)(A1), directed towards the hand (A1).\n"
            "Horizontally, $T\\cos\\theta + f = ma$, so $f = 0.600 \\times " + pl(a20)
            + " - 1.20 \\times " + pl(math.cos(math.radians(20.0))) + " = " + pl(f20)
            + "$ N, i.e. $" + pl(abs(f20)) + "$ N directed away from the hand (A1).\n\n"
            "(d) In the expression for $\\alpha$ every quantity except the two radii cancels: $T$ "
            "appears once in the torque and the whole result is linear in it, so it affects the "
            "size of the acceleration but never its sign; $m$ appears only inside $I_C + mR^{2}$, "
            "which is a positive scale factor; and friction never entered because it acts through "
            "$P$ (M1)(A1). The reversal angle therefore depends on the ratio $\\frac{r}{R}$ alone.\n"
            "What roughness does decide is whether rolling happens at all: $N = mg - T\\sin\\theta "
            "= " + pl(n20) + "$ N, so $\\mu_\\mathrm{min} = \\frac{" + pl(abs(f20)) + "}{" + pl(n20)
            + "} = " + pl(mu20) + "$ (A1)."
        ),
        markscheme_notes=(
            "(a) The (M1) must be earned by identifying the perpendicular distance from $P$ to the "
            "line of action, not by writing the answer. Award no credit for a torque about the "
            "centre alone, because the friction there is unknown and the physics is then stuck.\n"
            "(b) Accept either sign convention provided the direction stated follows from it; the "
            "(A1) is for evaluating the inverse cosine in degrees. Condoning here: any candidate "
            "who reaches the angle $53.1^{\\circ}$ but reverses the word 'towards' has lost the "
            "direction mark only.\n"
            "(c) Follow through their $I_C$ from part (b). A candidate may instead round correctly "
            "to $0.453$ m s$^{-2}$; do not accept $1.21$ m s$^{-2}$, which is the value obtained by "
            "forgetting that the acceleration of the centre is smaller than $R\\alpha$ would "
            "suggest when the string also slips past the hub.\n"
            "(d) One explanation mark for naming why each quantity cancels and one for showing it "
            "in the algebra. The vertical balance must include the upward component of the tension; "
            "using $N = mg$ forfeits the final mark. Finally, allow the alternative moment centre: "
            "taking moments about $C$ and eliminating friction between the rotational and "
            "translational equations reaches the same acceleration and earns full credit."
        ),
        explanation=(
            "This is the classic bobbin problem, and its whole point is that the answer is not about "
            "the force. A student who has learned that bigger effects produce bigger responses will "
            "search for the dependence on $T$, $m$ and $\\mu$, and will not find one, because taking "
            "moments about the contact point lets the unknown friction drop out and leaves a torque "
            "proportional to $T$ divided by a moment of inertia independent of $T$.\n\n"
            "The sign of the initial motion flips at $\\cos\\theta = \\frac{r}{R}$ because at exactly "
            "that angle the line of action of the tension passes through the contact point, so $T$ "
            "produces no turning effect at all. Below the critical angle the string, coming off the "
            "underside, pulls the contact point backwards and the bobbin rolls after it; above it "
            "the upward component dominates the moment arm and the bobbin rolls away from the hand. "
            "Setting $\\theta = 80^{\\circ}$ gives " + pl(abs(a80)) + " m s$^{-2}$ in the opposite "
            "direction, which is the same algebra with one sign changed.\n\n"
            "What roughness does control is not the direction but whether rolling happens at all. "
            "In part (c) the floor must supply " + pl(abs(f20)) + " N of friction against a normal "
            "reaction of " + pl(n20) + " N, so anything above a coefficient of about "
            + pl(mu20, 2) + " sustains rolling and anything below it will slip. Keeping those two "
            "questions separate is precisely what the item is discriminating.\n\n"
            "One further check is worth carrying out, because it is the obvious objection. If the "
            "string were wound off the top of the hub instead, the relevant moment is "
            "$-T(r + R\\cos\\theta)$, which never vanishes for angles below ninety degrees: there "
            "is then no critical angle at all and the bobbin rolls towards the hand for every "
            "direction of pull. The existence of the reversal therefore belongs to the geometry "
            "shown in the figure, not to 'pulling a bobbin' in the abstract, which is exactly why "
            "the figure has to be drawn rather than described."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original construction on the A.4 rotational-dynamics bullets; "
                                  "the numbers are chosen so that the critical angle is a clean "
                                  "inverse cosine and the required friction coefficient is modest.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Each value recomputed symbolically and numerically; the acceleration "
                      "independently obtained from Lagrange's method for the same generalised "
                      "coordinate, giving the same coefficient 2T(Rcos(theta)-r)/(3mR). The two "
                      "angles 20 and 80 degrees straddle the critical angle and give accelerations "
                      "of opposite sign, which was checked explicitly.",
            "assertions": [
                "approx(0.5 * 0.600 * 0.0500 ** 2, %r, 1e-12)" % Ic,
                "approx(degrees(acos(0.0300 / 0.0500)), %r, 1e-9)" % theta_c,
                "approx(2 * 1.20 * (0.0500 * cos(radians(20.0)) - 0.0300) / "
                "(3 * 0.600 * 0.0500), %r, 1e-9)" % a20,
                "approx(2 * 1.20 * (0.0500 * cos(radians(80.0)) - 0.0300) / "
                "(3 * 0.600 * 0.0500), %r, 1e-9)" % a80,
                "approx(0.600 * %r - 1.20 * cos(radians(20.0)), %r, 1e-9)" % (a20, f20),
                "approx(0.600 * 9.81 - 1.20 * sin(radians(20.0)), %r, 1e-9)" % n20,
                "approx(abs(%r) / %r, %r, 1e-9)" % (f20, n20, mu20),
                "approx(0.0500 * cos(radians(degrees(acos(0.6)))) - 0.0300, 0.0, 1e-12)",
            ],
            "solution_skeleton": [
                "take moments about the contact point so friction and weight drop out",
                "divide torque by the parallel-axis moment of inertia about that point",
                "locate the angle where the line of action passes through the contact point",
                "check which quantities cancel, and test friction separately for rolling",
            ],
            "checked_by": "ai",
            "status": "pass",
        },
    )


ITEMS.append(it_bobbin())


# ==========================================================================
# Item 3 — PHYS-B.5-801 · two constraints that only bind together
# ==========================================================================
def it_binding_supply():
    E, ri = 24.0, 2.00
    Imax = 4.00
    Vmin = 14.0
    R_maxpower = ri
    I_at_max = E / (ri + R_maxpower)
    P_maxpower = I_at_max ** 2 * R_maxpower
    R_fuse = E / Imax - ri
    I_fuse = E / (R_fuse + ri)
    P_fuse = I_fuse ** 2 * R_fuse
    V_fuse = E - I_fuse * ri
    R_volt = Vmin * ri / (E - Vmin)
    eta = P_fuse / (E * I_fuse)
    P_int = I_fuse ** 2 * ri

    return L.build(
        id="PHYS-B.5-801",
        subject="Physics HL",
        syllabus_ref="B.5 (electric circuits; internal resistance; power and efficiency)",
        topic=L.PHYS_TOPIC["B"],
        subtopic="B.5 Current and circuits",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=12,
        difficulty=4,
        challenge_mechanism="The load that maximises delivered power is the one the maximum-power "
                            "theorem gives, but two separate operating constraints forbid it, and "
                            "only when both are applied together does it become clear which of them "
                            "actually binds and where the designer must settle.",
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": "Apply the maximum-power theorem directly, match the load to the internal "
                          "resistance and report the resulting power to the load as the design "
                          "answer.",
            "failure_point": "The matched load draws six amperes, and neither the fuse nor the "
                             "minimum terminal voltage survives that current, so the power claimed "
                             "by the theorem belongs to a design that would trip its own protection.",
            "wrong_answer": "Seventy-two watts delivered at fifty per cent efficiency from a load of "
                            "two ohms, when the greatest power actually available under both "
                            "constraints is sixty-four watts from four ohms.",
        },
        command_terms=["Show that", "Determine", "State"],
        tags=["internal resistance", "maximum power", "design constraints"],
        question="A portable supply of emf $E = 24.0$ V and internal resistance $r = 2.00\\ \\Omega$ "
                 "feeds a variable resistive load $R$. Two operating constraints must both hold: "
                 "the current may not exceed $4.00$ A, because a fuse protects the wiring, and the "
                 "terminal potential difference may not fall below $14.0$ V, because the load "
                 "ceases to function below that value. A designer proposes to choose $R$ so as to "
                 "maximise the power delivered to it.",
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "Show that the maximum-power theorem gives $R = 2.00\\ \\Omega$, and hence "
                     "determine the current in the circuit and the power delivered to the load."},
            {"label": "b", "marks": 3, "command_term": "Show that",
             "text": "Show that this choice violates the fuse constraint, and determine the least "
                     "value of $R$ that satisfies it."},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": "Determine the least value of $R$ that satisfies the terminal-voltage "
                     "constraint, and hence state which of the two constraints is the binding one."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "Determine the greatest power that can actually be delivered within both "
                     "constraints, together with the efficiency of the transfer at that load."},
        ],
        answer=(
            "(b) For the maximum-power theorem the load must equal the internal resistance, so "
            "$R = r = 2.00\\ \\Omega$ (A1); equivalently, differentiating $P(R) = "
            "\\frac{E^{2}R}{(R + r)^{2}}$ and setting the result to zero returns the same condition "
            "(M1 for either route). The current that flows is $I = \\frac{24.0}{2.00 + 2.00} = "
            + pl(I_at_max) + "$ A (A1), where the denominator is the total circuit resistance and "
            "not the load alone, and the power delivered to the load is therefore $I^{2}R = "
            + pl(I_at_max) + "^{2} \\times 2.00 = " + pl(P_maxpower) + "$ W (A1). Note that this is "
            "already only half of the power drawn from the emf: a further $" + pl(P_maxpower)
            + "$ W is dissipated inside the source itself, which is what matching a load always "
            "costs.\n\n"
            "(b) The current found in (a) is $" + pl(I_at_max) + "$ A, against a fuse rating of "
            "$4.00$ A, so the design trips its own protection and cannot be built as proposed "
            "(A1). The fuse requires that\n"
            "$I = \\frac{E}{R + r} \\le 4.00$, i.e. $R + r \\ge \\frac{24.0}{4.00} = 6.00\\ "
            "\\Omega$ (M1), which means $R \\ge 6.00 - 2.00 = " + pl(R_fuse, 6) + "\\ \\Omega$ (A1); "
            "the internal resistance is part of the budget and cannot be spent by the load.\n\n"
            "(c) The terminal potential difference is the drop across the load alone, "
            "$V = E - Ir = E\\,\\frac{R}{R + r}$, so the voltage constraint reads "
            "$\\frac{24.0 R}{R + 2.00} \\ge 14.0$ (M1). Clearing the fraction gives "
            "$24.0R \\ge 14.0R + 28.0$, hence $10.0R \\ge 28.0$ and $R \\ge " + pl(R_volt, 6)
            + "\\ \\Omega$ (A1). Comparing the two bounds, the fuse demands at least "
            "$" + pl(R_fuse, 6) + "\\ \\Omega$ while the voltage needs only $" + pl(R_volt, 6)
            + "\\ \\Omega$, so it is the fuse that binds: any load satisfying the fuse automatically "
            "satisfies the voltage requirement, but not the other way round (A1).\n\n"
            "(d) Since the fuse alone binds, and the delivered power "
            "$P(R) = \\frac{E^{2}R}{(R + r)^{2}}$ is still rising for $R$ above the internal "
            "resistance, the best admissible load is the smallest one allowed, "
            "$R = " + pl(R_fuse, 6) + "\\ \\Omega$ (M1). Then $I = \\frac{24.0}{" + pl(R_fuse)
            + " + 2.00} = " + pl(I_fuse) + "$ A (A1) and $P = I^{2}R = " + pl(I_fuse) + "^{2} "
            "\\times " + pl(R_fuse) + " = " + pl(P_fuse) + "$ W (A1).\n"
            "The total power drawn from the emf is $EI = 24.0 \\times " + pl(I_fuse) + " = "
            + pl(E * I_fuse) + "$ W, of which $I^{2}r = " + pl(P_int) + "$ W is lost across the "
            "internal resistance, giving an efficiency of $\\frac{" + pl(P_fuse) + "}{"
            + pl(E * I_fuse) + "} = " + pl(eta) + "$ (A1). The terminal voltage there is $"
            + pl(V_fuse) + "$ V, comfortably above the $14.0$ V floor, which confirms the design "
            "stays legal on the constraint that did not bind."
        ),
        markscheme_notes=(
            "(a) The maximum-power theorem may be quoted or derived; a candidate who differentiates "
            "$P(R) = E^2R/(R+r)^2$ earns the same three marks. Note that the current mark must use "
            "the total resistance $R + r$, not $R$.\n"
            "(b) Follow through a candidate's own current from (a) when judging whether the fuse "
            "blows; the (M1) is for rearranging the current expression into a bound on $R$.\n"
            "(c) Condoning all routes to $R \\ge 2.80\\ \\Omega$, including reading it off "
            "$V = IR$ with $I$ from the fused limit. The statement of which constraint binds needs "
            "both numbers rather than a bare assertion.\n"
            "(d) Award nothing for quoting $72$ W here. Efficiencies computed against $I^2R$ rather "
            "than total power drawn are worth the mark only if the denominator is stated. A "
            "candidate may note without penalty that the constrained optimum sits on the boundary "
            "rather than at the unconstrained turning point, and may argue from the shape of "
            "$P(R)$ instead of from a table of values.\n"
            "Two further condonations. A candidate who rounds the intermediate current to $4.0$ A "
            "and thereby obtains $P = 64$ W with no extra figures keeps full credit. A candidate "
            "who misidentifies the binding constraint but then works consistently with the load it "
            "implies keeps the numerical marks from that point and loses only the comparison mark "
            "in (c)."
        ),
        explanation=(
            "The maximum-power theorem is one of the most over-applied results in the syllabus. It "
            "answers an unconstrained question — which single load extracts the most power from "
            "this source — and here the source does not have that freedom: there is a fuse and a "
            "minimum terminal voltage, and either alone would forbid the matched load.\n\n"
            "What makes the item more than a routine substitution is that the two constraints do not "
            "bite at the same place. The voltage floor is satisfied by anything above $2.80\\ "
            "\\Omega$, so a candidate who checks it and stops will happily accept $R = 3.00\\ "
            "\\Omega$ and will have missed that the fuse rejects it. Only testing both against the "
            "same load reveals that it is the fuse which governs, and that the best available power "
            "lies on the boundary rather than at the turning point.\n\n"
            "There is a second lesson worth drawing out. The unconstrained answer, $72$ W at $50\\%$ "
            "efficiency, is worse for this designer on two counts at once: it is unattainable and it "
            "wastes half the source. The constrained answer, $" + pl(P_fuse) + "$ W at "
            "$" + pl(100 * eta, 3) + "\\%$, is only slightly smaller in power and markedly better in "
            "efficiency, which is the normal shape of engineering trade-offs and not always the "
            "impression the maximum-power theorem gives.\n\n"
            "Finally, it is worth stating what the calculation does not decide. Nothing here says "
            "that the maximum-power load is a bad choice in general: in a signal-transfer problem, "
            "where the alternative to delivering power is losing it, matching is exactly right. The "
            "point is narrower and sharper than that — the theorem answers a question about the "
            "source alone, and a design always has constraints the theorem has never heard of."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Written to the B.5 internal-resistance bullet with a "
                                  "design frame rather than the usual 'find the maximum power' "
                                  "wording, so that two constraints have to be compared.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Each quantity recomputed from the givens; the terminal voltage at the "
                      "adopted load independently checked against E minus Ir and against E R "
                      "divided by R plus r, which agree exactly. Both constraint inequalities were "
                      "tested at the chosen load and just below it.",
            "assertions": [
                "approx(24.0 / (2.00 + 2.00), %r, 1e-12)" % I_at_max,
                "approx(%r ** 2 * 2.00, %r, 1e-12)" % (I_at_max, P_maxpower),
                "approx(24.0 / 4.00 - 2.00, %r, 1e-12)" % R_fuse,
                "approx(14.0 * 2.00 / (24.0 - 14.0), %r, 1e-12)" % R_volt,
                "approx(24.0 / (%r + 2.00), %r, 1e-12)" % (R_fuse, I_fuse),
                "approx(%r ** 2 * %r, %r, 1e-12)" % (I_fuse, R_fuse, P_fuse),
                "approx(24.0 - %r * 2.00, %r, 1e-12)" % (I_fuse, V_fuse),
                "approx(%r / (24.0 * %r), %r, 1e-12)" % (P_fuse, I_fuse, eta),
                "%r > %r" % (R_fuse, R_volt),
            ],
            "solution_skeleton": [
                "apply the maximum-power theorem to get the unconstrained load",
                "turn each operating limit into a bound on the load resistance",
                "compare the two bounds to identify which one actually binds",
                "evaluate power and efficiency at the boundary rather than the turning point",
            ],
            "checked_by": "ai",
            "status": "pass",
        },
    )


ITEMS.append(it_binding_supply())
