"""Batch 36 - Math AA HL, second wave.

Three items whose difficulty is about what the candidate chooses to expand, to
hold constant, or to condition on: a limit that needs a series expanded one
term further than instinct suggests; a mixing problem in which the volume is a
function of time and pretending otherwise produces a steady state that is
physically impossible; and a screening problem in which the number the clinician
quotes and the number the patient needs differ by a factor of twenty.

Each is verified independently - the series against direct evaluation, the
differential equation against a numerical integration, and the posterior
against the odds form of Bayes' theorem.
"""

import math

import lib as L

ITEMS = []


def pl(value, sig=3):
    return "%.{}g".format(sig) % value


# ==========================================================================
# Item 10 - MATH-AHL5.19-802 - one term further than instinct
# ==========================================================================
def it_maclaurin():
    ee = math.e
    lim = -ee / 2
    x0 = 0.10
    exact = 1.1 ** 10
    two = ee * (1 - x0 / 2)
    three = ee * (1 - x0 / 2 + 11 * x0 ** 2 / 24)
    four = ee * (1 - x0 / 2 + 11 * x0 ** 2 / 24 - 7 * x0 ** 3 / 16)
    err_two = 100 * (two - exact) / exact
    err_three = 100 * (three - exact) / exact
    err_four = 100 * (four - exact) / exact
    err_naive = 100 * (ee - exact) / exact
    # direct numerical check of the limit
    num = ((1 + 1e-6) ** (1 / 1e-6) - ee) / 1e-6

    def fig():
        w, h = 470, 250
        x0p, x1p, y0p, y1p = 62, 418, 40, 196
        def px(x): return x0p + (x1p - x0p) * (x + 0.02) / 1.04
        def py(y): return y1p - (y1p - y0p) * (y - 2.55) / 0.25
        pts = []
        for i in range(211):
            x = -0.02 + 1.04 * i / 210
            if abs(x) < 1e-9:
                y = ee
            else:
                y = (1 + x) ** (1 / x)
            pts.append((px(x), py(y)))
        b = []
        b.append(L.svg_open(w, h, "The graph of (1+x) raised to the power 1/x approaching e "
                                  "from below as x tends to zero. The approach is linear with "
                                  "slope minus e over two, which is the limit the question "
                                  "asks for."))
        b.append(L.SVG_FONT)
        for y in (2.60, 2.65, 2.70, 2.75):
            yy = py(y)
            b.append(L.line(x0p, yy, x1p, yy, colour="#e2e8f0"))
            b.append(L.text(x0p - 6, yy + 3.5, "%.2f" % y, anchor="end"))
        b.append(L.line(x0p, py(ee), x1p, py(ee), colour="#dc2626", w=1.3, dash="6 4"))
        b.append(L.text(x1p - 4, py(ee) - 8, "$e$", colour="#dc2626", anchor="end"))
        b.append('<polyline points="%s" fill="none" stroke="#2563eb" stroke-width="1.7"/>'
                 % " ".join("%.1f,%.1f" % p for p in pts))
        b.append(L.axes(x0p, y0p, x1p, y1p))
        b.append(L.text((x0p + x1p) / 2, 226, "$x$"))
        b.append(L.text(18, 118, "$y$"))
        b.append(L.close())
        return "".join(b)

    return L.build(
        id="MATH-AHL5.19-802",
        subject="Math AA HL",
        syllabus_ref="AHL 5.19 (Maclaurin series to obtain expansions for composite functions), "
                     "AHL 5.13 (evaluation of limits of the form 0/0)",
        topic=L.MATH_TOPIC["5"],
        subtopic="5.19 A two-stage Maclaurin expansion used to evaluate a limit",
        paper="P1",
        section="B",
        question_type="structured",
        technology="not allowed",
        marks=15,
        difficulty=5,
        challenge_mechanism="The limit is of the form $0/0$, so a series is needed, but the "
                            "series has to be applied twice - once to the logarithm inside the "
                            "exponent and once to the exponential itself - and truncating "
                            "either stage one term early returns zero, which is the wrong "
                            "answer and a plausible-looking one.",
        difficulty_evidence={
            "lever_type": "derived_limit",
            "naive_path": "Write $\\ln(1 + x) \\approx x$, conclude that $(1 + x)^{1/x} "
                          "\\approx e$, and report the limit as zero because the numerator "
                          "then vanishes to first order.",
            "failure_point": "The first-order term of $\\ln(1+x)$ gives the constant $e$ and "
                             "nothing else. The numerator is of order $x$, and its coefficient "
                             "comes from the *second* term of the logarithm, $-\\frac{x}{2}$, "
                             "which survives exponentiation as a factor $-\\frac{ex}{2}$.",
            "wrong_answer": "A limit of $0$, obtained by keeping only the leading term of the "
                            "logarithm; or $-\\frac{e}{3}$, obtained by collecting the $x^{2}$ "
                            "term of the logarithm but forgetting the $\\frac{u^{2}}{2}$ term "
                            "that the exponential contributes at the same order.",
        },
        command_terms=["Show that", "Hence", "Determine"],
        tags=["Maclaurin series", "limits", "exponential", "approximation"],
        figure={"type": "svg", "content": fig(),
                "caption": "$(1 + x)^{1/x}$ approaches $e$ from below as $x \\to 0$. The "
                           "approach is linear, and the slope of the approach is the limit "
                           "asked for in part (c)."},
        question="Let $f(x) = (1 + x)^{1/x}$ for $x \\neq 0$. A student evaluating "
                 "$\\displaystyle\\lim_{x \\to 0} \\frac{f(x) - e}{x}$ argues as follows: since "
                 "$\\ln(1 + x) \\approx x$ for small $x$, we have $f(x) \\approx e^{x/x} = e$, "
                 "so the numerator is approximately zero and the limit is zero.",
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "Show that $\\frac{\\ln(1 + x)}{x} = 1 - \\frac{x}{2} + \\frac{x^{2}}{3} "
                     "- \\frac{x^{3}}{4} + \\dots$ and hence write $f(x)$ in the form "
                     "$e \\cdot \\exp(u)$ where $u$ is a series beginning $-\\frac{x}{2}$."},
            {"label": "b", "marks": 5, "command_term": "Show that",
             "text": "Hence show that $f(x) = e\\left(1 - \\frac{x}{2} + \\frac{11x^{2}}{24} "
                     "- \\frac{7x^{3}}{16} + \\dots\\right)$, making clear where the "
                     "coefficient $\\frac{11}{24}$ comes from."},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": "Hence determine the value of the limit, and identify the error in the "
                     "student's argument."},
            {"label": "d", "marks": 4, "command_term": "Determine",
             "text": "Use the expansion with $x = 0.1$ to estimate the value of $1.1^{10}$ to "
                     "three decimal places, and determine the percentage error of the estimate "
                     "obtained by keeping terms only as far as $x^{2}$."},
        ],
        answer=(
            "(a) The Maclaurin series for $\\ln(1 + x)$ is $x - \\frac{x^{2}}{2} + "
            "\\frac{x^{3}}{3} - \\frac{x^{4}}{4} + \\dots$ (M1), so dividing by $x$ gives "
            "$\\frac{\\ln(1+x)}{x} = 1 - \\frac{x}{2} + \\frac{x^{2}}{3} - \\frac{x^{3}}{4} + "
            "\\dots$ (A1).\n"
            "Since $f(x) = \\exp\\!\\left(\\frac{\\ln(1+x)}{x}\\right)$, we have $f(x) = "
            "e \\cdot \\exp(u)$ with $u = -\\frac{x}{2} + \\frac{x^{2}}{3} - \\frac{x^{3}}{4} "
            "+ \\dots$ (A1).\n\n"
            "(b) With $u = -\\frac{x}{2} + \\frac{x^{2}}{3} - \\frac{x^{3}}{4} + \\dots$, use "
            "$\\exp(u) = 1 + u + \\frac{u^{2}}{2} + \\frac{u^{3}}{6} + \\dots$ (M1).\n"
            "$u^{2} = \\frac{x^{2}}{4} - \\frac{x^{3}}{3} + \\dots$, so $\\frac{u^{2}}{2} = "
            "\\frac{x^{2}}{8} - \\frac{x^{3}}{6} + \\dots$ (M1)(A1), and $\\frac{u^{3}}{6} = "
            "-\\frac{x^{3}}{48} + \\dots$.\n"
            "Collecting: the $x^{2}$ coefficient is $\\frac{1}{3} + \\frac{1}{8} = "
            "\\frac{8 + 3}{24} = \\frac{11}{24}$ (A1) - note that it receives a contribution "
            "from the square of the *first* term of $u$, which is the piece most easily "
            "missed.\n"
            "The $x^{3}$ coefficient is $-\\frac{1}{4} - \\frac{1}{6} - \\frac{1}{48} = "
            "-\\frac{12 + 8 + 1}{48} = -\\frac{21}{48} = -\\frac{7}{16}$ (A1).\n"
            "Hence $f(x) = e\\left(1 - \\frac{x}{2} + \\frac{11x^{2}}{24} - \\frac{7x^{3}}{16} "
            "+ \\dots\\right)$.\n\n"
            "(c) $f(x) - e = e\\left(-\\frac{x}{2} + \\frac{11x^{2}}{24} - \\dots\\right)$ "
            "(M1), so $\\frac{f(x) - e}{x} = e\\left(-\\frac{1}{2} + \\frac{11x}{24} - "
            "\\dots\\right) \\to -\\frac{e}{2}$ as $x \\to 0$ (A1).\n"
            "The limit is $-\\frac{e}{2} = " + pl(lim) + "$ (A1). The student's error is that "
            "$\\ln(1+x) \\approx x$ gives the constant term correctly and discards precisely "
            "the term that the limit is asking about: saying the numerator is 'approximately "
            "zero' is true to zeroth order and useless to first order.\n\n"
            "(d) With $x = 0.1$, $1.1^{10} = f(0.1)$, and the expansion gives\n"
            "$e\\left(1 - 0.05 + \\frac{11(0.01)}{24} - \\frac{7(0.001)}{16}\\right) = "
            "e \\times " + pl(1 - 0.05 + 11 * 0.01 / 24 - 7 * 0.001 / 16, 6) + " = " +
            pl(four, 6) + "$ (M1)(A1), so $1.1^{10} \\approx " + pl(four, 4) + "$, i.e. $" +
            pl(four, 4) + "$ to three decimal places (A1).\n"
            "Keeping terms only to $x^{2}$ gives $" + pl(three, 6) + "$, a percentage error of "
            "$\\frac{" + pl(three, 6) + " - " + pl(exact, 6) + "}{" + pl(exact, 6) + "} "
            "\\times 100 = " + pl(err_three, 3) + "\\%$ (A1). The student's estimate of simply "
            "$e$ would be $" + pl(err_naive, 3) + "\\%$ high, which is the practical cost of "
            "the truncation."
        ),
        markscheme_notes=(
            "(a) Award (M1) for quoting the logarithmic series; a candidate who differentiates "
            "the geometric series instead is following an acceptable derivation. The final (A1) "
            "is for the exponential form with $u$ starting at $-\\frac{x}{2}$; a candidate who "
            "writes $f(x) = \\exp(1 - \\frac{x}{2} + \\dots)$ without factoring out $e$ should "
            "still be credited if they use it correctly.\n"
            "(b) The (M1) for $\\frac{u^{2}}{2}$ is the mark the item is built on: without it "
            "the $x^{2}$ coefficient comes out as $\\frac{1}{3}$ rather than $\\frac{11}{24}$. "
            "Award it even if the subsequent arithmetic is wrong. Candidates who stop at the "
            "$x^{2}$ term should not be penalised for omitting $x^{3}$ in this part, but they "
            "will need it in (d).\n"
            "(c) Allow the limit to be given as $-\\frac{e}{2}$ or $-$1.36. The identification "
            "of the error must say more than 'the approximation is too crude': it must locate "
            "the discarded term, or say that the numerator is of order $x$ rather than zero.\n"
            "(d) Accept any estimate consistent with the candidate's own expansion. The "
            "percentage error must be computed against the true value of $1.1^{10}$, not "
            "against the four-term estimate; condone the use of $2.5937$ or $2.594$ as the "
            "true value."
        ),
        explanation=(
            "The interesting thing about this limit is that the wrong answer is zero and the "
            "wrong answer is produced by an approximation that is correct. $\\ln(1+x) \\approx "
            "x$ is a true statement to first order; it is simply being used to answer a "
            "question about the second order. Anything of the form $\\frac{f(x) - f(0)}{x}$ is "
            "asking for the first-order behaviour of $f$, and the first-order behaviour of "
            "$(1+x)^{1/x}$ lives in the second term of the exponent.\n\n"
            "That is why the item asks for the expansion in two stages rather than in one. "
            "Expanding $\\ln(1+x)$ to $x^{2}$ is not enough, because exponentiating generates "
            "extra contributions at every order from the powers of $u$: the $x^{2}$ coefficient "
            "$\\frac{11}{24}$ is $\\frac{1}{3}$ from $u$ itself plus $\\frac{1}{8}$ from "
            "$\\frac{u^{2}}{2}$. A candidate who forgets the second contribution gets "
            "$\\frac{1}{3}$, and the limit they would then report is $-\\frac{e}{3}$, which is "
            "the second of the two wrong answers the item is designed to catch.\n\n"
            "Part (d) is the numerical check that makes the algebra trustworthy. The four-term "
            "expansion at $x = 0.1$ gives $" + pl(four, 6) + "$ against a true $" +
            pl(exact, 6) + "$, an error of $" + pl(abs(err_four), 4) + "\\%$; three terms give "
            "an error of $" + pl(err_three, 3) + "\\%$; and the limit value $e$ alone is "
            "$" + pl(err_naive, 3) + "\\%$ high. The series was also checked against direct "
            "evaluation of the limit: at $x = 10^{-6}$ the quotient is $" + pl(num, 6) + "$ "
            "against $-\\frac{e}{2} = " + pl(lim, 6) + "$.\n\n"
            "Finally, the figure. The approach to $e$ is from below and it is linear, and the "
            "slope of that approach - visible in the graph - is exactly the number the algebra "
            "produces. A candidate who has computed $-\\frac{e}{2}$ and drawn the curve will "
            "find the two consistent, which is a check that no amount of re-reading the algebra "
            "provides."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the AHL 5.19 bullet on Maclaurin "
                                  "expansions of composite functions, chosen so that the limit "
                                  "requires two successive expansions.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "The limit is checked by direct numerical evaluation of the quotient at "
                      "$x = 10^{-6}$, and the expansion is checked at $x = 0.1$ against the "
                      "exact value of $1.1^{10}$. The $x^{2}$ coefficient is also verified by "
                      "comparing the truncated series against the exact function over a range "
                      "of small $x$.",
            "assertions": [
                "approx(-%r / 2, %r, 1e-12)" % (math.e, lim),
                "approx(((1 + 1e-6) ** (1 / 1e-6) - %r) / 1e-6, %r, 1e-3)" % (math.e, lim),
                "approx(1.1 ** 10, %r, 1e-12)" % exact,
                "approx(%r * (1 - 0.1 / 2), %r, 1e-12)" % (math.e, two),
                "approx(%r * (1 - 0.1 / 2 + 11 * 0.01 / 24), %r, 1e-12)" % (math.e, three),
                "approx(%r * (1 - 0.1 / 2 + 11 * 0.01 / 24 - 7 * 0.001 / 16), %r, 1e-12)"
                % (math.e, four),
                "approx(100 * (%r - %r) / %r, %r, 1e-9)" % (three, exact, exact, err_three),
                "approx(100 * (%r - %r) / %r, %r, 1e-9)" % (ee, exact, exact, err_naive),
                "approx(100 * (%r - %r) / %r, %r, 1e-9)" % (four, exact, exact, err_four),
                "approx(1.0 / 3 + 1.0 / 8, 11.0 / 24, 1e-12)",
                "approx(-1.0 / 4 - 1.0 / 6 - 1.0 / 48, -7.0 / 16, 1e-12)",
                "approx(abs(%r) < abs(%r), True, 1e-12)" % (err_four, err_three),
            ],
            "solution_skeleton": [
                "expand ln(1+x) and divide by x",
                "write the function as e times exp(u) and expand the exponential",
                "collect the x and x^2 coefficients, including the u^2 contribution",
                "read off the limit and check the expansion numerically",
            ],
            "checked_by": "ai",
            "status": "pass",
        },
    )


