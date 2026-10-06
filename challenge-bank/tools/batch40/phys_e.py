"""Batch 40, physics wave E. Five items where the quantity the candidate
reaches for first is not the one the situation is governed by.

A mass dropped onto a spring does not compress it to twice the equilibrium
compression unless it started at the unstretched length. Doubling the amplitude
of a wave on a string and halving its frequency leaves the transmitted power
untouched. A load that draws the maximum available power wastes half of it, and
two quite different loads draw exactly the same power. A bolt falling inside a
lift takes the same time whether or not the lift is moving, but not whether or
not it is accelerating. And a star with more fuel lives a shorter life, because
the rate at which it burns rises faster than the fuel it carries.
"""

import math

import lib as L

ITEMS = []


# ---------------------------------------------------------------------------
# C.1 - the compression that is not twice the equilibrium compression
# ---------------------------------------------------------------------------

def it_dropped_on_spring():
    M, K, G, H = 0.80, 200.0, 9.81, 0.20
    X_EQ = M * G / K
    DISC = (M * G) ** 2 + 2.0 * K * M * G * H
    X_MAX = (M * G + math.sqrt(DISC)) / K
    W = math.sqrt(K / M)
    QUARTER = (math.pi / 2.0) / W
    assert abs(X_MAX - 0.170525) < 1e-5
    assert abs(2.0 * X_EQ - 0.078480) < 1e-5
    assert X_MAX > 2.0 * X_EQ
    assert abs(2.0 * M * G / K - 2.0 * X_EQ) < 1e-12

    def spring(y_top, y_bot, x_c):
        """vertical zigzag from y_top to y_bot centred on x_c"""
        n = 9
        pts = []
        span = y_bot - y_top
        for i in range(n + 1):
            yy = y_top + span * i / n
            xx = x_c + (14.0 if i % 2 else -14.0) if 0 < i < n else x_c
            pts.append("%.1f,%.1f" % (xx, yy))
        return ('<polyline points="%s" fill="none" stroke="#475569" '
                'stroke-width="1.6"/>' % " ".join(pts))

    def fig():
        w, h = 660, 320
        top, xe, xm = 42, 118, 214
        gp = [
            L.svg_open(w, h, "A block released above a vertical spring: the "
                            "equilibrium compression and the maximum "
                            "compression"),
            L.SVG_FONT,
            L.line(120, 40, 320, 40, colour="#1e293b", w=2.0),
            L.text(220, 32, "fixed support", size=10, colour="#475569"),
            spring(40, top, 220),
            L.rect(186, top, 68, 34, fill="#e2e8f0", stroke="#1e293b", sw=1.3),
            L.text(220, top + 22, "0.80 kg", size=10.5, colour="#1e293b"),
            L.line(120, top, 320, top, colour="#94a3b8", w=1.0, dash="4 3"),
            L.text(432, top + 4, "top of unstretched spring", size=9.5,
                   colour="#64748b", anchor="start"),
            L.line(120, xe, 320, xe, colour="#059669", w=1.3, dash="5 3"),
            L.text(432, xe + 4, "equilibrium, x = 39.2 mm", size=9.5,
                   colour="#059669", anchor="start"),
            L.line(120, xm, 320, xm, colour="#dc2626", w=1.3, dash="5 3"),
            L.text(432, xm + 4, "maximum compression, 170.5 mm", size=9.5,
                   colour="#dc2626", anchor="start"),
            L.rect(186, xm, 68, 34, fill="#fee2e2", stroke="#dc2626", sw=1.3),
            L.text(220, xm + 22, "at rest", size=10.5, colour="#991b1b"),
            L.line(360, top, 360, xm, colour="#94a3b8", w=1.0),
            L.line(352, top, 368, top, colour="#94a3b8", w=1.0),
            L.line(352, xm, 368, xm, colour="#94a3b8", w=1.0),
            L.text(372, (top + xm) / 2, "x", size=11, colour="#1e293b",
                   anchor="start"),
            L.line(360, top - 26, 360, top, colour="#94a3b8", w=1.0),
            L.text(372, top - 22, "h = 200 mm", size=9.5, colour="#475569",
                   anchor="start"),
            L.rect(40, 250, 580, 52, fill="#eff6ff", stroke="#1d4ed8", sw=1.0),
            L.text(330, 270, "twice the equilibrium compression is 78.5 mm; the "
                             "actual maximum is 170.5 mm",
                   size=10, colour="#1d4ed8"),
            L.text(330, 288, "the factor of two belongs to one release height "
                             "only, and this is not it",
                   size=10, colour="#1d4ed8"),
            L.close(),
        ]
        return "".join(gp)

    ITEMS.append(L.build(
        id="PHYS-C.1-901",
        subject="Physics HL",
        syllabus_ref="C.1 Simple harmonic motion (the defining equation, "
                     "energy in SHM, and the period of a mass-spring system) "
                     "with A.3 (work, energy and power)",
        topic="Theme C: Wave behaviour",
        subtopic="C.1 A block released above a vertical spring, where the "
                 "maximum compression is more than twice the equilibrium "
                 "compression because the block arrives with kinetic energy",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=16,
        difficulty=5,
        challenge_mechanism="Every candidate has been told that a mass lowered "
                            "onto a spring settles twice as far as its "
                            "equilibrium compression, and that result is "
                            "quoted so often that it is applied without "
                            "checking its condition. The condition is that the "
                            "mass starts at rest on the unstretched spring. "
                            "Here it starts above the spring, arrives with "
                            "kinetic energy, and the factor two is badly "
                            "wrong; the item asks for the true compression, "
                            "then for the condition under which the remembered "
                            "result holds.",
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": "Recall that the maximum extension is twice the "
                          "equilibrium extension, write x = 2mg/k and stop, "
                          "with no reference to where the block was released.",
            "failure_point": "The factor two comes from releasing the mass at "
                             "the unstretched length, so that the loss of "
                             "gravitational potential energy over the whole "
                             "descent is exactly balanced by the energy stored "
                             "at the turning point. Releasing from a height "
                             "adds mgh of extra energy, and because the "
                             "spring energy grows as the square of the "
                             "compression while the gravity term grows only "
                             "linearly, the extra energy buys a great deal of "
                             "extra compression.",
            "wrong_answer": "x = 2mg/k = 78.5 mm, or an energy equation that "
                            "omits the further loss of gravitational "
                            "potential energy during the compression itself.",
        },
        command_terms=["Determine", "Determine", "Explain", "Determine"],
        figure=L.figures(
            "dropped-on-spring", fig(),
            "The block is released from rest 200 mm above the top of the "
            "unstretched spring. Equilibrium compression and maximum "
            "compression are marked."),
        question=(
            "A block of mass $m = 0.80$ kg is released from rest at a height "
            "$h = 0.200$ m above the top of a vertical spring of spring "
            "constant $k = 200$ N m$^{-1}$, as shown in the figure. The spring "
            "obeys Hooke's law throughout and $g = 9.81$ m s$^{-2}$."
        ),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": "Determine the compression $x_{\\mathrm{eq}}$ of the spring "
                     "when the block is at rest in its equilibrium position."},
            {"label": "b", "marks": 5, "command_term": "Determine",
             "text": "Determine the maximum compression of the spring. A "
                     "student claims the answer is $2x_{\\mathrm{eq}}$. State "
                     "whether the claim is correct and justify your answer "
                     "with an energy equation that includes the gravitational "
                     "potential energy lost during the compression."},
            {"label": "c", "marks": 5, "command_term": "Explain",
             "text": "Explain why the result the student has quoted is correct "
                     "for one particular release height and not for others. "
                     "Your answer must identify that height and show that the "
                     "factor of two follows from it."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "Determine the time interval between the block first "
                     "touching the spring and the spring reaching its maximum "
                     "compression, and state one quantity in the question that "
                     "this interval does not depend on."},
        ],
        answer=(
            "**(a)** At equilibrium the spring force balances the weight, so "
            "$kx_{\\mathrm{eq}} = mg$ and $x_{\\mathrm{eq}} = mg/k$ (M1). "
            "Substituting, $x_{\\mathrm{eq}} = (0.80 \\\\times 9.81)/200 = "
            "3.92 \\\\times 10^{-2}$ m, so the equilibrium compression is "
            "**39.2 mm** (A1).\\\\n\\\\n"
            "**(b)** Let the maximum compression be $x$, measured from the top "
            "of the unstretched spring. Between release and the turning point "
            "the block falls a total distance $h + x$, so it loses "
            "gravitational potential energy $mg(h + x)$ (M1). At the turning "
            "point the block is momentarily at rest and that energy is stored "
            "entirely in the spring, $\\\\tfrac{1}{2}kx^2$ (M1). Hence "
            "$\\\\tfrac{1}{2}kx^2 = mg(h + x)$, which is "
            "$100x^2 - 7.848x - 1.5696 = 0$ (A1). The positive root is "
            "$x = (7.848 + \\\\sqrt{7.848^2 + 4(100)(1.5696)})/(200) = "
            "(7.848 + 26.257)/200 = 0.1705$ m, so the maximum compression is "
            "**171 mm** (A1). The claim is **not** correct: $2x_{\\mathrm{eq}} "
            "= 78.5$ mm, and the true value is more than twice that "
            "(A1).\\\\n\\\\n"
            "It is worth seeing where the extra compression comes from, "
            "because the size of the discrepancy is the point of the item. The "
            "block arrives at the top of the spring already moving, with "
            "kinetic energy $mgh = 0.80 \\\\times 9.81 \\\\times 0.200 = "
            "1.57$ J. That is not a small correction: the spring stores only "
            "$\\\\tfrac{1}{2}k x_{\\mathrm{eq}}^2 = 0.154$ J at equilibrium, so "
            "the arriving kinetic energy is more than ten times the energy "
            "needed to reach equilibrium, and the compression has to grow by "
            "much more than a factor of two to absorb it.\\\\n\\\\n"
            "**(c)** The factor two is the answer when $h = 0$, that is when "
            "the block is released from rest in contact with the top of the "
            "unstretched spring (M1). Then the energy equation reduces to "
            "$\\\\tfrac{1}{2}kx^2 = mgx$, and dividing by $x$ (the trivial "
            "root $x = 0$ is the starting point) gives $x = 2mg/k = "
            "2x_{\\mathrm{eq}}$ (A1). The step that makes this work is that "
            "gravity and the spring force both act over the same distance $x$, "
            "so the comparison is between a quadratic and a linear term in one "
            "variable and the factor two falls out exactly (A1). Releasing "
            "from a height breaks that: the block now has energy that has to "
            "be absorbed before the argument even begins, and the extra term "
            "is a constant in the quadratic rather than one proportional to "
            "$x$, so the neat cancellation is lost (A1). A candidate who "
            "remembers the result without its condition will therefore be "
            "wrong by a large margin in the direction of too small a "
            "compression (A1).\\\\n\\\\n"
            "**(d)** From first contact the block executes simple harmonic "
            "motion about the equilibrium position, with $\\\\omega = "
            "\\\\sqrt{k/m} = \\\\sqrt{200/0.80} = 15.8$ rad s$^{-1}$ (M1). It "
            "reaches maximum compression a quarter of a period after contact, "
            "so $t = \\\\tfrac{1}{4}T = \\\\tfrac{\\\\pi}{2\\\\omega} = "
            "\\\\pi/(2 \\\\times 15.81) = 9.93 \\\\times 10^{-2}$ s, that is "
            "**99 ms** (A1). The interval does not depend on $h$ (A1): the "
            "release height sets how fast the block is moving at contact and "
            "therefore how far it compresses the spring, but the time from "
            "contact to the turning point is set only by the quarter period, "
            "which involves $m$ and $k$ alone.\\\\n\\\\n"
            "That independence is worth stating in words as well as in "
            "symbols, because it is the part candidates find surprising. A "
            "block released from higher up travels further in the same time, "
            "which is possible only because it is also moving faster; the two "
            "changes are linked by the dynamics and the clock is unaffected."
        ),
        markscheme_notes=(
            "In (a) accept 39 mm or 0.039 m. In (b) the first two marks are "
            "for the energy statement, so a candidate who writes "
            "$\\\\tfrac{1}{2}kx^2 = mgh$ and solves gets no credit for the "
            "method even though their arithmetic may be self-consistent; the "
            "omission is the whole error the item is built around. Accept the "
            "quadratic in any correct algebraic form and follow through a "
            "candidate's own root. The final mark in (b) is for stating "
            "explicitly that the student is wrong, not merely for producing a "
            "different number.\\\\n\\\\n"
            "In (c) the height must be named: 'when it is released from the "
            "top of the spring' earns the mark, 'when h is small' does not. "
            "Candidates who derive $x = 2mg/k$ by cancelling $x$ should be "
            "credited for the algebra whether or not they comment on the "
            "trivial root. Do not credit a purely verbal answer along the "
            "lines of 'the block has further to fall' unless it is accompanied "
            "by the energy equation with $h = 0$ substituted.\\\\n\\\\n"
            "In (d) credit the quarter period even if the numerical evaluation "
            "is slightly off, and accept an answer that identifies the release "
            "height, the impact speed or the maximum compression as the "
            "quantity the interval is independent of. Candidates who attempt "
            "to use a constant-acceleration formula here have missed that the "
            "net force varies during the compression, and a script showing "
            "that should be returned with a note rather than marked wrong "
            "silently.\\\\n\\\\n"
            "A useful check for examiner and candidate alike: the block is in "
            "contact for 99 ms and falls 171 mm in that time, averaging about "
            "1.7 m s$^{-1}$, which is consistent with an impact speed of "
            "$\\\\sqrt{2gh} = 1.98$ m s$^{-1}$ that decays to zero. Answers "
            "implying a contact time of half a second or more are not "
            "plausible."
        ),
        explanation=(
            "The transferable point is that a remembered result carries its "
            "conditions with it, and a result quoted without them is not a "
            "shortcut but a trap. The factor two is a real and useful result; "
            "what makes it dangerous is that it is usually stated as a fact "
            "about springs rather than as a fact about one particular initial "
            "condition.\\\\n\\\\n"
            "There is a second lesson that is more generally useful. Whenever "
            "an energy equation has a term that grows quadratically and a term "
            "that grows linearly, doubling the answer to the linear comparison "
            "is the special case in which nothing else is going on. As soon as "
            "energy is injected from outside, the quadratic term has to grow "
            "far more than proportionally, because absorbing twice the energy "
            "needs only $\\\\sqrt{2}$ times the compression while absorbing ten "
            "times the energy needs more than three times. The shape of that "
            "response is what makes the discrepancy here so large.\\\\n\\\\n"
            "Finally, the quarter-period result is worth abstracting. Any "
            "oscillator started from an extreme position and asked how long it "
            "takes to reach the other extreme has a quarter period as its "
            "answer, whatever was done to get it there, because the initial "
            "conditions set the amplitude and phase and the clock is set by "
            "the mass and the stiffness alone. Separating the two questions, "
            "how far and how long, is the habit this part is designed to "
            "build.\\n\\n"
            "A quick audit catches the commonest numerical slip. At maximum compression the spring stores half k x squared, which is 0.5 times 200 times 0.1705 squared, about 2.91 J, while the block has lost m g times h plus x, which is 0.80 times 9.81 times 0.3705, also about 2.91 J. If those two disagree the root is wrong or a term has been dropped, and the check costs less than the algebra did. The same reasoning governs any situation in which a moving object is brought to rest by a springy constraint, from a vehicle meeting a crash barrier to a load landing on a foam pad, and in every one of them the maximum deflection grows like the square root of the arriving energy rather than in proportion to it."
        ),
        provenance={
            "source_family": "uk-alevel",
            "resource_origin": "A Level and Further Mathematics mechanics "
                               "material; the IB Physics guide for the "
                               "relevant C.1 bullet; IB past-paper corpus held "
                               "locally (backend/data/app.db)",
            "source_url": None,
            "rights": "original",
            "inspired_by": "The standard treatment of a mass released on a "
                           "vertical spring, and the well-known result that "
                           "the maximum extension is twice the equilibrium "
                           "extension.",
            "adaptation": "The numerical setting, the release height, the "
                          "comparison between 78.5 mm and 170.5 mm, the "
                          "condition analysis in (c) and the quarter-period "
                          "part are written from scratch. No wording, figure "
                          "or numerical value has been copied from any source.",
        },
        verification={
            "method": "Closed-form values checked against the energy "
                      "quadratic and the oscillator period; every number in "
                      "the mark scheme is recomputed below.",
            "assertions": [
                "approx(0.80 * 9.81 / 200.0, 0.039240, 1e-6)",
                "approx(2.0 * 0.80 * 9.81 / 200.0, 0.078480, 1e-6)",
                "approx((0.80 * 9.81 + sqrt((0.80 * 9.81) ** 2 + 2.0 * 200.0 "
                "* 0.80 * 9.81 * 0.20)) / 200.0, 0.170525, 1e-5)",
                "0.170525 > 2.0 * 0.039240",
                "approx(0.80 * 9.81 * 0.20, 1.5696, 1e-6)",
                "approx(0.5 * 200.0 * 0.039240 ** 2, 0.153978, 1e-5)",
                "approx(sqrt(200.0 / 0.80), 15.8114, 1e-4)",
                "approx(pi / (2.0 * sqrt(200.0 / 0.80)), 0.099346, 1e-6)",
                "approx(sqrt(2.0 * 9.81 * 0.20), 1.980909, 1e-5)",
            ],
            "solution_skeleton": [
                "balance the weight against the spring force for equilibrium",
                "equate the lost gravitational energy over h plus x to the "
                "stored spring energy",
                "solve the resulting quadratic for the positive root",
                "set h to zero and cancel x to recover the factor of two",
                "take a quarter period of the mass-spring oscillator for the "
                "contact time",
            ],
        },
    ))


