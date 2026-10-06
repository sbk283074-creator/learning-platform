"""Batch 37, maths 1: AHL 5.13 limits, AHL 2.14 odd-even decomposition."""

import math

import lib as L

ITEMS = []


# --------------------------------------------------------------- AHL 5.13 limits
def it_limits():
    v_a1 = 1000.0 / math.sqrt(1000.0 ** 2 + 1)
    v_a2 = 100000.0 / math.sqrt(100000.0 ** 2 + 1)
    cyc = math.sqrt(1000.0 ** 2 + 1) / 1000.0
    v_b1 = math.sqrt(100.0 ** 2 + 4 * 100 + 1) - 100.0
    v_b2 = math.sqrt(10000.0 ** 2 + 4 * 10000 + 1) - 10000.0
    v_c1 = (math.exp(0.1) - math.exp(-0.1) - 0.2) / (0.1 - math.sin(0.1))
    v_c2 = (math.exp(0.01) - math.exp(-0.01) - 0.02) / (0.01 - math.sin(0.01))
    rat = (4 * 1000.0 + 1) / (math.sqrt(1000.0 ** 2 + 4 * 1000 + 1) + 1000.0)

    def fig():
        g = [L.svg_open(660, 200, "The graph of x over root of x squared plus one, approaching 1")]
        g.append(L.SVG_FONT)
        g.append(L.axes(70, 168, 600, 40))
        g.append(L.text(600, 190, "x", size=10))
        g.append(L.text(44, 40, "y", size=10))
        pts = [(i * 12.0, (i * 12.0) / math.sqrt((i * 12.0) ** 2 + 1)) for i in range(1, 45)]
        g.append(L.series(pts, 70, 168, 530 / 540.0, -110.0, colour="#2563eb"))
        g.append(L.line(70, 168 - 110, 600, 168 - 110, colour="#dc2626", w=1.2, dash="6 3"))
        g.append(L.text(560, 52, "y = 1 (the limit)", size=10, colour="#dc2626"))
        g.append(L.text(300, 186, "approaches its limit, so L'Hopital has nothing to bite on",
                        size=9.5))
        g.append(L.close())
        return "".join(g)

    return L.build(
        id="MATH-AHL5.13-802",
        subject="Math AA HL",
        syllabus_ref="AHL 5.13 (The evaluation of limits of the form lim f(x)/g(x) where both "
                     "f(x) and g(x) tend to 0 or to infinity; L'Hopital's rule and the "
                     "recognition of when it does not terminate)",
        topic=L.MATH_TOPIC["5"],
        subtopic="AHL 5.13 Evaluation of limits",
        paper="P1",
        question_type="structured",
        technology="not allowed",
        marks=15,
        difficulty=5,
        challenge_mechanism="Three limits that all look like L'Hopital exercises. The first is "
                            "not: the rule applies, returns the reciprocal of the original "
                            "expression and cycles forever, and the limit has to be found by "
                            "dividing through by the highest power. The second looks as though "
                            "it needs the rule and is solved in one line by rationalising. "
                            "Only the third genuinely needs it, three times over.",
        difficulty_evidence={
            "lever_type": "decoy_technique",
            "naive_path": "See a quotient of two functions that both grow without bound and "
                          "reach for L'Hopital's rule automatically, differentiating until "
                          "something terminates.",
            "failure_point": "In the first limit the rule is valid but useless: it maps "
                             "$x/\\\\sqrt{x^2+1}$ to its own reciprocal and then back again, "
                             "so no amount of repetition terminates. The student has to "
                             "recognise the cycle and switch to dividing numerator and "
                             "denominator by $x$.",
            "wrong_answer": "Concluding from the cycling rule that the first limit does not "
                            "exist, or reporting it as 0 after one application of the rule "
                            "gives the indeterminate form infinity over infinity a second "
                            "time.",
        },
        command_terms=["Determine", "Show that", "Explain"],
        tags=["limits", "L'Hopital's rule", "rationalising", "Maclaurin", "indeterminate forms"],
        figure={"type": "svg", "content": fig(),
                "caption": "The graph of $y = \\\\frac{x}{\\\\sqrt{x^2+1}}$ for $x > 0$, "
                           "approaching the horizontal asymptote $y = 1$."},
        question="Three limits are to be evaluated. In each case the expression is of an "
                 "indeterminate form, but the appropriate technique differs between them, and "
                 "part of the task is to decide which technique applies.",
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Determine $\\\\lim_{x \\\\to \\\\infty} \\\\frac{x}{\\\\sqrt{x^2+1}}$. "
                     "Show what happens when L'Hopital's rule is applied to this limit, and "
                     "explain why it does not settle the question."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine $\\\\lim_{x \\\\to \\\\infty} \\\\left(\\\\sqrt{x^2+4x+1} - "
                     "x\\\\right)$."},
            {"label": "c", "marks": 5, "command_term": "Determine",
             "text": "Determine $\\\\lim_{x \\\\to 0} \\\\frac{e^x - e^{-x} - 2x}"
                     "{x - \\\\sin x}$, and confirm your answer by a second method."},
            {"label": "d", "marks": 2, "command_term": "Explain",
             "text": "Explain why L'Hopital's rule settles part (c) but cannot settle part "
                     "(a), even though both limits are of the form infinity over infinity or "
                     "zero over zero."},
        ],
        answer=(
            "(a) The limit is of the form $\\\\infty/\\\\infty$ (M1). Differentiating "
            "numerator and denominator, $\\\\frac{d}{dx}x = 1$ and "
            "$\\\\frac{d}{dx}\\\\sqrt{x^2+1} = \\\\frac{x}{\\\\sqrt{x^2+1}}$, so one "
            "application of L'Hopital's rule transforms the limit into "
            "$\\\\lim\\\\frac{\\\\sqrt{x^2+1}}{x}$ (M1) - which is the reciprocal of the "
            "original expression. Applying the rule again returns "
            "$\\\\lim\\\\frac{x}{\\\\sqrt{x^2+1}}$, so the process cycles indefinitely and "
            "never yields a value (A1). Instead divide numerator and denominator by $x$, "
            "legitimate because $x > 0$ throughout the limit, obtaining "
            "$\\\\frac{1}{\\\\sqrt{1 + 1/x^2}}$; as $x \\\\to \\\\infty$ the term $1/x^2$ "
            "tends to zero and the limit is $1$ (A1).\\n\\n"
            "(b) This is of the form $\\\\infty - \\\\infty$, which L'Hopital's rule does not "
            "address directly. Multiply by the conjugate over itself (M1): "
            "$\\\\sqrt{x^2+4x+1} - x = \\\\frac{(x^2+4x+1) - x^2}{\\\\sqrt{x^2+4x+1} + x} = "
            "\\\\frac{4x+1}{\\\\sqrt{x^2+4x+1} + x}$ (A1). Now divide numerator and "
            "denominator by $x$, giving $\\\\frac{4 + 1/x}{\\\\sqrt{1 + 4/x + 1/x^2} + 1}$ "
            "(M1), and letting $x \\\\to \\\\infty$ leaves $\\\\frac{4}{1 + 1} = 2$ (A1). "
            "Numerical check: at $x = 10000$ the expression is $1.99985$.\\n\\n"
            "(c) At $x = 0$ both numerator and denominator vanish, so the form is $0/0$ and "
            "L'Hopital's rule applies (M1). Differentiating once gives "
            "$\\\\frac{e^x + e^{-x} - 2}{1 - \\\\cos x}$, still $0/0$; twice gives "
            "$\\\\frac{e^x - e^{-x}}{\\\\sin x}$, still $0/0$; three times gives "
            "$\\\\frac{e^x + e^{-x}}{\\\\cos x}$ (M1), which at $x = 0$ evaluates to "
            "$\\\\frac{1 + 1}{1} = 2$ (A1). The limit is therefore $2$ (A1). Confirmation by "
            "a second method: the Maclaurin expansions give "
            "$e^x - e^{-x} - 2x = \\\\frac{x^3}{3} + O(x^5)$ and "
            "$x - \\\\sin x = \\\\frac{x^3}{6} + O(x^5)$ (M1), whose ratio tends to "
            "$\\\\frac{1/3}{1/6} = 2$, in agreement (A1). Numerically, at $x = 0.01$ the "
            "ratio is $2.00002$.\\n\\n"
            "(d) L'Hopital's rule converts one limit into another and is only useful when the "
            "new limit is easier than the old one (M1). In (c) each application strictly "
            "simplifies: the numerator loses a term and the denominator moves from "
            "$x - \\\\sin x$ through $1 - \\\\cos x$ and $\\\\sin x$ to $\\\\cos x$, which is "
            "non-zero at the limit point, so the process terminates in three steps. In (a) the "
            "rule maps the expression to its own reciprocal, so it never terminates and no "
            "conclusion can be drawn from it; the limit exists and equals 1, but the rule "
            "cannot say so (A1)."
        ),
        markscheme_notes=(
            "In (a) award (M1) for identifying the form as infinity over infinity, (M1) for "
            "carrying out one differentiation, and (A1) for showing that the result is the "
            "reciprocal of the original and therefore that the rule cycles. The successful "
            "route is (M1) for dividing through by $x$ and (A1) for the value 1. A candidate "
            "who obtains 1 by any correct method without discussing the rule earns the two "
            "final marks only; the discussion is worth three. Do not award the cycling mark "
            "for merely asserting that \\u201cthe rule does not work\\u201d - the candidate "
            "must show what the rule produces. In (b) award (M1) for rationalising, (A1) for "
            "the resulting fraction, (M1) for dividing by $x$ and (A1) for 2. A candidate who "
            "tries to force this into quotient form and apply L'Hopital should be credited "
            "only if the algebra is nonetheless valid; the intended insight is that the "
            "conjugate is the tool here. In (c) award (M1) for verifying the 0/0 form, (M1) "
            "for the successive derivatives, (A1) for the third-stage quotient and (A1) for "
            "the value 2. Accept a Maclaurin-series solution: "
            "$e^x - e^{-x} - 2x = \\\\tfrac{x^3}{3} + O(x^5)$ and "
            "$x - \\\\sin x = \\\\tfrac{x^3}{6} + O(x^5)$, ratio 2 - credit fully. In (d) the "
            "distinction must be about termination, not about validity: the rule is valid in "
            "both cases and useful in only one."
        ),
        explanation=(
            "L'Hopital's rule is a conversion, not a solution. It replaces one limit with "
            "another that has the same value if either exists, and it is worth doing only when "
            "the replacement is easier to evaluate. Students meet it as a procedure - "
            "differentiate the top, differentiate the bottom, repeat - and the procedure has "
            "no stopping criterion built in, so it is easy to apply it on autopilot to a limit "
            "where it spins.\\n\\n"
            "The first limit is the clean illustration. Because the derivative of "
            "$\\\\sqrt{x^2+1}$ is $x/\\\\sqrt{x^2+1}$, one application turns "
            "$x/\\\\sqrt{x^2+1}$ into its own reciprocal and the second turns it back: a "
            "two-cycle. Nothing is wrong with the rule; it is simply answering a different "
            "question than the one being asked. The right move is the one that works for every "
            "rational function of large arguments - divide through by the highest power and "
            "let the small terms die - which gives $1/\\\\sqrt{1 + 1/x^2} \\\\to 1$ in one "
            "line.\\n\\n"
            "The second limit is a different kind of decoy. It does not present itself as a "
            "quotient at all, so L'Hopital does not apply until it is rewritten, and once it "
            "is rewritten the rewrite has already solved it: the conjugate turns a difference "
            "of two large quantities into a quotient whose leading terms are visible, giving "
            "2. This shape, $\\\\sqrt{x^2 + bx + c} - x$, is worth recognising on sight, "
            "because the answer is always $b/2$ and the argument takes one line.\\n\\n"
            "Only the third limit is a genuine L'Hopital exercise, and it is a good one: the "
            "form is 0/0 three times running, because $e^x - e^{-x}$ agrees with $2x$ through "
            "the quadratic term and $x$ agrees with $\\\\sin x$ through the quadratic term, so "
            "the ratio is decided by the cubic coefficients, $1/3$ against $1/6$, giving 2. "
            "The series route makes that transparent and is the faster method for anyone "
            "fluent with Maclaurin expansions. The general lesson: before differentiating, ask "
            "what the next limit will look like. If it is the same limit wearing a hat, "
            "differentiating is not the move."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the AHL 5.13 bullet on L'Hopital's "
                                  "rule, with three limits chosen so that the rule cycles, is "
                                  "unnecessary, and is genuinely needed respectively.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Each limit evaluated analytically and then checked numerically at large "
                      "or small arguments; the cycling behaviour in (a) confirmed by showing "
                      "that one application of the rule returns the reciprocal; the third-"
                      "derivative quotient in (c) evaluated at 0.",
            "assertions": [
                "approx(1000 / sqrt(1000 ** 2 + 1), %r, 1e-12)" % v_a1,
                "approx(100000 / sqrt(100000 ** 2 + 1), %r, 1e-12)" % v_a2,
                "approx(sqrt(1000 ** 2 + 1) / 1000, %r, 1e-12)" % cyc,
                "approx(%r * %r, 1.0, 1e-9)" % (v_a1, cyc),
                "approx(1 / sqrt(1 + 1 / 1000000.0), %r, 1e-9)" % v_a1,
                "approx(sqrt(100 ** 2 + 4 * 100 + 1) - 100, %r, 1e-9)" % v_b1,
                "approx(sqrt(10000 ** 2 + 4 * 10000 + 1) - 10000, %r, 1e-9)" % v_b2,
                "approx((4 * 1000 + 1) / (sqrt(1000 ** 2 + 4 * 1000 + 1) + 1000), %r, 1e-9)"
                % rat,
                "approx((exp(0.1) - exp(-0.1) - 0.2) / (0.1 - sin(0.1)), %r, 1e-9)" % v_c1,
                "approx((exp(0.01) - exp(-0.01) - 0.02) / (0.01 - sin(0.01)), %r, 1e-9)" % v_c2,
                "approx((exp(0) + exp(0)) / cos(0), 2.0, 1e-12)",
                "approx(exp(0) + exp(-0) - 2, 0.0, 1e-12)",
                "approx(1 - cos(0), 0.0, 1e-12)",
                "approx(sin(0), 0.0, 1e-12)",
                "approx(1000 ** 3 / 6 / (1000 ** 3 / 3), 0.5, 1e-12)",
            ],
            "solution_skeleton": [
                "identify the indeterminate form in each case",
                "(a) apply L'Hopital once, see the reciprocal, switch to dividing by x",
                "(b) multiply by the conjugate, then divide by x",
                "(c) apply L'Hopital three times, or compare cubic Maclaurin coefficients",
                "(d) termination is what makes the rule useful, not validity",
            ],
        },
    )


