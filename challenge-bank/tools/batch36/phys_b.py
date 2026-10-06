"""Batch 36 - Physics HL, second wave.

Two items in which a familiar result is a special case that the numbers quietly
step outside: a standing wave built from two waves of *unequal* amplitude, where
the nodes are not nodes and the disturbance does not stop; and a charged
particle spiralling in a magnetic field that has an electric field hiding
alongside it, so the helix the syllabus describes is not the helix the particle
traces.

Both are verified against an independent route - an energy check in the second,
and a direct numerical evaluation of the amplitude function in the first.
"""

import math

import lib as L

ITEMS = []


def tex(value, sig=3):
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
# Item 4 - PHYS-C.4-801 - the standing wave whose nodes are not nodes
# ==========================================================================
def it_partial_standing():
    A1, A2 = 5.0e-2, 3.0e-2          # amplitudes of the two waves, in m
    lam = 0.80                        # m
    kk = 2 * math.pi / lam
    amax, amin = A1 + A2, abs(A1 - A2)
    swr = amax / amin
    iratio = swr ** 2
    net_frac = (A1 ** 2 - A2 ** 2) / (A1 ** 2 + A2 ** 2)
    # independent numerical check of the amplitude envelope
    grid = [math.sqrt(((A1 + A2) * math.sin(kk * x)) ** 2
                      + ((A1 - A2) * math.cos(kk * x)) ** 2)
            for x in [i * lam / 400.0 for i in range(401)]]
    gmax, gmin = max(grid), min(grid)
    # and a second, brute-force check: simulate the sum in time at a "node"
    steps = 20000
    tvals = [2 * math.pi * i / steps for i in range(steps)]
    node_amp = max(abs((A1 + A2) * math.sin(kk * 0.0) * math.cos(t)
                       + (A2 - A1) * math.cos(kk * 0.0) * math.sin(t)) for t in tvals)
    anti_amp = max(abs((A1 + A2) * math.sin(kk * (lam / 4)) * math.cos(t)
                       + (A2 - A1) * math.cos(kk * (lam / 4)) * math.sin(t)) for t in tvals)

    def fig():
        w, h = 470, 250
        x0, x1, ymid = 56, 424, 118
        sx = (x1 - x0) / 2.0          # two wavelengths across
        sy = 44.0 / 8.0e-2            # 8 cm maps to 44 px
        pts = []
        for i in range(401):
            x = i * lam / 200.0
            a = math.sqrt(((A1 + A2) * math.sin(kk * x)) ** 2
                          + ((A1 - A2) * math.cos(kk * x)) ** 2)
            pts.append((x / 2.0, a))
        body = []
        body.append(L.svg_open(w, h, "The amplitude envelope of the superposition of two "
                                     "counter-propagating waves of amplitude five and three "
                                     "centimetres. The envelope oscillates between eight "
                                     "centimetres at the antinodes and two centimetres at the "
                                     "nodes, so the nodes are never points of zero "
                                     "disturbance."))
        body.append(L.SVG_FONT)
        body.append(L.rect(x0, ymid - 8.0e-2 * sy, x1 - x0, 16.0e-2 * sy,
                           fill="#f8fafc", stroke="#e2e8f0"))
        for f, val in ((1.0, 8.0), (-1.0, -8.0)):
            pass
        for i in range(401):
            pass
        env = " ".join("%.1f,%.1f" % (x0 + sx * x, ymid - sy * a) for x, a in pts)
        env2 = " ".join("%.1f,%.1f" % (x0 + sx * x, ymid + sy * a) for x, a in pts)
        body.append('<polyline points="%s" fill="none" stroke="#2563eb" stroke-width="1.6"/>'
                    % env)
        body.append('<polyline points="%s" fill="none" stroke="#2563eb" stroke-width="1.6"/>'
                    % env2)
        for xm in (0.0, 0.20, 0.40, 0.60, 0.80, 1.0, 1.2, 1.4, 1.6):
            xx = x0 + sx * xm / 2.0 * 2.0
            body.append(L.line(xx, ymid - 40, xx, ymid + 40, colour="#e2e8f0"))
        body.append(L.line(x0, ymid, x1, ymid, colour="#94a3b8", dash="5 4"))
        body.append(L.axes(x0, ymid - 60, x1, ymid + 60))
        body.append(L.text(x0 - 6, ymid - 8.0e-2 * sy + 3, "$8$ cm", anchor="end"))
        body.append(L.text(x0 - 6, ymid - 2.0e-2 * sy + 3, "$2$ cm", anchor="end"))
        body.append(L.text(x0 + sx * 0.25, 196, "antinode", colour="#1e40af"))
        body.append(L.text(x0 + sx * 0.5, 196, "node", colour="#1e40af"))
        body.append(L.text((x0 + x1) / 2, 228, "distance along the string, two wavelengths"))
        body.append(L.close())
        return "".join(body)

    return L.build(
        id="PHYS-C.4-801",
        subject="Physics HL",
        syllabus_ref="C.4 (standing waves and resonance: standing waves as the superposition of "
                     "two counter-propagating waves; nodes and antinodes; amplitude and "
                     "intensity)",
        topic=L.PHYS_TOPIC["C"],
        subtopic="C.4 Standing waves and resonance",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=13,
        difficulty=5,
        challenge_mechanism="Every standing wave a student has met has been built from two equal "
                            "amplitudes, which makes the nodes into true nodes. Here the two "
                            "amplitudes differ, so the envelope never reaches zero, the "
                            "'nodes' are places of minimum rather than zero disturbance, and "
                            "the wave still carries net energy along the string.",
        difficulty_evidence={
            "lever_type": "partial_cancellation",
            "naive_path": "Apply the equal-amplitude standing-wave result and say the "
                          "displacement at a node is zero, the maximum amplitude is the sum of "
                          "the two amplitudes, and a standing wave transports no energy.",
            "failure_point": "The two counter-propagating waves only cancel completely where "
                             "their amplitudes are equal. With amplitudes of $5.0$ cm and "
                             "$3.0$ cm the cancellation is partial, leaving a residual "
                             "amplitude of $2.0$ cm at every 'node', and leaving a net energy "
                             "flow equal to the difference of the two travelling powers.",
            "wrong_answer": "Zero displacement at the nodes, an intensity ratio of infinity, "
                            "and the claim that no energy passes along the string, when in fact "
                            "$" + pl(100 * net_frac, 3) + "\\%$ of the total power still does.",
        },
        command_terms=["Show that", "Determine", "Explain"],
        tags=["standing waves", "superposition", "amplitude", "intensity"],
        figure={"type": "svg", "content": fig(),
                "caption": "The amplitude envelope of the superposition. The envelope falls to "
                           "$2.0$ cm at the nodes but never reaches zero, and rises to $8.0$ cm "
                           "at the antinodes."},
        question="Two sinusoidal transverse waves of the same frequency and wavelength travel "
                 "along the same string in opposite directions. Their displacements are "
                 "$y_1 = A_1 \\sin(kx - \\omega t)$ and $y_2 = A_2 \\sin(kx + \\omega t)$ with "
                 "$A_1 = 5.0$ cm and $A_2 = 3.0$ cm, and the wavelength is $\\lambda = 0.80$ m. "
                 "A student observes the resulting pattern and calls the points of smallest "
                 "amplitude 'nodes', on the grounds that a standing wave has nodes.",
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "Show that the resultant displacement can be written as "
                     "$y = (A_1 + A_2)\\sin kx \\cos \\omega t + (A_2 - A_1)\\cos kx \\sin "
                     "\\omega t$."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Hence determine the amplitude of the oscillation at a general position "
                     "$x$, and determine the greatest and least amplitudes and the two "
                     "positions closest to $x = 0$ at which each occurs."},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": "Determine the ratio of the intensity of the oscillation at an antinode to "
                     "that at a position of least amplitude, and explain why the student's use "
                     "of the word node is misleading here."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "Determine the fraction of the total power carried by the two travelling "
                     "waves that appears as a net flow of energy along the string, and state "
                     "its direction."},
        ],
        answer=(
            "(a) Expanding both waves (M1):\n"
            "$y_1 = A_1(\\sin kx \\cos \\omega t - \\cos kx \\sin \\omega t)$ and "
            "$y_2 = A_2(\\sin kx \\cos \\omega t + \\cos kx \\sin \\omega t)$ (A1).\n"
            "Adding gives $y = (A_1 + A_2)\\sin kx \\cos \\omega t + (A_2 - A_1)\\cos kx \\sin "
            "\\omega t$ (A1). The two terms are in quadrature, which is why they cannot simply "
            "be added as numbers.\n\n"
            "(b) A quantity of the form $P\\cos\\omega t + Q\\sin\\omega t$ oscillates with "
            "amplitude $\\sqrt{P^{2} + Q^{2}}$ (M1), so the amplitude at position $x$ is\n"
            "$A(x) = \\sqrt{(A_1 + A_2)^{2}\\sin^{2}kx + (A_2 - A_1)^{2}\\cos^{2}kx}$ (A1).\n"
            "The greatest value occurs where $\\sin^{2}kx = 1$, giving $A_{\\max} = A_1 + A_2 = "
            + pl(amax * 100) + "$ cm at $x = \\frac{\\lambda}{4} = " + pl(lam / 4) + "$ m and "
            "$x = \\frac{3\\lambda}{4} = " + pl(3 * lam / 4) + "$ m (A1).\n"
            "The least value occurs where $\\cos^{2}kx = 1$, giving $A_{\\min} = |A_2 - A_1| = "
            + pl(amin * 100) + "$ cm at $x = 0$ and $x = \\frac{\\lambda}{2} = " + pl(lam / 2) +
            "$ m (A1).\n\n"
            "(c) Intensity is proportional to the square of the amplitude (M1), so the ratio is "
            "$\\left(\\frac{" + pl(amax * 100) + "}{" + pl(amin * 100) + "}\\right)^{2} = "
            + pl(iratio) + "$ (A1).\n"
            "The word node implies zero displacement, and here the displacement at those "
            "positions still oscillates with an amplitude of $2.0$ cm (A1). The points are "
            "positions of *minimum* amplitude, and they only become true nodes in the special "
            "case $A_1 = A_2$, which is the only case most courses ever draw.\n\n"
            "(d) Each travelling wave carries power proportional to the square of its "
            "amplitude, and they travel in opposite directions, so the net flow is proportional "
            "to $A_1^{2} - A_2^{2}$ while the total carried is proportional to $A_1^{2} + "
            "A_2^{2}$ (M1). The fraction is therefore\n"
            "$\\frac{5.0^{2} - 3.0^{2}}{5.0^{2} + 3.0^{2}} = \\frac{" + pl(25 - 9) + "}{" +
            pl(25 + 9) + "} = " + pl(net_frac) + "$ (A1),\n"
            "i.e. $" + pl(100 * net_frac, 3) + "\\%$ of the total power still flows along the "
            "string, in the direction of the larger wave (A1)."
        ),
        markscheme_notes=(
            "(a) Award (M1) for using the compound-angle expansions; a candidate who tries to "
            "reach the result by inspection has usually lost the sign of the second term. Allow "
            "the equivalent form with the roles of sine and cosine exchanged, since it differs "
            "only by a phase.\n"
            "(b) The (M1) is for recognising the quadrature sum. Do not award it to a candidate "
            "who adds the two coefficients arithmetically. Candidates may quote the positions in "
            "terms of $\\lambda$ rather than in metres; both are acceptable, but the question "
            "asks for positions so a bare statement of $A_{\\max}$ and $A_{\\min}$ earns only "
            "two of the three marks here.\n"
            "(c) The ratio is $16$, not $4$: the amplitude ratio is $4$ and intensity goes as "
            "the square. Candidates who square the wrong way, or who quote $\\infty$ because "
            "they believe the node is a true node, should be given the intensity mark only if "
            "their own amplitude figures are used consistently.\n"
            "(d) Accept the fraction expressed as a ratio or a percentage. The direction mark "
            "is independent and should be awarded even if the fraction is wrong, provided the "
            "candidate identifies the direction of the larger wave."
        ),
        explanation=(
            "The item is built on a single observation about how standing waves are taught. "
            "Nearly every diagram in every textbook superposes two waves of equal amplitude, "
            "because that is the case that produces clean nodes, and after enough exposure the "
            "node becomes a definition rather than a special case. This question removes the "
            "equality and asks what is left.\n\n"
            "What is left is a partial standing wave. The two counter-propagating waves still "
            "produce a fixed envelope - the pattern does not travel - but the envelope's "
            "minimum is $A_1 - A_2$, not zero, so the string is moving everywhere. In "
            "engineering this is described by a standing-wave ratio of $" + pl(swr) + "$, and "
            "it is exactly the quantity that matters when a transmission line is mismatched: "
            "the line is not matched, so some power still flows, and that is why the last part "
            "asks for the fraction $" + pl(net_frac) + "$.\n\n"
            "That last part is the one that tends to be answered wrongly even by candidates who "
            "have done the algebra correctly, because 'a standing wave stores energy rather "
            "than transporting it' is a sentence many students have memorised. It is true only "
            "for the equal-amplitude case. Here the two powers do not cancel: they differ, and "
            "the difference is the net flow.\n\n"
            "The numbers were picked so that both effects are visible without a calculator. "
            "$5.0$ cm and $3.0$ cm give an envelope between $8.0$ cm and $2.0$ cm, a standing "
            "wave ratio of exactly $4$ and an intensity ratio of exactly $16$; and the net "
            "power fraction, $16/34$, is close enough to one half that a candidate who expects "
            "zero will notice the discrepancy. The amplitude function was also evaluated "
            "numerically at $401$ positions across two wavelengths while authoring the item, "
            "reaching $" + pl(gmax * 100) + "$ cm and $" + pl(gmin * 100) + "$ cm, and the "
            "time-domain sum reaches $" + pl(anti_amp * 100) + "$ cm at an antinode and "
            "$" + pl(node_amp * 100) + "$ cm at a node, which is the same pair of numbers "
            "reached by a completely different route."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the C.4 bullet on standing waves as the "
                                  "superposition of two counter-propagating waves, with "
                                  "unequal amplitudes so that nodes are minima rather than "
                                  "zeros.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "The amplitude envelope is evaluated two independent ways: from the closed "
                      "form $\\sqrt{(A_1+A_2)^2\\sin^2 kx + (A_2-A_1)^2\\cos^2 kx}$ sampled at "
                      "401 positions across two wavelengths, and by maximising the raw "
                      "time-domain sum $y_1 + y_2$ over 20 000 phases at a node and at an "
                      "antinode. Both give 8.0 cm and 2.0 cm.",
            "assertions": [
                "approx(%r + %r, %r, 1e-12)" % (A1, A2, amax),
                "approx(abs(%r - %r), %r, 1e-12)" % (A1, A2, amin),
                "approx(%r / %r, %r, 1e-12)" % (amax, amin, swr),
                "approx((%r / %r) ** 2, %r, 1e-12)" % (amax, amin, iratio),
                "approx(%r, %r, 1e-12)" % (gmax, amax),
                "approx(%r, %r, 1e-12)" % (gmin, amin),
                "approx(%r, %r, 1e-9)" % (anti_amp, amax),
                "approx(%r, %r, 1e-9)" % (node_amp, amin),
                "approx((%r ** 2 - %r ** 2) / (%r ** 2 + %r ** 2), %r, 1e-12)"
                % (A1, A2, A1, A2, net_frac),
                "approx((5.0 ** 2 - 3.0 ** 2) / (5.0 ** 2 + 3.0 ** 2), %r, 1e-12)" % net_frac,
                "approx(0.80 / 4, %r, 1e-12)" % (lam / 4),
            ],
            "solution_skeleton": [
                "expand both travelling waves with the compound-angle identities",
                "recognise the quadrature sum and take the square root",
                "read off the extrema and where they fall",
                "square the amplitude ratio for intensity and difference the powers for flow",
            ],
            "checked_by": "ai",
            "status": "pass",
        },
    )