# ---------------------------------------------------------------------------
# C.2 - two changes that cancel in the power carried by a string wave
# ---------------------------------------------------------------------------

def it_string_wave_power():
    MU, A, F, V = 0.0050, 0.0030, 40.0, 20.0
    W = 2.0 * math.pi * F
    UMAX = W * A
    P = 0.5 * MU * W ** 2 * A ** 2 * V
    A2, F2 = 2.0 * A, F / 2.0
    W2 = 2.0 * math.pi * F2
    P2 = 0.5 * MU * W2 ** 2 * A2 ** 2 * V
    assert abs(P - 0.0284245) < 1e-6
    assert abs(P2 - P) < 1e-9
    assert abs(UMAX - 0.753982) < 1e-5
    assert V > UMAX

    def fig():
        w, h = 660, 300
        sx, sy, ax = L.frame(w, 190, 52, 0.0, 1.0, -0.0045, 0.0045)
        up = [(i / 120.0, 0.0030 * math.sin(2 * math.pi * 2 * i / 120.0))
              for i in range(121)]
        dn = [(i / 120.0, 0.0030 * math.sin(2 * math.pi * i / 120.0))
              for i in range(121)]
        gp = [
            L.svg_open(w, h, "Two waves on the same string: one has twice the "
                            "amplitude and half the frequency of the other, "
                            "and they carry the same power"),
            L.SVG_FONT,
            ax,
            L.path(up, sx, sy, colour="#dc2626"),
            L.path(dn, sx, sy, colour="#2563eb"),
            L.text(sx(0.5), 26, "distance along the string", size=10,
                   colour="#475569"),
            L.text(60, 78, "A = 6.0 mm,  f = 20 Hz", size=10,
                   colour="#dc2626", anchor="start"),
            L.text(60, 96, "A = 3.0 mm,  f = 40 Hz", size=10,
                   colour="#2563eb", anchor="start"),
            L.line(sx(0.06), sy(0.0030), sx(0.06), sy(-0.0030),
                   colour="#94a3b8", w=1.0),
            L.text(sx(0.06) - 6, sy(0.0), "2A", size=10, colour="#475569",
                   anchor="end"),
            L.rect(40, 208, 270, 74, fill="#f8fafc", stroke="#64748b", sw=1.1),
            L.text(175, 228, "transverse speed of a point", size=10,
                   colour="#1e293b"),
            L.text(175, 248, "maximum = omega A = 0.754 m per s", size=10,
                   colour="#334155"),
            L.text(175, 268, "this is not the speed of the wave", size=10,
                   colour="#dc2626"),
            L.rect(350, 208, 270, 74, fill="#eff6ff", stroke="#1d4ed8", sw=1.0),
            L.text(485, 228, "power carried along the string", size=10,
                   colour="#1e293b"),
            L.text(485, 248, "half mu omega squared A squared v", size=10,
                   colour="#334155"),
            L.text(485, 268, "28.4 mW for both waves shown", size=10,
                   colour="#1d4ed8"),
            L.close(),
        ]
        return "".join(gp)

    ITEMS.append(L.build(
        id="PHYS-C.2-901",
        subject="Physics HL",
        syllabus_ref="C.2 Wave model (the travelling wave equation, and the "
                     "energy transported by a wave on a string)",
        topic="Theme C: Wave behaviour",
        subtopic="C.2 Two changes to a wave on a string that cancel exactly in "
                 "the transmitted power, and a transverse speed that is not "
                 "the speed at which energy travels",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=16,
        difficulty=5,
        challenge_mechanism="Two quantities are called speed and two changes "
                            "are made at once. The transverse speed of a "
                            "point on the string and the speed at which the "
                            "wave travels are both measured in metres per "
                            "second and differ by a factor of twenty-six here; "
                            "and doubling the amplitude while halving the "
                            "frequency changes the shape of the wave "
                            "dramatically while leaving the power exactly "
                            "where it was. Both parts punish an answer built "
                            "on the look of the formula rather than on what "
                            "each factor means.",
        difficulty_evidence={
            "lever_type": "partial_cancellation",
            "naive_path": "Read 'twice the amplitude' as more energy and "
                          "'half the frequency' as less, then guess that the "
                          "power drops because the frequency change sounds "
                          "more drastic, or apply amplitude and frequency "
                          "separately and add the effects.",
            "failure_point": "The mean power is proportional to the square of "
                             "the angular frequency and to the square of the "
                             "amplitude, so the two changes contribute factors "
                             "of four and one quarter whose product is one. "
                             "Nothing in the appearance of the wave on the "
                             "string signals this, because the two waves look "
                             "completely different while carrying identical "
                             "energy per second.",
            "wrong_answer": "Concluding that the power halves, or quadruples, "
                            "or that the slower wave carries more because it "
                            "looks larger.",
        },
        command_terms=["Show that", "Determine", "Determine", "Explain"],
        figure=L.figures(
            "string-wave-power", fig(),
            "Two sinusoidal waves on the same string. The red wave has twice "
            "the amplitude and half the frequency of the blue one."),
        question=(
            "A string of linear mass density $\\\\mu = 5.0$ g m$^{-1}$ carries "
            "a transverse sinusoidal wave of amplitude $A = 3.0$ mm and "
            "frequency $f = 40$ Hz, travelling at $v = 20$ m s$^{-1}$. The "
            "figure shows this wave together with a second wave of twice the "
            "amplitude and half the frequency."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that the maximum transverse speed of a point on the "
                     "string is about $0.75$ m s$^{-1}$, and state what this "
                     "speed is a speed of."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the mean power carried along the string by the "
                     "first wave."},
            {"label": "c", "marks": 5, "command_term": "Determine",
             "text": "The second wave has amplitude $2A$ and frequency "
                     "$\\\\tfrac{1}{2}f$. Determine the mean power it carries "
                     "and hence state what the two changes together do to the "
                     "power. Your answer must show how the two factors "
                     "combine."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "Explain why the energy is transported at $v$ and not at "
                     "the transverse speed found in (a)."},
        ],
        answer=(
            "**(a)** A point on the string moves according to $y = "
            "A\\\\sin(\\\\omega t)$ with $\\\\omega = 2\\\\pi f = 2\\\\pi "
            "\\\\times 40 = 251$ rad s$^{-1}$ (M1). Its transverse velocity is "
            "$\\\\mathrm{d}y/\\\\mathrm{d}t = \\\\omega A\\\\cos(\\\\omega t)$, "
            "so the maximum transverse speed is $\\\\omega A = 251 \\\\times "
            "3.0 \\\\times 10^{-3} = 0.754$ m s$^{-1}$ (A1). This is the speed "
            "of a **point of the string moving up and down**, not the speed at "
            "which anything travels along the string (A1). It is comfortably "
            "less than the wave speed: $v/u_{\\\\max} = 20/0.754 \\\\approx 27$ "
            "(A1).\\\\n\\\\n"
            "**(b)** The mean power carried by a sinusoidal wave on a string "
            "is $P = \\\\tfrac{1}{2}\\\\mu\\\\omega^2A^2v$ (M1). With "
            "$\\\\mu = 5.0 \\\\times 10^{-3}$ kg m$^{-1}$, $\\\\omega = 251$ "
            "rad s$^{-1}$, $A = 3.0 \\\\times 10^{-3}$ m and $v = 20$ m "
            "s$^{-1}$, $P = 0.5 \\\\times 5.0 \\\\times 10^{-3} \\\\times "
            "(251)^2 \\\\times (3.0 \\\\times 10^{-3})^2 \\\\times 20$ (A1), "
            "which is $2.84 \\\\times 10^{-2}$ W, so the mean power is **28 "
            "mW** (A1). As a check, the units work out: $\\\\mu\\\\omega^2A^2$ "
            "has units kg m$^{-1}$ s$^{-2}$ m$^2$ = kg m s$^{-2}$, and "
            "multiplying by a speed gives kg m$^2$ s$^{-3}$, which is a watt "
            "(A1).\\\\n\\\\n"
            "**(c)** For the second wave the amplitude is doubled, so the "
            "factor $A^2$ is multiplied by $4$ (M1). The frequency is halved, "
            "so $\\\\omega$ is halved and the factor $\\\\omega^2$ is "
            "multiplied by $\\\\tfrac{1}{4}$ (M1). The two changes act on "
            "different factors in the same product, so they multiply: "
            "$P_2 = P_1 \\\\times 4 \\\\times \\\\tfrac{1}{4} = P_1$ (A1). "
            "Evaluating directly, $\\\\omega_2 = 2\\\\pi \\\\times 20 = 126$ "
            "rad s$^{-1}$ and $A_2 = 6.0 \\\\times 10^{-3}$ m, giving "
            "$P_2 = 0.5 \\\\times 5.0 \\\\times 10^{-3} \\\\times (126)^2 "
            "\\\\times (6.0 \\\\times 10^{-3})^2 \\\\times 20 = 2.84 \\\\times "
            "10^{-2}$ W (A1). The two changes together leave the power "
            "**unchanged at 28 mW** (A1).\\\\n\\\\n"
            "The reason is worth stating separately because it is easy to miss "
            "while doing the arithmetic. Energy is stored in the string in two "
            "forms that stay in step: the kinetic energy of the moving string "
            "and the elastic energy of the stretched string. Both are "
            "proportional to $\\\\omega^2A^2$, which is why that combination, "
            "and not $\\\\omega A$ or $\\\\omega^2 A$, is what appears in the "
            "power.\\\\n\\\\n"
            "**(d)** The pattern moves because each element of the string "
            "drags the next one along, and the disturbance handed from element "
            "to element travels at the wave speed $v$, which is set by the "
            "tension and the linear density of the string (M1). What each "
            "element does while the pattern passes over it is move "
            "transversely and then come back, returning to where it started "
            "(A1). The string as a whole does not travel horizontally at all, "
            "so the transverse speed of a point cannot be the speed at which "
            "energy is carried away; the energy is handed on from one element "
            "to the next at $v$ while each individual element stays put "
            "(A1).\\\\n\\\\n"
            "A comparison makes it concrete. The mechanical energy associated "
            "with one wavelength is carried past a fixed point in one period, "
            "and the distance involved in that bookkeeping is the wavelength, "
            "not the distance any piece of string moves."
        ),
        markscheme_notes=(
            "In (a) the mark for stating what the speed is a speed of is "
            "independent of the arithmetic; a candidate who computes 0.754 m "
            "per second and then calls it the speed of the wave has the number "
            "and not the physics. Accept any phrasing that distinguishes the "
            "motion of the medium from the motion of the pattern.\\\\n\\\\n"
            "In (b) accept the formula quoted and applied, or derived from "
            "first principles; candidates who write $P = Fv$ with the "
            "transverse force should be followed through but will normally "
            "need the rms value to get it right, and a script that uses the "
            "peak force and then the mean power without comment has made an "
            "error worth a note. Allow 28 mW, 0.028 W or 2.8 times ten to the "
            "minus two watts.\\\\n\\\\n"
            "In (c) the two factor marks are separate and are the substance of "
            "the part: a candidate who only evaluates the second power "
            "arithmetically earns the numerical marks but not the explanation "
            "marks, even if the number is right. Require the statement that "
            "the factors multiply rather than add. Candidates who argue that "
            "the power must change because the wave 'looks bigger' should "
            "have their attention drawn to the frequency factor.\\\\n\\\\n"
            "In (d) do not credit 'the wave speed is faster' as an "
            "explanation. The acceptable answer says that the medium does not "
            "travel with the wave, and that the disturbance is passed from "
            "element to element. A candidate who adds that the transverse "
            "speed governs how much energy each element holds, while the wave "
            "speed governs how fast that energy moves on, has said something "
            "worth an extra mark if the scheme allows it."
        ),
        explanation=(
            "Two ideas from this item travel further than the formula does. "
            "The first is that in any expression built from products, changes "
            "to different factors multiply rather than add, so two changes "
            "that look substantial can cancel exactly. That is the same "
            "reasoning that shows up when a circuit's resistance and current "
            "are both changed, or when a gas is compressed and heated at the "
            "same time: the discipline is to write down the factor each change "
            "contributes before deciding what the combination does.\\\\n\\\\n"
            "The second is the distinction between the speed of the medium and "
            "the speed of the pattern, which is the single most reliable source "
            "of confusion in wave physics. Nothing about the string is "
            "transported along its length. What is transported is the shape and "
            "the energy needed to maintain it, and the rate at which that "
            "handover happens is fixed by the properties of the string, not by "
            "how vigorously it happens to be shaken.\\\\n\\\\n"
            "It is also worth knowing which of the two speeds can exceed the "
            "other, because the answer is not fixed. Make the amplitude large "
            "enough and the transverse speed overtakes the wave speed, which "
            "is perfectly possible and signals nothing unusual: the two are "
            "governed by different physics and there is no theorem keeping one "
            "ahead of the other.\\n\\n"
            "A second check on the cancellation comes from asking what each change would do alone. Doubling the amplitude without touching the frequency quadruples the power to about 114 mW; halving the frequency without touching the amplitude quarters it to about 7.1 mW. Applied together they return 28 mW, which sits between those two outcomes rather than at either of them, and that is the signature of factors that multiply. The practical consequence is worth carrying away too: because the dependence on amplitude is quadratic, a modest increase in displacement buys a large increase in transmitted energy, which is why transducers are usually designed for amplitude first and frequency second.\\n\\n"
            "Both speeds are real and both are measured in metres per second; only one of them is the speed at which the energy travels, and knowing which is which matters more than either number."
        ),
        provenance={
            "source_family": "uk-alevel",
            "resource_origin": "A Level wave and oscillation material; "
                               "undergraduate treatment of energy transport on "
                               "a string; the IB Physics guide for the "
                               "relevant C.2 bullet",
            "source_url": None,
            "rights": "original",
            "inspired_by": "The standard result that the mean power carried by "
                           "a sinusoidal wave on a string is proportional to "
                           "the square of the amplitude and the square of the "
                           "angular frequency.",
            "adaptation": "The numerical values, the paired frequency and "
                          "amplitude changes, the comparison of 0.754 metres "
                          "per second with 20 metres per second and the figure "
                          "are written from scratch. No wording or data has "
                          "been taken from any source.",
        },
        verification={
            "method": "Closed-form evaluation of the mean-power expression for "
                      "both waves; the equality of the two powers is asserted "
                      "to nine decimal places.",
            "assertions": [
                "approx(2.0 * pi * 40.0, 251.3274, 1e-4)",
                "approx(2.0 * pi * 40.0 * 0.0030, 0.753982, 1e-6)",
                "approx(20.0 / (2.0 * pi * 40.0 * 0.0030), 26.5258, 1e-4)",
                "approx(0.5 * 0.0050 * (2.0 * pi * 40.0) ** 2 * 0.0030 ** 2 "
                "* 20.0, 0.02842446, 1e-8)",
                "approx(0.5 * 0.0050 * (2.0 * pi * 20.0) ** 2 * 0.0060 ** 2 "
                "* 20.0, 0.02842446, 1e-8)",
                "approx((2.0 * 0.0030) ** 2 / 0.0030 ** 2, 4.0, 1e-12)",
                "approx((2.0 * pi * 20.0) ** 2 / (2.0 * pi * 40.0) ** 2, "
                "0.25, 1e-12)",
                "approx(4.0 * 0.25, 1.0, 1e-12)",
                "approx((2.0 * pi * 40.0) ** 2 * 0.0030, 189.4966, 1e-3)",
            ],
            "solution_skeleton": [
                "differentiate the displacement to get the transverse "
                "velocity amplitude",
                "substitute into the mean-power expression for a string wave",
                "form the amplitude factor and the frequency factor "
                "separately",
                "multiply the two factors to see the change cancel",
                "separate the motion of the medium from the motion of the "
                "pattern",
            ],
        },
    ))


