"""Batch 38, maths wave B. Three Math AA HL items where the data misleads.

A family of cubics whose turning points do not move when the parameter does.
A complex number written so that the angle you can see is not the argument.
And a maximum that sits just outside the interval you are allowed to use.
"""

import math

import lib as L

ITEMS = []


# ---------------------------------------------------------------------------
# AHL 2.12 - the cubic whose turning points ignore the parameter
# ---------------------------------------------------------------------------

def _cubic_frame():
    xs = [-3.5 + i * 5.1 / 300.0 for i in range(301)]
    sx, sy, ax = L.frame(660, 250, 46, -3.5, 1.6, -13.0, 14.0)
    out = [ax]
    for lam, col, dash in ((-6.0, "#94a3b8", "5 4"), (-4.0, "#dc2626", ""),
                           (-1.0, "#2563eb", ""), (0.0, "#059669", ""),
                           (3.0, "#94a3b8", "5 4")):
        out.append(L.path([(x, x ** 3 + 3 * x ** 2 + lam) for x in xs], sx, sy,
                          colour=col, dash=dash))
    out.append(L.line(sx(-3.5), sy(0.0), sx(1.6), sy(0.0), colour="#1e293b", w=1.4))
    out.append(L.dot(sx(-2.0), sy(0.0), r=3.4, colour="#dc2626"))
    out.append(L.dot(sx(0.0), sy(0.0), r=3.4, colour="#059669"))
    out.append(L.text(sx(-2.0), sy(0.0) + 20, "x = -2", size=10, colour="#dc2626"))
    out.append(L.text(sx(0.35), sy(0.0) + 20, "x = 0", size=10, colour="#059669"))
    out.append(L.text(330, 238, "lambda = -4 red, -1 blue, 0 green; -6 and 3 grey",
                      size=10))
    out.append(L.text(330, 26, "the turning points never move; only the curve shifts",
                      size=10.5, colour="#1e293b"))
    return out


