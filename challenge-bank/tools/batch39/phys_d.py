"""Batch 39, physics wave D. Five items, one per theme, each built round a
quantity that behaves the opposite way to the one the question asks about.

A bat that increases the ball's energy during an elastic collision. A gas whose
entropy rises although it exchanges no heat at all. A slit made narrower, which
widens the pattern, dims it, and dims its brightest point by different factors.
A satellite that must lose energy in order to speed up. And two sources where
the one that overtakes never catches up in total.
"""

import math

import lib as L

ITEMS = []


def _arrow(x1, y1, x2, y2, colour, w=2.0, head=7.0):
    """A line with a triangular arrowhead, pointing at the second endpoint."""
    dx, dy = x2 - x1, y2 - y1
    n = math.hypot(dx, dy) or 1.0
    ux, uy = dx / n, dy / n
    px, py = -uy, ux
    bx, by = x2 - head * ux, y2 - head * uy
    tri = "%.1f,%.1f %.1f,%.1f %.1f,%.1f" % (
        x2, y2,
        bx + head * 0.42 * px, by + head * 0.42 * py,
        bx - head * 0.42 * px, by - head * 0.42 * py)
    return (L.line(x1, y1, bx, by, colour=colour, w=w)
            + '<polygon points="%s" fill="%s"/>' % (tri, colour))


# ---------------------------------------------------------------------------
# A.2 - the bat that speeds the ball up
# ---------------------------------------------------------------------------

def it_moving_bat():
    m = 0.15            # kg
    u = 12.0            # m/s toward the bat
    w = 8.0             # bat speed toward the ball
    rel = u + w         # 20 m/s relative approach
    v_out = -(w + rel)  # -28 m/s, away from the bat
    impulse = m * (v_out - u)
    ke_i = 0.5 * m * u ** 2
    ke_f = 0.5 * m * v_out ** 2
    d_ke = ke_f - ke_i

    def fig():
        W, H = 660, 246
        gp = [L.svg_open(W, H, "Velocity diagrams before and after impact: a "
                               "ball moving at 12 metres per second meets a bat "
                               "moving towards it at 8, giving a relative "
                               "approach speed of 20, and the ball leaves the "
                               "bat at 28 metres per second"),
              L.SVG_FONT]
        for panel, ox, title in ((0, 30, "before impact"), (1, 360,
                                                            "after impact")):
            gp.append(L.text(ox + 130, 34, title, size=11.5,
                             colour="#1e293b"))
            gp.append(L.line(ox, 200, ox + 260, 200, colour="#cbd5e1", w=1.0))
        # before: ball right at 12, bat left at 8
        gp.append(_arrow(30, 92, 30 + 12 * 6.0, 92, "#2563eb", w=2.4))
        gp.append(L.text(30 + 12 * 6.0 + 8, 88, "ball 12 m/s", size=10,
                         colour="#2563eb", anchor="start"))
        gp.append(_arrow(290, 140, 290 - 8 * 6.0, 140, "#dc2626", w=2.4))
        gp.append(L.text(290 - 8 * 6.0 - 8, 136, "bat 8 m/s", size=10,
                         colour="#dc2626", anchor="end"))
        gp.append(L.text(160, 226, "closing speed 20 m/s", size=10.5,
                         colour="#1e293b"))
        # after: ball leaves at 28 to the left, bat continues at 8
        gp.append(_arrow(620, 92, 620 - 28 * 6.0, 92, "#2563eb", w=2.4))
        gp.append(L.text(620 - 28 * 6.0 - 8, 88, "ball 28 m/s", size=10,
                         colour="#2563eb", anchor="end"))
        gp.append(_arrow(470, 140, 470 - 8 * 6.0, 140, "#dc2626", w=2.4))
        gp.append(L.text(470 + 8, 136, "bat 8 m/s", size=10, colour="#dc2626",
                         anchor="start"))
        gp.append(L.text(470, 226, "separation speed 20 m/s", size=10.5,
                         colour="#1e293b"))
        gp.append(L.close())
        return "".join(gp)

    return L.build(
        id="PHYS-A.2-601",
        subject="Physics HL",
        syllabus_ref="A.2 (Forces and momentum: Newton's laws, momentum and "
                     "impulse, conservation of momentum) with A.3 (Work, energy "
                     "and power: kinetic energy and the work done by a force)",
        topic=L.PHYS_TOPIC["A"],
        subtopic="A.2 An elastic collision with a driven body, where the "
                 "relative speed is reversed but the kinetic energy of the "
                 "ball in the laboratory frame increases substantially",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=16,
        difficulty=4,
        challenge_mechanism="Candidates are taught that elastic means kinetic "
                            "energy is conserved, and they apply that statement "
                            "in whatever frame the numbers are printed in. It "
                            "holds only in the centre-of-mass frame, and here "
                            "the bat is held at constant speed by an external "
                            "agency, so the laboratory is not that frame.",
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": "Treat the collision as elastic and therefore write "
                          "the final speed equal to the initial speed in "
                          "magnitude, twelve metres per second reversed, "
                          "perhaps with the bat's own eight metres per second "
                          "added on as an afterthought.",
            "failure_point": "Elasticity reverses the *relative* velocity. The "
                             "closing speed is twenty metres per second, so the "
                             "separation speed in the bat's frame is also "
                             "twenty, and transforming back to the laboratory "
                             "gives twenty-eight metres per second - with the "
                             "square of that number governing the energy.",
            "wrong_answer": "Reversing twelve metres per second and reporting a "
                            "kinetic energy that is unchanged at 10.8 joules, "
                            "against the true final value of 58.8 joules, a "
                            "gain of 48 joules supplied by whatever drives the "
                            "bat.",
        },
        command_terms=["Determine", "Determine", "Calculate", "Show that"],
        figure=L.figures("moving-bat", fig(),
                         "Velocity diagrams before and after impact. The "
                         "closing and separation speeds are equal, but the "
                         "laboratory speeds straddle the collision very "
                         "unequally."),
        question=(
            "A ball of mass $0.15$ kg travelling horizontally at "
            "$12$ m s$^{-1}$ strikes a bat. Immediately before impact the bat "
            "is moving horizontally towards the ball at a steady "
            "$8.0$ m s$^{-1}$, maintained by the player swinging it, and it "
            "continues at $8.0$ m s$^{-1}$ throughout the short impact. The "
            "mass of the moving part of the bat is very much larger than that "
            "of the ball. The collision between bat and ball is elastic, and "
            "air resistance is negligible. In the analysis that follows, take "
            "the positive direction to be the direction in which the ball is "
            "initially travelling."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Determine the velocity of the ball relative to the bat "
                     "just before impact. State, with a reason, the velocity of "
                     "the ball relative to the bat just after an elastic "
                     "impact."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Hence determine the velocity of the ball in the "
                     "laboratory frame just after impact."},
            {"label": "c", "marks": 4, "command_term": "Calculate",
             "text": "Calculate the impulse exerted on the ball by the bat, "
                     "giving both its magnitude and its direction."},
            {"label": "d", "marks": 4, "command_term": "Show that",
             "text": "Show that the kinetic energy of the ball increases by "
                     "$48$ J. Explain how this is consistent with the collision "
                     "being elastic, and identify the source of the additional "
                     "energy."},
        ],
        answer=(
            "(a) Velocities are subtracted to change frame, so taking the "
            "positive direction as the ball's initial direction and the bat as "
            "moving negatively, $v_{\\\\text{rel}} = 12 - (-8.0) = " +
            L.pl(rel) + "$ m s$^{-1}$ (M1)(A1). An elastic collision reverses "
            "the relative velocity without changing its magnitude, since that "
            "is the statement of the conservation of kinetic energy in the "
            "centre-of-mass frame (M1). Just afterwards the relative velocity "
            "is therefore $-" + L.pl(rel) + "$ m s$^{-1}$ (A1).\\n\\n"
            "(b) Transform back to the laboratory by adding the bat's velocity: "
            "$v = -8.0 + (-20) = " + L.pl(v_out) + "$ m s$^{-1}$ (M1)(A1). So "
            "the ball leaves at $" + L.pl(abs(v_out)) + "$ m s$^{-1}$ in the "
            "direction opposite to its approach (A1), which is a reversal and a "
            "substantial increase in speed - the mark of a bat that was moving "
            "to meet the ball rather than waiting for it (A1).\\n\\n"
            "It is worth noticing the general form hiding in that arithmetic. "
            "Reflection from a surface held at constant velocity $V$ reverses "
            "the relative velocity, which gives $v_{\\\\text{out}} = 2V - "
            "v_{\\\\text{in}}$ whatever the numbers happen to be (M1). "
            "Substituting $V = -8.0$ m s$^{-1}$ and $v_{\\\\text{in}} = +12$ m "
            "s$^{-1}$ returns $-28$ m s$^{-1}$ in a single step, and the "
            "expression makes clear what no amount of arithmetic with these "
            "particular values would: the outgoing velocity depends on the bat's "
            "velocity twice over, once because it sets the closing speed and "
            "once again when transforming back to the laboratory frame (A1).\\n\\n"
            "(c) Impulse is the change in momentum: "
            "$J = m(v - u) = 0.15(-" + L.pl(abs(v_out)) + " - " + L.pl(u) +
            ") = " + L.pl(impulse) + "$ N s (M1)(A1). The magnitude is "
            "$" + L.pl(abs(impulse)) + "$ N s (A1) and the negative sign shows "
            "it acts opposite to the ball's initial direction, that is, away "
            "from the bat (A1). As a cross-check this equals "
            "$2m \\\\times 20 = 6.0$ N s, the form obtained directly from the "
            "reversal of the relative velocity. Two further checks are available and both are cheap. If the impact lasts 4.0 ms the mean force on the ball is 6.0 divided by 0.004, about 1.5 kN, which is a large but not absurd figure for a bat striking a ball (M1). And by Newton's third law the ball exerts an equal and opposite impulse on the bat, so whoever is swinging it must supply 6.0 N s of momentum as well as the energy found in part (d) - the two quantities are related but not the same, and candidates who treat them as interchangeable have mistaken impulse for work (A1).\\n\\n"
                        "(d) Before impact, $E_k = \\\\frac12(0.15)(12)^2 = " +
            L.pl(ke_i) + "$ J (M1); afterwards, "
            "$E_k = \\\\frac12(0.15)(" + L.pl(abs(v_out)) + ")^2 = " +
            L.pl(ke_f) + "$ J (A1). The change is $" + L.pl(ke_f) + " - " +
            L.pl(ke_i) + " = " + L.pl(d_ke) + "$ J (A1). This does not "
            "contradict elasticity: kinetic energy is conserved only in a frame "
            "in which the total momentum is zero, and the bat is not free - it "
            "is held at constant speed by the player, so the laboratory frame "
            "here is not that frame. The extra energy is supplied by the "
            "muscles driving the bat, doing work on the ball through the large "
            "force over the short contact distance (A1)."
        ),
        markscheme_notes=(
            "In (a) the subtraction of velocities is the method mark and should "
            "be shown; a candidate who adds to get 4 m/s has contracted the "
            "frame rather than changed it and forfeits both accuracy marks. "
            "Insist on the word relative, or on an explicit statement that this "
            "is the velocity seen from the bat, since several correct numbers "
            "are available here and only one of them answers the part. In (b) "
            "award the method mark for transforming back even if the sign is "
            "lost, and give the accuracy mark only when the direction is stated "
            "as well as the magnitude: twenty-eight metres per second alone is "
            "incomplete. Candidates who reach twenty-eight by adding twelve and "
            "eight twice usually cannot justify the second addition; press for "
            "the frame argument. In (c) allow the magnitude to be obtained as "
            "2m times the relative speed, which is the cleaner route, and "
            "follow through a candidate's own answer to (b). The direction must "
            "be given relative to something stated, not merely as 'left'. In "
            "(d) award the explanation marks generously: the essential content "
            "is that energy conservation concerns the isolated system, the "
            "system here includes the player, and the ball alone is not "
            "isolated. Candidates who say simply that the collision is 'not "
            "really elastic' because the bat is driven have identified the "
            "right feature and should be credited for it. Watch also for the "
            "candidate who obtains an impulse of 2.4 N s by using a closing "
            "speed of 4 m/s reached from subtracting wrongly in (a); the "
            "arithmetic downstream is internally consistent and only the frame "
            "change reveals the error, so check part (a) before crediting "
            "anything that follows it."
        ),
        explanation=(
            "Everything difficult here is contained in one sentence that "
            "textbooks compress: elasticity is a statement about relative "
            "velocity. For a one-dimensional collision, conservation of "
            "momentum together with conservation of kinetic energy forces the "
            "relative speed of separation to equal the relative speed of "
            "approach. Nothing in that statement refers to the laboratory, and "
            "once the two bodies do not form an isolated system - because an "
            "external agency holds one of them at constant speed - the "
            "laboratory is just one frame among many and has no privileged "
            "claim on conservation.\\n\\n"
            "Working in the bat's frame removes the difficulty entirely. There, "
            "the bat is at rest, the ball arrives at $" + L.pl(rel) + "$ m "
            "s$^{-1}$, and an elastic rebound sends it back at the same speed. "
            "That is one line. Transforming to the laboratory then adds eight "
            "metres per second to everything, turning twenty into twenty-eight "
            "on the way out and twelve into twenty on the way in, and the "
            "asymmetry those two numbers generate is the whole item.\\n\\n"
            "The energy is where it becomes counter-intuitive. Because kinetic "
            "energy depends on the square of the speed, the ball leaves with "
            "roughly five and a half times the energy it arrived with, and the "
            "difference did not come from nowhere. The contact force acts while "
            "the point of contact on the bat is itself moving forwards, so the "
            "force and the displacement of its point of application are in the "
            "same direction and the work done is positive. That is precisely "
            "what a driven implement is for. A tennis serve, a golf drive and a "
            "cricket hook all work this way, and all would be impossible if the "
            "bat were passive.\\n\\n"
            "The transferable habit is to identify the frame before quoting a "
            "conservation law, and then to check whether the system is really "
            "closed in that frame. Energy conservation is not damaged by this "
            "example; it is merely applied to the wrong collection of objects. "
            "Include the player's muscles in the system and every joule is "
            "accounted for."
        ),
        provenance={"inspired_by": "the collision-with-a-moving-wall treatment "
                                   "standard in A Level Physics mechanics and "
                                   "in AP Physics mechanics, cross-checked "
                                   "against IB Physics past-paper items on "
                                   "Theme A.2",
                    "source_family": "uk-alevel",
                    "adaptation": "The driven-bat construction appears in A "
                                  "Level and AP material; the item is not. The "
                                  "masses and speeds 0.15 kg, 12 m/s and 8 m/s, "
                                  "chosen so that the rebound is exactly 28 m/s "
                                  "and the energy gain exactly 48 J, the "
                                  "explicit sign convention requiring the frame "
                                  "change to be shown, the check that the "
                                  "impulse equals 2m times the relative speed, "
                                  "and the discussion of work done at a moving "
                                  "point of contact are original. No source "
                                  "text was reproduced.",
                    "resource_origin": "A Level Physics mechanics material; AP "
                                       "Physics 1 mechanics; IB Physics past "
                                       "papers on Theme A.2",
                    "source_url": None, "rights": "original"},
        verification={
            "method": "The analysis was carried out by changing to the bat's "
                      "frame, reversing the relative velocity, and transforming "
                      "back; the impulse was computed both from the change in "
                      "the ball's momentum and as twice the product of the mass "
                      "and the relative speed, and the two agree. The kinetic "
                      "energies were evaluated before and after and the "
                      "difference compared with the stated 48 J.",
            "assertions": [
                "approx(12.0 - (-8.0), %r, 1e-12)" % rel,
                "approx(-8.0 - 20.0, %r, 1e-12)" % v_out,
                "approx(abs(-28.0 - 12.0), 40.0, 1e-12)",
                "approx(0.15 * (-28.0 - 12.0), %r, 1e-12)" % impulse,
                "approx(2 * 0.15 * 20.0, 6.0, 1e-12)",
                "approx(0.5 * 0.15 * 12.0 ** 2, %r, 1e-12)" % ke_i,
                "approx(0.5 * 0.15 * 28.0 ** 2, %r, 1e-12)" % ke_f,
                "approx(0.5 * 0.15 * (28.0 ** 2 - 12.0 ** 2), %r, 1e-9)" % d_ke,
                "approx(58.8 - 10.8, 48.0, 1e-12)",
                "abs(-28.0) > abs(12.0)",
                "approx(8.0 + 20.0, 28.0, 1e-12)",
                "approx(12.0 ** 2, 144.0, 1e-12)",
                "approx(28.0 ** 2, 784.0, 1e-12)",
                "approx(784.0 / 144.0, 5.444444444444445, 1e-12)",
            ],
            "solution_skeleton": [
                "subtract the bat velocity to get the relative approach speed",
                "reverse the relative velocity because the impact is elastic",
                "add the bat velocity back to reach the laboratory frame",
                "take m times the velocity change for the impulse",
                "square both speeds and compare the kinetic energies",
            ],
        },
    )


