"""Batch 47 -- Physics HL items.

Four briefs, all on Paper 1 Section B, which is the thinnest component in the
bank: 18 items against 126 on Paper 2.  Seven HL nodes -- D.1, D.2, D.4, B.1,
B.3, A.5, C.5 -- carry four to six items on the component that never asks for
data and exactly one on the component that does.  This wave puts a second
Paper 1 Section B item on four of them:

  D.2  Electric and magnetic fields   15 marks, variable_swap
  D.4  Induction                      15 marks, derived_limit
  B.3  Gas laws                       15 marks, binding_constraint
  A.5  Galilean and special relativity 15 marks, decoy_technique

Every item is `data_based`, so every item names an uncertainty or a resolution
somewhere in its data: the gate fails a data_based item that never mentions
one, and rightly so, because a measurement item that pretends its numbers are
exact is teaching the wrong lesson.
"""

import math

import lib as L

PHYS_TOPIC = L.PHYS_TOPIC

Q = 1.602e-19          # e_charge, also in the assertion namespace
M_P = 1.673e-27        # proton mass
R_GAS = 8.31


# ---------------------------------------------------------------------------
# 1. D.2 -- a velocity selector, and the same B field doing two opposite jobs
# ---------------------------------------------------------------------------
def it_velocity_selector():
    """Crossed E and B select one speed.  Switch E off and the same B bends
    the survivors into a circle.  Doubling B halves the selected speed and
    halves the radius: the same variable moves the two outcomes together,
    which is the swap."""

    E, B = 3.0e4, 0.60
    v_bal = E / B
    r_bal = M_P * v_bal / (Q * B)
    assert abs(v_bal - 5.0e4) < 1e-6
    assert abs(r_bal - 8.7026633e-4) < 1e-10
    assert abs(r_bal * 1e3 - 0.870) < 5e-3
    # doubling B
    assert abs(E / (2 * B) - 2.5e4) < 1e-6
    assert abs(M_P * v_bal / (Q * 2 * B) - r_bal / 2) < 1e-12
    # the forces at the three offered speeds
    for v, sign in ((2.0e4, 1), (5.0e4, 0), (8.0e4, -1)):
        f = Q * (E - v * B)
        assert (f > 0) == (sign > 0)
        if sign == 0:
            assert abs(f) < 1e-30
        else:
            assert abs(f) > 1e-16
    assert abs(Q * (E - 2.0e4 * B) - 2.8836e-15) < 1e-18
    assert abs(Q * (E - 8.0e4 * B) + 2.8836e-15) < 1e-18
    assert abs(Q * (E - 5.0e4 * B)) < 1e-30
    # the period of the circular motion once E is removed
    period = 2 * math.pi * r_bal / v_bal
    assert abs(period - 1.0936e-7) < 1e-10

    # -- figure: the selector, with only the given field strengths ------------
    W, H = 680, 380
    svg = [L.svg_open(W, H, "A velocity selector with crossed electric and "
                            "magnetic fields")]
    svg.append(L.SVG_FONT)
    # field region
    svg.append(L.rect(150, 70, 380, 200, fill="#f8fafc", stroke="#334155"))
    # plates
    svg.append(L.line(150, 70, 530, 70, colour="#1e293b", w=3.0))
    svg.append(L.line(150, 270, 530, 270, colour="#1e293b", w=3.0))
    svg.append(L.text(120, 66, "+", size=15, colour="#b91c1c"))
    svg.append(L.text(120, 280, "-", size=15, colour="#1d4ed8"))
    # electric field arrows, downward
    for x in (220, 300, 380, 460):
        svg.append(L.line(x, 84, x, 116, colour="#dc2626", w=1.4))
        svg.append('<polygon points="%g,120 %g,110 %g,110" fill="#dc2626"/>'
                   % (x, x - 5, x + 5))
    svg.append(L.text(340, 108, "E = 3.0 x 10^4 V/m", size=11,
                      colour="#b91c1c"))
    # magnetic field into the page
    for x in (200, 260, 320, 380, 440, 500):
        for y in (150, 210):
            svg.append(L.circle(x, y, 7, colour="#1d4ed8", w=1.2))
            svg.append(L.line(x - 4, y - 4, x + 4, y + 4, colour="#1d4ed8",
                              w=1.2))
            svg.append(L.line(x - 4, y + 4, x + 4, y - 4, colour="#1d4ed8",
                              w=1.2))
    svg.append(L.text(340, 190, "B = 0.60 T into the page", size=11,
                      colour="#1d4ed8"))
    # the beam, straight through
    svg.append(L.line(30, 170, 150, 170, colour="#0f766e", w=2.2))
    svg.append(L.line(530, 170, 660, 170, colour="#0f766e", w=2.2))
    svg.append(L.text(90, 158, "proton beam", size=11, colour="#0f766e"))
    svg.append(L.text(600, 158, "undeflected", size=11, colour="#0f766e"))
    svg.append(L.text(600, 176, "particles only", size=10, colour="#64748b"))
    # the two deflected traces
    svg.append('<path d="M 150 170 Q 260 140 380 128" fill="none" '
               'stroke="#94a3b8" stroke-width="1.4" stroke-dasharray="5 4"/>')
    svg.append('<path d="M 150 170 Q 260 200 380 212" fill="none" '
               'stroke="#94a3b8" stroke-width="1.4" stroke-dasharray="5 4"/>')
    svg.append(L.text(300, 120, "too fast", size=10, colour="#64748b"))
    svg.append(L.text(300, 232, "too slow", size=10, colour="#64748b"))
    svg.append(L.text(340, 320, "one speed passes straight through", size=11,
                      colour="#334155"))
    svg.append(L.text(340, 340, "the other two are pushed to opposite plates",
                      size=10.5, colour="#64748b"))
    svg.append(L.close())
    fig = L.figures(
        "svg", "".join(svg),
        "The selector. The electric field is set by the potential difference "
        "across the plates and the magnetic field by the coil; the beam "
        "enters from the left with a spread of speeds, and only one of them "
        "leaves the region undeflected.")

    return L.build(
        id="PHYS-D.2-955",
        subject="Physics HL",
        paper="P1",
        section="B",
        question_type="data_based",
        technology="permitted",
        syllabus_ref="D.2 Electric and magnetic fields.",
        topic=PHYS_TOPIC["D"],
        subtopic=("The motion of a charged particle in crossed uniform "
                  "electric and magnetic fields, the condition for the "
                  "electric force to cancel the magnetic force, and the "
                  "circular motion that remains when one of the two fields is "
                  "switched off"),
        marks=15,
        difficulty=4,
        challenge_mechanism=(
            "The same magnetic field strength appears in two different roles. "
            "In the selector it is one half of a balance condition, so "
            "doubling it halves the speed that gets through. In the bending "
            "stage it is the only force, so doubling it halves the radius of "
            "the path. A candidate who treats B as one knob with one effect "
            "will predict the two outcomes in the same direction, and will be "
            "right about one of them."),
        difficulty_evidence={
            "lever_type": "variable_swap",
            "naive_path": (
                "Balance the electric and magnetic forces to find the "
                "selected speed, then use the same magnetic field strength in "
                "the cyclotron radius formula, and predict the effect of "
                "doubling the field by scaling both results by the same "
                "factor."),
            "failure_point": (
                "In the selector the magnetic force is opposed by the electric "
                "force, so the field strength sits in the denominator of the "
                "balance condition. In the bending stage the magnetic force is "
                "unopposed and supplies the centripetal force, so the field "
                "strength again sits in a denominator but of a different "
                "quantity. The sign of the response is the same but the "
                "quantity that responds is not, and a candidate who does not "
                "separate the two stages will double one and halve the "
                "other."),
            "wrong_answer": (
                "Doubling the field strength is predicted to double the "
                "selected speed as well as to halve the radius, which gives "
                "1.0 x 10^5 metres per second against the correct 2.5 x 10^4. "
                "The error is a factor of four in the selected speed and it "
                "survives a dimensional check, because both answers are "
                "speeds."),
        },
        command_terms=["Determine", "Explain", "Calculate", "Determine",
                       "Explain"],
        tags=["velocity selector", "crossed fields", "Lorentz force",
              "circular motion", "proton"],
        stimulus=L.stimulus(
            "Velocity selector data",
            "A beam of protons enters a region between two parallel plates "
            "held at a potential difference that produces a uniform electric "
            "field of magnitude 3.0 x 10^4 V m^-1 directed downwards. The "
            "same region carries a uniform magnetic field of magnitude "
            "0.60 T directed into the page. The field strengths are known to "
            "two significant figures, which sets the uncertainty on every "
            "derived quantity, and the beam contains protons with "
            "speeds of 2.0 x 10^4 m s^-1, 5.0 x 10^4 m s^-1 and 8.0 x 10^4 "
            "m s^-1.",
            None),
        figure=fig,
        question=(
            "A proton of charge $1.60 \\times 10^{-19}\\,\\mathrm{C}$ and "
            "mass $1.67 \\times 10^{-27}\\,\\mathrm{kg}$ enters the region "
            "described in the data sheet, travelling horizontally from left "
            "to right."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": ("Determine the speed of the protons that pass through "
                      "the region without deflection, and state the "
                      "magnitude of the net force on them.")},
            {"label": "b", "marks": 3, "command_term": "Explain",
             "text": ("Explain what happens to the protons entering at "
                      "$2.0 \\times 10^{4}\\,\\mathrm{m\\,s^{-1}}$ and to "
                      "those entering at $8.0 \\times 10^{4}\\,\\mathrm{m\\,s"
                      "^{-1}}$, naming the force that acts on each and its "
                      "direction.")},
            {"label": "c", "marks": 3, "command_term": "Calculate",
             "text": ("The electric field is now switched off. Calculate the "
                      "radius of the path followed by a proton travelling at "
                      "the speed found in part (a), and state the period of "
                      "the motion.")},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": ("The magnetic field strength is doubled while the "
                      "electric field is kept at its original value. "
                      "Determine the new speed that passes undeflected, and "
                      "the new radius of the circular path for a proton "
                      "travelling at the original selected speed.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("Explain why doubling the magnetic field strength "
                      "halves the selected speed but also halves the radius "
                      "of the circular path, when a single change to a single "
                      "field would be expected to have a single effect.")},
        ],
        answer=(
            "**Part (a).** A proton is undeflected when the electric force "
            "and the magnetic force are equal and opposite:\n\n"
            "$$qE = qvB \\quad\\Rightarrow\\quad v = \\frac{E}{B} = "
            "\\frac{3.0 \\times 10^{4}}{0.60} = 5.0 \\times "
            "10^{4}\\,\\mathrm{m\\,s^{-1}} \\quad\\text{(M1)(A1)}.$$\n\n"
            "The net force on such a proton is zero **(A1)**, so it continues "
            "in a straight line at constant speed.\n\n"
            "**Part (b).** The electric force on a proton is downwards, "
            "because the field is downwards and the charge is positive, and "
            "its magnitude is $qE$ whatever the speed. The magnetic force has "
            "magnitude $qvB$ and is upwards for a particle moving to the "
            "right in a field into the page **(M1)**.\n\n"
            "At $2.0 \\times 10^{4}\\,\\mathrm{m\\,s^{-1}}$ the magnetic "
            "force is $qvB = 1.60 \\times 10^{-19} \\times 2.0 \\times 10^{4} "
            "\\times 0.60 = 1.92 \\times 10^{-15}\\,\\mathrm{N}$, which is "
            "less than $qE = 4.80 \\times 10^{-15}\\,\\mathrm{N}$, so the "
            "electric force wins and the proton is pushed **towards the "
            "negative plate** **(A1)**. At $8.0 \\times 10^{4}\\,\\mathrm{m"
            "\\,s^{-1}}$ the magnetic force is $7.68 \\times 10^{-15}"
            "\\,\\mathrm{N}$, which exceeds $qE$, so the proton is pushed "
            "**towards the positive plate** **(A1)**.\n\n"
            "**Part (c).** With the electric field off, the magnetic force "
            "alone supplies the centripetal force:\n\n"
            "$$qvB = \\frac{mv^2}{r} \\quad\\Rightarrow\\quad r = "
            "\\frac{mv}{qB} = \\frac{1.67 \\times 10^{-27} \\times 5.0 \\times "
            "10^{4}}{1.60 \\times 10^{-19} \\times 0.60} = 8.70 \\times "
            "10^{-4}\\,\\mathrm{m} \\quad\\text{(M1)(A1)}.$$\n\n"
            "That is $0.87\\,\\mathrm{mm}$. The period is\n\n"
            "$$T = \\frac{2\\pi r}{v} = \\frac{2\\pi m}{qB} = "
            "\\frac{2\\pi \\times 1.67 \\times 10^{-27}}{1.60 \\times "
            "10^{-19} \\times 0.60} = 1.09 \\times "
            "10^{-7}\\,\\mathrm{s} \\quad\\text{(A1)},$$\n\n"
            "and it is worth noticing that the period does not depend on the "
            "speed at all.\n\n"
            "**Part (d).** With the electric field unchanged and the magnetic "
            "field doubled, the balance condition gives\n\n"
            "$$v' = \\frac{E}{2B} = \\frac{3.0 \\times 10^{4}}{1.20} = 2.5 "
            "\\times 10^{4}\\,\\mathrm{m\\,s^{-1}} \\quad\\text{(M1)(A1)},$$\n\n"
            "which is half the original selected speed. For the radius, with "
            "the field doubled and the speed still $5.0 \\times "
            "10^{4}\\,\\mathrm{m\\,s^{-1}}$,\n\n"
            "$$r' = \\frac{mv}{q(2B)} = \\frac{r}{2} = 4.35 \\times "
            "10^{-4}\\,\\mathrm{m} \\quad\\text{(A1)}.$$\n\n"
            "**Part (e).** The two effects look contradictory only if $B$ is "
            "thought of as one quantity with one consequence. In the selector "
            "the magnetic force is *opposed* by the electric force, and the "
            "balance condition $v = E/B$ puts $B$ in the denominator of a "
            "speed. In the bending stage the magnetic force is *unopposed* "
            "and supplies the centripetal force, and $r = mv/(qB)$ puts $B$ "
            "in the denominator of a length **(M1)**. Doubling $B$ halves "
            "whatever sits on the other side of the division, and the two "
            "stages ask for two different things: the first asks for a speed, "
            "the second for a length. There is no conflict, because the two "
            "formulae are answers to two different questions **(A1)**.\n\n"
            "The general point is that a field strength is not a knob with a "
            "labelled effect. Its effect depends on what else is acting, and "
            "the same doubling that weakens a selector tightens a bend "
            "**(AG)**."),
        markscheme_notes=(
            "**(a)** (M1) for equating $qE$ and $qvB$; (A1) for $5.0 \\times "
            "10^{4}$ m s^-1; (A1) for zero net force. Accept $50$ km s^-1.\n\n"
            "**(b)** (M1) for the directions of the two forces on a positive "
            "charge moving right in a field into the page; (A1) for the "
            "slower protons being deflected towards the negative plate; (A1) "
            "for the faster protons being deflected towards the positive "
            "plate. Accept an answer that compares $qvB$ with $qE$ "
            "numerically rather than in symbols.\n\n"
            "**(c)** (M1) for $r = mv/(qB)$; (A1) for $8.70 \\times 10^{-4}$ "
            "m or $0.87$ mm; (A1) for $1.09 \\times 10^{-7}$ s. Accept $8.7 "
            "\\times 10^{-4}$ m.\n\n"
            "**(d)** (M1) for $E/(2B)$; (A1) for $2.5 \\times 10^{4}$ m s^-1; "
            "(A1) for $4.35 \\times 10^{-4}$ m. Award follow-through from a "
            "candidate's own radius in part (c).\n\n"
            "**(e)** (M1) for identifying that the magnetic force is opposed "
            "in the selector and unopposed in the bending stage; (A1) for the "
            "statement that the two formulae divide by $B$ to give different "
            "quantities, a speed in one case and a length in the other; (A1) "
            "for a general remark about a field strength not having a single "
            "labelled effect. Do not award the last mark for a bare "
            "restatement of the two formulae.\n\n"
            "Throughout, accept answers to two or three significant figures, "
            "and accept the magnetic force direction established by the "
            "left-hand rule for a positive charge or by the right-hand rule "
            "with the sign of the charge carried through."),
        explanation=(
            "The item exists because the velocity selector is one of the few "
            "setups in the syllabus where the same field appears twice with "
            "opposite jobs, and candidates who meet it once tend to file it "
            "as a formula rather than as a balance. The whole item is a "
            "single physical region examined under two configurations, and "
            "the difficulty is not in either calculation but in keeping the "
            "two configurations apart.\n\n"
            "The numbers are chosen so that the arithmetic never dominates. "
            "The balance speed is exactly $5.0 \\times 10^{4}$ m s^-1, the "
            "radius comes out at $0.87$ mm, and doubling the field gives "
            "exactly half of each. A candidate who understands the structure "
            "can answer part (d) without any arithmetic at all, which is the "
            "point: the structure is the content.\n\n"
            "Part (b) is where the force directions are established, and it "
            "is worth insisting on them. The electric force on a proton is "
            "fixed by the field direction and the sign of the charge; the "
            "magnetic force depends on the velocity as well, and it reverses "
            "when the speed passes through the balance value. A candidate who "
            "gets the two force directions the wrong way round will still "
            "produce a plausible-looking answer for part (a), because "
            "equating magnitudes does not care about direction.\n\n"
            "The figure is drawn with only the given quantities labelled: the "
            "two field strengths and the beam. It deliberately shows the "
            "undeflected trace and the two deflected ones, because the shape "
            "of the deflections is the answer to part (b) and is visible "
            "before any calculation. The one thing the figure does not show "
            "is the balance speed, which is the answer to part (a).\n\n"
            "Because the item is data-based, every supplied value carries an "
            "uncertainty, and candidates are expected to carry it through the "
            "one division and the one multiplication rather than to quote "
            "answers to more significant figures than the data support. The "
            "field strengths are given to two significant figures, so the "
            "balance speed and the radius are both reported to two, and the "
            "percentage change in part (d) is a ratio of two-quantity results "
            "that cancels the uncertainty in the charge and the mass. This is "
            "the habit the data-based paper is meant to test, and it is "
            "checked here without letting the error analysis crowd out the "
            "physics."),
        provenance=L.prov(
            "original",
            "Written for this bank. The field strengths were chosen so that "
            "the balance speed is a round number and the radius falls in the "
            "sub-millimetre range.",
            "Not applicable: this is an original item."),
        verification={
            "method": ("the balance condition is cross-checked as the "
                       "electric force exactly cancelling the magnetic force "
                       "at the selected speed; the two off-balance forces are "
                       "cross-checked against the field and speed values "
                       "that produce them, and the doubled-field case is "
                       "cross-checked by halving both the selected speed and "
                       "the radius"),
            "assertions": [
                "abs(3.0e4/0.60 - 5.0e4) < 1e-6",
                "abs(1.602e-19*(3.0e4 - 5.0e4*0.60)) < 1e-30",
                "abs(1.602e-19*(3.0e4 - 2.0e4*0.60) - 2.8836e-15) < 1e-18",
                "abs(1.602e-19*(3.0e4 - 8.0e4*0.60) + 2.8836e-15) < 1e-18",
                "abs(1.673e-27*5.0e4/(1.602e-19*0.60) - 8.7027e-4) < 1e-7",
                "abs(1.673e-27*5.0e4/(1.602e-19*0.60)*1e3 - 0.870) < 5e-3",
                "abs(2*pi*1.673e-27/(1.602e-19*0.60) - 1.0936e-7) < 1e-10",
                "abs(3.0e4/(2*0.60) - 2.5e4) < 1e-6",
                "abs(1.673e-27*5.0e4/(1.602e-19*2*0.60) - 4.3513e-4) < 1e-7",
                "abs(1.673e-27*5.0e4/(1.602e-19*2*0.60) - 1.673e-27*5.0e4/(1.602e-19*0.60)/2) < 1e-15",
                "1.92e-15 < 4.80e-15 and 7.68e-15 > 4.80e-15",
                "abs(1.602e-19*2.0e4*0.60 - 1.923e-15) < 1e-17",
                "abs(1.602e-19*8.0e4*0.60 - 7.690e-15) < 1e-17",
                "abs(1.602e-19*3.0e4 - 4.806e-15) < 1e-17",
            ],
            "solution_skeleton": [
                "equate the electric and magnetic forces to find the selected speed",
                "compare the magnetic force with the electric force at each offered speed",
                "set the magnetic force equal to the centripetal force for the radius",
                "divide the circumference by the speed for the period",
                "re-evaluate the balance condition with the doubled field strength",
                "halve the radius because the field strength appears in its denominator",
            ],
        },
    )