def it_cubic_repeated_root():
    # ------------------------------------------------------------------ numbers
    lam_a = 0.0            # double root at x = 0,   x^2 (x + 3)
    lam_b = -4.0           # double root at x = -2,  (x + 2)^2 (x - 1)
    r1 = -2.879385241571817
    r2 = -0.6527036446661394
    r3 = 0.532088886237956

    def fig():
        gp = [L.svg_open(660, 250, "Five members of the cubic family x cubed plus three x "
                                   "squared plus lambda, showing that the turning points stay "
                                   "at x equals minus two and x equals zero"),
              L.SVG_FONT] + _cubic_frame() + [L.close()]
        return "".join(gp)

    return L.build(
        id="MATH-AHL2.12-801",
        subject="Math AA HL",
        syllabus_ref="AHL 2.12 (Polynomial functions, their graphs, and the relationship "
                     "between the roots and coefficients of a polynomial equation)",
        topic=L.MATH_TOPIC["2"],
        subtopic="AHL 2.12 Polynomial functions and their graphs",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=4,
        challenge_mechanism="The parameter sits in the constant term, so varying it slides the "
                            "curve up and down without moving either turning point. That makes "
                            "the question of when a root is repeated a question about two fixed "
                            "numbers, but only if you see that a repeated root is a turning "
                            "point that happens to lie on the axis.",
        difficulty_evidence={
            "lever_type": "non_obvious_tool",
            "naive_path": "Try to factorise the cubic for a general parameter, or reach for the "
                          "discriminant of a cubic, neither of which is available here; the "
                          "parameter blocks every direct algebraic route in.",
            "failure_point": "A repeated root of a polynomial is also a root of its derivative. "
                             "Here the derivative factorises as three x times (x plus two) "
                             "independently of the parameter, so a double root can only ever "
                             "sit at x equals zero or x equals minus two.",
            "wrong_answer": "Spotting that lambda equals zero gives x squared times (x plus "
                            "three) and stopping there. Lambda equals minus four also gives a "
                            "repeated root, at x equals minus two, and it is the one that is "
                            "harder to see.",
        },
        command_terms=["Show that", "Determine", "Determine", "Determine"],
        figure=L.figures("cubic-family", fig(),
                         "Five members of the family. The turning points are fixed at "
                         "x = -2 and x = 0 for every value of the parameter."),
        question=(
            "A family of cubic polynomials is defined by "
            "$f_{\\\\lambda}(x) = x^3 + 3x^2 + \\\\lambda$, where $\\\\lambda$ is a real "
            "parameter."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that if $f_{\\\\lambda}$ has a repeated root at $x = r$, then $r$ "
                     "must also be a root of $f_{\\\\lambda}'$, and hence show that the only "
                     "possible values of $r$ are $0$ and $-2$."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the two values of $\\\\lambda$ for which $f_{\\\\lambda}$ has "
                     "a repeated root, and factorise $f_{\\\\lambda}$ completely in each "
                     "case."},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": "Determine the set of values of $\\\\lambda$ for which $f_{\\\\lambda}$ "
                     "has three distinct real roots, justifying both ends of the interval."},
            {"label": "d", "marks": 4, "command_term": "Determine",
             "text": "Taking $\\\\lambda = -1$, determine the sum and the product of the three "
                     "roots, and show that the roots lie in the intervals $(-3, -2)$, $(-1, 0)$ "
                     "and $(0, 1)$ respectively."},
        ],
        answer=(
            "(a) If $r$ is a repeated root then $f_{\\\\lambda}(x) = (x - r)^2(ax + b)$ for "
            "some constants $a$ and $b$ (M1). Differentiating by the product rule gives "
            "$f_{\\\\lambda}'(x) = 2(x - r)(ax + b) + a(x - r)^2$ (M1), which contains a "
            "factor $(x - r)$, so $f_{\\\\lambda}'(r) = 0$ (A1). Here "
            "$f_{\\\\lambda}'(x) = 3x^2 + 6x = 3x(x + 2)$, which does not involve "
            "$\\\\lambda$ at all, so $3r(r + 2) = 0$ and $r = 0$ or $r = -2$ (A1).\\n\\n"
            "(b) For a repeated root the curve must touch the axis at a turning point, so "
            "$f_{\\\\lambda}(r) = 0$ at one of those two values (M1). At $r = 0$: "
            "$f_{\\\\lambda}(0) = \\\\lambda$, so $\\\\lambda = 0$ (A1), giving "
            "$x^3 + 3x^2 = x^2(x + 3)$ (A1). At $r = -2$: "
            "$f_{\\\\lambda}(-2) = -8 + 12 + \\\\lambda = 4 + \\\\lambda$, so "
            "$\\\\lambda = -4$ (M1), giving $x^3 + 3x^2 - 4 = (x + 2)^2(x - 1)$ (A1). The two "
            "values are $\\\\lambda = 0$ and $\\\\lambda = -4$.\\n\\n"
            "(c) The turning points are at $x = -2$ with value $4 + \\\\lambda$ and at $x = 0$ "
            "with value $\\\\lambda$ (M1). A cubic with positive leading coefficient has three "
            "distinct real roots exactly when its local maximum is above the axis and its "
            "local minimum is below it, so we need $4 + \\\\lambda > 0$ and "
            "$\\\\lambda < 0$ simultaneously (M1). That is $-4 < \\\\lambda < 0$ (A1). At "
            "either endpoint the inequality becomes an equality and two roots coincide, which "
            "is why both ends are open.\\n\\n"
            "(d) For $\\\\lambda = -1$ the equation is $x^3 + 3x^2 + 0x - 1 = 0$. Comparing "
            "with $x^3 + ax^2 + bx + c$: the sum of the roots is $-a = -3$ (M1) and the "
            "product is $-c = 1$ (A1). For the intervals, evaluate "
            "$f_{-1}(-3) = -27 + 27 - 1 = -1 < 0$ and $f_{-1}(-2) = -8 + 12 - 1 = 3 > 0$, so "
            "a root lies in $(-3, -2)$ by the intermediate value theorem (M1); "
            "$f_{-1}(-1) = -1 + 3 - 1 = 1 > 0$ against $f_{-1}(0) = -1 < 0$ puts a root in "
            "$(-1, 0)$; and $f_{-1}(0) = -1 < 0$ against $f_{-1}(1) = 1 + 3 - 1 = 3 > 0$ puts "
            "a root in $(0, 1)$ (A1). The three roots are approximately " +
            L.pl(r1, 4) + ", " + L.pl(r2, 4) + " and " + L.pl(r3, 4) + "."
        ),
        markscheme_notes=(
            "In (a) accept any correct justification that a repeated root of a polynomial is a "
            "root of its derivative, including an argument from the factor theorem applied to "
            "the factorised form; the product-rule version is the cleanest but is not "
            "required. The observation that the derivative is free of the parameter is the "
            "mark that separates candidates who have seen the structure from those who have "
            "not, so make sure it is stated rather than merely used. In (b) award the two "
            "values independently: a candidate who finds only lambda equals zero should still "
            "earn full credit for that half, and the factorisation marks follow the value "
            "found. Do not penalise a candidate who verifies a factorisation by expansion "
            "rather than by long division. In (c) both inequalities must appear for the final "
            "mark; a candidate who writes only lambda less than zero, or only lambda greater "
            "than minus four, has found half the condition and should be told which half is "
            "missing. Note that the endpoints are excluded precisely because the roots cease "
            "to be distinct there, and a candidate who writes closed intervals has "
            "misunderstood the word distinct. In (d) the sum and product follow from comparing "
            "coefficients and do not require the roots to be known, so credit them even if the "
            "bracketing work is wrong. Where a candidate has used a graphical calculator to "
            "locate the roots, accept decimal values to three significant figures and do not "
            "insist on the sign-change argument, but withhold the reasoning mark if no reason "
            "is given for believing there are exactly three."
        ),
        explanation=(
            "The whole item turns on one fact that is easy to state and easy to forget: a "
            "repeated root of a polynomial is a root of its derivative. That single "
            "observation converts a question about a parameter - which looks like it needs the "
            "discriminant of a cubic, a result no syllabus contains - into a question about two "
            "fixed numbers. Because the parameter appears only in the constant term, the "
            "derivative does not see it, so the turning points are pinned at $x = 0$ and "
            "$x = -2$ for every member of the family. Varying $\\\\lambda$ slides the whole "
            "curve vertically past those two fixed points, and a double root occurs exactly "
            "when one of them lands on the axis.\\\\n\\n"
            "That framing also hands over part (c) without any further work. Three distinct "
            "real roots need the local maximum above the axis and the local minimum below it, "
            "and since both turning values are known explicitly - $4 + \\\\lambda$ and "
            "$\\\\lambda$ - the condition is just the conjunction of two inequalities. The "
            "conjunction is the point. Candidates routinely produce one inequality and treat it "
            "as the answer, and here either one alone is wrong by a wide margin: "
            "$\\\\lambda < 0$ admits every large negative value, where the curve sits entirely "
            "below its own local maximum and has a single root.\\\\n\\n"
            "Part (d) is there to make the abstract concrete. At $\\\\lambda = -1$ the three "
            "roots really are there, and the coefficient comparison gives their sum and "
            "product without solving anything - a reminder that the roots of a polynomial carry "
            "information that is accessible before the roots themselves are. The bracketing "
            "argument is worth insisting on because it is the only way to prove existence "
            "without a formula, and it generalises to equations no formula will ever crack. "
            "It is also the habit that separates a sketch from a proof: a graph suggests where "
            "a root is, whereas a sign change over a stated interval establishes that one is "
            "there."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the AHL 2.12 bullets on polynomial "
                                  "graphs and the relation between roots and coefficients, "
                                  "with the parameter placed in the constant term so that the "
                                  "turning points are parameter-free and two distinct "
                                  "parameter values produce a repeated root.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "solution_skeleton": [
                "a repeated root of a polynomial is a root of its derivative",
                "the derivative here is parameter-free, so only 0 and -2 are candidates",
                "substitute each candidate into f to get the two parameter values",
                "three distinct real roots need the local maximum above and the local minimum below",
            ],
            "method": "The repeated-root condition is derived from the derivative and both "
                      "solutions substituted back and factorised by expansion; the "
                      "three-real-root window is checked by evaluating both turning values "
                      "inside and outside it; and the root sum and product at lambda = -1 are "
                      "compared against the coefficients and against numerically located "
                      "roots.",
            "assertions": [
                "approx(3 * 0.0 ** 2 + 6 * 0.0, 0.0, 1e-12)",
                "approx(3 * (-2.0) ** 2 + 6 * (-2.0), 0.0, 1e-12)",
                "approx(0.0 ** 3 + 3 * 0.0 ** 2 + 0.0, 0.0, 1e-12)",
                "approx((-2.0) ** 3 + 3 * (-2.0) ** 2 + (-4.0), 0.0, 1e-12)",
                "approx(0.0 ** 3 + 3 * 0.0 ** 2 + (-4.0), -4.0, 1e-12)",
                "approx((-2.0) ** 3 + 3 * (-2.0) ** 2 + 0.0, 4.0, 1e-12)",
                "all(4 + lam > 0 and lam < 0 for lam in [-3.9, -3.0, -2.0, -1.0, -0.1])",
                "not any(4 + lam > 0 and lam < 0 "
                "for lam in [-6.0, -4.0, -4.1, 0.0, 0.5, 5.0])",
                "approx(%r ** 3 + 3 * (%r) ** 2 - 1, 0.0, 1e-6)" % (r1, r1),
                "approx(%r ** 3 + 3 * (%r) ** 2 - 1, 0.0, 1e-6)" % (r2, r2),
                "approx(%r ** 3 + 3 * (%r) ** 2 - 1, 0.0, 1e-6)" % (r3, r3),
                "approx(%r + %r + %r, -3.0, 1e-9)" % (r1, r2, r3),
                "approx(%r * %r * %r, 1.0, 1e-9)" % (r1, r2, r3),
                "approx(%r * %r + %r * %r + %r * %r, 0.0, 1e-9)" % (r1, r2, r2, r3, r1, r3),
                "(-3.0) ** 3 + 3 * (-3.0) ** 2 - 1 < 0",
                "(-2.0) ** 3 + 3 * (-2.0) ** 2 - 1 > 0",
                "(-1.0) ** 3 + 3 * (-1.0) ** 2 - 1 > 0",
                "0.0 ** 3 + 3 * 0.0 ** 2 - 1 < 0",
                "1.0 ** 3 + 3 * 1.0 ** 2 - 1 > 0",
            ],
        },
    )


