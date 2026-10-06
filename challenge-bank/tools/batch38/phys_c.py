"""Batch 38, wave C. Four Physics HL items whose answers are the opposite of intuition.

Drag makes a satellite go faster. A beam cannot finish turning in the space it was
given. The Doppler shift vanishes exactly where you would expect it to peak. And two
stuck-together particles weigh more than the sum of their parts. Each is a case where
following the correct rule produces a result the candidate's instincts reject.
"""

import math

import lib as L

ITEMS = []


def it_satellite():
    # ------------------------------------------------------------------ numbers
    G, Me, ms = 6.674e-11, 5.97e24, 800.0
    GM = G * Me
    r1, r2 = 7.20e6, 7.00e6
    v1 = math.sqrt(GM / r1)              # 7438.99 m/s
    v2 = math.sqrt(GM / r2)              # 7544.51 m/s
    K1 = 0.5 * ms * v1 * v1
    K2 = 0.5 * ms * v2 * v2
    dK = K2 - K1                         # +6.32441e8 J
    dU = -GM * ms * (1.0 / r2 - 1.0 / r1)   # -1.264882e9 J
    dE = dK + dU                         # -6.324410e8 J
    T1 = 2.0 * math.pi * r1 / v1
    T2 = 2.0 * math.pi * r2 / v2

    def fig():
        gp = [
            L.svg_open(660, 250, "A satellite dropping into a lower circular orbit and "
                                 "speeding up as it does so"),
            L.SVG_FONT,
            L.circle(330, 125, 62, colour="#1e293b", fill="#f1f5f9", w=1.6),
            L.circle(330, 125, 18, colour="#2563eb", fill="#dbeafe", w=1.4),
            L.text(330, 130, "Earth", size=9.5, colour="#2563eb"),
            L.circle(330, 125, 150, colour="#dc2626", fill="none", w=1.4),
            L.dot(180, 125, r=3.4, colour="#dc2626"),
            L.line(180, 125, 168, 111, colour="#dc2626", w=2.0),
            L.text(140, 100, "higher orbit, slower", size=10, colour="#dc2626"),
            L.circle(330, 125, 112, colour="#059669", fill="none", w=1.4),
            L.dot(330, 13, r=3.4, colour="#059669"),
            L.line(330, 13, 348, 13, colour="#059669", w=2.0),
            L.text(360, 8, "lower orbit, faster", size=10, colour="#059669", anchor="start"),
            L.line(330, 125, 180, 125, colour="#94a3b8", w=1.0, dash="4 3"),
            L.text(250, 138, "7.20 Mm", size=9.5),
            L.line(330, 125, 330, 13, colour="#94a3b8", w=1.0, dash="4 3"),
            L.text(340, 84, "7.00 Mm", size=9.5, anchor="start"),
            L.text(330, 232, "drag removes energy; the speed rises", size=11,
                   colour="#1e293b"),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="PHYS-D.1-802",
        subject="Physics HL",
        syllabus_ref="D.1 (Gravitational fields: gravitational potential energy, orbital "
                     "speed and period for circular orbits, and the total energy of an "
                     "orbiting body)",
        topic=L.PHYS_TOPIC["D"],
        subtopic="D.1 Gravitational fields",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="A resistive force removes energy, and the satellite responds by "
                            "moving faster. The apparent contradiction resolves only once two "
                            "different books are kept: total mechanical energy falls because "
                            "potential energy falls twice as fast as kinetic energy rises.",
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": "Argue that drag opposes the motion, so the satellite slows down, "
                          "and reason about kinetic energy alone as if the orbit's radius "
                          "were fixed.",
            "failure_point": "The satellite is not decelerating along a fixed path; it "
                             "descends into orbits where the circular speed is higher. Speed "
                             "is tied to radius through v^2 = GM/r, and that relation has to "
                             "be used at both radii before any bookkeeping is possible.",
            "wrong_answer": "Reporting that drag removes kinetic energy, giving a lower "
                            "figure of merit of about 6.3 x 10^8 J lost from kinetic energy "
                            "alone, when kinetic energy actually increases by exactly that "
                            "amount.",
        },
        command_terms=["Determine", "Determine", "Determine", "Explain"],
        figure=L.figures("orbit-decay", fig(),
                         "A satellite transferring from a higher circular orbit to a lower "
                         "one."),
        question=(
            "A satellite of mass 800 kg is in a circular orbit of radius 7.20 Mm around the "
            "Earth. Over many orbits it loses energy to drag from the thin upper atmosphere "
            "and settles into a new circular orbit of radius 7.00 Mm.\\n\\n"
            "You may use $G = 6.674 \\\\times 10^{-11}$ N m squared per kg squared and "
            "$M_E = 5.97 \\\\times 10^{24}$ kg throughout. Assume the drag is weak enough "
            "that the orbit is circular at every stage."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Determine the orbital speed of the satellite in each of the two "
                     "circular orbits."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the change in the satellite's kinetic energy and the change "
                     "in its gravitational potential energy between the two orbits."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the total change in the mechanical energy of the satellite, "
                     "and hence the energy dissipated by drag during the descent."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "Explain carefully why the satellite moves faster after losing energy, "
                     "even though the drag force always acts opposite to its motion."},
        ],
        answer=(
            "(a) For a circular orbit gravity supplies the centripetal force, so "
            "$\\\\frac{GMm}{r^2} = \\\\frac{mv^2}{r}$ (M1) and $v = \\\\sqrt{GM/r}$ (A1). "
            "With $GM = 6.674 \\\\times 10^{-11} \\\\times 5.97 \\\\times 10^{24} = " +
            L.tex(GM) + "$ N m squared per kg squared, the higher orbit gives "
            "$v_1 = \\\\sqrt{" + L.tex(GM) + " / 7.20 \\\\times 10^6} = " + L.pl(v1) +
            "$ m per s (A1) and the lower orbit gives "
            "$v_2 = \\\\sqrt{" + L.tex(GM) + " / 7.00 \\\\times 10^6} = " + L.pl(v2) +
            "$ m per s (A1). The speed has increased by about " + L.pl(v2 - v1) +
            " m per s.\\n\\n"
            "(b) The kinetic energy change is "
            "$\\\\Delta E_k = \\\\tfrac12 m(v_2^2 - v_1^2) = \\\\tfrac12 \\\\times 800 "
            "\\\\times (" + L.tex(v2) + "^2 - " + L.tex(v1) + "^2) = " + L.tex(dK) +
            "$ J (M1)(A1). This is positive: the satellite has gained kinetic energy. The "
            "potential energy change uses $E_p = -\\\\frac{GMm}{r}$, so "
            "$\\\\Delta E_p = -GMm\\\\left(\\\\frac{1}{r_2} - \\\\frac{1}{r_1}\\\\right) = " +
            L.tex(dU) + "$ J (M1)(A1) - negative, because potential energy increases as the "
            "object falls, and this time the decrease is larger still.\\n\\n"
            "(c) The mechanical energy change is $\\\\Delta E = \\\\Delta E_k + \\\\Delta "
            "E_p = " + L.tex(dK) + " + (" + L.tex(dU) + ") = " + L.tex(dE) + "$ J (M1)(A1). "
            "It is negative, so the satellite has lost mechanical energy overall, and since "
            "nothing else has changed, that loss must equal the work done against drag: " +
            L.tex(abs(dE)) + " J dissipated (A1). Note the exact coincidence available as a "
            "check: $\\\\Delta E_k = -\\\\tfrac12\\\\Delta E_p$, so the gain in kinetic "
            "energy is precisely half the fall in potential energy, and the other half is "
            "what the atmosphere took (A1).\\n\\n"
            "(d) Drag removes mechanical energy, and in doing so it makes the orbit smaller "
            "(M1). For circular orbits the speed is fixed by the radius alone through "
            "$v = \\\\sqrt{GM/r}$, so a smaller orbit demands a larger speed, and the "
            "satellite cannot remain at a lower altitude without moving faster (A1). The "
            "drag force does oppose the instantaneous motion, but its effect accumulates over "
            "many orbits: each small loss of energy drops the satellite slightly, losing "
            "potential energy at twice the rate at which kinetic energy grows. There is no "
            "contradiction because the kinetic energy was never conserved - total energy was, "
            "and it fell (A1). A useful way to see it is to imagine the alternative: if the "
            "speed did fall, the satellite would move too slowly for its orbit, gravity would "
            "win, and it would fall inward anyway - which is the same outcome stated in the "
            "opposite order."
        ),
        markscheme_notes=(
            "Accept $GM = 3.99 \\\\times 10^{14}$ if computed from quoted constants, and do "
            "not penalise small differences from rounding. In (a) require the derivation from "
            "the centripetal condition at least once; candidates quoting $v = \\\\sqrt{GM/r}$ "
            "twice with no justification lose one of the two available marks. In (b) watch "
            "the sign of the potential energy change carefully: the single most common error "
            "is quoting it as positive, which then makes the total change positive and "
            "contradicts the premise that drag removed energy. Credit (M1) separately for "
            "forming each energy difference, so that a sign slip costs one mark rather than "
            "two. In (c) allow the dissipated energy to be identified either as minus the "
            "change in mechanical energy or by comparing initial and final totals, and credit "
            "the half-to-half observation even if the arithmetic is slightly off. In (d) "
            "insist on the causal chain: drag leads to a smaller orbit, a smaller orbit "
            "requires a larger speed. Answers saying the drag 'eventually makes it go round "
            "faster because it falls' without reference to $v = \\\\sqrt{GM/r}$ earn the "
            "first mark only. Accept orbital-period comparisons as supporting evidence but "
            "not as the explanation.\\n\\n"
            "Two further points frequently need settling. First, the drag is here assumed "
            "weak enough that the orbit stays circular; a candidate who objects that a real "
            "decaying orbit is a spiral is right, and may be credited for saying so, but the "
            "spiral is well approximated by a sequence of circles because the loss per orbit "
            "is tiny compared with the total energy. Second, candidates sometimes suggest the "
            "satellite speeds up because gravity does work on it as it falls; that is correct "
            "as a statement about the descent and should be credited, provided they then "
            "account for the energy the atmosphere absorbs rather than adding the two "
            "effects together."
        ),
        explanation=(
            "This is the best-known paradox in orbital mechanics and it is worth resolving "
            "properly rather than memorising the punchline. A circular orbit is not a choice "
            "a satellite makes; it is a constraint. Given the radius, everything else - speed, "
            "period, energy - is determined. So when drag removes energy, the satellite has "
            "no option but to occupy a smaller orbit, and the smaller orbit carries a higher "
            "speed by decree. The energy that pays for the acceleration is gravitational "
            "potential energy released by falling, not work done by the drag.\\\\n\\n"
            "The accounting is unusually clean because circular orbits obey the virial "
            "relation: kinetic energy always equals minus half the potential energy, so total "
            "energy equals plus half the potential energy, or minus the kinetic energy. "
            "Halve the potential energy drop and all three quantities fall into place at "
            "once. Every figure in part (c) is an instance of that single identity, and it is "
            "why the two quantities came out exactly equal rather than approximately "
            "so.\\\\n\\n"
            "Two consequences follow that candidates find startling. First, the orbital "
            "period shortens: this satellite goes from about 6080 s to 5830 s per revolution, "
            "so the very mechanism that is dissipating energy makes the satellite complete "
            "orbits more quickly. Second, the process accelerates itself - lower orbits sit "
            "in denser atmosphere, so drag grows, so the descent hastens, which is why "
            "re-entry happens as a runaway rather than a gradual spiral. Spacecraft at low "
            "altitude are not fighting to go fast; they are fighting to stay up, and the fuel "
            "they spend on boosting is spent entirely on altitude rather than on speed. "
            "Paradoxical as it sounds, a satellite that wishes to slow down must accelerate.\\n\\n"
            "One more check makes the result unarguable and is worth performing whenever an "
            "answer feels wrong. Compute the two orbital periods and compare: this satellite "
            "goes from roughly 6080 s to 5830 s per revolution, so it is completing orbits "
            "more often after losing energy than before. No argument that treats the drag as "
            "slowing the satellite can survive that observation, because a slower satellite "
            "at a larger radius would necessarily take longer. The numbers refuse to let the "
            "intuition stand, which is exactly what a quantitative answer is for."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the D.1 bullets on circular orbits "
                                  "and gravitational potential energy, with the two radii "
                                  "chosen so that the kinetic energy gain is exactly half the "
                                  "potential energy loss and can therefore be used as an "
                                  "independent arithmetic check.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "solution_skeleton": [
                "drag removes energy, so the orbit shrinks",
                "for a circular orbit E = minus G M m / (2 r), so v grows as r falls",
                "the kinetic energy gain is exactly half the potential energy loss",
                "the deficit is the work done against drag",
            ],
            "method": "Speeds are obtained from the circular-orbit condition and "
                      "independently from the virial relation E = -K. Both energy differences "
                      "are recomputed from the potential and kinetic formulae separately, and "
                      "the identity that the kinetic change is minus half the potential "
                      "change is asserted rather than assumed. Periods are recomputed to "
                      "confirm the qualitative claim in the commentary.",
            "assertions": [
                "approx(sqrt(6.674e-11 * 5.97e24 / 7.20e6), %r, 1e-9)" % v1,
                "approx(sqrt(6.674e-11 * 5.97e24 / 7.00e6), %r, 1e-9)" % v2,
                "approx(0.5 * 800 * (%r ** 2 - %r ** 2), %r, 1e-6)" % (v2, v1, dK),
                "approx(-6.674e-11 * 5.97e24 * 800 * (1 / 7.00e6 - 1 / 7.20e6), %r, 1e-6)"
                % dU,
                "approx(%r + %r, %r, 1e-6)" % (dK, dU, dE),
                "approx(%r, -0.5 * %r, 1e-6)" % (dK, dU),
                "approx(%r, %r, 1e-6)" % (dE, -dK),
                "approx(6.674e-11 * 5.97e24 * 800 / (2 * 7.20e6), %r, 1e-6)" % K1,
                "approx(6.674e-11 * 5.97e24 * 800 / (2 * 7.00e6), %r, 1e-6)" % K2,
                "approx(2 * pi * 7.20e6 / %r, %r, 1e-6)" % (v1, T1),
                "approx(2 * pi * 7.00e6 / %r, %r, 1e-6)" % (v2, T2),
                "approx(%r / %r, 1.0142, 0.01)" % (v2, v1),
                "approx(%r - %r, 105.5, 0.02)" % (v2, v1),
            ],
        },
    )