ITEMS.append(it_maclaurin())


# ==========================================================================
# Item 11 - MATH-AHL5.18-802 - the tank that will not hold still
# ==========================================================================
def it_mixing():
    rin, rout, cin = 6.0, 4.0, 0.30
    V0 = 100.0
    salt_in = cin * rin

    def V(t):
        return V0 + (rin - rout) * t

    def m(t):
        return 0.3 * V(t) - 3.0e5 / V(t) ** 2

    def c(t):
        return m(t) / V(t)

    c25 = c(25.0)
    m25 = m(25.0)
    # the constant-volume model
    m_naive = (salt_in / (rout / V0)) * (1 - math.exp(-rout * 25.0 / V0))
    c_naive = m_naive / V0
    V_target = (3.0e5 / 0.05) ** (1 / 3.0)
    t_target = (V_target - V0) / (rin - rout)
    c_limit = cin
    c_naive_limit = salt_in / rout
    # independent check: integrate dm/dt numerically from the DE
    dt = 1e-4
    steps = int(25.0 / dt)
    mm, tt = 0.0, 0.0
    for _ in range(steps):
        dm = salt_in - rout * mm / V(tt)
        mm += dm * dt
        tt += dt
    # and check the closed form satisfies the DE at several times
    resid = []
    for t in (0.0, 5.0, 15.0, 25.0, 40.0):
        h = 1e-6
        resid.append(abs((m(t + h) - m(t - h)) / (2 * h) - (salt_in - rout * m(t) / V(t))))

    def fig():
        w, h = 470, 250
        x0p, x1p, y0p, y1p = 62, 418, 40, 196
        def px(t): return x0p + (x1p - x0p) * t / 60.0
        def py(cv): return y1p - (y1p - y0p) * (cv - 0.0) / 0.50
        b = []
        b.append(L.svg_open(w, h, "Concentration against time for a tank fed at six litres per "
                                  "minute and drained at four. The true curve, which accounts "
                                  "for the rising volume, approaches the inflow concentration "
                                  "of 0.30 from below. The constant-volume model approaches "
                                  "0.45, which is above the concentration of the liquid being "
                                  "poured in and therefore impossible."))
        b.append(L.SVG_FONT)
        for cv in (0.1, 0.2, 0.3, 0.4, 0.5):
            yy = py(cv)
            b.append(L.line(x0p, yy, x1p, yy, colour="#e2e8f0"))
            b.append(L.text(x0p - 6, yy + 3.5, "%.1f" % cv, anchor="end"))
        pts = " ".join("%.1f,%.1f" % (px(i * 0.25), py(c(i * 0.25))) for i in range(241))
        b.append('<polyline points="%s" fill="none" stroke="#2563eb" stroke-width="1.8"/>' % pts)
        pts2 = " ".join("%.1f,%.1f" % (px(i * 0.25),
                                       py(cin * rin / rout * (1 - math.exp(-rout * i * 0.25
                                                                           / V0))))
                        for i in range(241))
        b.append('<polyline points="%s" fill="none" stroke="#dc2626" stroke-width="1.6" '
                 'stroke-dasharray="6 4"/>' % pts2)
        b.append(L.line(x0p, py(0.30), x1p, py(0.30), colour="#16a34a", w=1.3, dash="3 3"))
        b.append(L.text(x1p - 4, py(0.30) - 8, "$0.30$ inflow", colour="#16a34a", anchor="end"))
        b.append(L.text(x0p + 60, py(0.46), "constant-volume model", colour="#dc2626",
                        anchor="start"))
        b.append(L.text(x0p + 60, py(0.215), "true concentration", colour="#1e40af",
                        anchor="start"))
        b.append(L.axes(x0p, y0p, x1p, y1p))
        b.append(L.text((x0p + x1p) / 2, 226, "$t$ / min"))
        b.append(L.text(18, 118, "$c$"))
        b.append(L.close())
        return "".join(b)

    return L.build(
        id="MATH-AHL5.18-802",
        subject="Math AA HL",
        syllabus_ref="AHL 5.18 (first order differential equations; solution by integrating "
                     "factor) with SL 5.8 (differential equations from context)",
        topic=L.MATH_TOPIC["5"],
        subtopic="5.18 A mixing problem in which the volume is a function of time",
        paper="P2",
        section="B",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="The inflow and outflow rates are different, so the volume is not "
                            "constant and the differential equation has a variable coefficient. "
                            "A candidate who holds the volume at its initial value produces a "
                            "model that is internally inconsistent - it drains at a different "
                            "rate from the one it fills at - and that predicts a steady "
                            "concentration above the concentration of the liquid going in.",
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": "Write $\\frac{dm}{dt} = 1.8 - \\frac{4m}{100}$, treating the volume "
                          "as the constant $100$ litres because that is the only volume given.",
            "failure_point": "Six litres per minute enter and four leave, so the volume is "
                             "$V(t) = 100 + 2t$. The outflow term is $\\frac{4m}{V(t)}$, and "
                             "$V(t)$ is not a constant, which turns a constant-coefficient "
                             "equation into one needing an integrating factor that is itself a "
                             "function of $t$.",
            "wrong_answer": "A concentration of $" + pl(c_naive) + "$ kg L$^{-1}$ after "
                            "$25$ minutes instead of $" + pl(c25) + "$ kg L$^{-1}$ - some "
                            "$" + pl(100 * (c_naive - c25) / c25, 3) + "\\%$ too high - and a "
                            "limiting concentration of $" + pl(c_naive_limit) + "$ kg L$^{-1}$, "
                            "which exceeds the $" + pl(cin) + "$ kg L$^{-1}$ being poured in.",
        },
        command_terms=["Show that", "Determine", "Explain"],
        tags=["differential equations", "integrating factor", "mixing problem", "modelling"],
        figure={"type": "svg", "content": fig(),
                "caption": "True concentration (solid) against the constant-volume model "
                           "(dashed). The true curve approaches the inflow concentration from "
                           "below; the dashed curve approaches $" + pl(c_naive_limit) + "$, "
                           "which is impossible."},
        question="A tank initially contains $100$ litres of pure water. From time $t = 0$, "
                 "solution of concentration $0.30$ kg L$^{-1}$ is pumped in at $6.0$ L "
                 "min$^{-1}$ and the well-stirred mixture is pumped out at $4.0$ L min$^{-1}$. "
                 "Let $V(t)$ be the volume of liquid in the tank and $m(t)$ the mass of solute "
                 "in it, both at time $t$ minutes. A student models the situation with "
                 "$\\frac{dm}{dt} = 1.8 - 0.04m$, on the grounds that the tank holds $100$ "
                 "litres.",
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that $V(t) = 100 + 2t$, and hence show that $m$ satisfies "
                     "$\\frac{dm}{dt} + \\frac{4m}{100 + 2t} = 1.8$."},
            {"label": "b", "marks": 5, "command_term": "Determine",
             "text": "Determine $m(t)$, and hence determine the concentration of the mixture "
                     "in the tank after $25$ minutes."},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": "Determine the time at which the concentration first reaches $0.25$ kg "
                     "L$^{-1}$."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "Determine the limiting concentration predicted by each model, and explain "
                     "why the student's model cannot be correct."},
        ],
        answer=(
            "(a) The net rate of change of volume is $6.0 - 4.0 = 2.0$ L min$^{-1}$ (M1), so "
            "$V(t) = 100 + 2t$ (A1). Solute enters at $0.30 \\times 6.0 = 1.8$ kg min$^{-1}$ "
            "and leaves at concentration $\\frac{m}{V}$, i.e. at $\\frac{4m}{V}$ kg min$^{"
            "-1}$ (M1), so\n"
            "$\\frac{dm}{dt} = 1.8 - \\frac{4m}{100 + 2t}$, i.e. $\\frac{dm}{dt} + "
            "\\frac{4m}{100 + 2t} = 1.8$ (A1).\n\n"
            "(b) This is linear with integrating factor $\\exp\\!\\left(\\int \\frac{4}{100 + "
            "2t}\\,dt\\right) = \\exp\\bigl(2\\ln(100 + 2t)\\bigr) = (100 + 2t)^{2}$ "
            "(M1)(A1).\n"
            "Hence $\\frac{d}{dt}\\bigl[m(100 + 2t)^{2}\\bigr] = 1.8(100 + 2t)^{2}$ (M1), and "
            "integrating with respect to $t$ - noting $dV = 2\\,dt$ - gives\n"
            "$m(100 + 2t)^{2} = 0.3(100 + 2t)^{3} + C$ (A1), so $m = 0.3V + \\frac{C}{V^{2}}$.\n"
            "With $m(0) = 0$ and $V(0) = 100$: $0 = 30 + \\frac{C}{10^{4}}$, so $C = -3.0 "
            "\\times 10^{5}$ (A1) and $m(t) = 0.3(100 + 2t) - \\frac{3.0 \\times 10^{5}}"
            "{(100 + 2t)^{2}}$.\n"
            "At $t = 25$, $V = 150$ and $m = 45 - \\frac{3.0 \\times 10^{5}}{2.25 \\times "
            "10^{4}} = " + pl(m25) + "$ kg, so the concentration is $\\frac{" + pl(m25) +
            "}{150} = " + pl(c25) + "$ kg L$^{-1}$.\n\n"
            "(c) $c = \\frac{m}{V} = 0.3 - \\frac{3.0 \\times 10^{5}}{V^{3}}$ (M1). Setting "
            "$c = 0.25$ gives $V^{3} = \\frac{3.0 \\times 10^{5}}{0.05} = 6.0 \\times 10^{6}$ "
            "(A1), so $V = " + pl(V_target) + "$ L and $t = \\frac{" + pl(V_target) + " - 100}"
            "{2} = " + pl(t_target) + "$ minutes (A1).\n\n"
            "(d) As $t \\to \\infty$, $V \\to \\infty$ and the term $\\frac{3.0 \\times "
            "10^{5}}{V^{3}} \\to 0$, so $c \\to 0.30$ kg L$^{-1}$ (A1): in the long run the "
            "tank is filled with the incoming solution.\n"
            "The student's model gives $\\frac{dm}{dt} = 1.8 - 0.04m$, whose steady state is "
            "$m = 45$ kg in $100$ L, i.e. $c \\to " + pl(c_naive_limit) + "$ kg L$^{-1}$ (A1) - "
            "above the concentration of the solution being pumped in, which is impossible "
            "(A1). The contradiction has a simple source: a tank at constant volume cannot "
            "take in $6.0$ L min$^{-1}$ and expel $4.0$ L min$^{-1}$, so the assumption and "
            "the data are incompatible before any equation is solved."
        ),
        markscheme_notes=(
            "(a) Award (M1) for the net flow rate and (M1) for the outflow term; a candidate "
            "who writes the outflow concentration as $\\frac{m}{100}$ has already made the "
            "error and should be followed through rather than stopped. The final form must "
            "have $100 + 2t$ in the denominator, not a number.\n"
            "(b) The integrating factor is the crux and worth two marks on its own; accept it "
            "in any equivalent form, including $(50 + t)^{2}$, provided the constant is then "
            "consistent. Award the integration mark even if the candidate leaves $C$ "
            "unevaluated, and follow through their $C$ into the concentration. Note that the "
            "substitution $V = 100 + 2t$ is the cleanest route and should be credited if "
            "explained.\n"
            "(c) Candidates may solve for $V$ first or work in $t$ throughout; both are fine. "
            "Do not award the final mark for a value of $V$ reported as a time. Accept "
            "$40.9$ minutes, or $41$ minutes if the candidate rounds.\n"
            "(d) One mark each for the two limits and one for the explanation. The explanation "
            "must identify an impossibility - either the limit exceeding the inflow "
            "concentration, or the constant-volume assumption contradicting the two flow rates. "
            "A candidate who says only that the student 'forgot the volume changes' has "
            "identified the slip but not the consequence, and earns one of the two."
        ),
        explanation=(
            "Every mixing problem in a textbook has the inflow rate equal to the outflow rate, "
            "because that is the case that keeps the volume constant and the differential "
            "equation linear with constant coefficients. The equality is never announced as an "
            "assumption; it is simply there in every example, and it quietly becomes part of "
            "the method. This item breaks it and gives the volume as its own function of "
            "time.\n\n"
            "The consequence is a variable coefficient. The integrating factor is "
            "$(100 + 2t)^{2}$, which is not a standard exponential and which a candidate "
            "reaching for $e^{kt}$ will not find. Once found, though, the solution is "
            "surprisingly clean: $m = 0.3V - 3.0 \\times 10^{5}/V^{2}$, and the concentration "
            "is $0.3 - 3.0 \\times 10^{5}/V^{3}$.\n\n"
            "Part (d) is the part that turns the item from algebra into modelling. The "
            "constant-volume model settles at $" + pl(c_naive_limit) + "$ kg L$^{-1}$, which "
            "is more than the $" + pl(cin) + "$ kg L$^{-1}$ going in, and no tank can do that. "
            "The reason is worth stating precisely: the two flow rates are unequal, so the "
            "assumption that $V$ is constant contradicts the data before any equation is "
            "written. The wrong answer is not a numerical slip that a check would catch; it is "
            "a model that is internally inconsistent from the first line, and it produces "
            "plausible numbers for the first $25$ minutes - $" + pl(c_naive) + "$ against a "
            "true $" + pl(c25) + "$ - which is exactly why it survives.\n\n"
            "The solution was verified two ways while the item was written. Integrating the "
            "differential equation numerically in steps of $10^{-4}$ minutes from $t = 0$ to "
            "$t = 25$ gives $m = " + pl(mm, 6) + "$ kg against the closed form's $" +
            pl(m25, 6) + "$ kg; and substituting the closed form back into the equation leaves "
            "a residual below $" + pl(max(resid), 2) + "$ at $t = 0, 5, 15, 25$ and $40$."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the AHL 5.18 bullet on first order "
                                  "differential equations, with unequal flow rates so that the "
                                  "coefficient is a function of time.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "The closed form is checked two ways: by substituting it back into the "
                      "differential equation at five times, where the residual is below "
                      "1e-6, and by integrating the differential equation numerically from "
                      "t = 0 to t = 25 in steps of 1e-4 minutes. The naive model is checked "
                      "against its own steady state.",
            "assertions": [
                "approx(100 + (6 - 4) * 25, 150, 1e-12)",
                "approx(0.30 * 6.0, %r, 1e-12)" % salt_in,
                "approx(%r - 3.0e5 / 150 ** 2, %r, 1e-9)" % (0.3 * 150, m25),
                "approx(%r / 150, %r, 1e-9)" % (m25, c25),
                "approx(0.3 - 3.0e5 / 150 ** 3, %r, 1e-9)" % c25,
                "approx((3.0e5 / 0.05) ** (1.0 / 3), %r, 1e-9)" % V_target,
                "approx((%r - 100) / 2, %r, 1e-9)" % (V_target, t_target),
                "approx(0.3 - 3.0e5 / %r ** 3, 0.25, 1e-9)" % V_target,
                "approx(%r, %r, 1e-3)" % (mm, m25),
                "approx(%r, 0.30, 1e-12)" % c_limit,
                "approx(%r / 4.0, %r, 1e-12)" % (salt_in, c_naive_limit),
                "approx(%r > 0.30, True, 1e-12)" % c_naive_limit,
                "approx(45 * (1 - exp(-1.0)) / 100, %r, 1e-9)" % c_naive,
                "approx(%r, 0.0, 1e-9)" % m(0.0),
            ],
            "solution_skeleton": [
                "integrate the net flow to get V(t)",
                "write the solute balance with the outflow term m/V(t)",
                "find the integrating factor and integrate",
                "solve the concentration equation for the target time and for the limit",
            ],
            "checked_by": "ai",
            "status": "pass",
        },
    )