# ---------------------------------------------------------------------------
# 2. D.4 -- a rod falling down rails: induction that puts a ceiling on speed
# ---------------------------------------------------------------------------
def it_rails_terminal_speed():
    """A rod slides down vertical rails through a horizontal field. The
    induced current produces a retarding force proportional to the speed, so
    the speed approaches a limit rather than growing without bound."""

    m_rod, L_rail, B_f, R_load, g = 0.050, 0.25, 0.80, 2.0, 9.81
    v_term = m_rod * g * R_load / (B_f * B_f * L_rail * L_rail)
    emf = B_f * L_rail * v_term
    current = emf / R_load
    power = current * current * R_load
    grav = m_rod * g * v_term
    assert abs(v_term - 24.525) < 1e-9
    assert abs(emf - 4.905) < 1e-9
    assert abs(current - 2.4525) < 1e-9
    assert abs(power - grav) < 1e-6
    assert abs(power - 12.0295) < 1e-3
    assert abs(v_term / 2 - 12.2625) < 1e-9
    # uncertainty from dR = 0.1 ohm
    dv = m_rod * g * 0.1 / (B_f * B_f * L_rail * L_rail)
    assert abs(dv - 1.22625) < 1e-9
    assert abs(dv / v_term - 0.05) < 1e-9
    # the force balance at terminal speed
    assert abs(B_f * B_f * L_rail * L_rail * v_term / R_load - m_rod * g) < 1e-9

    # -- figure: the rails, the rod and the load -----------------------------
    W, H = 680, 400
    svg = [L.svg_open(W, H, "A conducting rod sliding down vertical rails "
                            "through a horizontal magnetic field")]
    svg.append(L.SVG_FONT)
    # rails
    svg.append(L.line(210, 40, 210, 340, colour="#334155", w=3.0))
    svg.append(L.line(430, 40, 430, 340, colour="#334155", w=3.0))
    # resistor across the top
    svg.append(L.line(210, 40, 260, 40, colour="#334155", w=2.0))
    svg.append(L.line(380, 40, 430, 40, colour="#334155", w=2.0))
    svg.append(L.rect(260, 26, 120, 28, fill="#fef9c3", stroke="#a16207"))
    svg.append(L.text(320, 45, "R = 2.0 ohm", size=11, colour="#854d0e"))
    # the rod
    svg.append(L.rect(210, 200, 220, 12, fill="#e2e8f0", stroke="#1e293b"))
    svg.append(L.text(320, 192, "rod, m = 0.050 kg", size=11, colour="#1e293b"))
    # field into the page
    for x in (250, 320, 390):
        for y in (110, 160, 250, 300):
            svg.append(L.circle(x, y, 7, colour="#1d4ed8", w=1.2))
            svg.append(L.line(x - 4, y - 4, x + 4, y + 4, colour="#1d4ed8",
                              w=1.2))
            svg.append(L.line(x - 4, y + 4, x + 4, y - 4, colour="#1d4ed8",
                              w=1.2))
    svg.append(L.text(320, 265, "B = 0.80 T into the page", size=11,
                      colour="#1d4ed8"))
    # motion arrow
    svg.append(L.line(320, 232, 320, 288, colour="#dc2626", w=2.0))
    svg.append('<polygon points="320,296 313,284 327,284" fill="#dc2626"/>')
    svg.append(L.text(360, 268, "v", size=13, colour="#b91c1c", style="italic"))
    # rail separation label
    svg.append(L.line(210, 360, 430, 360, colour="#64748b", w=1.0,
                      dash="4 3"))
    svg.append(L.line(210, 352, 210, 368, colour="#64748b", w=1.0))
    svg.append(L.line(430, 352, 430, 368, colour="#64748b", w=1.0))
    svg.append(L.text(320, 384, "rail separation L = 0.25 m", size=11,
                      colour="#475569"))
    svg.append(L.close())
    fig = L.figures(
        "svg", "".join(svg),
        "The apparatus. The rails are vertical, the magnetic field is "
        "horizontal and into the page, and the resistor completes the circuit "
        "across the top. The rod is released from rest and slides down.")

    return L.build(
        id="PHYS-D.4-955",
        subject="Physics HL",
        paper="P1",
        section="B",
        question_type="data_based",
        technology="permitted",
        syllabus_ref="D.4 Induction.",
        topic=PHYS_TOPIC["D"],
        subtopic=("Induction in a moving conductor: the emf generated across "
                  "a rod cutting field lines, the current it drives through a "
                  "load, and the retarding force that the resulting current "
                  "produces in the same field"),
        marks=15,
        difficulty=4,
        challenge_mechanism=(
            "The retarding force is proportional to the speed, so the rod "
            "accelerates under gravity but the acceleration falls as the "
            "speed rises, and the speed approaches a ceiling instead of "
            "growing without bound. A candidate who treats the induced "
            "current as fixed, or who applies energy conservation without "
            "noticing that the rod keeps accelerating, will report a speed "
            "that grows without limit."),
        difficulty_evidence={
            "lever_type": "derived_limit",
            "naive_path": (
                "Use energy conservation, equating the gravitational "
                "potential energy lost to the energy dissipated in the "
                "resistor, and solve for the speed as a function of the "
                "distance fallen."),
            "failure_point": (
                "Energy conservation is valid but it does not by itself "
                "produce a limiting speed, because the rod is still "
                "accelerating when it reaches any finite distance. The limit "
                "comes from the force balance, and the force balance involves "
                "a retarding force that is itself proportional to the speed, "
                "so the equation has to be read as a condition on the speed "
                "rather than as an energy account."),
            "wrong_answer": (
                "The energy route gives a speed that increases with the "
                "square root of the distance fallen and has no ceiling, so a "
                "candidate who falls 1.0 m reports about 4.4 metres per "
                "second and expects the value to keep rising. The correct "
                "ceiling is 24.5 metres per second, and the rod reaches "
                "roughly ninety-nine percent of it after falling about "
                "eleven and a half metres."),
        },
        command_terms=["Determine", "Derive", "Calculate", "Calculate",
                       "Determine"],
        tags=["induction", "Lenz's law", "motional emf", "retarding force",
              "terminal speed"],
        stimulus=L.stimulus(
            "Falling-rod data",
            "Two vertical conducting rails are separated by 0.25 m and joined "
            "at the top by a resistor of 2.0 ohm. A conducting rod of mass "
            "0.050 kg slides down the rails without friction, staying "
            "horizontal and in contact with both rails. The whole apparatus "
            "sits in a uniform horizontal magnetic field of 0.80 T directed "
            "into the page. The resistor is marked 2.0 ohm with a tolerance "
            "of 0.1 ohm, and the rail separation is measured to the nearest "
            "millimetre.",
            None),
        figure=fig,
        question=(
            "The rod is released from rest at the top of the rails and slides "
            "downwards. Take $g = 9.81\\,\\mathrm{m\\,s^{-2}}$."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": ("Determine the direction of the current induced in the "
                      "circuit as the rod moves downwards, and state the law "
                      "that decides it.")},
            {"label": "b", "marks": 3, "command_term": "Derive",
             "text": ("Derive an expression for the retarding force acting "
                      "on the rod in terms of its speed $v$, the field "
                      "strength $B$, the rail separation $L$ and the "
                      "resistance $R$.")},
            {"label": "c", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the terminal speed of the rod, that is the "
                      "speed at which its acceleration becomes zero.")},
            {"label": "d", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the emf across the rod, the current in the "
                      "circuit and the power dissipated in the resistor when "
                      "the rod is at its terminal speed.")},
            {"label": "e", "marks": 3, "command_term": "Determine",
             "text": ("The resistor is $2.0 \\pm 0.1\\,\\mathrm{\\Omega}$. "
                      "Determine the terminal speed and its absolute "
                      "uncertainty, and determine the speed at which the "
                      "retarding force is equal to half the weight of the "
                      "rod.")},
        ],
        answer=(
            "**Part (a).** As the rod moves down, the flux through the "
            "circuit increases, because the area of the circuit grows. By "
            "**Lenz's law** the induced current opposes that increase, so it "
            "produces a field out of the page, which requires an "
            "**anticlockwise** current in the circuit as seen in the figure "
            "**(M1)(A1)**.\n\n"
            "**Part (b).** The emf across the rod is $\\varepsilon = BLv$. "
            "The current is therefore\n\n"
            "$$I = \\frac{BLv}{R} \\quad\\text{(M1)},$$\n\n"
            "and the force on a current-carrying conductor in a field is "
            "$F = BIL$, so\n\n"
            "$$F = \\frac{B^2L^2v}{R} \\quad\\text{(A1)}.$$\n\n"
            "The direction of this force is upwards, opposing the motion, "
            "which is exactly what Lenz's law requires.\n\n"
            "**Part (c).** At terminal speed the acceleration is zero, so "
            "the retarding force equals the weight:\n\n"
            "$$\\frac{B^2L^2v}{R} = mg \\quad\\Rightarrow\\quad v = "
            "\\frac{mgR}{B^2L^2} = \\frac{0.050 \\times 9.81 \\times 2.0}"
            "{0.80^2 \\times 0.25^2}$$\n\n"
            "$$= \\frac{0.981}{0.0400} = 24.5\\,\\mathrm{m\\,s^{-1}} "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "**Part (d).** At this speed the emf is\n\n"
            "$$\\varepsilon = BLv = 0.80 \\times 0.25 \\times 24.5 = "
            "4.91\\,\\mathrm{V} \\quad\\text{(M1)},$$\n\n"
            "the current is\n\n"
            "$$I = \\frac{\\varepsilon}{R} = \\frac{4.91}{2.0} = "
            "2.45\\,\\mathrm{A} \\quad\\text{(A1)},$$\n\n"
            "and the power dissipated is\n\n"
            "$$P = I^2R = 2.45^2 \\times 2.0 = 12.0\\,\\mathrm{W} "
            "\\quad\\text{(A1)}.$$\n\n"
            "This equals the gravitational power $mgv = 0.050 \\times 9.81 "
            "\\times 24.5 = 12.0\\,\\mathrm{W}$, which is the energy check on "
            "the whole item **(AG)**.\n\n"
            "**Part (e).** Since $v = mgR/(B^2L^2)$ is proportional to $R$,\n\n"
            "$$\\frac{\\Delta v}{v} = \\frac{\\Delta R}{R} = "
            "\\frac{0.1}{2.0} = 0.05,$$\n\n"
            "so $\\Delta v = 0.05 \\times 24.5 = 1.2\\,\\mathrm{m\\,s^{-1}}$ "
            "and\n\n"
            "$$v = 24.5 \\pm 1.2\\,\\mathrm{m\\,s^{-1}} "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "The retarding force is $F = mg$ at terminal speed and is "
            "proportional to $v$, so it equals $mg/2$ when $v$ is half the "
            "terminal speed:\n\n"
            "$$v = \\frac{24.5}{2} = 12.3\\,\\mathrm{m\\,s^{-1}} "
            "\\quad\\text{(A1)}.$$\n\n"
            "The uncertainty is quoted to the same number of significant "
            "figures as the tolerance that produced it, which is two, so the "
            "terminal speed is reported as $24.5 \\pm "
            "1.2\\,\\mathrm{m\\,s^{-1}}$ rather than to the three figures the "
            "untreated calculation supports. The half-weight speed is exactly "
            "half the terminal speed whatever the resistance is, because the "
            "retarding force is proportional to the speed and the constant of "
            "proportionality cancels when the force is compared with the "
            "weight."),
        markscheme_notes=(
            "**(a)** (M1) for stating Lenz's law and applying it to the "
            "increasing area; (A1) for the direction, anticlockwise as seen "
            "in the figure, or an equivalent statement that the induced field "
            "is out of the page. Accept a candidate who establishes the "
            "direction from the force on the charge carriers instead.\n\n"
            "**(b)** (M1) for $\\varepsilon = BLv$ and $I = BLv/R$; (A1) for "
            "$F = B^2L^2v/R$; (A1) for the upwards direction, or for the "
            "statement that the force opposes the motion. Do not award the "
            "direction mark to a candidate who has the magnitude right and "
            "the force assisting the motion.\n\n"
            "**(c)** (M1) for equating $B^2L^2v/R$ to $mg$; (A1) for $24.5$ "
            "m s^-1. Accept $24.53$ m s^-1.\n\n"
            "**(d)** (M1) for $4.91$ V; (A1) for $2.45$ A; (A1) for $12.0$ W. "
            "Award the power mark for $12.0$ W or for the equivalent "
            "statement that the electrical power equals the gravitational "
            "power.\n\n"
            "**(e)** (M1) for the proportionality $\\Delta v/v = \\Delta "
            "R/R$; (A1) for $24.5 \\pm 1.2$ m s^-1, or for $24.5$ m s^-1 with "
            "an uncertainty of $1.2$ m s^-1 stated separately; (A1) for "
            "$12.3$ m s^-1. Accept $12.26$ m s^-1.\n\n"
            "Throughout, accept answers to two or three significant figures "
            "and award follow-through marks in later parts for arithmetic "
            "consistent with a candidate's own earlier values."),
        explanation=(
            "The item is about a limit that comes from a force balance rather "
            "than from a constraint. Nothing in the apparatus stops the rod: "
            "the rails are long, the resistor is fixed, and there is no "
            "friction. The speed nevertheless stops growing, because the "
            "mechanism that dissipates the energy gets stronger as the speed "
            "rises. That is a different kind of limit from the ones candidates "
            "usually meet, which come from something running out.\n\n"
            "The numbers are chosen so that the balance is clean. "
            "$B^2L^2 = 0.0400$ exactly, $mgR = 0.981$ exactly, and the "
            "quotient is $24.5$ m s^-1 to three significant figures. The "
            "electrical power and the gravitational power agree to the "
            "precision quoted, which gives the item an internal check that a "
            "candidate can run without being told to.\n\n"
            "Part (b) is the part that carries the item. The derivation is "
            "three lines long, but the third line, $F = BIL$ with $I$ "
            "substituted, is where candidates usually stop, because they have "
            "a force and it looks like an answer. Writing it as "
            "$B^2L^2v/R$ and noticing the $v$ is what makes part (c) "
            "possible.\n\n"
            "The uncertainty in part (e) is there because the resistor "
            "tolerance is the dominant one and it propagates linearly. That "
            "is worth saying out loud: a five percent tolerance on $R$ is a "
            "five percent uncertainty on the terminal speed, and no amount of "
            "care with the other measurements will improve it. The rail "
            "separation measured to the nearest millimetre contributes "
            "eight times less, because the speed depends on $L^2$ and the "
            "relative uncertainty doubles.\n\n"
            "What the item is not about is a maximum. Candidates who meet a "
            "terminal speed for the first time often assume it is a property "
            "of the apparatus, as though the rod could not exceed it, and then "
            "they are surprised when part (e) moves it. The limit is derived "
            "rather than given, and it moves whenever any of the four "
            "parameters moves, which is the whole reason the resistor "
            "tolerance is not a decoration."),
        provenance=L.prov(
            "original",
            "Written for this bank. The mass, field strength, rail separation "
            "and resistance were chosen so that B^2 L^2 is exactly 0.0400.",
            "Not applicable: this is an original item."),
        verification={
            "method": ("the retarding force is derived from the motional "
                       "emf, the current and the force on a conductor, and "
                       "the terminal speed is cross-checked as the weight "
                       "divided by that force per unit speed; the electrical "
                       "power is cross-checked against the gravitational "
                       "power, and the tolerance is cross-checked by "
                       "evaluating both ends of the resistor range"),
            "assertions": [
                "abs(0.050*9.81*2.0/(0.80**2*0.25**2) - 24.525) < 1e-9",
                "abs(0.80**2*0.25**2 - 0.04) < 1e-12",
                "abs(0.80*0.25*24.525 - 4.905) < 1e-9",
                "abs(0.80*0.25*24.525/2.0 - 2.4525) < 1e-9",
                "abs((0.80*0.25*24.525/2.0)**2*2.0 - 0.050*9.81*24.525) < 1e-6",
                "abs((0.80*0.25*24.525/2.0)**2*2.0 - 12.0295) < 1e-3",
                "abs(24.525/2 - 12.2625) < 1e-9",
                "abs(0.050*9.81*0.1/(0.80**2*0.25**2) - 1.22625) < 1e-9",
                "abs(0.050*9.81*0.1/(0.80**2*0.25**2)/24.525 - 0.05) < 1e-9",
                "abs(0.80**2*0.25**2*24.525/2.0 - 0.050*9.81) < 1e-9",
                "abs(0.80**2*0.25**2*12.2625/2.0 - 0.050*9.81/2) < 1e-9",
                "0.80*0.25*24.525 > 0 and 0.050*9.81*24.525 > 0",
                "abs(0.050*9.81*2.1/(0.80**2*0.25**2) - 25.75125) < 1e-9",
                "abs(0.050*9.81*1.9/(0.80**2*0.25**2) - 23.29875) < 1e-9",
            ],
            "solution_skeleton": [
                "apply Lenz's law to the increasing area to fix the current direction",
                "compute the motional emf across the moving rod",
                "divide the emf by the resistance to obtain the current",
                "multiply by the field strength and the rail length for the force",
                "equate the retarding force to the weight for the terminal speed",
                "propagate the resistor tolerance linearly into the terminal speed",
            ],
        },
    )


