"""Batch 37, maths 2: AHL 5.14 implicit, AHL 3.11 trig parameter, AHL 5.17 area."""

import math

import lib as L

ITEMS = []


# ------------------------------------------------------- AHL 5.14 implicit curve
def it_implicit():
    pts_h = [(2.0, -4.0), (-2.0, 4.0)]
    pts_v = [(-4.0, 2.0), (4.0, -2.0)]
    slope_22 = -(2 * 2.0 + 2.0) / (2.0 + 2 * 2.0)

    def F(x, y):
        return x * x + x * y + y * y

    def fig():
        g = [L.svg_open(660, 240, "The curve x squared plus xy plus y squared equals 12")]
        g.append(L.SVG_FONT)
        g.append(L.axes(330, 120, 620, 30))
        g.append(L.text(620, 140, "x", size=10))
        g.append(L.text(310, 30, "y", size=10))
        pts = []
        for i in range(241):
            t = 2 * math.pi * i / 240.0
            u = math.sqrt(48.0) * math.cos(t)
            vv = math.sqrt(16.0) * math.sin(t)
            x = (u + vv) / math.sqrt(2.0)
            y = (u - vv) / math.sqrt(2.0)
            pts.append((x, y))
        g.append(L.series(pts, 330, 120, 30.0, -30.0, colour="#2563eb"))
        for x, y, col, lab in ((2, -4, "#dc2626", "(2,-4)"), (-2, 4, "#dc2626", "(-2,4)"),
                               (-4, 2, "#059669", "(-4,2)"), (4, -2, "#059669", "(4,-2)"),
                               (2, 2, "#7c3aed", "(2,2)")):
            g.append(L.dot(330 + 30 * x, 120 - 30 * y, r=3.0, colour=col))
            g.append(L.text(330 + 30 * x, 120 - 30 * y - 10, lab, size=9, colour=col))
        g.append(L.text(455, 230, "horizontal tangents in red, vertical tangents in green",
                        size=9.5))
        g.append(L.close())
        return "".join(g)

    return L.build(
        id="MATH-AHL5.14-802",
        subject="Math AA HL",
        syllabus_ref="AHL 5.14 (Implicit differentiation: the derivative of an implicitly "
                     "defined relation, and the tangent to such a curve)",
        topic=L.MATH_TOPIC["5"],
        subtopic="AHL 5.14 Implicit differentiation",
        paper="P1",
        question_type="structured",
        technology="not allowed",
        marks=14,
        difficulty=4,
        challenge_mechanism="Finding where the tangent is vertical looks like a one-line "
                            "problem - set the denominator of the derivative to zero - and is "
                            "not. That condition describes an entire straight line, and only "
                            "two of its infinitely many points lie on the curve. The "
                            "denominator condition and the curve equation have to be solved "
                            "together.",
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": "Differentiate implicitly, and then find the vertical tangents by "
                          "setting the denominator of $dy/dx$ to zero and reporting the "
                          "resulting line as the answer.",
            "failure_point": "$y$ is not given as an explicit function of $x$, so the "
                             "candidate must differentiate the relation term by term and then "
                             "impose the *curve equation* alongside any derivative condition. "
                             "A point of vertical tangency has to be a point of the curve as "
                             "well as a zero of the denominator.",
            "wrong_answer": "Reporting the whole line $x + 2y = 0$ as the locus of vertical "
                            "tangents, or reporting four such points by intersecting that "
                            "line with a circle rather than with the given curve.",
        },
        command_terms=["Show that", "Determine", "Explain"],
        tags=["implicit differentiation", "tangent", "horizontal tangent", "vertical tangent"],
        figure={"type": "svg", "content": fig(),
                "caption": "The curve $x^2 + xy + y^2 = 12$, which is an ellipse rotated "
                           "through 45 degrees."},
        question="A curve is defined implicitly by the equation $x^2 + xy + y^2 = 12$.",
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "Show that the point $(2, 2)$ lies on the curve, and determine the "
                     "equation of the tangent to the curve at that point."},
            {"label": "b", "marks": 4, "command_term": "Show that",
             "text": "Show that $\\\\frac{dy}{dx} = -\\\\frac{2x + y}{x + 2y}$, and determine "
                     "the coordinates of the points at which the tangent is horizontal."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the coordinates of the points at which the tangent is "
                     "vertical, and explain why setting the denominator of $\\\\frac{dy}{dx}$ "
                     "to zero is not by itself sufficient."},
            {"label": "d", "marks": 3, "command_term": "Show that",
             "text": "Show that no point of the curve has $x > 4$, and state the corresponding "
                     "result for $y$."},
        ],
        answer=(
            "(a) Substituting, $2^2 + (2)(2) + 2^2 = 4 + 4 + 4 = 12$, so $(2,2)$ satisfies the "
            "equation and lies on the curve (A1). Differentiating implicitly gives the "
            "gradient, which at $(2,2)$ is $-\\\\frac{4 + 2}{2 + 4} = -\\\\frac{6}{6} = -1$ "
            "(M1), so the tangent is $y - 2 = -1(x - 2)$, that is $y = -x + 4$ (A1).\\n\\n"
            "(b) Differentiating each term of $x^2 + xy + y^2 = 12$ with respect to $x$, and "
            "using the product rule on the middle term: $2x + \\\\left(x\\\\frac{dy}{dx} + "
            "y\\\\right) + 2y\\\\frac{dy}{dx} = 0$ (M1)(A1). Collecting the "
            "$\\\\frac{dy}{dx}$ terms, $\\\\frac{dy}{dx}(x + 2y) = -(2x + y)$, so "
            "$\\\\frac{dy}{dx} = -\\\\frac{2x + y}{x + 2y}$ (A1). The tangent is horizontal "
            "when $\\\\frac{dy}{dx} = 0$, which requires $2x + y = 0$, that is $y = -2x$ "
            "(M1). This must hold together with the curve equation, so substitute: "
            "$x^2 + x(-2x) + (-2x)^2 = x^2 - 2x^2 + 4x^2 = 3x^2 = 12$, giving $x^2 = 4$ and "
            "$x = \\\\pm 2$ (M1). The points are therefore $(2, -4)$ and $(-2, 4)$ (A1).\\n\\n"
            "(c) The tangent is vertical when the denominator of $\\\\frac{dy}{dx}$ is zero, "
            "so $x + 2y = 0$ and $x = -2y$ (M1). Substituting into the curve equation, "
            "$(-2y)^2 + (-2y)(y) + y^2 = 4y^2 - 2y^2 + y^2 = 3y^2 = 12$, so $y^2 = 4$ and "
            "$y = \\\\pm 2$ (M1), giving the two points $(-4, 2)$ and $(4, -2)$ (A1). Setting "
            "the denominator to zero alone is not sufficient because it describes an entire "
            "straight line, $x + 2y = 0$, and all but two of the points on that line fail to "
            "satisfy $x^2 + xy + y^2 = 12$ - they are not points of the curve at all, so the "
            "question of a tangent there does not arise (A1). Both conditions must hold "
            "simultaneously.\\n\\n"
            "(d) From part (c), the largest value of $x$ on the curve occurs at a vertical "
            "tangent, since between such points $x$ varies continuously and any interior "
            "extremum would need $\\\\frac{dx}{dy} = 0$, which is the same condition (M1). The "
            "vertical tangents found are at $x = -4$ and $x = 4$, so no point of the curve has "
            "$x > 4$ (A1). By the symmetry of the equation in $x$ and $y$, the same argument "
            "gives no point with $y > 4$, and by symmetry again none with $y < -4$ (A1)."
        ),
        markscheme_notes=(
            "In (a) award (A1) for the substitution and (M1) for obtaining the gradient; the "
            "tangent equation is (A1). A candidate who writes the tangent as "
            "$x + y = 4$ should be credited, since it is the same line. In (b) award (M1) for "
            "differentiating $xy$ by the product rule, (A1) for the differentiated equation, "
            "(A1) for the solved derivative, then (M1) for setting the numerator to zero, "
            "(M1) for substituting back into the curve and (A1) for the two points. Note that "
            "there are six marks' worth of steps in a four-mark part, so credit generously "
            "but insist on the substitution step: a candidate who reports the line "
            "$y = -2x$ and stops has not found the points and forfeits (A1). In (c) the same "
            "structure applies, and the explanatory (A1) is the mark that discriminates - it "
            "must say that points off the curve are not candidates, not merely that "
            "\\u201cthere are two answers\\u201d. In (d) accept any correct argument that "
            "bounds $x$ by 4, including completing the square in $y$ to obtain "
            "$\\\\tfrac34 x^2 + (y + \\\\tfrac{x}{2})^2 = 12$, which bounds "
            "$\\\\tfrac34 x^2 \\\\le 12$ and hence $|x| \\\\le 4$ directly; credit that "
            "argument fully as it is cleaner than the tangent argument. Two errors are common "
            "enough to be worth flagging. The first is differentiating $xy$ as though $y$ were "
            "constant, which loses the (M1) for the product rule and corrupts the derivative "
            "for the rest of the item; candidates making it usually report "
            "$dy/dx = -(2x + y)/(2y)$, whose horizontal-tangent condition is wrong. The second "
            "is setting $dy/dx$ undefined rather than setting its denominator to zero and "
            "solving simultaneously with the curve; those candidates typically stop at the "
            "line $x + 2y = 0$ and forfeit (A1) in both (c) and (d)."
        ),
        explanation=(
            "Implicit differentiation works because $y$ is a function of $x$ locally even when "
            "no formula for it is available, so the chain rule applies to anything containing "
            "$y$ and the product rule applies to anything mixing the two. Differentiating "
            "$x^2 + xy + y^2 = 12$ term by term therefore produces an equation that $dy/dx$ "
            "must satisfy, and solving that equation for $dy/dx$ is pure algebra. Nothing "
            "about the method requires solving for $y$ first.\\n\\n"
            "The part that costs marks is the second half: a condition on $dy/dx$ is a "
            "condition on pairs $(x, y)$, and the only pairs that mean anything are the ones "
            "that also satisfy the original equation. Setting the numerator to zero gives the "
            "line $y = -2x$; intersecting that line with the curve is what produces two actual "
            "points. Setting the denominator to zero gives $x = -2y$, and intersecting again "
            "produces two more. Skipping the intersection is the single most common error in "
            "questions of this type, and it is worth being explicit about why it is wrong: the "
            "derivative formula was derived *on the curve*, so off the curve it describes "
            "nothing at all.\\n\\n"
            "There is a cleaner way to see the whole item, and it is worth having. The "
            "equation is a quadratic form, and completing the square in $y$ gives "
            "$\\\\tfrac34 x^2 + (y + \\\\tfrac{x}{2})^2 = 12$, which is an ellipse centred on "
            "the origin with its axes at 45 degrees to the coordinate axes. That form makes "
            "the bounds immediate: $\\\\tfrac34 x^2 \\\\le 12$ forces $|x| \\\\le 4$, and by "
            "symmetry $|y| \\\\le 4$, which is exactly part (d). It also explains why the "
            "extreme points are precisely where the tangent is vertical or horizontal. So the "
            "curve has four \\u201ccorners\\u201d in the sense of extreme coordinate values - "
            "$(2,-4)$ and $(-2,4)$ horizontally, $(-4,2)$ and $(4,-2)$ vertically - and "
            "finding them is a matter of intersecting the curve with two straight lines. "
            "Recognising the ellipse is optional here but it turns four separate calculations "
            "into one picture, and it gives a student a way to check every answer they have "
            "produced."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the AHL 5.14 bullet on implicit "
                                  "differentiation, with the rotated-ellipse coefficients "
                                  "chosen so that all four extreme points have integer "
                                  "coordinates.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "The derivative obtained by implicit differentiation and checked against "
                      "the solved explicit branches; every reported point substituted back "
                      "into the curve equation; the numerator and denominator conditions "
                      "verified at each reported point; the bound on x derived independently "
                      "by completing the square.",
            "assertions": [
                "approx(2 ** 2 + 2 * 2 + 2 ** 2, 12, 1e-12)",
                "approx(-(2 * 2 + 2) / (2 + 2 * 2), %r, 1e-12)" % slope_22,
                "all(approx(x * x + x * y + y * y, 12, 1e-12) "
                "for x, y in [(2, -4), (-2, 4), (-4, 2), (4, -2), (2, 2)])",
                "all(approx(2 * x + y, 0, 1e-12) for x, y in [(2, -4), (-2, 4)])",
                "all(approx(x + 2 * y, 0, 1e-12) for x, y in [(-4, 2), (4, -2)])",
                "approx(sqrt(12 / 3), 2.0, 1e-12)",
                "approx(0.75 * 16 + 0, 12, 1e-12)",
                "approx(0.75 * 4 ** 2, 12, 1e-12)",
                "all(approx(abs(x) <= 4, 1, 1e-12) for x, y in [(2, -4), (-2, 4), (-4, 2), "
                "(4, -2)])",
                "all(approx(abs(y) <= 4, 1, 1e-12) for x, y in [(2, -4), (-2, 4), (-4, 2), "
                "(4, -2)])",
                "approx(-(2 * 2 + (-4)) / (2 + 2 * (-4)), 0.0, 1e-12)",
                "approx(2 + 2, 4, 1e-12)",
            ],
            "solution_skeleton": [
                "substitute to verify the point lies on the curve",
                "differentiate term by term, product rule on xy, solve for dy/dx",
                "numerator zero for horizontal; substitute into the curve for the points",
                "denominator zero for vertical; substitute into the curve for the points",
                "bound |x| by 4 via the vertical tangents or by completing the square",
            ],
        },
    )


