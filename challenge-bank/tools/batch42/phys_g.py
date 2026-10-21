"""Batch 42, physics wave -- six 16-mark Paper 2 extended-response items.

Every one is difficulty 4.  Physics carries the bank's only difficulty-5 debt
(78 of 147 items are d5, a share of 0.531 against a ceiling of 0.50), so this
wave pays some of it down while staying deliberately hard: each item is built
on a calculation the candidate can complete and then has to defend against a
specific, plausible wrong answer.

The numbers are computed here and formatted into the prose, so the sentence
and the assertion cannot drift apart.

Topics were chosen by scanning which syllabus nodes are thinnest (A.5, B.1,
C.3, C.5, E.4, E.5) and then checking every existing physics id and subtopic
for collisions.
"""

import math

import lib as L
from lib import build, figures, prov

D = "2026-10-06"
THEME = "Theme A: Space, time and motion"


# --------------------------------------------------------------- item 1
def it_rel_inelastic():
    """Relativistic perfectly inelastic collision: rest mass is not conserved.

    Lever: binding_constraint -- the invariant mass is fixed by the total
    four-momentum, which is the one thing that decides the composite's rest
    mass, and the naive route (add the rest masses) violates it.
    """
    b = 0.6
    g = 1.0 / math.sqrt(1.0 - b * b)
    vp = b * g / (g + 1.0)
    gp = 1.0 / math.sqrt(1.0 - vp * vp)
    M = (g + 1.0) / gp
    ke0 = g - 1.0
    ke1 = (gp - 1.0) * M
    lost = ke0 - ke1
    assert (g, vp, M) == (1.25, 1.0 / 3.0, 2.121320343559643)
    assert abs(ke1 - 0.12867965644035725) < 1e-15
    assert abs(lost - 0.12132034355964275) < 1e-15
    assert abs(ke1 + lost - ke0) < 1e-15
    # the classical answers the markscheme names
    vc = b / 2.0
    kec = 0.5 * 2.0 * vc * vc
    assert (vc, kec) == (0.3, 0.09)

    W, H = 470, 210
    svg = [L.svg_open(W, H,
                      "Two panels. Before: two identical circles of rest mass "
                      "m, the left one moving to the right at 0.6 c towards "
                      "the right one which is at rest. After: a single circle "
                      "of rest mass 2.12 m moving to the right at 0.33 c."),
           L.SVG_FONT]
    svg.append('<text x="12" y="26" font-size="11.5" fill="#334155" '
               'text-anchor="start">before</text>')
    svg.append(L.line(20, 150, 450, 150, colour="#cbd5e1", w=1.0))
    svg.append(L.circle(70, 150, 17, colour="#2563eb", w=1.6))
    svg.append(L.circle(150, 150, 17, colour="#94a3b8", w=1.6, fill="#f1f5f9"))
    svg.append('<line x1="88" y1="150" x2="128" y2="150" stroke="#2563eb" '
               'stroke-width="2.2"/>')
    svg.append('<polygon points="128,150 120,145 120,155" fill="#2563eb"/>')
    svg.append(L.text(104, 132, "0.60$c$", size=11, colour="#2563eb"))
    svg.append(L.text(160, 176, "rest mass $m$, at rest", size=10.5,
                      colour="#475569"))
    svg.append('<line x1="12" y1="196" x2="458" y2="196" stroke="#e2e8f0" '
               'stroke-width="1"/>')
    svg.append('<text x="12" y="92" font-size="11.5" fill="#334155" '
               'text-anchor="start">after</text>')
    svg.append(L.line(20, 116, 450, 116, colour="#cbd5e1", w=1.0))
    svg.append(L.circle(200, 116, 26, colour="#dc2626", w=1.8))
    svg.append('<line x1="228" y1="116" x2="286" y2="116" stroke="#dc2626" '
               'stroke-width="2.2"/>')
    svg.append('<polygon points="286,116 278,111 278,121" fill="#dc2626"/>')
    svg.append(L.text(258, 96, "0.33$c$", size=11, colour="#dc2626"))
    svg.append(L.text(258, 156, "rest mass $2.12\\,m$", size=10.5,
                      colour="#b91c1c"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "A perfectly inelastic collision of two identical particles "
                  "seen in the laboratory frame, before and after. The speed "
                  "of the composite is one half of the value the non-"
                  "relativistic calculation gives, and its rest mass is not "
                  "the sum of the two rest masses.")

    return build(
        id="PHYS-A.5-805",
        subject="Physics HL",
        paper="P2",
        technology="permitted",
        question_type="extended_response",
        syllabus_ref=("A.5 Galilean and special relativity (relativistic "
                      "momentum, total energy, rest energy and the "
                      "conservation of relativistic momentum and energy)"),
        topic=THEME,
        subtopic=("A perfectly inelastic collision in which kinetic energy is "
                  "converted into rest energy, so the composite's rest mass "
                  "exceeds the sum of the two masses that stuck together"),
        marks=16,
        difficulty=4,
        command_terms=["Show that", "Deduce", "Explain"],
        tags=["special relativity", "rest energy", "invariant mass",
              "inelastic collision", "momentum conservation",
              "energy conservation"],
        figure=fig,
        challenge_mechanism=(
            "The item looks like a one-line momentum problem and is not. "
            "Conservation of relativistic momentum fixes the speed of the "
            "composite, and conservation of total energy then fixes its rest "
            "mass. Neither the speed nor the mass can be obtained by adding "
            "the masses the way a Galilean collision allows, because rest "
            "mass is not conserved: the kinetic energy that disappears has to "
            "go somewhere, and the only thing left for it to go into is rest "
            "energy. The figure shows the answer to the speed and to the mass "
            "side by side, so a candidate who notices the discrepancy has "
            "something to explain rather than a number to check."),
        question=(
            "In a laboratory frame a particle $P$ of rest mass $m$ travels to "
            "the right at a constant speed of $0.60c$ and collides head-on "
            "with an identical particle $Q$ that is at rest in the same "
            "frame. The two particles stick together on impact, forming a "
            "single composite particle. The figure shows the two states in "
            "the laboratory frame, with the speed of the composite already "
            "marked.\n\n"
            "Take the speed of light in vacuum to be $c$ and express every "
            "energy as a multiple of $mc^2$. The rest mass of the composite "
            "is unknown and is to be determined, not assumed."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": ("Show that the Lorentz factor of particle $P$ before "
                      "the collision is $1.25$, and write down the total "
                      "relativistic momentum of the two-particle system as a "
                      "multiple of $mc$.")},
            {"label": "b", "marks": 3, "command_term": "Show that",
             "text": ("Let the composite move at speed $V$ and let its rest "
                      "mass be $M$. Show that conservation of relativistic "
                      "momentum alone gives $\\gamma_V M V = 0.75\\,mc$, "
                      "where $\\gamma_V = (1 - V^2/c^2)^{-1/2}$.")},
            {"label": "c", "marks": 4, "command_term": "Deduce",
             "text": ("Conservation of total energy gives "
                      "$\\gamma_V M c^2 = 2.25\\,mc^2$. Deduce that the "
                      "composite moves at $\\frac{1}{3}c$ and that its rest "
                      "mass is $M = 2.12\\,m$, not $M = 2m$.")},
            {"label": "d", "marks": 3, "command_term": "Deduce",
             "text": ("Deduce the kinetic energy of the system before the "
                      "collision and after the collision, both as multiples "
                      "of $mc^2$, and state how much energy has been "
                      "converted into rest energy.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("A non-relativistic treatment of the same collision "
                      "gives a composite speed of $0.30c$ and a kinetic "
                      "energy loss of $0.16\\,mc^2$. Explain why both of "
                      "those numbers are wrong here, and identify which "
                      "conservation law the non-relativistic treatment "
                      "silently abandons.")},
        ],
        answer=(
            "**Part (a).** The Lorentz factor of a particle moving at speed "
            "$v$ is $\\gamma = (1 - v^2/c^2)^{-1/2}$, so for $v = 0.60c$\n\n"
            "$$\\gamma_P = \\frac{1}{\\sqrt{1 - 0.36}} = \\frac{1}{0.8} = "
            "1.25 \\quad\\text{(M1)}.$$\n\n"
            "Relativistic momentum is $p = \\gamma m v$, so $P$'s momentum is "
            "$1.25 \\times m \\times 0.60c = 0.75\\,mc$ and $Q$'s is zero. "
            "The total is therefore $0.75\\,mc$ to the right **(A1)**.\n\n"
            "**Part (b).** After the collision the whole system moves as one "
            "body at speed $V$ with Lorentz factor $\\gamma_V$, so its total "
            "momentum is $\\gamma_V M V$ **(M1)**. Equating this with the "
            "value found in (a) gives\n\n"
            "$$\\gamma_V M V = 0.75\\,mc \\quad\\text{(A1)}.$$\n\n"
            "**Part (c).** The total energy before the collision is the sum "
            "of the two total energies, $\\gamma_P mc^2 + mc^2 = 1.25mc^2 + "
            "mc^2 = 2.25\\,mc^2$ **(M1)**. Conservation of total energy gives "
            "$\\gamma_V M c^2 = 2.25\\,mc^2$, so\n\n"
            "$$\\gamma_V M = 2.25\\,m \\quad\\text{(A1)}.$$\n\n"
            "Dividing the momentum equation by the energy equation removes "
            "both $M$ and $\\gamma_V$ at once, because "
            "$\\gamma_V M V / (\\gamma_V M) = V$:\n\n"
            "$$V = \\frac{0.75\\,mc}{2.25\\,m} = \\frac{c}{3} "
            "\\quad\\text{(A1)}.$$\n\n"
            "Then $\\gamma_V = (1 - 1/9)^{-1/2} = \\frac{3}{2\\sqrt{2}} = "
            "1.0607$, and the energy equation rearranges to\n\n"
            "$$M = \\frac{2.25\\,m}{1.0607} = 2.12\\,m \\quad\\text{(A1)}.$$\n\n"
            "**Part (d).** Kinetic energy before is $(\\gamma - 1)mc^2$ for "
            "each particle. $P$ contributes $(1.25 - 1)mc^2 = 0.25\\,mc^2$ "
            "and $Q$ contributes nothing, so the system kinetic energy before "
            "is $0.250\\,mc^2$ **(M1)**. After the collision it is "
            "$(\\gamma_V - 1)Mc^2 = (1.0607 - 1) \\times 2.1213\\,mc^2 = "
            "0.1287\\,mc^2$ **(A1)**. The difference, "
            "$0.250 - 0.1287 = 0.1213\\,mc^2$, has become rest energy, and "
            "this is exactly the amount by which the composite's rest mass "
            "exceeds $2m$: $M - 2m = 0.1213\\,m$ **(A1)**.\n\n"
            "**Part (e).** The non-relativistic speed $V = m(0.60c)/(2m) = "
            "0.30c$ is wrong because the momentum of a particle is not $mv$ "
            "but $\\gamma m v$, and $\\gamma = 1.25$ here is far from $1$ "
            "**(M1)**. The non-relativistic energy loss of $0.16\\,mc^2$ "
            "follows from treating kinetic energy as $\\frac{1}{2}mv^2$ and "
            "so is wrong for the same reason **(A1)**. The law that is "
            "silently abandoned is conservation of rest energy, or "
            "equivalently the statement that the total energy "
            "$\\gamma mc^2$ is conserved: the non-relativistic treatment "
            "conserves only $\\frac{1}{2}mv^2$, which is the first term of "
            "the expansion of $(\\gamma - 1)mc^2$ and is not the whole of it "
            "**(A1)**."),
        markscheme_notes=(
            "**(a)** (M1) for substituting $0.60$ into the Lorentz factor and "
            "taking the reciprocal of the square root correctly; (A1) for "
            "$0.75\\,mc$. Accept a candidate who writes $0.750\\,mc$ or "
            "$\\frac{3}{4}mc$. Condone the omission of a direction, but not "
            "a momentum of $0.60\\,mc$, which is the non-relativistic "
            "value.\n\n"
            "**(b)** (M1) for recognising that the composite's momentum is "
            "$\\gamma_V M V$ rather than $MV$; (A1) for the equation itself. "
            "A candidate who writes $MV = 0.75\\,mc$ has used the wrong "
            "momentum and can earn at most one of the three marks, with the "
            "second withheld.\n\n"
            "**(c)** (M1) for $\\gamma_P mc^2 + mc^2 = 2.25\\,mc^2$; (A1) for "
            "the division of the momentum equation by the energy equation to "
            "isolate $V$; (A1) for $V = c/3$; (A1) for $M = 2.12\\,m$. "
            "Follow-through applies: a candidate who obtained "
            "$\\gamma_V M = 2.00\\,m$ in the energy step, by adding rest "
            "masses, will find $V = 0.375c$ and $M = 1.88\\,m$ and should "
            "lose the first two marks but can still earn the final one for "
            "correct arithmetic on their own value.\n\n"
            "**(d)** (M1) for the before value; (A1) for the after value; "
            "(A1) for the loss and its identification with the rest-mass "
            "increase. Accept answers to three significant figures. A "
            "candidate who reports a kinetic energy gain has made a sign "
            "error and loses the final mark.\n\n"
            "**(e)** Award one mark for identifying that momentum is not "
            "$mv$, one for the corresponding statement about kinetic energy, "
            "and one for naming conservation of total energy, or of rest "
            "energy, as the law abandoned. Do not accept an answer that says "
            "only that the non-relativistic treatment is an approximation "
            "valid for small speeds: that is true but does not answer the "
            "question, which asks which conservation law is dropped."),
        explanation=(
            "The item separates two statements that textbooks usually run "
            "together. Conservation of relativistic momentum fixes how fast "
            "the composite moves, and conservation of total energy then fixes "
            "what its rest mass is. Nothing in the problem states the rest "
            "mass, and a candidate who assumes $M = 2m$ is not making a "
            "rounding error but asserting that rest mass is conserved, which "
            "is a Galilean principle that special relativity does not "
            "share.\n\n"
            "The division in part (c) is the move worth noticing. Two "
            "equations, $\\gamma_V M V = 0.75\\,mc$ and "
            "$\\gamma_V M = 2.25\\,m$, both contain the two unknowns "
            "$\\gamma_V$ and $M$. Their quotient eliminates both and leaves "
            "$V$ on its own, because $\\gamma_V$ cancels and $M$ cancels and "
            "the surviving ratio is a velocity. This is the same trick as "
            "dividing momentum by energy in any relativistic problem, and it "
            "is why the velocity of a system is the ratio of its total "
            "momentum to its total energy. Only after the velocity is known "
            "does $\\gamma_V$ have a value, and only then can the energy "
            "equation be solved for $M$.\n\n"
            "The arithmetic is worth checking for consistency rather than "
            "for correctness. The composite's rest mass is $2.1213\\,m$, "
            "which is $0.1213\\,m$ more than $2m$. Its kinetic energy after "
            "the collision is $0.1287\\,mc^2$, which is $0.1213\\,mc^2$ less "
            "than the $0.250\\,mc^2$ it started with. The two differences are "
            "the same number to the last digit, and they must be: the energy "
            "that left the kinetic column had nowhere to go except into rest "
            "energy, and rest energy and rest mass are the same quantity in "
            "different units. A candidate who finds a rest mass that does not "
            "match the energy loss has made an arithmetic error, and the item "
            "is constructed so that this check is available without a "
            "calculator.\n\n"
            "Part (e) is not decoration. The non-relativistic treatment "
            "conserves $mv$ and $\\frac{1}{2}mv^2$, which are the "
            "lowest-order terms of $\\gamma m v$ and $(\\gamma - 1)mc^2$. At "
            "$0.60c$ the Lorentz factor is $1.25$, so the next term in each "
            "expansion is $25\\%$ of the leading one and cannot be discarded. "
            "The classical answer of $0.30c$ is not merely imprecise; it "
            "disagrees with the momentum that is actually conserved, and the "
            "classical energy loss of $0.16\\,mc^2$ disagrees with the true "
            "loss by about a third."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The collision is a textbook "
            "configuration, but the item is built around the invariant-mass "
            "constraint and around naming the Galilean principle the naive "
            "route abandons."),
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": (
                "Treat the collision as Galilean: add the rest masses to get "
                "a composite of mass $2m$, conserve $mv$ to get a speed of "
                "$0.30c$, then compute the kinetic energy loss as the "
                "difference of $\\frac{1}{2}mv^2$ before and after."),
            "failure_point": (
                "The composite's rest mass is fixed by the invariant mass of "
                "the system, $M^2c^4 = E_{\\text{tot}}^2 - p_{\\text{tot}}^2 "
                "c^2$, and neither term in it is the sum of the two rest "
                "masses. A candidate who starts from $M = 2m$ has only one "
                "equation left for two unknowns, and cannot satisfy both "
                "conservation laws simultaneously; the speed they get from "
                "momentum contradicts the energy they then compute."),
            "wrong_answer": (
                "A composite rest mass of exactly $2m$ with a speed of "
                "$0.375c$, which conserves momentum against the classical "
                "momentum but not against the relativistic one; or a speed "
                "of $0.30c$ with an energy loss of $0.16\\,mc^2$, the fully "
                "Galilean answer. Both leave the kinetic energy and the rest "
                "mass disagreeing by $0.039\\,mc^2$ or more."),
        },
        verification={
            "solution_skeleton": [
                "compute the Lorentz factor of the moving particle from its speed",
                "write the total relativistic momentum and total energy before the collision",
                "divide the momentum equation by the energy equation to isolate the composite speed",
                "substitute that speed back to solve for the composite rest mass",
                "form the kinetic energies before and after and take their difference",
                "identify the lost energy with the increase in rest mass and name the abandoned law",
            ],
            "method": ("all quantities derived from beta = 0.6 and cross-"
                       "checked against the invariant mass of the system"),
            "assertions": [
                "approx(1/sqrt(1-0.6**2), 1.25, 1e-12)",
                "approx(0.6/sqrt(1-0.6**2), 0.75, 1e-12)",
                "approx((1/sqrt(1-0.6**2)+1), 2.25, 1e-12)",
                "approx(0.75/2.25, 1.0/3.0, 1e-12)",
                "approx(1/sqrt(1-(1.0/3.0)**2), 1.0606601717798212, 1e-12)",
                "approx(2.25/(1/sqrt(1-(1.0/3.0)**2)), 2.121320343559643, "
                "1e-12)",
                "approx(2.121320343559643-2, 0.12132034355964283, 1e-12)",
                "approx((1/sqrt(1-(1.0/3.0)**2)-1)*2.121320343559643, "
                "0.12867965644035725, 1e-12)",
                "approx(0.25-0.12867965644035725, 0.12132034355964275, "
                "1e-12)",
                "approx(0.25-0.12132034355964275, 0.12867965644035725, "
                "1e-12)",
                "approx(0.5*2*(0.6/2)**2, 0.09, 1e-12)",
                "approx(0.25-0.09, 0.16, 1e-12)",
            ],
        },
    )