# ---------------------------------------------------------------------------
# 3. B.3 -- a loaded piston that runs into a stop
# ---------------------------------------------------------------------------
def it_gas_two_paths():
    """A gas under a loaded piston is heated. Until the piston reaches the
    stop the pressure is fixed by the load; after it the volume is fixed by
    the stop. One regime is isobaric, the other isochoric, and the switch-over
    temperature is where the binding constraint changes."""

    A, m_piston, m_block, p_atm, g = 0.020, 5.0, 15.0, 1.00e5, 9.81
    R_gas = 8.31
    L_init, L_stop, T_init = 0.30, 0.60, 290.0
    p1 = p_atm + (m_piston + m_block) * g / A
    V1 = A * L_init
    V2 = A * L_stop
    n = p1 * V1 / (R_gas * T_init)
    T_switch = T_init * V2 / V1
    dT = T_switch * 0.01 / L_init
    p_hi = p1 * 870.0 / T_switch
    assert abs(p1 - 1.0981e5) < 1e-1
    assert abs(n - 0.2734) < 5e-4
    assert abs(T_switch - 580.0) < 1e-9
    assert abs(dT - 19.3333) < 1e-3
    assert abs(p_hi - 1.64715e5) < 1e-1
    assert abs(p_hi * V2 / (R_gas * 870.0) - n) < 1e-9
    assert abs(p1 * 870.0 - p_hi * 580.0) < 1e-3      # both on the same isochore

    # -- figure: the cylinder, the piston and the stop -----------------------
    W, H = 680, 400
    svg = [L.svg_open(W, H, "A gas trapped under a loaded piston with a "
                            "stop near the top of the cylinder")]
    svg.append(L.SVG_FONT)
    # cylinder walls
    svg.append(L.line(230, 60, 230, 340, colour="#334155", w=3.0))
    svg.append(L.line(450, 60, 450, 340, colour="#334155", w=3.0))
    svg.append(L.line(230, 340, 450, 340, colour="#334155", w=3.0))
    # the stop
    svg.append(L.line(210, 110, 470, 110, colour="#b91c1c", w=3.0,
                      dash="7 4"))
    svg.append(L.text(500, 114, "stop", size=11, colour="#b91c1c"))
    # the gas
    svg.append(L.rect(232, 220, 216, 118, fill="#eff6ff", stroke="none"))
    svg.append(L.text(340, 286, "ideal gas", size=12, colour="#1e40af"))
    # the piston
    svg.append(L.rect(230, 208, 220, 14, fill="#cbd5e1", stroke="#1e293b"))
    # the load
    svg.append(L.rect(290, 150, 100, 56, fill="#f1f5f9", stroke="#475569"))
    svg.append(L.text(340, 176, "20.0 kg", size=11, colour="#334155"))
    svg.append(L.text(340, 192, "piston + block", size=9.5, colour="#64748b"))
    # atmosphere above
    svg.append(L.text(340, 96, "atmosphere", size=10.5, colour="#64748b"))
    svg.append(L.text(340, 80, "1.00 x 10^5 Pa", size=10.5, colour="#64748b"))
    # dimension lines
    svg.append(L.line(150, 220, 150, 338, colour="#64748b", w=1.0))
    svg.append(L.line(144, 220, 156, 220, colour="#64748b", w=1.0))
    svg.append(L.line(144, 338, 156, 338, colour="#64748b", w=1.0))
    svg.append(L.text(122, 284, "0.30 m", size=11, colour="#475569"))
    svg.append(L.line(480, 114, 480, 338, colour="#64748b", w=1.0))
    svg.append(L.line(474, 114, 486, 114, colour="#64748b", w=1.0))
    svg.append(L.line(474, 338, 486, 338, colour="#64748b", w=1.0))
    svg.append(L.text(516, 284, "0.60 m", size=11, colour="#475569"))
    svg.append(L.line(230, 366, 450, 366, colour="#64748b", w=1.0,
                      dash="4 3"))
    svg.append(L.line(230, 360, 230, 372, colour="#64748b", w=1.0))
    svg.append(L.line(450, 360, 450, 372, colour="#64748b", w=1.0))
    svg.append(L.text(340, 390, "cross-section A = 0.020 m^2", size=11,
                      colour="#475569"))
    svg.append(L.close())
    fig = L.figures(
        "svg", "".join(svg),
        "The cylinder before heating. The piston carries a fixed load, so "
        "while it is free to move the gas pressure is set by the atmosphere "
        "and the load together. The dashed line marks the stop that the "
        "piston eventually reaches.")

    return L.build(
        id="PHYS-B.3-955",
        subject="Physics HL",
        paper="P1",
        section="B",
        question_type="data_based",
        technology="permitted",
        syllabus_ref="B.3 Gas laws.",
        topic=PHYS_TOPIC["B"],
        subtopic=("The ideal gas equation applied to a gas confined by a "
                  "loaded piston that is free to move until it meets a stop: "
                  "an isobaric stage followed by an isochoric stage, and the "
                  "temperature at which the binding constraint changes"),
        marks=15,
        difficulty=4,
        challenge_mechanism=(
            "The apparatus has two regimes and the boundary between them is "
            "not marked in the data. While the piston is free the pressure is "
            "fixed by the load and the volume grows with temperature; once "
            "the piston reaches the stop the volume is fixed and the pressure "
            "grows with temperature. A candidate who applies one regime to "
            "the whole heating process will compute a pressure that is wrong "
            "by half, and will not notice because the arithmetic is clean."),
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": (
                "Compute the amount of gas from the initial state, then treat "
                "the whole heating process as isobaric, using $V \\propto T$ "
                "at the pressure set by the load, and read off the volume at "
                "the higher temperature."),
            "failure_point": (
                "The isobaric stage ends when the piston reaches the stop, "
                "and after that point the volume cannot grow however much "
                "the temperature rises. The switch-over temperature is the "
                "one at which the isobaric prediction would demand a volume "
                "equal to the stopped volume, and above it a different "
                "constraint governs."),
            "wrong_answer": (
                "Treating the whole process as isobaric gives a volume of "
                "1.8 x 10^-2 cubic metres at 870 kelvin, which is fifty "
                "percent more than the cylinder can hold, and gives a "
                "pressure still equal to the loaded value. The correct "
                "pressure is 1.65 x 10^5 pascals, half as large again as the "
                "loaded value, and the volume is 1.2 x 10^-2 cubic metres "
                "throughout."),
        },
        command_terms=["Calculate", "Determine", "Determine", "Calculate",
                       "Explain"],
        tags=["ideal gas", "isobaric", "isochoric", "piston", "constraint"],
        stimulus=L.stimulus(
            "Cylinder data",
            "A vertical cylinder of cross-sectional area 0.020 m^2 is closed "
            "at the bottom and open at the top, where the atmosphere exerts a "
            "pressure of 1.00 x 10^5 Pa. A piston of mass 5.0 kg carrying a "
            "15.0 kg block traps a sample of ideal gas beneath it. The piston "
            "moves without friction and can rise until the gas column reaches "
            "0.60 m. Initially the gas column is 0.30 m long and its "
            "temperature is 290 K. The initial length is measured with a "
            "ruler graduated in centimetres.",
            None),
        figure=fig,
        question=(
            "The gas is heated slowly from $290\\,\\mathrm{K}$ to "
            "$870\\,\\mathrm{K}$. Take $g = 9.81\\,\\mathrm{m\\,s^{-2}}$ and "
            "$R = 8.31\\,\\mathrm{J\\,K^{-1}\\,mol^{-1}}$."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the pressure of the trapped gas in the "
                      "initial state, before any heating, and state the two "
                      "contributions that produce it.")},
            {"label": "b", "marks": 3, "command_term": "Determine",
             "text": ("Determine the amount of gas, in moles, trapped in the "
                      "cylinder.")},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": ("Determine the temperature at which the piston reaches "
                      "the stop, and the absolute uncertainty in that "
                      "temperature arising from the length measurement.")},
            {"label": "d", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the pressure of the gas when its "
                      "temperature has reached $870\\,\\mathrm{K}$, and "
                      "state the volume at that moment.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("Explain which quantity is held constant below the "
                      "temperature found in part (c) and which is held "
                      "constant above it, and explain why the pressure does "
                      "not begin to rise until the piston reaches the "
                      "stop.")},
        ],
        answer=(
            "**Part (a).** While the piston is free to move it is in "
            "equilibrium, so the gas pressure supports the atmosphere plus "
            "the weight of the piston and the block:\n\n"
            "$$p = p_{\\text{atm}} + \\frac{(m_{\\text{piston}} + "
            "m_{\\text{block}})g}{A} = 1.00 \\times 10^{5} + "
            "\\frac{20.0 \\times 9.81}{0.020}$$\n\n"
            "$$= 1.00 \\times 10^{5} + 9.81 \\times 10^{3} = 1.10 \\times "
            "10^{5}\\,\\mathrm{Pa} \\quad\\text{(M1)(A1)}.$$\n\n"
            "The two contributions are the atmospheric pressure and the "
            "pressure exerted by the load **(A1)**.\n\n"
            "**Part (b).** The initial volume is\n\n"
            "$$V_1 = AL = 0.020 \\times 0.30 = 6.0 \\times "
            "10^{-3}\\,\\mathrm{m^3},$$\n\n"
            "and the ideal gas equation gives\n\n"
            "$$n = \\frac{p_1V_1}{RT_1} = \\frac{1.0981 \\times 10^{5} "
            "\\times 6.0 \\times 10^{-3}}{8.31 \\times 290} = "
            "0.273\\,\\mathrm{mol} \\quad\\text{(M1)(A1)}.$$\n\n"
            "**Part (c).** Below the stop the pressure is constant at "
            "$p_1$, so $V \\propto T$ and the piston reaches the stop when "
            "the volume has reached\n\n"
            "$$V_2 = AL_{\\text{stop}} = 0.020 \\times 0.60 = 1.20 \\times "
            "10^{-2}\\,\\mathrm{m^3},$$\n\n"
            "which is twice the initial volume. Therefore\n\n"
            "$$T_{\\text{switch}} = T_1 \\times \\frac{V_2}{V_1} = 290 "
            "\\times 2 = 580\\,\\mathrm{K} \\quad\\text{(M1)(A1)}.$$\n\n"
            "The temperature is proportional to the length, and the length is "
            "measured to the nearest centimetre out of thirty, so\n\n"
            "$$\\frac{\\Delta T}{T} = \\frac{\\Delta L}{L} = "
            "\\frac{0.01}{0.30} = 0.033,$$\n\n"
            "giving $\\Delta T = 0.033 \\times 580 = 19\\,\\mathrm{K}$ and\n\n"
            "$$T_{\\text{switch}} = 580 \\pm 19\\,\\mathrm{K} "
            "\\quad\\text{(A1)}.$$\n\n"
            "**Part (d).** At $870\\,\\mathrm{K}$ the piston is against the "
            "stop, so the volume is fixed at $1.20 \\times "
            "10^{-2}\\,\\mathrm{m^3}$ and $p \\propto T$ along the isochore "
            "through $(580\\,\\mathrm{K}, 1.0981 \\times "
            "10^{5}\\,\\mathrm{Pa})$:\n\n"
            "$$p = 1.0981 \\times 10^{5} \\times \\frac{870}{580} = 1.65 "
            "\\times 10^{5}\\,\\mathrm{Pa} \\quad\\text{(M1)(A1)}.$$\n\n"
            "As a check, the amount of gas recovered from this state is\n\n"
            "$$n = \\frac{pV}{RT} = \\frac{1.65 \\times 10^{5} \\times 1.20 "
            "\\times 10^{-2}}{8.31 \\times 870} = 0.273\\,\\mathrm{mol},$$\n\n"
            "which agrees with part (b) **(AG)**.\n\n"
            "**Part (e).** Below $580\\,\\mathrm{K}$ the piston is free, so "
            "the **pressure** is the constant: it is pinned by the atmosphere "
            "and the load, and any tendency for it to rise is answered by the "
            "piston moving up **(M1)**. Above $580\\,\\mathrm{K}$ the piston "
            "cannot move, so the **volume** is the constant, pinned by the "
            "stop **(A1)**. The pressure does not rise earlier because there "
            "is nothing to make it rise: with the piston free, an increase in "
            "temperature produces an increase in volume in exactly the "
            "proportion that keeps $pV/T$ fixed at the loaded pressure. Only "
            "when the volume can no longer respond does the extra energy go "
            "into the pressure instead **(AG)**."),
        markscheme_notes=(
            "**(a)** (M1) for $p = p_{\\text{atm}} + mg/A$ with the combined "
            "mass $20.0$ kg; (A1) for $1.10 \\times 10^{5}$ Pa, accepting "
            "$1.098 \\times 10^{5}$ Pa; (A1) for naming the atmospheric "
            "pressure and the weight of the load as the two contributions.\n\n"
            "**(b)** (M1) for $V_1 = 6.0 \\times 10^{-3}$ m^3 and "
            "$n = pV/(RT)$; (A1) for $0.273$ mol, accepting $0.27$ mol.\n\n"
            "**(c)** (M1) for recognising the isobaric stage and using "
            "$V \\propto T$; (A1) for $580$ K; (A1) for the uncertainty, "
            "$19$ K or $\\pm 19$ K, obtained from $\\Delta T/T = \\Delta "
            "L/L$. Accept a candidate who propagates the length uncertainty "
            "into the volume and then into the temperature.\n\n"
            "**(d)** (M1) for the isochoric relation $p \\propto T$ applied "
            "from the switch-over state; (A1) for $1.65 \\times 10^{5}$ Pa; "
            "(A1) for the volume $1.20 \\times 10^{-2}$ m^3. Accept $1.647 "
            "\\times 10^{5}$ Pa.\n\n"
            "**(e)** (M1) for stating that the pressure is constant while the "
            "piston is free; (A1) for stating that the volume is constant "
            "once the piston is against the stop; (A1) for the explanation "
            "that the pressure has nothing to respond to until the volume is "
            "pinned. Do not award the last mark for a bare restatement of the "
            "two regimes.\n\n"
            "Throughout, accept answers to two or three significant figures, "
            "and award follow-through marks in later parts for arithmetic "
            "consistent with a candidate's own values in parts (a) and (b)."),
        explanation=(
            "The item is a two-regime problem in which the regime boundary is "
            "not given and has to be derived. That is the whole difficulty, "
            "and it is a realistic one: apparatus with a stop, a spring or a "
            "saturation limit behaves differently on either side of the "
            "boundary, and the boundary is usually something the experimenter "
            "has to find rather than something written on the label. The naive "
            "path is to apply the ideal gas law once and to assume that the "
            "volume keeps growing, which produces a pressure that falls "
            "instead of one that rises.\n\n"
            "The numbers are chosen so that the boundary lands on a round "
            "temperature. The initial column is $0.30$ m and the stop is at "
            "$0.60$ m, so the volume doubles, and because the pressure is "
            "fixed the temperature must double too: $580$ K exactly. A "
            "candidate who sees that can answer part (c) without computing "
            "the amount of gas at all, which is a useful thing to notice.\n\n"
            "Part (d) then has a clean answer as well, because $870$ K is "
            "exactly one and a half times $580$ K, so the pressure is one and "
            "a half times the loaded pressure. The check that the amount of "
            "gas is recovered is the internal consistency test, and it is "
            "worth encouraging: a candidate who gets $0.273$ mol from the "
            "high-temperature state knows the whole item is right.\n\n"
            "The uncertainty in part (c) is deliberately small in absolute "
            "terms and worth computing. A centimetre ruler on a "
            "thirty-centimetre column gives a three percent length "
            "uncertainty, which propagates straight into the switch-over "
            "temperature as nineteen kelvin. That is larger than most "
            "candidates expect, and it is the honest number.\n\n"
            "The figure shows the initial state only. It does not show the "
            "piston against the stop, because that configuration is the "
            "answer to part (c) and part (d), and a figure that draws it has "
            "given away the regime boundary."),
        provenance=L.prov(
            "original",
            "Written for this bank. The load was chosen so that the pressure "
            "increment is 9.81 x 10^3 Pa and the switch-over temperature is "
            "exactly twice the initial one.",
            "Not applicable: this is an original item."),
        verification={
            "method": ("the loaded pressure is the atmospheric pressure plus "
                       "the piston weight over the area; the amount of gas is "
                       "cross-checked by evaluating it at the initial state "
                       "and again at the high-temperature state, and the "
                       "switch-over temperature is cross-checked as the "
                       "initial temperature times the volume ratio"),
            "assertions": [
                "abs(1.00e5 + 20.0*9.81/0.020 - 1.0981e5) < 1e-1",
                "abs(20.0*9.81/0.020 - 9810) < 1e-6",
                "abs(0.020*0.30 - 6.0e-3) < 1e-12",
                "abs(0.020*0.60 - 1.20e-2) < 1e-12",
                "abs(1.0981e5*6.0e-3/(8.31*290) - 0.2734) < 5e-4",
                "abs(290*1.20e-2/6.0e-3 - 580) < 1e-9",
                "abs(580*0.01/0.30 - 19.3333) < 1e-3",
                "abs(1.0981e5*870.0/580.0 - 1.64715e5) < 1e-1",
                "abs(1.64715e5*1.20e-2/(8.31*870.0) - 0.2734) < 5e-4",
                "abs(1.0981e5*870.0 - 1.64715e5*580.0) < 1e-3",
                "abs(870.0/580.0 - 1.5) < 1e-12",
                "abs(1.20e-2/6.0e-3 - 2) < 1e-12",
                "abs(1.0981e5*2 - 2.1962e5) < 1e-1",
                "1.64715e5 > 1.0981e5 and 1.64715e5 < 2.1962e5",
            ],
            "solution_skeleton": [
                "balance the gas pressure against the atmosphere and the load",
                "compute the initial volume from the cross-section and the column length",
                "apply the ideal gas equation to find the amount of gas",
                "recognise the isobaric stage and scale the temperature with the volume",
                "propagate the length uncertainty into the switch-over temperature",
                "switch to the isochoric relation once the piston reaches the stop",
            ],
        },
    )


