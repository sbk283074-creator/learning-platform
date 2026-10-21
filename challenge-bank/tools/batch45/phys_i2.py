"""Batch 45, physics wave, part two: two Paper 2 items.

  B.4  Thermodynamics -- a real engine between two reservoirs, where the
        entropy budget of the reservoirs is positive by exactly one sixth of
        a joule per kelvin, and the reversible engine between the same two
        reservoirs balances it to zero.
  D.3  Motion in electromagnetic fields -- a velocity selector feeding an
        analyser, where the selector fixes the speed, the analyser measures
        the mass-to-charge ratio, and the two isotopes separate by twice the
        difference of their radii.

Every number quoted in the prose is computed here first and asserted, so the
text cannot drift from the arithmetic.
"""

import math

import lib as L
from lib import build, figures, prov


# --------------------------------------------------------------- item 3
def it_thermo():
    """B.4: efficiency, Carnot efficiency and the entropy budget.  Lever:
    implicit_dependence (the student's argument that a cyclic engine has zero
    entropy change is true of the engine and silent about the reservoirs).
    """
    QH, QC, W = 500.0, 300.0, 200.0
    TH, TC = 600.0, 300.0
    eta = W / QH
    eta_c = 1 - TC / TH
    dS_hot = -QH / TH
    dS_cold = QC / TC
    dS_tot = dS_hot + dS_cold
    Qc_rev = QH * TC / TH
    W_rev = QH - Qc_rev
    dS_rev = -QH / TH + Qc_rev / TC
    rate = 60.0
    power = W * rate
    power_rev = W_rev * rate
    s_rate = dS_tot * rate
    assert eta == 0.4
    assert eta_c == 0.5
    assert abs(dS_hot + 5 / 6) < 1e-12
    assert dS_cold == 1.0
    assert abs(dS_tot - 1 / 6) < 1e-12
    assert abs(dS_tot - 0.1666667) < 1e-6
    assert Qc_rev == 250.0
    assert W_rev == 250.0
    assert abs(dS_rev) < 1e-12
    assert power == 12000.0
    assert power_rev == 15000.0
    assert abs(s_rate - 10.0) < 1e-12
    assert dS_tot > 0
    assert QH / TH == 5 / 6

    W, H = 470, 250
    svg = [L.svg_open(W, H,
                      "A heat engine shown as a circle between a hot reservoir "
                      "above and a cold reservoir below. An arrow runs from "
                      "the hot reservoir into the engine labelled five "
                      "hundred joules in, an arrow runs from the engine to "
                      "the cold reservoir labelled three hundred joules out, "
                      "and an arrow leaves the engine to the right labelled "
                      "two hundred joules of work."),
           L.SVG_FONT]
    svg.append(L.rect(60, 45, 110, 55, fill="#fee2e2", stroke="#b91c1c",
                      sw=1.3))
    svg.append(L.text(115, 68, "hot reservoir", size=11, colour="#7f1d1d"))
    svg.append(L.text(115, 88, "600 K", size=12, colour="#7f1d1d"))
    svg.append(L.rect(60, 150, 110, 55, fill="#dbeafe", stroke="#1d4ed8",
                      sw=1.3))
    svg.append(L.text(115, 173, "cold reservoir", size=11, colour="#1e3a8a"))
    svg.append(L.text(115, 193, "300 K", size=12, colour="#1e3a8a"))
    svg.append(L.circle(300, 127, 32, colour="#0f172a", fill="#f8fafc", w=1.6))
    svg.append(L.text(300, 131, "engine", size=12, colour="#0f172a"))
    svg.append(L.line(172, 74, 262, 112, colour="#b91c1c", w=1.8))
    svg.append('<polygon points="268,117 254,113 258,103" fill="#b91c1c"/>')
    svg.append(L.text(214, 86, "500 J in", size=11, colour="#b91c1c"))
    svg.append(L.line(262, 142, 172, 176, colour="#1d4ed8", w=1.8))
    svg.append('<polygon points="166,181 180,177 176,167" fill="#1d4ed8"/>')
    svg.append(L.text(214, 172, "300 J out", size=11, colour="#1d4ed8"))
    svg.append(L.line(334, 127, 392, 127, colour="#0f172a", w=1.8))
    svg.append('<polygon points="400,127 388,121 388,133" fill="#0f172a"/>')
    svg.append(L.text(367, 116, "200 J", size=11, colour="#0f172a"))
    svg.append(L.text(235, 232,
                      "entropy: the hot reservoir loses five sixths, the cold "
                      "one gains one, the universe gains one sixth",
                      size=10, colour="#475569"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The energy and entropy budget of one cycle. The five "
                  "hundred joules taken from the hot reservoir splits into "
                  "two hundred joules of work and three hundred joules "
                  "rejected, and the entropy changes of the two reservoirs do "
                  "not cancel: the cold reservoir gains more entropy than the "
                  "hot one loses, which is the signature of an irreversible "
                  "engine.")

    return build(
        id="PHYS-B.4-952",
        subject="Physics HL",
        paper="P2",
        question_type="structured",
        technology="permitted",
        syllabus_ref=("B.4 Thermodynamics: the first and second laws, thermal "
                      "efficiency, the Carnot cycle and entropy as a state "
                      "function"),
        topic="Theme B: The particulate nature of matter",
        subtopic=("A heat engine with a stated energy budget, its efficiency "
                  "against the Carnot limit, the entropy change of both "
                  "reservoirs, and the reversible engine between the same two "
                  "reservoirs"),
        marks=16,
        difficulty=4,
        command_terms=["Show that", "Calculate", "Determine", "Explain"],
        tags=["second law", "entropy", "Carnot efficiency", "heat engine",
              "irreversibility", "reservoir"],
        figure=fig,
        challenge_mechanism=(
            "The energy budget balances exactly, which invites the conclusion "
            "that the entropy budget balances too. It does not: the hot "
            "reservoir loses five sixths of a joule per kelvin and the cold "
            "one gains one, so the universe gains one sixth per cycle. Part "
            "(e) supplies the argument that makes the mistake explicit, "
            "namely that a cyclic engine has zero entropy change over a cycle "
            "and therefore changes nothing, which confuses the working "
            "substance with the universe."),
        question=(
            "A heat engine operates between a hot reservoir at $T_H = "
            "600\\,$K and a cold reservoir at $T_C = 300\\,$K. In each cycle "
            "it absorbs $Q_H = 500\\,$J from the hot reservoir, rejects "
            "$Q_C = 300\\,$J to the cold reservoir, and does $W = 200\\,$J of "
            "work on the surroundings.\n\n"
            "Recall that the thermal efficiency of an engine is\n\n"
            "$$\\eta = \\frac{W}{Q_H},$$\n\n"
            "that the Carnot efficiency between two reservoirs is\n\n"
            "$$\\eta_C = 1 - \\frac{T_C}{T_H},$$\n\n"
            "and that the entropy change of a reservoir held at constant "
            "temperature $T$ that exchanges heat $Q$ is $\\Delta S = "
            "\\frac{Q}{T}$, counted positive when heat enters the reservoir."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": ("Show that the efficiency of this engine is $40\\%$, "
                      "and calculate the Carnot efficiency for the same two "
                      "reservoirs.")},
            {"label": "b", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the entropy change of each reservoir per "
                      "cycle, and the total entropy change of the two "
                      "reservoirs, and comment on the sign of that total.")},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": ("A reversible engine operating between the same two "
                      "reservoirs absorbs the same $500\\,$J per cycle. "
                      "Determine the heat it rejects and the work it does, "
                      "and verify that the total entropy change of the "
                      "reservoirs is zero.")},
            {"label": "d", "marks": 4, "command_term": "Calculate",
             "text": ("The engine completes $60$ cycles per second. Calculate "
                      "its power output and the rate at which it generates "
                      "entropy, and calculate the power output of the "
                      "reversible engine of part (c) running at the same "
                      "rate.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("A student states that because the engine returns to "
                      "its initial state at the end of every cycle, its own "
                      "entropy change over a cycle is zero, and therefore the "
                      "entropy of the universe is unchanged. Explain what is "
                      "wrong with this argument.")},
        ],
        answer=(
            "**Part (a).**\n\n"
            "$$\\eta = \\frac{W}{Q_H} = \\frac{200}{500} = 0.400 = 40\\% "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "The Carnot efficiency for the same reservoirs is\n\n"
            "$$\\eta_C = 1 - \\frac{300}{600} = 1 - 0.500 = 0.500 = 50\\% "
            "\\quad\\text{(A1)}.$$\n\n"
            "The engine is therefore $10$ percentage points below the limit "
            "set by the second law, which is the quantitative form of the "
            "statement that it is irreversible.\n\n"
            "**Part (b).** The hot reservoir loses heat, so its entropy change "
            "is negative:\n\n"
            "$$\\Delta S_H = \\frac{-500}{600} = -\\frac{5}{6} = "
            "-0.833\\,\\mathrm{J\\,K^{-1}} \\quad\\text{(M1)(A1)}.$$\n\n"
            "The cold reservoir gains heat, so its entropy change is positive:\n\n"
            "$$\\Delta S_C = \\frac{+300}{300} = +1.000\\,\\mathrm{J\\,K^{-1}} "
            "\\quad\\text{(A1)}.$$\n\n"
            "The total is\n\n"
            "$$\\Delta S_{\\mathrm{univ}} = -\\frac{5}{6} + 1 = +\\frac{1}{6} "
            "= +0.167\\,\\mathrm{J\\,K^{-1}} \\quad\\text{(M1)(A1)},$$\n\n"
            "which is positive. The second law requires exactly this: for any "
            "real process the total entropy of the universe increases, and the "
            "size of the increase measures how far the process is from "
            "reversible.\n\n"
            "**Part (c).** A reversible engine between the same reservoirs "
            "must have the Carnot efficiency, so\n\n"
            "$$W = \\eta_C Q_H = 0.500 \\times 500 = 250\\,\\mathrm{J} "
            "\\quad\\text{(M1)}$$\n\n"
            "and the heat rejected is\n\n"
            "$$Q_C = Q_H - W = 500 - 250 = 250\\,\\mathrm{J} "
            "\\quad\\text{(A1)}.$$\n\n"
            "Equivalently, reversibility requires the two entropy changes to "
            "cancel, so\n\n"
            "$$\\frac{250}{300} - \\frac{500}{600} = \\frac{5}{6} - "
            "\\frac{5}{6} = 0 \\quad\\text{(M1)(A1)},$$\n\n"
            "which confirms the value. Note that the reversible engine does "
            "$50\\,$J more work per cycle than the real one while absorbing "
            "the same heat, which is the whole content of the Carnot limit.\n\n"
            "**Part (d).** The power output is the work per cycle times the "
            "number of cycles per second:\n\n"
            "$$P = 200 \\times 60 = 1.20 \\times 10^{4}\\,\\mathrm{W} "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "The entropy generated per second is\n\n"
            "$$\\frac{\\Delta S_{\\mathrm{univ}}}{t} = \\frac{1}{6} \\times "
            "60 = 10.0\\,\\mathrm{J\\,K^{-1}\\,s^{-1}} \\quad\\text{(A1)}.$$\n\n"
            "The reversible engine would deliver\n\n"
            "$$P_C = 250 \\times 60 = 1.50 \\times 10^{4}\\,\\mathrm{W} "
            "\\quad\\text{(A1)},$$\n\n"
            "which is $25\\%$ more power from the same heat input and the same "
            "reservoirs.\n\n"
            "**Part (e).** The first half of the student's statement is "
            "correct: entropy is a state function, so any system that returns "
            "to its initial state has zero entropy change over the cycle, and "
            "the working substance of the engine is such a system **(A1)**. "
            "The error is in the word therefore. The engine is not an isolated "
            "system: it exchanges $500\\,$J with the hot reservoir and "
            "$300\\,$J with the cold one, and those reservoirs do not return "
            "to their initial states **(A1)**. The second law is a statement "
            "about the universe as a whole, which here means the engine plus "
            "both reservoirs, and the entropy change of that combination is "
            "$+\\frac{1}{6}\\,\\mathrm{J\\,K^{-1}}$ per cycle, as computed in "
            "part (b) **(A1)**.\n\n"
            "A check on the whole item is that the reversible engine of part "
            "(c) is the case in which the student's conclusion would actually "
            "hold: there the reservoirs' entropy changes cancel exactly, so "
            "the universe's total is zero, and that is what the word "
            "reversible means."),
        markscheme_notes=(
            "**(a)** (M1) for the quotient; (A1) for $40\\%$; (A1) for $50\\%$. "
            "Accept $0.40$ and $0.50$. A candidate who computes the "
            "efficiency as $W/Q_C = 200/300$ has used the wrong denominator "
            "and earns the first method mark only.\n\n"
            "**(b)** (M1) for the sign convention on each reservoir; (A1) for "
            "$-0.833$ and $+1.000$; (M1) for adding them; (A1) for "
            "$+0.167$ with a comment that the sign is positive and required "
            "by the second law. A candidate who reports the total as zero has "
            "missed the point of the part and earns the first three marks "
            "only.\n\n"
            "**(c)** (M1) for using the Carnot efficiency; (A1) for "
            "$250\\,$J of work and $250\\,$J rejected; (M1) for the entropy "
            "check; (A1) for the value zero. Accept a candidate who starts "
            "from the entropy balance $Q_C/300 = 500/600$ and solves for "
            "$Q_C$ directly, which is the more elegant route.\n\n"
            "**(d)** (M1) for multiplying by $60$; (A1) for $1.20 \\times "
            "10^{4}\\,\\mathrm{W}$; (A1) for $10.0\\,\\mathrm{J\\,K^{-1}\\,s^{-1}}$; "
            "(A1) for $1.50 \\times 10^{4}\\,\\mathrm{W}$. Accept $12.0\\,$kW "
            "and $15.0\\,$kW. A candidate who multiplies the entropy change "
            "per cycle by the efficiency rather than by the cycle rate earns "
            "nothing in the second item.\n\n"
            "**(e)** (A1) for conceding that the engine's own entropy change "
            "is zero because entropy is a state function; (A1) for the point "
            "that the engine is not isolated and the reservoirs do not return "
            "to their initial states; (A1) for quoting the positive total "
            "entropy change of the universe. A candidate who says only that "
            "the student is wrong earns the first mark.\n\n"
            "Throughout, accept three significant figures and accept entropy "
            "changes quoted as fractions."),
        explanation=(
            "The first law is a bookkeeping rule for energy, and it is "
            "satisfied by every engine ever built including the impossible "
            "ones: $500$ in, $300$ out, $200$ of work, and nothing is left "
            "over. The second law is what rules out the engines the first law "
            "permits, and it does so by counting a different quantity. Entropy "
            "is not conserved. It is generated, and the amount generated per "
            "cycle is the difference between what the cold reservoir gains "
            "and what the hot reservoir loses.\n\n"
            "That difference has a simple form here. The hot reservoir at "
            "$600\\,$K loses $500\\,$J, so it loses $\\frac{500}{600} = "
            "\\frac{5}{6}$ of a joule per kelvin. The cold reservoir at "
            "$300\\,$K gains $300\\,$J, so it gains $\\frac{300}{300} = 1$. "
            "Because the cold reservoir is at half the temperature, each "
            "joule it receives is worth twice as much entropy as each joule "
            "the hot reservoir gives up, and the surplus is "
            "$\\frac{1}{6}\\,\\mathrm{J\\,K^{-1}}$ per cycle. This is the "
            "general reason a real engine cannot reach the Carnot efficiency: "
            "reaching it would require the two entropy changes to cancel, "
            "which for these temperatures means rejecting only $250\\,$J, and "
            "a real engine rejects more because heat crosses a finite "
            "temperature difference somewhere in the cycle.\n\n"
            "Part (e) is the conceptual centre of the item, and the error it "
            "describes is one of the commonest in the subject. Entropy is a "
            "state function, so any system that returns to its initial state "
            "has $\\Delta S = 0$ over the cycle. The working substance of the "
            "engine is such a system, and the student is right about it. What "
            "does not follow is that nothing has changed. The second law is "
            "not a statement about the engine; it is a statement about the "
            "universe, and the universe includes the reservoirs, which are "
            "large but finite and which do not return to their initial "
            "states. The hot reservoir has been cooled by an infinitesimal "
            "amount and the cold one warmed, and those changes are exactly "
            "where the $\\frac{1}{6}$ lives.\n\n"
            "The numbers in part (d) are worth reading together. The real "
            "engine generates $10\\,\\mathrm{J\\,K^{-1}}$ of entropy every "
            "second and delivers $12\\,$kW. The reversible engine between the "
            "same reservoirs would generate nothing and deliver $15\\,$kW. "
            "The $3\\,$kW difference is the price of irreversibility, and it "
            "is not a small correction: a quarter of the available work is "
            "lost. In a power station the corresponding entropy is dumped "
            "into a river or a cooling tower, and the warming of that water "
            "is the physical record of the $\\frac{1}{6}$ per cycle.\n\n"
            "A last remark on the reversible case. It is a limit, not a "
            "machine. A reversible engine would have to run infinitely slowly, "
            "with every heat transfer across an infinitesimal temperature "
            "difference, so its power output would be zero in practice. The "
            "$15\\,$kW figure is therefore an upper bound on what any engine "
            "between these two reservoirs could ever deliver per cycle, not a "
            "target an engineer could hit. What the bound is genuinely useful "
            "for is grading real engines: an engine achieving $40\\%$ against "
            "a $50\\%$ limit is running at $80\\%$ of the theoretical maximum, "
            "and that ratio, not the raw efficiency, is the measure of how "
            "good the machine is."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The heat values are chosen so that "
            "the entropy changes are five sixths, one and one sixth of a "
            "joule per kelvin, and the reversible comparison rejects exactly "
            "two hundred and fifty joules."),
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": (
                "Check that the energy budget balances, note that the engine "
                "is cyclic so its own entropy change is zero, and conclude "
                "from the first law plus the cyclic condition that nothing "
                "irreversible has happened."),
            "failure_point": (
                "The engine is not an isolated system, so its zero entropy "
                "change says nothing about the reservoirs, which exchange "
                "five hundred and three hundred joules at different "
                "temperatures and therefore do not balance their entropy "
                "changes."),
            "wrong_answer": (
                "A total entropy change of zero per cycle, an efficiency "
                "computed as two hundred over three hundred, or a claim that "
                "the reversible engine rejects three hundred joules and does "
                "two hundred joules of work like the real one."),
        },
        verification={
            "solution_skeleton": [
                "divide the work by the heat absorbed for the thermal efficiency",
                "subtract the temperature ratio from one for the Carnot efficiency",
                "divide each heat transfer by its reservoir temperature for the entropy changes",
                "add the two entropy changes and check the sign against the second law",
                "apply the Carnot efficiency to find the reversible heat rejection",
                "multiply the per-cycle work and entropy by the cycle rate",
            ],
            "method": ("every quantity computed from the four given numbers; "
                       "the reversible case checked by an independent "
                       "entropy balance"),
            "assertions": [
                "200/500 == 0.4",
                "approx(0.4, 2/5, 1e-12)",
                "1 - 300/600 == 0.5",
                "approx(-500/600, -0.8333333, 1e-6)",
                "300/300 == 1",
                "approx(-500/600 + 1, 1/6, 1e-12)",
                "approx(1/6, 0.1666667, 1e-6)",
                "500*300/600 == 250",
                "500 - 250 == 250",
                "approx(-500/600 + 250/300, 0, 1e-12)",
                "200*60 == 12000",
                "approx((1/6)*60, 10, 1e-12)",
                "250*60 == 15000",
                "-500/600 + 1 > 0",
                "500/600 == 5/6",
            ],
        },
    )