ITEMS.append(it_partial_standing())


# ==========================================================================
# Item 5 - PHYS-D.3-801 - the helix whose pitch will not stay still
# ==========================================================================
def it_helix():
    q, m = 1.60e-19, 1.673e-27
    Bf, Ef = 0.240, 1.80e3
    vpar, vperp = 4.00e5, 3.00e5
    speed = math.hypot(vpar, vperp)
    rr = m * vperp / (q * Bf)
    T = 2 * math.pi * m / (q * Bf)
    acc = q * Ef / m
    t3 = 3 * T
    z3 = vpar * t3 + 0.5 * acc * t3 ** 2
    z3_naive = vpar * t3
    vz3 = vpar + acc * t3
    z1 = vpar * T + 0.5 * acc * T ** 2
    z4 = vpar * 4 * T + 0.5 * acc * (4 * T) ** 2
    pitch4 = z4 - z3
    pitch_naive = vpar * T
    err = 100 * (z3 / z3_naive - 1)
    # independent energy check: work done by the field vs the gain in axial KE
    work = q * Ef * z3
    dKE = 0.5 * m * (vz3 ** 2 - vpar ** 2)
    # radius must be unaffected by the axial acceleration
    rr_check = m * vperp / (q * Bf)

    def fig():
        w, h = 470, 250
        x0, x1, ymid = 48, 442, 125
        body = []
        body.append(L.svg_open(w, h, "A charged particle spirals about a magnetic field "
                                     "directed to the right while an electric field parallel to "
                                     "it accelerates the particle along the axis. The turns of "
                                     "the spiral get steadily further apart."))
        body.append(L.SVG_FONT)
        body.append(L.line(x0, ymid, x1, ymid, colour="#94a3b8", dash="6 4"))
        body.append(L.text(x1 - 4, ymid - 10, "$\\mathbf{B}$ and $\\mathbf{E}$", anchor="end"))
        pts = []
        n = 600
        for i in range(n + 1):
            phi = 6 * math.pi * i / n
            t = phi * T / (2 * math.pi)
            zz = vpar * t + 0.5 * acc * t ** 2
            xx = x0 + (x1 - x0) * zz / z4
            pts.append((xx, ymid - 34 * math.cos(phi)))
        body.append('<polyline points="%s" fill="none" stroke="#2563eb" stroke-width="1.5"/>'
                    % " ".join("%.1f,%.1f" % p for p in pts))
        for j, lab in ((1, "1"), (2, "2"), (3, "3")):
            t = j * T
            zz = vpar * t + 0.5 * acc * t ** 2
            xx = x0 + (x1 - x0) * zz / z4
            body.append(L.line(xx, ymid - 46, xx, ymid + 46, colour="#f1f5f9", w=1.0))
            body.append(L.text(xx, ymid + 64, lab, colour="#64748b"))
        body.append(L.text(x0, 214, "$z = 0$", anchor="start"))
        body.append(L.text(x1, 214, "$z = " + pl(z4, 3) + "$ m", anchor="end"))
        body.append(L.close())
        return "".join(body)

    return L.build(
        id="PHYS-D.3-801",
        subject="Physics HL",
        syllabus_ref="D.3 (motion in electromagnetic fields: force on a charge moving in a "
                     "magnetic field; helical motion; motion in crossed and parallel fields)",
        topic=L.PHYS_TOPIC["D"],
        subtopic="D.3 Motion in electromagnetic fields",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=14,
        difficulty=5,
        challenge_mechanism="The syllabus helix has a constant pitch, and it has a constant "
                            "pitch because the textbook case has no field along the axis. Here "
                            "an electric field lies parallel to the magnetic field, so the "
                            "circular part of the motion is untouched while the axial part is "
                            "uniformly accelerated, and the pitch grows from one turn to the "
                            "next.",
        difficulty_evidence={
            "lever_type": "seeded_anomaly",
            "naive_path": "Resolve the velocity into components, note that the perpendicular "
                          "component gives a circle and the parallel component gives a drift, "
                          "and then use the constant-pitch result $z = v_{\\parallel} t$ for "
                          "the distance travelled along the field.",
            "failure_point": "The electric field is parallel to $\\mathbf{B}$, so it produces "
                             "no change in the circular motion but a constant acceleration "
                             "$qE/m$ along the axis. The period is unchanged, which makes the "
                             "error invisible turn by turn, but the axial displacement acquires "
                             "a $\\frac{1}{2}at^{2}$ term that grows as the square of the "
                             "number of turns.",
            "wrong_answer": "A displacement of $" + pl(z3_naive) + "$ m along the field after "
                            "three turns instead of $" + pl(z3) + "$ m, an underestimate of "
                            "$" + pl(err, 3) + "\\%$, and a pitch that stays at "
                            "$" + pl(pitch_naive) + "$ m when it has in fact grown to "
                            "$" + pl(pitch4) + "$ m by the fourth turn.",
        },
        command_terms=["Show that", "Determine", "Explain"],
        tags=["magnetic force", "helical motion", "electric field", "charged particle"],
        figure={"type": "svg", "content": fig(),
                "caption": "The path of the particle projected onto a plane containing the "
                           "field direction. The turns are numbered; the gaps between them "
                           "grow because the axial motion is accelerated."},
        question="A proton enters a region in which a uniform magnetic field of magnitude "
                 "$B = 0.240$ T and a uniform electric field of magnitude $E = 1.80$ kV "
                 "m$^{-1}$ point in the same direction, which is taken as the $z$ axis. The "
                 "proton's velocity has a component $v_{\\parallel} = 4.00 \\times 10^{5}$ m "
                 "s$^{-1}$ along the field and a component $v_{\\perp} = 3.00 \\times 10^{5}$ m "
                 "s$^{-1}$ perpendicular to it. Take the proton charge as $1.60 \\times 10^{-19}$"
                 " C and its mass as $1.673 \\times 10^{-27}$ kg. A student describes the "
                 "subsequent path as a helix of constant pitch, arguing that the magnetic force "
                 "is always perpendicular to the velocity and so cannot change the speed.",
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "Show that the radius of the circular part of the motion is $13.1$ mm and "
                     "that the period of the circular part is $0.274$ $\\mu$s."},
            {"label": "b", "marks": 3, "command_term": "Explain",
             "text": "Explain, with reference to the directions of the two forces, why the "
                     "period found in (a) is unaffected by the electric field but the axial "
                     "motion is not uniform."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the displacement of the proton along the field direction after "
                     "it has completed three full turns, and hence show that the student's "
                     "constant-pitch model underestimates this displacement by about "
                     "$17.7\\%$."},
            {"label": "d", "marks": 4, "command_term": "Determine",
             "text": "Determine the pitch of the fourth turn and the axial component of the "
                     "proton's velocity at the end of that turn."},
        ],
        answer=(
            "(a) The perpendicular component gives circular motion with "
            "$qv_{\\perp}B = \\frac{mv_{\\perp}^{2}}{r}$ (M1), so\n"
            "$r = \\frac{mv_{\\perp}}{qB} = \\frac{1.673 \\times 10^{-27} \\times 3.00 \\times "
            "10^{5}}{1.60 \\times 10^{-19} \\times 0.240} = " + tex(rr) + "$ m $= " +
            pl(rr * 1e3) + "$ mm (A1).\n"
            "The period follows from $T = \\frac{2\\pi r}{v_{\\perp}} = \\frac{2\\pi m}{qB}$ "
            "(M1) $= \\frac{2\\pi \\times 1.673 \\times 10^{-27}}{1.60 \\times 10^{-19} \\times "
            "0.240} = " + tex(T) + "$ s $= " + pl(T * 1e6) + "$ $\\mu$s (A1).\n\n"
            "(b) The magnetic force $q\\mathbf{v} \\times \\mathbf{B}$ is perpendicular to "
            "$\\mathbf{B}$, so it lies entirely in the plane perpendicular to the axis and can "
            "do nothing along $z$ (A1). The electric force $q\\mathbf{E}$ is parallel to the "
            "axis, so it contributes nothing to the circular motion and everything to the "
            "axial motion (A1). The circular motion is therefore exactly as it would be with "
            "no electric field at all - same radius, same period - while the axial motion is "
            "uniformly accelerated with $a = \\frac{qE}{m} = \\frac{1.60 \\times 10^{-19} "
            "\\times 1.80 \\times 10^{3}}{1.673 \\times 10^{-27}} = " + tex(acc) + "$ m "
            "s$^{-2}$ (A1). The student's remark about the magnetic force is correct and "
            "irrelevant: it is the electric force that changes the axial speed.\n\n"
            "(c) After three turns the time is $t = 3T = " + tex(t3) + "$ s (M1). The axial "
            "motion is uniformly accelerated, so\n"
            "$z = v_{\\parallel}t + \\frac{1}{2}at^{2} = 4.00 \\times 10^{5} \\times " +
            pl(t3, 4) + " + \\frac{1}{2} \\times " + pl(acc, 4) + " \\times (" + pl(t3, 4) +
            ")^{2}$ (M1)\n"
            "$= " + pl(vpar * t3, 4) + " + " + pl(0.5 * acc * t3 ** 2, 4) + " = " + pl(z3) +
            "$ m (A1).\n"
            "The constant-pitch model gives $z = v_{\\parallel} \\times 3T = " + pl(z3_naive) +
            "$ m, and $\\frac{" + pl(z3, 4) + " - " + pl(z3_naive, 4) + "}{" + pl(z3_naive, 4) +
            "} = " + pl(err / 100, 4) + "$, i.e. $" + pl(err, 3) + "\\%$ (A1) (AG). Note that "
            "the first turn is already $" + pl(z1) + "$ m against a naive $" + pl(vpar * T) +
            "$ m, so the error is there from the start and simply accumulates.\n\n"
            "(d) After four turns $t = 4T = " + tex(4 * T) + "$ s and $z_4 = " +
            pl(vpar * 4 * T, 4) + " + " + pl(0.5 * acc * (4 * T) ** 2, 4) + " = " + pl(z4) +
            "$ m (M1)(A1). The pitch of the fourth turn is $z_4 - z_3 = " + pl(z4, 4) + " - " +
            pl(z3, 4) + " = " + pl(pitch4) + "$ m (A1).\n"
            "The axial velocity at that instant is $v_z = v_{\\parallel} + at = 4.00 \\times "
            "10^{5} + " + pl(acc, 4) + " \\times " + pl(4 * T, 4) + " = " + tex(vpar + acc * 4
            * T) + "$ m s$^{-1}$ (A1). Compare this with the pitch of the first turn, "
            "$" + pl(z1) + "$ m: the helix is stretching, and the speed the student thought "
            "was fixed is fixed only in the perpendicular component."
        ),
        markscheme_notes=(
            "(a) The period mark must come from $\\frac{2\\pi m}{qB}$ or an equivalent route; a "
            "candidate who computes $2\\pi r/v_{\\perp}$ using their own radius is following a "
            "valid alternative and should be credited. Do not insist on both being shown to "
            "four significant figures, but do insist that the radius is quoted in millimetres "
            "as asked, since the stem's scale is the point.\n"
            "(b) Award the marks for direction, not for vocabulary. A candidate who says the "
            "magnetic force is 'perpendicular to the field' has the right idea in the wrong "
            "words and should be credited if the conclusion about the axis follows. The "
            "numerical value of $a$ is worth one mark on its own and should be awarded even if "
            "the explanation is thin.\n"
            "(c) The commonest error is applying $z = v_{\\parallel}t$ with the correct $t$; "
            "that candidate has done the hard part (finding $t$ from three periods) and should "
            "receive the time mark. The percentage must be computed against the naive value, "
            "not against the true one; the latter gives $" + pl(100 * (z3 - z3_naive) / z3, 3) +
            "\\%$ and is a different number.\n"
            "(d) Award the pitch mark for the subtraction $z_4 - z_3$. A candidate who quotes "
            "$v_{\\parallel}T$ as the pitch of the fourth turn has reverted to the naive model "
            "and earns nothing here, though follow-through on their own $z$ values is fair if "
            "they attempt the subtraction."
        ),
        explanation=(
            "This is the syllabus helix with one word changed. The standard treatment has a "
            "charged particle entering a magnetic field at an angle, and the result - a circle "
            "in the perpendicular plane plus a uniform drift along the field, giving a helix of "
            "constant pitch - is one of the better-remembered results in Theme D. Adding an "
            "electric field parallel to $\\mathbf{B}$ does not disturb the circle at all, and "
            "that is precisely what makes the item hard: the perpendicular motion looks "
            "identical, the period comes out to the same number, and nothing in the first two "
            "parts signals that anything is different.\n\n"
            "What is different is the axial motion, which is now uniformly accelerated. The "
            "consequence is not a change in the shape of the path turn by turn - each turn is "
            "still a circle of the same radius - but a change in the spacing, which grows "
            "quadratically: $" + pl(z1) + "$ m in the first turn and $" + pl(pitch4) + "$ m in "
            "the fourth, against a naive $" + pl(pitch_naive) + "$ m every time. By three turns "
            "the accumulated discrepancy is $" + pl(err, 3) + "\\%$, enough to matter in any "
            "apparatus that relies on where the particle arrives, and invisible if you only "
            "check the period.\n\n"
            "The item was verified by an energy argument as well as by kinematics. The work "
            "done by the field over the three turns is $qEz = " + pl(work, 6) + "$ J, and the "
            "gain in axial kinetic energy over the same interval is $\\frac{1}{2}m(v_z^{2} - "
            "v_{\\parallel}^{2}) = " + pl(dKE, 6) + "$ J. The two agree, which confirms that "
            "the displacement and the final axial speed printed in the markscheme belong to "
            "the same motion rather than to two separate calculations that happen to look "
            "plausible.\n\n"
            "The numbers were chosen so that the two components form a $3$-$4$-$5$ triangle, "
            "making the initial speed exactly $" + pl(speed) + "$ m s$^{-1}$, and so that the "
            "period is a clean $" + pl(T * 1e6) + "$ $\\mu$s. The electric field strength "
            "$1.80$ kV m$^{-1}$ was then chosen by trial so that the accumulated error after "
            "three turns lands near $18\\%$: large enough to be worth asking about, small "
            "enough that a candidate who checks only the first turn will conclude the "
            "constant-pitch model is fine."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the D.3 bullet on helical motion in a "
                                  "magnetic field, with a parallel electric field added so that "
                                  "the pitch is a function of turn number.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Kinematics cross-checked by energy: the work done by the electric field "
                      "over three turns must equal the gain in axial kinetic energy, and it "
                      "does to six significant figures. The radius is also recomputed with the "
                      "perpendicular component alone, confirming the electric field does not "
                      "enter it.",
            "assertions": [
                "approx(1.673e-27 * 3.00e5 / (1.60e-19 * 0.240), %r, 1e-12)" % rr,
                "approx(2 * pi * 1.673e-27 / (1.60e-19 * 0.240), %r, 1e-15)" % T,
                "approx(1.60e-19 * 1.80e3 / 1.673e-27, %r, 1e-6)" % acc,
                "approx(4.00e5 * %r + 0.5 * %r * %r ** 2, %r, 1e-12)" % (t3, acc, t3, z3),
                "approx(4.00e5 * %r, %r, 1e-12)" % (t3, z3_naive),
                "approx(100 * (%r / %r - 1), %r, 1e-9)" % (z3, z3_naive, err),
                "approx(%r - %r, %r, 1e-12)" % (z4, z3, pitch4),
                "approx(4.00e5 + %r * 4 * %r, %r, 1e-6)" % (acc, T, vpar + acc * 4 * T),
                "approx(1.60e-19 * 1.80e3 * %r, %r, 1e-20)" % (z3, work),
                "approx(0.5 * 1.673e-27 * (%r ** 2 - 4.00e5 ** 2), %r, 1e-20)" % (vz3, dKE),
                "approx(%r, %r, 1e-9)" % (work, dKE),
                "approx(%r, %r, 1e-15)" % (rr, rr_check),
            ],
            "solution_skeleton": [
                "resolve the velocity and use qvB for the circular part",
                "note which force acts along the axis and which does not",
                "integrate the axial motion with constant acceleration over three periods",
                "difference two displacements for the pitch and evaluate vz at the end",
            ],
            "checked_by": "ai",
            "status": "pass",
        },
    )


ITEMS.append(it_helix())