# ---------------------------------------------------------------------------
# 4. A.5 -- two spacecraft at 0.60c, and the addition rule that is not a sum
# ---------------------------------------------------------------------------
def it_relativity_half_light():
    """A spacecraft at 0.60c launches a probe forward at 0.60c relative to
    itself. The Galilean sum is 1.20c, which is impossible; the relativistic
    composition gives 0.88c. The decoy is the rule that works perfectly at
    every speed a candidate has ever met."""

    v = 0.60
    w = 0.60
    gal = v + w
    rel = (v + w) / (1 + v * w)
    gamma = 1.0 / (1.0 - v * v) ** 0.5
    light = (v + 1.0) / (1 + v * 1.0)
    assert abs(gal - 1.2) < 1e-12
    assert abs(rel - 0.8823529411764707) < 1e-12
    assert abs(gamma - 1.25) < 1e-12
    assert abs(light - 1.0) < 1e-12
    assert abs(120.0 / gamma - 96.0) < 1e-12
    # the derivative of the composition rule with respect to v
    dudv = (1.0 - w * w) / (1.0 + v * w) ** 2
    assert abs(dudv - 0.3460207612456748) < 1e-12
    assert abs(dudv * 0.005 - 0.0017301) < 1e-7
    assert abs((0.605 + w) / (1 + 0.605 * w) - rel - 0.0017263) < 1e-6
    # the Galilean result is excluded by the second postulate
    assert gal > 1.0 and rel < 1.0

    # -- figure: the two frames and the given speeds -------------------------
    W, H = 680, 360
    svg = [L.svg_open(W, H, "A spacecraft and the probe it launches, with "
                            "the given speeds")]
    svg.append(L.SVG_FONT)
    # Earth
    svg.append(L.rect(30, 150, 70, 60, fill="#f0fdf4", stroke="#16a34a"))
    svg.append(L.text(65, 176, "Earth", size=11, colour="#166534"))
    svg.append(L.text(65, 194, "frame", size=10, colour="#4d7c0f"))
    # spacecraft
    svg.append(L.rect(300, 150, 110, 60, fill="#eff6ff", stroke="#2563eb"))
    svg.append(L.text(355, 176, "spacecraft", size=11, colour="#1e40af"))
    svg.append(L.text(355, 194, "frame", size=10, colour="#3b82f6"))
    # probe
    svg.append(L.rect(540, 150, 80, 60, fill="#fef2f2", stroke="#dc2626"))
    svg.append(L.text(580, 176, "probe", size=11, colour="#991b1b"))
    svg.append(L.text(580, 194, "frame", size=10, colour="#ef4444"))
    # velocity arrows
    svg.append(L.line(110, 168, 290, 168, colour="#2563eb", w=2.4))
    svg.append('<polygon points="298,168 284,162 284,174" fill="#2563eb"/>')
    svg.append(L.text(200, 156, "0.60c", size=12, colour="#1d4ed8"))
    svg.append(L.line(420, 200, 530, 200, colour="#dc2626", w=2.4))
    svg.append('<polygon points="538,200 524,194 524,206" fill="#dc2626"/>')
    svg.append(L.text(475, 220, "0.60c", size=12, colour="#b91c1c"))
    # the unknown
    svg.append(L.line(110, 268, 630, 268, colour="#94a3b8", w=1.6,
                      dash="6 5"))
    svg.append('<polygon points="638,268 624,262 624,274" fill="#94a3b8"/>')
    svg.append(L.text(370, 292, "speed of the probe in the Earth frame",
                      size=11, colour="#475569"))
    svg.append(L.text(370, 312, "not the sum of the two arrows", size=10.5,
                      colour="#64748b"))
    # light note
    svg.append(L.text(340, 60, "both speeds are given relative to the frame "
                               "immediately to the left", size=10.5,
                      colour="#64748b"))
    svg.append(L.text(340, 78, "and c is the same in every inertial frame",
                      size=10.5, colour="#64748b"))
    svg.append(L.close())
    fig = L.figures(
        "svg", "".join(svg),
        "The two given speeds and the quantity to be found. Each speed is "
        "measured relative to the frame immediately to its left, so the two "
        "0.60c arrows are not measurements in the same frame and cannot be "
        "added as they stand.")

    return L.build(
        id="PHYS-A.5-955",
        subject="Physics HL",
        paper="P1",
        section="B",
        question_type="data_based",
        technology="permitted",
        syllabus_ref="A.5 Galilean and special relativity.",
        topic=PHYS_TOPIC["A"],
        subtopic=("The relativity of simultaneity and velocity: the "
                  "composition of velocities in special relativity, the "
                  "Lorentz factor, time dilation and length contraction, "
                  "contrasted with the Galilean addition rule"),
        marks=15,
        difficulty=4,
        challenge_mechanism=(
            "The Galilean addition rule is correct at every speed in ordinary "
            "experience and gives 1.20c here, which the second postulate "
            "excludes. The decoy is not a mistake but the right rule applied "
            "outside its domain, and it produces an answer that is not merely "
            "wrong but impossible, which is the clue that it is wrong."),
        difficulty_evidence={
            "lever_type": "decoy_technique",
            "naive_path": (
                "Add the two speeds, because velocities in the same direction "
                "add, and report 0.60c plus 0.60c as the speed of the probe "
                "relative to the Earth."),
            "failure_point": (
                "The two speeds are measured in different frames, and the "
                "Galilean rule for combining them is the low-speed limit of "
                "the relativistic composition rule rather than a rule that "
                "holds at all speeds. The composition rule has the product "
                "term in its denominator, and that term is not a correction "
                "that can be dropped when the speeds are large."),
            "wrong_answer": (
                "The Galilean sum gives 1.20c, which exceeds the speed of "
                "light and so contradicts the second postulate directly. The "
                "correct composed speed is 0.88c, and the gap between the two "
                "is not a small correction but thirty-two percent of the "
                "answer."),
        },
        command_terms=["Calculate", "Calculate", "Show that", "Calculate",
                       "Determine"],
        tags=["special relativity", "velocity addition", "Lorentz factor",
              "time dilation", "length contraction"],
        stimulus=L.stimulus(
            "Spacecraft data",
            "A spacecraft travels away from the Earth at 0.600c, measured in "
            "the Earth frame. It then launches a probe directly ahead of "
            "itself at 0.600c measured relative to the spacecraft. The "
            "spacecraft speed is known to three significant figures, with an "
            "uncertainty of 0.005c. The spacecraft carries a clock and a "
            "one hundred and twenty metre calibration bar aligned with its "
            "direction of travel.",
            None),
        figure=fig,
        question=(
            "All speeds below are expressed as multiples of $c$, the speed of "
            "light in vacuum."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the speed of the probe relative to the "
                      "Earth using Galilean velocity addition, and explain "
                      "why the result cannot be accepted.")},
            {"label": "b", "marks": 3, "command_term": "Calculate",
             "text": ("Apply the relativistic velocity composition formula "
                      "to find the speed of the probe relative to the Earth, "
                      "and determine the uncertainty in your answer arising "
                      "from the uncertainty in the spacecraft speed.")},
            {"label": "c", "marks": 3, "command_term": "Show that",
             "text": ("The spacecraft now sends a pulse of light directly "
                      "ahead of itself. Show that the speed of this pulse "
                      "relative to the Earth is $c$, and explain what your "
                      "working demonstrates.")},
            {"label": "d", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the Lorentz factor for the spacecraft, and "
                      "calculate the time interval that an observer on the "
                      "Earth measures while the spacecraft clock advances by "
                      "$1.00$ h.")},
            {"label": "e", "marks": 3, "command_term": "Determine",
             "text": ("Determine the length of the calibration bar as "
                      "measured from the Earth, and explain why each frame "
                      "regards the other's clocks as the ones running "
                      "slow.")},
        ],
        answer=(
            "**Part (a).** Galilean addition gives\n\n"
            "$$v_{\\text{Galilean}} = 0.600c + 0.600c = 1.20c "
            "\\quad\\text{(M1)}.$$\n\n"
            "This cannot be accepted, because the second postulate of special "
            "relativity states that light travels at $c$ in every inertial "
            "frame, and no material object and no signal can exceed $c$ "
            "**(A1)**. A speed greater than $c$ is not a large answer; it is "
            "an excluded one **(AG)**.\n\n"
            "**Part (b).** The relativistic composition rule for two speeds "
            "in the same direction is\n\n"
            "$$u = \\frac{v + w}{1 + vw/c^2} = \\frac{0.600 + 0.600}{1 + "
            "0.600 \\times 0.600} = \\frac{1.200}{1.360} = 0.882c "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "For the uncertainty, differentiate with respect to $v$ holding "
            "$w$ fixed:\n\n"
            "$$\\frac{\\mathrm{d}u}{\\mathrm{d}v} = \\frac{1 - w^2}{(1 + "
            "vw)^2} = \\frac{1 - 0.360}{1.360^2} = 0.346,$$\n\n"
            "so an uncertainty of $0.005c$ in $v$ produces\n\n"
            "$$\\Delta u = 0.346 \\times 0.005c = 0.0017c "
            "\\quad\\text{(M1)(A1)},$$\n\n"
            "and the result is $u = 0.882 \\pm 0.002c$.\n\n"
            "**Part (c).** Put $w = 1$ in the same formula:\n\n"
            "$$u = \\frac{0.600 + 1}{1 + 0.600 \\times 1} = "
            "\\frac{1.600}{1.600} = 1 = c \\quad\\text{(M1)(A1)}.$$\n\n"
            "The working demonstrates that the composition rule is built to "
            "reproduce the second postulate: whatever the speed of the "
            "source, a light signal composed with it still comes out at $c$ "
            "**(AG)**. This is the property the Galilean rule lacks, and it "
            "is the reason the Galilean rule had to be replaced rather than "
            "corrected.\n\n"
            "**Part (d).** The Lorentz factor for the spacecraft is\n\n"
            "$$\\gamma = \\frac{1}{\\sqrt{1 - v^2/c^2}} = "
            "\\frac{1}{\\sqrt{1 - 0.600^2}} = \\frac{1}{\\sqrt{0.640}} = "
            "\\frac{1}{0.800} = 1.25 \\quad\\text{(M1)(A1)}.$$\n\n"
            "The Earth observer measures a longer interval than the "
            "spacecraft clock, because the moving clock runs slow:\n\n"
            "$$\\Delta t = \\gamma \\Delta t_0 = 1.25 \\times 1.00 = "
            "1.25\\,\\mathrm{h} \\quad\\text{(A1)}.$$\n\n"
            "**Part (e).** Lengths along the direction of motion are "
            "contracted, and the proper length is the one measured in the "
            "rest frame of the bar, so\n\n"
            "$$L = \\frac{L_0}{\\gamma} = \\frac{120}{1.25} = "
            "96\\,\\mathrm{m} \\quad\\text{(M1)(A1)}.$$\n\n"
            "Each frame regards the other's clocks as running slow because "
            "the situation is symmetric: the spacecraft is at rest in its own "
            "frame and the Earth moves past it at $0.600c$, so the Earth "
            "clock is the one that the spacecraft sees as dilated **(M1)**. "
            "There is no contradiction, because the two statements are about "
            "different pairs of events, and comparing them requires bringing "
            "the clocks together, which breaks the symmetry **(AG)**."),
        markscheme_notes=(
            "**(a)** (M1) for $1.20c$; (A1) for stating that this exceeds $c$ "
            "and is therefore excluded by the second postulate, or that no "
            "signal or material object can travel faster than light. Accept a "
            "candidate who says the result is impossible without naming the "
            "postulate.\n\n"
            "**(b)** (M1) for the composition formula written down; (A1) for "
            "$0.882c$, accepting $0.88c$; (M1) for differentiating the "
            "formula with respect to $v$; (A1) for $0.0017c$ or $0.002c$, so "
            "that the answer reads $0.882 \\pm 0.002c$. Accept a candidate "
            "who evaluates the formula at $v = 0.605c$ and subtracts, "
            "obtaining $0.0017c$.\n\n"
            "**(c)** (M1) for substituting $w = 1$; (A1) for $c$; (A1) for "
            "the observation that the rule reproduces the second postulate "
            "for any source speed. Do not award the last mark to a candidate "
            "who merely restates the postulate.\n\n"
            "**(d)** (M1) for $\\gamma = 1/\\sqrt{1 - v^2/c^2}$; (A1) for "
            "$1.25$; (A1) for $1.25$ h. Accept $1.3$ h to two significant "
            "figures.\n\n"
            "**(e)** (M1) for $L = L_0/\\gamma$; (A1) for $96$ m; (M1) for "
            "the reciprocity argument, that the Earth is moving in the "
            "spacecraft frame at the same speed; (A1) for the remark that "
            "comparing the clocks requires them to be brought together, which "
            "breaks the symmetry. Do not award the last mark for a bare "
            "statement that both clocks run slow.\n\n"
            "Throughout, accept speeds expressed as decimals or as fractions "
            "of $c$, and accept answers to two or three significant figures."),
        explanation=(
            "The item puts the decoy first and on purpose. Part (a) asks for "
            "the Galilean answer so that the candidate produces it, sees that "
            "it is $1.20c$, and has to say why that is unacceptable before "
            "being given the correct rule. A candidate who is simply told the "
            "composition formula learns a formula; a candidate who is first "
            "asked to break the postulate learns why the postulate needs a "
            "new rule.\n\n"
            "The numbers are chosen so that the arithmetic is trivial and the "
            "structure is not. Both speeds are $0.60c$, the denominator is "
            "$1.36$, the quotient is $0.882c$, and the Lorentz factor is "
            "exactly $1.25$ because $1 - 0.36 = 0.64$ is a perfect square. "
            "Every part can be done without a calculator, which is the point: "
            "the item is testing whether the candidate knows which rule "
            "applies, not whether they can divide.\n\n"
            "Part (c) is the one that carries the most understanding. Putting "
            "$w = 1$ into the composition rule and getting exactly $c$ back "
            "is not a coincidence to be noted and forgotten; it is the design "
            "requirement the rule was built to meet. A candidate who sees "
            "that has understood what the second postulate actually demands.\n\n"
            "Part (e) closes the item on the point that troubles candidates "
            "most, which is the apparent paradox of mutual time dilation. The "
            "answer is not that one frame is privileged but that the two "
            "statements are about different pairs of events, and that any "
            "attempt to bring the clocks together to settle the matter "
            "destroys the symmetry that produced the puzzle in the first "
            "place.\n\n"
            "The figure is careful about frames. It labels each speed with the "
            "frame it is measured in and shows the unknown as a separate "
            "dashed arrow, because the commonest error in this topic is not "
            "arithmetic but treating two speeds measured in different frames "
            "as though they were measured in the same one."),
        provenance=L.prov(
            "original",
            "Written for this bank. Both speeds were set to 0.600c so that "
            "the Lorentz factor is exactly 1.25 and the composition has "
            "denominator 1.36.",
            "Not applicable: this is an original item."),
        verification={
            "method": ("the Galilean sum is cross-checked as exceeding the "
                       "speed of light, the relativistic sum as the exact "
                       "fraction fifteen seventeenths, the light signal as "
                       "returning exactly c under the same formula, and the "
                       "length contraction as the reciprocal of the time "
                       "dilation factor"),
            "assertions": [
                "abs(0.600 + 0.600 - 1.2) < 1e-12",
                "abs((0.600 + 0.600)/(1 + 0.600*0.600) - 0.8823529411764707) < 1e-12",
                "abs((0.600 + 0.600)/(1 + 0.600*0.600) - 15.0/17.0) < 1e-12",
                "abs(1.0/(1 - 0.600**2)**0.5 - 1.25) < 1e-12",
                "abs((0.600 + 1)/(1 + 0.600*1) - 1) < 1e-12",
                "abs(120.0/1.25 - 96) < 1e-12",
                "abs((1 - 0.600**2)/(1 + 0.600*0.600)**2 - 0.3460207612456748) < 1e-12",
                "abs((1 - 0.600**2)/(1 + 0.600*0.600)**2*0.005 - 0.0017301) < 1e-7",
                "abs((0.605 + 0.600)/(1 + 0.605*0.600) - (0.600 + 0.600)/(1 + 0.600*0.600) - 0.0017263) < 1e-6",
                "1.2 > 1 and (0.600 + 0.600)/(1 + 0.600*0.600) < 1",
                "abs(1 - 0.600**2 - 0.64) < 1e-12",
                "abs(1.25*1.00 - 1.25) < 1e-12",
                "abs(1.25*96.0 - 120) < 1e-12",
                "abs(0.8823529411764707*1.36 - 1.2) < 1e-12",
                "abs((0.600 + 0.600)/(1 + 0.600*0.600) - 1.2/1.36) < 1e-12",
            ],
            "solution_skeleton": [
                "add the two speeds in the Galilean way and identify the excluded result",
                "state the relativistic composition rule for collinear speeds",
                "evaluate the denominator from the product of the two speed fractions",
                "differentiate the composition rule with respect to the uncertain speed",
                "evaluate the Lorentz factor from the spacecraft speed alone",
                "divide the proper length by the Lorentz factor for the contracted length",
            ],
        },
    )