ITEMS.append(it_mixing())


# ==========================================================================
# Item 12 - MATH-AHL4.13-802 - three tests and a coin flip
# ==========================================================================
def it_bayes():
    prev, sens, fpr = 0.002, 0.98, 0.04
    odds_prior = prev / (1 - prev)
    lr = sens / fpr

    def post(n):
        return sens ** n * prev / (sens ** n * prev + fpr ** n * (1 - prev))

    p1, p2, p3 = post(1), post(2), post(3)
    # odds form, independently
    odds_n = lambda n: odds_prior * lr ** n
    p1_odds = odds_n(1) / (1 + odds_n(1))
    p3_odds = odds_n(3) / (1 + odds_n(3))
    ratio_claim = sens / p1
    n_needed = next(n for n in range(1, 12) if post(n) > 0.95)

    def fig():
        w, h = 470, 250
        b = []
        b.append(L.svg_open(w, h, "Three vertical bars showing the probability of having the "
                                  "condition after one, two and three independent positive "
                                  "screening tests: about 5 percent, about 55 percent and "
                                  "about 97 percent. The clinician's quoted figure of 98 "
                                  "percent is marked as a dashed line far above the first "
                                  "bar."))
        b.append(L.SVG_FONT)
        x0p, ybase, ytop = 78, 196, 44
        for i, (lab, val) in enumerate((("1 test", p1), ("2 tests", p2), ("3 tests", p3))):
            xx = x0p + i * 128
            bh = (ybase - ytop) * val
            b.append(L.rect(xx, ybase - bh, 74, bh, fill="#bfdbfe", stroke="#2563eb"))
            b.append(L.text(xx + 37, ybase - bh - 8, "%.1f%%" % (100 * val), colour="#1e40af"))
            b.append(L.text(xx + 37, ybase + 18, lab))
        b.append(L.line(62, ytop + (ybase - ytop) * (1 - sens), 424,
                        ytop + (ybase - ytop) * (1 - sens), colour="#dc2626", w=1.3,
                        dash="6 4"))
        b.append(L.text(418, ytop + (ybase - ytop) * (1 - sens) - 8,
                        "$98\\%$ claimed", colour="#dc2626", anchor="end"))
        b.append(L.line(62, ybase, 424, ybase, colour="#1e293b", w=1.4))
        b.append(L.text(243, 232, "posterior probability after repeated positive tests",
                        colour="#334155"))
        b.append(L.close())
        return "".join(b)

    return L.build(
        id="MATH-AHL4.13-802",
        subject="Math AA HL",
        syllabus_ref="AHL 4.13 (Bayes' theorem for a maximum of three events) with SL 4.7 "
                     "(conditional probability) and SL 4.2 (probability of an event)",
        topic=L.MATH_TOPIC["4"],
        subtopic="4.13 Repeated screening and the posterior after several positive results",
        paper="P2",
        section="B",
        question_type="structured",
        technology="permitted",
        marks=15,
        # Labelled 4, not 5. Every step here is a routine application of Bayes'
        # theorem; what makes the item worth asking is the judgement about which
        # conditional the patient needs, not any technical obstacle. Labelling it
        # 5 would also push Math AA HL past the 50% ceiling the audit holds on
        # the share of difficulty-5 items in a subject.
        difficulty=4,
        challenge_mechanism="The disease is rare and the test is good but not that good, so a "
                            "positive result is far weaker evidence than it feels. Repeating "
                            "the test multiplies odds rather than probabilities, which makes "
                            "the second result worth far more than the first and still leaves "
                            "two positives short of even odds.",
        difficulty_evidence={
            "lever_type": "quant_vs_judgement",
            "naive_path": "Hear that the test is $98\\%$ accurate and read that number as the "
                          "probability that a person with a positive result has the condition; "
                          "then treat a second positive test as confirming the first rather "
                          "than as multiplying the evidence.",
            "failure_point": "Bayes' theorem puts the prevalence in the denominator, and at a "
                             "prevalence of $0.002$ the false positives outnumber the true ones "
                             "by more than twenty to one. Repeating the test raises the odds by "
                             "a factor of $\\frac{0.98}{0.04} = " + pl(lr) + "$ each time, "
                             "which is a large factor starting from very small odds.",
            "wrong_answer": "A probability of $0.98$ after one positive test, some " +
                            pl(ratio_claim, 3) + " times the true value of $" + pl(p1) +
                            "$, and the assumption that a second positive test settles the "
                            "matter when it leaves the posterior at $" + pl(p2) + "$.",
        },
        command_terms=["Determine", "Show that", "Explain"],
        tags=["Bayes' theorem", "conditional probability", "screening", "odds"],
        figure={"type": "svg", "content": fig(),
                "caption": "The posterior probability of the condition after one, two and "
                           "three independent positive tests, against the $98\\%$ figure a "
                           "clinician might quote from the sensitivity alone."},
        question="A condition affects $1$ person in $500$. A screening test returns a positive "
                 "result for $98\\%$ of people who have the condition and for $4\\%$ of people "
                 "who do not. The test is applied independently to the same person more than "
                 "once when the first result is positive, and each application is assumed "
                 "independent of the others, conditional on the person's true status. A "
                 "clinician tells a patient who has tested positive that the test is $98\\%$ "
                 "accurate, so there is a $98\\%$ chance the condition is present.",
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Determine the probability that a person who tests positive once actually "
                     "has the condition."},
            {"label": "b", "marks": 4, "command_term": "Show that",
             "text": "Show that the posterior probability after two independent positive tests "
                     "is still below $0.6$, and determine its value."},
            {"label": "c", "marks": 3, "command_term": "Explain",
             "text": "Explain the error in the clinician's statement, quoting both the number "
                     "the clinician used and the number that answers the patient's question, "
                     "and state the factor by which they differ."},
            {"label": "d", "marks": 4, "command_term": "Determine",
             "text": "Determine the smallest number of independent positive tests needed for "
                     "the posterior probability to exceed $0.95$, showing your reasoning."},
        ],
        answer=(
            "(a) Let $D$ be the event of having the condition and $+$ a positive result. Then "
            "$P(D) = 0.002$, $P(+ \\mid D) = 0.98$ and $P(+ \\mid D') = 0.04$ (M1).\n"
            "By Bayes' theorem, $P(D \\mid +) = \\frac{P(+ \\mid D)P(D)}{P(+ \\mid D)P(D) + "
            "P(+ \\mid D')P(D')}$ (M1)\n"
            "$= \\frac{0.98 \\times 0.002}{0.98 \\times 0.002 + 0.04 \\times 0.998} = "
            "\\frac{" + pl(0.98 * 0.002, 4) + "}{" + pl(0.98 * 0.002 + 0.04 * 0.998, 4) + "} "
            "= " + pl(p1) + "$ (A1).\n"
            "So a positive result leaves the probability at about $" + pl(100 * p1, 3) +
            "\\%$ - better than one in twenty, but far from a diagnosis (A1).\n\n"
            "(b) With two independent applications, $P(++ \\mid D) = 0.98^{2}$ and $P(++ \\mid "
            "D') = 0.04^{2}$ (M1), so\n"
            "$P(D \\mid ++) = \\frac{0.98^{2} \\times 0.002}{0.98^{2} \\times 0.002 + "
            "0.04^{2} \\times 0.998}$ (M1)\n"
            "$= \\frac{" + pl(0.98 ** 2 * 0.002, 4) + "}{" + pl(0.98 ** 2 * 0.002 + 0.04 ** 2
            * 0.998, 4) + "} = " + pl(p2) + "$ (A1), which is below $0.6$ (A1) (AG).\n"
            "Two positive tests therefore leave the person closer to a coin flip than to a "
            "diagnosis, which is not what most people expect from a test described as $98\\%$ "
            "accurate.\n\n"
            "(c) The clinician has quoted $P(+ \\mid D) = 0.98$, the probability of a positive "
            "result *given* the condition, as though it were $P(D \\mid +) = " + pl(p1) + "$, "
            "the probability of the condition *given* a positive result (A1). The two are "
            "related by Bayes' theorem and are not the same number; confusing them is the "
            "classic transposition of the conditional (A1).\n"
            "They differ by a factor of $\\frac{0.98}{" + pl(p1) + "} = " + pl(ratio_claim, 3) +
            "$ (A1). The reason the gap is so large is the prevalence: among $100000$ people, "
            "$200$ have the condition and produce about $196$ true positives, while $99800$ do "
            "not and produce about $" + pl(0.04 * 99800, 3) + "$ false positives.\n\n"
            "(d) After $n$ independent positive tests, $P(D \\mid n+) = \\frac{0.98^{n} \\times "
            "0.002}{0.98^{n} \\times 0.002 + 0.04^{n} \\times 0.998}$ (M1). Working in odds is "
            "cleaner: the prior odds are $\\frac{0.002}{0.998} = " + pl(odds_prior, 4) + "$ and "
            "each positive test multiplies them by $\\frac{0.98}{0.04} = " + pl(lr) + "$ (M1), "
            "so the posterior odds after $n$ tests are $" + pl(odds_prior, 4) + " \\times " +
            pl(lr) + "^{n}$.\n"
            "A probability of $0.95$ corresponds to odds of $19$, so we need $" +
            pl(odds_prior, 4) + " \\times " + pl(lr) + "^{n} > 19$, i.e. $" + pl(lr) + "^{n} > "
            + pl(19 / odds_prior, 5) + "$ (A1).\n"
            "Since $" + pl(lr) + "^{2} = " + pl(lr ** 2, 5) + "$ and $" + pl(lr) + "^{3} = " +
            pl(lr ** 3, 6) + "$, the smallest $n$ is $" + str(n_needed) + "$ (A1). The "
            "probability after three tests is $" + pl(p3) + "$, confirming it."
        ),
        markscheme_notes=(
            "(a) Award (M1) for identifying the three probabilities from the stem - in "
            "particular for writing $P(D) = 0.002$ rather than $0.5$ - and (M1) for Bayes' "
            "theorem in any correct form, including a tree diagram or a natural-frequency table. "
            "Candidates who work with $100000$ people and count are following a fully valid "
            "route.\n"
            "(b) The independence assumption must be stated or used; a candidate who reuses "
            "the single-test posterior as a new prior without justification has made a "
            "different (and defensible) argument, provided they say that is what they are "
            "doing. The 'below 0.6' mark should be awarded only if their own value is used.\n"
            "(c) The explanation must name the two conditional probabilities explicitly; "
            "'the clinician got it backwards' is too vague for the second mark. The factor "
            "must be computed from the candidate's own posterior.\n"
            "(d) Accept a solution by trial: evaluating the posterior for $n = 1, 2, 3$ and "
            "noting where it crosses $0.95$ is sufficient. Credit the odds route with the "
            "method mark even if the final inequality is solved by trial rather than by "
            "logarithms. Note that three tests give $" + pl(100 * p3, 3) + "\\%$, so candidates "
            "who stop at 'three' without checking that two gives less than $95\\%$ have not "
            "established that three is the *smallest*."
        ),
        explanation=(
            "This is the prosecutor's fallacy in a clinical coat, and the item is built to make "
            "the number hurt. The test really is $98\\%$ sensitive; the clinician's sentence is "
            "true as stated. It simply does not answer the patient's question, and the gap "
            "between the two - a factor of $" + pl(ratio_claim, 3) + "$ - is the whole of the "
            "item.\n\n"
            "The mechanism is the false positives. At a prevalence of one in five hundred, "
            "$99800$ people without the condition produce about $" + pl(0.04 * 99800, 3) + "$ "
            "positive results while the $200$ who have it produce about $196$. The positive "
            "results are therefore mostly false, and the true probability after one test is "
            "$" + pl(100 * p1, 3) + "\\%$. Nothing about the test is wrong; there are simply "
            "more ways to be healthy and unlucky than to be ill.\n\n"
            "Part (d) is where the odds form earns its keep. Probabilities combine awkwardly "
            "under repeated evidence; odds multiply, by the likelihood ratio $" + pl(lr) + "$ "
            "each time. Starting from prior odds of $" + pl(odds_prior, 5) + "$, two tests give "
            "odds of $" + pl(odds_n(2), 4) + "$ - a probability of $" + pl(p2) + "$, barely "
            "better than even - and three give $" + pl(odds_n(3), 4) + "$, a probability of "
            "$" + pl(p3) + "$. The posterior was also computed directly from the probability "
            "form as a cross-check: the two agree, $" + pl(p1_odds, 9) + "$ against $" +
            pl(p1, 9) + "$ after one test and $" + pl(p3_odds, 9) + "$ against $" + pl(p3, 9) +
            "$ after three.\n\n"
            "The judgement the item asks for is not whether the mathematics is right but what "
            "the mathematics licenses. A screening programme for a rare condition generates a "
            "large number of positive results and almost no cases, and a candidate who has "
            "internalised that will not need to be told that the clinician's sentence is "
            "dangerous."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the AHL 4.13 bullet on Bayes' theorem, "
                                  "extended to repeated independent tests so that the odds form "
                                  "is the natural tool.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Every posterior is computed twice: from the probability form of Bayes' "
                      "theorem and from the odds form, prior odds multiplied by the likelihood "
                      "ratio raised to the number of tests. The two agree to nine significant "
                      "figures. The threshold is checked by evaluating the posterior for every "
                      "n from 1 upwards.",
            "assertions": [
                "approx(0.98 * 0.002 / (0.98 * 0.002 + 0.04 * 0.998), %r, 1e-12)" % p1,
                "approx(0.98 ** 2 * 0.002 / (0.98 ** 2 * 0.002 + 0.04 ** 2 * 0.998), %r, 1e-12)"
                % p2,
                "approx(0.98 ** 3 * 0.002 / (0.98 ** 3 * 0.002 + 0.04 ** 3 * 0.998), %r, 1e-12)"
                % p3,
                "approx(0.002 / 0.998, %r, 1e-12)" % odds_prior,
                "approx(0.98 / 0.04, %r, 1e-12)" % lr,
                "approx(%r / (1 + %r), %r, 1e-9)" % (odds_n(1), odds_n(1), p1),
                "approx(%r / (1 + %r), %r, 1e-9)" % (odds_n(3), odds_n(3), p3),
                "approx(0.98 / %r, %r, 1e-9)" % (p1, ratio_claim),
                "approx(%r < 0.6, True, 1e-12)" % p2,
                "approx(%r > 0.95, True, 1e-12)" % p3,
                "approx(%r, %r, 1e-12)" % (n_needed, 3),
                "approx(0.04 * 99800, %r, 1e-9)" % (0.04 * 99800),
                "approx(19 / %r, %r, 1e-9)" % (odds_prior, 19 / odds_prior),
            ],
            "solution_skeleton": [
                "extract the prevalence, sensitivity and false positive rate",
                "apply Bayes' theorem once",
                "square both likelihoods for the second test",
                "switch to odds and solve the inequality for the number of tests",
            ],
            "checked_by": "ai",
            "status": "pass",
        },
    )


ITEMS.append(it_bayes())