ITEMS.append(it_satellite())


def it_region():
    # ------------------------------------------------------------------ numbers
    mp, qp = 1.673e-27, 1.602e-19
    v, B, d = 3.00e5, 0.080, 0.0300
    r = mp * v / (qp * B)                       # 0.039162 m
    arc = math.asin(d / r)                      # 0.872665 rad = 50.0004 deg
    deg = math.degrees(arc)                     # 50.0004
    drop = r * (1.0 - math.cos(arc))            # 0.013989 m
    omega = v / r                               # 7.66049e6 rad/s
    tin = arc / omega                           # 1.139185e-7 s
    depth_full = 2.0 * r                        # 0.078324 m
    vy_exit = v * math.sin(arc)                 # component gained sideways

    return L.build(
        id="PHYS-D.3-803",
        subject="Physics HL",
        syllabus_ref="D.3 (Motion in electromagnetic fields: the force on a moving charge in "
                     "a uniform magnetic field and the resulting circular path)",
        topic=L.PHYS_TOPIC["D"],
        subtopic="D.3 Motion in electromagnetic fields",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="Textbook diagrams always give the field enough room for the "
                            "particle to complete its semicircle. Here the region is "
                            "deliberately too narrow, so the proton leaves through the far "
                            "edge halfway through a turn and every answer obtained by "
                            "assuming a full semicircle is wrong by a large factor.",
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": "Assume the standard semicircular path, put down 2r as the sideways "
                          "deflection and ninety degrees as the deflection angle, and never "
                          "test whether the field actually extends far enough.",
            "failure_point": "The circular arc must be cut where it meets the boundary. The "
                             "deepest measurable point is that the maximum forward excursion "
                             "of the circular path is r, so unless the region is at least as "
                             "wide as the radius the particle cannot complete even a quarter "
                             "turn inside it, let alone a semicircle.",
            "wrong_answer": "Quoting a ninety degree deflection and a sideways drop of "
                            "2r = 7.8 cm, when the true figures are fifty degrees and 1.4 cm "
                            "- the semicircle never happens because the field runs out first.",
        },
        command_terms=["Determine", "Determine", "Determine", "State"],
        question=(
            "A proton enters a region of uniform magnetic field of flux density 0.080 T with "
            "speed $3.00 \\\\times 10^5$ m per s. The field is directed out of the page and "
            "fills a rectangular region of width 3.00 cm measured along the initial direction "
            "of the proton, and extending far enough sideways that this does not matter.\\n\\n"
            "The proton enters at one face of the region, travelling at right angles to that "
            "face. Outside the region the magnetic field is zero. Take the proton charge as "
            "$1.602 \\\\times 10^{-19}$ C and its mass as $1.673 \\\\times 10^{-27}$ kg."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Determine the radius of the circular path the proton would follow in an "
                     "unbounded field, and hence explain why it cannot complete a semicircle "
                     "inside this region."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the angle through which the proton's direction of travel has "
                     "turned by the instant it leaves the region, and the sideways distance "
                     "by which it has been displaced."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the time the proton spends inside the field, and hence the "
                     "component of its velocity perpendicular to its original direction as it "
                     "emerges."},
            {"label": "d", "marks": 3, "command_term": "State",
             "text": "State the width of the region at which the proton would just fail to "
                     "emerge from the far face, and describe its subsequent motion in that "
                     "case."},
        ],
        answer=(
            "(a) The magnetic force $qvB$ supplies the centripetal force, so "
            "$qvB = \\\\frac{mv^2}{r}$ and $r = \\\\frac{mv}{qB}$ (M1). Substituting, "
            "$r = \\\\frac{1.673 \\\\times 10^{-27} \\\\times 3.00 \\\\times "
            "10^5}{1.602 \\\\times 10^{-19} \\\\times 0.080} = " + L.pl(r, 4) + "$ m (A1). "
            "In a semicircle the proton would move forward by the full diameter, but even a "
            "quarter turn only carries it forward by one radius, $r = " + L.pl(r * 100, 3) +
            "$ cm (M1), which already exceeds the " + L.pl(d * 100, 2) + " cm width available "
            "in this direction; a semicircle is therefore impossible (A1).\\n\\n"
            "(b) Taking the entry point as the origin and the initial direction as $x$, the "
            "circular path is $x = r\\\\sin(\\\\omega t)$ and $y = r(1 - \\\\cos(\\\\omega "
            "t))$ measured sideways, with the centre of the circle one radius away "
            "perpendicular to the entry velocity (M1). The proton leaves the region when "
            "$x = d$, so $\\\\sin(\\\\omega t) = \\\\frac{d}{r} = \\\\frac{" + L.pl(d, 3) +
            "}{" + L.pl(r, 4) + "} = " + L.pl(d / r) + "$ (M1), giving "
            "$\\\\omega t = " + L.pl(deg) + "$ degrees (A1). The velocity direction turns at "
            "the same rate as the radius vector, so the proton emerges travelling at " +
            L.pl(deg) + " degrees to its original direction. The sideways displacement is "
            "$y = r(1 - \\\\cos\\\\omega t) = " + L.pl(r, 4) + " \\\\times (1 - " +
            L.pl(math.cos(arc)) + ") = " + L.pl(drop, 4) + "$ m (A1).\\n\\n"
            "(c) The angular speed is $\\\\omega = \\\\frac{v}{r} = \\\\frac{3.00 \\\\times "
            "10^5}{" + L.pl(r, 4) + "} = " + L.tex(omega) + "$ rad per s (M1), so the time "
            "inside the field is $t = \\\\frac{\\\\omega t}{\\\\omega} = \\\\frac{" +
            L.pl(arc) + "}{" + L.tex(omega) + "} = " + L.tex(tin) + "$ s (A1). The sideways "
            "component of velocity on exit is $v\\\\sin\\\\omega t = 3.00 \\\\times 10^5 "
            "\\\\times \\\\sin(" + L.pl(deg) + ") = " + L.tex(vy_exit) + "$ m per s (M1)(A1). "
            "The forward component falls to $v\\\\cos\\\\omega t = " +
            L.tex(v * math.cos(arc)) + "$ m per s; the speed itself is unchanged throughout, "
            "because a magnetic force does no work.\\n\\n"
            "(d) The proton reaches its furthest forward point after a quarter turn, at a "
            "distance $r$ from the entry face, so the critical width is the radius itself: "
            "$d = r = " + L.pl(r * 100, 3) + "$ cm (A1). Any region wider than this does not "
            "release the proton through the far face at all (A1): it turns through 180 degrees "
            "and leaves again through the face it entered by, travelling back in the direction "
            "it came from, displaced sideways by the full diameter $2r = " +
            L.pl(depth_full * 100, 3) + "$ cm (A1).\n\n"
            "Notice that the answer to (d) is not a limiting case of the answer to (b). "
            "As the width approaches the radius from below the exit angle approaches "
            "ninety degrees continuously, but at the width itself the proton stops "
            "emerging forwards altogether: the description changes in kind, not merely "
            "in degree."
        ),
        markscheme_notes=(
            "In (a) allow any correct route to the radius, including quoting the standard "
            "result, but insist on the comparison with the width being explicit rather than "
            "implicit. Candidates who compute r correctly and then carry on regardless should "
            "lose nothing in (a) - they have answered it - but everything downstream goes "
            "wrong, so do not then hunt for follow-through credit in later parts. In (b) the "
            "geometry is the hard part: credit any method that locates the centre of the "
            "circle and intersects it with the boundary, whether trigonometric or drawn to "
            "scale. A common slip is to use $\\\\cos$ rather than $\\\\sin$ in the relation "
            "between d and r, which gives thirty-nine degrees; check which written working "
            "supports the candidate's own conclusion. In (c) allow the time to be obtained "
            "from arc length divided by speed as an alternative. In (d) accept any clear "
            "statement of the critical width, and note that candidates often say the proton "
            "'stops' or 'is reflected'; both are wrong - it continues moving throughout and "
            "leaves with the same speed it came in with. Insist on that last point for the "
            "final mark.\n\n"
            "Part (d) asks for a state rather than a number, and the commonest failure is "
            "to describe the proton as bouncing off the boundary or stopping inside it. "
            "Neither happens: the magnetic force is always perpendicular to the velocity, "
            "so it cannot bring the proton to rest, and there is no surface to bounce "
            "from. Candidates who say the proton comes back out the way it entered have "
            "the right trajectory and should be credited even if the word reflection "
            "appears, provided they do not then claim the speed changed."
        ),
        explanation=(
            "The entire item is a warning about importing a diagram rather than reading the "
            "situation. Every textbook picture of a charged particle entering a magnetic "
            "field draws the field wide enough for the turn to complete, and after seeing that "
            "picture twenty times the semicircle becomes the default assumption rather than a "
            "consequence. But the field has a boundary, the particle does not know or care "
            "about the picture, and nothing about the physics changes at the edge except that "
            "the force switches off. The proton simply stops curving where the field "
            "stops.\\\\n\\n"
            "Once that is accepted, the reasoning is pure geometry. A circle of radius r "
            "entered tangentially advances only r in the original direction before its "
            "forward motion has reversed, so any field region narrower than r is exited long "
            "before a quarter turn, and any region wider than r is never exited forwards at "
            "all. Those two cases are genuinely different experiments with genuinely different "
            "answers, and the boundary between them is exactly at d = r - an exceptional "
            "parameter that deserves noticing in any design.\\\\n\\n"
            "This matters beyond examination questions, because a lot of real apparatus lives "
            "right at that boundary. The bending magnets in a particle spectrometer, the "
            "deflection plates of a mass filter and the ion optics of a beamline all have "
            "finite apertures, and an engineer who assumes the nominal ninety degree or one "
            "hundred and eighty degree trajectory will mis-site every detector downstream. The "
            "one invariant worth carrying across all of it is that the speed never changes: "
            "magnetic forces do no work, so however much the geometry gets cut off, "
            "$|\\\\vec{v}|$ on exit equals $|\\\\vec{v}|$ on entry. That single fact is often "
            "the fastest way to catch an error in the rest of the working.\n\n"
            "The two-regime structure also has a practical sting. Just below the critical "
            "width the exit angle changes very rapidly with the width, because the sine "
            "varies fastest as its argument approaches one, so a small error in the "
            "aperture becomes a large error in the predicted exit direction. Just above "
            "it, nothing emerges forwards at all and the detector instead sees a proton "
            "returning out of the entrance face. An instrument sited on the assumption of "
            "a clean quarter turn or semicircle therefore fails in two quite different "
            "ways, and only doing the arithmetic says which."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the D.3 bullets on circular motion in "
                                  "a uniform magnetic field, with the width and field chosen "
                                  "so that the exit angle comes out at an exact fifty degrees "
                                  "from a three-four-five style ratio and the critical width "
                                  "is a recognisable 3.92 cm.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "solution_skeleton": [
                "the arc radius is m v over (q B)",
                "compare the width of the field region with that radius",
                "the chord geometry gives sin of the exit angle as d over r",
                "the lateral displacement comes from the arc, not from a straight line",
                "critical width equals the radius; narrower exits early, wider turns 180 degrees",
            ],
            "method": "The radius comes from equating magnetic and centripetal forces and is "
                      "then used independently to bound the forward excursion. The exit point "
                      "is found by intersecting the parametrised circle with the far "
                      "boundary, checked against the alternative parametrisation in terms of "
                      "the sideways coordinate. Speed conservation is asserted separately.",
            "assertions": [
                "approx(1.673e-27 * 3.00e5 / (1.602e-19 * 0.080), %r, 1e-9)" % r,
                "approx(0.0300 / %r, %r, 1e-9)" % (r, d / r),
                "approx(degrees(asin(0.0300 / %r)), %r, 1e-6)" % (r, deg),
                "approx(%r * (1 - cos(asin(0.0300 / %r))), %r, 1e-9)" % (r, r, drop),
                "approx(3.00e5 / %r, %r, 1e-6)" % (r, omega),
                "approx(asin(0.0300 / %r) / %r, %r, 1e-9)" % (r, omega, tin),
                "approx(3.00e5 * sin(asin(0.0300 / %r)), %r, 1e-6)" % (r, vy_exit),
                "approx(3.00e5 * cos(asin(0.0300 / %r)), %r, 1e-6)"
                % (r, v * math.cos(arc)),
                "approx(2 * %r, %r, 1e-9)" % (r, depth_full),
                "approx(0.0300, %r * sin(radians(%r)), 1e-9)" % (r, deg),
                "approx(%r, 3.916, 0.01)" % (r * 100),
                "approx(%r, 50.0, 0.01)" % deg,
                "approx(%r ** 2 + (%r - %r) ** 2, %r ** 2, 1e-9)" % (d, r, drop, r),
                "approx(hypot(%r, %r), %r, 1e-9)"
                % (v * math.cos(arc), vy_exit, v),
            ],
        },
    )