# ---------------------------------------------------------------------------
# B.5 - maximum power is not maximum efficiency
# ---------------------------------------------------------------------------

def it_max_power_efficiency():
    E, R = 12.0, 2.0
    assert abs(E * E * R / (R + R) ** 2 - 18.0) < 1e-9
    assert abs(E * E * 0.5 / (0.5 + R) ** 2 - 11.52) < 1e-9
    assert abs(E * E * 8.0 / (8.0 + R) ** 2 - 11.52) < 1e-9
    assert abs(0.5 * 8.0 - R ** 2) < 1e-12
    assert abs(E * E / (4.0 * R) - 18.0) < 1e-9

    def fig():
        w, h = 660, 300
        sx, sy, ax = L.frame(w, 210, 54, 0.0, 12.0, 0.0, 20.0)
        pts = [(0.25 * i, 144.0 * (0.25 * i) / (0.25 * i + 2.0) ** 2)
               for i in range(1, 49)]
        eff = [(0.25 * i, 20.0 * (0.25 * i) / (0.25 * i + 2.0))
               for i in range(1, 49)]
        gp = [
            L.svg_open(w, h, "Power delivered to the load and efficiency "
                            "against load resistance, showing that the two "
                            "peak in different places"),
            L.SVG_FONT,
            ax,
            L.path(pts, sx, sy, colour="#2563eb"),
            L.path(eff, sx, sy, colour="#059669", dash="6 4"),
            L.text(sx(6.0), 26, "load resistance in ohms", size=10,
                   colour="#475569"),
            L.text(24, 100, "power in W", size=10, colour="#2563eb",
                   anchor="start"),
            L.dot(sx(2.0), sy(18.0), r=3.4, colour="#2563eb"),
            L.text(sx(2.0) + 26, sy(18.0) - 12, "18 W at R = 2", size=10,
                   colour="#1d4ed8"),
            L.dot(sx(0.5), sy(11.52), r=3.0, colour="#dc2626"),
            L.dot(sx(8.0), sy(11.52), r=3.0, colour="#dc2626"),
            L.line(sx(0.5), sy(11.52), sx(8.0), sy(11.52), colour="#dc2626",
                   w=1.0, dash="3 3"),
            L.text(sx(4.25), sy(11.52) - 10, "two loads, the same 11.52 W",
                   size=10, colour="#dc2626"),
            L.text(sx(8.0), sy(16.0), "efficiency", size=10, colour="#059669"),
            L.rect(40, 234, 580, 50, fill="#eff6ff", stroke="#1d4ed8", sw=1.0),
            L.text(330, 254, "the blue curve peaks at R = r, where half the "
                             "supply's output is dissipated inside the source",
                   size=10, colour="#1d4ed8"),
            L.text(330, 272, "the dashed curve keeps rising; efficiency and "
                             "delivered power want different loads",
                   size=10, colour="#1d4ed8"),
            L.close(),
        ]
        return "".join(gp)

    ITEMS.append(L.build(
        id="PHYS-B.5-901",
        subject="Physics HL",
        syllabus_ref="B.5 Current and circuits (internal resistance, and the "
                     "power delivered to a load)",
        topic="Theme B: The particulate nature of matter",
        subtopic="B.5 A source with internal resistance, where matching the "
                 "load maximises the delivered power and simultaneously "
                 "caps the efficiency at one half, and where two very "
                 "different loads deliver identical power",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=16,
        difficulty=5,
        challenge_mechanism="Two ideas that sound like the same idea are put "
                            "side by side and turn out to conflict. Maximising "
                            "the power delivered to a load is a standard "
                            "result with a clean answer, and it is the wrong "
                            "design goal for almost every real supply. Along "
                            "the way the item also shows that the delivered "
                            "power is not a one-to-one function of the load, "
                            "so a measured power does not identify the load "
                            "that produced it.",
        difficulty_evidence={
            "lever_type": "quant_vs_judgement",
            "naive_path": "Learn that maximum power transfer requires the load "
                          "to equal the internal resistance, apply it, and "
                          "conclude that a matched load is the best design "
                          "without asking what else the matching costs.",
            "failure_point": "At the matched condition exactly half the power "
                             "generated by the source is dissipated on its own "
                             "internal resistance, so the efficiency is fifty "
                             "per cent by construction. Whether that is "
                             "acceptable depends entirely on what the supply "
                             "is for, and the physics alone cannot answer it; "
                             "the candidate has to notice that a quantity "
                             "outside the calculation decides the verdict.",
            "wrong_answer": "Stating that a matched load is the most efficient "
                            "arrangement, or that the two loads giving the "
                            "same power must be the same load.",
        },
        command_terms=["Show that", "Determine", "Determine", "Evaluate"],
        figure=L.figures(
            "max-power-efficiency", fig(),
            "Power delivered to the load (solid) and efficiency (dashed) "
            "against load resistance for a 12 V source with 2.0 ohms internal "
            "resistance."),
        question=(
            "A source of emf $\\\\mathcal{E} = 12$ V has internal resistance "
            "$r = 2.0\\\\ \\\\Omega$. It is connected to a variable load "
            "resistor $R$. The figure shows how the power delivered to the "
            "load and the efficiency of the arrangement vary with $R$."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that the power delivered to the load is "
                     "$P = \\\\dfrac{\\\\mathcal{E}^2 R}{(R + r)^2}$, and "
                     "determine $P$ when $R = 2.0\\\\ \\\\Omega$."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Show that loads of $0.50\\\\ \\\\Omega$ and "
                     "$8.0\\\\ \\\\Omega$ deliver the same power, and state "
                     "the relationship between those two resistances and $r$ "
                     "that makes this happen."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the efficiency of the arrangement, defined as "
                     "the fraction of the power generated by the source that "
                     "reaches the load, at $R = 2.0\\\\ \\\\Omega$ and at "
                     "$R = 8.0\\\\ \\\\Omega$."},
            {"label": "d", "marks": 4, "command_term": "Evaluate",
             "text": "Evaluate the claim that matching the load to the "
                     "internal resistance of the source is the best design "
                     "for any supply. Your answer must say what the matching "
                     "buys and what it costs."},
        ],
        answer=(
            "**(a)** The current is $I = \\\\mathcal{E}/(R + r)$ (M1) and the "
            "power in the load is $P = I^2R$ (A1), so $P = "
            "\\\\mathcal{E}^2R/(R+r)^2$. With $R = r = 2.0\\\\ \\\\Omega$, "
            "$P = 144 \\\\times 2.0/(4.0)^2 = 288/16 = 18$ W (A1). This is the "
            "largest value the expression takes, which the figure confirms "
            "(A1).\\\\n\\\\n"
            "**(b)** For $R = 0.50\\\\ \\\\Omega$, $P = 144 \\\\times "
            "0.50/(2.5)^2 = 72/6.25 = 11.52$ W (M1). For $R = 8.0\\\\ "
            "\\\\Omega$, $P = 144 \\\\times 8.0/(10.0)^2 = 1152/100 = 11.52$ W "
            "(A1). The two are equal. The relationship is $R_1R_2 = r^2$: here "
            "$0.50 \\\\times 8.0 = 4.0 = (2.0)^2$ (A1). More generally the "
            "power is unchanged when $R$ is replaced by $r^2/R$, so loads "
            "below and above the matched value come in pairs that deliver "
            "identical power, and a measurement of the power alone cannot say "
            "which member of the pair is present (A1).\\\\n\\\\n"
            "**(c)** The power generated by the source is $\\\\mathcal{E}I$ "
            "and the power reaching the load is $I^2R$, so the efficiency is "
            "$I^2R/(\\\\mathcal{E}I) = IR/\\\\mathcal{E} = R/(R + r)$ (M1). At "
            "$R = 2.0\\\\ \\\\Omega$ the efficiency is $2.0/4.0 = 0.50$, that "
            "is **50%** (A1). At $R = 8.0\\\\ \\\\Omega$ it is $8.0/10.0 = "
            "0.80$, that is **80%** (A1). The load receiving the larger share "
            "is the one delivering *less* power, because the current has "
            "fallen: $8.0\\\\ \\\\Omega$ delivers 11.52 W against the 18 W "
            "available at matching, yet wastes only a fifth of what the source "
            "generates rather than a half (A1).\\\\n\\\\n"
            "**(d)** Matching buys the largest power the source can deliver to "
            "any single load, $P_{\\\\max} = \\\\mathcal{E}^2/(4r)$, and "
            "nothing else (M1). It costs half of everything the source "
            "generates, dissipated as heat inside the source itself, and at "
            "the matched point the internal resistance dissipates exactly as "
            "much as the load does (A1). Whether that is the right trade "
            "depends on the application and cannot be read off the circuit "
            "(M1). Where the source is weak and the signal matters, as in a "
            "radio aerial feeding a receiver or a microphone feeding an "
            "amplifier, the absolute power is what limits performance and "
            "matching is correct (A1). Where the source is a mains supply, a "
            "battery or a generator, power is plentiful and heat is "
            "expensive: a supply run at fifty per cent efficiency would be "
            "unacceptable, and the load is chosen far above $r$ so that most "
            "of what is generated reaches it (A1). The claim as stated is "
            "therefore false; matching is the right choice for one narrow "
            "class of problems and the wrong one for the common case "
            "(A1).\\\\n\\\\n"
            "One further point belongs in a full answer. A source run at the "
            "matched condition is also run at the edge of what it can sustain: "
            "any fall in the load resistance takes the current up and the "
            "internal dissipation up with it, so a matched supply has no "
            "margin. Designers who need reliability as well as power choose a "
            "load comfortably above the matched value for that reason too."
        ),
        markscheme_notes=(
            "In (a) allow the expression to be reached by way of the terminal "
            "potential difference instead; candidates who write $P = V^2/R$ "
            "with $V = \\\\mathcal{E} - Ir$ should be followed through. The "
            "final mark is for the numerical value, so a correct expression "
            "with a slip in the arithmetic earns the method marks only.\\\\n\\\\n"
            "In (b) both powers must be shown, not asserted from the figure. "
            "The relationship mark requires $R_1R_2 = r^2$ or an equivalent "
            "statement such as 'the two loads are reciprocals of each other "
            "once each is expressed as a fraction of r'. Candidates who say "
            "the two loads 'must be the same' have contradicted their own "
            "arithmetic and should have that pointed out.\\\\n\\\\n"
            "In (c) accept efficiency stated as a percentage or a fraction. "
            "The commonest error is to use the power in the load divided by "
            "the power in the load plus the power in the internal resistance "
            "but then to evaluate the internal dissipation wrongly; check "
            "which current was used.\\\\n\\\\n"
            "In (d) the mark scheme must reward the distinction between 'most "
            "power' and 'best design', because that is the item. A candidate "
            "who says only that matching wastes half the power has the cost "
            "but not the benefit, and a candidate who says only that matching "
            "maximises power has the benefit but not the cost; both earn two "
            "of the four. Full marks require at least one application in which "
            "matching is right. Do not penalise a candidate for preferring a "
            "high-efficiency design provided they can say what is being "
            "sacrificed."
        ),
        explanation=(
            "The general shape of this problem is that an optimisation has a "
            "condition attached, and the condition is not visible in the "
            "answer. Maximising delivered power is a piece of mathematics "
            "with a unique and clean result; deciding whether the maximum is "
            "what is wanted is a piece of engineering that depends on what is "
            "scarce. Whenever a physics result tells you the best value of "
            "something, the useful follow-up question is what else that choice "
            "implies.\\\\n\\\\n"
            "The second transferable point is about invertibility. The power "
            "delivered to a load rises and then falls, so it is not a "
            "one-to-one function of the resistance: every value below the "
            "maximum is produced twice, once on each side of the peak. That "
            "means an experiment that measures only the power cannot determine "
            "the load, and it means two circuits that behave identically in "
            "one respect can behave very differently in another, as the "
            "efficiency figures here show. Responses that peak are common in "
            "physics, and the same caution applies to resonant amplitudes, to "
            "the range of a projectile against launch angle, and to the "
            "photocurrent against stopping potential.\\\\n\\\\n"
            "Finally, the efficiency expression $R/(R+r)$ is worth "
            "remembering in words: the load gets the share of the total "
            "resistance that it contributes. That sentence gives the whole "
            "curve without any algebra, and it makes the conflict with power "
            "transfer immediate rather than surprising.\\n\\n"
            "The same tension between two figures of merit appears wherever a source has an internal impedance: in a transformer feeding a load, in an amplifier driving a loudspeaker, and in an aerial feeding a receiver. In each case the matched condition is where the delivered quantity is largest and the efficiency is one half, and in each case the right choice depends on whether the scarce resource is power or heat. Asking which is scarce before doing any algebra is the habit worth forming. One concrete detail makes the conflict vivid: a source delivering its maximum power is dissipating the same amount internally, so a 12 V battery asked to deliver 18 W is also heating itself at 18 W, which no battery of that size would tolerate for long."
        ),
        provenance={
            "source_family": "uk-alevel",
            "resource_origin": "A Level and first-year undergraduate circuit "
                               "material; the IB Physics guide for the "
                               "relevant B.5 bullet; IB past-paper corpus held "
                               "locally (backend/data/app.db)",
            "source_url": None,
            "rights": "original",
            "inspired_by": "The maximum power transfer theorem and the "
                           "observation that it coincides with fifty per cent "
                           "efficiency.",
            "adaptation": "The numerical values, the paired loads at 0.50 and "
                          "8.0 ohms, the efficiency comparison, the figure and "
                          "the evaluation in (d) are written from scratch. No "
                          "wording or data has been taken from any source.",
        },
        verification={
            "method": "Closed-form evaluation of the load power and the "
                      "efficiency at the stated resistances; the product of "
                      "the paired loads is asserted equal to the square of the "
                      "internal resistance.",
            "assertions": [
                "approx(144.0 * 2.0 / (2.0 + 2.0) ** 2, 18.0, 1e-9)",
                "approx(144.0 * 0.5 / (0.5 + 2.0) ** 2, 11.52, 1e-9)",
                "approx(144.0 * 8.0 / (8.0 + 2.0) ** 2, 11.52, 1e-9)",
                "approx(0.5 * 8.0, 4.0, 1e-12)",
                "approx(2.0 ** 2, 4.0, 1e-12)",
                "approx(144.0 / (4.0 * 2.0), 18.0, 1e-9)",
                "approx(2.0 / (2.0 + 2.0), 0.5, 1e-12)",
                "approx(8.0 / (8.0 + 2.0), 0.8, 1e-12)",
                "approx(144.0 * 10.0 / (10.0 + 2.0) ** 2, 10.0, 1e-9)",
            ],
            "solution_skeleton": [
                "write the circuit current from the total resistance",
                "form the load power and evaluate it at the matched value",
                "evaluate the power at both candidate loads and compare",
                "form the efficiency as the load's share of the total "
                "resistance",
                "weigh the power gained against the heat lost before judging "
                "the design",
            ],
        },
    ))