ITEMS.append(it_moving_bat())


# ---------------------------------------------------------------------------
# B.4 - expanding without pushing, warming without heating
# ---------------------------------------------------------------------------

def it_free_expansion():
    n = 2.0
    T = 300.0
    v1 = 0.020
    v2 = 0.060
    R = 8.31
    nrt = n * R * T                       # 4986 J
    p1 = nrt / v1                         # 249300 Pa
    p2 = nrt / v2                         # 83100 Pa
    ratio = v2 / v1                       # 3
    dS = n * R * math.log(ratio)
    w_rev = nrt * math.log(ratio)

    def fig():
        W, H = 660, 248
        gp = [L.svg_open(W, H, "A rigid insulated vessel in two chambers "
                               "separated by a partition: before the gas fills "
                               "the left chamber only, and after the partition "
                               "is removed the gas fills both with no change of "
                               "temperature"),
              L.SVG_FONT]
        for side, ox, title, sub in (("before", 40, "before", ""),
                                     ("after", 350, "after", "")):
            pass
        # before: gas confined to the left third
        gp.append(L.rect(40, 70, 60, 110, fill="#dbeafe", stroke="#2563eb",
                         sw=1.6))
        gp.append(L.rect(100, 70, 120, 110, fill="#f8fafc", stroke="#64748b",
                         sw=1.3))
        gp.append(L.line(100, 70, 100, 180, colour="#1e293b", w=2.4))
        gp.append(L.text(70, 130, "gas", size=10.5, colour="#2563eb"))
        gp.append(L.text(160, 130, "evacuated", size=10, colour="#64748b"))
        gp.append(L.text(100, 56, "partition", size=9.5, colour="#1e293b"))
        gp.append(L.text(100, 210, "before: 2 mol, 300 K, 0.020 cubic metres",
                         size=10))
        # after: gas fills everything
        gp.append(L.rect(350, 70, 180, 110, fill="#dbeafe", stroke="#2563eb",
                         sw=1.6))
        gp.append(L.text(440, 130, "same gas, same T", size=10.5,
                         colour="#2563eb"))
        gp.append(L.text(440, 210, "after: 0.060 cubic metres, 300 K, W = 0, "
                                   "Q = 0", size=10))
        for ox in (40, 350):
            gp.append(L.text(ox + 90, 236, "insulated rigid walls", size=9.5,
                             colour="#64748b"))
        gp.append(_arrow(300, 125, 340, 125, "#059669", w=2.2))
        gp.append(L.text(320, 112, "tap", size=9, colour="#059669"))
        gp.append(L.text(330, 30, "nothing was pushed and no heat entered, yet "
                                  "the entropy rose by 18.3 J/K", size=10.5,
                         colour="#1e293b"))
        gp.append(L.close())
        return "".join(gp)

    return L.build(
        id="PHYS-B.4-901",
        subject="Physics HL",
        syllabus_ref="B.4 (Thermodynamics: the first law, internal energy, work, "
                     "heat, and entropy) with B.3 (Gas laws: the equation of "
                     "state for an ideal gas)",
        topic=L.PHYS_TOPIC["B"],
        subtopic="B.4 Free expansion of an ideal gas into a vacuum, in which no "
                 "work is done and no heat enters, yet the entropy increases, "
                 "contrasted with a reversible isothermal expansion between the "
                 "same two volumes",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=16,
        difficulty=4,
        challenge_mechanism="Two differently-taught ideas collide. 'No heat "
                            "enters, so the entropy does not change' is the "
                            "reflex; but entropy is defined through a "
                            "reversible path, and no reversible path between "
                            "these two states carries zero heat.",
        difficulty_evidence={
            "lever_type": "wrong_design_cost",
            "naive_path": "Write delta S equals Q over T, note that the "
                          "insulation makes Q zero, and conclude that the "
                          "entropy change is zero because the process appears "
                          "to have no heat budget at all.",
            "failure_point": "That expression applies to heat transferred "
                             "reversibly at a fixed temperature. To evaluate "
                             "the change between two states, any reversible "
                             "path between them may be used, and every such "
                             "path here absorbs heat, because it does work "
                             "against something.",
            "wrong_answer": "Reporting an entropy change of zero against the "
                            "true value of " + L.pl(dS, 3) + " J K$^{-1}$, and "
                            "predicting no rise in disorder for an expansion "
                            "into three times the volume.",
        },
        command_terms=["Justify", "Determine", "Determine", "Explain"],
        figure=L.figures("free-expansion", fig(),
                         "The vessel before and after the partition is removed. "
                         "Nothing is pushed and no heat crosses the boundary, "
                         "but the gas occupies three times the volume."),
        question=(
            "A rigid vessel is divided by a partition into two chambers of "
            "volumes $0.020$ m$^3$ and $0.040$ m$^3$. The first chamber "
            "contains $2.0$ mol of an ideal gas at $300$ K and the second is "
            "evacuated. The vessel walls are perfectly insulating and rigid. "
            "The partition is removed and the gas expands to fill the whole "
            "vessel. Take $R = 8.31$ J K$^{-1}$ mol$^{-1}$."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Justify",
             "text": "Justify why no work is done by the gas during this "
                     "expansion and why no thermal energy enters it. Hence "
                     "state the change in internal energy and the final "
                     "temperature of the gas."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the pressure of the gas before the partition "
                     "is removed and its pressure once it has settled."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the change in entropy of the gas, explaining "
                     "why it is not zero even though no thermal energy was "
                     "transferred."},
            {"label": "d", "marks": 4, "command_term": "Explain",
             "text": "The same gas is expanded between the same two volumes "
                     "reversibly and isothermally instead. Determine the work "
                     "done and the thermal energy absorbed in that case, and "
                     "explain why those two quantities differ from the free "
                     "expansion while the entropy change is the same."},
        ],
        answer=(
            "(a) Work requires a force to move through a distance against "
            "resistance. The gas expands into a vacuum, so there is nothing to "
            "push against and the external pressure is zero, giving $W = 0$ "
            "(M1)(A1). The walls are insulating, so no thermal energy crosses "
            "the boundary and $Q = 0$ (A1). By the first law with the form "
            "$\\\\Delta U = Q - W$ representing work done by the gas, "
            "$\\\\Delta U = 0$ (A1). For an ideal gas the internal energy "
            "depends only on temperature, so the temperature is unchanged at "
            "$" + L.pl(T) + "$ K.\\n\\n"
            "(b) From $pV = nRT$, initially $p = \\\\frac{2.0 \\\\times 8.31 "
            "\\\\times 300}{0.020} = " + L.tex(p1) + "$ Pa (M1)(A1). The final "
            "volume is $0.020 + 0.040 = " + L.pl(v2, 3) + "$ m$^3$ (M1), so "
            "$p = \\\\frac{2.0 \\\\times 8.31 \\\\times 300}{0.060} = " +
            L.tex(p2) + "$ Pa (A1), which is exactly one third of the initial "
            "pressure, as Boyle's law requires at constant temperature.\\n\\n"
            "(c) The relation $\\\\Delta S = \\\\frac{Q}{T}$ applies to energy "
            "transferred reversibly. To find the change between two states one "
            "may follow any reversible path joining them, and for an isothermal "
            "expansion of an ideal gas that gives "
            "$\\\\Delta S = nR\\\\ln\\\\frac{V_2}{V_1}$ (M1)(A1) $= 2.0 "
            "\\\\times 8.31 \\\\times \\\\ln 3 = " + L.pl(dS, 3) + "$ J "
            "K$^{-1}$ (M1)(A1). It is positive because the gas occupies three "
            "times the volume and its molecules have three times as many "
            "positions available to them (A1). The absence of heat transfer on "
            "the actual path tells us nothing about the entropy change, which "
            "is a property of the two states and not of the route taken "
            "between them.\\n\\n"
            "(d) For a reversible isothermal expansion, $\\\\Delta U = 0$ as "
            "before, so the work done is recovered entirely from heat: "
            "$W = nRT\\\\ln\\\\frac{V_2}{V_1} = 2.0 \\\\times 8.31 \\\\times "
            "300 \\\\times \\\\ln 3 = " + L.pl(w_rev, 4) + "$ J (M1)(A1), done "
            "by the gas, and the same amount of thermal energy must be supplied "
            "to hold the temperature constant (A1). In the free expansion both "
            "quantities are zero. The contrast arises because the two processes "
            "start and end in the same states, so every state function - "
            "entropy included - takes the same change, while work and heat are "
            "path functions and take whatever values the chosen route dictates "
            "(A1). Maximum work belongs to the reversible route; the free "
            "expansion squanders the opportunity entirely. Notice too that "
            "the entropy gained by the gas was not paid for by entropy lost "
            "anywhere else: no heat left a reservoir, so the entropy appearing "
            "here has been created rather than transferred, and that is "
            "precisely what distinguishes the irreversible route from the "
            "reversible one."
        ),
        markscheme_notes=(
            "In (a) award the first mark for the physical reason rather than "
            "the value: 'there is nothing to push against' or 'the external "
            "pressure is zero' both earn it, whereas 'it expands freely' alone "
            "does not. Candidates often write Q = 0 without referring to the "
            "insulation; require the link. The conclusion about temperature "
            "must be justified by the temperature-dependence of internal energy "
            "for an ideal gas, not merely asserted. In (b) do not insist on "
            "Boyle's law being named, but do check that the final volume is the "
            "sum of the two chambers and not 0.040 cubic metres, which is the "
            "commonest slip. Accept any consistent unit, including kPa. In (c) "
            "the mark that discriminates is the observation that any "
            "reversible path may be used; credit clear statements of it even if "
            "the logarithm is mis-evaluated, and follow through the candidate's "
            "own numerical slip from (b). Watch candidates who write that the "
            "entropy increases because the process is irreversible - it does, "
            "but that is not the calculation and earns nothing on its own. In "
            "(d) the size of work and heat being equal is itself worth "
            "commenting on, and candidates should be credited for noticing "
            "that a reversible path delivers the largest possible work. "
            "Several candidates will numerically evaluate Q over T using "
            "the actual process; do not accept it, and return their script "
            "with the note that the numerator of that expression must come "
            "from a reversible path. Equally, do not credit the claim that "
            "the entropy of an isolated system cannot change, since that is "
            "false for irreversible processes and this is one."
        ),
        explanation=(
            "This configuration exists to separate two ideas that are almost "
            "always introduced in the same lesson and then conflated forever: "
            "state functions and path functions. Internal energy, entropy, "
            "temperature and pressure belong to the state. Work and heat belong "
            "to the journey. The free expansion and the reversible isothermal "
            "expansion join exactly the same pair of states, so every state "
            "function has identical values at both ends of both processes, and "
            "yet one of them moves several kilojoules across the boundary while "
            "the other moves nothing at all.\\n\\n"
            "The trap in part (c) deserves care because it is not a slip but a "
            "misreading of a formula. Entropy is *defined* by "
            "$\\\\mathrm{d}S = \\\\frac{\\\\mathrm{d}Q_{\\\\text{rev}}}{T}$, "
            "where the subscript is doing all the work. It does not say that "
            "any heat flowing produces that much entropy; it says that "
            "following a reversible path and integrating gives the entropy "
            "change. In the free expansion there is no heat anywhere, so the "
            "formula offers nothing to integrate, and the right response is to "
            "abandon the actual path and pick a convenient reversible one - "
            "here a slow isothermal expansion, which is possible precisely "
            "because the initial and final temperatures coincide.\\n\\n"
            "What makes the answer physically sensible rather than merely "
            "formal is the microscopic picture. Tripling the volume triples the "
            "number of places each molecule can be, multiplies the number of "
            "accessible arrangements by roughly three to the power of Avogadro's "
            "number, and entropy counts arrangements. Disorder increasing as a "
            "gas spreads out needs no heat to be flowing; supplying heat is one "
            "way to make it happen and doing none of it is not a way to prevent "
            "it.\\n\\n"
            "The practical moral, and the reason engineers care, is that the "
            "reversible route extracts " + L.pl(w_rev / 1000.0, 3) + " kJ of "
            "work from the same change of state that the free route extracts "
            "nothing from. The lost opportunity is real, it is measured by the "
            "entropy produced, and it cannot be recovered afterwards. That is "
            "the second law stated as an engineering fact rather than a "
            "philosophical one."
        ),
        provenance={"inspired_by": "the Joule free-expansion experiment as "
                                   "treated in A Level Physics thermodynamics "
                                   "and in AP Physics, cross-checked against IB "
                                   "Physics past-paper items on Theme B.4",
                    "source_family": "uk-alevel",
                    "adaptation": "The free expansion into a vacuum is a "
                                  "standard demonstration everywhere; the item "
                                  "is not. The two-chamber geometry with 0.020 "
                                  "and 0.040 cubic metres, the 2.0 mol at 300 K "
                                  "giving pressures of exactly 249 kPa and 83.1 "
                                  "kPa, the pairing with the reversible "
                                  "isothermal route and the explicit contrast "
                                  "between state and path functions, and the "
                                  "figure showing what was and was not pushed "
                                  "are original. No source text was "
                                  "reproduced.",
                    "resource_origin": "A Level Physics thermodynamics "
                                       "material; AP Physics 2 thermodynamics; "
                                       "IB Physics past papers on Theme B.4",
                    "source_url": None, "rights": "original"},
        verification={
            "method": "The pressures came from the equation of state evaluated "
                      "at both volumes and the ratio was checked to be exactly "
                      "three. The entropy change was computed as n R ln of the "
                      "volume ratio and cross-checked against Q over T for the "
                      "reversible isothermal path, and the work for that path "
                      "was confirmed to equal the product of nRT and the same "
                      "logarithm.",
            "assertions": [
                "approx(2.0 * 8.31 * 300, %r, 1e-9)" % nrt,
                "approx(%r / 0.020, %r, 1e-6)" % (nrt, p1),
                "approx(%r / 0.060, %r, 1e-6)" % (nrt, p2),
                "approx(0.060 / 0.020, 3.0, 1e-12)",
                "approx(%r * 3.0, %r, 1e-6)" % (p2, p1),
                "approx(log(3.0), 1.0986122886681098, 1e-12)",
                "approx(2.0 * 8.31 * log(3.0), %r, 1e-6)" % dS,
                "approx(%r * log(3.0), %r, 1e-3)" % (nrt, w_rev),
                "approx(%r / 300.0, %r, 1e-9)" % (w_rev, dS),
                "approx(249300.0 * 0.020, 4986.0, 1e-9)",
                "approx(83100.0 * 0.060, 4986.0, 1e-9)",
                "%r > 0" % dS,
                "approx(%r / 1000.0, 5.477, 1e-3)" % w_rev,
                "approx(log(3.0) / 1.0, 1.0986122886681098, 1e-12)",
            ],
            "solution_skeleton": [
                "argue that zero external pressure means zero work done",
                "combine no heat and no work to get no change in internal "
                "energy, hence no change in temperature",
                "apply the equation of state at each volume",
                "integrate along any reversible path to get n R ln of the "
                "volume ratio",
                "contrast state functions with the work and heat of each route",
            ],
        },
    )