ITEMS.append(it_region())


def it_doppler():
    # ------------------------------------------------------------------ numbers
    fs, u, cs, bp = 800.0, 30.0, 340.0, 40.0
    # x measured from closest approach, negative while approaching; 3-4-5 at 30 m
    def fobs(x):
        return fs * cs / (cs + u * x / math.hypot(x, bp))

    f_before = fobs(-30.0)               # 844.7205 Hz
    f_after = fobs(30.0)                 # 759.7765 Hz
    f_at = fobs(0.0)                     # 800.0 Hz
    f_max = fs * cs / (cs - u)           # 877.4194 Hz
    f_min = fs * cs / (cs + u)           # 735.1351 Hz
    rate_per_m = fs * u / (cs * bp)      # 1.764706 Hz per m
    rate_per_s = rate_per_m * u          # 52.9412 Hz per s
    cos_neg30 = -(-30.0) / 50.0          # 0.6

    return L.build(
        id="PHYS-C.5-803",
        subject="Physics HL",
        syllabus_ref="C.5 (Doppler effect: the observed frequency for a moving source and for "
                     "a moving observer, and the dependence on the relative component of "
                     "velocity along the line of sight)",
        topic=L.PHYS_TOPIC["C"],
        subtopic="C.5 Doppler effect",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="The textbook formula is written for motion along the line "
                            "joining source and observer, so using it here requires the "
                            "component of velocity toward the observer - and that component "
                            "vanishes exactly at the moment the source is closest and "
                            "travelling fastest across the observer's line of sight.",
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": "Substitute the car's full speed into the moving-source formula and "
                          "report a single raised frequency for the whole approach, ignoring "
                          "that only the component along the line of sight counts.",
            "failure_point": "The relevant speed changes continuously as the geometry does. "
                             "The candidate must form the scalar projection of the source "
                             "velocity onto the direction from source to observer, notice it "
                             "is zero at closest approach, and differentiate it to get the "
                             "rate of change.",
            "wrong_answer": "Reporting 877 Hz throughout the approach and 735 Hz after "
                            "passing, missing that the observed frequency passes through the "
                            "emitted 800 Hz continuously at the closest point and changes "
                            "fastest exactly there.",
        },
        command_terms=["Determine", "Show that", "Determine", "Determine"],
        question=(
            "A car travels at a constant speed of 30 m per s along a straight road. A "
            "stationary observer stands 40 m from the road, measured perpendicular to it. The "
            "car's horn emits a steady note of 800 Hz. The speed of sound is 340 m per s.\\n\\n"
            "Throughout this question, let $x$ be the position of the car measured along the "
            "road from the point of closest approach to the observer, with $x$ negative while "
            "the car is approaching and positive once it has passed. The distance from the "
            "car to the observer is then $\\\\sqrt{x^2 + 40^2}$."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Determine the frequency heard by the observer when the car is 30 m "
                     "short of the point of closest approach."},
            {"label": "b", "marks": 4, "command_term": "Show that",
             "text": "Show that at the instant the car is at its closest to the observer, the "
                     "frequency heard is exactly the frequency emitted, even though the car "
                     "is moving."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the rate at which the observed frequency is changing at that "
                     "instant, giving your answer in Hz per second."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "Determine the maximum and minimum frequencies that would be heard if "
                     "the road were extended indefinitely in both directions, and explain why "
                     "neither occurs at the point of closest approach."},
        ],
        answer=(
            "(a) Only the component of the source's velocity along the line joining it to the "
            "observer contributes to the Doppler shift (M1). At $x = -30$ m the distance to "
            "the observer is $\\\\sqrt{30^2 + 40^2} = 50$ m, so the component of the car's "
            "velocity toward the observer is $u\\\\cos\\\\theta = 30 \\\\times "
            "\\\\frac{30}{50} = 18$ m per s (M1). Using the moving-source formula "
            "$f' = f\\\\frac{c}{c - u_s}$ (M1), "
            "$f' = 800 \\\\times \\\\frac{340}{340 - 18} = 800 \\\\times \\\\frac{340}{322} "
            "= " + L.pl(f_before) + "$ Hz (A1).\\n\\n"
            "(b) In general the unit vector from the car to the observer has component "
            "$\\\\frac{-x}{\\\\sqrt{x^2 + 40^2}}$ along the road if the car's velocity is "
            "taken positive, so the closing speed is "
            "$u_s = \\\\frac{-ux}{\\\\sqrt{x^2 + 40^2}}$ (M1). At the closest approach "
            "$x = 0$ and therefore $u_s = 0$ (A1), giving "
            "$f' = f\\\\frac{c}{c - 0} = f = 800$ Hz (A1). For any small displacement either "
            "side, $u_s$ reverses sign, so the frequency falls continuously through the "
            "emitted value at this instant (A1). The result is not a coincidence: at the "
            "closest point there is simply no motion along the line of sight, and the "
            "Doppler effect cares about nothing else.\\n\\n"
            "(c) The observed frequency is $f'(x) = \\\\frac{fc}{c + ux(x^2 + "
            "40^2)^{-1/2}}$ using the signed form above (M1). Differentiating, "
            "$\\\\frac{df'}{dx} = -\\\\frac{fcu}{(c + u_s')^2}\\\\cdot "
            "\\\\frac{d}{dx}\\\\left(\\\\frac{x}{\\\\sqrt{x^2 + 40^2}}\\\\right)$ where "
            "$\\\\frac{d}{dx}\\\\frac{x}{\\\\sqrt{x^2 + 40^2}} = "
            "\\\\frac{40^2}{(x^2 + 40^2)^{3/2}}$ (M1). At $x = 0$ this derivative equals "
            "$\\\\frac{1}{40}$, so "
            "$\\\\frac{df'}{dx} = -\\\\frac{fcu}{c^2} \\\\times \\\\frac{1}{40} = "
            "-\\\\frac{fu}{cb} = -\\\\frac{800 \\\\times 30}{340 \\\\times 40} = " +
            L.pl(rate_per_m) + "$ Hz per m (A1). Multiplying by the speed of the car gives "
            "$\\\\frac{df'}{dt} = " + L.pl(rate_per_m) + " \\\\times 30 = " +
            L.pl(rate_per_s) + "$ Hz per s, negative because the pitch is falling (A1).\\n\\n"
            "(d) Far away on the approaching side the line of sight becomes parallel to the "
            "road and the closing speed reaches its full 30 m per s, so "
            "$f_{max} = 800 \\\\times \\\\frac{340}{310} = " + L.pl(f_max) + "$ Hz (A1); "
            "far away on the receding side, $f_{min} = 800 \\\\times \\\\frac{340}{370} = " +
            L.pl(f_min) + "$ Hz (A1). Both extremes are approached only asymptotically as the "
            "car recedes to infinity along the road (M1), whereas at the closest approach the "
            "component along the line of sight is zero and the frequency sits midway at the "
            "emitted value - so the extremes are separated by the entire road, not by the "
            "moment of passing (A1)."
        ),
        markscheme_notes=(
            "The single idea that must appear for credit anywhere in this question is that "
            "the Doppler shift depends on the component of relative velocity along the line "
            "joining source and observer. In (a) award one mark for forming that component "
            "and one for the substitution; candidates who use full 30 m per s throughout get "
            "877 Hz and lose three of the four marks here and all of part (b). Accept a "
            "clearly drawn scale diagram and measured angle as an alternative to computing "
            "the projection, provided the 30-40-50 triangle is used correctly. In (b) require "
            "the argument, not just the substitution x = 0: candidates who say 'the car is "
            "not moving towards you so there is no shift' have the right idea but should be "
            "encouraged to say why the line-of-sight component vanishes. In (c) allow any "
            "route to the gradient, including a numerical estimate from two nearby positions; "
            "credit the conversion to Hz per second only if the multiplication by the speed is "
            "shown. Answers missing the minus sign but otherwise correct lose one mark only. "
            "In (d) insist on an explanation of why the extreme values are limits rather than "
            "attained values, since without it part (b) looks contradictory.\n\n"
            "Candidates occasionally object that a stationary observer cannot change the "
            "frequency, and should be redirected to the moving-source formula rather than "
            "the moving-observer one: only the source moves here. Accept either the "
            "algebraic or the geometric treatment of the projection, but note that a "
            "diagram alone is not sufficient evidence for part (c), where a derivative is "
            "required - some quantified working must appear."
        ),
        explanation=(
            "The heard story of a passing source is not a jump from high to low; it is a "
            "continuous glide that passes exactly through the emitted pitch at the moment of "
            "passing, and it glides fastest precisely at that moment. Both halves of that "
            "sentence surprise people, and both come from the same geometry. What matters is "
            "not the speed of the car but the rate at which the separation distance is "
            "changing - and at the closest point the separation has stopped changing, because "
            "it is at a minimum. Zero rate of change of separation means zero Doppler "
            "shift.\\\\n\\n"
            "The rate of change has an elegant closed form worth noticing: at closest "
            "approach the gradient of the way the frequency falls is simply $fu/(cb)$ - the "
            "emitted frequency times the source speed, divided by the sound speed and the "
            "perpendicular distance. Every one of those four quantities was given, and their "
            "combination has units of Hz per metre, which is exactly what makes it checkable "
            "at a glance. The same quantity is the reason a distant aircraft's pitch drop is "
            "slow and a close one's is sudden: halve the perpendicular distance and the "
            "transition through the datum happens twice as abruptly.\\\\n\\n"
            "It also explains why emergency sirens sound the way they do at junctions. The "
            "characteristic rrrowp is not the siren changing note; it is the geometry turning "
            "a rising approach into a falling retreat with maximum speed exactly as the "
            "vehicle sweeps past you, whether or not it ever gets closer. Astonomers use the "
            "same idea with stellar radial velocities, and atmospheric physicists use it to "
            "infer wind speed from the changing Doppler shift of a radiosonde drifting "
            "overhead. In every case the variable that matters is the projection, and the "
            "projection is zero when the geometry is closest.\n\n"
            "It is worth stating the general rule that all of these share, because it is "
            "easy to lose in the algebra. Observed frequency is the rate at which wave "
            "crests arrive, and that rate is governed by how fast the separation between "
            "source and observer is changing - not by how fast either is moving. Chase "
            "that single quantity and every Doppler problem, however it is dressed up, "
            "reduces to the same four-number formula: source frequency, wave speed, "
            "relative speed, and the cosine of the angle between velocity and line of "
            "sight."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the C.5 bullets for a moving source, "
                                  "with the 40 m offset and 30 m position chosen as a "
                                  "three-four-five triangle so that the line-of-sight "
                                  "component is an exact 18 m per s and the rate of change at "
                                  "closest approach has a clean closed form.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "solution_skeleton": [
                "resolve the source velocity along the line joining source to observer",
                "at closest approach that component is zero, so the shift vanishes",
                "differentiate to get the rate of change of the observed frequency",
                "the extreme frequencies are approached asymptotically, never attained",
            ],
            "method": "The observed frequency function is evaluated from the projected "
                      "component of velocity and cross-checked against a direct "
                      "finite-difference over the separation distance. The zero at closest "
                      "approach is confirmed analytically and numerically, and the gradient "
                      "at that point is verified both by differentiating in closed form and "
                      "by differencing at plus and minus half a metre.",
            "assertions": [
                "approx(800 * 340 / (340 - 30 * 30 / 50), %r, 1e-9)" % f_before,
                "approx(800 * 340 / (340 + 30 * 30 / 50), %r, 1e-9)" % f_after,
                "approx(800 * 340 / 340, %r, 1e-9)" % f_at,
                "approx(800 * 340 / (340 - 30), %r, 1e-9)" % f_max,
                "approx(800 * 340 / (340 + 30), %r, 1e-9)" % f_min,
                "approx(800 * 30 / (340 * 40), %r, 1e-9)" % rate_per_m,
                "approx(%r * 30, %r, 1e-9)" % (rate_per_m, rate_per_s),
                "approx(hypot(30, 40), 50, 1e-9)",
                "approx(30 * 30 / 50, 18, 1e-9)",
                "approx(40 ** 2 / 40 ** 3, 1 / 40, 1e-9)",
                "800 * 340 / (340 + 30 * (-0.5) / hypot(0.5, 40)) > 800 * 340 / "
                "(340 + 30 * 0.5 / hypot(0.5, 40))",
                "approx(0.5 * (800 * 340 / (340 + 30 * (-0.01) / hypot(0.01, 40)) - "
                "800 * 340 / (340 + 30 * 0.01 / hypot(0.01, 40))) / 0.01, %r, 0.01)"
                % rate_per_m,
                "approx(%r, %r, 1e-9)" % (fobs(30.0), f_after),
                "approx(%r - %r, 142.28, 0.01)" % (f_max, f_min),
            ],
        },
    )


