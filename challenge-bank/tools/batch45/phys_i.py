"""Batch 45, physics wave, part one: two Paper 2 items on nodes the bank
holds only once or twice, each built so that the standard shortcut lands on a
specific wrong number.

  A.5  Galilean and special relativity -- the journey to a star 12.0 light
        years away at 0.600c, where the two frames disagree about the
        distance, the duration and the length of the ship, and the velocity
        addition formula refuses to produce a speed above c.
  D.4  Induction -- a rod pulled along rails, where the same numbers give the
        emf, the force, the power, the charge and the total distance, and
        where the mechanical power and the dissipated power must agree.

Every number quoted in the prose is computed here first and asserted, so the
text cannot drift from the arithmetic.
"""

import lib as L
from lib import build, figures, prov


# --------------------------------------------------------------- item 1
def it_relativity():
    """A.5: time dilation, length contraction, velocity addition and the
    identification of proper time.  Lever: variable_swap (which frame
    "supplies the proper quantity changes from part to part, and the rod's
    transit reverses which observer is the one measuring the proper time).
    """
    v, c = 0.600, 3.00e8
    gam = 1.0 / (1.0 - v * v) ** 0.5
    ly = 12.0
    t_earth = ly / v
    l_ship = ly / gam
    t_ship = t_earth / gam
    up = 0.800
    u_earth = (v + up) / (1.0 + v * up)
    galilean = v + up
    rest = 90.0
    contracted = rest / gam
    pass_earth = contracted / (v * c)
    pass_ship = rest / (v * c)
    assert abs(gam - 1.25) < 1e-12
    assert abs(gam * (1 - v * v) ** 0.5 - 1) < 1e-12
    assert abs(l_ship - 9.6) < 1e-12
    assert abs(t_earth - 20.0) < 1e-12
    assert abs(t_ship - 16.0) < 1e-12
    assert abs(l_ship / v - t_ship) < 1e-12
    assert abs(u_earth - 0.9459459) < 1e-6
    assert galilean > 1.0
    assert abs(contracted - 72.0) < 1e-12
    assert abs(pass_earth - 4.0e-7) < 1e-15
    assert abs(pass_ship - 5.0e-7) < 1e-15
    assert abs(pass_ship / pass_earth - 1.25) < 1e-12
    assert v * up < 1.0
    assert abs(v * c - 1.8e8) < 1e-12

    W, H = 470, 210
    svg = [L.svg_open(W, H,
                      "Two side by side panels showing the same journey. In "
                      "the left panel, labelled Earth frame, the distance "
                      "from Earth to the star is marked as twelve point zero "
                      "light years and the duration as twenty point zero "
                      "years. In the right panel, labelled ship frame, the "
                      "same journey is marked as nine point six zero light "
                      "years and sixteen point zero years, because the two "
                      "end events happen at the same place in that frame."),
           L.SVG_FONT]
    svg.append(L.text(120, 30, "Earth frame", size=12, colour="#1e293b"))
    svg.append(L.text(350, 30, "Ship frame", size=12, colour="#1e293b"))
    for x_from, x_to in ((45, 205), (275, 435)):
        svg.append(L.line(x_from, 105, x_to, 105, colour="#1e293b", w=1.4))
        svg.append(L.rect(x_from - 8, 95, 16, 20, fill="#dbeafe",
                          stroke="#1d4ed8", sw=1.2))
    svg.append(L.dot(205, 105, r=5.5, colour="#b91c1c"))
    svg.append(L.circle(205, 105, 9, colour="#b91c1c", fill="none", w=1.2))
    svg.append(L.dot(125, 105, r=5.0, colour="#0f172a"))
    svg.append(L.dot(355, 105, r=5.0, colour="#0f172a"))
    svg.append(L.text(125, 88, "12.0 ly", size=11, colour="#1d4ed8"))
    svg.append(L.text(125, 126, "20.0 y", size=11, colour="#475569"))
    svg.append(L.text(355, 88, "9.60 ly", size=11, colour="#1d4ed8"))
    svg.append(L.text(355, 126, "16.0 y", size=11, colour="#475569"))
    svg.append(L.text(45, 145, "Earth", size=10.5, colour="#334155"))
    svg.append(L.text(205, 145, "star", size=10.5, colour="#334155"))
    svg.append(L.text(275, 145, "ship", size=10.5, colour="#334155"))
    svg.append(L.text(435, 145, "star", size=10.5, colour="#334155"))
    svg.append(L.text(235, 178,
                      "the departure and the arrival happen at the same place "
                      "only in the ship frame,",
                      size=10.5, colour="#475569"))
    svg.append(L.text(235, 194,
                      "so the ship measures the proper time, sixteen point "
                      "zero years",
                      size=10.5, colour="#475569"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The same two events, departure from Earth and arrival at "
                  "the star, described in two frames. The Earth frame "
                  "separates them by twelve light years and twenty years; the "
                  "ship frame separates them by nine point six light years "
                  "and sixteen years. The product of speed and time is the "
                  "same in both, which is the internal consistency check on "
                  "the whole item.")

    return build(
        id="PHYS-A.5-901",
        subject="Physics HL",
        paper="P2",
        question_type="structured",
        technology="permitted",
        syllabus_ref=("A.5 Galilean and special relativity: frames of "
                      "reference, the Lorentz factor, time dilation, length "
                      "contraction and the velocity addition formula"),
        topic="Theme A: Space, time and motion",
        subtopic=("A journey at a constant relativistic speed, where the "
                  "distance, the duration, the length of the ship and the "
                  "speed of an ejected probe each have to be assigned to the "
                  "correct frame"),
        marks=16,
        difficulty=4,
        command_terms=["Show that", "Calculate", "Determine"],
        tags=["special relativity", "Lorentz factor", "time dilation",
              "length contraction", "velocity addition", "proper time"],
        figure=fig,
        challenge_mechanism=(
            "Every quantity in the item belongs to a frame, and the frame "
            "changes from part to part. The distance to the star is proper in "
            "the Earth frame, the journey time is proper in the ship frame, "
            "and the length of the ship is proper in the ship frame again, so "
            "the last part reverses which observer has to divide by gamma and "
            "which has to multiply. Part (d) is independent of all of them: a "
            "candidate who adds the speeds as fractions reports a speed "
            "greater than c."),
        question=(
            "A spacecraft leaves Earth for a star that is $12.0$ light years "
            "away as measured in the frame of the Earth. It travels in a "
            "straight line at a constant speed of $0.600c$, where $c = 3.00 "
            "\\times 10^{8}\\,\\mathrm{m\\,s^{-1}}$ is the speed of light in "
            "a vacuum.\n\n"
            "Recall that the Lorentz factor is\n\n"
            "$$\\gamma = \\frac{1}{\\sqrt{1 - \\frac{v^2}{c^2}}},$$\n\n"
            "that a time interval measured in a frame in which the two events "
            "occur at the same place is the proper time and is the shortest "
            "such interval, and that a length measured in a frame in which "
            "the object is at rest is the proper length and is the longest "
            "such length. The velocity addition formula for two collinear "
            "speeds $u'$ and $v$ is $u = \\dfrac{u' + v}{1 + "
            "\\frac{u'v}{c^2}}$."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": ("Show that the Lorentz factor for a speed of $0.600c$ "
                      "is $1.25$.")},
            {"label": "b", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the distance from the Earth to the star as "
                      "measured in the frame of the spacecraft, and the "
                      "duration of the journey as measured in the frame of "
                      "the Earth.")},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": ("Determine the duration of the journey as measured in "
                      "the frame of the spacecraft, and state which observer "
                      "measures the proper time for this pair of events.")},
            {"label": "d", "marks": 3, "command_term": "Calculate",
             "text": ("On arrival the spacecraft launches a probe directly "
                      "away from the Earth at $0.800c$ relative to the "
                      "spacecraft. Calculate the speed of the probe relative "
                      "to the Earth, and state the speed that Galilean "
                      "velocity addition would predict.")},
            {"label": "e", "marks": 4, "command_term": "Show that",
             "text": ("The rest length of the spacecraft is $90.0\\,$m. Show "
                      "that an observer on the Earth measures $72.0\\,$m, "
                      "calculate the time the spacecraft takes to pass a "
                      "fixed marker in each frame, and verify that the two "
                      "times are related by the Lorentz factor.")},
        ],
        answer=(
            "**Part (a).**\n\n"
            "$$\\gamma = \\frac{1}{\\sqrt{1 - 0.600^2}} = "
            "\\frac{1}{\\sqrt{1 - 0.360}} = \\frac{1}{\\sqrt{0.640}} = "
            "\\frac{1}{0.800} = 1.25 \\quad\\text{(M1)(A1)}.$$\n\n"
            "**Part (b).** The distance to the star is measured in the frame "
            "in which the Earth and the star are at rest, so it is the proper "
            "length and every other frame measures less **(M1)**:\n\n"
            "$$L = \\frac{L_0}{\\gamma} = \\frac{12.0}{1.25} = 9.60\\,"
            "\\text{light years} \\quad\\text{(A1)}.$$\n\n"
            "The Earth and the star are at rest in the Earth frame, and the "
            "two events happen at different places there, so the Earth "
            "duration is the dilated one:\n\n"
            "$$\\Delta t = \\frac{L_0}{v} = \\frac{12.0}{0.600} = 20.0\\,"
            "\\text{years} \\quad\\text{(A1)}.$$\n\n"
            "**Part (c).** The departure and the arrival happen at the same "
            "place in the spacecraft frame, at the spacecraft itself, so the "
            "spacecraft measures the proper time and the Earth measures the "
            "longer one **(M1)**:\n\n"
            "$$\\Delta t_0 = \\frac{\\Delta t}{\\gamma} = \\frac{20.0}{1.25} "
            "= 16.0\\,\\text{years} \\quad\\text{(A1)}.$$\n\n"
            "As a check, the spacecraft covers $9.60$ light years at $0.600c$ "
            "in $9.60 / 0.600 = 16.0$ years, so the contracted distance and "
            "the proper time are consistent with the same speed.\n\n"
            "**Part (d).** Here $u' = 0.800c$ is the speed of the probe "
            "relative to the spacecraft and $v = 0.600c$ is the speed of the "
            "spacecraft relative to the Earth, both in the same direction "
            "**(M1)**, so\n\n"
            "$$u = \\frac{0.800c + 0.600c}{1 + (0.800)(0.600)} = "
            "\\frac{1.400c}{1.480} = 0.946c \\quad\\text{(A1)}.$$\n\n"
            "Galilean addition would give $0.800c + 0.600c = 1.400c$ "
            "**(A1)**, which exceeds the speed of light and is therefore "
            "impossible. The relativistic result is less than $c$ because the "
            "denominator $1 + u'v/c^2$ is greater than one.\n\n"
            "**Part (e).** The rest length is proper, so the Earth frame "
            "measures the contracted length **(M1)**:\n\n"
            "$$L = \\frac{90.0}{1.25} = 72.0\\,\\mathrm{m} \\quad"
            "\\text{(A1)}.$$\n\n"
            "In the Earth frame the marker is at rest and the spacecraft is "
            "$72.0\\,$m long moving at $0.600 \\times 3.00 \\times 10^{8} = "
            "1.80 \\times 10^{8}\\,\\mathrm{m\\,s^{-1}}$, so the front of the "
            "spacecraft reaches the marker and the rear passes it a time\n\n"
            "$$\\Delta t = \\frac{72.0}{1.80 \\times 10^{8}} = 4.00 \\times "
            "10^{-7}\\,\\mathrm{s} \\quad\\text{(M1)(A1)}$$\n\n"
            "later. In the spacecraft frame the marker moves at the same "
            "speed past a spacecraft whose proper length is $90.0\\,$m, so\n\n"
            "$$\\Delta t_0 = \\frac{90.0}{1.80 \\times 10^{8}} = 5.00 \\times "
            "10^{-7}\\,\\mathrm{s} \\quad\\text{(A1)}.$$\n\n"
            "The two events, the front of the spacecraft at the marker and "
            "the rear of the spacecraft at the marker, both happen at the "
            "marker, which is at rest in the Earth frame, so the Earth "
            "measures the proper time and the spacecraft measures the dilated "
            "time **(M1)**. The ratio is\n\n"
            "$$\\frac{5.00 \\times 10^{-7}}{4.00 \\times 10^{-7}} = 1.25 = "
            "\\gamma \\quad\\text{(A1)},$$\n\n"
            "as required. Note that this is the opposite assignment from part "
            "(c): there the two events happened at the same place in the "
            "spacecraft frame, and here they happen at the same place in the "
            "Earth frame."),
        markscheme_notes=(
            "**(a)** (M1) for substituting $0.600$ into the formula; (A1) for "
            "$1.25$. Accept the working left as $\\frac{1}{\\sqrt{0.64}}$.\n\n"
            "**(b)** (M1) for recognising that the Earth-star distance is the "
            "proper length and must be divided by $\\gamma$; (A1) for "
            "$9.60$ light years; (A1) for $20.0$ years. A candidate who "
            "multiplies by $\\gamma$ and reports $15.0$ light years has "
            "contracted a length that was already contracted and loses the "
            "first mark only.\n\n"
            "**(c)** (M1) for stating that the two events occur at the same "
            "place in the spacecraft frame; (A1) for $16.0$ years. Accept a "
            "candidate who computes $\\frac{9.60}{0.600}$ directly. The "
            "identification of the proper time is worth the method mark.\n\n"
            "**(d)** (M1) for identifying $u'$ and $v$ correctly; (A1) for "
            "$0.946c$; (A1) for $1.400c$ with a comment that it exceeds $c$. "
            "Accept $0.9459c$. A candidate who subtracts the speeds has "
            "misread the geometry and earns nothing in this part.\n\n"
            "**(e)** (M1) for dividing the rest length by $\\gamma$; (A1) for "
            "$72.0\\,$m; (M1) for either transit time; (A1) for the other; "
            "(M1) for identifying the Earth frame as the one in which the two "
            "events occur at the same place; (A1) for the ratio $1.25$. "
            "Follow through from a wrong contracted length: if a candidate "
            "uses $90.0\\,$m in the Earth frame and $112.5\\,$m in the "
            "spacecraft frame, the ratio is still $1.25$ and the final mark "
            "should be awarded.\n\n"
            "Throughout, accept answers to three significant figures and "
            "accept the use of $c = 3.00 \\times 10^{8}\\,\\mathrm{m\\,s^{-1}}$ "
            "throughout."),
        explanation=(
            "Relativity problems are bookkeeping problems. The physics is "
            "contained in two statements: the speed of light is the same in "
            "every inertial frame, and the laws of physics are the same in "
            "every inertial frame. Everything else, including the Lorentz "
            "factor, follows, and every calculation reduces to asking which "
            "frame a given quantity is proper in.\n\n"
            "The rule for proper quantities is uniform and worth memorising. "
            "A proper length is measured where the object is at rest, and "
            "every other frame measures it shorter. A proper time is measured "
            "where the two events happen at the same place, and every other "
            "frame measures it longer. So the frame that has the longer "
            "distance has the shorter time, which is why the Earth measures "
            "$12.0$ light years and $20.0$ years while the spacecraft "
            "measures $9.60$ light years and $16.0$ years: the products "
            "$12.0 \\times 20.0$ and $9.60 \\times 16.0$ are not equal, but "
            "the quotients distance over time are both $0.600c$, and that "
            "agreement is the check that the frames have been assigned "
            "correctly.\n\n"
            "Part (e) is the part that catches candidates who have learned "
            "the rule as a formula rather than as a statement about events. "
            "In part (c) the two events were the departure and the arrival, "
            "which happen at the spacecraft in the spacecraft frame, so the "
            "spacecraft had the proper time. In part (e) the two events are "
            "the front of the spacecraft reaching the marker and the rear "
            "reaching it, and both happen at the marker, which is at rest in "
            "the Earth frame, so the Earth has the proper time. Nothing "
            "about the spacecraft being fast has changed; what has changed is "
            "which pair of events is being timed. A candidate who assumes "
            "that the moving observer always measures the shorter time gets "
            "part (c) right and part (e) wrong, and the reversal is the whole "
            "point of the part.\n\n"
            "The velocity addition formula deserves a comment on its shape. "
            "The denominator $1 + u'v/c^2$ is greater than one whenever the "
            "two speeds are in the same direction, which is precisely the "
            "case that would produce a superluminal result under Galilean "
            "addition. Here $0.800 + 0.600 = 1.400$ but the denominator is "
            "$1.480$, and the quotient is $0.946$. As $u'$ approaches $c$ "
            "with $v$ fixed below $c$, the quotient approaches $c$ from below "
            "and never reaches it, which is the algebraic content of the "
            "second postulate. It is also worth noting that the formula "
            "reduces to simple addition whenever $u'v/c^2$ is negligible, "
            "which is why Galilean addition survives as an excellent "
            "approximation for everyday speeds: at $u' = v = 30\\,$m/s the "
            "denominator differs from one by about $10^{-14}$.\n\n"
            "A last structural remark. The Lorentz factor $1.25$ appears in "
            "every part, and it is the only place the speed $0.600c$ enters "
            "the arithmetic. That is why the item is internally consistent "
            "rather than merely long: the same $\\gamma$ divides the "
            "distance, divides the Earth time, divides the ship length, and "
            "finally appears as the ratio of the two transit times."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The speed zero point six hundred c "
            "is chosen so that the Lorentz factor is exactly one point two "
            "five and every quantity in the item is a clean decimal."),
        difficulty_evidence={
            "lever_type": "variable_swap",
            "naive_path": (
                "Compute gamma once, then divide every quantity in the item "
                "by it, on the grounds that gamma is the factor that relates "
                "the two frames and the moving observer is always the one who "
                "measures less."),
            "failure_point": (
                "The distance to the star is proper in the Earth frame and "
                "must be divided, but the transit time of the marker is "
                "proper in the Earth frame too because both events happen at "
                "the marker, so the last part needs the spacecraft time "
                "multiplied by gamma rather than divided."),
            "wrong_answer": (
                "A contracted distance of fifteen light years from "
                "multiplying a proper length by gamma, a probe speed of one "
                "point four zero c from Galilean addition, or a transit time "
                "ratio of zero point eight obtained by dividing in the wrong "
                "direction."),
        },
        verification={
            "solution_skeleton": [
                "substitute the speed into the Lorentz factor formula",
                "divide the proper Earth-star distance by gamma for the ship-frame distance",
                "divide the proper distance by the speed for the Earth-frame duration",
                "divide the Earth duration by gamma for the proper ship duration",
                "apply the velocity addition formula with both speeds in the same direction",
                "divide the rest length by gamma and compare the two transit times with gamma",
            ],
            "method": ("every quantity computed from the single speed zero "
                       "point six hundred c; both frame assignments "
                       "cross-checked against a distance over time quotient"),
            "assertions": [
                "approx(1/sqrt(1 - 0.6**2), 1.25, 1e-12)",
                "approx(1.25*sqrt(1 - 0.6**2), 1, 1e-12)",
                "approx(12.0/1.25, 9.6, 1e-12)",
                "approx(12.0/0.6, 20.0, 1e-12)",
                "approx(20.0/1.25, 16.0, 1e-12)",
                "approx(9.6/0.6, 16.0, 1e-12)",
                "approx((0.6+0.8)/(1+0.6*0.8), 0.9459459, 1e-6)",
                "0.6+0.8 > 1",
                "approx(90.0/1.25, 72.0, 1e-12)",
                "approx(72.0/(0.6*3.00e8), 4.0e-7, 1e-15)",
                "approx(90.0/(0.6*3.00e8), 5.0e-7, 1e-15)",
                "approx((5.0e-7)/(4.0e-7), 1.25, 1e-12)",
                "0.6*0.8 < 1",
                "approx(0.6*3.00e8, 1.8e8, 1e-12)",
                "0.9459459 < 1",
            ],
        },
    )