ITEMS.append(it_free_expansion())


# ---------------------------------------------------------------------------
# C.3 - making the slit narrower
# ---------------------------------------------------------------------------

def it_slit_width():
    lam = 550e-9
    a1 = 0.40e-3
    a2 = 0.20e-3
    height = 0.010
    I0 = 2.0
    L_ = 2.0
    theta1 = lam / a1
    theta2 = lam / a2
    w1 = 2.0 * L_ * theta1
    w2 = 2.0 * L_ * theta2
    p1 = I0 * a1 * height
    p2 = I0 * a2 * height
    peak_ratio = (a2 / a1) ** 2

    def curve(a, x0, x1, npts=280):
        out = []
        nrt = math.pi * a / lam
        for i in range(npts + 1):
            th = -x1 + 2.0 * x1 * i / npts
            u = nrt * th
            v = 1.0 if abs(u) < 1e-9 else (math.sin(u) / u) ** 2
            out.append((th, v * (a / a1) ** 2))
        return out

    def fig():
        W, H = 660, 250
        x1 = 4.2e-3
        sx, sy, ax = L.frame(W, H, 46, -x1, x1, -0.06, 1.12)
        gp = [L.svg_open(W, H, "Single-slit diffraction patterns for a 0.40 "
                               "millimetre slit and a 0.20 millimetre slit: "
                               "halving the width doubles the width of the "
                               "central maximum and quarters its intensity at "
                               "the centre"),
              L.SVG_FONT, ax,
              L.line(sx(-x1), sy(0.0), sx(x1), sy(0.0), colour="#1e293b",
                     w=1.2),
              L.path(curve(a1, -x1, x1), sx, sy, colour="#2563eb", w=2.2),
              L.path(curve(a2, -x1, x1), sx, sy, colour="#dc2626", w=2.2,
                     dash="6 3"),
              L.text(sx(0.0), sy(1.02), "0.40 mm: tall and narrow", size=9.5,
                     colour="#2563eb"),
              L.text(sx(2.6e-3), sy(0.34), "0.20 mm: wide and faint", size=9.5,
                     colour="#dc2626"),
              L.text(330, 26, "half the width, twice the spread, a quarter of "
                              "the brightness", size=10.5, colour="#1e293b"),
              L.text(330, 244, "relative intensity against diffraction angle",
                     size=10)]
        gp.append(L.close())
        return "".join(gp)

    return L.build(
        id="PHYS-C.3-901",
        subject="Physics HL",
        syllabus_ref="C.3 (Wave phenomena: single-slit diffraction, the angular "
                     "position of the first minimum given by theta = lambda / b, "
                     "and the intensity distribution)",
        topic=L.PHYS_TOPIC["C"],
        subtopic="C.3 Halving the width of a single slit, where the angular "
                 "width, the transmitted power and the intensity at the centre "
                 "all change by different factors and no two of the three agree",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=4,
        challenge_mechanism="Three quantities respond to the same single change "
                            "and each responds differently. Candidates who "
                            "identify the inverse relationship between slit "
                            "width and angular spread tend to carry it to all "
                            "three, and it holds for only one of them.",
        difficulty_evidence={
            "lever_type": "aggregate_recovery",
            "naive_path": "Note that halving the slit width doubles the "
                          "angular spread, then double everything else "
                          "accordingly, or alternatively reason that a narrower "
                          "slit must give a dimmer pattern and stop there.",
            "failure_point": "Angular width scales as one over a, transmitted "
                             "power scales linearly with a, and the intensity "
                             "at the centre scales as a squared because the "
                             "contributing amplitude scales with the width. "
                             "Those three powers of a have to be kept apart.",
            "wrong_answer": "Treating the transmitted power and the central "
                            "intensity as the same thing, and predicting that "
                            "both halve when the width does, against the true "
                            "factors of " + L.pl(0.5) + " and " +
                            L.pl(peak_ratio) + " respectively.",
        },
        command_terms=["Show that", "Determine", "Determine", "Determine"],
        figure=L.figures("slit-width", fig(),
                         "Relative intensity against diffraction angle for the "
                         "two slit widths. The narrower slit spreads twice as "
                         "far and is four times less bright at its centre."),
        question=(
            "Parallel monochromatic light of wavelength $550$ nm is incident "
            "normally on a single vertical slit of width $0.40$ mm and height "
            "$10$ mm. The intensity of the light arriving at the slit is "
            "$2.0$ W m$^{-2}$. A screen is placed $2.0$ m beyond the slit, and "
            "the diffraction pattern is observed on it. The angular position "
            "of the first minimum is given by $\\\\theta = \\\\lambda/b$, with "
            "$\\\\theta$ in radians, and the angles here are small enough for "
            "$\\\\tan\\\\theta \\\\approx \\\\sin\\\\theta \\\\approx "
            "\\\\theta$."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that the first minimum lies at about "
                     "$1.4 \\\\times 10^{-3}$ rad from the centre of the "
                     "pattern, and hence determine the width of the central "
                     "maximum on the screen."},
            {"label": "b", "marks": 3, "command_term": "Determine",
             "text": "Determine the total power passing through the slit."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "The slit is replaced by one of width $0.20$ mm and the "
                     "same height. Determine the new angular position of the "
                     "first minimum, the new width of the central maximum on "
                     "the screen, and the new transmitted power."},
            {"label": "d", "marks": 4, "command_term": "Determine",
             "text": "Determine the factor by which the intensity at the centre "
                     "of the pattern changes, and show that your answer is "
                     "consistent with the change in the total transmitted "
                     "power."},
        ],
        answer=(
            "(a) Using $\\\\theta = \\\\lambda/b$ with consistent units, "
            "$\\\\theta = \\\\frac{550 \\\\times 10^{-9}}{0.40 \\\\times "
            "10^{-3}} = " + L.tex(theta1, 3) + "$ rad (M1)(A1). The linear "
            "distance from the centre to the first minimum is "
            "$x = L\\\\theta = 2.0 \\\\times " + L.tex(theta1, 3) + " = " +
            L.pl(L_ * theta1 * 1000.0, 3) + "$ mm (M1), so the central maximum "
            "is twice this, $" + L.pl(w1 * 1000.0, 3) + "$ mm wide (A1). The "
            "small-angle approximation is well justified here: at $1.4 "
            "\\times 10^{-3}$ rad the difference between $\\tan\\theta$ "
            "and $\\theta$ is of order $\\theta^3/3$, roughly $10^{-9}$, "
            "which is utterly negligible against any measurement made on a "
            "screen two metres away (A1).\n\n"
            "(b) The illuminated area of the slit is $bh = 0.40 \\\\times "
            "10^{-3} \\\\times 10 \\\\times 10^{-3} = 4.0 \\\\times 10^{-6}$ "
            "m$^2$ (M1), so the power through it is $P = IA = 2.0 \\\\times "
            "4.0 \\\\times 10^{-6} = " + L.tex(p1, 2) + "$ W (M1)(A1).\\n\\n"
            "(c) With $b = 0.20$ mm the first minimum moves to $\\\\theta = "
            "\\\\frac{550 \\\\times 10^{-9}}{0.20 \\\\times 10^{-3}} = " +
            L.tex(theta2, 3) + "$ rad (A1), twice the previous value as "
            "expected from the inverse dependence on width. The central maximum "
            "is therefore $" + L.pl(w2 * 1000.0, 3) + "$ mm wide on the screen "
            "(A1), also doubled. The illuminated area is now "
            "$2.0 \\\\times 10^{-6}$ m$^2$ (M1), so the transmitted power is "
            "$" + L.tex(p2, 2) + "$ W (A1) - halved, because half as much wave "
            "front reaches the far side.\\n\\n"
            "(d) Each element of the slit contributes a Huygens wavelet, so "
            "halving the width halves the resultant amplitude at the centre, "
            "and intensity goes as amplitude squared (M1)(A1). The central "
            "intensity therefore changes by the factor "
            "$(0.20/0.40)^2 = " + L.pl(peak_ratio) + "$ (A1). This is "
            "consistent with the power: the pattern is twice as wide and "
            "carries a quarter of the intensity per unit width at its peak, "
            "giving an integrated signal of $2 \\\\times " +
            L.pl(peak_ratio) + " = " + L.pl(p2 / p1) + "$, which is exactly the "
            "factor by which the total power fell (A1). Had the two "
            "quantities been conflated, this check would fail.\n\nIt is "
            "worth knowing where that quarter comes from in the standard form. "
            "The intensity distribution is $I = I_{\\max}"
            "\\left(\\frac{\\sin u}{u}\\right)^2$ with $u = "
            "\\frac{\\pi b\\sin\\theta}{\\lambda}$, so the minima sit "
            "at $u = \\pm\\pi$, which returns $b\\sin\\theta = "
            "\\lambda$ at the first one, and $I_{\\max}$ itself carries the "
            "$b^2$ dependence because at $\\theta = 0$ every wavelet arrives in "
            "step (M1). Everything asked for in this part follows from those "
            "two facts, and neither requires numerical integration. A useful "
            "way to hold the three results together is to note that only one "
            "of them, the total power, is conserved by the bookkeeping; the "
            "other two adjust themselves around it."
        ),
        markscheme_notes=(
            "In (a) insist that the units are made consistent before the "
            "division; nanometres divided by millimetres is the commonest "
            "source of a wrong power of ten and should lose the accuracy mark. "
            "The distinction between the distance to the first minimum and the "
            "full width of the central maximum is being tested explicitly, so a "
            "candidate who gives 2.8 mm has answered a different question and "
            "should be told which. In (b) award the method mark for forming an "
            "area from the given dimensions; a candidate who uses only the "
            "width has ignored the stated height. In (c) follow through any "
            "error in the 0.20 mm slit, but check that all three requested "
            "quantities are attempted - candidates routinely give the width and "
            "omit the power. In (d) the reasoning from amplitude rather than "
            "from a memorised intensity formula is what earns the method mark; "
            "credit any correct statement that the peak depends on how much of "
            "the wavefront contributes. The consistency check closing the part "
            "is worth its own mark, and candidates who notice that the product "
            "of the two factors must recover the power change have understood "
            "something worth rewarding even if their arithmetic slipped "
            "earlier. Candidates who argue that the central intensity must "
            "rise because a narrower slit concentrates the light have the "
            "opposite of the truth and should be told so plainly; the correct "
            "intuition is that spread and brightness pull in opposite "
            "directions, and that the total admitted power sets the fixed "
            "budget they divide between themselves."
        ),
        explanation=(
            "Three numbers change when one number changes, and that is what "
            "makes this item worth more than the one-line exercise the formula "
            "suggests. The angular position of the first minimum carries one "
            "power of $b$ in the denominator. The power getting through carries "
            "one power of $b$ in the numerator. The intensity at the very "
            "centre carries two powers in the numerator, because at the central "
            "maximum all the Huygens wavelets arrive in phase and their "
            "amplitudes add before being squared. Holding those three "
            "dependencies apart at the same time is the entire difficulty.\\n\\n"
            "The consistency check at the end of part (d) is not decoration, it "
            "is the reason the answer can be trusted. The total power crossing "
            "the screen has to equal the power admitted by the slit, whatever "
            "the pattern looks like. Roughly speaking the area under the "
            "intensity curve behaves as the central height times its width, so "
            "the change should be a factor of $" + L.pl(peak_ratio) + "$ times "
            "a factor of $2$, giving $" + L.pl(p2 / p1) + "$ - precisely the "
            "factor by which the admitted power fell. The arithmetic closes, and "
            "any candidate whose three numbers do not close in this way has made "
            "a slip somewhere and can be told so with confidence.\\n\\n"
            "There is a physical way to see the squared dependence without "
            "formulae. At the centre of the pattern every point across the slit "
            "is the same distance from the screen, so all the wavelets arrive "
            "in step and interfere fully constructively. Doubling the number of "
            "in-step contributions doubles the amplitude, and intensity scales "
            "as amplitude squared. Away from the centre they progressively fall "
            "out of step and cancel, which is why the outermost regions barely "
            "register however much the slit is widened.\\n\\n"
            "The practical note is that this behaviour sets a real limit. "
            "Narrower slits give sharper angular information about the source, "
            "which is what resolution means, but they do so at the cost of "
            "signal falling as the square of the width. Every instrument that "
            "trades resolution against brightness is trading exactly these two "
            "quantities, and knowing which is which is what makes the trade-off "
            "quantitative rather than a matter of taste."
        ),
        provenance={"inspired_by": "single-slit diffraction as developed in A "
                                   "Level Physics waves and in AP Physics "
                                   "optics, cross-checked against IB Physics "
                                   "past-paper items on Theme C.3",
                    "source_family": "uk-alevel",
                    "adaptation": "The relationship theta equals lambda over b "
                                  "is universal; the item is not. The pair of "
                                  "widths 0.40 and 0.20 mm giving spreads of "
                                  "5.5 and 11 mm on a screen two metres away, "
                                  "the explicit 10 mm slit height that makes "
                                  "the transmitted power computable, the three "
                                  "distinct scaling exponents collected into "
                                  "one question, and the energy-balance "
                                  "consistency check closing part (d) are "
                                  "original. No source text was reproduced.",
                    "resource_origin": "A Level Physics waves and optics "
                                       "material; AP Physics optics; IB Physics "
                                       "past papers on Theme C.3",
                    "source_url": None, "rights": "original"},
        verification={
            "method": "The diffraction angles were computed directly from "
                      "lambda over b for both widths and checked to differ by a "
                      "factor of two. Both transmitted powers were obtained "
                      "from intensity times slit area and their ratio compared "
                      "with the ratio of widths, and the product of the peak "
                      "factor and the width factor was confirmed to recover "
                      "that same power ratio, closing the energy balance.",
            "assertions": [
                "approx(550e-9 / 0.40e-3, %r, 1e-12)" % theta1,
                "approx(550e-9 / 0.20e-3, %r, 1e-12)" % theta2,
                "approx(%r / %r, 2.0, 1e-12)" % (theta2, theta1),
                "approx(2.0 * 2.0 * %r * 1000.0, %r, 1e-9)" % (theta1,
                                                               w1 * 1000.0),
                "approx(2.0 * 2.0 * %r * 1000.0, %r, 1e-9)" % (theta2,
                                                               w2 * 1000.0),
                "approx(%r / %r, 2.0, 1e-12)" % (w2, w1),
                "approx(2.0 * 0.40e-3 * 0.010, %r, 1e-15)" % p1,
                "approx(2.0 * 0.20e-3 * 0.010, %r, 1e-15)" % p2,
                "approx(%r / %r, 0.5, 1e-12)" % (p2, p1),
                "approx((0.20e-3 / 0.40e-3) ** 2, %r, 1e-12)" % peak_ratio,
                "approx(%r * (%r / %r), %r, 1e-12)" % (peak_ratio, w2, w1,
                                                       p2 / p1),
                "approx(0.40e-3 * 0.010, 4.0e-6, 1e-15)",
                "approx(0.20e-3 * 0.010, 2.0e-6, 1e-15)",
                "approx(550e-9 / 0.40e-3, 0.001375, 1e-12)",
            ],
            "solution_skeleton": [
                "convert both lengths to metres and divide lambda by the width",
                "double the screen distance times that angle to get the full "
                "width",
                "multiply intensity by width times height for the power",
                "repeat the angle and power for the halved width",
                "square the width ratio for the peak and cross-check against "
                "the power",
            ],
        },
    )