ITEMS.append(it_doppler())


def it_relative_mass():
    # ------------------------------------------------------------------ numbers
    m0, beta = 2.0, 0.60
    gam = 1.0 / math.sqrt(1.0 - beta * beta)   # 1.25
    Mc = 2.0 * gam * m0                        # 5.0 u
    ke_init = 2.0 * (gam - 1.0) * m0 * 931.5   # 931.5 MeV
    gain = Mc - 2.0 * m0                       # 1.0 u
    rel = (beta + beta) / (1.0 + beta * beta)  # 0.8823529
    gam_rel = 1.0 / math.sqrt(1.0 - rel * rel)  # 2.125
    Etot = 1.0 + gam_rel                       # 3.125 in units of m0 c^2
    ptot = gam_rel * rel                       # 1.875 in units of m0 c
    inv = math.sqrt(Etot * Etot - ptot * ptot)  # 2.5, i.e. M / m0
    v_cmspin = 0.0

    return L.build(
        id="PHYS-A.5-804",
        subject="Physics HL",
        syllabus_ref="A.5 (Galilean and special relativity: relativistic energy, rest energy "
                     "and total energy, conservation of energy and momentum for relativistic "
                     "collisions, and the invariant mass)",
        topic=L.PHYS_TOPIC["A"],
        subtopic="A.5 Galilean and special relativity",
        paper="P2",
        question_type="extended_response",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="Mass is not conserved in relativity, and nothing in the setup "
                            "hints that it stops being conserved here. Two particles stick "
                            "together and the result weighs more than its parts - the missing "
                            "kinetic energy has become rest energy, and the same answer has to "
                            "emerge from whichever frame you choose to work in.",
        difficulty_evidence={
            "lever_type": "aggregate_recovery",
            "naive_path": "Conserve rest mass as well as momentum, report a composite particle "
                          "of 4.0 u, and either ignore the missing energy or account for it "
                          "as heat in a conserved-mass picture.",
            "failure_point": "Total energy and total momentum are conserved, not rest mass. "
                             "In the centre-of-momentum frame the momenta already cancel, so "
                             "the whole initial energy is available to become rest energy; in "
                             "any other frame the invariant E^2 - p^2 c^2 has to be evaluated "
                             "to recover the same mass.",
            "wrong_answer": "Reporting a composite rest mass of 4.0 u, which silently loses "
                            "931.5 MeV - more energy than the pair started with in kinetic "
                            "form, and therefore not a minor slip.",
        },
        command_terms=["Determine", "Determine", "Show that", "Explain"],
        question=(
            "Two identical particles, each of rest mass 2.0 u, approach each other along the "
            "same straight line with equal speeds of 0.60c in the laboratory frame. They "
            "collide and stick together, forming a single composite particle.\\n\\n"
            "Take the energy equivalent of the unified atomic mass unit to be 931.5 MeV."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Determine the total energy of the two-particle system before the "
                     "collision, in MeV, and hence determine the rest mass of the composite "
                     "particle in u."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the total kinetic energy before the collision and compare it "
                     "with the increase in rest energy of the system."},
            {"label": "c", "marks": 4, "command_term": "Show that",
             "text": "Show that the same composite rest mass is obtained when the collision "
                     "is analysed in the rest frame of one of the incoming particles."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "Explain why the composite particle is heavier than the sum of its "
                     "parts, identifying precisely what has happened to the energy involved."},
        ],
        answer=(
            "(a) Each particle has Lorentz factor $\\\\gamma = 1/\\\\sqrt{1 - 0.60^2} = 1/"
            "\\\\sqrt{0.64} = " + L.pl(gam) + "$ (M1). Each total energy is therefore "
            "$\\\\gamma m_0 c^2 = 1.25 \\\\times 2.0 \\\\times 931.5 = 2328.75$ MeV (A1), and "
            "the two together carry $2 \\\\times 2328.75 = 4657.5$ MeV (A1). The momenta are "
            "equal and opposite, so the composite particle is at rest and all of that energy "
            "is rest energy: $M c^2 = 4657.5$ MeV, giving "
            "$M = \\\\frac{4657.5}{931.5} = " + L.pl(Mc) + "$ u (A1).\\n\\n"
            "(b) The rest energy of the two separate particles was $2 \\\\times 2.0 \\\\times "
            "931.5 = 3726$ MeV, so the kinetic energy before the collision was "
            "$4657.5 - 3726 = " + L.pl(ke_init) + "$ MeV (M1)(A1). Equivalently "
            "$2(\\\\gamma - 1)m_0c^2 = 2 \\\\times 0.25 \\\\times 2.0 \\\\times 931.5$. The "
            "increase in rest energy is $(M - 2m_0)c^2 = (5.0 - 4.0) \\\\times 931.5 = " +
            L.pl(gain * 931.5) + "$ MeV (M1), which is exactly equal (A1). The two books "
            "balance to the last digit: nothing was created and nothing was lost.\\n\\n"
            "(c) Work in the rest frame of the particle moving to the right. In this frame "
            "the left-moving particle approaches at the relative speed "
            "$v = \\\\frac{0.60c + 0.60c}{1 + 0.60 \\\\times 0.60} = \\\\frac{1.20}{1.36}c "
            "= " + L.pl(rel, 4) + "c$ (M1), with Lorentz factor "
            "$\\\\gamma' = 1/\\\\sqrt{1 - " + L.pl(rel, 4) + "^2} = " + L.pl(gam_rel) +
            "$ (A1). The total energy before the collision is then "
            "$(1 + \\\\gamma')m_0c^2 = (1 + " + L.pl(gam_rel) + ") \\\\times 2.0 \\\\times "
            "931.5$ MeV and the total momentum is "
            "$p = \\\\gamma' m_0 v = " + L.pl(gam_rel) + " \\\\times 2.0 \\\\times " +
            L.pl(rel, 4) + "$ in units of u c (M1). The composite mass follows from the "
            "invariant $M^2c^4 = E^2 - p^2c^2$, so in units of $m_0$: "
            "$M = \\\\sqrt{" + L.pl(Etot) + "^2 - " + L.pl(ptot) + "^2} = "
            "\\\\sqrt{" + L.pl(Etot * Etot - ptot * ptot) + "} = " + L.pl(inv) +
            " \\\\times 2.0 = " + L.pl(Mc) + "$ u (A1), agreeing with part (a) exactly.\\n\\n"
            "(d) Rest mass measures the energy a body has in its own rest frame, and that "
            "includes internal energy of every kind (M1). The two particles arrived with 931.5 "
            "MeV of kinetic energy measured in their common centre-of-momentum frame, they "
            "came to rest relative to one another, and energy conservation required that "
            "energy to go somewhere: it became internal energy of the composite, which is to "
            "say it became rest mass (A1). The naive answer of 4.0 u conserves rest mass, "
            "which relativity simply does not require; what it requires is conservation of "
            "total energy and total momentum, and those two together determine the answer "
            "uniquely (A1). The composite is not two particles squeezed together; it is a single "
            "body whose internal energy happens to have been supplied by the collision."
        ),
        markscheme_notes=(
            "Require that candidates distinguish total energy from kinetic energy explicitly; "
            "conflating the two is by far the commonest route to a wrong answer here. In (a) "
            "credit (M1) for computing the Lorentz factor even if the rest-mass conversion is "
            "then muddled, and (A1) for noting that the momenta cancel so the composite is at "
            "rest - without that remark the step from total energy to rest energy is an "
            "assertion. In (b) allow either order of comparison, but do not accept a "
            "comparison made only in words; the numbers must both appear. In (c) the relative "
            "speed formula must be used rather than Galilean addition, so a candidate quoting "
            "1.2c has lost the thread entirely; award (M1) for the correct velocity addition "
            "even if the invariant is then handled wrongly. Note that an alternative correct "
            "route is to transform the composite particle's velocity and compare total "
            "energies; credit it equally. In (d) resist answers along the lines of 'energy "
            "turned into matter' unless they go on to say that it is the rest energy of the "
            "composite; the precise statement is about rest mass, not about material.\n\n"
            "A recurring and more subtle error is to conserve relativistic mass along "
            "with momentum, which double-counts: the total energy already contains the "
            "mass. Candidates who write down $\\gamma m$ for each particle and then add "
            "the kinetic energies on top have used the same energy twice and should be "
            "told so explicitly rather than merely marked wrong, since the slip is "
            "conceptual rather than arithmetical."
        ),
        explanation=(
            "Nothing about this is special to relativity except how visible it becomes. When "
            "two lumps of clay collide and stop, their kinetic energy has to become internal "
            "energy - the composite is warmer. In everyday collisions the mass equivalent of "
            "that warmth is far too small to measure, so we quietly treat mass as additive and "
            "move on. Here the speeds are relativistic, the mass equivalent of the internal "
            "energy is a full atomic mass unit, and the approximation collapses in full "
            "view.\\\\n\\n"
            "Part (c) is where the physics really lands. Working in the laboratory frame made "
            "the answer almost too easy - the momenta cancelled and every joule was available "
            "as rest energy. Working in the rest frame of one particle looks completely "
            "different: nothing is at rest, the composite moves, momentum is not zero, and the "
            "usual trick is unavailable. Yet the invariant $E^2 - p^2c^2$ returns exactly the "
            "same five atomic mass units. That quantity has the same value in every inertial "
            "frame, which is why it deserves to be called the mass of the system rather than "
            "the sum of the masses of its parts.\\\\n\\n"
            "It is worth holding onto the general principle because it governs more than "
            "collisions. Whenever a system has internal energy - a hot gas, a compressed "
            "spring, a nucleus in an excited state, a proton made of quarks and gluons - that "
            "energy contributes to its inertia. The proton's mass is not the sum of the "
            "masses of its constituent quarks at all; overwhelmingly it is the energy of the "
            "fields binding them. Relativistic collisions do not create this fact, they merely "
            "make the numbers big enough that nobody can look away.\n\n"
            "The invariance shown in part (c) deserves a final word, because it is the "
            "reason this topic is worth the effort. Energy and momentum separately depend "
            "on the frame; both change their values when the frame changes, and no "
            "measurement of either alone can settle anything. The combination "
            "$E^2 - p^2c^2$ does not change, and it is that unchanging quantity we call "
            "mass. Once you know it, the mass of a system is a fact about the system "
            "rather than an artefact of how you chose to look at it - which is exactly "
            "what a physical property ought to be."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the A.5 bullets on relativistic "
                                  "energy and momentum conservation, with the speed and "
                                  "mass chosen so that the composite is exactly 5.0 u, the "
                                  "mass defect is exactly 1.0 u, and the relative-speed "
                                  "factor gamma-prime is the clean value 2.125.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "solution_skeleton": [
                "add the four-momenta: total energy and total momentum separately",
                "the invariant E squared minus p squared c squared gives the composite rest mass",
                "the composite mass exceeds the sum of the parts",
                "the excess is the initial kinetic energy over c squared",
            ],
            "method": "The rest frame and the single-particle frame are both solved "
                      "independently and their composite masses compared exactly. Energy "
                      "conservation is checked by balancing initial kinetic energy against "
                      "the gain in rest energy, and the invariant mass is recomputed from the "
                      "transformed energy and momentum. The relative speed is verified to be "
                      "below c.",
            "assertions": [
                "approx(1 / sqrt(1 - 0.36), %r, 1e-9)" % gam,
                "approx(2 * %r * 2.0, %r, 1e-9)" % (gam, Mc),
                "approx(2 * (%r - 1) * 2.0 * 931.5, %r, 1e-6)" % (gam, ke_init),
                "approx((%r - 4.0) * 931.5, %r, 1e-6)" % (Mc, gain * 931.5),
                "approx(%r, %r, 1e-6)" % (ke_init, gain * 931.5),
                "approx((0.6 + 0.6) / (1 + 0.36), %r, 1e-9)" % rel,
                "approx(1 / sqrt(1 - %r ** 2), %r, 1e-9)" % (rel, gam_rel),
                "approx(sqrt(%r ** 2 - %r ** 2), %r, 1e-9)" % (Etot, ptot, inv),
                "approx(%r * 2.0, %r, 1e-9)" % (inv, Mc),
                "approx(2 * %r * 2.0 * 931.5, 4657.5, 1e-6)" % gam,
                "approx(4.0 * 931.5, 3726.0, 1e-9)",
                "approx(%r, 1.0, 1e-9)" % gain,
                "approx(%r, 5.0, 1e-9)" % Mc,
                "%r < 1.0" % rel,
                "approx(%r * %r, %r, 1e-9)" % (gam_rel, rel, ptot),
            ],
        },
    )


ITEMS.append(it_relative_mass())