# ---------------------------------------------------------------------------
# A.1 - the bolt in the lift: two frames, one time
# ---------------------------------------------------------------------------

def it_bolt_in_lift():
    G, H, U, A = 9.81, 2.5, 2.0, 1.0
    T = math.sqrt(2.0 * H / G)
    BOLT = U * T - 0.5 * G * T ** 2
    T_ACC = math.sqrt(2.0 * H / (G + A))
    assert abs(T - 0.713922) < 1e-5
    assert abs(BOLT + 1.072157) < 1e-5
    assert abs(U * T - BOLT - H) < 1e-9
    assert abs(T_ACC - 0.680099) < 1e-5
    assert T_ACC < T

    def fig():
        w, h = 660, 300
        gp = [
            L.svg_open(w, h, "A bolt falling from the ceiling of a lift, "
                            "drawn in the lift frame and in the ground frame"),
            L.SVG_FONT,
            L.rect(30, 30, 280, 230, fill="#f8fafc", stroke="#64748b", sw=1.1),
            L.text(170, 50, "in the lift frame", size=11, colour="#1e293b"),
            L.line(70, 78, 270, 78, colour="#1e293b", w=1.6),
            L.text(170, 70, "ceiling", size=9.5, colour="#475569"),
            L.line(70, 232, 270, 232, colour="#1e293b", w=2.0),
            L.text(170, 246, "floor", size=9.5, colour="#475569"),
            L.circle(170, 120, 7, colour="#dc2626", fill="#fee2e2", w=1.4),
            L.line(170, 132, 170, 200, colour="#dc2626", w=1.4),
            L.line(164, 194, 170, 200, colour="#dc2626", w=1.4),
            L.line(176, 194, 170, 200, colour="#dc2626", w=1.4),
            L.text(214, 168, "2.5 m", size=10.5, colour="#1e293b",
                   anchor="start"),
            L.text(170, 268, "the floor is at rest: t = 0.714 s",
                   size=10.5, colour="#059669"),
            L.rect(350, 30, 280, 230, fill="#f8fafc", stroke="#64748b", sw=1.1),
            L.text(490, 50, "in the ground frame", size=11, colour="#1e293b"),
            L.line(390, 78, 590, 78, colour="#1e293b", w=1.6),
            L.line(390, 232, 590, 232, colour="#1e293b", w=2.0),
            L.text(490, 246, "floor moving up at 2.0 m per s", size=9.5,
                   colour="#475569"),
            L.line(450, 150, 450, 90, colour="#2563eb", w=1.4),
            L.line(444, 96, 450, 90, colour="#2563eb", w=1.4),
            L.line(456, 96, 450, 90, colour="#2563eb", w=1.4),
            L.text(462, 118, "both carry +2.0 m per s", size=9.5,
                   colour="#2563eb", anchor="start"),
            L.circle(490, 150, 7, colour="#dc2626", fill="#fee2e2", w=1.4),
            L.text(490, 176, "the shared velocity cancels", size=10,
                   colour="#334155"),
            L.text(490, 196, "only g separates them", size=10,
                   colour="#334155"),
            L.text(490, 268, "same 0.714 s, unless the lift accelerates",
                   size=10.5, colour="#059669"),
            L.close(),
        ]
        return "".join(gp)

    ITEMS.append(L.build(
        id="PHYS-A.1-901",
        subject="Physics HL",
        syllabus_ref="A.1 Kinematics (uniform acceleration, and motion "
                     "described in different frames of reference)",
        topic="Theme A: Space, time and motion",
        subtopic="A.1 A bolt falling from the ceiling of a lift, where a "
                 "constant lift speed cancels between bolt and floor but an "
                 "accelerating one does not",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=4,
        challenge_mechanism="Two frames give the same answer for a reason most "
                            "candidates do not articulate, and then a single "
                            "change, making the lift accelerate rather than "
                            "move uniformly, breaks the reason and changes the "
                            "answer. The item therefore tests whether the "
                            "candidate is applying a remembered shortcut about "
                            "frames or actually tracking which velocities "
                            "cancel.",
        difficulty_evidence={
            "lever_type": "non_governing_variable",
            "naive_path": "Treat the lift as fixed because 'everything inside "
                          "moves together', which happens to give the right "
                          "answer for the wrong reason, and then carry that "
                          "habit into part (c) where it fails.",
            "failure_point": "The lift speed cancels because bolt and floor "
                             "share it exactly while the lift moves uniformly, "
                             "so it is a non-governing variable in that case "
                             "only. Once the lift accelerates, the floor has "
                             "an acceleration the bolt does not share, and the "
                             "relevant quantity becomes the sum of the two "
                             "accelerations rather than g alone.",
            "wrong_answer": "Using g alone in part (c) and obtaining 0.714 s, "
                            "which is 4.7 per cent too long.",
        },
        command_terms=["Determine", "Show that", "Determine", "Evaluate"],
        figure=L.figures(
            "bolt-in-lift", fig(),
            "The same fall drawn in the lift frame and in the ground frame. "
            "In the second, both bolt and floor initially move upward at "
            "2.0 metres per second."),
        question=(
            "A lift is moving upward at a constant speed of $2.0$ m s$^{-1}$. "
            "A bolt detaches from the ceiling of the lift, which is $2.5$ m "
            "above the floor, and falls. Air resistance is negligible and "
            "$g = 9.81$ m s$^{-2}$. The figure shows the fall drawn in two "
            "frames of reference."
        ),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": "Determine the time taken for the bolt to reach the floor "
                     "of the lift, working in the frame of the lift."},
            {"label": "b", "marks": 4, "command_term": "Show that",
             "text": "Show, working in the frame of the ground, that the same "
                     "time is obtained. Your answer must state the initial "
                     "velocity of the bolt and of the floor in this frame."},
            {"label": "c", "marks": 5, "command_term": "Determine",
             "text": "The lift is now accelerating upward at $1.0$ m "
                     "s$^{-2}$ and has an upward speed of $2.0$ m s$^{-1}$ at "
                     "the instant the bolt detaches. Determine the time taken "
                     "for the bolt to reach the floor, and state why the "
                     "answer differs from (a)."},
            {"label": "d", "marks": 3, "command_term": "Evaluate",
             "text": "Evaluate the statement that the lift frame is the "
                     "'wrong' frame because it is accelerating."},
        ],
        answer=(
            "**(a)** In the lift frame the floor and ceiling are at rest and "
            "the bolt starts from rest relative to them, so it falls $2.5$ m "
            "from rest with acceleration $g$ (M1). Using $s = "
            "\\\\tfrac{1}{2}gt^2$, $t = \\\\sqrt{2 \\\\times 2.5/9.81} = "
            "\\\\sqrt{0.5097} = 0.714$ s (A1)(A1).\\\\n\\\\n"
            "**(b)** In the ground frame the bolt initially shares the lift's "
            "velocity, so it starts moving **upward** at $2.0$ m s$^{-1}$, and "
            "so does the floor (M1)(A1). Taking upward as positive, "
            "$y_{\\\\mathrm{bolt}} = y_0 + 2.0t - \\\\tfrac{1}{2}(9.81)t^2$ "
            "and $y_{\\\\mathrm{floor}} = y_0 - 2.5 + 2.0t$ (M1). Equating "
            "them, the $2.0t$ terms cancel and $-\\\\tfrac{1}{2}(9.81)t^2 = "
            "-2.5$, giving $t = \\\\sqrt{2 \\\\times 2.5/9.81} = 0.714$ s, the "
            "same value as in (a) (A1). Numerically the bolt rises "
            "$2.0 \\\\times 0.714 = 1.43$ m of lift travel while falling "
            "$1.07$ m relative to the ground, and those two displacements add "
            "to the $2.5$ m that had to be closed (A1).\\\\n\\\\n"
            "**(c)** With the lift accelerating upward at $a = 1.0$ m "
            "s$^{-2}$, the bolt has acceleration $-g$ while the floor has "
            "acceleration $+a$ (M1). The acceleration of the bolt *relative "
            "to the floor* is therefore $-(g + a) = -10.81$ m s$^{-2}$ "
            "(A1). The shared initial velocity still cancels, so with "
            "$s = \\\\tfrac{1}{2}(g + a)t^2$ the time is $t = \\\\sqrt{2 "
            "\\\\times 2.5/10.81} = \\\\sqrt{0.4625} = 0.680$ s (A1). The "
            "answer differs from (a) because the floor is now accelerating "
            "towards the bolt, so the separation is closed by the sum of the "
            "two accelerations rather than by $g$ alone (A1); using $g$ alone "
            "gives $0.714$ s, which is about $4.7\\\\%$ too long (A1).\\\\n\\\\n"
            "**(d)** The statement is not correct (A1). A frame is not wrong "
            "because it accelerates; it is only harder to use, because "
            "Newton's laws need an extra fictitious force before they apply in "
            "the usual form (A1). Here the lift frame gives the shorter and "
            "cleaner route precisely because the relative acceleration "
            "$g + a$ is the quantity the question is asking about, and a "
            "candidate who insists on working in the ground frame has to carry "
            "two separate accelerations through the algebra to reach the same "
            "place (A1).\\\\n\\\\n"
            "What does matter is that the extra term is accounted for exactly "
            "once. The commonest error is not a choice of frame but a mixture "
            "of the two: taking the bolt's acceleration from the ground frame "
            "and the separation from the lift frame, which silently drops the "
            "floor's acceleration from the calculation."
        ),
        markscheme_notes=(
            "In (a) accept 0.71 s or 0.714 s. The method mark is for "
            "recognising that the bolt is initially at rest relative to the "
            "lift, so a candidate who uses an initial velocity of 2.0 metres "
            "per second downwards here has misread the frame and should lose "
            "it.\\\\n\\\\n"
            "In (b) both initial velocities must be stated as upward; a "
            "candidate who gives the bolt 2.0 metres per second and the floor "
            "zero has reconstructed the ground-frame problem incorrectly. "
            "Credit the cancellation of the shared term even if the subsequent "
            "arithmetic slips, and accept a solution that works with "
            "displacements over the interval rather than with simultaneous "
            "equations.\\\\n\\\\n"
            "In (c) the discriminating mark is for the relative acceleration "
            "being g plus a. Candidates who obtain 0.714 seconds have used g "
            "alone and should be told which acceleration they have left out "
            "rather than simply marked wrong. Allow the answer 0.68 s.\\\\n\\\\n"
            "In (d) do not credit a bare assertion that all frames are "
            "equally valid; require the remark about the fictitious force, or "
            "an equivalent observation that measurements made inside the lift "
            "would not agree with Newton's laws unless it is included. A "
            "candidate who adds that the accelerating frame is more "
            "convenient here has answered the part well.\\n\\n"
            "In (d) a candidate who asserts that the accelerating frame is invalid should be asked what would be different about the prediction; if the answer is nothing, the objection is about convenience rather than correctness, and the script should say so."
        ),
        explanation=(
            "The idea worth carrying away is that a velocity shared by every "
            "object in a problem carries no information about their relative "
            "motion and can be removed at the start. That is why two frames "
            "give the same time, and it is the reason the phrase 'everything "
            "moves together' works. An acceleration shared by every object "
            "would be equally removable, but an acceleration possessed by one "
            "object and not another cannot be, which is exactly what changes "
            "between parts (a) and (c).\\\\n\\\\n"
            "So the discipline is to write down, before calculating, which "
            "quantities each body has and which of them are shared. Doing that "
            "takes a few seconds and removes the need to remember any rule "
            "about frames at all. It also generalises: the same bookkeeping "
            "decides relative-velocity questions about boats and currents, "
            "about aircraft in wind, and about collisions viewed from a moving "
            "observer.\\\\n\\\\n"
            "One caution closes the item. Removing a shared velocity is a "
            "shortcut that works only when it really is shared for the whole "
            "interval in question. If the lift had been slowing down, or had "
            "changed speed part-way through the fall, the cancellation would "
            "hold only piece by piece, and the shortcut applied to the whole "
            "interval would give a wrong answer for a reason that no amount of "
            "careful arithmetic would reveal afterwards.\\n\\n"
            "There is a limiting case that catches people out in the other direction. Suppose the lift cable breaks at the instant the bolt detaches. Both bolt and floor then accelerate downward at g, the relative acceleration is zero, and the bolt never reaches the floor at all; it stays where it is until something else intervenes. That is the same bookkeeping with g appearing on both sides rather than on one, and it shows that the method is about which accelerations are shared rather than about any formula. People in an orbiting spacecraft float for exactly this reason, and it is usually presented as something mysterious when it is only the extreme of the calculation above.\\n\\n"
            "Seen that way, the lift problem and the orbiting spacecraft are the same problem with a different number of shared accelerations."
        ),
        provenance={
            "source_family": "uk-alevel",
            "resource_origin": "A Level mechanics material on relative motion; "
                               "the IB Physics guide for the relevant A.1 "
                               "bullet; IB past-paper corpus held locally "
                               "(backend/data/app.db)",
            "source_url": None,
            "rights": "original",
            "inspired_by": "The standard classroom problem of an object "
                           "released inside a moving lift.",
            "adaptation": "The numerical values, the two-frame comparison, the "
                          "accelerating case with its 4.7 per cent error, the "
                          "figure and the evaluation of frame choice are "
                          "written from scratch. No wording has been copied "
                          "from any source.",
        },
        verification={
            "method": "Closed-form kinematics in two frames; the ground-frame "
                      "displacements are asserted to close the 2.5 m "
                      "separation exactly.",
            "assertions": [
                "approx(sqrt(2.0 * 2.5 / 9.81), 0.713922, 1e-6)",
                "approx(2.0 * sqrt(2.0 * 2.5 / 9.81), 1.427843, 1e-6)",
                "approx(2.0 * sqrt(2.0 * 2.5 / 9.81) - 0.5 * 9.81 * "
                "(sqrt(2.0 * 2.5 / 9.81)) ** 2, -1.072157, 1e-6)",
                "approx(1.427843 + 1.072157, 2.5, 1e-6)",
                "approx(sqrt(2.0 * 2.5 / (9.81 + 1.0)), 0.680099, 1e-6)",
                "approx((0.713922 - 0.680099) / 0.713922 * 100.0, 4.738, 1e-3)",
                "approx(9.81 + 1.0, 10.81, 1e-12)",
                "approx(2.0 - 2.0, 0.0, 1e-12)",
            ],
            "solution_skeleton": [
                "note that the bolt starts at rest relative to the lift",
                "write both positions in the ground frame and cancel the "
                "shared velocity",
                "add the floor's acceleration to gravity for the relative "
                "acceleration",
                "recompute the fall time with the larger relative "
                "acceleration",
            ],
        },
    ))