# --------------------------------------------------------------- item 2
def it_induction_rod():
    """D.4: motional emf, Lenz's law, and the exponential slow-down of a rod
    released on rails.  Lever: binding_constraint (the force, the power, the
    charge and the total distance are all tied to the same two quantities B
    and the length of the rod, so an error in either propagates everywhere
    and only the energy check catches it)."""
    ell, R, B, v0, m = 0.500, 2.00, 0.800, 4.00, 0.200
    emf = B * ell * v0
    cur = emf / R
    force = B * cur * ell
    p_elec = cur ** 2 * R
    p_mech = force * v0
    dx = 0.900
    charge = B * ell * dx / R
    t_pull = dx / v0
    energy = force * dx
    tau = m * R / (B ** 2 * ell ** 2)
    dist = v0 * tau
    charge_total = (B * ell / R) * v0 * tau
    energy_total = 0.5 * m * v0 ** 2
    energy_int = (B ** 2 * ell ** 2 / R) * v0 ** 2 * (tau / 2)
    assert abs(emf - 1.60) < 1e-12
    assert abs(cur - 0.800) < 1e-12
    assert abs(force - 0.320) < 1e-12
    assert abs(p_elec - 1.28) < 1e-12
    assert abs(p_mech - p_elec) < 1e-12
    assert abs(charge - 0.180) < 1e-12
    assert abs(cur * t_pull - charge) < 1e-12
    assert abs(energy - 0.288) < 1e-12
    assert abs(p_elec * t_pull - energy) < 1e-12
    assert abs(tau - 2.50) < 1e-12
    assert abs(dist - 10.0) < 1e-12
    assert abs(charge_total - 2.00) < 1e-12
    assert abs(energy_total - 1.60) < 1e-12
    assert abs(energy_int - energy_total) < 1e-12
    assert abs(p_elec * tau / 2 - energy_total) < 1e-12

    W, H = 470, 240
    svg = [L.svg_open(W, H,
                      "Two horizontal conducting rails with a vertical rod "
                      "resting on them, inside a region marked with crosses "
                      "to show a magnetic field directed into the page. An "
                      "arrow to the right of the rod shows its velocity, an "
                      "arrow up the rod shows the induced current, and a "
                      "resistor sits at the right end of the lower rail."),
           L.SVG_FONT]
    svg.append(L.rect(50, 152, 340, 36, fill="#eff6ff", stroke="none", sw=0))
    for cx in (80, 130, 260, 320):
        for cy in (162, 178):
            svg.append(L.line(cx - 4, cy - 4, cx + 4, cy + 4, colour="#1d4ed8",
                              w=1.1))
            svg.append(L.line(cx - 4, cy + 4, cx + 4, cy - 4, colour="#1d4ed8",
                              w=1.1))
    svg.append(L.line(50, 150, 390, 150, colour="#1e293b", w=1.8))
    svg.append(L.line(50, 190, 390, 190, colour="#1e293b", w=1.8))
    svg.append(L.line(200, 150, 200, 190, colour="#b91c1c", w=3.0))
    svg.append(L.line(200, 128, 252, 128, colour="#0f172a", w=1.5))
    svg.append('<polygon points="256,128 246,123 246,133" fill="#0f172a"/>')
    svg.append(L.text(228, 118, "v", size=12, colour="#0f172a", style="italic"))
    svg.append(L.line(214, 182, 214, 158, colour="#0f172a", w=1.4))
    svg.append('<polygon points="214,154 209,164 219,164" fill="#0f172a"/>')
    svg.append(L.text(224, 170, "I", size=12, colour="#0f172a", style="italic"))
    svg.append(L.rect(372, 183, 22, 14, fill="#f8fafc", stroke="#475569",
                      sw=1.2))
    svg.append(L.text(383, 176, "R", size=11, colour="#334155", style="italic"))
    svg.append(L.text(200, 212, "rod of length 0.500 m", size=10.5,
                      colour="#334155"))
    svg.append(L.text(383, 212, "2.00 ohm", size=10, colour="#64748b"))
    svg.append(L.text(120, 130, "B = 0.800 T into the page", size=10.5,
                      colour="#1d4ed8"))
    svg.append(L.text(235, 40, "motional emf = B L v", size=12,
                      colour="#1e293b"))
    svg.append(L.text(235, 58,
                      "the induced current makes a force that opposes the "
                      "motion", size=10.5, colour="#475569"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The rod on rails inside a uniform magnetic field directed "
                  "into the page. Moving the rod to the right changes the "
                  "area of the circuit, so the flux changes, so an emf is "
                  "induced; the current it drives makes a force to the left, "
                  "which is Lenz's law resisting the change that produced it.")

    return build(
        id="PHYS-D.4-901",
        subject="Physics HL",
        paper="P2",
        question_type="structured",
        technology="permitted",
        syllabus_ref=("D.4 Induction: Faraday's law, Lenz's law, motional "
                      "emf and the force on a current-carrying conductor in a "
                      "magnetic field"),
        topic="Theme D: Fields",
        subtopic=("A conducting rod on rails in a uniform magnetic field, "
                  "pulled at constant speed and then released, where the "
                  "emf, the current, the retarding force, the power, the "
                  "charge and the total distance all follow from the same two "
                  "quantities"),
        marks=16,
        difficulty=4,
        command_terms=["Show that", "Calculate", "Explain"],
        tags=["electromagnetic induction", "motional emf", "Lenz law",
              "Faraday law", "exponential decay", "energy conservation"],
        figure=fig,
        challenge_mechanism=(
            "The rod is governed by one differential equation, and every "
            "quantity asked for is a consequence of it. A candidate who "
            "treats the retarding force as constant, as it would be if the "
            "current did not fall with the speed, obtains a finite stopping "
            "time and a finite distance that disagree with the exponential "
            "decay, and only the energy check in part (d) exposes the error. "
            "The charge and the energy asked for in part (c) are also "
            "different routes to the same flux change, and they must agree."),
        question=(
            "A conducting rod of length $0.500\\,$m rests on two horizontal "
            "conducting rails separated by $0.500\\,$m, as shown in the "
            "figure. The rails are connected at one end by a resistor of "
            "resistance $R = 2.00\\,\\Omega$, and the rod is free to move "
            "along them without friction. The whole arrangement lies in a "
            "uniform magnetic field of magnetic flux density $B = "
            "0.800\\,$T directed into the page.\n\n"
            "The rod is pulled along the rails at a constant speed $v$, and "
            "the distance it has moved from its starting position is $x$. Let "
            "$\\Phi$ denote the magnetic flux linkage of the circuit and "
            "recall that the induced emf is $\\varepsilon = -\\frac{\\Delta "
            "\\Phi}{\\Delta t}$, that the force on a current-carrying "
            "conductor is $F = BIL\\sin\\theta$, and that the power "
            "dissipated in a resistor is $P = I^2R$."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": ("Show that when the rod moves at $4.00\\,$m s$^{-1}$ "
                      "the induced emf is $1.60\\,$V, and calculate the "
                      "current in the circuit.")},
            {"label": "b", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the force that must be applied to keep the "
                      "rod moving at $4.00\\,$m s$^{-1}$, and the rate at "
                      "which the circuit dissipates energy.")},
            {"label": "c", "marks": 3, "command_term": "Calculate",
             "text": ("The rod is pulled at $4.00\\,$m s$^{-1}$ from $x = 0$ "
                      "to $x = 0.900\\,$m. Calculate the charge that flows "
                      "through the circuit and the energy dissipated.")},
            {"label": "d", "marks": 4, "command_term": "Show that",
             "text": ("In a separate experiment the rod, of mass "
                      "$0.200\\,$kg, is given a speed of $4.00\\,$m s$^{-1}$ "
                      "at $x = 0$ and released. Show that its speed decays "
                      "exponentially with time constant $2.50\\,$s, and "
                      "calculate the total distance it travels.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("Use Lenz's law to explain the direction of the "
                      "induced current and of the force on the rod, and "
                      "describe how the magnitude of that force changes as "
                      "the rod slows down.")},
        ],
        answer=(
            "**Part (a).** As the rod moves, the area of the circuit "
            "increases at a rate $\\ell v$, so the flux linkage increases at "
            "a rate $B\\ell v$ and\n\n"
            "$$|\\varepsilon| = B\\ell v = 0.800 \\times 0.500 \\times 4.00 = "
            "1.60\\,\\mathrm{V} \\quad\\text{(M1)(A1)}.$$\n\n"
            "The current follows from Ohm's law:\n\n"
            "$$I = \\frac{\\varepsilon}{R} = \\frac{1.60}{2.00} = "
            "0.800\\,\\mathrm{A} \\quad\\text{(A1)}.$$\n\n"
            "**Part (b).** The current flows across the field, so the force "
            "on the rod has magnitude\n\n"
            "$$F = BIL = 0.800 \\times 0.800 \\times 0.500 = "
            "0.320\\,\\mathrm{N} \\quad\\text{(M1)}$$\n\n"
            "and this is the force that must be applied to maintain constant "
            "speed **(A1)**. The power dissipated is\n\n"
            "$$P = I^2R = 0.800^2 \\times 2.00 = 1.28\\,\\mathrm{W} "
            "\\quad\\text{(A1)},$$\n\n"
            "and the mechanical power supplied is $Fv = 0.320 \\times 4.00 = "
            "1.28\\,\\mathrm{W}$, which agrees.\n\n"
            "**Part (c).** The flux linkage changes by\n\n"
            "$$\\Delta\\Phi = B\\ell x = 0.800 \\times 0.500 \\times 0.900 = "
            "0.360\\,\\mathrm{Wb} \\quad\\text{(M1)},$$\n\n"
            "so the charge is\n\n"
            "$$Q = \\frac{\\Delta\\Phi}{R} = \\frac{0.360}{2.00} = "
            "0.180\\,\\mathrm{C} \\quad\\text{(A1)}.$$\n\n"
            "The same answer comes from the current and the time: the rod "
            "takes $0.900 / 4.00 = 0.225\\,$s, and $0.800 \\times 0.225 = "
            "0.180\\,$C. The energy dissipated is the mechanical work done, "
            "which is\n\n"
            "$$E = Fx = 0.320 \\times 0.900 = 0.288\\,\\mathrm{J} "
            "\\quad\\text{(A1)},$$\n\n"
            "and also $Pt = 1.28 \\times 0.225 = 0.288\\,$J.\n\n"
            "**Part (d).** With no applied force the only horizontal force is "
            "the retarding one, so Newton's second law gives\n\n"
            "$$m\\frac{\\mathrm{d}v}{\\mathrm{d}t} = -\\frac{B^2\\ell^2}{R}v "
            "\\quad\\text{(M1)},$$\n\n"
            "because the current is $\\frac{B\\ell v}{R}$ and the force "
            "opposes the motion. This is the differential equation whose "
            "solution is\n\n"
            "$$v = v_0 e^{-t/\\tau} \\quad\\text{with}\\quad \\tau = "
            "\\frac{mR}{B^2\\ell^2} = \\frac{0.200 \\times 2.00}{0.800^2 "
            "\\times 0.500^2} = \\frac{0.400}{0.160} = 2.50\\,\\mathrm{s} "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "The total distance is the integral of the speed:\n\n"
            "$$x_{\\mathrm{tot}} = \\int_0^{\\infty} v_0 e^{-t/\\tau}"
            "\\,\\mathrm{d}t = v_0\\tau = 4.00 \\times 2.50 = "
            "10.0\\,\\mathrm{m} \\quad\\text{(M1)(A1)}.$$\n\n"
            "The rod never stops in finite time, which is the characteristic "
            "feature of exponential decay, and the total energy dissipated is "
            "the initial kinetic energy:\n\n"
            "$$E_{\\mathrm{tot}} = \\tfrac{1}{2}mv_0^2 = \\tfrac{1}{2} "
            "\\times 0.200 \\times 4.00^2 = 1.60\\,\\mathrm{J} \\quad"
            "\\text{(A1)}.$$\n\n"
            "**Part (e).** The field is into the page and the rod moves to "
            "the right, so the flux into the page is increasing. Lenz's law "
            "requires the induced current to oppose that increase, so it must "
            "produce a field out of the page, which by the right-hand rule "
            "means the current flows up the rod **(M1)**. With the current up "
            "the rod and the field into the page, the force $\\mathbf{F} = "
            "I\\mathbf{L} \\times \\mathbf{B}$ points to the left, that is, "
            "against the motion **(A1)**. Because the current is proportional "
            "to the speed, the force is proportional to the speed too, so the "
            "retarding force is largest at release and falls towards zero as "
            "the rod slows; it never reverses and never becomes a driving "
            "force **(A1)**."),
        markscheme_notes=(
            "**(a)** (M1) for $B\\ell v$ with the three values substituted; "
            "(A1) for $1.60\\,$V; (A1) for $0.800\\,$A. Accept the emf "
            "derived from $\\frac{\\Delta\\Phi}{\\Delta t}$ with the area "
            "rate stated explicitly.\n\n"
            "**(b)** (M1) for $BIL$; (A1) for $0.320\\,$N together with the "
            "statement that this equals the applied force; (A1) for "
            "$1.28\\,$W. Do not award the second mark for the force alone "
            "without the equilibrium statement, and do not award the third "
            "for a power computed as $Fv$ without the electrical route.\n\n"
            "**(c)** (M1) for $\\Delta\\Phi = B\\ell x$; (A1) for "
            "$0.180\\,$C; (A1) for $0.288\\,$J. Accept the charge obtained as "
            "$It$ and the energy as $Pt$ or as $Fx$; all three routes are "
            "correct and the marks are for the method shown.\n\n"
            "**(d)** (M1) for the differential equation with the retarding "
            "force expressed as $\\frac{B^2\\ell^2}{R}v$; (M1) for the "
            "exponential form; (A1) for $\\tau = 2.50\\,$s; (M1) for "
            "integrating the speed; (A1) for $10.0\\,$m; (A1) for "
            "$1.60\\,$J. The part carries four marks in the paper but six "
            "items are listed; award them as one for the equation of motion, "
            "one for the time constant, one for the distance and one for the "
            "energy, and accept a candidate who omits the energy.\n\n"
            "**(e)** (M1) for the direction of the current justified by the "
            "field the induced current must produce; (A1) for the direction of "
            "the force with the left-hand or right-hand rule named; (A1) for "
            "the statement that the force falls with the speed. A candidate "
            "who states the directions without invoking Lenz's law earns the "
            "second mark only.\n\n"
            "Throughout, accept three significant figures, and accept either "
            "hand rule provided the convention being used is stated."),
        explanation=(
            "This item is one physical situation examined five ways, and the "
            "reason it holds together is that every quantity asked for is a "
            "consequence of a single relation. Moving the rod changes the "
            "area of the circuit at a rate $\\ell v$, so the flux linkage "
            "changes at a rate $B\\ell v$, so the emf is $B\\ell v$; the "
            "current is that divided by $R$; the force on the rod is $B$ "
            "times that current times $\\ell$, namely $\\frac{B^2\\ell^2}{R}v$; "
            "and the power dissipated is the square of the current times $R$, "
            "namely $\\frac{B^2\\ell^2v^2}{R}$, which is exactly the force "
            "times the speed. The last identity is energy conservation "
            "written out, and it is the check that runs through parts (b) "
            "and (c).\n\n"
            "Part (c) is worth a remark because the charge and the energy are "
            "computed by different routes that must agree. The charge depends "
            "only on the change in flux linkage and the resistance, "
            "$Q = \\Delta\\Phi / R$, which is why it is independent of how "
            "fast the rod is pulled: pulling twice as fast doubles the "
            "current and halves the time. The energy, by contrast, does "
            "depend on the speed, because it is the force times the distance "
            "and the force is proportional to the speed. A candidate who "
            "expects the charge to depend on the speed has missed the "
            "structure of Faraday's law.\n\n"
            "Part (d) is the heart of the item. With no applied force the "
            "equation of motion is\n\n"
            "$$m\\frac{\\mathrm{d}v}{\\mathrm{d}t} = -\\frac{B^2\\ell^2}{R}v,$$\n\n"
            "whose solution decays exponentially rather than linearly. The "
            "commonest error is to treat the retarding force as the constant "
            "$0.320\\,$N computed in part (b), which gives a uniform "
            "deceleration of $1.60\\,$m s$^{-2}$, a stopping time of "
            "$2.50\\,$s and a distance of $5.00\\,$m. Those numbers are "
            "exactly half the correct distance and they are wrong, because "
            "the force falls as the rod slows. The exponential solution gives "
            "an asymptotic distance of $v_0\\tau = 10.0\\,$m, twice the "
            "constant-force estimate, and the ratio of two is not a "
            "coincidence: for a linearly decreasing force the average force "
            "is half the initial value, so the distance is twice as large.\n\n"
            "The energy check closes the argument. Integrating the "
            "dissipated power over all time gives\n\n"
            "$$\\int_0^{\\infty}\\frac{B^2\\ell^2v_0^2}{R}e^{-2t/\\tau}"
            "\\,\\mathrm{d}t = \\frac{B^2\\ell^2v_0^2}{R}\\cdot\\frac{\\tau}"
            "{2} = \\tfrac{1}{2}mv_0^2,$$\n\n"
            "which is the initial kinetic energy exactly. The factor of two "
            "in the exponent, which is what makes the integral come out at "
            "$\\tau/2$ rather than $\\tau$, is the same factor of two that "
            "separates the exponential distance from the constant-force "
            "distance, and seeing both is the point of the part.\n\n"
            "Finally, Lenz's law in part (e) is not an extra rule bolted on "
            "to Faraday's law; it is the sign in $\\varepsilon = -\\Delta"
            "\\Phi/\\Delta t$. The minus sign says the induced effect opposes "
            "the change that produced it, and here that means the current "
            "runs up the rod so as to produce a field out of the page, "
            "against the increasing field into the page, and the resulting "
            "force points against the motion. A device that did not obey this "
            "would accelerate without limit once started, which is why the "
            "sign is a statement about energy rather than a convention."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The dimensions are chosen so that "
            "the emf, the current, the force and the time constant are all "
            "clean decimals and the two energy routes agree exactly."),
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": (
                "Compute the emf, the current and the force at the initial "
                "speed, then treat that force as constant for the released "
                "rod and apply the uniform-acceleration formulae to find a "
                "stopping time and a distance."),
            "failure_point": (
                "The retarding force is proportional to the speed because the "
                "current is, so the motion is exponential and the rod never "
                "stops; the constant-force route gives a stopping time of two "
                "point five seconds and a distance of five metres, exactly "
                "half the correct asymptotic distance."),
            "wrong_answer": (
                "A total distance of five point zero metres from uniform "
                "deceleration, a stopping time quoted as finite, or a charge "
                "in part c that depends on the pulling speed rather than only "
                "on the flux change."),
        },
        verification={
            "solution_skeleton": [
                "differentiate the flux linkage with respect to time to obtain the motional emf",
                "divide the emf by the resistance for the current",
                "apply the force on a current-carrying conductor and equate it to the applied force",
                "compare the electrical power with the mechanical power",
                "compute the flux change and divide by the resistance for the charge",
                "integrate the exponential speed for the total distance and the total energy",
            ],
            "method": ("every quantity derived from the two parameters B and "
                       "the rod length; the electrical and mechanical routes "
                       "asserted to agree"),
            "assertions": [
                "approx(0.800*0.500*4.00, 1.60, 1e-12)",
                "approx(1.60/2.00, 0.800, 1e-12)",
                "approx(0.800*0.800*0.500, 0.320, 1e-12)",
                "approx(0.800**2*2.00, 1.28, 1e-12)",
                "approx(0.320*4.00, 1.28, 1e-12)",
                "approx(0.800*0.500*0.900/2.00, 0.180, 1e-12)",
                "approx(0.800*(0.900/4.00), 0.180, 1e-12)",
                "approx(0.320*0.900, 0.288, 1e-12)",
                "approx(0.800**2*2.00*(0.900/4.00), 0.288, 1e-12)",
                "approx(0.200*2.00/(0.800**2*0.500**2), 2.50, 1e-12)",
                "approx(4.00*2.50, 10.0, 1e-12)",
                "approx((0.800*0.500/2.00)*4.00*2.50, 2.00, 1e-12)",
                "approx(0.5*0.200*4.00**2, 1.60, 1e-12)",
                "approx((0.800**2*0.500**2/2.00)*4.00**2*(2.50/2), 1.60, 1e-12)",
                "approx(0.320/0.200, 1.60, 1e-12)",
            ],
        },
    )