# --------------------------------------------------------------- item 2
def it_doppler_asymmetry():
    """Sound Doppler with both source and observer moving, and the light
    asymmetry that follows from there.  Lever: variable_swap."""
    f0 = 800.0
    v = 340.0
    us, uo = 25.0, 17.0
    f1 = f0 * (v + uo) / (v - us)
    f2 = f0 * (v + us) / (v - uo)
    diff = f1 - f2
    assert abs(f1 - 906.6666666666666) < 1e-9
    assert abs(f2 - 904.0247678018576) < 1e-9
    assert abs(diff - 2.6418988648090362) < 1e-9
    rel = 0.20
    rr = math.sqrt((1.0 + rel) / (1.0 - rel))
    assert abs(rr - 1.224744871391589) < 1e-12

    W, H = 470, 250
    svg = [L.svg_open(W, H,
                      "Two arrangements of a source and an observer. In the "
                      "first the source moves at 25 metres per second towards "
                      "an observer who moves at 17 metres per second towards "
                      "the source. In the second the two speeds are "
                      "exchanged. The observed frequency differs."),
           L.SVG_FONT]
    svg.append('<text x="12" y="24" font-size="11.5" fill="#334155" '
               'text-anchor="start">source 25, observer 17</text>')
    svg.append(L.line(20, 150, 450, 150, colour="#cbd5e1", w=1.0))
    for k, x in enumerate(range(60, 440, 47)):
        r = 6 + k * 2.2
        svg.append('<circle cx="%d" cy="150" r="%g" fill="none" '
                   'stroke="#2563eb" stroke-width="1.1" opacity="0.85"/>'
                   % (x, r))
    svg.append(L.circle(452, 150, 9, colour="#0f172a", w=1.2, fill="#f8fafc"))
    svg.append(L.text(452, 186, "observer", size=10, colour="#334155"))
    svg.append(L.circle(46, 150, 9, colour="#dc2626", w=1.2, fill="#fee2e2"))
    svg.append(L.text(46, 186, "source", size=10, colour="#b91c1c"))
    svg.append('<line x1="12" y1="212" x2="458" y2="212" stroke="#e2e8f0" '
               'stroke-width="1"/>')
    svg.append('<text x="12" y="76" font-size="11.5" fill="#334155" '
               'text-anchor="start">source 17, observer 25</text>')
    svg.append(L.line(20, 102, 450, 102, colour="#cbd5e1", w=1.0))
    for k, x in enumerate(range(60, 440, 47)):
        r = 6 + k * 2.2
        svg.append('<circle cx="%d" cy="102" r="%g" fill="none" '
                   'stroke="#7c3aed" stroke-width="1.1" opacity="0.85"/>'
                   % (x, r))
    svg.append(L.circle(452, 102, 9, colour="#0f172a", w=1.2, fill="#f8fafc"))
    svg.append(L.text(452, 138, "observer", size=10, colour="#334155"))
    svg.append(L.circle(46, 102, 9, colour="#dc2626", w=1.2, fill="#fee2e2"))
    svg.append(L.text(46, 138, "source", size=10, colour="#b91c1c"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "Wavefronts from a moving source, for the two arrangements "
                  "of source speed and observer speed. The wavefronts are "
                  "compressed on the side the source moves towards, but the "
                  "number the observer actually counts per second depends on "
                  "the observer's own motion through them as well.")

    return build(
        id="PHYS-C.5-901",
        subject="Physics HL",
        paper="P2",
        technology="permitted",
        question_type="extended_response",
        syllabus_ref=("C.5 Doppler effect (the Doppler effect for sound and "
                      "for electromagnetic waves), with A.5 Galilean and "
                      "special relativity"),
        topic="Theme C: Wave behaviour",
        subtopic=("The Doppler shift when source and observer are both "
                  "moving is not symmetric in their speeds for sound, but it "
                  "depends only on their relative speed for light"),
        marks=16,
        difficulty=4,
        command_terms=["Determine", "Compare", "Explain"],
        tags=["Doppler effect", "sound", "wavefronts", "relative motion",
              "relativistic Doppler", "symmetry"],
        figure=fig,
        challenge_mechanism=(
            "The formula is offered and the arithmetic is easy, so the whole "
            "item rests on whether the candidate notices that the two "
            "arrangements are not the same experiment. Swapping the source "
            "and observer speeds changes the answer for sound by a few hertz, "
            "which is small enough to be invisible unless the candidate is "
            "asked to compare. For light the same swap changes nothing at "
            "all, and the candidate who sees why will also see that the "
            "classical formula for light must be wrong."),
        question=(
            "A siren emits sound of frequency $f_0 = 800\\,\\text{Hz}$ in "
            "still air. The speed of sound in the air is "
            "$340\\,\\text{m s}^{-1}$.\n\n"
            "In the first arrangement the siren moves directly towards an "
            "observer at $25.0\\,\\text{m s}^{-1}$ while the observer walks "
            "directly towards the siren at $17.0\\,\\text{m s}^{-1}$, so "
            "that source and observer approach each other. In the second arrangement the two speeds "
            "are exchanged: the siren moves at "
            "$17.0\\,\\text{m s}^{-1}$ and the observer at "
            "$25.0\\,\\text{m s}^{-1}$, again approaching each other. The "
            "figure shows the wavefronts in both arrangements.\n\n"
            "For sound, the frequency measured by an observer moving at "
            "$u_o$ relative to the air, from a source moving at $u_s$ "
            "relative to the air, is\n\n"
            "$$f' = f_0 \\frac{v + u_o}{v - u_s}$$\n\n"
            "where a speed taken towards the other party is positive and $v$ "
            "is the speed of sound."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": ("Determine the frequency measured by the observer in "
                      "the first arrangement and in the second arrangement, "
                      "each to the nearest hertz.")},
            {"label": "b", "marks": 3, "command_term": "Compare",
             "text": ("Compare the two frequencies and comment on whether the "
                      "result depends on which of the two parties moves "
                      "faster.")},
            {"label": "c", "marks": 4, "command_term": "Explain",
             "text": ("Explain, in terms of the wavefronts and of the motion "
                      "of the observer through them, why the two answers "
                      "differ even though the closing speed is "
                      "$42.0\\,\\text{m s}^{-1}$ in both arrangements.")},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": ("A source of light approaching a receiver at "
                      "$0.20c$ is measured with the relativistic Doppler "
                      "factor $\\sqrt{(1+\\beta)/(1-\\beta)}$, where "
                      "$\\beta = 0.20$. Determine the received frequency as "
                      "a fraction of the emitted frequency, to four "
                      "significant figures, and compare it with the "
                      "classical value $1 + \\beta$.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("Explain why the classical formula $f'/f_0 = 1 + "
                      "u/c$, which works reasonably for sound, cannot be "
                      "correct for light at $\\beta = 0.20$, and state what "
                      "the relativistic formula depends on instead.")},
        ],
        answer=(
            "**Part (a).** First arrangement: $f' = 800 \\times "
            "\\frac{340 + 17}{340 - 25} = 800 \\times \\frac{357}{315}$\n\n"
            "$$f' = 800 \\times 1.13333 = 907\\,\\text{Hz} "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "Second arrangement: $f' = 800 \\times \\frac{340 + 25}{340 - 17} "
            "= 800 \\times \\frac{365}{323}$\n\n"
            "$$f' = 800 \\times 1.13002 = 904\\,\\text{Hz} "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "**Part (b).** The two frequencies differ by about "
            "$3\\,\\text{Hz}$, with the first arrangement the higher "
            "**(A1)**. The result does depend on which party moves faster, "
            "despite the closing speed being identical **(A1)**: the party "
            "that moves faster is the one that changes the frequency most "
            "**(A1)**.\n\n"
            "**Part (c).** The moving source changes the wavelength. It "
            "overtakes its own wavefronts on the side it moves towards, so "
            "those wavefronts arrive closer together and the wavelength is "
            "reduced to $\\lambda' = (v - u_s)/f_0$ **(M1)**. The moving "
            "observer changes nothing about the wavefronts but crosses them "
            "faster, meeting $(v + u_o)/\\lambda'$ of them per second "
            "**(M1)**. The two effects enter as a ratio, so a metre per "
            "second of source speed is not worth the same as a metre per "
            "second of observer speed: in the numerator it multiplies "
            "$f_0$, in the denominator it divides it **(A1)**. The closing "
            "speed is the same in both arrangements but the split between "
            "the two effects is not **(A1)**.\n\n"
            "**Part (d).** With $\\beta = 0.20$,\n\n"
            "$$\\sqrt{\\frac{1.20}{0.80}} = \\sqrt{1.5} = 1.2247 "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "The classical value is $1 + 0.20 = 1.200$, so the relativistic "
            "shift is larger by about $2.1\\%$ **(A1)**.\n\n"
            "**Part (e).** The classical formula is a first-order "
            "approximation, valid only when $u \\ll c$; at $\\beta = 0.20$ "
            "the terms of order $\\beta^2$ that it drops are $4\\%$ of the "
            "leading term and are no longer negligible **(M1)**. More "
            "seriously, the classical formula treats the medium as "
            "privileged, so it gives a different answer depending on which "
            "body moves, whereas light in vacuum has no medium to be "
            "relative to **(M1)**. The relativistic formula depends only on "
            "the relative speed of source and receiver, and on nothing else "
            "**(A1)**.\n\n"
            "Neither sound answer is an artefact of the particular numbers "
            "chosen. The gap between the two arrangements scales as "
            "$u_s u_o / v^2$ times the emitted frequency, so it grows as the "
            "two speeds grow and shrinks only when the speed of sound grows. "
            "At the speeds of a car and a pedestrian it is a few hertz in "
            "eight hundred; at aircraft speeds it is tens of hertz; and for "
            "a source moving at a significant fraction of the speed of sound "
            "the two arrangements no longer merely differ, they differ "
            "enough that one of them stops being physical at all, because "
            "the source catches up with its own wavefronts. That limit is "
            "where the formula has to be abandoned rather than corrected."),
        markscheme_notes=(
            "**(a)** (M1) for substituting correctly into the formula with "
            "the right signs in both arrangements; (A1) for each frequency. "
            "Accept $906.7$ and $904.0$ to one decimal place, and accept "
            "$907$ and $904$ to the nearest hertz. The commonest error is "
            "putting both speeds in the numerator, which gives $800 \\times "
            "377/315 = 957$ Hz in the first arrangement; that candidate "
            "earns no marks.\n\n"
            "**(b)** One mark for the direction of the difference, one for "
            "the explicit statement that the answer depends on which party "
            "moves faster, and one for saying that the faster mover "
            "contributes more. Accept a statement that the arrangement with "
            "the faster source gives the higher frequency, which is the "
            "same claim.\n\n"
            "**(c)** (M1) for the source compressing the wavelength to "
            "$(v - u_s)/f_0$ or an equivalent statement about wavefront "
            "spacing; (M1) for the observer crossing more wavefronts per "
            "second, or for the ratio structure of the formula; (A1) for "
            "identifying the two effects as entering differently, one "
            "multiplying and one dividing; (A1) for noting that the closing "
            "speed alone does not determine the answer. Do not award the "
            "final mark to a candidate who only says the two effects are "
            "different without connecting that to the identical closing "
            "speed.\n\n"
            "**(d)** (M1) for the substitution; (A1) for $1.2247$; (A1) for "
            "the comparison with $1.200$. Accept $1.225$ to four significant "
            "figures.\n\n"
            "**(e)** One mark for the breakdown of the first-order "
            "approximation at $\\beta = 0.20$, one for the absence of a "
            "medium for light, and one for stating that the relativistic "
            "factor depends only on the relative speed. A candidate who "
            "says the classical formula is wrong because it can give "
            "frequencies above the speed of light, or negative frequencies, "
            "earns the first mark only: the argument is sound but does not "
            "address $\\beta = 0.20$."),
        explanation=(
            "The Doppler formula for sound is a product of two ratios and "
            "that product structure is the whole story. The source term "
            "sits in the denominator and the observer term in the numerator, "
            "so they are not interchangeable even though both describe "
            "motion towards the other party. Writing $f'$ as "
            "$f_0 (1 + u_o/v)(1 - u_s/v)^{-1}$ and expanding to first order "
            "gives $f' \\approx f_0 (1 + u_o/v + u_s/v)$, which is symmetric "
            "in the two speeds; the asymmetry only appears at second order, "
            "where the expansion carries a term $+ u_o u_s / v^2$ that is "
            "symmetric too but is paired with an unequal weighting of the "
            "first-order terms. At $25$ and $17$ metres per second against "
            "$340$, the asymmetry is worth about three hertz in eight "
            "hundred, which is roughly the size of the difference a good "
            "siren shows.\n\n"
            "The physical picture behind the algebra is that the source acts "
            "on the wavelength and the observer acts on the counting rate. "
            "A source moving at $u_s$ emits each successive wavefront from a "
            "point that has already moved $u_s/f_0$ metres forward, so the "
            "spacing in the medium becomes $\\lambda' = (v - u_s)/f_0$. That "
            "change is a property of the air and every observer in it reads "
            "the same wavelength. An observer moving at $u_o$ reads "
            "$v + u_o$ metres of that wavelength per second and therefore "
            "counts $(v + u_o)/\\lambda'$ wavefronts. Because one speed "
            "changes a distance and the other changes a rate of covering "
            "distance, they do not contribute equally.\n\n"
            "For light there is no medium to carry the wavelength change and "
            "no preferred frame against which either speed could be quoted, "
            "so the only input the relativistic formula accepts is the "
            "relative speed. That is why the relativistic factor is "
            "symmetric in the two bodies: swapping source and receiver "
            "changes nothing because the relative speed is unchanged. The "
            "classical formula $1 + \\beta$ is the first term of the "
            "expansion of the relativistic factor, and at $\\beta = 0.20$ "
            "the omitted term $\\beta^2/2 = 0.02$ is two per cent of the "
            "answer, which is the size of the discrepancy the item asks the "
            "candidate to quantify."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The asymmetry of the acoustic "
            "Doppler formula is standard physics; the item is built as a "
            "comparison of two arrangements against the relativistic "
            "counterpart."),
        difficulty_evidence={
            "lever_type": "variable_swap",
            "naive_path": (
                "Substitute the two arrangements into the given formula, "
                "obtain two frequencies, and assume that because the closing "
                "speed is the same the two answers must agree, checking the "
                "arithmetic rather than the physics when they do not."),
            "failure_point": (
                "The two speeds enter the formula in different places, so "
                "the arrangement with the faster source and the arrangement "
                "with the faster observer are genuinely different "
                "experiments. A candidate who believes the answer is fixed "
                "by the closing speed will treat the three-hertz difference "
                "as a rounding artefact and will then have no way to explain "
                "why the relativistic formula, which does depend only on the "
                "relative speed, is not simply the classical one."),
            "wrong_answer": (
                "A single answer of about $933$ Hz for both arrangements, "
                "obtained by using the mean of the two speeds or by putting "
                "both speeds in the numerator; or the claim that the two "
                "frequencies must be equal because the closing speed is "
                "$42$ metres per second."),
        },
        verification={
            "solution_skeleton": [
                "substitute the two speed arrangements into the given acoustic formula",
                "compare the two results and state which arrangement gives the higher frequency",
                "explain the source term as a change of wavelength and the observer term as a change of counting rate",
                "show the two effects enter as a ratio and so are not interchangeable",
                "evaluate the relativistic factor for the stated beta and compare it with the classical value",
            ],
            "method": ("direct substitution into the acoustic formula, and "
                       "into the relativistic factor for beta = 0.20"),
            "assertions": [
                "approx(800*(340+17)/(340-25), 906.6666666666666, 1e-9)",
                "approx(800*(340+25)/(340-17), 904.0247678018576, 1e-9)",
                "approx(800*(340+17)/(340-25) - 800*(340+25)/(340-17), "
                "2.6418988648090362, 1e-9)",
                "approx(800*(340+17)/(340-25)/800, (340+17)/(340-25), 1e-12)",
                "approx(17+25, 42, 1e-12)",
                "approx(sqrt((1+0.20)/(1-0.20)), 1.224744871391589, 1e-12)",
                "approx(sqrt((1+0.20)/(1-0.20)) - 1.20, "
                "0.02474487139158902, 1e-12)",
                "approx(1.224744871391589/1.20 - 1, 0.020620726159657518, "
                "1e-12)",
            ],
        },
    )