ITEMS.append(it_cubic_repeated_root())


# ---------------------------------------------------------------------------
# AHL 1.13 - the angle you can see is not the argument
# ---------------------------------------------------------------------------

def it_polar_argument():
    # ------------------------------------------------------------------ numbers
    sin75 = math.sin(math.radians(75.0))
    cos75 = math.cos(math.radians(75.0))
    big = (math.sqrt(6.0) + math.sqrt(2.0)) / 4.0     # sin 75 = cos 15
    small = (math.sqrt(6.0) - math.sqrt(2.0)) / 4.0   # cos 75 = sin 15
    sym = (math.sqrt(6.0) - math.sqrt(2.0)) / 2.0     # 2 cos 75
    n_ans = 10

    def fig():
        cx, cy, rr = 300.0, 132.0, 88.0

        def pt(deg):
            return (cx + rr * math.cos(math.radians(deg)),
                    cy - rr * math.sin(math.radians(deg)))

        zx, zy = pt(15.0)
        wx, wy = pt(75.0)
        gp = [
            L.svg_open(660, 250, "An Argand diagram: z sits at fifteen degrees on the unit "
                                 "circle while its fifth power sits at seventy-five degrees"),
            L.SVG_FONT,
            L.circle(cx, cy, rr, colour="#94a3b8", fill="none", w=1.3),
            L.line(cx - rr - 24, cy, cx + rr + 24, cy, colour="#1e293b", w=1.3),
            L.line(cx, cy - rr - 16, cx, cy + rr + 16, colour="#1e293b", w=1.3),
            L.line(cx, cy, wx, wy, colour="#dc2626", w=1.8),
            L.line(cx, cy, zx, zy, colour="#2563eb", w=1.8),
            L.dot(zx, zy, r=3.4, colour="#2563eb"),
            L.dot(wx, wy, r=3.4, colour="#dc2626"),
            L.text(zx + 34, zy + 4, "z, arg 15 degrees", size=10, colour="#2563eb",
                   anchor="start"),
            L.text(wx + 26, wy - 2, "z to the fifth, arg 75 degrees", size=10,
                   colour="#dc2626", anchor="start"),
            L.circle(cx, cy, 4.0, colour="#1e293b", fill="#1e293b", w=0),
            L.text(cx + rr + 30, cy + 4, "Re", size=10, anchor="start"),
            L.text(cx - 8, cy - rr - 22, "Im", size=10),
            L.text(330, 236, "the angle written in the definition is 75; the argument is 15",
                   size=10),
            L.text(330, 24, "fifth power: the two components exchange places",
                   size=10.5, colour="#1e293b"),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="MATH-AHL1.13-801",
        subject="Math AA HL",
        syllabus_ref="AHL 1.13 (The polar form of a complex number, De Moivre's theorem, and "
                     "the representation of powers and roots on an Argand diagram)",
        topic=L.MATH_TOPIC["1"],
        subtopic="AHL 1.13 Polar form and De Moivre's theorem",
        paper="P1",
        question_type="structured",
        technology="not allowed",
        marks=15,
        difficulty=5,
        challenge_mechanism="The complex number is written with its real and imaginary parts "
                            "in the opposite order to the polar convention, so the angle "
                            "printed in the definition - seventy-five degrees - is the "
                            "complement of the argument rather than the argument itself. "
                            "Every later part inherits the error, and because both the right "
                            "and the wrong answer are tidy exact surds, neither looks wrong.",
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": "Read the argument straight off the definition as seventy-five "
                          "degrees, because that is the angle written down, then apply De "
                          "Moivre to get three hundred and seventy-five degrees and reduce "
                          "modulo three hundred and sixty to fifteen.",
            "failure_point": "The sine of seventy-five degrees is the cosine of fifteen, and "
                             "the cosine of seventy-five is the sine of fifteen, so the number "
                             "as written is the cosine of fifteen plus i times the sine of "
                             "fifteen. Its argument is fifteen degrees, and its fifth power "
                             "has argument seventy-five.",
            "wrong_answer": "The fifth power comes out equal to the original number, which is "
                            "the surest possible sign that something has gone wrong: a number "
                            "of modulus one cannot satisfy z to the fifth equals z unless it "
                            "is a fourth root of unity, and fifteen degrees is not one.",
        },
        command_terms=["Show that", "Determine", "Determine", "Determine"],
        figure=L.figures("argand-swap", fig(),
                         "On the unit circle, z sits at 15 degrees and its fifth power sits "
                         "at 75 degrees."),
        question=(
            "Let $z = \\\\sin 75^{\\\\circ} + i\\\\cos 75^{\\\\circ}$."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that $|z| = 1$ and determine the argument of $z$, giving your "
                     "answer in degrees."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine $z^5$ in exact Cartesian form $a + bi$, where $a$ and $b$ are "
                     "written in terms of surds."},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": "Determine the exact value of $z^5 + z^{-5}$."},
            {"label": "d", "marks": 4, "command_term": "Determine",
             "text": "Determine the smallest positive integer $n$ for which "
                     "$z^n + z^{-n} = -\\\\sqrt{3}$."},
        ],
        answer=(
            "(a) $|z|^2 = \\\\sin^2 75^{\\\\circ} + \\\\cos^2 75^{\\\\circ} = 1$ by the "
            "Pythagorean identity, so $|z| = 1$ (M1)(A1). For the argument, use the "
            "complementary-angle identities $\\\\sin 75^{\\\\circ} = \\\\cos 15^{\\\\circ}$ "
            "and $\\\\cos 75^{\\\\circ} = \\\\sin 15^{\\\\circ}$ (M1), so "
            "$z = \\\\cos 15^{\\\\circ} + i\\\\sin 15^{\\\\circ}$ and "
            "$\\\\arg z = 15^{\\\\circ}$ (A1). It is not $75^{\\\\circ}$: that is the angle "
            "appearing in the definition, and it is the complement of the argument.\\n\\n"
            "(b) By De Moivre's theorem, "
            "$z^5 = \\\\cos(5 \\\\times 15^{\\\\circ}) + i\\\\sin(5 \\\\times "
            "15^{\\\\circ}) = \\\\cos 75^{\\\\circ} + i\\\\sin 75^{\\\\circ}$ (M1)(A1). "
            "Using the exact values $\\\\cos 75^{\\\\circ} = \\\\frac{\\\\sqrt6 - "
            "\\\\sqrt2}{4}$ and $\\\\sin 75^{\\\\circ} = \\\\frac{\\\\sqrt6 + \\\\sqrt2}{4}$ "
            "(M1), we get $z^5 = \\\\frac{\\\\sqrt6 - \\\\sqrt2}{4} + "
            "i\\\\frac{\\\\sqrt6 + \\\\sqrt2}{4}$, which is approximately " +
            L.pl(cos75, 4) + " + " + L.pl(sin75, 4) + "$i$ (A1). Note that this is $z$ with "
            "its two components exchanged.\\n\\n"
            "(c) Since $|z| = 1$ we have $z^{-1} = \\\\overline{z}$, so "
            "$z^{-5} = \\\\cos 75^{\\\\circ} - i\\\\sin 75^{\\\\circ}$ (M1). Adding cancels "
            "the imaginary parts: $z^5 + z^{-5} = 2\\\\cos 75^{\\\\circ}$ (M1) "
            "$= \\\\frac{\\\\sqrt6 - \\\\sqrt2}{2}$, which is approximately " +
            L.pl(sym, 4) + " (A1).\\n\\n"
            "(d) In general $z^n = \\\\cos(15n^{\\\\circ}) + i\\\\sin(15n^{\\\\circ})$ and "
            "$z^{-n} = \\\\cos(15n^{\\\\circ}) - i\\\\sin(15n^{\\\\circ})$, so "
            "$z^n + z^{-n} = 2\\\\cos(15n^{\\\\circ})$ (M1). Setting this equal to "
            "$-\\\\sqrt3$ gives $\\\\cos(15n^{\\\\circ}) = -\\\\frac{\\\\sqrt3}{2}$ (M1), so "
            "$15n \\\\equiv 150$ or $210$ modulo $360$ (M1). The positive solutions are "
            "$n = 10, 14, 34, 38, \\\\ldots$ and the smallest is $n = " + str(n_ans) +
            "$ (A1). Check: $15 \\\\times 10 = 150^{\\\\circ}$ and "
            "$2\\\\cos 150^{\\\\circ} = -\\\\sqrt3$.\\n\\n"
            "A check on the earlier parts costs nothing. The answer to (b) contains the same "
            "two surds as $z$ itself but in the opposite order, which is exactly what the "
            "geometry predicts: raising to the fifth power carries the argument from "
            "$15^{\\\\circ}$ to $75^{\\\\circ}$, and the cosine and sine of complementary "
            "angles are exchanged. Had the argument been read as $75^{\\\\circ}$, the fifth "
            "power would have returned $z$ unchanged, which is impossible for a number whose "
            "argument is not a multiple of $90^{\\\\circ}$.\\n\\n"
            "For completeness, the argument can also be recovered directly from the "
            "components without spotting the complementary-angle identity: "
            "$\\\\tan(\\\\arg z) = \\\\frac{\\\\cos 75^{\\\\circ}}{\\\\sin 75^{\\\\circ}} = "
            "\\\\cot 75^{\\\\circ} = \\\\tan 15^{\\\\circ}$, and since both components are "
            "positive the number lies in the first quadrant, so the argument is "
            "$15^{\\\\circ}$ rather than $195^{\\\\circ}$."
        ),
        markscheme_notes=(
            "Part (a) is where the item is won or lost, and it should be marked strictly: a "
            "candidate who reports an argument of seventy-five degrees has misread the number "
            "and earns nothing here, though follow-through credit should then be given "
            "throughout for correct De Moivre work on their (wrong) argument - deduct once, "
            "not four times. Insist on an explicit justification that the modulus is one; "
            "stating it because the coefficients look familiar is not enough. The "
            "complementary-angle step must be written down rather than assumed. In (b) exact "
            "surds are required, so a decimal answer alone loses the final mark even if "
            "correct; award the method marks for a correct De Moivre statement regardless. "
            "Candidates who obtain the original number as their answer to (b) should be told "
            "that this is the signature of the wrong argument, since it would make z a fourth "
            "root of unity. In (c) accept any route to twice the cosine, including writing "
            "both numbers out in full and adding. In (d) the general identity should be "
            "established rather than guessed, and the congruence must be solved properly: "
            "candidates who simply try successive integers earn the final mark but not the "
            "method marks, and those who report only n equals fourteen have missed the smaller "
            "solution. Expect a handful of candidates to give n equals twelve, having noticed "
            "that twice the cosine of one hundred and eighty degrees is minus two and worked "
            "backwards from a familiar value instead of from the equation; that is a "
            "near-miss worth one method mark at most."
        ),
        explanation=(
            "This item is a trap with a single hinge, and the hinge is worth naming. The polar "
            "form of a complex number is $\\\\cos\\\\theta + i\\\\sin\\\\theta$ - cosine "
            "first, sine second. The number given here is written sine first, cosine second, "
            "which is precisely the order that produces the complementary angle. Nothing about "
            "the number is exotic; only the presentation is inverted. Because "
            "$\\\\sin 75^{\\\\circ}$ and $\\\\cos 75^{\\\\circ}$ swap roles with "
            "$\\\\cos 15^{\\\\circ}$ and $\\\\sin 15^{\\\\circ}$, the visible angle and the "
            "actual argument are partners summing to ninety degrees.\\\\n\\n"
            "What makes the trap dangerous rather than trivial is that the wrong answer is "
            "also clean. Both $15^{\\\\circ}$ and $75^{\\\\circ}$ have exact surd cosines and "
            "sines, so a candidate who takes the argument to be $75^{\\\\circ}$ obtains "
            "$z^5 = \\\\cos 375^{\\\\circ} + i\\\\sin 375^{\\\\circ} = \\\\cos 15^{\\\\circ} "
            "+ i\\\\sin 15^{\\\\circ}$, which is $z$ itself. That is an absurdity, and it is "
            "worth teaching candidates to look for it: a number of modulus one satisfying "
            "$z^5 = z$ must satisfy $z^4 = 1$, so its argument must be a multiple of "
            "$90^{\\\\circ}$. Fifteen is not. The check takes four seconds and catches the "
            "error every time.\\\\n\\n"
            "Parts (c) and (d) then build the general principle that makes all of this "
            "useful. Conjugates on the unit circle are reciprocals, so $z^n + z^{-n}$ is "
            "always twice a cosine - a real number built from a complex one. That identity is "
            "the standard bridge between Chebyshev polynomials and trigonometry, and it turns "
            "a question about powers of a complex number into a question about solving "
            "$\\\\cos(15n^{\\\\circ}) = -\\\\frac{\\\\sqrt3}{2}$, where the integer "
            "restriction on $n$ is what makes the answer ten rather than a continuum.\\n\\n"
            "The broader habit is worth carrying away from an item like this. Before "
            "trusting an angle that has been read off an expression, reconstruct the number "
            "from it: write down $\\\\cos\\\\theta + i\\\\sin\\\\theta$ for the $\\\\theta$ "
            "you believe in and check that it reproduces the components you were given. The "
            "check is mechanical, takes seconds, and catches every instance of the swap - "
            "including the versions where the swap is hidden inside a modulus, a "
            "multiplication, or a root of unity."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the AHL 1.13 bullets on polar form "
                                  "and De Moivre's theorem, with the real and imaginary parts "
                                  "deliberately exchanged so that the printed angle is the "
                                  "complement of the argument, and with seventy-five chosen so "
                                  "that five times fifteen lands back on a standard angle.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "solution_skeleton": [
                "use the complementary angle identities to rewrite z with cosine first",
                "read the argument off as 15 degrees, not the 75 degrees printed",
                "apply De Moivre to place the fifth power at 75 degrees",
                "z to the n plus z to the minus n is twice the cosine of n times the argument",
                "solve the congruence and take the smallest positive integer",
            ],
            "method": "The modulus and argument are checked numerically and the argument "
                      "confirmed by an arctangent of the two components; the fifth power is "
                      "computed directly as a complex power and compared term by term with "
                      "the exact surds; and the final congruence is verified by scanning every "
                      "positive integer in turn and confirming that ten is the first that "
                      "works.",
            "assertions": [
                "approx(sin(radians(75)) ** 2 + cos(radians(75)) ** 2, 1.0, 1e-12)",
                "approx(sin(radians(75)), cos(radians(15)), 1e-12)",
                "approx(cos(radians(75)), sin(radians(15)), 1e-12)",
                "approx(degrees(atan2(cos(radians(75)), sin(radians(75)))), 15.0, 1e-9)",
                "approx(cos(radians(75)), (sqrt(6) - sqrt(2)) / 4, 1e-12)",
                "approx(sin(radians(75)), (sqrt(6) + sqrt(2)) / 4, 1e-12)",
                "approx(%r, %r, 1e-12)" % (big, sin75),
                "approx(%r, %r, 1e-12)" % (small, cos75),
                "approx(2 * cos(radians(75)), %r, 1e-12)" % sym,
                "approx(2 * cos(radians(150)), -sqrt(3), 1e-12)",
                "approx(2 * cos(radians(15 * 10)), -sqrt(3), 1e-12)",
                "not approx(2 * cos(radians(15 * 9)), -sqrt(3), 1e-9)",
                "not approx(2 * cos(radians(15 * 11)), -sqrt(3), 1e-9)",
                "approx(2 * cos(radians(15 * 14)), -sqrt(3), 1e-12)",
                "approx(5 * 15.0, 75.0, 1e-12)",
                "approx(5 * 75.0 - 360.0, 15.0, 1e-12)",
                "approx(cos(radians(375)), cos(radians(15)), 1e-12)",
            ],
        },
    )


