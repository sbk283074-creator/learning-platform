"""Batch 42, physics wave, part two: conduction through a composite wall and
the single-slit envelope modulating a double-slit pattern.

Continues tools/batch42/phys_g.py.  Both items are difficulty 4 and both are
built around a number that the standard shortcut gets wrong: doubling the
insulation does not halve the heat loss, and the small-angle fringe formula
does not put the missing order exactly where the envelope minimum is.
"""

import math

import lib as L
from lib import build, figures, prov

D = "2026-10-06"


# --------------------------------------------------------------- item 3
def it_composite_wall():
    """Series thermal resistances: the fixed part of the resistance cannot be
    removed, so doubling the insulation misses the target.  Lever:
    binding_constraint."""
    k1, k2 = 0.60, 0.040
    t1, t2 = 0.100, 0.050
    A = 4.0
    dT = 25.0
    R1 = t1 / (k1 * A)
    R2 = t2 / (k2 * A)
    Rt = R1 + R2
    Q = dT / Rt
    flux = Q / A
    Ti = 21.0 - Q * R1
    R2d = 2.0 * R2
    Qd = dT / (R1 + R2d)
    need = 2.0 * Rt
    extra_R = need - Rt
    extra_t = extra_R * k2 * A
    Qx = dT / (Rt + extra_R)
    assert abs(R1 - 0.04166666666666667) < 1e-15
    assert abs(R2 - 0.3125) < 1e-15
    assert abs(Rt - 0.3541666666666667) < 1e-15
    assert abs(Q - 70.58823529411764) < 1e-12
    assert abs(Ti - 18.058823529411764) < 1e-12
    assert abs(Qd - 37.5) < 1e-12
    assert abs(extra_t - 0.05666666666666667) < 1e-12
    assert abs(Qx - 35.29411764705882) < 1e-12

    W, H = 470, 220
    svg = [L.svg_open(W, H,
                      "A cross-section of a wall of area four square metres. "
                      "From left to right: inside air at 21 degrees Celsius, "
                      "a 100 millimetre brick layer, a 50 millimetre "
                      "insulation layer, outside air at minus 4 degrees "
                      "Celsius. Heat flows left to right through all three "
                      "in series."),
           L.SVG_FONT]
    svg.append(L.rect(30, 60, 110, 100, fill="#e2e8f0", stroke="#64748b"))
    svg.append(L.rect(140, 60, 60, 100, fill="#fef3c7", stroke="#b45309"))
    svg.append(L.rect(200, 60, 60, 100, fill="#dcfce7", stroke="#15803d"))
    svg.append(L.text(85, 116, "brick", size=12, colour="#334155"))
    svg.append(L.text(85, 134, "0.60 W m$^{-1}$ K$^{-1}$", size=9.5,
                      colour="#475569"))
    svg.append(L.text(170, 116, "insulation", size=11, colour="#334155"))
    svg.append(L.text(170, 134, "0.040 W m$^{-1}$ K$^{-1}$", size=9.5,
                      colour="#475569"))
    svg.append(L.text(260, 96, "series thermal", size=10.5, colour="#334155"))
    svg.append(L.text(260, 114, "resistances", size=10.5, colour="#334155"))
    svg.append(L.text(260, 138, "$R = R_1 + R_2$", size=12, colour="#b91c1c"))
    for x, y, w in ((30, 45, 110), (140, 45, 60), (200, 45, 60)):
        svg.append(L.rect(x, y, w, 8, fill="#eef2f7", stroke="#cbd5e1", sw=0.9))
    svg.append(L.text(85, 38, "0.100 m", size=9.5, colour="#64748b"))
    svg.append(L.text(170, 38, "0.050 m", size=9.5, colour="#64748b"))
    svg.append('<line x1="14" y1="60" x2="14" y2="160" stroke="#334155" '
               'stroke-width="1.4"/>')
    svg.append(L.text(14, 186, "in $21.0$ C", size=10.5, colour="#334155",
                      anchor="start"))
    svg.append('<line x1="276" y1="60" x2="276" y2="160" stroke="#334155" '
               'stroke-width="1.4"/>')
    svg.append(L.text(282, 186, "out $-4.0$ C", size=10.5, colour="#334155",
                      anchor="start"))
    for x in (320, 355, 390, 425):
        svg.append('<polygon points="%d,110 %d,102 %d,118" fill="#2563eb"/>'
                   % (x, x - 13, x - 13))
    svg.append(L.text(370, 96, "heat flow", size=10, colour="#2563eb"))
    svg.append(L.text(370, 210, "A = 4.0 m$^2$", size=10.5, colour="#334155"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The wall as a stack of series thermal resistances. The "
                  "heat current is the same through both layers, and the "
                  "total resistance is their sum, so the layer that is hard "
                  "to conduct through dominates however thin it is.")

    return build(
        id="PHYS-B.1-901",
        subject="Physics HL",
        paper="P2",
        technology="permitted",
        question_type="extended_response",
        syllabus_ref=("B.1 Thermal energy transfers (conduction, thermal "
                      "conductivity and the rate of energy transfer through "
                      "a conductor)"),
        topic="Theme B: The particulate nature of matter",
        subtopic=("A composite wall as a series combination of thermal "
                  "resistances, where the fixed resistance of the structural "
                  "layer prevents a doubling of the insulation from halving "
                  "the loss"),
        marks=16,
        difficulty=4,
        command_terms=["Determine", "Show that", "Explain", "Calculate"],
        tags=["conduction", "thermal resistance", "composite wall",
              "heat current", "series", "proportional reasoning"],
        figure=fig,
        challenge_mechanism=(
            "The item asks for a halving, and the trap is that halving the "
            "heat current requires halving the total resistance, not "
            "halving the resistance of one layer. Because the brick layer's "
            "resistance cannot be removed, the insulation has to grow by "
            "rather more than twice its thickness, and the candidate has to "
            "work out how much more. The second trap is the interface "
            "temperature: most candidates place it at the midpoint of the "
            "temperature drop, which is only true when the two resistances "
            "happen to be equal, and here they differ by a factor of seven "
            "and a half."),
        question=(
            "A wall of area $A = 4.0\\,\\text{m}^2$ separates a room at "
            "$21.0^{\\circ}\\text{C}$ from the outside air at "
            "$-4.0^{\\circ}\\text{C}$. It is built in two layers, as shown "
            "in the figure: a structural brick layer of thickness "
            "$0.100\\,\\text{m}$ and thermal conductivity "
            "$0.60\\,\\text{W m}^{-1}\\text{K}^{-1}$, and an insulating "
            "layer of thickness $0.050\\,\\text{m}$ and thermal conductivity "
            "$0.040 \\,\\text{W m}^{-1}\\text{K}^{-1}$. The two layers are "
            "in firm contact over their whole area.\n\n"
            "The thermal resistance of a layer of thickness $t$, "
            "conductivity $k$ and area $A$ is $R = t/(kA)$, and layers in "
            "series add. The rate of energy transfer through a stack of "
            "total resistance $R_{\\text{tot}}$ across a temperature "
            "difference $\\Delta T$ is $P = \\Delta T / R_{\\text{tot}}$. "
            "The temperature at a boundary is the temperature of the "
            "retained side minus the heat current times the resistance "
            "between them."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the thermal resistance of each layer, the "
                      "total resistance of the wall, and the rate of energy "
                      "transfer through it.")},
            {"label": "b", "marks": 3, "command_term": "Determine",
             "text": ("Determine the temperature at the brick-insulation "
                      "interface, and state through which layer the larger "
                      "share of the temperature drop occurs.")},
            {"label": "c", "marks": 4, "command_term": "Show that",
             "text": ("The insulation is now doubled in thickness to "
                      "$0.100\\,\\text{m}$. Show that the rate of energy "
                      "transfer falls to $37.5\\,\\text{W}$, which is "
                      "$53\\%$ of the original value rather than $50\\%$.")},
            {"label": "d", "marks": 4, "command_term": "Calculate",
             "text": ("Calculate the extra thickness of insulation that "
                      "would be needed, beyond the $0.050\\,\\text{m}$ "
                      "already present, to reduce the rate of energy "
                      "transfer to exactly one half of its original value. "
                      "Comment on the result.")},
            {"label": "e", "marks": 2, "command_term": "Explain",
             "text": ("Explain why the answer to (d) is not simply "
                      "$0.050\\,\\text{m}$, in terms of which resistances "
                      "can and cannot be changed.")},
        ],
        answer=(
            "**Part (a).** $R_1 = t_1/(k_1 A) = 0.100/(0.60 \\times 4.0) = "
            "0.100/2.40 = 0.0417\\,\\text{K W}^{-1}$ **(M1)**.\n\n"
            "$R_2 = 0.050/(0.040 \\times 4.0) = 0.050/0.160 = "
            "0.3125\\,\\text{K W}^{-1}$ **(M1)**.\n\n"
            "$R_{\\text{tot}} = 0.0417 + 0.3125 = 0.3542\\,"
            "\\text{K W}^{-1}$, and with $\\Delta T = 21.0 - (-4.0) = "
            "25.0\\,\\text{K}$\n\n"
            "$$P = \\frac{25.0}{0.3542} = 70.6\\,\\text{W} "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "**Part (b).** The interface temperature is the inside "
            "temperature less the heat current times the brick resistance:\n\n"
            "$$T_{\\text{int}} = 21.0 - 70.59 \\times 0.0417 = "
            "21.0 - 2.94 = 18.1^{\\circ}\\text{C} \\quad\\text{(M1)(A1)}.$$\n\n"
            "The brick accounts for only $2.94$ of the $25.0$ kelvin drop "
            "and the insulation for the remaining $22.1$, so the larger "
            "share of the drop occurs across the insulation **(A1)**.\n\n"
            "**Part (c).** Doubling the insulation doubles $R_2$ to "
            "$0.625\\,\\text{K W}^{-1}$, so\n\n"
            "$$R_{\\text{tot}} = 0.0417 + 0.625 = 0.6667\\,"
            "\\text{K W}^{-1}$$\n\n"
            "and $P = 25.0/0.6667 = 37.5\\,\\text{W}$ **(M1)**. As a "
            "fraction of the original, $37.5/70.6 = 0.531$, or $53\\%$ "
            "**(A1)**, which is more than half because the brick's "
            "resistance is unchanged and still carries heat **(A1)**.\n\n"
            "**Part (d).** Halving $P$ requires doubling $R_{\\text{tot}}$ "
            "from $0.3542$ to $0.7083\\,\\text{K W}^{-1}$ **(M1)**. The "
            "insulation must therefore supply $0.7083 - 0.0417 = "
            "0.6667\\,\\text{K W}^{-1}$, which at $k_2 A = 0.160\\,"
            "\\text{W K}^{-1}$ means a thickness\n\n"
            "$$t_2 = 0.6667 \\times 0.160 = 0.1067\\,\\text{m} "
            "\\quad\\text{(A1)}.$$\n\n"
            "Since $0.050\\,\\text{m}$ is already there, the extra needed is "
            "$0.0567\\,\\text{m}$ **(A1)**, and the new total resistance "
            "gives $P = 25.0/0.7083 = 35.3\\,\\text{W}$, exactly half "
            "**(A1)**.\n\n"
            "**Part (e).** The brick's resistance is fixed by the structure "
            "of the wall and cannot be reduced by adding insulation, so the "
            "insulation has to make up not only its own doubling but also "
            "the brick's contribution **(A1)**. The total has to double, not "
            "the part that is being changed **(A1)**.\n\n"
            "A useful check on the whole calculation is that the heat current "
            "is the same at every plane through the wall. The value computed "
            "in (a) from the total resistance must equal the value computed "
            "from the brick alone using the interface temperature found in "
            "(b), namely $(21.0 - 18.06)/0.0417 = 70.6$ W, and it must equal "
            "the value computed from the insulation alone using "
            "$(18.06 - (-4.0))/0.3125 = 70.6$ W. If any two of these "
            "disagree, the error is in the resistance values or in the "
            "interface temperature rather than in the method."),
        markscheme_notes=(
            "**(a)** (M1) for each resistance and (M1)(A1) for the total and "
            "the power. Accept $0.04167$ and $0.3125$ in either order. "
            "Condone an answer that uses $\\Delta T = 25.0$ K without "
            "writing the subtraction.\n\n"
            "**(b)** (M1) for the subtraction of the brick drop; (A1) for "
            "$18.1^{\\circ}$C; (A1) for naming the insulation as the larger "
            "share. A candidate who gives the midpoint $8.5^{\\circ}$C has "
            "assumed equal drops and earns the first mark only.\n\n"
            "**(c)** (M1) for the doubled resistance and the resulting "
            "power; (A1) for the $53\\%$; (A1) for attributing the shortfall "
            "to the unchanged brick resistance. Accept $0.53$ or $53.1\\%$.\n\n"
            "**(d)** (M1) for requiring the total to double; (A1) for "
            "$0.1067$ m; (A1) for the extra $0.0567$ m; (A1) for a check "
            "that the result really does halve the loss. Follow-through: a "
            "candidate who asks for the insulation alone to double will get "
            "$0.100$ m and an extra $0.050$ m, and should lose the first "
            "mark but can still earn the second for correct arithmetic on "
            "their own target.\n\n"
            "**(e)** One mark for naming the fixed brick resistance, one for "
            "stating that the total rather than the changed part must "
            "double. A bare answer of 'because resistances add in series' "
            "earns neither mark.\n\n"
            "Throughout the item, accept answers to two or three significant "
            "figures and accept resistances quoted in kelvin per watt or in "
            "watt per kelvin provided the units are used consistently. Where "
            "a candidate works in heat flux rather than heat current, the "
            "area divides out of every resistance and the same numerical "
            "answers result; do not penalise the choice. The commonest "
            "arithmetic slip is using the outside temperature as positive "
            "four, which changes the temperature difference to seventeen "
            "kelvin and scales every power by a factor of $0.68$; award "
            "follow-through marks on the correctly computed later parts."),
        explanation=(
            "The governing idea is that layers in series share a heat "
            "current, not a temperature drop. The same watts pass through "
            "the brick and through the insulation, so the temperature drop "
            "across each is proportional to its own resistance, and the "
            "total drop is the sum. That makes the wall a potential divider "
            "for temperature exactly as a pair of resistors in series is a "
            "potential divider for voltage, and the resistance formulation "
            "is not an analogy but the same mathematics.\n\n"
            "The numerical asymmetry is severe and worth noticing. The "
            "insulation is ten times less conductive than the brick but only "
            "half as thick, so its resistance is $0.3125$ against the "
            "brick's $0.0417$, a factor of seven and a half. The insulation "
            "therefore carries $88\\%$ of the temperature drop and the brick "
            "only $12\\%$, which is why the interface sits at $18.1$ degrees "
            "rather than at the midpoint. A candidate who checks the answer "
            "against the figure can see this before calculating: the "
            "temperature falls sharply across the thin insulating layer and "
            "hardly at all across the brick.\n\n"
            "Part (d) turns on a distinction that is easy to state and easy "
            "to lose in the algebra. Halving the heat current requires "
            "doubling the total resistance, because $P = \\Delta T / "
            "R_{\\text{tot}}$ and $\\Delta T$ is fixed by the weather. The "
            "brick's $0.0417$ is part of that total and does not move, so "
            "the insulation must carry $0.6667$ of the $0.7083$ required, "
            "which is $0.1067$ metres of material. Doubling the insulation "
            "alone, the natural guess, gives $0.6667$ for the total and a "
            "loss of $37.5$ watts, which is $53\\%$ of the original rather "
            "than $50\\%$. The gap looks small and is real: it is exactly "
            "the brick's share, and no amount of insulation removes it.\n\n"
            "There is a general lesson worth drawing out. In any series "
            "system, improving the dominant element has sharply diminishing "
            "returns, because the fixed elements set a floor. Doubling the "
            "insulation buys a $47\\%$ reduction the first time and a "
            "further $25\\%$ the second time, and the third doubling buys "
            "less again. The same structure appears in electrical circuits, "
            "in series of pipe resistances in fluid flow, and in any chain "
            "of stages where one stage is much slower than the others."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The composite-wall calculation is "
            "standard building physics; the item is built around the "
            "proportional-reasoning trap in part (d)."),
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": (
                "Compute the two resistances, add them, divide the "
                "temperature difference by the sum. Then, asked to halve "
                "the loss, double the thickness of the insulating layer on "
                "the grounds that it dominates the resistance."),
            "failure_point": (
                "The brick's resistance is $0.0417$ kelvin per watt and is "
                "not removable, so the total resistance can only approach "
                "$0.0417 + R_2$ from above. Halving the heat current "
                "requires a total of $0.7083$, and a candidate who asks only "
                "that the insulation reach $0.625$ has left the brick's "
                "contribution out of the target and lands on $37.5$ watts "
                "instead of $35.3$."),
            "wrong_answer": (
                "An extra thickness of $0.050$ m, giving a total of $0.6667$ "
                "kelvin per watt and a loss of $37.5$ watts, reported as "
                "having halved the loss; or an interface temperature of "
                "$8.5$ degrees Celsius from assuming the temperature drop "
                "splits evenly between the layers."),
        },
        verification={
            "solution_skeleton": [
                "form the thermal resistance of each layer from its thickness, conductivity and area",
                "add the two resistances and divide the temperature difference by the total",
                "subtract the brick drop from the inside temperature to find the interface",
                "double the insulation resistance and recompute the heat current for the comparison",
                "double the required total resistance and solve for the insulation thickness needed",
                "check the heat current computed from each layer separately agrees with the total",
            ],
            "method": ("every quantity derived from the four stated material "
                       "and geometry values, then cross-checked"),
            "assertions": [
                "approx(0.100/(0.60*4.0), 0.04166666666666667, 1e-15)",
                "approx(0.050/(0.040*4.0), 0.3125, 1e-15)",
                "approx(0.100/(0.60*4.0) + 0.050/(0.040*4.0), "
                "0.3541666666666667, 1e-15)",
                "approx(25.0/(0.100/(0.60*4.0) + 0.050/(0.040*4.0)), "
                "70.58823529411764, 1e-12)",
                "approx(70.58823529411764/4.0, 17.64705882352941, 1e-12)",
                "approx(21.0 - 70.58823529411764*0.04166666666666667, "
                "18.058823529411764, 1e-12)",
                "approx(70.58823529411764*0.04166666666666667, "
                "2.9411764705882355, 1e-12)",
                "approx(25.0/(0.04166666666666667 + 2*0.3125), 37.5, 1e-12)",
                "approx(37.5/70.58823529411764, 0.53125, 1e-12)",
                "approx(2*(0.04166666666666667 + 0.3125), "
                "0.7083333333333334, 1e-12)",
                "approx(0.7083333333333334 - 0.04166666666666667, "
                "0.6666666666666667, 1e-12)",
                "approx(0.6666666666666667*0.040*4.0, 0.10666666666666667, "
                "1e-12)",
                "approx(0.10666666666666667 - 0.050, 0.05666666666666667, "
                "1e-12)",
                "approx(25.0/(0.04166666666666667 + 0.3125 + "
                "0.05666666666666667/(0.040*4.0)), 35.29411764705882, "
                "1e-12)",
                "approx(35.29411764705882/70.58823529411764, 0.5, 1e-12)",
            ],
        },
    )