ITEMS.append(it_slit_width())


# ---------------------------------------------------------------------------
# D.1 - losing energy in order to go faster
# ---------------------------------------------------------------------------

def it_lower_orbit():
    GM = 4.00e14
    r1 = 1.00e7
    r2 = 6.40e6
    m = 800.0
    v1 = math.sqrt(GM / r1)
    v2 = math.sqrt(GM / r2)
    ke1 = 0.5 * v1 ** 2
    ke2 = 0.5 * v2 ** 2
    u1 = -GM / r1
    u2 = -GM / r2
    e1 = -GM / (2.0 * r1)
    e2 = -GM / (2.0 * r2)
    d_ke = ke2 - ke1
    d_u = u2 - u1
    d_e = e2 - e1

    def fig():
        W, H = 660, 250
        gp = [L.svg_open(W, H, "Energy per unit mass in a high circular orbit "
                               "of radius ten thousand kilometres and a low "
                               "circular orbit of radius six thousand four "
                               "hundred kilometres: gravitational potential "
                               "energy falls by twenty-two and a half "
                               "megajoules per kilogram while kinetic energy "
                               "rises by eleven and a quarter, so the total "
                               "falls by eleven and a quarter"),
              L.SVG_FONT]
        rows = (("kinetic energy", (ke1, ke2), "#2563eb", "#93c5fd"),
                ("potential energy", (u1, u2), "#dc2626", "#fca5a5"),
                ("total energy", (e1, e2), "#059669", "#6ee7b7"))
        ox, bw = 120.0, 70.0
        sx, sy, ax = L.frame(W, H, 44, -2.6e7, 2.6e7, 0.0, 3.0)
        gp.append(L.line(sx(-2.6e7), sy(0.0), sx(2.6e7), sy(0.0),
                         colour="#1e293b", w=1.4))
        gp.append(L.line(sx(0.0), sy(0.0), sx(0.0), sy(3.0), colour="#1e293b",
                         w=1.4))
        yi = 2.7
        for lab, (va, vb), c1, c2 in rows:
            for val, col, tag in ((va, c1, "high"), (vb, c2, "low")):
                top = sy(yi)
                base = sy(0.0)
                h = abs(top - base)
                ytop = min(top, base)
                gp.append(L.rect(ox, ytop, bw, h, fill=col, stroke=c1, sw=1.2))
                gp.append(L.text(ox + bw / 2, ytop - 5 if top < base
                                 else top + 13, "%s MJ/kg" % L.pl(val / 1e6, 3),
                                 size=9, colour=c1))
            gp.append(L.text(ox - 8, sy(yi / 2.0) - 4, lab, size=10.5,
                             colour="#1e293b", anchor="end"))
            yi -= 1.0
        gp.append(L.text(ox + bw, 236, "lighter bar: lower orbit", size=9.5,
                         colour="#64748b", anchor="start"))
        gp.append(L.text(330, 26, "the satellite must lose energy to speed up",
                         size=10.5, colour="#1e293b"))
        gp.append(L.close())
        return "".join(gp)

    return L.build(
        id="PHYS-D.1-901",
        subject="Physics HL",
        syllabus_ref="D.1 (Gravitational fields: gravitational potential "
                     "energy, gravitational potential, and the total energy of "
                     "a body in a circular orbit) with A.3 (Work, energy and "
                     "power)",
        topic=L.PHYS_TOPIC["D"],
        subtopic="D.1 A satellite transferring between two circular orbits, "
                 "where the total energy must fall while the speed rises, "
                 "because the loss in gravitational potential energy is exactly "
                 "twice the gain in kinetic energy",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=16,
        difficulty=4,
        challenge_mechanism="Everyday mechanics says slowing things down means "
                            "removing their energy, and nothing about this "
                            "situation looks unusual: a satellite dropping "
                            "towards a planet plainly has less energy "
                            "afterwards. What makes the item hard is that it "
                            "also plainly moves faster.",
        difficulty_evidence={
            "lever_type": "quant_vs_judgement",
            "naive_path": "Reason that lowering the orbit means losing energy, "
                          "and therefore that the satellite must end up moving "
                          "more slowly, perhaps checking with the kinetic "
                          "energy before accepting the contradiction.",
            "failure_point": "For a circular orbit the speed is fixed by "
                             "GM/r and the total energy is minus GMm over 2r. "
                             "Both change together as r falls, but they move in "
                             "opposite directions because the potential term "
                             "carries twice the magnitude of the kinetic term "
                             "and the opposite sign.",
            "wrong_answer": "Predicting that the speed falls from " +
                            L.pl(v1 / 1000.0, 4) + " km s$^{-1}$ to something "
                            "smaller, against the true increase to " +
                            L.pl(v2 / 1000.0, 4) + " km s$^{-1}$.",
        },
        command_terms=["Show that", "Determine", "Determine", "Explain"],
        figure=L.figures("lower-orbit", fig(),
                         "Energy per unit mass in the high and the low orbit. "
                         "Kinetic energy rises while the total falls."),
        question=(
            "A satellite moves in a circular orbit of radius $1.00 \\\\times "
            "10^7$ m about a planet and is then transferred to a lower circular "
            "orbit of radius $6.40 \\\\times 10^6$ m. Take the product $GM$ for "
            "this planet to be $4.00 \\\\times 10^{14}$ m$^3$ s$^{-2}$. Work "
            "per unit mass throughout, taking gravitational potential energy to "
            "be zero at infinity."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that the speed of a satellite in a circular orbit "
                     "of radius $r$ is $\\\\sqrt{GM/r}$, and hence determine "
                     "the speeds in the two orbits."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the gravitational potential energy per unit "
                     "mass in each orbit, and hence the change in potential "
                     "energy per unit mass on transferring between them."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the change in kinetic energy per unit mass and "
                     "the change in total energy per unit mass, and show that "
                     "they are consistent with your answer to (b)."},
            {"label": "d", "marks": 4, "command_term": "Explain",
             "text": "Explain how a satellite can end up moving faster after "
                     "energy has been removed from it, and determine how much "
                     "energy must be dissipated for a satellite of mass $800$ "
                     "kg."},
        ],
        answer=(
            "(a) In a circular orbit gravity provides the centripetal force, so "
            "$\\\\frac{GMm}{r^2} = \\\\frac{mv^2}{r}$ (M1), giving "
            "$v = \\\\sqrt{GM/r}$ (A1). In the high orbit, $v = "
            "\\\\sqrt{\\\\frac{4.00 \\\\times 10^{14}}{1.00 \\\\times 10^7}} = "
            + L.pl(v1, 4) + "$ m s$^{-1}$ (M1); in the low orbit, $v = "
            "\\\\sqrt{\\\\frac{4.00 \\\\times 10^{14}}{6.40 \\\\times 10^6}} = "
            + L.pl(v2, 4) + "$ m s$^{-1}$ (A1). So the satellite speeds up by "
            "roughly $1.6$ km s$^{-1}$ while dropping to the lower orbit.\\n\\n"
            "(b) Gravitational potential energy per unit mass is "
            "$-\\\\frac{GM}{r}$ (M1). At the larger radius this is "
            "$-\\\\frac{4.00 \\\\times 10^{14}}{1.00 \\\\times 10^7} = " +
            L.tex(u1, 3) + "$ J kg$^{-1}$ (A1), and at the smaller, "
            "$-\\\\frac{4.00 \\\\times 10^{14}}{6.40 \\\\times 10^6} = " +
            L.tex(u2, 3) + "$ J kg$^{-1}$ (A1). The change is therefore "
            "$\\\\Delta E_p = " + L.tex(d_u, 3) + "$ J kg$^{-1}$ (A1) - a large "
            "release, as expected for falling closer to the planet.\\n\\n"
            "(c) Kinetic energy per unit mass rises from "
            "$\\\\frac12 v^2 = " + L.tex(ke1, 3) + "$ J kg$^{-1}$ to " +
            L.tex(ke2, 3) + " J kg$^{-1}$ (M1)(A1), a change of $" +
            L.tex(d_ke, 3) + "$ J kg$^{-1}$ (A1). Total energy per unit mass in "
            "a circular orbit is $-\\\\frac{GM}{2r}$, changing from " +
            L.tex(e1, 3) + " to " + L.tex(e2, 3) + " J kg$^{-1}$, so "
            "$\\\\Delta E = " + L.tex(d_e, 3) + "$ J kg$^{-1}$ (M1)(A1). These "
            "are consistent because $\\\\Delta E = \\\\Delta E_k + "
            "\\\\Delta E_p = " + L.tex(d_ke, 3) + " + " + L.tex(d_u, 3) + " = "
            + L.tex(d_e, 3) + "$ J kg$^{-1}$ (A1): the satellite gains kinetic "
            "energy, loses more than twice that much in potential energy, and "
            "so ends with less total energy than it began with.\\n\\n"
            "(d) Nothing forbids a body from speeding up as it loses energy, "
            "because it is falling. Gravity does positive work as the radius "
            "decreases, and that work would increase the kinetic energy "
            "further still if some of it were not removed; the engine burn, or "
            "the atmospheric drag doing the dissipating, removes exactly the "
            "difference (M1)(A1). Removing energy lowers the orbit, and the "
            "orbit that results at the smaller radius simply requires a higher "
            "speed to stay circular (A1). For a mass of $800$ kg, the energy to "
            "be dissipated is $\\\\Delta E \\\\times m = " + L.tex(d_e, 3) +
            " \\\\times 800 = " + L.tex(d_e * m, 3) + "$ J (A1), which is the "
            "magnitude of the fall in total energy. This is the figure an "
            "operator would have to budget for, whether it is removed by a "
            "braking burn or dissipated by friction with an atmosphere, and "
            "it is also exactly half of the loss in potential energy, since "
            "the other half has already reappeared as motion."
        ),
        markscheme_notes=(
            "In (a) the derivation must start from gravity supplying the "
            "centripetal force; candidates who quote the square-root expression "
            "with no justification earn the accuracy marks but not the method "
            "mark. Check unit conversions into kilometres per second carefully, "
            "since this is where most slips occur. In (b) the negative sign is "
            "the part worth a mark on its own: potential energy is negative "
            "with the zero at infinity, and candidates who produce a positive "
            "value have implicitly placed it elsewhere. Follow through the sign "
            "only if the convention is stated. In (c) accept the total energy "
            "either from the standard circular-orbit expression or formed "
            "explicitly as kinetic plus potential; candidates using the second "
            "route are doing more work and should not be disadvantaged. The "
            "consistency check is a genuine mark, not a courtesy. In (d) award "
            "the explanation generously - any correct account involving work "
            "done by gravity, or the virial relation between kinetic and "
            "potential terms for an inverse-square orbit, is acceptable, and "
            "the observation that drag removes energy while increasing speed "
            "should be credited where it appears. It is common to see a "
            "candidate apply the correct relations and then state, in the "
            "same breath, that the satellite accelerated because it lost "
            "energy; ask what did the work and where it went. Another "
            "frequent slip is quoting the change in potential energy as the "
            "energy to be dissipated in (d), which is twice too large; "
            "candidates making it have applied the virial relation without "
            "realising that half of that loss reappears as motion. Finally, "
            "check powers of ten throughout: answers in the range of "
            "10 to the power of 10 joules for an 800 kg craft are plausible, "
            "and answers differing by orders of magnitude from that are not."
        ),
        explanation=(
            "The clean way to hold this together is a single relation. For a "
            "circular orbit under an inverse-square force, gravity supplies $mv "
            "^2/r$, so $\\\\frac12 mv^2 = \\\\frac{GMm}{2r}$ and the kinetic "
            "energy equals half the magnitude of the potential energy. The "
            "total is therefore minus that kinetic energy, or $-\\\\frac{GMm}"
            "{2r}$. Everything follows from those two lines: halving r doubles "
            "the kinetic energy, doubles the magnitude of the potential energy, "
            "and makes the total twice as negative. So the kinetic term and the "
            "total move in opposite directions by construction, and whichever "
            "way the radius moves, one of them must go up while the other goes "
            "down.\\n\\n"
            "Numerically the reason is simply that the potential falls faster "
            "than the kinetic rises. Falling from ten thousand kilometres to "
            "six thousand four hundred releases " + L.pl(abs(d_u) / 1e6, 3) +
            " MJ per kilogram, of which only " + L.pl(d_ke / 1e6, 3) + " MJ per "
            "kilogram reappears as motion; the remaining " +
            L.pl(abs(d_e) / 1e6, 3) + " MJ per kilogram has to go somewhere, "
            "and unless the spacecraft is designed to radiate it, it goes into "
            "heat in the atmosphere. That is the whole accounting, and it is "
            "worth stating because the arithmetic makes the qualitative claim "
            "obvious.\\n\\n"
            "The physical picture of what actually happens is worth separating "
            "from the comparison of end states. To transfer between circular "
            "orbits a satellite fires its motor against its own motion, slowing "
            "down, dropping into an elliptical transfer orbit, and then firing "
            "again at the low point to circularise. Both burns are retrograde "
            "in the sense of removing energy, and both leave the craft moving "
            "faster than it was in the original circular orbit once it has "
            "settled. Being slowed at two separate moments and ending up "
            "quicker is not a paradox once the fall is included.\\n\\n"
            "One consequence deserves a closing remark, since it is the reason "
            "the effect matters operationally. The lower orbits that require "
            "the highest speeds are also the ones that require the most energy "
            "removed to reach, not less. For a low orbit against an atmosphere, "
            "drag does that work continuously, removes orbital energy, and the "
            "satellite responds by settling lower and moving faster - which "
            "increases the drag. The decay of every low orbit accelerates in "
            "exactly this way."
        ),
        provenance={"inspired_by": "orbital energetics as treated in A Level "
                                   "Physics gravitation and in AP Physics "
                                   "mechanics, cross-checked against IB Physics "
                                   "past-paper items on Theme D.1",
                    "source_family": "us-ap",
                    "adaptation": "The circular-orbit energy relations are "
                                  "universal; the item is not. The radii 1.00e7 "
                                  "and 6.40e6 metres with GM equal to 4.00e14, "
                                  "chosen so that the speeds come out at "
                                  "6.325 and 7.906 kilometres per second and "
                                  "the potential energy falls by exactly twice "
                                  "the kinetic gain, the per-unit-mass framing "
                                  "throughout, the three-bar figure contrasting "
                                  "the three energy terms, and the closing "
                                  "discussion of orbital decay are original. No "
                                  "source text was reproduced.",
                    "resource_origin": "A Level Physics gravitation material; "
                                       "AP Physics mechanics; IB Physics past "
                                       "papers on Theme D.1",
                    "source_url": None, "rights": "original"},
        verification={
            "method": "The speeds came from equating gravity to the centripetal "
                      "requirement and were checked to be consistent with the "
                      "kinetic energies used later. Potential energies were "
                      "evaluated at both radii, the totals formed as the sum of "
                      "kinetic and potential, and all three changes were "
                      "checked against each other for closure. The result for "
                      "an 800 kg satellite was verified by direct "
                      "multiplication.",
            "assertions": [
                "approx(sqrt(4.00e14 / 1.00e7), %r, 1e-6)" % v1,
                "approx(sqrt(4.00e14 / 6.40e6), %r, 1e-6)" % v2,
                "approx(0.5 * %r ** 2, %r, 1e-3)" % (v1, ke1),
                "approx(0.5 * %r ** 2, %r, 1e-3)" % (v2, ke2),
                "approx(-4.00e14 / 1.00e7, %r, 1e-3)" % u1,
                "approx(-4.00e14 / 6.40e6, %r, 1e-3)" % u2,
                "approx(-4.00e14 / (2 * 1.00e7), %r, 1e-3)" % e1,
                "approx(-4.00e14 / (2 * 6.40e6), %r, 1e-3)" % e2,
                "approx(%r - %r, %r, 1e-3)" % (ke2, ke1, d_ke),
                "approx(%r - %r, %r, 1e-3)" % (u2, u1, d_u),
                "approx(%r - %r, %r, 1e-3)" % (e2, e1, d_e),
                "approx(%r + %r, %r, 1e-3)" % (d_ke, d_u, d_e),
                "approx(%r * 800.0, %r, 1e-3)" % (d_e, d_e * m),
                "%r > %r" % (v2, v1),
                "approx(abs(%r) / abs(%r), 2.0, 1e-9)" % (d_u, d_ke),
            ],
            "solution_skeleton": [
                "equate gravity to the centripetal requirement to get the "
                "orbital speed",
                "evaluate minus GM over r at each radius for the potential "
                "energy",
                "evaluate half v squared at each radius for the kinetic energy",
                "use minus GM over 2r for the total and check the three changes "
                "close",
                "multiply the total change by the satellite mass for the energy "
                "dissipated",
            ],
        },
    )