# --------------------------------------------------------------- item 4
def it_em_fields():
    """D.3: velocity selector and magnetic analyser.  Lever:
    non_governing_variable (the selector fixes the speed, so the analyser's
    radius depends on the mass-to-charge ratio and not on the mass, and a
    candidate who reasons about mass alone misplaces the doubly charged ion).
    """
    E, d, B1, B2 = 4.00e4, 0.0200, 0.0200, 0.500
    u, q = 1.66e-27, 1.60e-19
    v = E / B1
    pdr = E * d
    m20 = 20.0 * u
    m22 = 22.0 * u
    r20 = m20 * v / (q * B2)
    r22 = m22 * v / (q * B2)
    period = 2 * math.pi * m20 / (q * B2)
    r2plus = m20 * v / (2 * q * B2)
    sep = 2 * (r22 - r20)
    v_fast = 2.50e6
    assert abs(v - 2.0e6) < 1e-12
    assert abs(pdr - 800) < 1e-12
    assert abs(q * v * B1 - q * E) < 1e-20
    assert abs(m20 - 3.32e-26) < 1e-31
    assert abs(r20 - 0.830) < 1e-12
    assert abs(r22 - 0.913) < 1e-12
    assert abs(r22 - r20 - 0.083) < 1e-12
    assert abs(sep - 0.166) < 1e-12
    assert abs(period - 2.6076e-6) < 1e-9
    assert abs(r2plus - 0.415) < 1e-12
    assert v_fast > v
    assert abs(q * v_fast * B1 - q * E * 1.25) < 1e-20

    W, H = 470, 250
    svg = [L.svg_open(W, H,
                      "Two stages side by side. On the left a velocity "
                      "selector: two horizontal plates with a downward "
                      "electric field arrow between them, crosses marking a "
                      "magnetic field into the page, and a horizontal ion "
                      "path passing straight through. On the right an "
                      "analyser region containing only the magnetic field, "
                      "with two semicircular paths of different radius "
                      "labelled for the two isotopes."),
           L.SVG_FONT]
    svg.append(L.text(127, 92, "velocity selector", size=12, colour="#1e293b"))
    svg.append(L.line(40, 110, 215, 110, colour="#1e293b", w=1.8))
    svg.append(L.line(40, 150, 215, 150, colour="#1e293b", w=1.8))
    svg.append(L.line(127, 114, 127, 144, colour="#b91c1c", w=1.6))
    svg.append('<polygon points="127,150 121,140 133,140" fill="#b91c1c"/>')
    svg.append(L.text(138, 133, "E", size=12, colour="#b91c1c", style="italic"))
    for cx in (75, 180):
        svg.append(L.line(cx - 4, 126, cx + 4, 134, colour="#1d4ed8", w=1.1))
        svg.append(L.line(cx - 4, 134, cx + 4, 126, colour="#1d4ed8", w=1.1))
    svg.append(L.line(40, 130, 215, 130, colour="#0f172a", w=1.5))
    svg.append(L.dot(40, 130, r=3.6, colour="#0f172a"))
    svg.append(L.dot(215, 130, r=3.6, colour="#0f172a"))
    svg.append(L.text(127, 173, "v = 2.00e6 m/s", size=10.5, colour="#334155"))
    svg.append(L.text(127, 189, "E = 4.00e4 V/m", size=10.5, colour="#334155"))
    svg.append(L.text(127, 205, "B = 0.0200 T", size=10.5, colour="#334155"))
    svg.append(L.text(345, 92, "analyser", size=12, colour="#1e293b"))
    svg.append(L.rect(245, 70, 200, 120, fill="#eff6ff", stroke="none", sw=0))
    arc1 = [(317 + 55 * math.cos(math.radians(t)),
             130 - 55 * math.sin(math.radians(t)))
            for t in range(180, -1, -30)]
    svg.append(L.path(arc1, lambda x: x, lambda y: y, colour="#b91c1c", w=1.8))
    arc2 = [(323 + 60 * math.cos(math.radians(t)),
             130 - 60 * math.sin(math.radians(t)))
            for t in range(180, -1, -30)]
    svg.append(L.path(arc2, lambda x: x, lambda y: y, colour="#1d4ed8", w=1.6,
                      dash="5 3"))
    svg.append(L.line(217, 130, 261, 130, colour="#0f172a", w=1.5))
    svg.append(L.dot(263, 130, r=3.6, colour="#0f172a"))
    svg.append(L.text(372, 150, "20.0 u", size=11, colour="#b91c1c"))
    svg.append(L.text(383, 112, "22.0 u", size=11, colour="#1d4ed8"))
    svg.append(L.text(345, 210, "B = 0.500 T into page", size=10.5,
                      colour="#334155"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The velocity selector fixes the speed by balancing the "
                  "electric and magnetic forces, and the analyser bends each "
                  "ion into a semicircle whose radius is the momentum divided "
                  "by the charge and the field. With the speed already fixed, "
                  "that radius measures the mass-to-charge ratio, so the two "
                  "isotopes land at different places and the doubly charged "
                  "ion lands closer in.")

    return build(
        id="PHYS-D.3-901",
        subject="Physics HL",
        paper="P2",
        question_type="structured",
        technology="permitted",
        syllabus_ref=("D.3 Motion in electromagnetic fields: the force on a "
                      "moving charge, the velocity selector and the "
                      "mass spectrometer"),
        topic="Theme D: Fields",
        subtopic=("A velocity selector followed by a magnetic analyser, where "
                  "the selector fixes the speed, the analyser measures the "
                  "mass-to-charge ratio, and two isotopes plus a doubly "
                  "charged ion land at three different radii"),
        marks=16,
        difficulty=4,
        command_terms=["Show that", "Calculate", "Determine", "Explain"],
        tags=["velocity selector", "mass spectrometer", "circular motion",
              "magnetic force", "mass to charge ratio", "Lorentz force"],
        figure=fig,
        challenge_mechanism=(
            "The selector fixes the speed of every ion that reaches the "
            "analyser, so the analyser radius is proportional to the "
            "mass-to-charge ratio and says nothing about the mass on its own. "
            "A candidate who reasons that a doubly charged ion is heavier, or "
            "who forgets that the selector condition depends on the charge "
            "cancelling, misplaces the doubly charged ion. The two isotopes "
            "also separate by twice the difference of their radii rather than "
            "by the difference, because each is deflected through half a "
            "turn."),
        question=(
            "A beam of ions enters a velocity selector. The selector consists "
            "of two parallel plates separated by $2.00\\,$cm, between which a "
            "uniform electric field of field strength $E = 4.00 \\times "
            "10^{4}\\,\\mathrm{V\\,m^{-1}}$ is maintained, together with a "
            "uniform magnetic field of flux density $B_1 = 0.0200\\,$T "
            "directed into the page. Ions that pass through undeflected then "
            "enter an analyser region containing only a uniform magnetic "
            "field of flux density $B_2 = 0.500\\,$T, also directed into the "
            "page.\n\n"
            "You may assume that one atomic mass unit is $1.66 \\times "
            "10^{-27}\\,\\mathrm{kg}$ and that the elementary charge is "
            "$1.60 \\times 10^{-19}\\,\\mathrm{C}$."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": ("Show that only ions with speed $2.00 \\times "
                      "10^{6}\\,\\mathrm{m\\,s^{-1}}$ pass through the "
                      "selector undeflected, and calculate the potential "
                      "difference between the plates.")},
            {"label": "b", "marks": 4, "command_term": "Show that",
             "text": ("A singly charged ion of mass $20.0\\,$u enters the "
                      "analyser. Show that the radius of its path is "
                      "$0.830\\,$m, and explain why its speed in the analyser "
                      "is unchanged.")},
            {"label": "c", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the time the ion of part (b) takes to "
                      "complete one revolution, and the separation between "
                      "the points at which ions of mass $20.0\\,$u and "
                      "$22.0\\,$u, both singly charged, are detected after "
                      "being deflected through half a turn.")},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": ("A doubly charged ion of mass $20.0\\,$u enters the "
                      "analyser. Determine the radius of its path, and "
                      "explain whether it would have passed through the "
                      "selector.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("Explain why the instrument separates ions by "
                      "mass-to-charge ratio rather than by mass alone, and "
                      "state what happens in the selector to an ion that "
                      "enters at $2.50 \\times "
                      "10^{6}\\,\\mathrm{m\\,s^{-1}}$.")},
        ],
        answer=(
            "**Part (a).** An ion passes undeflected only if the electric "
            "force and the magnetic force are equal and opposite, so\n\n"
            "$$qE = qvB_1 \\quad\\Rightarrow\\quad v = \\frac{E}{B_1} = "
            "\\frac{4.00 \\times 10^{4}}{0.0200} = 2.00 \\times "
            "10^{6}\\,\\mathrm{m\\,s^{-1}} \\quad\\text{(M1)(A1)}.$$\n\n"
            "The charge cancels, so the condition is the same for every ion "
            "regardless of its mass or charge. The potential difference "
            "between plates $2.00\\,$cm apart is\n\n"
            "$$V = Ed = 4.00 \\times 10^{4} \\times 0.0200 = "
            "800\\,\\mathrm{V} \\quad\\text{(A1)}.$$\n\n"
            "**Part (b).** In the analyser the magnetic force provides the "
            "centripetal force:\n\n"
            "$$\\frac{mv^2}{r} = qvB_2 \\quad\\Rightarrow\\quad r = "
            "\\frac{mv}{qB_2} \\quad\\text{(M1)}.$$\n\n"
            "With $m = 20.0 \\times 1.66 \\times 10^{-27} = 3.32 \\times "
            "10^{-26}\\,\\mathrm{kg}$, $q = 1.60 \\times 10^{-19}\\,\\mathrm{C}$ "
            "and $v = 2.00 \\times 10^{6}\\,\\mathrm{m\\,s^{-1}}$,\n\n"
            "$$r = \\frac{3.32 \\times 10^{-26} \\times 2.00 \\times 10^{6}}"
            "{1.60 \\times 10^{-19} \\times 0.500} = \\frac{6.64 \\times "
            "10^{-20}}{8.00 \\times 10^{-20}} = 0.830\\,\\mathrm{m} "
            "\\quad\\text{(A1)}.$$\n\n"
            "The speed is unchanged because the magnetic force is "
            "perpendicular to the velocity at every instant, so it does no "
            "work on the ion; it changes the direction of the velocity and "
            "not its magnitude **(A1)**.\n\n"
            "**Part (c).** The period is the circumference divided by the "
            "speed, or equivalently\n\n"
            "$$T = \\frac{2\\pi m}{qB_2} = \\frac{2\\pi \\times 3.32 \\times "
            "10^{-26}}{1.60 \\times 10^{-19} \\times 0.500} = 2\\pi \\times "
            "4.15 \\times 10^{-7} = 2.61 \\times 10^{-6}\\,\\mathrm{s} "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "For the $22.0\\,$u ion the radius scales with the mass:\n\n"
            "$$r_{22} = 0.830 \\times \\frac{22.0}{20.0} = "
            "0.913\\,\\mathrm{m} \\quad\\text{(M1)}.$$\n\n"
            "Each ion is deflected through half a turn, so it is detected a "
            "distance $2r$ from the entry slit, and the separation of the two "
            "detection points is\n\n"
            "$$2(r_{22} - r_{20}) = 2(0.913 - 0.830) = 0.166\\,\\mathrm{m} "
            "\\quad\\text{(A1)}.$$\n\n"
            "**Part (d).** Doubling the charge halves the radius:\n\n"
            "$$r = \\frac{mv}{2eB_2} = \\frac{0.830}{2} = "
            "0.415\\,\\mathrm{m} \\quad\\text{(M1)(A1)}.$$\n\n"
            "It would pass through the selector, because the selector "
            "condition $v = E/B_1$ is independent of the charge: both forces "
            "are proportional to $q$, so the charge cancels and an ion of any "
            "charge and any mass is transmitted provided its speed is "
            "$2.00 \\times 10^{6}\\,\\mathrm{m\\,s^{-1}}$ **(A1)**.\n\n"
            "**Part (e).** The analyser radius is $r = \\frac{mv}{qB_2}$, and "
            "the selector has already fixed $v$ at $2.00 \\times "
            "10^{6}\\,\\mathrm{m\\,s^{-1}}$ for every ion that arrives, so "
            "with $B_2$ fixed the radius depends on $m/q$ and on nothing else "
            "**(A1)**. Two ions of different mass but the same $m/q$ land at "
            "the same point and cannot be separated, while two ions of the "
            "same mass and different charge land at different points. This is "
            "why the quantity read off the detector is the mass-to-charge "
            "ratio and not the mass **(A1)**.\n\n"
            "An ion entering the selector at $2.50 \\times "
            "10^{6}\\,\\mathrm{m\\,s^{-1}}$ is too fast: the magnetic force "
            "$qvB_1$ then exceeds the electric force $qE$, the two no longer "
            "balance, and the ion is deflected to one side and does not pass "
            "through the exit slit **(A1)**. The selector therefore transmits "
            "a narrow band of speeds centred on $2.00 \\times "
            "10^{6}\\,\\mathrm{m\\,s^{-1}}$, and the width of that band is "
            "set by the geometry of the plates and the slit."),
        markscheme_notes=(
            "**(a)** (M1) for equating the electric and magnetic forces; (A1) "
            "for $2.00 \\times 10^{6}\\,\\mathrm{m\\,s^{-1}}$; (A1) for "
            "$800\\,$V. Accept the potential difference computed as $E$ times "
            "the separation. Do not award the first mark for a bare "
            "substitution with no force balance stated.\n\n"
            "**(b)** (M1) for $\\frac{mv^2}{r} = qvB_2$; (A1) for "
            "$0.830\\,$m; (A1) for the explanation in terms of work done by a "
            "force perpendicular to the displacement. A candidate who says "
            "the field does no work earns the mark; a candidate who says the "
            "speed is constant because the force is constant does not.\n\n"
            "**(c)** (M1) for the period formula; (A1) for $2.61 \\times "
            "10^{-6}\\,\\mathrm{s}$; (M1) for the $22.0\\,$u radius; (A1) for "
            "$0.166\\,$m. Accept $0.083\\,$m only if the candidate states "
            "that the detector records the diameter; award the mark for the "
            "factor of two being present.\n\n"
            "**(d)** (M1) for doubling the charge in the denominator; (A1) "
            "for $0.415\\,$m; (A1) for the statement that the selector "
            "condition is charge independent. The explanation is the point of "
            "the part and is worth a mark on its own.\n\n"
            "**(e)** (A1) for identifying $m/q$ as the quantity measured; "
            "(A1) for the statement that equal $m/q$ ions are "
            "indistinguishable; (A1) for the deflection of the fast ion with "
            "the correct force comparison. A candidate who says the fast ion "
            "is deflected towards the positive plate without comparing the "
            "two forces earns the third mark only if the direction is "
            "justified.\n\n"
            "Throughout, accept three significant figures and accept the use "
            "of $e = 1.60 \\times 10^{-19}\\,\\mathrm{C}$ throughout."),
        explanation=(
            "The two stages of the instrument answer two different questions, "
            "and the reason it works at all is that they are independent. The "
            "selector asks only about speed. Setting the electric force $qE$ "
            "equal to the magnetic force $qvB_1$ gives $v = E/B_1$, and the "
            "charge cancels, so the condition is identical for a proton and "
            "for a molecule. Every ion that survives the selector arrives at "
            "the analyser with the same speed, whatever its mass and whatever "
            "its charge. The analyser then asks only about mass-to-charge "
            "ratio. Setting $\\frac{mv^2}{r} = qvB_2$ gives $r = "
            "\\frac{mv}{qB_2}$, and since $v$ and $B_2$ are both fixed, $r$ "
            "is proportional to $m/q$.\n\n"
            "That division of labour is what part (e) is testing. A candidate "
            "who has followed the algebra can see it immediately, but the "
            "natural intuition is that a mass spectrometer measures mass, and "
            "the name encourages that reading. It does not. Two ions whose "
            "masses differ by a factor of two but whose charges differ by the "
            "same factor follow identical paths and are recorded as one peak. "
            "This is not a defect of the instrument; it is the definition of "
            "what it measures, and it is why the horizontal axis of a mass "
            "spectrum is labelled mass-to-charge ratio rather than mass.\n\n"
            "The doubly charged ion in part (d) is the cleanest illustration. "
            "Its mass is the same as the $20.0\\,$u ion of part (b), so a "
            "candidate reasoning about mass alone expects it to land at "
            "$0.830\\,$m. In fact it lands at $0.415\\,$m, exactly half way "
            "in, because the charge appears in the denominator of the radius. "
            "It also passes the selector, which surprises candidates who "
            "expect the electric force on a doubly charged ion to be twice as "
            "large and so to unbalance the selector: it is twice as large, "
            "but so is the magnetic force, and both are proportional to $q$.\n\n"
            "The factor of two in part (c) is worth a moment. Each ion is "
            "bent through half a turn, so the distance from the entry slit to "
            "the detection point is the diameter $2r$ and not the radius. The "
            "radius difference is $0.083\\,$m and the separation of the "
            "detection points is $0.166\\,$m. Candidates who report $0.083$ "
            "have computed the right physics and then measured the wrong "
            "distance, which is a drawing error rather than a conceptual one, "
            "and the figure is there to prevent it.\n\n"
            "Finally, the period in part (c) is independent of the speed, "
            "which is a small piece of physics worth noticing. $T = "
            "\\frac{2\\pi m}{qB_2}$ contains no $v$, so every ion of a given "
            "mass and charge takes the same time to go round regardless of "
            "how fast it is travelling; the faster ones simply go round in "
            "bigger circles. That is the principle behind the cyclotron, and "
            "it is why an alternating accelerating field can be held at a "
            "fixed frequency while the ion spirals outwards."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The fields and the ion mass are "
            "chosen so that the selected speed is two million metres per "
            "second and the analyser radius is zero point eight three zero "
            "metres."),
        difficulty_evidence={
            "lever_type": "non_governing_variable",
            "naive_path": (
                "Recognise that the selector transmits one speed, then reason "
                "in the analyser about the mass of each ion, on the grounds "
                "that a mass spectrometer measures mass and the heavier ion "
                "must bend less."),
            "failure_point": (
                "The analyser radius is proportional to the mass-to-charge "
                "ratio, so the doubly charged ion of the same mass lands at "
                "half the radius, and the two isotopes separate by twice "
                "their radius difference because each is bent through half a "
                "turn."),
            "wrong_answer": (
                "A radius of zero point eight three zero metres for the "
                "doubly charged ion, a separation of zero point zero eight "
                "three metres instead of zero point one six six, or a claim "
                "that the doubly charged ion is rejected by the selector "
                "because the electric force on it is larger."),
        },
        verification={
            "solution_skeleton": [
                "equate the electric and magnetic forces in the selector for the transmitted speed",
                "multiply the field strength by the plate separation for the potential difference",
                "equate the magnetic force to the centripetal force in the analyser",
                "scale the radius with mass for the heavier isotope",
                "double the radius difference for the separation of the detection points",
                "halve the radius for the doubly charged ion",
            ],
            "method": ("every radius and period computed from the two field "
                       "strengths and the ion mass; the isotope and charge "
                       "variations obtained by scaling"),
            "assertions": [
                "approx(4.00e4/0.0200, 2.0e6, 1e-12)",
                "approx(4.00e4*0.0200, 800, 1e-12)",
                "approx(1.60e-19*2.0e6*0.0200, 1.60e-19*4.00e4, 1e-12)",
                "approx(20*1.66e-27, 3.32e-26, 1e-31)",
                "approx(20*1.66e-27*2.0e6/(1.60e-19*0.500), 0.830, 1e-12)",
                "approx(22*1.66e-27*2.0e6/(1.60e-19*0.500), 0.913, 1e-12)",
                "approx(0.913 - 0.830, 0.083, 1e-12)",
                "approx(2*(0.913 - 0.830), 0.166, 1e-12)",
                "approx(2*pi*20*1.66e-27/(1.60e-19*0.500), 2.6076e-6, 1e-9)",
                "approx(2*pi*0.830/(2.0e6), 2.6076e-6, 1e-9)",
                "approx(0.830/2, 0.415, 1e-12)",
                "2.50e6 > 4.00e4/0.0200",
                "approx(1.60e-19*2.50e6*0.0200, 1.60e-19*4.00e4*1.25, 1e-12)",
            ],
        },
    )