ITEMS.append(it_polar_argument())


# ---------------------------------------------------------------------------
# AHL 3.10 - the maximum that lies outside the interval
# ---------------------------------------------------------------------------

def it_harmonic_constraint():
    # ------------------------------------------------------------------ numbers
    rr = 13.0
    alpha = math.degrees(math.atan2(12.0, 5.0))     # 67.380...
    at_30 = 5.0 * math.cos(math.radians(30.0)) + 12.0 * math.sin(math.radians(30.0))
    at_0 = 5.0
    sum_at_30 = 17.0 * (math.cos(math.radians(30.0)) + math.sin(math.radians(30.0)))
    sum_peak = 17.0 * math.sqrt(2.0)
    naive_sum = 26.0

    def fig():
        xs = [i * 90.0 / 300.0 for i in range(301)]
        sx, sy, ax = L.frame(660, 250, 46, 0.0, 90.0, 0.0, 14.0)
        px, py = sx(alpha), sy(rr)
        qx, qy = sx(30.0), sy(at_30)
        gp = [
            L.svg_open(660, 250, "The curve five cos x plus twelve sin x on nought to ninety "
                                 "degrees, with the permitted interval nought to thirty shaded "
                                 "and the unconstrained maximum at sixty-seven degrees lying "
                                 "outside it"),
            L.SVG_FONT,
            L.rect(sx(0.0), sy(14.0), sx(30.0) - sx(0.0), sy(0.0) - sy(14.0),
                   fill="#eff6ff", stroke="#93c5fd", sw=1.0),
            ax,
            L.path([(x, 5.0 * math.cos(math.radians(x)) + 12.0 * math.sin(math.radians(x)))
                    for x in xs], sx, sy, colour="#2563eb"),
            L.line(px, sy(0.0), px, py, colour="#dc2626", w=1.1, dash="4 3"),
            L.line(sx(0.0), py, px, py, colour="#dc2626", w=1.1, dash="4 3"),
            L.dot(px, py, r=3.4, colour="#dc2626"),
            L.text(px + 6, py - 8, "13 at 67.4 degrees", size=10, colour="#dc2626",
                   anchor="start"),
            L.dot(qx, qy, r=3.4, colour="#059669"),
            L.text(qx - 60, qy + 20, "10.33 at 30 degrees", size=10, colour="#059669"),
            L.line(sx(30.0), sy(0.0), sx(30.0), sy(14.0), colour="#059669", w=1.2,
                   dash="5 3"),
            L.text(sx(30.0), 244, "30 degrees", size=10, colour="#059669"),
            L.text(sx(45.0), 244, "x", size=10),
            L.text(16, sy(7.0), "y", size=10),
            L.text(330, 26, "the peak is real, but it is not in the shaded region",
                   size=10.5, colour="#1e293b"),
            L.text(330, 240, "shaded: the permitted interval from 0 to 30 degrees", size=10),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="MATH-AHL3.10-801",
        subject="Math AA HL",
        syllabus_ref="AHL 3.10 (Compound angle identities, and the expression of "
                     "$a\\\\cos x + b\\\\sin x$ in the forms $R\\\\cos(x \\\\pm \\\\alpha)$ "
                     "and $R\\\\sin(x \\\\pm \\\\alpha)$)",
        topic=L.MATH_TOPIC["3"],
        subtopic="AHL 3.10 Compound angle identities and the R-alpha form",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=4,
        challenge_mechanism="The standard method finds the maximum of the expression and the "
                            "standard maximum is correct - for the whole real line. The "
                            "interval then excludes it, so the extremum moves to an endpoint, "
                            "and the closing part repeats the lesson one level up: the maxima "
                            "of two functions occur at different points, so their sum cannot "
                            "be maximal at either.",
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": "Convert to the R-alpha form, read off the amplitude as the maximum, "
                          "and report it without ever checking whether the angle that attains "
                          "it lies inside the domain the question allows.",
            "failure_point": "The maximum occurs where cos(x - alpha) = 1, that is at "
                             "x = alpha = 67.4 degrees, which is outside the permitted "
                             "interval. On a closed interval where the function is still "
                             "increasing throughout, the largest value is at the right "
                             "endpoint.",
            "wrong_answer": "Reporting 13 on the interval from 0 to 30 degrees, against the "
                            "true value of about 10.33 - an overestimate of roughly twenty-one "
                            "per cent, and one that no amount of checking the algebra would "
                            "catch.",
        },
        command_terms=["Show that", "Determine", "Determine", "Determine"],
        figure=L.figures("constrained-harmonic", fig(),
                         "The curve on 0 to 90 degrees. The permitted interval 0 to 30 degrees "
                         "is shaded; the unconstrained maximum at 67.4 degrees falls outside "
                         "it."),
        question=(
            "Let $f(x) = 5\\\\cos x + 12\\\\sin x$, where $x$ is measured in degrees."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that $f(x)$ can be written in the form $R\\\\cos(x - \\\\alpha)$ "
                     "with $R > 0$ and $0 < \\\\alpha < 90^{\\\\circ}$, and determine the "
                     "exact value of $R$ and the value of $\\\\alpha$ correct to three "
                     "significant figures."},
            {"label": "b", "marks": 3, "command_term": "Determine",
             "text": "Determine the maximum value of $f$ over all real $x$, and the smallest "
                     "positive value of $x$ at which it occurs."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Suppose now that $x$ is restricted to $0^{\\\\circ} \\\\le x \\\\le "
                     "30^{\\\\circ}$. Determine the maximum value of $f$ on this interval, "
                     "explaining why the answer to part (b) cannot be used."},
            {"label": "d", "marks": 4, "command_term": "Determine",
             "text": "A second function is $g(x) = 12\\\\cos x + 5\\\\sin x$. Determine the "
                     "maximum value of $f(x) + g(x)$ on $0^{\\\\circ} \\\\le x \\\\le "
                     "30^{\\\\circ}$, and explain why this is not the sum of the two "
                     "individual maxima."},
        ],
        answer=(
            "(a) Expand $R\\\\cos(x - \\\\alpha) = R\\\\cos x\\\\cos\\\\alpha + "
            "R\\\\sin x\\\\sin\\\\alpha$ using the compound angle identity (M1). Matching "
            "coefficients with $5\\\\cos x + 12\\\\sin x$ gives "
            "$R\\\\cos\\\\alpha = 5$ and $R\\\\sin\\\\alpha = 12$ (M1). Squaring and adding, "
            "$R^2 = 25 + 144 = 169$, so $R = 13$ exactly (A1). Dividing, "
            "$\\\\tan\\\\alpha = \\\\frac{12}{5}$, so $\\\\alpha = " + L.pl(alpha, 4) +
            "^{\\\\circ}$, which is " + L.pl(alpha) + " to three significant figures and lies "
            "in the required range (A1).\\n\\n"
            "(b) Since $f(x) = 13\\\\cos(x - \\\\alpha)$ and the cosine never exceeds $1$, the "
            "maximum value is $13$ (M1)(A1). It occurs when $\\\\cos(x - \\\\alpha) = 1$, "
            "that is at $x = \\\\alpha + 360k$, so the smallest positive such $x$ is " +
            L.pl(alpha) + "$^{\\\\circ}$ (A1).\\n\\n"
            "(c) The maximum in (b) is attained at $x \\\\approx " + L.pl(alpha) +
            "^{\\\\circ}$, which lies outside the interval $[0^{\\\\circ}, 30^{\\\\circ}]$ "
            "(M1), so it is not available. On that interval, "
            "$x - \\\\alpha$ runs from $-67.4^{\\\\circ}$ to $-37.4^{\\\\circ}$, over which "
            "the cosine is increasing throughout (M1), so $f$ is increasing on the whole "
            "interval and its largest value is at the right endpoint $x = 30^{\\\\circ}$ "
            "(M1). Hence $f(30^{\\\\circ}) = 5\\\\cos 30^{\\\\circ} + 12\\\\sin "
            "30^{\\\\circ} = 5 \\\\times \\\\frac{\\\\sqrt3}{2} + 12 \\\\times "
            "\\\\frac12 = \\\\frac{5\\\\sqrt3}{2} + 6 \\\\approx " + L.pl(at_30, 4) +
            "$ (A1). Note that " + L.pl(at_0) + " at $x = 0^{\\\\circ}$ is smaller, and that "
            "$13$ would be an overestimate of about twenty-one per cent.\\n\\n"
            "(d) $f(x) + g(x) = 17\\\\cos x + 17\\\\sin x = 17(\\\\cos x + \\\\sin x)$ (M1), "
            "and $\\\\cos x + \\\\sin x = \\\\sqrt2\\\\cos(x - 45^{\\\\circ})$, so the sum is "
            "$17\\\\sqrt2\\\\cos(x - 45^{\\\\circ})$ (M1). Its unconstrained maximum is "
            "$17\\\\sqrt2 \\\\approx " + L.pl(sum_peak, 4) + "$ at $x = 45^{\\\\circ}$, again "
            "outside the interval, so the maximum on $[0^{\\\\circ}, 30^{\\\\circ}]$ is at "
            "$x = 30^{\\\\circ}$ (M1): $17(\\\\cos 30^{\\\\circ} + \\\\sin "
            "30^{\\\\circ}) = 17 \\\\times \\\\frac{\\\\sqrt3 + 1}{2} \\\\approx " +
            L.pl(sum_at_30, 4) + "$ (A1). This is not $13 + 13 = " + L.pl(naive_sum) +
            "$ because the two individual maxima occur at different angles - "
            "$67.4^{\\\\circ}$ for $f$ and $22.6^{\\\\circ}$ for $g$ - and no single $x$ can "
            "be both. Equivalently, $\\\\cos(x - 67.4^{\\\\circ})$ and "
            "$\\\\cos(x - 22.6^{\\\\circ})$ cannot both equal $1$, because that would need "
            "$67.4^{\\\\circ}$ and $22.6^{\\\\circ}$ to differ by a multiple of "
            "$360^{\\\\circ}$."
        ),
        markscheme_notes=(
            "In (a) the exact value of R is thirteen and should be given as such; candidates "
            "who write thirteen point zero have understood and should not be penalised, but a "
            "rounded value obtained from a calculator display rather than from squaring and "
            "adding loses the method mark. Alpha must be given in degrees and must be "
            "consistent with both coefficient equations, so watch for candidates who quote the "
            "arctan of five over twelve by mistake - that is the complementary angle and gives "
            "the sine form instead. In (b) accept the maximum without further working if (a) "
            "is correct. In (c) the mark that matters is the observation that the stationary "
            "point is outside the interval; a candidate who evaluates both endpoints and picks "
            "the larger without saying why earns the arithmetic but not the reasoning, and "
            "should be prompted. In (d) credit any correct route to the combined expression, "
            "including differentiating the sum directly. The explanation is the point of the "
            "part and should be marked on its own: the observation that the two maxima occur "
            "at different angles is what is being looked for, and it should be credited even "
            "if the numerical value is wrong. Allow candidates to reach the combined value "
            "numerically from a calculator table in this part alone, since the reasoning "
            "rather than the surd manipulation is what is being tested; but require them to "
            "state where the combined peak sits, because a maximum quoted without its "
            "location cannot be checked against the interval at all."
        ),
        explanation=(
            "Every syllabus teaches the amplitude form and every candidate learns that the "
            "maximum of $a\\\\cos x + b\\\\sin x$ is $\\\\sqrt{a^2 + b^2}$. What is taught "
            "far less carefully is that this is a statement about the whole real line. The "
            "moment a domain is attached, the amplitude becomes an upper bound rather than an "
            "attained value, and the actual maximum is decided by the boundary. Here the gap "
            "is not cosmetic: thirteen against " + L.pl(at_30, 4) + " is a twenty-one per cent "
            "overestimate, and it is an overestimate that no amount of re-checking the "
            "trigonometry will reveal, because the trigonometry is entirely correct.\\\\n\\n"
            "The discipline worth forming is to treat the R-alpha form as producing two "
            "separate pieces of information - the amplitude, and the angle at which the "
            "amplitude is reached - and to check the second against the domain before "
            "reporting the first. On a closed interval a continuous function attains its "
            "bounds either at a stationary point inside or at an endpoint, and deciding which "
            "requires knowing where the stationary point is. If it is outside and the function "
            "is monotone across the interval, the endpoint wins.\\\\n\\n"
            "Part (d) is the same lesson in a second costume, and it is the one that bites in "
            "applications. The maximum of a sum is not the sum of the maxima unless the two "
            "are attained at the same point, and generically they are not. Here the two "
            "functions peak at $67.4^{\\\\circ}$ and $22.6^{\\\\circ}$ respectively, so the "
            "combined peak of " + L.pl(sum_peak, 4) + " falls well short of the " +
            L.pl(naive_sum) + " that adding the separate maxima suggests. This is why a "
            "portfolio of assets is less risky than the sum of its parts, why two machines "
            "sharing a power supply never both draw their rated load at once, and why adding "
            "worst cases is always conservative: the worst case of each component happens at a "
            "different moment from the worst case of every other."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the AHL 3.10 bullet on expressing "
                                  "a cos x + b sin x in R-alpha form, with the domain "
                                  "restricted to nought to thirty degrees so that the "
                                  "unconstrained maximum at about sixty-seven degrees is "
                                  "excluded, and with a closing part where two maxima fall at "
                                  "different angles.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "solution_skeleton": [
                "match coefficients with R cos(x minus alpha) to get R = 13",
                "the maximum over the whole line is R, attained at x = alpha",
                "check whether alpha lies inside the permitted interval",
                "if it does not, the extremum sits at an endpoint",
                "the maximum of a sum is not the sum of the maxima unless they coincide",
            ],
            "method": "The amplitude is checked against the square root of the sum of "
                      "squares and the phase against both coefficient equations; the "
                      "unconstrained maximum is confirmed at the phase angle and the "
                      "constrained maximum is confirmed by evaluating the function at both "
                      "endpoints of the interval and across a fine grid inside it; and the "
                      "combined function is checked to peak short of the sum of the separate "
                      "maxima.",
            "assertions": [
                "approx(hypot(5, 12), 13.0, 1e-12)",
                "approx(13.0 * cos(radians(%r)), 5.0, 1e-9)" % alpha,
                "approx(13.0 * sin(radians(%r)), 12.0, 1e-9)" % alpha,
                "approx(degrees(atan2(12, 5)), %r, 1e-9)" % alpha,
                "approx(degrees(atan2(5, 12)), %r, 1e-9)" % (90.0 - alpha),
                "approx(5 * cos(radians(%r)) + 12 * sin(radians(%r)), 13.0, 1e-9)"
                % (alpha, alpha),
                "approx(5 * cos(radians(30)) + 12 * sin(radians(30)), %r, 1e-9)" % at_30,
                "approx(5 * sqrt(3) / 2 + 6, %r, 1e-9)" % at_30,
                "%r > 5.0" % at_30,
                "%r < 13.0" % at_30,
                "all(5 * cos(radians(x)) + 12 * sin(radians(x)) <= %r + 1e-9 "
                "for x in [0, 5, 10, 15, 20, 25, 30])" % at_30,
                "approx(13.0 * cos(radians(30 - %r)), %r, 1e-9)" % (alpha, at_30),
                "approx(12 * cos(radians(30)) + 5 * sin(radians(30)), %r, 1e-9)"
                % (12.0 * math.cos(math.radians(30.0)) + 5.0 * math.sin(math.radians(30.0))),
                "approx(17 * (cos(radians(30)) + sin(radians(30))), %r, 1e-9)" % sum_at_30,
                "approx(17 * sqrt(2) * cos(radians(15)), %r, 1e-9)" % sum_at_30,
                "approx(17 * sqrt(2), %r, 1e-9)" % sum_peak,
                "%r < 26.0" % sum_peak,
                "approx(26.0 - %r, %r, 1e-9)" % (sum_peak, naive_sum - sum_peak),
            ],
        },
    )


ITEMS.append(it_harmonic_constraint())