ITEMS.append(it_lower_orbit())


# ---------------------------------------------------------------------------
# E.3 - the source that overtakes but never catches up
# ---------------------------------------------------------------------------

def it_two_sources():
    a_x, t_x = 800.0, 4.0
    a_y, t_y = 200.0, 12.0
    cross = 12.0
    at_cross = 100.0
    x_24 = a_x * 2.0 ** (-6.0)
    y_24 = a_y * 2.0 ** (-2.0)
    lam_x = math.log(2.0) / (t_x * 3600.0)
    lam_y = math.log(2.0) / (t_y * 3600.0)
    n_x = a_x / lam_x
    n_y = a_y / lam_y

    def fig():
        W, H = 660, 250
        sx, sy, ax = L.frame(W, H, 46, 0.0, 36.0, math.log(5.0),
                             math.log(1000.0))
        gp = [L.svg_open(W, H, "Semi-logarithmic plot of activity against time "
                               "for two sources: X starts at eight hundred "
                               "becquerels with a four hour half-life, Y starts "
                               "at two hundred becquerels with a twelve hour "
                               "half-life, and the two lines cross at twelve "
                               "hours at one hundred becquerels"),
              L.SVG_FONT, ax]
        xs = [36.0 * i / 240.0 for i in range(241)]
        gp.append(L.path([(t, math.log(a_x * 2.0 ** (-t / t_x))) for t in xs],
                         sx, sy, colour="#2563eb", w=2.2))
        gp.append(L.path([(t, math.log(a_y * 2.0 ** (-t / t_y))) for t in xs],
                         sx, sy, colour="#dc2626", w=2.2, dash="7 3"))
        gp.append(L.dot(sx(cross), sy(math.log(at_cross)), r=4.4,
                        colour="#059669"))
        gp.append(L.line(sx(cross), sy(math.log(at_cross)), sx(cross), sy(0.0),
                         colour="#059669", w=1.0, dash="3 3"))
        gp.append(L.text(sx(cross) + 46, sy(math.log(at_cross)) - 10,
                         "12 h, both 100 Bq", size=10, colour="#059669"))
        gp.append(L.text(sx(1.0), sy(math.log(800.0)) - 9, "X: 4 h half-life",
                         size=10, colour="#2563eb", anchor="start"))
        gp.append(L.text(sx(1.0), sy(math.log(200.0)) - 9, "Y: 12 h half-life",
                         size=10, colour="#dc2626", anchor="start"))
        gp.append(L.text(330, 26, "Y overtakes X after twelve hours, but never "
                                  "emits as much in total", size=10.5,
                         colour="#1e293b"))
        gp.append(L.text(330, 244, "activity (logarithmic) against time in "
                                   "hours", size=10))
        gp.append(L.close())
        return "".join(gp)

    return L.build(
        id="PHYS-E.3-901",
        subject="Physics HL",
        syllabus_ref="E.3 (Radioactive decay: the decay constant, activity, "
                     "exponential decay, and half-life)",
        topic=L.PHYS_TOPIC["E"],
        subtopic="E.3 Two sources with different half-lives and different "
                 "initial activities, where the initially weaker source "
                 "overtakes the stronger one and remains more active "
                 "thereafter, yet still emits fewer particles in total",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=16,
        difficulty=4,
        challenge_mechanism="Two orderings are available and they disagree. "
                            "Late in time one source dominates; integrated over "
                            "all time the other does. Whichever the candidate "
                            "reaches for first will look right, because both "
                            "are true over their own window.",
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": "Compare the initial activities, note that 800 "
                          "becquerels exceeds 200, and conclude that source X "
                          "is the more significant emitter in every respect, "
                          "perhaps allowing that the gap narrows.",
            "failure_point": "Activity at an instant and total emissions over "
                             "all time are different integrals of the same "
                             "exponential. The comparison reverses because Y's "
                             "much longer half-life multiplies a small activity "
                             "by a long time, while X's large activity is spent "
                             "within a few half-lives.",
            "wrong_answer": "Stating that because Y is more active after twelve "
                            "hours it must also emit more particles overall, "
                            "against the true totals of " + L.tex(n_x, 3) +
                            " and " + L.tex(n_y, 3) + " nuclei.",
        },
        command_terms=["Determine", "Determine", "Determine", "Explain"],
        figure=L.figures("two-sources", fig(),
                         "Activity on a logarithmic scale against time. The "
                         "curves cross at twelve hours; the areas beneath them "
                         "do not."),
        question=(
            "Two radioactive sources are prepared at the same instant. Source X "
            "has an initial activity of $800$ Bq and a half-life of $4.0$ h. "
            "Source Y has an initial activity of $200$ Bq and a half-life of "
            "$12$ h. Neither decay product is radioactive, and no further "
            "nuclei are introduced. A technician argues that source X must be "
            "the more important source in every respect, since its initial "
            "activity is four times that of Y."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Write down an expression for the activity of each source "
                     "as a function of time $t$ measured in hours, and hence "
                     "determine the time at which the two activities are "
                     "equal."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the activity of each source at that time, and "
                     "determine which source is the more active at $t = 24$ h."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the number of atoms in each source initially, "
                     "given that activity equals the product of the decay "
                     "constant and the number of undecayed nuclei."},
            {"label": "d", "marks": 4, "command_term": "Explain",
             "text": "Hence determine the total number of particles each source "
                     "will emit from now until it has fully decayed, and "
                     "explain how the technician's claim fails even though "
                     "source Y is the more active source for all later times."},
        ],
        answer=(
            "(a) Each source decays exponentially, and after $t$ hours source X "
            "has had $t/4$ half-lives and source Y $t/12$, so "
            "$A_X = 800 \\\\times 2^{-t/4}$ and $A_Y = 200 \\\\times 2^{-t/12}$ "
            "(M1)(A1)(A1). Setting them equal, $800 \\\\times 2^{-t/4} = 200 "
            "\\\\times 2^{-t/12}$, so $4 = 2^{-t/12 + t/4} = 2^{t/6}$ (M1). "
            "Since $4 = 2^2$, we need $t/6 = 2$ and therefore $t = " +
            L.pl(cross) + "$ h (A1).\\n\\n"
            "(b) At twelve hours X has had three half-lives, giving "
            "$800/8 = " + L.pl(at_cross) + "$ Bq (M1)(A1), and Y has had one, "
            "giving $200/2 = " + L.pl(at_cross) + "$ Bq (A1) - they agree, as "
            "required. At twenty-four hours X has had six half-lives and Y two, "
            "so $A_X = 800/64 = " + L.pl(x_24, 3) + "$ Bq and $A_Y = 200/4 = " +
            L.pl(y_24, 3) + "$ Bq (M1)(A1): Y is now four times the more "
            "active, and the gap widens from here.\\n\\n"
            "(c) Activity satisfies $A = \\\\lambda N$, and $\\\\lambda = "
            "\\\\frac{\\\\ln 2}{T_{1/2}}$ (M1). For X, "
            "$\\\\lambda_X = \\\\frac{\\\\ln 2}{4.0 \\\\times 3600} = " +
            L.tex(lam_x, 3) + "$ s$^{-1}$ (A1), so "
            "$N_X = \\\\frac{800}{" + L.tex(lam_x, 3) + "} = " + L.tex(n_x, 3) +
            "$ atoms (A1). For Y, $\\\\lambda_Y = \\\\frac{\\\\ln 2}{12 "
            "\\\\times 3600} = " + L.tex(lam_y, 3) + "$ s$^{-1}$ (M1), so "
            "$N_Y = \\\\frac{200}{" + L.tex(lam_y, 3) + "} = " + L.tex(n_y, 3) +
            "$ atoms (A1).\\n\\n"
            "(d) Every atom decays exactly once, so the total number of "
            "particles emitted is $N_X = " + L.tex(n_x, 3) + "$ for X and "
            "$N_Y = " + L.tex(n_y, 3) + "$ for Y (M1)(A1). Source X emits more "
            "overall - three quarters more, since the ratio depends only on the "
            "products $A_0 T_{1/2}$: $(800 \\\\times 4)/(200 \\\\times 12) = "
            "4/3$ (M1)(A1). The technician's claim about X being dominant "
            "survives this comparison even though it fails for all times after "
            "twelve hours, because the activity integrated over all time is "
            "proportional to the initial activity times the mean lifetime, and "
            "the short-lived source concentrated its emissions in the first few "
            "hours where they count for more. Which source dominates therefore "
            "depends on the question: X for total emissions, Y for activity at "
            "any later instant.\n\nThe result is easier to believe once it is "
            "put differently. Source X emits its whole inventory within a few "
            "half-lives, so by about twenty hours it is effectively finished; "
            "integrating its activity curve gives an initial activity of 800 Bq "
            "multiplied by a mean lifetime of just under six hours. Source Y, "
            "starting four times weaker, keeps going for a mean lifetime of "
            "just over seventeen hours, and over that much longer window the "
            "smaller rate accumulates almost as much. Comparing peaks tells one "
            "story; comparing areas tells the other."
        ),
        markscheme_notes=(
            "In (a) require the half-life exponents to be written in terms of "
            "t divided by the half-life; a candidate who quotes the exponential "
            "form with the decay constant must convert consistently to hours "
            "and the mark should not be given if the units drift. The "
            "manipulation to reach 2^(t/6) = 4 is the method mark and may be "
            "replaced by taking logarithms of both sides, which is equally "
            "acceptable. In (b) insist that both activities are computed at "
            "twelve hours and that they agree: the agreement is a check on (a) "
            "and a candidate whose numbers disagree has not noticed their own "
            "inconsistency. In (c) the conversion of hours to seconds is where "
            "most candidates lose marks, so check the factor of 3600 "
            "explicitly before worrying about anything else. Accept the number "
            "of atoms given as N = A/lambda without the intermediate evaluation "
            "of lambda only if lambda is stated elsewhere. In (d) allow the "
            "ratio route rather than the absolute numbers, which is cleaner and "
            "avoids the arithmetic entirely; the statement that the two "
            "orderings genuinely disagree should be credited wherever it "
            "appears, since recognising that is the point of the item. In (d) "
            "watch candidates who integrate the activity numerically over a "
            "stated interval such as twenty-four hours; that answers a "
            "different question and, not coincidentally, favours source X by "
            "even more. Require the limits to be taken to infinity, which is "
            "what until it has fully decayed means, and credit the general "
            "observation that the total emitted equals the initial atom count "
            "without insisting that every candidate restate why that is so."
        ),
        explanation=(
            "The item turns on a distinction that is easy to state and hard to "
            "keep hold of: activity at an instant and emissions over all time "
            "are integrations of the same exponential at different scales. "
            "Whichever source wins depends on which of those two is asked for, "
            "and intuition built on one of them will fail the other. Nothing is "
            "approximated and nothing is rounded away; the disagreement is "
            "genuine.\\n\\n"
            "The quantitative heart is the identity $A_0 = \\\\lambda N_0$, "
            "rearranged to $N_0 = A_0/\\\\lambda$. Since $\\\\lambda$ is "
            "inversely proportional to the half-life, the total number of atoms "
            "- and hence the total number of emissions - is proportional to the "
            "product of the initial activity and the half-life. Here that "
            "product is $3200$ for X against $2400$ for Y, a ratio of four to "
            "three, which is why the source that fades first nonetheless emits "
            "more overall. Everything else in the item is elaboration on that "
            "one line.\\n\\n"
            "The crossing point is worth understanding rather than computing. "
            "Source X starts four times more active, which is two powers of "
            "two, and it loses those two powers at the rate of one per four "
            "hours while Y loses one per twelve. The relative decay rate is one "
            "power of two every six hours, so two powers take twelve hours. "
            "Reasoning in units of 'powers of two still to lose' turns the "
            "algebra into counting and is much harder to get wrong under "
            "pressure.\\n\\n"
            "The framing matters practically. Asked which source is hazardous "
            "to stand near at thirty hours, the answer is unambiguously Y. "
            "Asked which deposits more energy into a detector over its working "
            "life, the answer is unambiguously X. Real decisions about "
            "radioactive materials are made on one or the other of those "
            "questions and rarely on both, and the habit worth carrying away is "
            "to establish which quantity the question is really asking about "
            "before comparing anything. In (d) watch candidates who attempt "
            "to integrate the activity numerically over a stated interval such "
            "as twenty-four hours; that answers a different question and, "
            "not coincidentally, favours source X by even more. Require the "
            "limits to be taken to infinity, which is what until it has fully "
            "decayed means, and credit the general observation that the total "
            "emitted equals the initial atom count without insisting that every "
            "candidate restate why that is so."
        ),
        provenance={"inspired_by": "multi-source decay comparison as set in A "
                                   "Level Physics nuclear material and in AP "
                                   "Physics, cross-checked against IB Physics "
                                   "past-paper items on Theme E.3",
                    "source_family": "uk-alevel",
                    "adaptation": "The exponential-decay law is universal; the "
                                  "item is not. The activities of 800 and 200 "
                                  "becquerels with half-lives of 4.0 and 12 "
                                  "hours, chosen so the crossing is exactly at "
                                  "twelve hours and the total-emission ratio is "
                                  "exactly four thirds, the four-part "
                                  "progression from instant to integral, the "
                                  "powers-of-two argument for the crossing "
                                  "time, and the semi-logarithmic figure are "
                                  "original. No source text was reproduced.",
                    "resource_origin": "A Level Physics nuclear physics "
                                       "material; AP Physics modern physics; IB "
                                       "Physics past papers on Theme E.3",
                    "source_url": None, "rights": "original"},
        verification={
            "method": "Both activity expressions were evaluated at the crossing "
                      "time and confirmed to agree, and again at twenty-four "
                      "hours. The decay constants were formed from ln 2 over "
                      "the half-life in seconds, the initial atom counts "
                      "obtained from activity divided by decay constant, and "
                      "their ratio checked against the analytic four-thirds "
                      "obtained from the products of initial activity and "
                      "half-life.",
            "assertions": [
                "approx(800 * 2 ** (-12.0 / 4), %r, 1e-9)" % at_cross,
                "approx(200 * 2 ** (-12.0 / 12), %r, 1e-9)" % at_cross,
                "approx(800.0 / 200.0, 4.0, 1e-12)",
                "approx(log(4.0) / log(2.0), 2.0, 1e-12)",
                "approx(800 * 2 ** (-6), %r, 1e-9)" % x_24,
                "approx(200 * 2 ** (-2), %r, 1e-9)" % y_24,
                "approx(%r / %r, 0.25, 1e-12)" % (x_24, y_24),
                "approx(log(2.0) / (4.0 * 3600), %r, 1e-15)" % lam_x,
                "approx(log(2.0) / (12.0 * 3600), %r, 1e-15)" % lam_y,
                "approx(800 / %r, %r, 1e1)" % (lam_x, n_x),
                "approx(200 / %r, %r, 1e1)" % (lam_y, n_y),
                "approx((800 * 4.0) / (200 * 12.0), 1.3333333333333333, 1e-12)",
                "approx(%r / %r, 1.3333333333333333, 1e-9)" % (n_x, n_y),
                "%r > %r" % (n_x, n_y),
                "approx(4.0 * 3600, 14400.0, 1e-9)",
                "approx(12.0 * 3600, 43200.0, 1e-9)",
            ],
            "solution_skeleton": [
                "write each activity as initial activity times a power of two",
                "equate the two and solve the resulting power for t",
                "evaluate both activities at the crossing and later to check "
                "orderings",
                "divide each initial activity by its decay constant to get the "
                "atom count",
                "compare totals using activity times half-life rather than "
                "either alone",
            ],
        },
    )


ITEMS.append(it_two_sources())
