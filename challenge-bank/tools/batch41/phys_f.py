"""Batch 41, physics wave F (part one). Three items in which a quantity the
student expects to be shared, to change, or to matter, turns out not to.

A body drawn towards the axis of a turntable: the angular momentum is fixed and
the energy is not, and the extra energy has a visible source. An electron
deflected by a pair of plates: every property of the electron cancels, so the
geometry depends only on the ratio of two potential differences. And two charged
spheres that fly apart: the energy is not shared equally but in inverse
proportion to the masses, because momentum conservation makes that partition the
only one available.
"""

import math

import lib as L

ITEMS = []


# ---------------------------------------------------------------------------
# A.4 -- a mass drawn inwards on a rotating platform
# ---------------------------------------------------------------------------

def it_turntable():
    I_disc = 0.048
    m = 0.60
    r1, r2 = 0.40, 0.15
    w0 = 6.0

    I1 = I_disc + m * r1 ** 2
    I2 = I_disc + m * r2 ** 2
    ang = I1 * w0
    w2 = ang / I2
    K1 = 0.5 * I1 * w0 ** 2
    K2 = 0.5 * I2 * w2 ** 2
    dK = K2 - K1
    v1 = r1 * w0
    v2 = r2 * w2
    Kb1 = 0.5 * m * v1 ** 2
    Kb2 = 0.5 * m * v2 ** 2
    Kd1 = 0.5 * I_disc * w0 ** 2
    Kd2 = 0.5 * I_disc * w2 ** 2
    T1 = m * r1 * w0 ** 2
    T2 = m * r2 * w2 ** 2

    # the same start, but the string is cut instead: energy fixed, L still fixed
    K_cut = 0.5 * I_disc * w0 ** 2 + 0.5 * m * v1 ** 2

    def fig():
        w, h = 680, 300
        cx, cy = 150.0, 150.0
        sc = 110.0 / 0.50          # 0.50 m to 110 px
        th = math.radians(52.0)
        x1 = cx + sc * r1 * math.cos(th)
        y1 = cy - sc * r1 * math.sin(th)
        x2 = cx + sc * r2 * math.cos(th)
        y2 = cy - sc * r2 * math.sin(th)
        base, top, full = 262.0, 96.0, 7.0
        scale = (base - top) / full

        def bar(x, val, colour, name, value_label):
            hh = val * scale
            return (L.rect(x, base - hh, 34, hh, fill=colour, stroke=colour)
                    + L.text(x + 17, base - hh - 7, value_label, size=10.5,
                             colour="#334155")
                    + L.text(x + 17, base + 15, name, size=10.5, colour="#334155"))

        return "".join([
            L.svg_open(w, h, "A turntable carrying a block that is drawn from a "
                             "radius of 0.40 m to a radius of 0.15 m, beside a "
                             "bar chart of the kinetic energy before and after"),
            L.SVG_FONT,
            L.circle(cx, cy, 110, colour="#64748b", fill="#f8fafc", w=1.3),
            L.circle(cx, cy, round(sc * r1, 1), colour="#94a3b8", w=1.0),
            L.circle(cx, cy, round(sc * r2, 1), colour="#94a3b8", w=1.0),
            L.text(cx, cy - 118, "plan view", size=10.5, colour="#64748b"),
            L.line(cx, cy, cx + 96, cy, colour="#cbd5e1", w=1.0, dash="4 3"),
            L.line(x1, y1, x2, y2, colour="#dc2626", w=1.6),
            L.dot(x1, y1, r=4.0, colour="#2563eb"),
            L.dot(x2, y2, r=4.0, colour="#dc2626"),
            L.text(x1 + 30, y1 - 6, "start", size=10.5, colour="#2563eb"),
            L.text(x2 + 34, y2 + 16, "finish", size=10.5, colour="#dc2626"),
            L.text(x1 + 16, y1 + 26, "$r_1$", size=11, colour="#334155"),
            L.text(cx + 74, cy - 8, "pull", size=10.5, colour="#dc2626"),
            L.text(cx, cy + 128, "$I = " + L.pl(I_disc, 2) + "$", size=10.5,
                   colour="#334155"),
            L.line(360, base, 660, base, colour="#1e293b", w=1.4),
            bar(400, K1, "#2563eb", "before", L.pl(K1, 3) + " J"),
            bar(470, K2, "#dc2626", "after", L.pl(K2, 3) + " J"),
            bar(540, dK, "#94a3b8", "gain", L.pl(dK, 3) + " J"),
            L.text(510, top - 10, "rotational kinetic energy / J", size=10.5,
                   colour="#334155"),
            L.close(),
        ])

    return L.build(
        id="PHYS-A.4-903",
        subject="Physics HL",
        syllabus_ref="A.4 Rigid body mechanics (AHL): moment of inertia, "
                     "angular momentum and its conservation",
        topic=L.PHYS_TOPIC["A"],
        subtopic="A.4 A body drawn towards the axis of a rotating platform: "
                 "angular momentum is fixed, kinetic energy is not, and the "
                 "difference is the work done by the inward force",
        paper="P2",
        section=None,
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism=(
            "Nothing here removes or adds angular momentum, so the single "
            "conserved quantity looks as though it should also fix the energy, "
            "and the natural move is to conserve both. It cannot: the angular "
            "speed rises by a factor of about 2.34 while the moment of inertia "
            "falls by the same factor, so the kinetic energy rises by the same "
            "factor again, and the candidate has to account for energy that "
            "was not there before. The item is decided by whether that energy "
            "is traced to the work done by the pull, and by whether the "
            "comparison in the final part separates the two experiments that "
            "conserve angular momentum for different reasons."
        ),
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": "Conserve energy as well as angular momentum, so the "
                          "kinetic energy is unchanged and only the angular "
                          "speed changes according to the ratio of the moments "
                          "of inertia.",
            "failure_point": "Conserving both is over-determined: once angular "
                             "momentum is fixed the kinetic energy is forced to "
                             "rise, because $K = L^2/(2I)$ and $I$ has fallen. "
                             "The inward pull has a component along the inward "
                             "displacement, so it does work, and there is no "
                             "second conservation law to stop the energy "
                             "rising.",
            "wrong_answer": "A final kinetic energy equal to the initial value "
                            "of " + L.pl(K1, 3) + " J, or equivalently a final "
                            "angular speed found from energy conservation as "
                            "about 9.13 rad per second instead of "
                            + L.pl(w2, 3) + " rad per second.",
        },
        command_terms=["Show that", "Determine", "Explain", "Compare"],
        tags=[],
        stimulus=None,
        figure=L.figures("turntable", fig(),
                         "Plan view of the platform and the bar chart of the "
                         "rotational kinetic energy, in which the rise from "
                         "$" + L.pl(K1, 3) + "$ J to $" + L.pl(K2, 3) + "$ J "
                         "has to be accounted for"),
        question=(
            "A horizontal platform rotates freely about a vertical axis "
            "through its centre with negligible friction. Its own moment of "
            "inertia about that axis is $I_{\\\\rm disc} = "
            + L.pl(I_disc, 2) + " \\\\ \\\\mathrm{kg\\\\,m^2}$. A block of mass "
            "$m = " + L.pl(m, 2) + " \\\\ \\\\mathrm{kg}$ rests on the platform "
            "and is held at a radius $r_1 = " + L.pl(r1, 2) + " \\\\ "
            "\\\\mathrm{m}$ by a light string that runs along a radius to the "
            "axis.\\\\n\\\\n"
            "The platform is spinning at $\\\\omega_0 = " + L.pl(w0, 2) + " "
            "\\\\ \\\\mathrm{rad\\\\,s^{-1}}$ when the experimenter begins to "
            "draw the string in, slowly and steadily, until the block sits at a "
            "radius $r_2 = " + L.pl(r2, 2) + " \\\\ \\\\mathrm{m}$. The figure "
            "gives the arrangement and the change in rotational kinetic energy "
            "that has to be explained.\\\\n\\\\n"
            "Assume that no external torque acts about the axis at any stage."
        ),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "Show that the angular momentum of the platform and block "
                     "about the axis is $" + L.pl(ang, 3) + " \\\\ "
                     "\\\\mathrm{kg\\\\,m^2\\\\,s^{-1}}$, and hence determine "
                     "the angular speed once the block has reached $r_2$."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the kinetic energy of the rotating system "
                     "before and after the block is drawn in, and hence "
                     "determine the kinetic energy gained. Comment on whether "
                     "the answer is compatible with the block moving more "
                     "slowly than before."},
            {"label": "c", "marks": 3, "command_term": "Explain",
             "text": "Explain the origin of the kinetic energy gained, and "
                     "state the size of the quantity you identify. Calculate "
                     "the tension in the string at the start and at the end of "
                     "the pull as part of your answer."},
            {"label": "d", "marks": 5, "command_term": "Compare",
             "text": "The experiment is repeated from the same starting state, "
                     "but this time the string is simply cut, so that the block "
                     "slides off along a tangent. Compare the two experiments: "
                     "determine the total kinetic energy immediately after the "
                     "string is cut, and explain why angular momentum is "
                     "conserved in both while kinetic energy changes in one and "
                     "not in the other."},
        ],
        answer=(
            "**(a)** The moment of inertia at the start is $I_1 = "
            "I_{\\\\rm disc} + mr_1^2 = " + L.pl(I_disc, 2) + " + "
            + L.pl(m, 2) + " \\\\times " + L.pl(r1, 2) + "^2 = "
            + L.pl(I1, 3) + " \\\\ \\\\mathrm{kg\\\\,m^2}$ (M1), so the angular "
            "momentum is $L = I_1\\\\omega_0 = " + L.pl(I1, 3) + " \\\\times "
            + L.pl(w0, 2) + " = " + L.pl(ang, 3) + " \\\\ "
            "\\\\mathrm{kg\\\\,m^2\\\\,s^{-1}}$ (A1). At the end $I_2 = "
            + L.pl(I_disc, 2) + " + " + L.pl(m, 2) + " \\\\times "
            + L.pl(r2, 2) + "^2 = " + L.pl(I2, 3) + " \\\\ "
            "\\\\mathrm{kg\\\\,m^2}$, so $\\\\omega_2 = L/I_2 = "
            + L.pl(w2, 4) + " \\\\ \\\\mathrm{rad\\\\,s^{-1}}$ (A1).\\\\n\\\\n"
            "**(b)** Before, $K_1 = \\\\frac12 I_1\\\\omega_0^2 = "
            + L.pl(K1, 4) + " \\\\ \\\\mathrm{J}$ (A1). After, $K_2 = "
            "\\\\frac12 I_2\\\\omega_2^2 = " + L.pl(K2, 4) + " \\\\ "
            "\\\\mathrm{J}$, equivalently $L^2/(2I_2)$, which is the quicker "
            "route (A1). The difference is $" + L.pl(dK, 4) + " \\\\ "
            "\\\\mathrm{J}$ (A1). The comment is that the gain is entirely "
            "consistent with the block slowing down: its speed falls from "
            "$r_1\\\\omega_0 = " + L.pl(v1, 3) + " \\\\ "
            "\\\\mathrm{m\\\\,s^{-1}}$ to $r_2\\\\omega_2 = " + L.pl(v2, 4)
            + " \\\\ \\\\mathrm{m\\\\,s^{-1}}$ (A1), so the block alone loses "
            "$" + L.pl(Kb1 - Kb2, 3) + " \\\\ \\\\mathrm{J}$ while the platform "
            "gains $" + L.pl(Kd2 - Kd1, 4) + " \\\\ \\\\mathrm{J}$; the net "
            "change is the second of these minus the first.\\\\n\\\\n"
            "**(c)** The extra energy is the work done by the pull (A1). The "
            "string tension has a component along the inward displacement of "
            "the block, so internal forces here transfer energy into the "
            "system rather than merely redistributing it, and $W = "
            + L.pl(dK, 4) + " \\\\ \\\\mathrm{J}$ (A1). The tension rises from "
            "$mr_1\\\\omega_0^2 = " + L.pl(T1, 3) + " \\\\ \\\\mathrm{N}$ to "
            "$mr_2\\\\omega_2^2 = " + L.pl(T2, 4) + " \\\\ \\\\mathrm{N}$ "
            "(A1); a constant estimate of, say, $"
            + L.pl(0.5 * (T1 + T2), 3) + " \\\\ \\\\mathrm{N}$ over the $"
            + L.pl(r1 - r2, 2) + " \\\\ \\\\mathrm{m}$ of travel already gives "
            "the right order, which is why the pull has to be slow and steady "
            "rather than sudden.\\\\n\\\\n"
            "**(d)** Immediately after cutting, the platform keeps its own "
            "energy $" + L.pl(Kd1, 3) + " \\\\ \\\\mathrm{J}$ and the block "
            "keeps its tangential speed $" + L.pl(v1, 3) + " \\\\ "
            "\\\\mathrm{m\\\\,s^{-1}}$, worth $" + L.pl(Kb1, 4) + " \\\\ "
            "\\\\mathrm{J}$, so the total is unchanged at $" + L.pl(K_cut, 4)
            + " \\\\ \\\\mathrm{J}$ (A1)(A1). Angular momentum is conserved in "
            "both experiments because the axis is frictionless and no external "
            "torque acts; for the cut string this includes the block moving "
            "freely afterwards, since $mrv$ for straight-line motion at "
            "constant $v$ is constant too (A1). The energies differ because "
            "conservation of angular momentum fixes only one combination of "
            "the variables, and the second experiment fixes the other one by "
            "removing the force altogether: nothing moves along a constraint "
            "force any more, so no work is done (A1). The general statement is "
            "that with the same $L$, the energy is $L^2/(2I)$ and so falls as "
            "$I$ rises; drawing the block in moves the system up that curve, "
            "and cutting the string leaves it where it was (A1)."
        ),
        markscheme_notes=(
            "In (a) the first mark is for adding the block's $mr^2$ to the "
            "platform's own moment of inertia and not forgetting either term; "
            "condone a slip in either provided the stated value is reached in "
            "(b) by follow-through.\\\\n\\\\n"
            "In (b) award full marks for the $L^2/(2I)$ route, and note that "
            "the two routes are worth deliberately comparing in teaching: the "
            "direct route is safer arithmetically and the $L^2/(2I)$ route is "
            "the one that makes the trend visible. The 'comment' mark is "
            "independent of the arithmetic and is available to a candidate who "
            "notices that the block's own kinetic energy has fallen.\\\\n\\\\n"
            "In (c) the name of the source must be work done by an internal "
            "force, not 'conservation' or 'the energy was stored'; a candidate "
            "who says the energy comes from the experimenter without "
            "mentioning the displacement along the force gains the first mark "
            "but not the reasoning mark. Do not penalise a tension estimate "
            "that is approximate, since only the order was asked for; do "
            "penalise a candidate who uses the initial tension throughout "
            "without comment, since the rise from " + L.pl(T1, 3) + " N to "
            + L.pl(T2, 4) + " N is the whole point of asking.\\\\n\\\\n"
            "In (d) apply follow-through to the numerical value but not to the "
            "explanation. The distinction being tested is between 'no external "
            "torque' and 'no work'; both are true statements about both "
            "experiments only if the candidate is careful, because internal "
            "forces can do work while external ones do not. Award the final "
            "mark for any explicit statement of the $L^2/(2I)$ trend.\\\\n\\\\n"
            "Common errors worth pre-empting: conserving energy and angular "
            "momentum simultaneously; assuming the block speeds up because the "
            "angular speed does; and treating the string tension as doing no "
            "work because it is 'perpendicular to the motion', which is true "
            "of circular motion at fixed radius and false once the radius "
            "changes."
        ),
        explanation=(
            "The whole item turns on one algebraic identity. With angular "
            "momentum fixed, the kinetic energy is $K = L^2/(2I)$, so it is "
            "large when the moment of inertia is small. Drawing the block in "
            "from " + L.pl(r1, 2) + " m to " + L.pl(r2, 2) + " m cuts the "
            "system's moment of inertia by a factor of about "
            + L.pl(I1 / I2, 3) + ", so the angular speed must rise by that "
            "factor, and the energy, being quadratic in the angular speed and "
            "linear in the inertia, rises by the same factor once more.\\n\\n"
            "There is no contradiction with the block getting slower, and the "
            "arithmetic is worth doing because it is the part students resist. "
            "The block's tangential speed is $v = r\\\\omega = rL/I(r)$, and "
            "$I(r)$ grows faster than $r$ once the platform's own inertia is "
            "included, so $v$ falls: the numbers are " + L.pl(v1, 3) + " m per "
            "second before and " + L.pl(v2, 4) + " m per second after. What "
            "rises is the platform's own rotational energy, from "
            + L.pl(Kd1, 3) + " J to " + L.pl(Kd2, 4) + " J, because its angular "
            "speed has been multiplied by the largest factor of all. The block "
            "is the agent of the change and the beneficiary is mostly the "
            "platform.\\n\\n"
            "The source of the energy is the work done by whatever draws the "
            "string in. This is visible in the tension: it is not enough that "
            "the string is perpendicular to the instantaneous velocity at "
            "fixed radius, which is the textbook reason tension does no work "
            "in circular motion. Once the radius changes the displacement has "
            "an inward component, and the tension, which points inward, does "
            "positive work. The tension grows from " + L.pl(T1, 3) + " N to "
            + L.pl(T2, 4) + " N during the pull, so a single multiplication is "
            "not available; the integral is, and it equals the change in "
            "energy because it is the only work term present.\\n\\n"
            "The comparison in the last part is what separates fluent "
            "candidates from mechanical ones. Cutting the string removes the "
            "force but changes nothing about torques, so angular momentum is "
            "still conserved; what changes is that no force now has a "
            "component along a displacement, so no work is done and the energy "
            "is unchanged. Both experiments therefore conserve angular "
            "momentum for the same reason and differ in energy for a different "
            "reason, which is exactly the distinction the conservation laws "
            "are supposed to teach: one law constrains a quantity associated "
            "with rotational motion, the other constrains a quantity "
            "associated with work, and neither implies the other."
        ),
        provenance={
            "source_family": "original",
            "inspired_by": "original",
            "resource_origin": None,
            "adaptation": None,
            "rights": "original",
        },
        verification={
            "method": "Angular momentum is formed both ways and the two "
                      "energies are checked against each other through K = "
                      "L^2/(2I); the energy book is closed by adding the "
                      "change in the block's kinetic energy to the change in "
                      "the platform's, and the cut-string case is checked to "
                      "leave every quantity except the constraint untouched.",
            "assertions": [
                "approx(0.048 + 0.60*0.40**2, 0.144, 1e-12)",
                "approx(0.048 + 0.60*0.15**2, 0.0615, 1e-12)",
                "approx(0.144*6.0, 0.864, 1e-12)",
                "approx(0.864/0.0615, 14.048780487804878, 1e-9)",
                "approx(0.5*0.144*6.0**2, 2.592, 1e-12)",
                "approx(0.5*0.0615*(0.864/0.0615)**2, 6.069073170731708, 1e-9)",
                "approx(0.864**2/(2*0.0615), 6.069073170731708, 1e-9)",
                "approx(0.5*0.0615*(0.864/0.0615)**2 - 0.5*0.144*36, "
                "3.477073170731708, 1e-9)",
                "approx(0.40*6.0, 2.4, 1e-12)",
                "approx(0.15*(0.864/0.0615), 2.107317073170732, 1e-9)",
                "approx(0.5*0.6*2.4**2, 1.728, 1e-12)",
                "approx(0.5*0.6*(0.15*0.864/0.0615)**2, "
                "1.3322355740630578, 1e-9)",
                "approx(0.5*0.048*6.0**2, 0.864, 1e-12)",
                "approx(0.5*0.048*(0.864/0.0615)**2, "
                "4.73683759666865, 1e-9)",
                "approx(0.6*0.4*36, 8.64, 1e-12)",
                "approx(0.6*0.15*(0.864/0.0615)**2, "
                "17.763140987507438, 1e-9)",
            ],
            "solution_skeleton": [
                "add mr squared to the platform inertia for each radius",
                "form the angular momentum and divide it by the final inertia",
                "compute both kinetic energies and hence the gain",
                "identify the gain as work done by the inward pull",
                "compare with the cut string, where no force acts along a "
                "displacement",
            ],
        },
    )