# --------------------------------------------------------------- item 4
def it_missing_orders():
    """Single-slit envelope modulating a double slit: the missing orders land
    exactly on the envelope minima in sin theta, but the small-angle fringe
    formula puts them slightly elsewhere.  Lever: derived_limit."""
    lam = 532e-9
    d = 6.00e-6
    a = 2.00e-6
    Ld = 2.40
    dy = lam * Ld / d
    th1 = math.asin(lam / d)
    th2 = math.asin(2 * lam / d)
    th3 = math.asin(3 * lam / d)
    thmin = math.asin(lam / a)
    y1 = Ld * math.tan(th1)
    y2 = Ld * math.tan(th2)
    y3 = Ld * math.tan(th3)
    ymin = Ld * math.tan(thmin)
    assert abs(dy - 0.2128) < 1e-12
    assert abs(th3 - thmin) < 1e-15
    assert abs(ymin - 0.6622591929588614) < 1e-12
    assert abs(y3 - 0.6622591929588614) < 1e-12
    small3 = 3 * dy
    assert abs(small3 - 0.6384) < 1e-12
    assert abs((y3 - small3) / y3 - 0.0360) < 1e-3
    beta = math.pi * a * math.sin(th1) / lam
    assert abs(beta - math.pi / 3) < 1e-12
    assert abs((math.sin(beta) / beta) ** 2 - 0.6839179895857799) < 1e-12
    assert abs(d / a - 3.0) < 1e-12

    W, H = 470, 250
    sx, sy, ax = L.frame(W, H, 42, -2.0, 12.0, 0.0, 1.05)
    svg = [L.svg_open(W, H,
                      "Intensity on the screen against the interference order "
                      "number m from minus two to twelve. A broad single-slit "
                      "envelope with minima at m equals 3, 6 and 9 modulates "
                      "a set of narrow double-slit maxima at every integer. "
                      "The maxima at 3, 6 and 9 are absent."),
           L.SVG_FONT, ax]
    env = []
    for i in range(-240, 241):
        m = i / 20.0
        beta_v = math.pi * m / 3.0
        if abs(beta_v) < 1e-9:
            val = 1.0
        else:
            val = (math.sin(beta_v) / beta_v) ** 2
        env.append((m, val))
    svg.append(L.path(env, sx, sy, colour="#94a3b8", w=1.3, dash="4 3"))
    peaks = []
    for m in range(-2, 13):
        peaks.append((m, 1.0))
    svg.append(L.path(peaks, sx, sy, colour="#2563eb", w=1.6))
    for m in range(-2, 13):
        if m % 3 == 0 and m != 0:
            continue
        svg.append(L.dot(sx(m), sy(1.0), r=3.0, colour="#2563eb"))
    for m in (-2, -1, 0, 1, 2):
        svg.append(L.dot(sx(m), sy(1.0), r=3.0, colour="#2563eb"))
    for m in (3, 6, 9):
        svg.append(L.text(sx(m), sy(1.0) - 16, "missing", size=9.5,
                          colour="#b91c1c"))
        svg.append(L.text(sx(m), sy(0.06), str(m), size=9.5, colour="#b91c1c"))
    for m in (0, 3, 6, 9, 12):
        svg.append(L.text(sx(m), sy(0) + 16, str(m), size=10, anchor="middle"))
    svg.append(L.text(sx(12) + 14, sy(0) + 4, "m", size=11))
    svg.append('<text x="42" y="30" text-anchor="start" font-size="11" '
               'fill="#334155">I / I<tspan dy="3" font-size="8">0</tspan>'
               '</text>')
    svg.append(L.text(sx(9.6), sy(0.92), "single-slit envelope", size=10,
                      colour="#64748b"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The predicted pattern. The dashed curve is the single-slit "
                  "envelope $(\\sin\\beta/\\beta)^2$ with minima at "
                  "$m = 3, 6, 9$; the dots are the double-slit maxima, which "
                  "sit at every integer order. The maxima that fall on the "
                  "envelope minima are absent from the observed pattern.")

    return build(
        id="PHYS-C.3-902",
        subject="Physics HL",
        paper="P2",
        technology="permitted",
        question_type="extended_response",
        syllabus_ref=("C.3 Wave phenomena (single-slit diffraction, "
                      "two-slit interference and the intensity distribution "
                      "of a double slit)"),
        topic="Theme C: Wave behaviour",
        subtopic=("The single-slit diffraction envelope modulates a "
                  "double-slit interference pattern, and the interference "
                  "orders that coincide with the envelope minima are "
                  "missing from the observed pattern"),
        marks=16,
        difficulty=4,
        command_terms=["Determine", "Show that", "Explain", "Predict"],
        tags=["double slit", "single slit", "diffraction envelope",
              "missing orders", "intensity", "small-angle approximation"],
        figure=fig,
        challenge_mechanism=(
            "Two approximations are in play and they disagree in the region "
            "the candidate is asked about. The exact condition for a missing "
            "order is a statement about $\\sin\\theta$, and it puts the third "
            "order exactly on the envelope minimum. The small-angle formula "
            "for fringe spacing, $\\Delta y = \\lambda L/d$, is the one the "
            "candidate reaches for first, and it puts the third order "
            "$3.6\\%$ away from the envelope minimum, which is enough to "
            "conclude, wrongly, that the orders do not coincide. The item "
            "asks for the exact position and then asks the candidate to "
            "account for the difference."),
        question=(
            "Light of wavelength $\\lambda = 532\\,\\text{nm}$ falls "
            "normally on a double slit in an opaque screen. Each slit has "
            "width $a = 2.00\\,\\mu\\text{m}$ and the centres of the two "
            "slits are $d = 6.00\\,\\mu\\text{m}$ apart. The pattern is "
            "observed on a screen a distance "
            "$L = 2.40\\,\\text{m}$ beyond the slits, as sketched in the "
            "figure, which shows the predicted pattern against order number "
            "$m$.\n\n"
            "For a double slit the interference maxima satisfy "
            "$d\\sin\\theta = m\\lambda$ for integer $m$, and the "
            "single-slit diffraction minima from one slit satisfy "
            "$a\\sin\\theta = p\\lambda$ for non-zero integer $p$. The "
            "intensity at angle $\\theta$ is proportional to "
            "$\\cos^2\\alpha\\,(\\sin\\beta/\\beta)^2$ where "
            "$\\alpha = \\pi d\\sin\\theta/\\lambda$ and "
            "$\\beta = \\pi a\\sin\\theta/\\lambda$. You may use the "
            "small-angle relation $\\sin\\theta \\approx \\tan\\theta \\approx "
            "y/L$ where it is valid, and you should say when it is not."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": ("Determine the angular positions, in degrees to three "
                      "significant figures, of the interference maxima for "
                      "$m = 1, 2, 3$ and of the first diffraction minimum.")},
            {"label": "b", "marks": 4, "command_term": "Show that",
             "text": ("Show that the third interference order coincides "
                      "exactly with the first diffraction minimum, and "
                      "determine how many interference orders lie inside the "
                      "central diffraction envelope.")},
            {"label": "c", "marks": 4, "command_term": "Explain",
             "text": ("Using the small-angle formula "
                      "$\\Delta y = \\lambda L/d$, a candidate estimates the "
                      "position of the third order as $0.638\\,\\text{m}$ "
                      "and concludes that it does not coincide with the "
                      "envelope minimum. Explain why the candidate's "
                      "conclusion is wrong, and quantify the error in the "
                      "estimated position.")},
            {"label": "d", "marks": 3, "command_term": "Predict",
             "text": ("Predict the intensity of the observed pattern at the "
                      "position of the second interference maximum as a "
                      "fraction of the intensity of the central maximum, and "
                      "state the value the candidate would obtain if the "
                      "diffraction envelope were ignored.")},
            {"label": "e", "marks": 2, "command_term": "Explain",
             "text": ("Explain, in one or two sentences, why the missing "
                      "orders occur at $m = 3, 6, 9, \\ldots$ and not at "
                      "some other set of orders.")},
        ],
        answer=(
            "**Part (a).** $\\sin\\theta_m = m\\lambda/d = m \\times "
            "532\\times10^{-9}/(6.00\\times10^{-6}) = m \\times 0.088667$.\n\n"
            "$$\\theta_1 = 5.09^{\\circ}, \\quad \\theta_2 = 10.2^{\\circ}, "
            "\\quad \\theta_3 = 15.4^{\\circ} \\quad\\text{(M1)(A1)}.$$\n\n"
            "The first diffraction minimum satisfies "
            "$\\sin\\theta = \\lambda/a = 532\\times10^{-9}/"
            "(2.00\\times10^{-6}) = 0.266$, so\n\n"
            "$$\\theta_{\\text{min}} = 15.4^{\\circ} "
            "\\quad\\text{(A1)}.$$\n\n"
            "**Part (b).** The two conditions coincide when "
            "$m\\lambda/d = p\\lambda/a$, that is when $m = pd/a$ **(M1)**. "
            "Here $d/a = 3$, so the coincidence happens at "
            "$m = 3p$, and for $p = 1$ that is $m = 3$ **(A1)**. The "
            "envelope minimum at $15.4^{\\circ}$ and the third interference "
            "maximum at $15.4^{\\circ}$ are therefore the same position "
            "**(A1)**. The orders inside the central envelope are $m = 1$ "
            "and $m = 2$, so there are two **(A1)**.\n\n"
            "**Part (c).** The small-angle formula replaces "
            "$\\sin\\theta$ by $y/L$, and $\\sin\\theta_3 = 0.266$ is not "
            "small enough for that to be accurate **(M1)**. The exact "
            "position is $y = L\\tan\\theta = 2.40\\tan 15.43^{\\circ} = "
            "0.662\\,\\text{m}$ **(M1)**, whereas $3\\Delta y = 3\\times "
            "0.2128 = 0.638\\,\\text{m}$ **(A1)**. The underestimate is\n\n"
            "$$\\frac{0.662 - 0.638}{0.662} = 3.6\\% \\quad\\text{(A1)}.$$\n\n"
            "The candidate's error is to compare two positions that are both "
            "approximate in the same direction but by different amounts: "
            "the envelope minimum computed with $\\sin\\theta$ and the "
            "fringe position computed with $y/L$ are not on the same "
            "footing **(A1)**.\n\n"
            "**Part (d).** At $m = 2$, $\\alpha = \\pi d\\sin\\theta/\\lambda "
            "= 2\\pi$ so $\\cos^2\\alpha = 1$, and "
            "$\\beta = \\pi a\\sin\\theta/\\lambda = \\pi \\times "
            "(2\\lambda/d)/\\lambda = 2\\pi/3$. Hence\n\n"
            "$$\\left(\\frac{\\sin\\beta}{\\beta}\\right)^2 = "
            "\\left(\\frac{\\sin(2\\pi/3)}{2\\pi/3}\\right)^2 = "
            "\\left(\\frac{0.8660}{2.094}\\right)^2 = 0.171 "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "So the observed intensity at the second maximum is $17\\%$ of "
            "the central maximum **(A1)**. Ignoring the envelope gives $100\\%$ "
            "**(A1)**.\n\n"
            "**Part (e).** A missing order needs an interference maximum and "
            "a diffraction minimum at the same angle, so "
            "$m\\lambda/d = p\\lambda/a$ and therefore $m = p\\,d/a$ "
            "**(A1)**. Since $d/a = 3$ is an integer, every third order is "
            "suppressed and the others are untouched **(A1)**."),
        markscheme_notes=(
            "**(a)** (M1) for forming $m\\lambda/d$ and inverting it; (A1) "
            "for the three angles; (A1) for the diffraction minimum. Accept "
            "$5.09$, $10.2$ and $15.4$ degrees, and $15.4$ degrees for the "
            "minimum. Condone the use of degrees throughout.\n\n"
            "**(b)** (M1) for the coincidence condition $m = pd/a$; (A1) for "
            "$d/a = 3$ and $m = 3$; (A1) for stating the two angles are "
            "equal; (A1) for two orders inside the central envelope. A "
            "candidate who counts $m = 0$ as an order and answers three "
            "loses the final mark.\n\n"
            "**(c)** (M1) for identifying $\\sin\\theta_3 = 0.266$ as too "
            "large for the small-angle replacement; (M1) for the exact "
            "$0.662$ m; (A1) for the small-angle $0.638$ m; (A1) for the "
            "$3.6\\%$ error. Accept $3.5\\%$ or $4\\%$ from rounding. The "
            "final mark is for the statement that the two approximations "
            "are not comparable, not for the numerical difference.\n\n"
            "**(d)** (M1) for $\\beta = 2\\pi/3$ at the second order; (A1) "
            "for $0.171$; (A1) for the $17\\%$; (A1) for $100\\%$. Accept "
            "$0.17$ and $17\\%$. A candidate who reports "
            "$\\cos^2(2\\pi/3) = 0.25$ has confused $\\alpha$ with $\\beta$ "
            "and can earn the first mark only.\n\n"
            "**(e)** One mark for the coincidence condition, one for noting "
            "that $d/a$ is an integer so the suppression repeats at a fixed "
            "interval. Accept a statement that the ratio $d/a = 3$ fixes "
            "which orders are suppressed."),
        explanation=(
            "A double slit produces two patterns at once and they multiply. "
            "The interference between the two slits would give maxima of "
            "equal brightness at $\\sin\\theta = m\\lambda/d$ if each slit "
            "radiated equally in every direction. Each slit does not: a slit "
            "of finite width diffracts its own light into a broad central "
            "lobe with minima at $\\sin\\theta = p\\lambda/a$, and that "
            "single-slit pattern multiplies the interference pattern. The "
            "result is a comb of sharp fringes under a broad envelope, which "
            "is exactly what the figure shows.\n\n"
            "The missing orders are the arithmetic consequence of the two "
            "conditions sharing the same angle. An order is suppressed when "
            "$m\\lambda/d = p\\lambda/a$, that is when $m = p\\,d/a$. The "
            "wavelength cancels, so the set of missing orders depends only "
            "on the geometry: with $d/a = 3$ every third order falls on a "
            "minimum of the envelope and disappears, and the others are "
            "untouched. This is a useful thing to know before looking, "
            "because it predicts the pattern without any integration.\n\n"
            "Part (c) is about the honesty of approximations. The exact "
            "position of a maximum is $y = L\\tan(\\arcsin(m\\lambda/d))$ "
            "and the small-angle formula replaces both $\\tan$ and $\\arcsin$ "
            "by their arguments. At $m = 1$ the argument is $0.0887$ and the "
            "replacement costs a fraction of a per cent. At $m = 3$ it is "
            "$0.266$, and the second-order term in the expansion of $\\tan$ "
            "is $\\theta^3/3$, which is $3.6\\%$ of the leading term. The "
            "candidate who compares the small-angle fringe position with the "
            "exact envelope minimum is comparing two numbers that have been "
            "rounded by different amounts, and the difference they see is an "
            "artefact of the rounding rather than a physical separation.\n\n"
            "Part (d) makes the envelope quantitative. At the second "
            "interference order the two paths differ by exactly two "
            "wavelengths, so the two slits arrive in phase and the "
            "interference factor is one. But the direction is "
            "$\\sin\\theta = 2\\lambda/d = 0.177$, which is $0.67$ of the "
            "way to the envelope minimum at $0.266$, so the single-slit "
            "factor is $\\sin(2\\pi/3)/(2\\pi/3) = 0.414$ and its square is "
            "$0.171$. The observed second maximum is therefore about a sixth "
            "of the brightness of the central one. A candidate who predicts "
            "equal brightness has kept the comb and lost the envelope."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The modulation of a double-slit "
            "pattern by the single-slit envelope is textbook optics; the item "
            "is built around the small-angle discrepancy and the missing-"
            "order condition."),
        difficulty_evidence={
            "lever_type": "derived_limit",
            "naive_path": (
                "Use the small-angle fringe spacing $\\Delta y = \\lambda "
                "L/d$ to place the orders, use $\\sin\\theta = \\lambda/a$ "
                "to place the envelope minimum, and compare the two numbers "
                "directly to decide whether they coincide."),
            "failure_point": (
                "The two approximations are not applied consistently. The "
                "envelope minimum is exact in $\\sin\\theta$ while the "
                "fringe position is a small-angle estimate in $y/L$, and at "
                "$\\sin\\theta = 0.266$ the latter is low by $3.6\\%$. A "
                "candidate who compares them concludes the orders do not "
                "coincide and then cannot explain the missing orders that "
                "the figure plainly shows."),
            "wrong_answer": (
                "A claim that the third order sits $24$ mm away from the "
                "envelope minimum and so is not suppressed; or a prediction "
                "that the second maximum is as bright as the central one "
                "because the two slits arrive in phase there; or missing "
                "orders at half-integers $m = 1.5, 4.5, \\ldots$ from "
                "halving $d/a$ instead of multiplying."),
        },
        verification={
            "solution_skeleton": [
                "invert the interference condition to get the angular positions of the first three maxima",
                "invert the diffraction condition to get the first envelope minimum",
                "equate the two conditions and solve for the missing order numbers",
                "compute the exact screen position with the tangent and compare it with the small-angle estimate",
                "evaluate the diffraction factor at the second maximum and square it for the intensity",
            ],
            "method": ("angles from the two exact conditions; positions from "
                       "L tan(arcsin(.)); envelope factors from the closed "
                       "form"),
            "assertions": [
                "approx(degrees(asin(532e-9/6.00e-6)), 5.0869060450419274, "
                "1e-12)",
                "approx(degrees(asin(2*532e-9/6.00e-6)), 10.214472381521484, "
                "1e-12)",
                "approx(degrees(asin(3*532e-9/6.00e-6)), 15.426381422694531, "
                "1e-12)",
                "approx(degrees(asin(532e-9/2.00e-6)), 15.426381422694531, "
                "1e-12)",
                "approx(asin(3*532e-9/6.00e-6) - asin(532e-9/2.00e-6), 0.0, "
                "1e-15)",
                "approx(6.00e-6/2.00e-6, 3.0, 1e-12)",
                "approx(532e-9*2.40/6.00e-6, 0.2128, 1e-12)",
                "approx(2.40*tan(asin(3*532e-9/6.00e-6)), "
                "0.6622591929588614, 1e-12)",
                "approx(3*532e-9*2.40/6.00e-6, 0.6384, 1e-12)",
                "approx((0.6622591929588614 - 0.6384)/0.6622591929588614, "
                "0.03602697133166637, 1e-12)",
                "approx(pi*2.00e-6*sin(asin(2*532e-9/6.00e-6))/532e-9, "
                "2*pi/3, 1e-12)",
                "approx((sin(2*pi/3)/(2*pi/3))**2, 0.17097949739644505, "
                "1e-12)",
                "approx((sin(2*pi/3)/(2*pi/3))**2, 0.171, 1e-3)",
                "approx((sin(pi/3)/(pi/3))**2, 0.6839179895857799, 1e-12)",
            ],
        },
    )