# ---------------------------------------------------------------------------
# E.5 - more fuel, shorter life
# ---------------------------------------------------------------------------

def it_mass_luminosity_lifetime():
    EXP = 3.5
    assert abs(3.0 ** EXP - 46.7654) < 1e-3
    assert abs(3.0 / 3.0 ** EXP - 0.064150) < 1e-6
    assert abs(0.5 / 0.5 ** EXP - 5.6569) < 1e-4
    assert 3.0 / 3.0 ** EXP < 1.0

    def fig():
        w, h = 660, 300
        sx, sy, ax = L.frame(w, 200, 54, 0.4, 8.0, 0.0, 1.0)
        lum = [(0.4 + 0.08 * i, ((0.4 + 0.08 * i) ** 3.5) / 529.09)
               for i in range(0, 96)]
        life = [(0.4 + 0.08 * i, ((0.4 + 0.08 * i) ** -2.5) / 0.4 ** -2.5)
                for i in range(0, 96)]
        gp = [
            L.svg_open(w, h, "Luminosity and main-sequence lifetime against "
                            "stellar mass, showing that the two curves run in "
                            "opposite directions"),
            L.SVG_FONT,
            ax,
            L.path(lum, sx, sy, colour="#dc2626"),
            L.path(life, sx, sy, colour="#2563eb"),
            L.text(sx(4.2), 26, "mass in solar masses", size=10,
                   colour="#475569"),
            L.text(sx(3.0) + 18, sy(46.7654 / 529.09) - 6,
                   "luminosity, rising steeply", size=10, colour="#dc2626",
                   anchor="start"),
            L.text(sx(6.2), sy(6.0 ** -2.5 / 0.4 ** -2.5) + 16,
                   "lifetime, falling", size=10, colour="#2563eb"),
            L.dot(sx(3.0), sy(46.7654 / 529.09), r=3.2, colour="#dc2626"),
            L.dot(sx(3.0), sy(3.0 ** -2.5 / 0.4 ** -2.5), r=3.2,
                  colour="#2563eb"),
            L.line(sx(3.0), sy(0.0), sx(3.0), sy(1.0), colour="#94a3b8",
                   w=1.0, dash="4 4"),
            L.text(sx(3.0), 44, "3 solar masses", size=10, colour="#475569"),
            L.rect(40, 226, 580, 56, fill="#eff6ff", stroke="#1d4ed8", sw=1.0),
            L.text(330, 246, "fuel available grows as M; the rate of burning "
                             "grows as M to the power 3.5",
                   size=10, colour="#1d4ed8"),
            L.text(330, 266, "so the lifetime falls as M to the power minus "
                             "2.5, and the heaviest stars die first",
                   size=10, colour="#1d4ed8"),
            L.close(),
        ]
        return "".join(gp)

    ITEMS.append(L.build(
        id="PHYS-E.5-901",
        subject="Physics HL",
        syllabus_ref="E.5 Fusion and stars (the mass-luminosity relation for "
                     "main-sequence stars, and stellar lifetimes)",
        topic="Theme E: Nuclear and quantum physics",
        subtopic="E.5 A more massive main-sequence star carries more fuel and "
                 "lives a shorter life, because the luminosity rises far "
                 "faster than the mass",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=4,
        challenge_mechanism="The intuitive direction is wrong, and the item "
                            "asks for the reason rather than merely for the "
                            "number. A star with three times the fuel is "
                            "naturally expected to last longer, and the "
                            "arithmetic reverses that only if the candidate "
                            "compares exponents rather than magnitudes. The "
                            "final part then asks why the stars that live "
                            "longest are not the ones most often observed.",
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": "Reason that a star with three times the mass has "
                          "three times the fuel and therefore lives about "
                          "three times as long.",
            "failure_point": "The lifetime is the fuel divided by the rate of "
                             "burning, so it is proportional to M divided by "
                             "the luminosity, and the luminosity rises as M to "
                             "the power 3.5. The mass appears twice with "
                             "different powers, and the one governing the "
                             "denominator is larger, so the lifetime falls as "
                             "M to the power minus 2.5.",
            "wrong_answer": "A lifetime three times the Sun's, or a lifetime "
                            "shorter than the Sun's by a factor of 3.5 rather "
                            "than by a factor of about sixteen.",
        },
        command_terms=["Determine", "Determine", "Explain", "Evaluate"],
        figure=L.figures(
            "mass-luminosity-lifetime", fig(),
            "Luminosity (red) and main-sequence lifetime (blue) against "
            "stellar mass, each scaled to its value at the mass marked."),
        question=(
            "For main-sequence stars the luminosity $L$ is related to the mass "
            "$M$ by $L \\\\propto M^{3.5}$, with the Sun taken as the "
            "reference: $M = 1.0\\\\,M_{\\\\odot}$ gives $L = "
            "1.0\\\\,L_{\\\\odot}$ and a main-sequence lifetime of "
            "$1.0 \\\\times 10^{10}$ years. The figure shows how luminosity "
            "and lifetime vary with mass."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Determine the luminosity of a main-sequence star of mass "
                     "$3.0\\\\,M_{\\\\odot}$, in solar units."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the main-sequence lifetime of that star, "
                     "assuming the fraction of its mass available as fuel is "
                     "the same as for the Sun."},
            {"label": "c", "marks": 4, "command_term": "Explain",
             "text": "Explain why a star with three times the fuel available "
                     "has a shorter main-sequence life than the Sun. Your "
                     "answer must compare the power of $M$ in the fuel term "
                     "with the power of $M$ in the rate at which it is used."},
            {"label": "d", "marks": 3, "command_term": "Evaluate",
             "text": "Low-mass stars have lifetimes far longer than the age of "
                     "the universe and are the commonest stars that exist. "
                     "Evaluate the claim that a catalogue of stars selected by "
                     "apparent brightness is therefore dominated by "
                     "low-mass stars."},
        ],
        answer=(
            "**(a)** From $L \\\\propto M^{3.5}$ with the Sun as the "
            "reference, $L/L_{\\\\odot} = (M/M_{\\\\odot})^{3.5} = 3.0^{3.5}$ "
            "(M1). Now $3.0^{3.5} = 3.0^3 \\\\times 3.0^{0.5} = 27 \\\\times "
            "1.732 = 46.8$ (A1), so the luminosity is **47 $L_{\\\\odot}$** "
            "(A1). The star radiates nearly fifty times as fast as the Sun "
            "(A1).\\\\n\\\\n"
            "**(b)** The fuel available is proportional to $M$, and the rate "
            "at which it is consumed is proportional to $L$, so the lifetime "
            "is proportional to $M/L$ (M1). Relative to the Sun, "
            "$t/t_{\\\\odot} = (M/M_{\\\\odot})/(L/L_{\\\\odot}) = "
            "3.0/46.8 = 0.0642$ (A1). The lifetime is therefore $0.0642 "
            "\\\\times 1.0 \\\\times 10^{10} = 6.4 \\\\times 10^{8}$ years "
            "(A1), which is about **640 million years**, roughly a sixteenth "
            "of the Sun's (A1).\\\\n\\\\n"
            "**(c)** The fuel scales as $M^1$ while the rate of consumption "
            "scales as $M^{3.5}$, so the lifetime scales as $M^{1-3.5} = "
            "M^{-2.5}$ (M1). The mass appears twice and the two appearances "
            "pull in opposite directions: three times the mass supplies three "
            "times the fuel but also raises the luminosity by a factor of "
            "almost forty-seven, and the second effect wins by a wide margin "
            "(A1). This is not a detail of the exponent being 3.5 rather than "
            "3; any exponent greater than 1 makes more massive stars shorter "
            "lived, and the observed value makes the effect dramatic (A1). A "
            "star of half a solar mass illustrates the other side: "
            "$t \\\\propto 0.5^{-2.5} = 5.66$, so it lives more than five and "
            "a half times as long as the Sun despite having half the fuel "
            "(A1).\\\\n\\\\n"
            "**(d)** The claim is not correct (A1). A catalogue selected by "
            "apparent brightness is biased towards the intrinsically luminous, "
            "because a star of high luminosity is visible from a far greater "
            "distance and so occupies a far larger volume of space (A1). "
            "Since luminosity rises so steeply with mass, that bias falls "
            "almost entirely on massive stars, which are rare and short lived, "
            "so a brightness-limited catalogue is dominated by precisely the "
            "stars that are least typical and least long lived (A1).\\\\n\\\\n"
            "The general lesson is about selection. 'Commonest' and 'most "
            "often observed' are different statements whenever the objects "
            "differ enormously in brightness, and confusing them produces a "
            "picture of the universe that is wrong in a way no amount of "
            "careful measurement of the individual stars will correct.\\n\\n"
            "A useful way to hold the numbers together is to notice that the luminosity ratio and the lifetime ratio multiply to the mass ratio: 46.8 times 0.0642 is 3.0, which is the extra fuel the star started with."
        ),
        markscheme_notes=(
            "In (a) accept 47, 46.8 or 47 solar units. Credit the working "
            "through the square root of three even if the final multiplication "
            "is slightly off. Candidates who cube 3.0 and stop at 27 have "
            "dropped the half power and should lose the accuracy mark only if "
            "they had already been given the method mark.\\\\n\\\\n"
            "In (b) the method mark is for the ratio M over L, so a candidate "
            "who divides the luminosity by the mass has inverted it and earns "
            "nothing here. Accept an answer in years or as a multiple of the "
            "solar lifetime; 6.4 times ten to the eight years and 'one "
            "sixteenth of the Sun's' are both acceptable.\\\\n\\\\n"
            "In (c) the comparison of exponents is the substance. A candidate "
            "who says only that massive stars burn fuel faster has the "
            "physical idea but not the quantitative reason, and should get two "
            "of the four. Require the statement that the two powers of M "
            "oppose each other, or an explicit lifetime proportional to M to "
            "the power minus 2.5.\\\\n\\\\n"
            "In (d) credit any correct statement of the selection effect, "
            "including an argument from the volume of space within which a "
            "star of given luminosity can be seen. Do not credit the claim "
            "that the catalogue is unrepresentative without a reason. A "
            "candidate who notes that the same bias affects surveys of "
            "galaxies and of transient events has answered well.\\n\\n"
            "In (d) do not insist on the phrase selection effect; any correct statement that brightness-limited samples favour luminous objects earns the marks."
        ),
        explanation=(
            "The structure of this result is worth generalising because it "
            "recurs whenever a quantity appears in both a numerator and a "
            "denominator with different powers. Lifetime is stock divided by "
            "rate. Making the stock three times bigger while making the rate "
            "forty-seven times bigger shortens the life, and the only way to "
            "see that reliably is to compare the exponents rather than to "
            "reason about the sizes.\\\\n\\\\n"
            "The same shape turns up wherever a scaling law has an exponent "
            "above one. Doubling the radius of a sphere makes its volume eight "
            "times larger and its surface area four times larger, so the "
            "ratio of surface to volume falls and a large object cools more "
            "slowly than a small one of the same material. Doubling the "
            "thickness of a beam makes it eight times stiffer but only twice "
            "as heavy. In each case the answer is decided by the difference of "
            "two powers, not by the direction of either alone.\\\\n\\\\n"
            "The closing point about selection effects is the one that matters "
            "most outside this topic. Any sample collected through a threshold "
            "is a sample of what crosses the threshold, and when the property "
            "being measured is itself correlated with how easily the object is "
            "detected, the sample is unrepresentative in a systematic and "
            "predictable direction. Noticing that before drawing a conclusion "
            "from the sample is a habit that transfers to every branch of "
            "experimental science.\\n\\n"
            "The exponent difference is also why the conclusion survives changes to the model. If the mass-luminosity exponent were 3 rather than 3.5 the lifetime would scale as M to the power minus 2 and the direction of the result would be unchanged; only its size would differ. What decides the direction is that the exponent exceeds one, and that single comparison is worth remembering because it is robust in a way that the number 3.5 is not. It is equally worth knowing what the relation does not cover: it describes main-sequence stars burning hydrogen in their cores and says nothing about the giant phase, where a different physics sets the luminosity and a different fuel budget sets the clock."
        ),
        provenance={
            "source_family": "uk-alevel",
            "resource_origin": "A Level and introductory astrophysics material "
                               "on the mass-luminosity relation; the IB Physics "
                               "guide for the relevant E.5 bullet; IB "
                               "past-paper corpus held locally "
                               "(backend/data/app.db)",
            "source_url": None,
            "rights": "original",
            "inspired_by": "The empirical main-sequence relation L proportional "
                           "to M to the power 3.5 and the lifetime scaling that "
                           "follows from it.",
            "adaptation": "The numerical values, the half-solar-mass "
                          "comparison, the exponent comparison in (c), the "
                          "selection-effect evaluation and the figure are "
                          "written from scratch. No wording or data has been "
                          "taken from any source.",
        },
        verification={
            "method": "Closed-form evaluation of the mass-luminosity relation "
                      "and the lifetime ratio; the exponent difference is "
                      "asserted directly.",
            "assertions": [
                "approx(3.0 ** 3.5, 46.7654, 1e-3)",
                "approx(3.0 / 3.0 ** 3.5, 0.064150, 1e-6)",
                "approx(0.064150 * 1e10, 6.415e8, 1e6)",
                "approx(0.5 ** 3.5, 0.088388, 1e-6)",
                "approx(0.5 / 0.5 ** 3.5, 5.6569, 1e-4)",
                "approx(1.0 - 3.5, -2.5, 1e-12)",
                "approx(3.0 ** -2.5, 0.064150, 1e-6)",
                "approx(6.0 ** 3.5, 529.090, 1e-2)",
            ],
            "solution_skeleton": [
                "raise the mass ratio to the power 3.5 for the luminosity",
                "divide the mass ratio by the luminosity ratio for the "
                "lifetime",
                "subtract the exponents to get the lifetime scaling",
                "compare which of the two powers of mass dominates",
                "consider whether a brightness threshold biases the sample",
            ],
        },
    ))


for _fn in (it_dropped_on_spring, it_string_wave_power,
            it_max_power_efficiency, it_bolt_in_lift,
            it_mass_luminosity_lifetime):
    _fn()