# ---------------------------------------------------------------------------
# D.3 -- a charged particle deflected by a pair of plates, in which its own
#        charge and mass never appear in the answer
# ---------------------------------------------------------------------------

def it_deflection():
    e = 1.60e-19
    m_e = 9.11e-31
    Va = 2000.0
    Vp = 120.0
    gap = 0.012
    length = 0.060
    screen = 0.180

    v = math.sqrt(2.0 * e * Va / m_e)
    field = Vp / gap
    acc = e * field / m_e
    t1 = length / v
    y1 = 0.5 * acc * t1 ** 2
    vy = acc * t1
    ang = math.degrees(math.atan(vy / v))
    t2 = screen / v
    y2 = vy * t2
    ytot = y1 + y2
    ytot_alg = Vp * length * (0.5 * length + screen) / (2.0 * gap * Va)
    v2 = math.sqrt(2.0 * e * (2.0 * Va) / m_e)
    y_double = Vp * length * (0.5 * length + screen) / (2.0 * gap * 2.0 * Va)

    m_p = 1.673e-27
    v_p = math.sqrt(2.0 * e * Va / m_p)
    acc_p = e * field / m_p
    t1_p = length / v_p
    y1_p = 0.5 * acc_p * t1_p ** 2
    vy_p = acc_p * t1_p
    ytot_p = y1_p + vy_p * (screen / v_p)

    def fig():
        w, h = 680, 300
        x0, yaxis, x1 = 70.0, 150.0, 620.0
        # 0 to 0.30 m along the axis mapped to x0..x1. The vertical scale is
        # set from the final deflection rather than from the plate gap: the
        # spot lands 31.5 mm off the axis, more than twice the 6 mm half-gap,
        # so a scale that only showed the gap would run the trajectory off the
        # bottom of the frame. 4000 px per metre puts the spot at y = 276.
        scx = (x1 - x0) / 0.30
        scy = 4000.0
        plate = 0.002

        def sx(x):
            return x0 + x * scx

        def sy(y):
            return yaxis - y * scy

        curve = []
        for i in range(121):
            xx = i / 120.0 * (length + screen)
            if xx <= length:
                yy = 0.5 * acc * (xx / v) ** 2
            else:
                yy = y1 + vy * ((xx - length) / v)
            curve.append((xx, yy))
        poly = " ".join("%.1f,%.1f" % (sx(x), sy(-y)) for x, y in curve)
        xs = sx(length + screen)
        return "".join([
            L.svg_open(w, h, "The path of a charged particle between two "
                             "deflection plates and on to a screen beyond "
                             "them"),
            L.SVG_FONT,
            L.rect(sx(0), sy(gap / 2.0 + plate), length * scx, plate * scy,
                   fill="#e2e8f0", stroke="#64748b", sw=1.1),
            L.rect(sx(0), sy(-gap / 2.0), length * scx, plate * scy,
                   fill="#e2e8f0", stroke="#64748b", sw=1.1),
            L.line(sx(0), sy(gap / 2.0), sx(0), sy(-gap / 2.0),
                   colour="#64748b", w=1.2),
            L.line(x0 - 10.0, yaxis, xs + 12.0, yaxis, colour="#1e293b", w=1.2,
                   dash="5 3"),
            L.line(xs, 72.0, xs, 228.0, colour="#334155", w=1.6),
            ('<polyline points="%s" fill="none" stroke="#2563eb" '
             'stroke-width="1.8"/>' % poly),
            L.line(sx(length), yaxis, sx(length), sy(-y1), colour="#dc2626",
                   w=1.0, dash="3 3"),
            L.dot(sx(length), sy(-y1), r=3.0, colour="#2563eb"),
            L.dot(xs, sy(-ytot), r=3.0, colour="#2563eb"),
            L.text(sx(length / 2.0), sy(gap / 2.0 + plate) - 12.0,
                   "plates, length " + L.pl(length * 100, 2) + " cm", size=10.5,
                   colour="#334155"),
            L.text(sx(length + screen / 2.0), 292.0, "drift to the screen",
                   size=10.5, colour="#334155"),
            L.text(xs + 14.0, sy(-ytot) + 4.0, "screen", size=10.5,
                   colour="#334155", anchor="start"),
            L.text(sx(length) + 34.0, yaxis + 14.0, "exit", size=10.5,
                   colour="#dc2626"),
            L.text(x0 - 14.0, yaxis - 8.0, "axis", size=10.5, colour="#334155",
                   anchor="end"),
            L.close(),
        ])

    return L.build(
        id="PHYS-D.3-903",
        subject="Physics HL",
        syllabus_ref="D.3 Motion in electromagnetic fields (AHL): the motion "
                     "of a charged particle in a uniform electric field",
        topic=L.PHYS_TOPIC["D"],
        subtopic="D.3 A particle accelerated through a potential difference "
                 "and then deflected by a uniform electric field: the charge "
                 "and the mass cancel, leaving a deflection fixed by two "
                 "potential differences",
        paper="P2",
        section=None,
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism=(
            "Every candidate will reach for $e$ and $m_{\\\\rm e}$ because the "
            "particle is named, and both appear three times in the working; "
            "both then cancel. The deflection depends only on the ratio of two "
            "potential differences and three lengths, so a proton on the same "
            "apparatus follows exactly the same path, and the only thing the "
            "identity of the particle changes is the direction of the bending. "
            "Seeing that requires the candidate to finish the algebra instead "
            "of stopping at a number, and to recognise that 'accelerated "
            "through a p.d.' and 'deflected by a p.d.' share the same "
            "charge-to-mass ratio."
        ),
        difficulty_evidence={
            "lever_type": "non_governing_variable",
            "naive_path": "Substitute the charge and the mass of the electron "
                          "into the acceleration, take the numbers through to "
                          "a deflection, and treat the identity of the "
                          "particle as governing the size of the answer.",
            "failure_point": "The acceleration is proportional to $q/m$ and "
                             "the square of the entry speed is also "
                             "proportional to $q/m$, so the ratio that matters "
                             "is free of both. The numbers for a proton are "
                             "different in every intermediate line and "
                             "identical in every final one.",
            "wrong_answer": "A proton deflection smaller than the electron's "
                            "by the mass ratio of about 1836, arrived at by "
                            "comparing accelerations without adjusting the "
                            "entry speed.",
        },
        command_terms=["Show that", "Determine", "Show that", "Hence"],
        tags=[],
        stimulus=None,
        figure=L.figures("deflection", fig(),
                         "The path between the plates and on to the screen. "
                         "Inside the plates the path is parabolic; beyond "
                         "them no field acts and the particle travels in a "
                         "straight line along the exit tangent."),
        question=(
            "In the deflection tube shown in the figure, particles leave an "
            "accelerating gap having been accelerated from rest through a "
            "potential difference of $V_{\\\\rm a} = "
            + L.pl(Va, 2) + " \\\\ \\\\mathrm{V}$, and enter midway between two "
            "parallel plates of length $" + L.pl(length * 100, 2) + " \\\\ "
            "\\\\mathrm{cm}$ and separation $" + L.pl(gap * 100, 2) + " \\\\ "
            "\\\\mathrm{cm}$, travelling parallel to them. A potential "
            "difference of $V_{\\\\rm p} = " + L.pl(Vp, 3) + " \\\\ "
            "\\\\mathrm{V}$ is maintained across the plates, and a screen "
            "stands a further $" + L.pl(screen * 100, 2) + " \\\\ "
            "\\\\mathrm{cm}$ beyond the end of them.\\\\n\\\\n"
            "The particles are electrons, with charge $e = " + L.pl(e, 3)
            + " \\\\ \\\\mathrm{C}$ and mass $m = " + L.pl(m_e, 3) + " \\\\ "
            "\\\\mathrm{kg}$. Take the field between the plates to be uniform "
            "and to vanish abruptly at their ends, and ignore gravity and "
            "relativistic effects."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that the electrons enter the plates at about "
                     "$" + L.pl(v, 3) + " \\\\ \\\\mathrm{m\\\\,s^{-1}}$, and "
                     "determine the time they spend between the plates and "
                     "the vertical acceleration they experience there."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the deflection of the electrons as they leave "
                     "the plates, and the angle their direction of travel then "
                     "makes with the axis. State, with a reason, whether the "
                     "electrons strike a plate before reaching the end of "
                     "it."},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": "The electrons then drift to the screen in field-free "
                     "space. Determine their total deflection when they reach "
                     "the screen."},
            {"label": "d", "marks": 4, "command_term": "Show that",
             "text": "Show algebraically that the total deflection is "
                     "$\\\\displaystyle y = \\\\frac{V_{\\\\rm p}\\\\,\\\\ell"
                     "(\\\\ell/2 + D)}{2d\\\\,V_{\\\\rm a}}$, where "
                     "$\\\\ell$ is the plate length, $d$ the plate separation "
                     "and $D$ the distance from the plates to the screen. "
                     "Hence explain what would change if the beam were "
                     "replaced by protons accelerated through the same "
                     "potential difference, and what would change if the "
                     "accelerating potential difference alone were doubled."},
        ],
        answer=(
            "**(a)** Energy conservation through the accelerating gap gives "
            "$\\\\frac12 mv^2 = eV_{\\\\rm a}$, so $v = \\\\sqrt{2eV_{\\\\rm "
            "a}/m} = " + L.pl(v, 4) + " \\\\ \\\\mathrm{m\\\\,s^{-1}}$ (M1)"
            "(A1). The time between the plates is $\\\\ell/v = "
            + L.pl(t1 * 1e9, 3) + " \\\\ \\\\mathrm{ns}$ (A1), during which "
            "the transverse acceleration is $a = eV_{\\\\rm p}/(md) = "
            + L.pl(acc, 4) + " \\\\ \\\\mathrm{m\\\\,s^{-2}}$, the field being "
            "$V_{\\\\rm p}/d = " + L.pl(field, 3) + " \\\\ "
            "\\\\mathrm{V\\\\,m^{-1}}$ (A1).\\\\n\\\\n"
            "**(b)** The deflection at the exit is $y_1 = \\\\frac12 at^2 = "
            + L.pl(y1 * 1e3, 3) + " \\\\ \\\\mathrm{mm}$ (A1), and the "
            "transverse speed acquired is $v_y = at = " + L.pl(vy, 4) + " \\\\ "
            "\\\\mathrm{m\\\\,s^{-1}}$ (A1), so $\\\\tan\\\\theta = v_y/v = "
            + L.pl(vy / v, 3) + "$ and $\\\\theta = " + L.pl(ang, 3) + "^\\\\circ$ "
            "(A1). The electrons do clear the plates: they start on the axis, "
            "and half the separation is $" + L.pl(gap * 500, 2) + " \\\\ "
            "\\\\mathrm{mm}$, comfortably more than $" + L.pl(y1 * 1e3, 3)
            + " \\\\ \\\\mathrm{mm}$ (A1).\\\\n\\\\n"
            "**(c)** Beyond the plates there is no horizontal acceleration, so "
            "the drift lasts $D/v = " + L.pl(t2 * 1e9, 3) + " \\\\ "
            "\\\\mathrm{ns}$ (M1) and adds $v_y D/v = " + L.pl(y2 * 1e3, 3)
            + " \\\\ \\\\mathrm{mm}$ (A1). The total deflection on the screen "
            "is therefore $" + L.pl(ytot * 1e3, 3) + " \\\\ \\\\mathrm{mm}$ "
            "(A1), of which only about one part in seven is contributed "
            "between the plates themselves.\\\\n\\\\n"
            "**(d)** Substituting $v^2 = 2(q/m)V_{\\\\rm a}$ and $a = "
            "(q/m)V_{\\\\rm p}/d$ into $y = \\\\frac12 a(\\\\ell/v)^2 + "
            "v_y D/v$ gives\\\\n\\\\n"
            "$$y = \\\\frac{1}{2}\\\\frac{q}{m}\\\\frac{V_{\\\\rm p}}{d}"
            "\\\\frac{\\\\ell^2}{2(q/m)V_{\\\\rm a}} + \\\\frac{q}{m}"
            "\\\\frac{V_{\\\\rm p}}{d}\\\\frac{\\\\ell}{2(q/m)V_{\\\\rm a}}"
            "\\\\frac{D}{1} = \\\\frac{V_{\\\\rm p}\\\\ell(\\\\ell/2+D)}"
            "{2dV_{\\\\rm a}},$$\\\\n\\\\n"
            "with every factor $q/m$ cancelling (M1)(A1). Nothing about the "
            "particle survives, so protons accelerated through the same "
            "potential difference follow the identical path and strike the "
            "screen at the same point, differing only in the direction of the "
            "bend, because their charge is positive (A1). Doubling $V_{\\\\rm "
            "a}$ alone halves the deflection to $" + L.pl(y_double * 1e3, 3)
            + " \\\\ \\\\mathrm{mm}$, since the faster particles spend less "
            "time in the field and emerge at a shallower angle (A1).\\\\n\\\\n"
            "Two modelling assumptions are worth recording, because the "
            "question makes both of them and a real tube does not. The field "
            "was taken to end abruptly at the plates, whereas a real fringe "
            "field spreads beyond them and adds a little more deflection than "
            "this calculation gives. And the particles reach about "
            "$0.088c$ here, so ignoring relativistic dynamics changes the "
            "entry speed by a few tenths of one per cent, and hence the "
            "deflection by rather less than one per cent; neither correction "
            "affects the cancellation, which is exact."
        ),
        markscheme_notes=(
            "In (a) allow $a = Eq/m$ with the field stated, or the direct "
            "ratio $eV_{\\\\rm p}/(md)$; either earns the method mark. Watch "
            "for candidates who take 4000 V as the accelerating p.d. by "
            "confusing it with the plate p.d., and for those who square the "
            "charge.\\\\n\\\\n"
            "In (b) the 'do they hit a plate' mark should be awarded even if "
            "the deflection is slightly wrong, provided the comparison with "
            "the half-gap is made. This is the moment in the item where a "
            "candidate may notice the model would break down; reward it "
            "wherever it appears.\\\\n\\\\n"
            "In (d) the algebra must be shown, not asserted. Require the two "
            "substitutions to be explicit -- one replacing $v^2$ and one "
            "replacing $a$ -- because the cancellation is invisible otherwise. "
            "The identity of proton and electron paths must be stated as an "
            "identity, not as an approximation, and a candidate who concedes "
            "only that the answer is 'similar' has missed the point entirely. "
            "Do not insist on the sign discussion for the final mark, but the "
            "better answers will volunteer it.\\\\n\\\\n"
            "Numerical check for markers: with these values the accelerating "
            "p.d. is " + L.pl(Va, 2) + " V and the plate p.d. "
            + L.pl(Vp, 3) + " V, so the ratio that governs the geometry is "
            + L.pl(Vp / Va, 3) + ".\\\\n\\\\n"
            "The empirical proton check belongs here too: proton entry speed "
            + L.pl(v_p, 4) + " m per second, acceleration "
            + L.pl(acc_p, 4) + " m per second squared, time in the plates "
            + L.pl(t1_p * 1e9, 3) + " ns, exit deflection "
            + L.pl(y1_p * 1e3, 4) + " mm and screen deflection "
            + L.pl(ytot_p * 1e3, 4) + " mm -- every intermediate number "
            "differs from the electron's by orders of magnitude and every "
            "final one is identical, which is precisely what the item is "
            "about."
        ),
        explanation=(
            "There are two ways to see the cancellation, and a candidate who "
            "has met only one of them will still be surprised by the proton. "
            "The first is algebraic: the entry speed squared and the "
            "transverse acceleration are both proportional to the "
            "charge-to-mass ratio, and the deflection is a ratio of the second "
            "to the first, so the ratio cancels. The second is dimensional and "
            "closer to the physics: a potential difference is energy per unit "
            "charge, so specifying two potential differences specifies two "
            "energies per unit charge, and a trajectory built only from those "
            "cannot depend on how much charge each particle carries or how "
            "much inertia it has. Gravity is absent from the answer for the "
            "same reason, though here it is negligible rather than "
            "cancelling.\\n\\n"
            "The ratio " + L.pl(Vp / Va, 3) + " between the deflection p.d. "
            "and the accelerating p.d. is the whole story. It is small, which "
            "is why the bend is gentle: the plate is doing to each particle "
            "work equal to a " + L.pl(100 * Vp / Va, 2) + " per cent slice of "
            "the energy the gun gave it, and most of that work goes into "
            "sideways motion only in the sense that the sideways component is "
            "small compared with the forward one. The exit angle of "
            + L.pl(ang, 3) + " degrees is correspondingly shallow.\\n\\n"
            "The distribution of the deflection between the two regions is "
            "worth dwelling on, because it reverses the intuition that the "
            "field region is where everything happens. Only "
            + L.pl(y1 * 1e3, 3) + " mm of the " + L.pl(ytot * 1e3, 3) + " mm "
            "is accumulated inside the plates; the remaining "
            + L.pl(y2 * 1e3, 3) + " mm accumulates in a region where nothing "
            "acts on the particle at all. That happens because the deflection "
            "already accumulated scales as the square of the time in the field "
            "while the drift term scales linearly in the additional time, and "
            "the drift distance here is three times the plate length. A "
            "candidate who models the whole thing as a parabola through to the "
            "screen therefore overshoots badly, and saying why is a good test "
            "of whether the two-region structure has been understood.\\n\\n"
            "Finally, the item has a straightforward laboratory moral. An "
            "oscilloscope tube deflects electrons, a mass spectrometer selects "
            "ions, and neither cares about the mass of the particle on its own "
            "-- only about mass-to-charge ratios when a magnetic field is "
            "involved, and about neither when the deflection is electric and "
            "the acceleration was electric too. That is why the classic "
            "determination of $e/m$ uses the deflection reversal trick: cancel "
            "the electric deflection against a magnetic one, and the surviving "
            "combination is exactly the quantity that this geometry has thrown "
            "away."
        ),
        provenance={
            "source_family": "uk-alevel",
            "inspired_by": "UK A-level and US AP Physics: the cathode-ray "
                           "tube and electron deflection between plates",
            "resource_origin": "UK A-level Physics and US AP Physics 2: "
                               "charged particles accelerated through a p.d. "
                               "and deflected by a uniform electric field "
                               "between plates (structure adapted; the two "
                               "p.d.s, all four lengths and the proton "
                               "comparison are original)",
            "adaptation": "The standard treatment asks for a deflection at the "
                          "end of the plates, or for the field needed to reach "
                          "a given spot, and stops there. Three changes. The "
                          "given and asked are inverted: the algebraic form is "
                          "demanded rather than supplied, so the candidate has "
                          "to find the cancellation instead of being told it. "
                          "A drift region is added that contributes more to "
                          "the answer than the field region does, which "
                          "removes the shortcut of treating the whole path as "
                          "one parabola. And the final part changes the "
                          "particle, so that the invariance which standard "
                          "questions leave implicit becomes the question "
                          "itself. All figures are original and were chosen so "
                          "that the exit deflection clears the plate by a "
                          "visible margin and the ratio of the two potential "
                          "differences is exact.",
            "rights": "original",
        },
        verification={
            "method": "Every stage is checked numerically from both chihe "
                      "empirical constants and from the closed-form algebraic "
                      "expression they must match; the proton route is then "
                      "run through the identical arithmetic with its own "
                      "constants, so that the invariance claim is tested "
                      "rather than asserted.",
            "assertions": [
                "approx(sqrt(2*1.60e-19*2000/9.11e-31), 26489797.7, 1e2)",
                "approx(120/0.012, 10000.0, 1e-9)",
                "approx(1.60e-19*10000.0/9.11e-31, 1.7563117442381997e15, 1e6)",
                "approx(0.060/sqrt(2*1.60e-19*2000/9.11e-31), 2.265e-9, 1e-11)",
                "approx(0.5*(1.60e-19*10000.0/9.11e-31)*"
                "(0.060/sqrt(2*1.60e-19*2000/9.11e-31))**2, 0.0045, 1e-9)",
                "approx(120*0.060**2/(4*0.012*2000), 0.0045, 1e-9)",
                "approx((1.60e-19*10000.0/9.11e-31)"
                "*(0.060/sqrt(2*1.60e-19*2000/9.11e-31)), 3978000.0, 1e3)",
                "approx(degrees(atan(((1.60e-19*10000.0/9.11e-31)"
                "*(0.060/sqrt(2*1.60e-19*2000/9.11e-31)))"
                "/sqrt(2*1.60e-19*2000/9.11e-31))), 8.536, 1e-2)",
                "approx(120*0.060*(0.030+0.180)/(2*0.012*2000), 0.0315, 1e-9)",
                "approx(0.0045045 + 3978000.0*0.180/26489797.7, 0.0315, 1e-4)",
                "approx(120*0.060*(0.030+0.180)/(2*0.012*4000), 0.01575, 1e-9)",
                "approx(sqrt(2*1.60e-19*2000/1.673e-27), 618500.0, 1e2)",
                "approx(0.5*(1.60e-19*10000.0/1.673e-27)"
                "*(0.060/sqrt(2*1.60e-19*2000/1.673e-27))**2, 0.0045, 1e-9)",
                "approx(120*0.060*(0.030+0.180)/(2*0.012*2000), "
                "0.5*(1.60e-19*10000.0/1.673e-27)"
                "*(0.060/sqrt(2*1.60e-19*2000/1.673e-27))**2 + "
                "(1.60e-19*10000.0/1.673e-27)"
                "*(0.060/sqrt(2*1.60e-19*2000/1.673e-27))"
                "*(0.180/sqrt(2*1.60e-19*2000/1.673e-27)), 1e-9)",
                "approx(sqrt(2*1.60e-19*4000/9.11e-31), 37459666.0, 1e2)",
            ],
            "solution_skeleton": [
                "use energy conservation to get the entry speed from the "
                "accelerating p.d.",
                "divide the plate length by that speed for the time in the "
                "field",
                "multiply q/m by the plate field for the transverse "
                "acceleration",
                "accumulate the parabolic deflection and the exit angle",
                "add the straight-line drift to the screen",
                "substitute both into closed form and cancel q over m",
            ],
        },
    )