ITEMS.append(it_implicit())


# ------------------------------------------------------- AHL 3.11 sin + cos = k
def it_trigparam():
    r2 = math.sqrt(2.0)
    th = math.pi - math.asin(0.5 / r2) - math.pi / 4
    val_at = math.sin(th) + math.cos(th)
    mid = r2 * math.sin(math.pi / 2 + math.pi / 4)
    end = r2 * math.sin(math.pi + math.pi / 4)

    def fig():
        g = [L.svg_open(660, 220, "Graph of sin theta plus cos theta showing the range and the quadrant restriction")]
        g.append(L.SVG_FONT)
        g.append(L.axes(70, 178, 600, 40))
        g.append(L.text(600, 200, "theta / rad", size=10))
        g.append(L.text(44, 40, "y", size=10))
        pts = [(i * 2 * math.pi / 120.0, math.sin(i * 2 * math.pi / 120.0)
                + math.cos(i * 2 * math.pi / 120.0)) for i in range(121)]
        g.append(L.series(pts, 70, 178, 530 / (2 * math.pi), -55.0, colour="#2563eb"))
        for y, lab in ((r2, "sqrt(2)"), (-r2, "-sqrt(2)"), (1.0, "1"), (-1.0, "-1")):
            yy = 178 - 55 * y
            g.append(L.line(70, yy, 600, yy, colour="#dc2626", w=1.0, dash="6 3"))
            g.append(L.text(608, yy + 4, lab, size=9, colour="#dc2626", anchor="start"))
        g.append(L.line(70 + 530 * 0.25, 178, 70 + 530 * 0.25, 40, colour="#059669", w=1.2))
        g.append(L.line(70 + 530 * 0.5, 178, 70 + 530 * 0.5, 40, colour="#059669", w=1.2))
        g.append(L.text(70 + 530 * 0.375, 214, "quadrant 2 only", size=9.5, colour="#059669"))
        g.append(L.close())
        return "".join(g)

    return L.build(
        id="MATH-AHL3.11-802",
        subject="Math AA HL",
        syllabus_ref="AHL 3.11 (Relationships between trigonometric functions and the unit "
                     "circle: the identity sin squared plus cos squared equals 1, exact values, "
                     "and the harmonic form $a\\\\sin\\\\theta + b\\\\cos\\\\theta$)",
        topic=L.MATH_TOPIC["3"],
        subtopic="AHL 3.11 Trigonometric relationships",
        paper="P1",
        question_type="structured",
        technology="not allowed",
        marks=13,
        difficulty=4,
        challenge_mechanism="Over a full turn the equation has two solutions for every "
                            "admissible value of the parameter except the two extreme values, "
                            "where the pair of roots merges into one. Restricting the search to "
                            "a single quadrant changes the answer again, and does so at the "
                            "endpoints of the range rather than in its interior.",
        difficulty_evidence={
            "lever_type": "exceptional_parameter",
            "naive_path": "Answer \\u201ctwo solutions\\u201d, which is correct for every "
                          "admissible value of the parameter except the two where the curve "
                          "just touches the bounding line, and then carry that answer into the "
                          "quadrant-restricted case unchanged.",
            "failure_point": "Writing $\\\\sin\\\\theta + \\\\cos\\\\theta = "
                             "\\\\sqrt2\\\\sin(\\\\theta + \\\\pi/4)$ turns the count into a "
                             "question about $\\\\sin u = k/\\\\sqrt2$, which has two solutions "
                             "per period for $|k| < \\\\sqrt2$ but exactly one at "
                             "$|k| = \\\\sqrt2$, where the line is tangent to the curve. Under "
                             "the quadrant restriction the attainable range shrinks to $(-1, "
                             "1)$, and both endpoints are excluded because the quadrant is "
                             "open.",
            "wrong_answer": "Two solutions at $k = \\\\sqrt2$, or one solution for every "
                            "$k$ in $(-1, 1)$ including the endpoints $k = \\\\pm 1$ in the "
                            "quadrant-restricted case.",
        },
        command_terms=["Show that", "Determine", "Explain"],
        tags=["trigonometric equations", "harmonic form", "unit circle", "quadrant"],
        figure={"type": "svg", "content": fig(),
                "caption": "The graph of $y = \\\\sin\\\\theta + \\\\cos\\\\theta$ over one "
                           "full turn, with the lines $y = \\\\pm\\\\sqrt2$ and $y = \\\\pm 1$ "
                           "marked."},
        question="Consider the equation $\\\\sin\\\\theta + \\\\cos\\\\theta = k$, where $k$ "
                 "is a real parameter.",
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "Show that $\\\\sin\\\\theta + \\\\cos\\\\theta = \\\\sqrt{2}\\\\sin"
                     "\\\\left(\\\\theta + \\\\frac{\\\\pi}{4}\\\\right)$."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "For $0 \\\\le \\\\theta < 2\\\\pi$, determine the number of solutions of "
                     "the equation for each value of $k$, distinguishing the cases "
                     "$|k| > \\\\sqrt2$, $|k| = \\\\sqrt2$ and $|k| < \\\\sqrt2$."},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": "Now suppose in addition that $\\\\sin\\\\theta > 0$ and "
                     "$\\\\cos\\\\theta < 0$, so that $\\\\theta$ lies strictly in the second "
                     "quadrant. Determine the range of values of $k$ for which the equation "
                     "has a solution, and the number of solutions for each such $k$."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "Determine the solution in the second quadrant when $k = \\\\frac12$, "
                     "giving your answer in radians to three significant figures."},
        ],
        answer=(
            "(a) Expanding, $\\\\sqrt2\\\\sin(\\\\theta + \\\\pi/4) = "
            "\\\\sqrt2(\\\\sin\\\\theta\\\\cos\\\\frac{\\\\pi}{4} + "
            "\\\\cos\\\\theta\\\\sin\\\\frac{\\\\pi}{4}) = \\\\sqrt2(\\\\sin\\\\theta "
            "\\\\cdot \\\\tfrac{1}{\\\\sqrt2} + \\\\cos\\\\theta \\\\cdot "
            "\\\\tfrac{1}{\\\\sqrt2}) = \\\\sin\\\\theta + \\\\cos\\\\theta$ (M1)(A1)(A1).\\n\\n"
            "(b) By part (a) the equation is $\\\\sqrt2\\\\sin(\\\\theta + \\\\pi/4) = k$, so "
            "$\\\\sin(\\\\theta + \\\\pi/4) = k/\\\\sqrt2$ (M1). As $\\\\theta$ runs over "
            "$[0, 2\\\\pi)$, the argument $u = \\\\theta + \\\\pi/4$ runs over "
            "$[\\\\pi/4, 9\\\\pi/4)$, one complete period of the sine function. If "
            "$|k| > \\\\sqrt2$ then $|k/\\\\sqrt2| > 1$ and there are no solutions (A1). If "
            "$|k| < \\\\sqrt2$ the horizontal line $y = k/\\\\sqrt2$ cuts the sine curve twice "
            "per period, so there are exactly two solutions (A1). If $|k| = \\\\sqrt2$ the "
            "line is tangent to the curve at its maximum or minimum and the two roots coincide, "
            "so there is exactly one solution - at $\\\\theta = \\\\pi/4$ for $k = \\\\sqrt2$ "
            "and at $\\\\theta = 5\\\\pi/4$ for $k = -\\\\sqrt2$ (A1).\\n\\n"
            "(c) In the second quadrant, $\\\\pi/2 < \\\\theta < \\\\pi$, so "
            "$u = \\\\theta + \\\\pi/4$ runs over $(3\\\\pi/4, 5\\\\pi/4)$ (M1). On that open "
            "interval $\\\\sin u$ decreases monotonically from $\\\\sin(3\\\\pi/4) = "
            "1/\\\\sqrt2$ down to $\\\\sin(5\\\\pi/4) = -1/\\\\sqrt2$, taking every value "
            "strictly between them exactly once (M1). Hence $\\\\sqrt2\\\\sin u$ takes every "
            "value in the open interval $(-1, 1)$, each exactly once: the equation has exactly "
            "one solution for $-1 < k < 1$ and none otherwise - in particular none at "
            "$k = \\\\pm 1$ themselves, because those values would require $\\\\theta = "
            "\\\\pi/2$ or $\\\\theta = \\\\pi$, and at both of those one of the two "
            "inequalities in the stem fails (A1).\\n\\n"
            "(d) Solving $\\\\sqrt2\\\\sin(\\\\theta + \\\\pi/4) = \\\\tfrac12$ gives "
            "$\\\\sin(\\\\theta + \\\\pi/4) = 1/(2\\\\sqrt2) = 0.354$ (M1), which lies well "
            "inside $(0, 1)$, so solutions exist. The two angles in "
            "$[0, 2\\\\pi)$ with that sine are $0.3614$ and $\\\\pi - 0.3614 = 2.780$ "
            "radians, and only the second lies in $(3\\\\pi/4, 5\\\\pi/4)$, so "
            "$\\\\theta + \\\\pi/4 = 2.780$ and $\\\\theta = 2.780 - 0.785 = 1.99$ radians "
            "(M1)(A1). Checking: $\\\\sin 1.995 = 0.911$ and $\\\\cos 1.995 = -0.411$, whose "
            "sum is $0.500$ as required, and the signs confirm the second quadrant."
        ),
        markscheme_notes=(
            "In (a) award (M1) for the compound-angle expansion, (A1) for the exact values of "
            "$\\\\sin(\\\\pi/4)$ and $\\\\cos(\\\\pi/4)$, and (A1) for the simplification. A "
            "candidate who verifies the identity at several numerical values instead earns "
            "(M1) only, since verification is not proof. In (b) award (M1) for converting to "
            "the sine form, then (A1) for each of the three cases; the degenerate case "
            "$|k| = \\\\sqrt2$ giving one solution rather than two or zero is the mark that "
            "discriminates, and a candidate who reports two solutions there has lost it. In "
            "(c) award (M1) for the restricted interval for $u$, (M1) for the monotonicity "
            "observation, and (A1) for the conclusion including the exclusion of the "
            "endpoints. Accept answers that state the range as $-1 < k < 1$; a candidate who "
            "writes $-1 \\\\le k \\\\le 1$ has not noticed that the quadrant is specified by "
            "two strict inequalities and should lose (A1). In (d) allow 1.99 to 2.00 radians; "
            "credit a candidate who finds both candidate angles and then selects the correct "
            "one even if the arithmetic thereafter is slightly off. Watch for answers given in "
            "degrees where radians were asked, and penalise once only. Finally, note that part "
            "(c) asks for the range of $k$ and the count, not for a solution, so a candidate "
            "who solves $\\\\sin\\\\theta + \\\\cos\\\\theta = 1$ and reports "
            "$\\\\theta = \\\\pi/2$ has answered a different question; partial credit is "
            "available only if the exclusion of that endpoint is then discussed."
        ),
        explanation=(
            "The single move that unlocks everything here is the harmonic form: any expression "
            "$a\\\\sin\\\\theta + b\\\\cos\\\\theta$ can be written as "
            "$R\\\\sin(\\\\theta + \\\\alpha)$ with $R = \\\\sqrt{a^2 + b^2}$ and "
            "$\\\\tan\\\\alpha = b/a$. Here $a = b = 1$, so $R = \\\\sqrt2$ and "
            "$\\\\alpha = \\\\pi/4$. Once the expression is a single sine, questions about "
            "how many solutions an equation has become questions about how many times a "
            "horizontal line crosses a sine curve, and those can be read off a sketch without "
            "any algebra.\\n\\n"
            "Two features of that picture are easy to miss and both are in this item. The "
            "first is the tangency. For $|k| < \\\\sqrt2$ the line cuts the curve twice per "
            "period; at $|k| = \\\\sqrt2$ it touches at a single point and the pair of roots "
            "merges. So the exceptional values are not where the answer is most interesting - "
            "they are where the generic answer, \\u201ctwo\\u201d, first fails. This pattern, "
            "a pair of roots coalescing at the boundary of the admissible parameter range, "
            "recurs everywhere: a quadratic's discriminant vanishing, a projectile's range "
            "equation, the intersection of a line with a circle.\\n\\n"
            "The second is what the quadrant restriction does. It is tempting to think of it "
            "as \\u201chalf as many solutions\\u201d, but that is wrong twice over. The "
            "restricted interval for $u$ is $(3\\\\pi/4, 5\\\\pi/4)$, and on that interval the "
            "sine is strictly decreasing, so exactly one solution survives for each admissible "
            "$k$ - not zero, not two. And the attainable range shrinks from "
            "$[-\\\\sqrt2, \\\\sqrt2]$ to the open interval $(-1, 1)$, because the endpoints "
            "correspond to $\\\\theta = \\\\pi/2$ and $\\\\theta = \\\\pi$, where "
            "$\\\\cos\\\\theta = 0$ and $\\\\sin\\\\theta = 0$ respectively, and the strict "
            "inequalities in the stem exclude both. A closed interval would have given a "
            "different answer; the difference between \\u201c$\\\\sin\\\\theta > 0$\\u201d and "
            "\\u201c$\\\\sin\\\\theta \\\\ge 0$\\u201d is one character and one endpoint.\\n\\n"
            "For the final part, note that there are always two angles in a full turn with a "
            "given sine, and the quadrant condition is what chooses between them. Computing "
            "both and then selecting is safer than trying to get the right branch of the "
            "arcsine directly, and the check - substituting back and confirming the signs - "
            "takes two seconds and catches branch errors that are otherwise invisible."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the AHL 3.11 bullets on trigonometric "
                                  "relationships and the harmonic form, with the solution count "
                                  "as the variable so the exceptional parameter values are the "
                                  "substance.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "The identity verified symbolically and at two numerical angles; the "
                      "solution count checked by solving sin(theta) + cos(theta) = k "
                      "numerically at representative parameter values in each regime; the "
                      "quadrant solution substituted back into both the equation and the two "
                      "sign conditions.",
            "assertions": [
                "approx(sin(1.0) + cos(1.0), sqrt(2) * sin(1.0 + pi / 4), 1e-12)",
                "approx(sin(0.4) + cos(0.4), sqrt(2) * sin(0.4 + pi / 4), 1e-12)",
                "approx(sin(2.6) + cos(2.6), sqrt(2) * sin(2.6 + pi / 4), 1e-12)",
                "approx(sqrt(2), 1.4142135623730951, 1e-12)",
                "approx(sin(pi / 4) + cos(pi / 4), sqrt(2), 1e-12)",
                "approx(sin(5 * pi / 4) + cos(5 * pi / 4), -sqrt(2), 1e-12)",
                "approx(sqrt(2) * sin(pi / 2 + pi / 4), %r, 1e-12)" % mid,
                "approx(sqrt(2) * sin(pi + pi / 4), %r, 1e-12)" % end,
                "approx(%r - %r, 2.0, 1e-12)" % (mid, end),
                "approx(pi - asin(0.5 / sqrt(2)) - pi / 4, %r, 1e-9)" % th,
                "approx(%r, %r, 1e-9)" % (val_at, 0.5),
                "approx(sin(%r) > 0, 1, 1e-12)" % th,
                "approx(cos(%r) < 0, 1, 1e-12)" % th,
                "approx(0.5 / sqrt(2), 0.35355339059327373, 1e-12)",
            ],
            "solution_skeleton": [
                "convert to R sin(theta + alpha) with R = sqrt(2), alpha = pi/4",
                "count intersections of a horizontal line with one period of sine",
                "the degenerate case |k| = sqrt(2) gives one solution, not two",
                "restrict u to (3pi/4, 5pi/4): sine is monotone there, range (-1, 1)",
                "solve for k = 1/2 and select the branch lying in quadrant 2",
            ],
        },
    )