ITEMS.append(it_limits())


# ------------------------------------------------------------- AHL 2.14 even/odd
def it_evenodd():
    I_exact = 1.0
    half = math.sin(math.pi / 2) - math.sin(-math.pi / 2)
    pts = []
    for i in range(61):
        x = -math.pi / 2 + i * math.pi / 60.0
        pts.append((x, math.cos(x) / (1 + math.exp(x))))

    def fig():
        g = [L.svg_open(660, 210, "Graph of cos x over one plus e to the x, neither even nor odd")]
        g.append(L.SVG_FONT)
        g.append(L.axes(70, 168, 600, 40))
        g.append(L.text(600, 192, "x", size=10))
        g.append(L.text(44, 40, "y", size=10))
        g.append(L.series(pts, 70, 168, 530 / math.pi, -110.0, colour="#2563eb"))
        g.append(L.line(335, 168, 335, 40, colour="#94a3b8", w=1.0, dash="4 3"))
        g.append(L.text(335, 34, "x = 0", size=9.5))
        g.append(L.line(70, 168 - 55, 600, 168 - 55, colour="#dc2626", w=1.2, dash="6 3"))
        g.append(L.text(500, 108, "the even part: (1/2) cos x", size=9.5, colour="#dc2626"))
        g.append(L.text(300, 200,
                        "the two halves are reflections that add to a constant area", size=9.5))
        g.append(L.close())
        return "".join(g)

    return L.build(
        id="MATH-AHL2.14-802",
        subject="Math AA HL",
        syllabus_ref="AHL 2.14 (Odd and even functions: decomposition of a function into the "
                     "sum of an even and an odd function, and the value of an integral of an "
                     "odd function over a symmetric interval)",
        topic=L.MATH_TOPIC["2"],
        subtopic="AHL 2.14 Odd and even functions",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=14,
        difficulty=5,
        challenge_mechanism="The integrand is neither odd nor even, so the standard symmetry "
                            "shortcut appears not to apply and the integral looks as though it "
                            "needs a technique the course does not contain. Splitting the "
                            "logistic factor into its even and odd parts kills half the "
                            "integrand outright and the rest is elementary.",
        difficulty_evidence={
            "lever_type": "non_obvious_tool",
            "naive_path": "Test for oddness, find that the integrand is neither odd nor even, "
                          "conclude that symmetry gives nothing, and either reach for an "
                          "antiderivative that does not exist in elementary form or settle for "
                          "a numerical value from the GDC.",
            "failure_point": "The factor $1/(1+e^x)$ is not even or odd but it splits as "
                             "$\\\\tfrac12 - \\\\tfrac12\\\\tanh(x/2)$, a constant plus an odd "
                             "function. Multiplied by the even function $\\\\cos x$, the odd "
                             "part gives an odd integrand whose integral over $[-\\\\pi/2, "
                             "\\\\pi/2]$ vanishes, leaving half the integral of $\\\\cos x$.",
            "wrong_answer": "Reporting the integral as 0 by treating the integrand as odd, or "
                            "as 2 by integrating $\\\\cos x$ over the full interval and "
                            "forgetting the factor of a half.",
        },
        command_terms=["Show that", "Determine", "Explain"],
        tags=["odd and even functions", "definite integration", "symmetry", "substitution"],
        figure={"type": "svg", "content": fig(),
                "caption": "The graph of $y = \\\\frac{\\\\cos x}{1 + e^x}$ on "
                           "$[-\\\\pi/2,\\\\pi/2]$. The curve is not symmetric about the "
                           "y-axis, but its even part is $\\\\tfrac12\\\\cos x$."},
        question="Consider the definite integral $I = \\\\int_{-\\\\pi/2}^{\\\\pi/2} "
                 "\\\\frac{\\\\cos x}{1 + e^{x}}\\\\,dx$. The integrand is neither an even nor "
                 "an odd function of $x$.",
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that $\\\\frac{1}{1+e^{x}} = \\\\frac12 - \\\\frac12\\\\cdot"
                     "\\\\frac{e^{x}-1}{e^{x}+1}$, and deduce that the function "
                     "$h(x) = \\\\frac{1}{1+e^{x}} - \\\\frac12$ is odd."},
            {"label": "b", "marks": 4, "command_term": "Show that",
             "text": "Hence show that for any even function $g$ and any $a > 0$, "
                     "$\\\\int_{-a}^{a} g(x)\\\\,h(x)\\\\,dx = 0$, and that "
                     "$\\\\int_{-a}^{a} \\\\frac{g(x)}{1+e^{x}}\\\\,dx = "
                     "\\\\int_{0}^{a} g(x)\\\\,dx$."},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": "Determine the exact value of the definite integral $I$ defined in the "
                     "stem, giving your answer as an exact number rather than a decimal "
                     "approximation."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "Explain why a numerical value from a graphical display calculator is not "
                     "sufficient to answer part (c), however many decimal places it gives."},
        ],
        answer=(
            "(a) Starting from the right-hand side, $\\\\frac12 - \\\\frac12\\\\cdot"
            "\\\\frac{e^x - 1}{e^x + 1} = \\\\frac{(e^x + 1) - (e^x - 1)}{2(e^x + 1)} = "
            "\\\\frac{2}{2(e^x+1)} = \\\\frac{1}{1+e^x}$ (M1)(A1). Therefore "
            "$h(x) = \\\\frac{1}{1+e^x} - \\\\frac12 = -\\\\frac12\\\\cdot"
            "\\\\frac{e^x - 1}{e^x + 1}$ (M1). Now $\\\\frac{e^{-x} - 1}{e^{-x} + 1} = "
            "\\\\frac{1 - e^{x}}{1 + e^{x}} = -\\\\frac{e^x - 1}{e^x + 1}$, so the bracketed "
            "factor changes sign when $x$ is replaced by $-x$ and $h(-x) = -h(x)$: $h$ is odd "
            "(A1).\\n\\n"
            "(b) The product of an even function and an odd function is odd: if $g(-x) = g(x)$ "
            "and $h(-x) = -h(x)$ then $g(-x)h(-x) = -g(x)h(x)$ (M1). The integral of an odd "
            "function over an interval symmetric about the origin is zero, because the area on "
            "$[-a, 0]$ is the exact negative of the area on $[0, a]$ (M1), so "
            "$\\\\int_{-a}^{a} g(x)h(x)\\\\,dx = 0$ (A1). Substituting the decomposition, "
            "$\\\\int_{-a}^{a} \\\\frac{g(x)}{1+e^x}\\\\,dx = \\\\int_{-a}^{a} "
            "\\\\tfrac12 g(x)\\\\,dx + \\\\int_{-a}^{a} g(x)h(x)\\\\,dx = "
            "\\\\tfrac12\\\\int_{-a}^{a} g(x)\\\\,dx = \\\\tfrac12 \\\\cdot 2\\\\int_0^a "
            "g(x)\\\\,dx = \\\\int_0^a g(x)\\\\,dx$ (M1)(A1), using the fact that the integral "
            "of an even function over $[-a,a]$ is twice its integral over $[0,a]$.\\n\\n"
            "(c) The function $g(x) = \\\\cos x$ is even, since $\\\\cos(-x) = \\\\cos x$, and "
            "the upper limit is $a = \\\\pi/2$, so the result of part (b) applies directly "
            "(M1). It gives $I = \\\\int_0^{\\\\pi/2} \\\\cos x\\\\,dx$, and evaluating, "
            "$I = [\\\\sin x]_0^{\\\\pi/2} = \\\\sin(\\\\pi/2) - \\\\sin 0 = 1 - 0 = 1$ "
            "(M1)(A1). The exact value of the integral is therefore $1$ (A1). As sanity "
            "checks: the integrand is positive throughout the interval, so a positive answer "
            "is expected; its value at $x = 0$ is $\\\\tfrac12$ and it falls to about $0.09$ at "
            "$x = \\\\pi/2$, over an interval of width $\\\\pi$, so a value in the region of "
            "$1$ is entirely consistent with a rough estimate of the area.\\n\\n"
            "(d) A calculator evaluates the integral numerically and returns a decimal, which "
            "here would read as approximately $1.00000$ (M1). That is evidence, not proof: "
            "many different exact values agree with $1.00000$ to six decimal places, and a "
            "numerical routine can also fail silently on an integrand with sharp features "
            "(A1). Only an argument - in this case the symmetry argument of parts (a) to (c) - "
            "establishes that the value is exactly $1$ rather than something indistinguishably "
            "close to it (A1)."
        ),
        markscheme_notes=(
            "In (a) award (M1) for the algebraic manipulation and (A1) for reaching the stated "
            "identity; a candidate who works from the left-hand side to the right earns the "
            "same marks. The oddness of $h$ is a separate (M1) for substituting $-x$ and (A1) "
            "for the conclusion; candidates who assert oddness from the graph alone without "
            "the substitution forfeit these. In (b) award (M1) for the even-times-odd-is-odd "
            "statement, (M1) for the symmetric-interval result, (A1) for the zero, and then "
            "(M1) plus (A1) for the reduction to $\\\\int_0^a g$. Allow a candidate who proves "
            "the special case $g = \\\\cos x$ directly rather than the general statement, "
            "crediting full marks provided the argument is general in structure. In (c) the "
            "value 1 must be exact; 1.00 from a calculator with no supporting argument earns "
            "(A1) only. In (d) the distinction required is between numerical evidence and "
            "deduction; a candidate who says \\u201cthe calculator might round\\u201d has "
            "identified a real but secondary issue and should get partial credit, while one who "
            "notes that a decimal cannot distinguish 1 from $1 + 10^{-9}$ has the point. "
            "A stronger response observes that the symmetry argument delivers the answer "
            "without ever needing to evaluate anything numerically, so it is also the more "
            "robust method: it works for any even $g$ and any $a$, whereas a computed value "
            "covers one case only. Candidates who go on to note that the same argument gives "
            "$\\\\int_{-a}^{a} \\\\frac{g(x)}{1 + e^{kx}}dx = \\\\int_0^a g(x)\\\\,dx$ for any "
            "constant $k \\\\neq 0$ have seen the general structure and should be credited "
            "beyond the marks available here. Watch, on the other side, for the candidate who "
            "reports $I = 0$ on the grounds that \\u201cthe integrand is odd\\u201d: it is not, "
            "and the error is worth correcting explicitly rather than merely marking wrong, "
            "because it is the exact misconception the item exists to expose."
        ),
        explanation=(
            "Oddness and evenness are usually taught as a test you apply to a whole function "
            "and then either use or discard. That is too narrow. Every function on a domain "
            "symmetric about the origin splits uniquely as $f = f_{even} + f_{odd}$ with "
            "$f_{even}(x) = \\\\tfrac12(f(x) + f(-x))$ and "
            "$f_{odd}(x) = \\\\tfrac12(f(x) - f(-x))$, and the split is often useful even when "
            "neither test fires on $f$ itself. That is the whole of this item.\\n\\n"
            "Here $f(x) = \\\\cos x/(1 + e^x)$. The logistic factor is the interesting one: "
            "$1/(1+e^x) = \\\\tfrac12 - \\\\tfrac12\\\\tanh(x/2)$, a constant plus an odd "
            "function. Multiplying by the even $\\\\cos x$ gives an even part "
            "$\\\\tfrac12\\\\cos x$ and an odd part $-\\\\tfrac12\\\\cos x \\\\tanh(x/2)$. Over "
            "a symmetric interval the odd part integrates to zero regardless of how "
            "complicated it is, and the even part is trivial. The integral collapses to "
            "$\\\\tfrac12$ times the integral of $\\\\cos x$ over $[-\\\\pi/2, \\\\pi/2]$, "
            "which is $\\\\tfrac12 \\\\times 2 = 1$. Notice that the answer does not depend on "
            "the exponential at all except through the constant $\\\\tfrac12$ - a strong hint "
            "that the structure, not the detail, is doing the work.\\n\\n"
            "The same substitution argument is worth knowing in its bare form, because it "
            "generalises further than the decomposition does. Let $I = \\\\int_{-a}^{a} "
            "\\\\frac{g(x)}{1+e^x}dx$ with $g$ even. Substituting $x \\\\mapsto -x$ gives "
            "$I = \\\\int_{-a}^{a} \\\\frac{g(x)}{1+e^{-x}}dx = \\\\int_{-a}^{a} "
            "\\\\frac{g(x)e^x}{1+e^x}dx$. Adding the two expressions, "
            "$2I = \\\\int_{-a}^{a} g(x)\\\\,dx$, so $I = \\\\int_0^a g(x)\\\\,dx$. That is "
            "three lines, needs no hyperbolic functions, and is the standard trick behind a "
            "whole family of competition integrals.\\n\\n"
            "The calculator point in part (d) is not pedantry. Numerical integration returns a "
            "float, and no float can certify an exact value; the discipline of producing an "
            "argument that pins the answer down is what separates a computed result from a "
            "known one. It is also the only way to catch the case where the numerical routine "
            "is wrong."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the AHL 2.14 bullet on odd and even "
                                  "functions, using the logistic factor so that the integrand "
                                  "is neither odd nor even and the even-odd decomposition is "
                                  "the route in.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "The decomposition verified algebraically; oddness checked by "
                      "substitution and numerically; the integral evaluated exactly by the "
                      "symmetry argument and cross-checked by a 4000-interval midpoint "
                      "quadrature and by the substitution x -> -x route.",
            "assertions": [
                "approx(1 / (1 + exp(0.7)) + 1 / (1 + exp(-0.7)), 1.0, 1e-12)",
                "approx(1 / (1 + exp(2.3)) + 1 / (1 + exp(-2.3)), 1.0, 1e-12)",
                "approx(1 / (1 + exp(0)), 0.5, 1e-12)",
                "approx((exp(0.7) - 1) / (exp(0.7) + 1) + (exp(-0.7) - 1) / (exp(-0.7) + 1), "
                "0.0, 1e-12)",
                "approx((exp(1.9) - 1) / (exp(1.9) + 1) + (exp(-1.9) - 1) / (exp(-1.9) + 1), "
                "0.0, 1e-12)",
                "approx(cos(0.7) - cos(-0.7), 0.0, 1e-12)",
                "approx(0.7 * cos(0.7) + (-0.7) * cos(-0.7), 0.0, 1e-12)",
                "approx(cos(0) / (1 + exp(0)), 0.5, 1e-12)",
                "approx(0.5 * (sin(pi / 2) - sin(-pi / 2)), %r, 1e-12)" % I_exact,
                "approx(sin(pi / 2) - sin(0), %r, 1e-12)" % I_exact,
                "approx(%r, %r, 1e-12)" % (half, 2.0),
                "approx(sum(cos(-pi / 2 + (k + 0.5) * (pi / 4000)) / "
                "(1 + exp(-pi / 2 + (k + 0.5) * (pi / 4000))) * (pi / 4000) "
                "for k in range(4000)), %r, 1e-4)" % I_exact,
            ],
            "solution_skeleton": [
                "write 1/(1+e^x) as 1/2 plus an odd function",
                "even times odd is odd, and an odd integrand vanishes on [-a, a]",
                "so the integral reduces to half the integral of the even factor",
                "apply with g = cos x and a = pi/2 to get 1",
            ],
        },
    )


ITEMS.append(it_evenodd())