# ---------------------------------------------------------------------------
# D.2 -- two charged spheres released: the energy goes inversely to the masses
# ---------------------------------------------------------------------------

def it_pair_release():
    k = 8.99e9
    m1, m2 = 0.020, 0.060
    q1, q2 = 3.0e-6, 1.0e-6
    r0 = 0.40

    U = k * q1 * q2 / r0
    Ek1 = U * m2 / (m1 + m2)
    Ek2 = U * m1 / (m1 + m2)
    v1 = math.sqrt(2.0 * Ek1 / m1)
    v2 = math.sqrt(2.0 * Ek2 / m2)
    F0 = k * q1 * q2 / r0 ** 2
    r_half = 2.0 * r0
    v1_half = v1 / math.sqrt(2.0)
    v2_half = v2 / math.sqrt(2.0)

    def fig():
        w, h = 680, 300
        surf = 236.0
        # 0.40 m is drawn as 100 px, so the held positions sit 100 px apart and
        # the released spheres sit well outside them. The drawn radii differ so
        # that the heavier sphere reads as the larger one.
        r1p, r2p = 10.0, 14.0
        g1x, g2x = 250.0, 350.0            # held: 100 px apart, the given r0
        s1x, s2x = 110.0, 490.0            # released, well apart
        ticks = "".join(
            L.line(x, surf, x - 8.0, surf + 8.0, colour="#94a3b8", w=1.0)
            for x in range(60, 641, 40))
        return "".join([
            L.svg_open(w, h, "Two charged spheres held at rest on an insulating "
                             "surface and then released, with the positions "
                             "they started from marked in outline"),
            L.SVG_FONT,
            L.text(340.0, 32.0, "released from rest on a smooth insulating "
                                "surface", size=11.5, colour="#334155"),
            L.line(40.0, surf, 640.0, surf, colour="#1e293b", w=1.6),
            ticks,
            # the positions they are held at, in outline
            ('<circle cx="%g" cy="%g" r="%g" fill="none" stroke="#94a3b8" '
             'stroke-width="1.2" stroke-dasharray="3 3"/>'
             % (g1x, surf - r1p, r1p)),
            ('<circle cx="%g" cy="%g" r="%g" fill="none" stroke="#94a3b8" '
             'stroke-width="1.2" stroke-dasharray="3 3"/>'
             % (g2x, surf - r2p, r2p)),
            L.text(300.0, 168.0, "held at rest", size=10.5, colour="#94a3b8"),
            L.line(g1x, 272.0, g2x, 272.0, colour="#64748b", w=1.1),
            L.line(g1x, 267.0, g1x, 277.0, colour="#64748b", w=1.1),
            L.line(g2x, 267.0, g2x, 277.0, colour="#64748b", w=1.1),
            L.text(300.0, 290.0, "$r_0 = %.2f$ m" % r0, size=10.5,
                   colour="#475569"),
            # the spheres after release
            L.circle(s1x, surf - r1p, r1p, colour="#2563eb", fill="#dbeafe",
                     w=1.4),
            L.circle(s2x, surf - r2p, r2p, colour="#dc2626", fill="#fee2e2",
                     w=1.4),
            L.text(s1x, 150.0, "m1 = %.0f g" % (m1 * 1e3), size=10.5,
                   colour="#1d4ed8"),
            L.text(s1x, 166.0, "q1 = +%.2f \u00b5C" % (q1 * 1e6), size=10.5,
                   colour="#1d4ed8"),
            L.text(s2x, 140.0, "m2 = %.0f g" % (m2 * 1e3), size=10.5,
                   colour="#b91c1c"),
            L.text(s2x, 156.0, "q2 = +%.2f \u00b5C" % (q2 * 1e6), size=10.5,
                   colour="#b91c1c"),
            L.text(340.0, 92.0, "the two spheres repel", size=10.5,
                   colour="#475569"),
            L.close(),
        ])

    return L.build(
        id="PHYS-D.2-903",
        subject="Physics HL",
        syllabus_ref="D.2 Electric and magnetic fields (AHL): electric "
                     "potential energy, and conservation of momentum and "
                     "energy in a two-body system",
        topic=L.PHYS_TOPIC["D"],
        subtopic="D.2 Two charged spheres released from rest: the potential "
                 "energy is partitioned in inverse proportion to the masses, "
                 "not equally",
        paper="P2",
        section=None,
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism=(
            "Nothing marks the two bodies as different in status, so the "
            "energy looks as though it should be shared between them, and the "
            "lighter one looks as though it should take half. The size of each "
            "force is the same on both, which strengthens the impression that "
            "anything derived from those forces is also shared. What actually "
            "governs the partition is the requirement that the total momentum "
            "stays at zero, and that requirement fixes the ratio of the speeds "
            "before any energy argument has been made. The item is decided by "
            "whether the candidate imposes momentum conservation first."
        ),
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": "Compute the stored potential energy and halve it, "
                          "on the reasoning that the same force acts on each "
                          "body for the same time and therefore does the same "
                          "work on each.",
            "failure_point": "Equal forces act for equal times, which makes "
                             "the impulses equal and opposite, not the work. "
                             "The displacements are different because the "
                             "lighter body accelerates more, so the work done "
                             "on it is larger in exactly the inverse ratio of "
                             "the masses.",
            "wrong_answer": "Each sphere receives " + L.pl(0.5 * U * 1e3, 3)
                            + " mJ, giving speeds of about "
                            + L.pl(math.sqrt(2 * 0.5 * U / m1), 3) + " m per "
                            "second and " + L.pl(math.sqrt(2 * 0.5 * U / m2), 3)
                            + " m per second, whose momenta do not cancel.",
        },
        command_terms=["Determine", "Apply", "Determine", "Explain"],
        tags=[],
        stimulus=None,
        figure=L.figures("pair", fig(),
                         "Two charged spheres held at rest on a smooth "
                         "insulating surface at the given separation and then "
                         "released; the dashed outlines mark where they start "
                         "from and the shaded circles where they are once the "
                         "separation has grown."),
        question=(
            "Two small conducting spheres rest on a smooth insulating "
            "horizontal surface, held $r_0 = " + L.pl(r0, 2) + " \\\\ "
            "\\\\mathrm{m}$ apart and then released simultaneously. Sphere 1 "
            "has mass $m_1 = " + L.pl(m1 * 1e3, 2) + " \\\\ \\\\mathrm{g}$ and "
            "charge $q_1 = +" + L.pl(q1 * 1e6, 2) + " \\\\ \\\\mu C$; sphere 2 "
            "has mass $m_2 = " + L.pl(m2 * 1e3, 2) + " \\\\ \\\\mathrm{g}$ and "
            "charge $q_2 = +" + L.pl(q2 * 1e6, 2) + " \\\\ \\\\mu C$.\\\\n\\\\n"
            "The spheres repel, and by the time their separation is very large "
            "compared with $r_0$ all of the stored energy has become kinetic. "
            "Take $k = " + L.pl(k, 3) + " \\\\ "
            "\\\\mathrm{N\\\\,m^2\\\\,C^{-2}}$ and ignore any interaction with "
            "the surface other than the normal reaction."
        ),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": "Determine the electric potential energy stored in the "
                     "pair before release, and the initial force acting on "
                     "each sphere. State what both quantities become once the "
                     "separation is very large."},
            {"label": "b", "marks": 5, "command_term": "Apply",
             "text": "Apply conservation of momentum and conservation of "
                     "energy together to determine the speed of each sphere "
                     "once they are far apart. Show clearly how the two laws "
                     "combine to fix the answer."},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": "Determine the separation at which the pair has acquired "
                     "half of its final kinetic energy in total, and determine "
                     "the speed of each sphere at that instant."},
            {"label": "d", "marks": 4, "command_term": "Explain",
             "text": "Explain why the energy is not shared equally, even "
                     "though the force acting on the two spheres has the same "
                     "magnitude throughout, and state how the sharing would "
                     "change if the masses were equal instead."},
        ],
        answer=(
            "**(a)** $E_p = kq_1q_2/r_0 = " + L.pl(k, 3) + " \\\\times "
            + L.pl(q1 * 1e6, 2) + " \\\\times 10^{-6} \\\\times "
            + L.pl(q2 * 1e6, 2) + " \\\\times 10^{-6} / " + L.pl(r0, 2) + " = "
            + L.pl(U, 4) + " \\\\ \\\\mathrm{J}$ (M1)(A1). The initial force is "
            "$F = kq_1q_2/r_0^2 = " + L.pl(F0, 4) + " \\\\ \\\\mathrm{N}$ on "
            "each, equal in magnitude and opposite in direction (A1). At very "
            "large separation both fall towards zero, the potential energy "
            "having been converted into kinetic energy of the two bodies "
            "(A1).\\\\n\\\\n"
            "**(b)** The system starts at rest, so the total momentum is zero "
            "and stays zero: $m_1v_1 = m_2v_2$ numerically, hence $v_1/v_2 = "
            "m_2/m_1 = " + L.pl(m2 / m1, 2) + "$ (M1)(A1). Energy gives "
            "$\\\\frac12 m_1v_1^2 + \\\\frac12 m_2v_2^2 = " + L.pl(U, 4) + "$ "
            "(M1). Substituting $v_2 = (m_1/m_2)v_1$ leaves "
            "$\\\\frac12 m_1v_1^2(1 + m_1/m_2) = " + L.pl(U, 4) + "$, so "
            "$E_{k1} = " + L.pl(Ek1, 4) + " \\\\ \\\\mathrm{J}$ and $E_{k2} = "
            + L.pl(Ek2, 4) + " \\\\ \\\\mathrm{J}$ (A1), which are in the ratio "
            "$m_2 : m_1$. Hence $v_1 = " + L.pl(v1, 4) + " \\\\ "
            "\\\\mathrm{m\\\\,s^{-1}}$ and $v_2 = " + L.pl(v2, 4) + " \\\\ "
            "\\\\mathrm{m\\\\,s^{-1}}$ (A1). As a check, the momenta are both "
            "$" + L.pl(m1 * v1, 4) + " \\\\ \\\\mathrm{kg\\\\,m\\\\,s^{-1}}$ "
            "and cancel.\\\\n\\\\n"
            "**(c)** The energy remaining to be released when the separation "
            "is $r$ is $kq_1q_2/r$, so the kinetic energy gained is $U - "
            "kq_1q_2/r$. Setting this equal to $\\\\frac12 U$ gives $kq_1q_2/r "
            "= \\\\frac12 U$ and therefore $r = 2r_0 = " + L.pl(r_half, 2)
            + " \\\\ \\\\mathrm{m}$ (M1)(A1). Since kinetic energies scale as "
            "the square of the speeds and the total is halved, both speeds are "
            "lower by a factor of $\\\\sqrt{2}$: $v_1 = " + L.pl(v1_half, 4)
            + " \\\\ \\\\mathrm{m\\\\,s^{-1}}$ and $v_2 = "
            + L.pl(v2_half, 4) + " \\\\ \\\\mathrm{m\\\\,s^{-1}}$ (A1). "
            "Momentum still cancels because both have been scaled by the same "
            "factor.\\\\n\\\\n"
            "**(d)** The forces are equal, which makes the impulses equal and "
            "opposite, and that is a statement about momentum rather than "
            "energy (A1). Work is force times displacement, and the lighter "
            "body accelerates more, so while the pair separates it travels "
            "further in the same interval and receives more work (A1). The "
            "quantitative version is that the two displacements from any "
            "chosen starting instant stand in the ratio $m_2:m_1$, exactly as "
            "the energies do (A1). If the masses were equal, equal sharing "
            "would follow: the speed ratio would become one to one, and each "
            "body would take $" + L.pl(0.5 * U, 4) + " \\\\ "
            "\\\\mathrm{J}$ (A1). The same partition governs every separation "
            "of two bodies held together by a mutual attraction or repulsion, "
            "whether the binding is electrical, gravitational, or a compressed "
            "spring."
        ),
        markscheme_notes=(
            "In (a) require the substitution and permit the value in joules or "
            "millijoules. The 'what becomes of each' question is worth "
            "insisting on: candidates often treat the potential energy as "
            "simply disappearing rather than being transferred, which then "
            "makes (b) look unmotivated.\\\\n\\\\n"
            "In (b) the order matters and is the discriminator: the momentum "
            "statement must come first, because without it the energy equation "
            "has two unknowns. Award one method mark for $m_1v_1 = m_2v_2$ "
            "used with a correct sign convention, one for the energy equation, "
            "and do not give the energy-share marks to a candidate who has "
            "halved the total and then checked momentum afterwards.\\\\n\\\\n"
            "In (c) the common error is to halve the separation instead of "
            "doubling it, because the energy falls as $1/r$. Ask yourself, "
            "when marking, whether the candidate has said which way the "
            "remaining energy behaves; if the reasoning is stated, reward "
            "follow-through on the arithmetic.\\\\n\\\\n"
            "In (d) accept any argument that reaches the displacement ratio. "
            "The compressed-spring and explosive-decay analogues are both "
            "worth credit and worth mentioning in feedback, since they let a "
            "candidate check the result against something already known.\\\\n\\\\n"
            "Do not require an answer to three significant figures throughout; "
            "two is normal practice here, and the values that matter for "
            "checking are the ratio $m_2:m_1 = " + L.pl(m2 / m1, 2) + "$ and "
            "the total " + L.pl(U * 1e3, 3) + " mJ."
        ),
        explanation=(
            "The result generalises immediately and is worth stating in that "
            "form, because the general form is easier to remember than the "
            "arithmetic. When two bodies separate under a mutual force, "
            "starting from rest, the momenta are equal and opposite at every "
            "instant. Writing the kinetic energy as $p^2/(2m)$ shows that it "
            "stands in the ratio $1/m_1 : 1/m_2$: the lighter body always "
            "takes the larger share, by exactly the factor by which it is "
            "lighter. Nothing in that argument depends on the force law, which "
            "is why the same partition appears for an explosion, a compressed "
            "spring, or two masses falling together under gravity.\\n\\n"
            "The reason the equal-force intuition misleads is that it is an "
            "argument about impulse that has been misread as an argument about "
            "work. Equal forces acting for equal times give equal momentum "
            "changes, which is what constrains the ratio of the speeds. Equal "
            "forces acting through unequal displacements give unequal work, "
            "which is precisely why the energies differ. In this pair the "
            "lighter sphere takes three quarters of the "
            + L.pl(U * 1e3, 3) + " mJ and ends with three times the speed, so "
            "its kinetic energy advantage is the product of those two facts: "
            "a momentum three times larger would be wrong, but equal momenta "
            "combined with a three-to-one speed ratio gives a three-to-one "
            "energy ratio.\\n\\n"
            "There is a second lesson in part (c). Because the interaction "
            "energy goes as one over separation, halving the energy remaining "
            "means doubling the distance, not halving it. Every stage of the "
            "motion is self-similar in the sense that the speeds stay in the "
            "same ratio throughout -- only the common scale factor changes -- "
            "because momentum conservation constrains the ratio at every "
            "instant and not merely at the end. That is why presenting the "
            "answer at an intermediate separation is a stronger test than "
            "asking only for the final state: it asks for the constraint to be "
            "used as a constraint rather than as an endpoint condition.\\n\\n"
            "Finally, the item sits squarely inside the guide even though it "
            "combines two themes. Coulomb's law and electric potential energy "
            "supply the stored energy; momentum conservation supplies the "
            "partition. Neither is optional, and a candidate who reaches for "
            "only one of them produces an answer that is wrong in a way the "
            "other law detects immediately -- which is the most useful kind of "
            "wrong answer for a student to have made."
        ),
        provenance={
            "source_family": "original",
            "inspired_by": "original",
            "resource_origin": None,
            "adaptation": None,
            "rights": "original",
        },
        verification={
            "method": "The stored energy, both final kinetic energies and both "
                      "speeds are checked independently; the two momenta are "
                      "verified equal and opposite to nine figures, the "
                      "energies are verified to sum to the stored value, and "
                      "the half-energy separation is checked to leave exactly "
                      "half the energy still stored.",
            "assertions": [
                "approx(8.99e9*3.0e-6*1.0e-6/0.40, 0.067425, 1e-9)",
                "approx(8.99e9*3.0e-6*1.0e-6/0.16, 0.1685625, 1e-9)",
                "approx(0.067425*0.060/0.080, 0.05056875, 1e-9)",
                "approx(0.067425*0.020/0.080, 0.01685625, 1e-9)",
                "approx(0.05056875 + 0.01685625, 0.067425, 1e-12)",
                "approx(sqrt(2*0.05056875/0.020), 2.24875, 1e-4)",
                "approx(sqrt(2*0.01685625/0.060), 0.7495833, 1e-5)",
                "approx(0.020*sqrt(2*0.05056875/0.020), "
                "0.060*sqrt(2*0.01685625/0.060), 1e-9)",
                "approx(0.5*0.020*(2.24875)**2 + 0.5*0.060*(0.7495833)**2, "
                "0.067425, 1e-6)",
                "approx(8.99e9*3.0e-6*1.0e-6/0.80, 0.0337125, 1e-9)",
                "approx(2*0.0337125, 0.067425, 1e-12)",
            ],
            "solution_skeleton": [
                "compute the stored potential energy and the initial force",
                "impose zero total momentum to get the speed ratio",
                "combine with energy conservation for each kinetic energy",
                "extract both speeds from their kinetic energies",
                "find the separation at which half the energy remains stored",
                "justify the unequal share through equal impulse and unequal "
                "displacement",
            ],
        },
    )


ITEMS = [
    it_turntable(),
    it_deflection(),
    it_pair_release(),
]