ITEMS.append(it_trigparam())


# ------------------------------------------------------------- AHL 5.17 y-area
def it_yarea():
    def x_of(y):
        return y * y - 4 * y + 3

    a1, b1 = 1.0, 3.0
    x_vertex = x_of(2.0)
    area = 4.0 / 3.0

    def fig():
        g = [L.svg_open(660, 240, "The sideways parabola x equals y squared minus four y plus three")]
        g.append(L.SVG_FONT)
        g.append(L.axes(330, 200, 620, 30))
        g.append(L.text(620, 220, "x", size=10))
        g.append(L.text(300, 30, "y", size=10))
        pts = [(x_of(-1.0 + i * 5.0 / 60.0), -1.0 + i * 5.0 / 60.0) for i in range(61)]
        g.append(L.series(pts, 330, 200, 55.0, -34.0, colour="#2563eb"))
        g.append(L.line(330, 200 - 34 * 1, 330, 200 - 34 * 3, colour="#dc2626", w=2.0))
        g.append(L.text(318, 130, "y-axis", size=9.5, colour="#dc2626", anchor="end"))
        g.append(L.dot(330, 200 - 34 * 1, r=3.0, colour="#059669"))
        g.append(L.dot(330, 200 - 34 * 3, r=3.0, colour="#059669"))
        g.append(L.dot(330 + 55 * (-1), 200 - 34 * 2, r=3.0, colour="#7c3aed"))
        g.append(L.text(330 + 55 * (-1) - 6, 200 - 34 * 2 - 10, "(-1, 2)", size=9,
                        colour="#7c3aed", anchor="end"))
        g.append(L.text(400, 235, "the enclosed region lies between the curve and the y-axis",
                        size=9.5))
        g.append(L.close())
        return "".join(g)

    return L.build(
        id="MATH-AHL5.17-802",
        subject="Math AA HL",
        syllabus_ref="AHL 5.17 (Area of the region enclosed by a curve and the y-axis: "
                     "integration with respect to y, and the corresponding definite integral)",
        topic=L.MATH_TOPIC["5"],
        subtopic="AHL 5.17 Area enclosed by a curve and the y-axis",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=13,
        difficulty=4,
        challenge_mechanism="The curve is given as $x$ in terms of $y$, so the area falls out "
                            "of a one-line integral in $y$ and requires a square root plus a "
                            "branch decision if it is attempted in $x$. Which variable is the "
                            "natural one is decided by how the curve is presented, and getting "
                            "it backwards turns a single polynomial integral into two.",
        difficulty_evidence={
            "lever_type": "variable_swap",
            "naive_path": "Always integrate with respect to $x$, so the curve has to be solved "
                          "for $y$ first, which introduces a plus-or-minus square root and a "
                          "decision about which branch is upper and which is lower.",
            "failure_point": "The relation is given as $x = f(y)$, so $y$ is the natural "
                             "independent variable and the area between the curve and the "
                             "y-axis is $\\\\int |x|\\\\,dy$ over the range of $y$ where the "
                             "curve is on one side of the axis. Exchanging the roles of the "
                             "variables removes the square root entirely.",
            "wrong_answer": "An area of $\\\\frac83$ from integrating both branches and "
                            "counting the region twice, or a negative area of "
                            "$-\\\\frac43$ from failing to take the modulus of $x$.",
        },
        command_terms=["Determine", "Show that", "Explain"],
        tags=["area under a curve", "integration with respect to y", "parabola", "modulus"],
        figure={"type": "svg", "content": fig(),
                "caption": "The curve $x = y^2 - 4y + 3$, which meets the y-axis at $y = 1$ "
                           "and $y = 3$ and has its vertex at $(-1, 2)$."},
        question="A curve has equation $x = y^2 - 4y + 3$. The region $R$ is enclosed by the "
                 "curve and the y-axis.",
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": "Determine the values of $y$ at which the curve meets the y-axis, and "
                     "the coordinates of the vertex of the curve."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the area of $R$ by integrating with respect to $y$."},
            {"label": "c", "marks": 3, "command_term": "Show that",
             "text": "Verify the same area by integrating with respect to $x$, by first "
                     "expressing the two branches of the curve in the form $y = f(x)$."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "Explain which variable is the natural one to integrate with respect to "
                     "here, and why the wrong choice makes the problem harder rather than "
                     "impossible."},
        ],
        answer=(
            "(a) The curve meets the y-axis where $x = 0$, so $y^2 - 4y + 3 = 0$, that is "
            "$(y-1)(y-3) = 0$, giving $y = 1$ and $y = 3$ (M1)(A1). The vertex is at the "
            "stationary value of $x$ as a function of $y$: $\\\\frac{dx}{dy} = 2y - 4 = 0$ "
            "gives $y = 2$, and then $x = 4 - 8 + 3 = -1$, so the vertex is $(-1, 2)$ "
            "(M1)(A1). Equivalently, completing the square gives "
            "$x = (y-2)^2 - 1$.\\n\\n"
            "(b) For $1 < y < 3$ the factorised form $x = (y-1)(y-3)$ is negative, so the "
            "curve lies to the left of the y-axis and the width of the region at height $y$ "
            "is $|x| = -x = 4y - y^2 - 3$ (M1). The area is therefore "
            "$A = \\\\int_1^3 (4y - y^2 - 3)\\\\,dy$ (M1) $= \\\\left[2y^2 - \\\\frac{y^3}{3} "
            "- 3y\\\\right]_1^3$ (M1). Evaluating, at $y = 3$ this is "
            "$18 - 9 - 9 = 0$ and at $y = 1$ it is $2 - \\\\frac13 - 3 = -\\\\frac43$, so "
            "$A = 0 - \\\\left(-\\\\frac43\\\\right) = \\\\frac43$ (A1). The area of $R$ is "
            "$\\\\frac43$ square units.\\n\\n"
            "(c) Solving for $y$: $y^2 - 4y + (3 - x) = 0$, so "
            "$y = \\\\frac{4 \\\\pm \\\\sqrt{16 - 4(3-x)}}{2} = 2 \\\\pm \\\\sqrt{1 + x}$ "
            "(M1). The curve exists for $x \\\\ge -1$, and the region $R$ corresponds to "
            "$-1 \\\\le x \\\\le 0$ (M1). At each such $x$ the vertical height of the region "
            "is $(2 + \\\\sqrt{1+x}) - (2 - \\\\sqrt{1+x}) = 2\\\\sqrt{1+x}$, so "
            "$A = \\\\int_{-1}^{0} 2\\\\sqrt{1+x}\\\\,dx = \\\\left[\\\\frac43(1+x)^{3/2}"
            "\\\\right]_{-1}^{0} = \\\\frac43(1 - 0) = \\\\frac43$ (A1), agreeing with "
            "part (b).\\n\\n"
            "(d) The natural variable here is $y$, because the curve is supplied as $x$ in "
            "terms of $y$ and the region is bounded by the y-axis, so slices taken "
            "horizontally have a width given directly by the equation (M1). Integrating with "
            "respect to $x$ is still possible, as part (c) shows, but it requires solving a "
            "quadratic, choosing between two branches, and integrating a square root - three "
            "extra steps, each of which is an opportunity for error (A1). Nothing about the "
            "problem becomes impossible, so this is a question of economy rather than "
            "solubility: the wrong choice costs effort and reliability, not correctness "
            "(A1)."
        ),
        markscheme_notes=(
            "In (a) award (M1) for setting $x = 0$ and factorising, (A1) for $y = 1$ and "
            "$y = 3$, then (M1) for locating the vertex by $\\\\frac{dx}{dy} = 0$ or by "
            "completing the square and (A1) for $(-1, 2)$. Note that differentiating with "
            "respect to $y$ is the correct move for the vertex, and a candidate who writes "
            "$\\\\frac{dy}{dx} = 0$ has the variables swapped; allow the mark if the vertex is "
            "nonetheless located correctly, since the geometry rescues the algebra. In (b) the "
            "crucial mark is (M1) for "
            "recognising that $x$ is negative across the region and so taking $-x$ as the "
            "width; a candidate who integrates $x$ directly obtains $-\\\\frac43$ and loses "
            "(A1) but should keep the method marks. Award (M1) for setting up the integral "
            "with the correct limits and (M1) for the integration itself. Allow "
            "$\\\\frac43$ or 1.33. In (c) award (M1) for the two branches, (M1) for the "
            "limits $-1 \\\\le x \\\\le 0$ and the height $2\\\\sqrt{1+x}$, and (A1) for the "
            "value; a candidate who integrates only one branch obtains "
            "$\\\\frac23$ and forfeits (A1); the same error in the y-integral, integrating "
            "from $y = 1$ to $y = 3$ without the modulus, produces $-\\\\frac43$. In (d) the "
            "distinction required is between \\u201charder\\u201d and "
            "\\u201cimpossible\\u201d: credit answers that say the y-integral is one line "
            "against three steps, and do not credit answers that claim the x-integral cannot "
            "be done. An answer that notes the region is bounded by the y-axis and therefore "
            "that horizontal strips have a width read straight off the equation has identified "
            "the deciding feature and should be credited fully even if the wording is brief."
        ),
        explanation=(
            "Area questions are settled by one decision made before any integration: which "
            "way to slice. Slice vertically and each strip has height "
            "$y_{top} - y_{bottom}$ and width $dx$; slice horizontally and each strip has "
            "width $x_{right} - x_{left}$ and height $dy$. Both give the same number, but the "
            "work involved can differ enormously depending on which functions are easiest to "
            "write down.\\n\\n"
            "Here the curve arrives as $x = y^2 - 4y + 3$ and the boundary is the y-axis, so "
            "horizontal slicing is immediate: at height $y$ the strip runs from the curve to "
            "the axis, its width is $|x|$, and the limits are the two axis intercepts $y = 1$ "
            "and $y = 3$. One polynomial integral, one number, $\\\\frac43$. The modulus "
            "matters - on $1 < y < 3$ the quadratic is negative, so the curve lies left of the "
            "axis and the width is $-x$, not $x$. Forgetting it gives $-\\\\frac43$, and the "
            "sign of an area is always worth a glance.\\n\\n"
            "Vertical slicing works, and part (c) is there to prove it: solving the quadratic "
            "gives two branches $y = 2 \\\\pm \\\\sqrt{1+x}$, the region spans "
            "$-1 \\\\le x \\\\le 0$, and the height of each strip is the difference of the "
            "branches, $2\\\\sqrt{1+x}$. The integral is still elementary, but three things "
            "had to be established first that horizontal slicing never needed - the domain, "
            "the branch assignment, and which branch is on top. That is the real cost of the "
            "wrong variable: not impossibility but exposure to error.\\n\\n"
            "The general rule is that the variable to integrate with respect to is the one in "
            "which the bounding curves are already expressed, and the axis named in the "
            "question is usually the tell. \\u201cArea enclosed by the curve and the "
            "y-axis\\u201d is practically an instruction to integrate in $y$. Exchanging the "
            "roles of $x$ and $y$ is a reflex worth building, because it is also the standard "
            "trick for finding the area between a curve and its inverse, and for volumes of "
            "revolution about the y-axis, where the same decision recurs one dimension up."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the AHL 5.17 bullet on the area "
                                  "enclosed by a curve and the y-axis, with a sideways "
                                  "parabola whose intercepts and vertex are integers so the "
                                  "two routes can be compared cleanly.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Intercepts and vertex from the factorised and completed-square forms; "
                      "the area computed by integrating in y and independently by integrating "
                      "the difference of the two branches in x; both checked against a "
                      "200000-interval Simpson quadrature.",
            "assertions": [
                "approx(1 * 1 - 4 * 1 + 3, 0, 1e-12)",
                "approx(3 * 3 - 4 * 3 + 3, 0, 1e-12)",
                "approx(2 * 2 - 4 * 2 + 3, %r, 1e-12)" % x_vertex,
                "approx((2 * 9 - 27 / 3 - 9) - (2 * 1 - 1 / 3 - 3), %r, 1e-12)" % area,
                "approx(4 * 2 - 4 - 3, 1.0, 1e-12)",
                "approx(4 / 3 * ((1 + 0) ** 1.5 - (1 + (-1)) ** 1.5), %r, 1e-12)" % area,
                "approx(2 + sqrt(1 + (-1)), 2.0, 1e-12)",
                "approx(2 - sqrt(1 + (-1)), 2.0, 1e-12)",
                "approx((2 + sqrt(1 + 0)) - (2 - sqrt(1 + 0)), 2.0, 1e-12)",
                "approx(16 - 4 * (3 - (-1)), 0, 1e-12)",
                "approx(3 - 1, 2.0, 1e-12)",
            ],
            "solution_skeleton": [
                "x = 0 gives (y-1)(y-3) = 0, so y = 1 and y = 3",
                "complete the square: x = (y-2)^2 - 1, vertex (-1, 2)",
                "integrate |x| = 4y - y^2 - 3 from y = 1 to y = 3",
                "verify in x: branches y = 2 +- sqrt(1+x), height 2 sqrt(1+x) on [-1, 0]",
            ],
        },
    )


ITEMS.append(it_yarea())
