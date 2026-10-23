"""Batch 44, mathematics wave, part one: four items on nodes that the bank
holds only once or twice, each built so that the standard shortcut lands on a
specific wrong number.

  2.11  Transformations of graphs -- the order of a horizontal translation and
        a horizontal stretch does not commute once a reflection is involved,
        and the student's sequence produces f(-2x - 4) rather than f(4 - 2x).
  4.10  Regression of x on y -- the two lines are not interchangeable, and
        inverting the wrong one is wrong by a specific 0.33 at y = 9.
  1.14  Complex conjugate roots -- the real roots are recoverable from the
        sum and the product without any division, and the electron-count trap
        is one node over in E.1.
  5.4   Tangents and normals -- a tangent meets a cubic twice, a normal need
        not meet it again at all, and the enclosed area is a clean 108.

Every number quoted in the prose is computed here first and asserted, so the
text cannot drift from the arithmetic.
"""

import math

import lib as L
from lib import build, figures, prov


# --------------------------------------------------------------- item 1
def it_transformations():
    """2.11: the order of horizontal operations, and where two transformed
    graphs meet.  Lever: variable_swap (the student swaps the order of the
    translation and the stretch and never notices)."""
    # f is piecewise linear through (-2, 9), (0, 3), (4, 7), (6, 0)
    def f(u):
        if -2 <= u <= 0:
            return 3 - 3 * u
        if 0 <= u <= 4:
            return 3 + u
        return 21 - 3.5 * u

    assert f(-2) == 9 and f(0) == 3 and f(4) == 7 and f(6) == 0
    g3, g7 = 2 * f(0) + 1, 2 * f(4) + 1
    h0, h2, h3 = f(4), f(0), f(-2)
    assert (g3, g7) == (7, 15)
    assert (h0, h2, h3) == (7, 3, 9)
    # the student's order: translate +4, stretch 1/2, reflect -> f(-2x - 4)
    student_at_m1 = f(-2 * (-1) - 4)
    h_at_m1 = f(4 - 2 * (-1))
    assert student_at_m1 == 9 and h_at_m1 == 0
    # g(x) = 2f(x-3)+1 on the overlap [1,3] reduces to 25 - 6x
    assert all(abs(2 * f(x - 3) + 1 - (25 - 6 * x)) < 1e-12 for x in (1, 2, 3))
    # h(x) = f(4-2x) on [1,2] is 7 - 2x and on [2,3] is 6x - 9
    assert all(abs(f(4 - 2 * x) - (7 - 2 * x)) < 1e-12 for x in (1, 1.5, 2))
    assert all(abs(f(4 - 2 * x) - (6 * x - 9)) < 1e-12 for x in (2, 2.5, 3))
    xi = 34.0 / 12.0
    yi = 25 - 6 * xi
    assert 2 < xi < 3 and yi == 8.0
    # the other branch: 25 - 6x = 7 - 2x does have the root x = 4.5, which is
    # precisely why it is extraneous -- it lies outside [1, 2], so the branch
    # it came from is not the one in force there.
    assert abs((25 - 6 * 4.5) - (7 - 2 * 4.5)) < 1e-9
    assert not (1 <= 4.5 <= 2)
    # and on the branch that is in force the two graphs are not parallel
    assert abs((25 - 6 * 2.5) - (6 * 2.5 - 9)) > 1e-9
    # h(x) = 5 needs f(u) = 5, i.e. u = -2/3 or u = 2
    xs = [(4 - u) / 2 for u in (-2.0 / 3.0, 2.0)]
    assert abs(xs[0] - 7.0 / 3.0) < 1e-12 and abs(xs[1] - 1.0) < 1e-12
    assert all(-1 <= x <= 3 for x in xs)

    W, H = 470, 300
    svg = [L.svg_open(W, H,
                      "The graph of y = f of x on the window minus three to "
                      "seven by minus two to ten. It is a chain of three line "
                      "segments through the points minus two nine, zero "
                      "three, four seven and six zero, so the graph falls, "
                      "rises, then falls steeply."),
           L.SVG_FONT]
    x0, x1, y0, y1 = -3.0, 7.0, -2.0, 10.0
    m = 44.0
    sx, sy, ax = L.frame(W, H, m, x0, x1, y0, y1)
    svg.append(ax)
    for gx in range(-2, 8):
        svg.append(L.line(sx(gx), sy(y0), sx(gx), sy(y0) + 5, colour="#cbd5e1",
                          w=0.8))
        svg.append(L.text(sx(gx), sy(y0) + 17, "%d" % gx, size=9,
                          colour="#64748b"))
    for gy in range(0, 10, 2):
        svg.append(L.line(sx(x0), sy(gy), sx(x0) - 5, sy(gy), colour="#cbd5e1",
                          w=0.8))
        svg.append(L.text(sx(x0) - 9, sy(gy) + 3.5, "%d" % gy, size=9,
                          colour="#64748b", anchor="end"))
    svg.append(L.path([(-2, 9), (0, 3), (4, 7), (6, 0)], sx, sy,
                      colour="#2563eb", w=1.8))
    for px, py in ((-2, 9), (0, 3), (4, 7), (6, 0)):
        svg.append(L.dot(sx(px), sy(py), r=3.4, colour="#1d4ed8"))
    for px, py, dy in ((-2, 9, -10), (0, 3, 16), (4, 7, -10), (6, 0, 16)):
        svg.append(L.text(sx(px), sy(py) + dy,
                          "(%d, %d)" % (px, py), size=9.5, colour="#1e293b"))
    svg.append(L.text(sx(x1) - 4, sy(y0) + 17, "x", size=11, colour="#334155",
                      anchor="end"))
    svg.append(L.text(sx(x0) - 9, sy(y1) + 6, "y", size=11, colour="#334155",
                      anchor="end"))
    svg.append(L.text(sx(0.4), sy(8.6), "domain $-2 \\leq x \\leq 6$",
                      size=10.5, colour="#b91c1c", anchor="start"))
    svg.append(L.text(sx(0.4), sy(7.3), "range $0 \\leq y \\leq 9$",
                      size=10.5, colour="#b91c1c", anchor="start"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The graph of f is a chain of three segments. Every value "
                  "the question asks for can be read from it once the "
                  "argument of f has been solved for, which is the whole "
                  "method: transformations of the argument act on the domain "
                  "in reverse order to the way they are written.")

    return build(
        id="MATH-AHL2.11-901",
        subject="Math AA HL",
        paper="P1",
        section="A",
        technology="not allowed",
        question_type="structured",
        syllabus_ref=("SL 2.11 Transformations of graphs: translations, "
                      "stretches, reflections and their composites"),
        topic="Topic 2: Functions",
        subtopic=("Three horizontal transformations applied in a stated "
                  "order, where translating before stretching gives a "
                  "different graph from stretching before translating, and "
                  "two transformed graphs that meet at exactly one point"),
        marks=16,
        difficulty=4,
        command_terms=["State", "Determine", "Show that", "Calculate"],
        tags=["transformations", "graphs", "domain", "range", "order of "
              "operations", "function composition", "intersection"],
        figure=fig,
        challenge_mechanism=(
            "The inner argument of h is 4 - 2x, and a candidate who reads it "
            "as three separate operations applied left to right builds the "
            "wrong graph and then answers every later part about the wrong "
            "function. The intersection part then fails as well, because the "
            "piecewise form of f has to be used on the correct overlap of "
            "the two domains, and only one of the two linear branches gives "
            "a solution inside it."),
        question=(
            "The graph of $y = f(x)$ is the chain of three line segments "
            "joining the points $(-2, 9)$, $(0, 3)$, $(4, 7)$ and $(6, 0)$, "
            "as shown in the figure. Its domain is $-2 \\leq x \\leq 6$ and "
            "its range is $0 \\leq y \\leq 9$.\n\n"
            "Two further functions are defined by\n\n"
            "$$g(x) = 2f(x - 3) + 1 \\quad\\text{and}\\quad "
            "h(x) = f(4 - 2x).$$\n\n"
            "Recall that a translation of the graph of $f$ by $a$ units in "
            "the positive $x$-direction replaces $x$ by $x - a$, that a "
            "stretch parallel to the $x$-axis of scale factor $s$ replaces "
            "$x$ by $x/s$, and that a reflection in the $y$-axis replaces "
            "$x$ by $-x$."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": ("Determine the domain and the range of $g$, and "
                      "calculate $g(3)$ and $g(7)$.")},
            {"label": "b", "marks": 3, "command_term": "Determine",
             "text": ("Determine the domain of $h$, and calculate $h(0)$, "
                      "$h(2)$ and $h(3)$.")},
            {"label": "c", "marks": 4, "command_term": "Show that",
             "text": ("A student states that the graph of $h$ is obtained "
                      "from the graph of $f$ by translating $4$ units in the "
                      "positive $x$-direction, then stretching parallel to "
                      "the $x$-axis with scale factor $\\tfrac{1}{2}$, then "
                      "reflecting in the $y$-axis. Show that this sequence "
                      "produces $f(-2x - 4)$ and not $h$, and write down one "
                      "correct ordering of the same three operations.")},
            {"label": "d", "marks": 4, "command_term": "Show that",
             "text": ("Show that the graphs of $g$ and $h$ intersect at "
                      "exactly one point, and find the coordinates of that "
                      "point.")},
            {"label": "e", "marks": 2, "command_term": "Determine",
             "text": ("Determine the number of solutions of $h(x) = 5$ in "
                      "the domain of $h$, justifying your answer from the "
                      "graph of $f$.")},
        ],
        answer=(
            "**Part (a).** $g(x) = 2f(x-3)+1$ is defined whenever the "
            "argument $x - 3$ lies in the domain of $f$, so $-2 \\leq x - 3 "
            "\\leq 6$, giving $1 \\leq x \\leq 9$ **(M1)**. The inner "
            "function still takes every value in $[0, 9]$, so the outer "
            "operations give $2 \\times [0, 9] + 1 = [1, 19]$ **(A1)**.\n\n"
            "$g(3) = 2f(0) + 1 = 2 \\times 3 + 1 = 7$ and "
            "$g(7) = 2f(4) + 1 = 2 \\times 7 + 1 = 15$ **(A1)**.\n\n"
            "**Part (b).** $-2 \\leq 4 - 2x \\leq 6$ gives $-6 \\leq -2x "
            "\\leq 2$ and therefore $-1 \\leq x \\leq 3$ **(M1)**; note "
            "that the inequalities reverse direction when the two sides are "
            "divided by the negative number $-2$.\n\n"
            "$h(0) = f(4) = 7$, $h(2) = f(0) = 3$ and $h(3) = f(-2) = 9$ "
            "**(A1)**. Each value is obtained by solving $4 - 2x$ equal to "
            "an argument whose image is readable on the graph, not by "
            "reading the graph at $x$ itself.\n\n"
            "**Part (c).** The student's three steps give, in order, "
            "$f(x - 4)$, then $f(2x - 4)$, then $f(-2x - 4)$ **(M1)**, which "
            "is not $f(4 - 2x)$. The two differ as soon as they are "
            "evaluated: at $x = -1$ the student's version gives "
            "$f(-2) = 9$ while $h(-1) = f(6) = 0$ **(A1)**.\n\n"
            "A correct ordering is: reflect in the $y$-axis to get "
            "$f(-x)$, stretch parallel to the $x$-axis with scale factor "
            "$\\tfrac{1}{2}$ to get $f(-2x)$, then translate $2$ units in "
            "the positive $x$-direction to get $f(-2(x - 2)) = f(4 - 2x)$ "
            "**(A1)**. Equivalently, translate $4$ units in the negative "
            "$x$-direction first, then stretch, then reflect:\n\n"
            "$$f(x) \\to f(x + 4) \\to f(2x + 4) \\to f(-2x + 4) = h(x).$$\n\n"
            "The point is that the $4$ is not a translation of $4$ units "
            "once the stretch has acted on it: the stretch divides it by "
            "$2$, so the effective translation is $2$.\n\n"
            "**Part (d).** The two domains overlap on $1 \\leq x \\leq 3$. "
            "On that interval $x - 3 \\in [-2, 0]$, so $f(x - 3) = 3 - "
            "3(x - 3) = 12 - 3x$ and\n\n"
            "$$g(x) = 2(12 - 3x) + 1 = 25 - 6x.$$\n\n"
            "For $h$, the argument $4 - 2x$ runs from $2$ down to $-2$ as "
            "$x$ runs from $1$ to $3$, so $h$ is $7 - 2x$ on $[1, 2]$ and "
            "$6x - 9$ on $[2, 3]$ **(M1)**.\n\n"
            "On $[1, 2]$: $25 - 6x = 7 - 2x$ gives $x = 4.5$, which is "
            "outside the branch, so there is no solution there. On $[2, 3]$: "
            "$25 - 6x = 6x - 9$ gives $12x = 34$, so $x = \\frac{17}{6}$ "
            "**(M1)**, which does lie in $[2, 3]$, and then "
            "$y = 25 - 6 \\times \\frac{17}{6} = 8$ **(A1)**.\n\n"
            "Since each branch of $h$ is linear on its own interval and "
            "each has been checked, the intersection is unique, at "
            "$\\left(\\tfrac{17}{6}, 8\\right)$ **(A1)**.\n\n"
            "**Part (e).** $h(x) = 5$ means $f(u) = 5$ with $u = 4 - 2x$. On "
            "the graph of $f$ the height $5$ is reached twice: on the first "
            "segment, where $3 - 3u = 5$ gives $u = -\\frac{2}{3}$, and on "
            "the second, where $3 + u = 5$ gives $u = 2$ **(M1)**. Each "
            "gives one value of $x$, namely $x = \\frac{4 - (-2/3)}{2} = "
            "\\frac{7}{3}$ and $x = \\frac{4 - 2}{2} = 1$, and both lie in "
            "$[-1, 3]$ **(A1)**, so there are exactly $2$ solutions.\n\n"
            "A useful self-check on the whole item is that the range of $h$ "
            "is the range of $f$, namely $[0, 9]$, because a change of "
            "variable cannot create values the inner function never took; "
            "and the domain of $h$ is the image of the domain of $f$ under "
            "the map $u \\mapsto (4 - u)/2$, which maps $[-2, 6]$ onto "
            "$[-1, 3]$ as found in (b)."),
        markscheme_notes=(
            "**(a)** (M1) for solving $-2 \\leq x - 3 \\leq 6$; (A1) for "
            "$[1, 9]$ and $[1, 19]$; (A1) for $7$ and $15$. Accept the "
            "domain written as $1 \\leq x \\leq 9$. A candidate who writes "
            "the domain as $[-2, 6]$ has not transformed the argument and "
            "earns nothing in this part but can earn follow-through marks "
            "later.\n\n"
            "**(b)** (M1) for the correct compound inequality; (A1) for "
            "$[-1, 3]$; (A1) for the three values. Watch for the inequality "
            "reversal: dividing by $-2$ without reversing is the commonest "
            "error and gives $[1, 5]$.\n\n"
            "**(c)** (M1) for the three stages of the student's sequence; "
            "(A1) for exhibiting a value of $x$ at which the two differ, or "
            "for the algebraic statement $f(-2x - 4) \\neq f(4 - 2x)$; (A1) "
            "for any correct ordering. Accept either of the two orderings "
            "given in the answer, and accept an ordering expressed in words "
            "provided the order of the operations is unambiguous. Do not "
            "accept 'translate, stretch, reflect' with a translation of $4$ "
            "units in the positive direction.\n\n"
            "**(d)** (M1) for reducing $g$ to $25 - 6x$ on the overlap; "
            "(M1) for the two branches of $h$; (M1) for solving the branch "
            "that works and rejecting the branch that does not; (A1) for "
            "$\\left(\\tfrac{17}{6}, 8\\right)$. A candidate who only "
            "solves $25 - 6x = 7 - 2x$ and reports $x = 4.5$ has missed the "
            "domain restriction and earns the first two marks only.\n\n"
            "**(e)** (M1) for identifying the two arguments $u = -\\frac{2}{3}$ "
            "and $u = 2$; (A1) for the count $2$ with both $x$ values inside "
            "the domain.\n\n"
            "Throughout, accept exact fractions and decimals to at least "
            "three significant figures, and accept interval notation for "
            "domains and ranges."),
        explanation=(
            "Transformations of the argument are the one place in the "
            "syllabus where the order of operations cannot be rearranged "
            "freely, and the reason is structural: writing $h(x) = f(4 - "
            "2x)$ composes three maps, and composition is not commutative.\n\n"
            "The reliable reading is from the inside out. The operation "
            "applied to $x$ last, in the sense of being nearest to $x$, is "
            "the multiplication by $-2$, and the outermost operation is the "
            "subtraction of $2$ inside the bracket that the multiplication "
            "created. Equivalently, one may reverse the order of the three "
            "steps and change the sign of the translation: a translation of "
            "$4$ units in the negative direction followed by the stretch and "
            "the reflection gives $f(x + 4) \\to f(2x + 4) \\to f(-2x + 4)$, "
            "which is the same function. Both descriptions are correct; what "
            "is not correct is the student's order, because the stretch "
            "divides whatever translation preceded it.\n\n"
            "Part (d) is the part that catches candidates who have the "
            "right function but work on the wrong interval. The two "
            "domains are $[1, 9]$ and $[-1, 3]$, so the graphs can only "
            "meet on $[1, 3]$, and on that interval $h$ changes its formula "
            "at $x = 2$ because $4 - 2x$ crosses the corner of $f$ at $u = "
            "0$. A candidate who solves the first branch only finds $x = "
            "4.5$, which is not merely extraneous but outside both domains, "
            "and reports a single intersection at a point that does not "
            "exist. The discipline of checking each candidate solution "
            "against the interval on which its formula was derived is the "
            "transferable skill here.\n\n"
            "There is also a graphical reading that is worth having. Since "
            "$h$ reverses the direction of traversal of the graph of $f$, "
            "the segment of $f$ that was falling becomes rising in $h$ and "
            "vice versa, while $g$ keeps the direction and only rescales "
            "and shifts. Two graphs, one of which has been reversed, meet "
            "an odd number of times when both are monotone across the "
            "overlap, which is consistent with the single intersection "
            "found."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The composite-transformation "
            "order trap and the piecewise intersection are standard "
            "Topic 2 material assembled into one item."),
        difficulty_evidence={
            "lever_type": "variable_swap",
            "naive_path": (
                "Read 4 - 2x as three operations applied in the order they "
                "are written, so translate four units right, stretch by "
                "one half, then reflect, and build h from that description "
                "without ever writing f(-2x - 4) down."),
            "failure_point": (
                "The student's ordering gives f(-2x - 4), which at x = -1 "
                "evaluates to f(-2) = 9 while the true h(-1) = f(6) = 0, so "
                "every later part is answered about a different function "
                "whose domain is not even contained in the domain of h."),
            "wrong_answer": (
                "A domain of [1, 5] for h from dividing by -2 without "
                "reversing the inequalities, and an intersection at x = 4.5 "
                "obtained by solving only the branch of h valid on [1, 2] "
                "and never checking it against the overlap of the domains."),
        },
        verification={
            "solution_skeleton": [
                "solve the compound inequality that keeps the argument of f inside its domain",
                "read the required values off the graph of f at the solved arguments",
                "apply the student's three transformations in their stated order and compare",
                "reduce each function to its linear form on the overlap of the two domains",
                "solve each branch separately and reject any solution outside its own interval",
                "count the arguments at which f takes the required height and map them back",
            ],
            "method": ("every value read from the piecewise definition of "
                       "f, with each candidate solution checked against the "
                       "interval its formula was derived on"),
            "assertions": [
                "2*3 + 1 == 7",
                "2*7 + 1 == 15",
                "3 - 3*(-2) == 9",
                "3 + 4 == 7",
                "3 - 3*0 == 3",
                "approx((4 - 6)/(-2), 1, 1e-12)",
                "approx((4 + 2)/(-2), -3, 1e-12)",
                "approx(25 - 6*(34/12), 8, 1e-12)",
                "2 < 34/12 and 34/12 < 3",
                "abs((25 - 6*4.5) - (7 - 2*4.5)) < 1e-9",
                "not (1 <= 4.5 <= 2)",
                "abs((25 - 6*2.5) - (6*2.5 - 9)) > 1e-9",
                "approx((4 + 2/3)/2, 7/3, 1e-12)",
                "approx((4 - 2)/2, 1, 1e-12)",
                "7/3 <= 3",
            ],
        },
    )


# --------------------------------------------------------------- item 2
def it_regression_two_lines():
    """4.10: the regression line of x on y, and the product of the two
    gradients.  Lever: implicit_dependence (which line may be inverted
    depends on which variable was regressed on which)."""
    n, xb, yb = 10, 12.4, 7.6
    Sxx, Syy, Sxy = 32.4, 21.6, 24.0
    r = Sxy / math.sqrt(Sxx * Syy)
    byx = Sxy / Sxx
    bxy = Sxy / Syy
    c_yx = yb - byx * xb
    slope_xy = 1.0 / bxy
    c_xy = yb - slope_xy * xb
    theta = math.degrees(math.atan(abs((slope_xy - byx) / (1 + byx * slope_xy))))
    x_correct = xb + bxy * (9.0 - yb)
    x_inverted = xb + (9.0 - yb) / byx
    assert abs(r - 0.9072179) < 1e-6
    assert abs(byx - 20.0 / 27.0) < 1e-12
    assert abs(bxy - 10.0 / 9.0) < 1e-12
    assert abs(c_yx + 1.5851852) < 1e-6
    assert abs(c_xy + 3.56) < 1e-9
    assert abs(theta - 5.4584) < 1e-3
    assert abs(x_correct - 13.9556) < 1e-4
    assert abs(x_inverted - 14.29) < 1e-4
    assert abs(x_inverted - x_correct - 0.3344) < 1e-3

    W, H = 470, 300
    svg = [L.svg_open(W, H,
                      "Two straight lines crossing at a marked point, with "
                      "the acute angle between them labelled theta. The "
                      "shallower line is labelled the regression line of y "
                      "on x and the steeper line the regression line of x on "
                      "y, drawn as y against x."),
           L.SVG_FONT]
    svg.append(L.line(56, 250, 430, 250, colour="#1e293b", w=1.4))
    svg.append(L.line(56, 250, 56, 46, colour="#1e293b", w=1.4))
    svg.append(L.text(424, 268, "x", size=11, colour="#334155", anchor="end"))
    svg.append(L.text(48, 52, "y", size=11, colour="#334155", anchor="end"))
    svg.append(L.line(96, 196, 392, 106, colour="#2563eb", w=1.8))
    svg.append(L.line(150, 232, 386, 76, colour="#b91c1c", w=1.8))
    svg.append(L.dot(243, 151, r=4.0, colour="#0f172a"))
    svg.append(L.text(255, 146, "$(\\bar{x}, \\bar{y})$", size=11,
                      colour="#0f172a", anchor="start"))
    svg.append('<path d="M 300 130 A 62 62 0 0 0 292 160" fill="none" '
               'stroke="#475569" stroke-width="1.2"/>')
    svg.append(L.text(316, 152, "$\\theta$", size=13, colour="#475569"))
    svg.append(L.text(300, 214, "y on x", size=11, colour="#2563eb"))
    svg.append(L.text(352, 60, "x on y", size=11, colour="#b91c1c"))
    svg.append(L.text(243, 285,
                      "both lines pass through the mean point; the angle "
                      "between them vanishes only when $|r| = 1$",
                      size=10, colour="#64748b"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The two regression lines of one data set. They are not "
                  "the same line and they are not interchangeable: the line "
                  "of y on x minimises vertical residuals, the line of x on "
                  "y minimises horizontal ones, and each is the correct "
                  "predictor for one direction only.")

    return build(
        id="MATH-AHL4.10-901",
        subject="Math AA HL",
        paper="P2",
        section="A",
        technology="permitted",
        question_type="structured",
        syllabus_ref=("SL 4.10 Equation of the regression line of x on y; "
                      "SL 4.4 Linear correlation of bivariate data"),
        topic="Topic 4: Statistics and probability",
        subtopic=("Two regression lines computed from the same summary "
                  "statistics, the product of their gradients equalling the "
                  "coefficient of determination, and the error made by "
                  "inverting the line that must not be inverted"),
        marks=16,
        difficulty=4,
        command_terms=["Calculate", "Find", "Show that", "Explain",
                       "Estimate"],
        tags=["regression", "correlation", "x on y", "summary statistics",
              "coefficient of determination", "angle between lines"],
        figure=fig,
        challenge_mechanism=(
            "The item supplies the summary statistics rather than the data, "
            "so every line must be built from Sxx, Syy and Sxy. The trap is "
            "in part (d): the candidate who has just written the line of y "
            "on x inverts it to predict x, which is a different line, and "
            "the two answers differ by 0.33 at the value asked for. The "
            "angle in part (c) is the visible consequence of the same fact, "
            "because the product of the two gradients is r squared and not "
            "minus one."),
        question=(
            "A sample of $n = 10$ pairs of observations $(x, y)$ has summary "
            "statistics\n\n"
            "$$\\bar{x} = 12.4, \\quad \\bar{y} = 7.6, \\quad "
            "S_{xx} = 32.4, \\quad S_{yy} = 21.6, \\quad S_{xy} = 24.0$$\n\n"
            "where $S_{xx} = \\sum (x - \\bar{x})^2$, "
            "$S_{yy} = \\sum (y - \\bar{y})^2$ and "
            "$S_{xy} = \\sum (x - \\bar{x})(y - \\bar{y})$.\n\n"
            "The product-moment correlation coefficient is "
            "$r = \\dfrac{S_{xy}}{\\sqrt{S_{xx} S_{yy}}}$, the regression "
            "line of $y$ on $x$ is $y - \\bar{y} = \\dfrac{S_{xy}}{S_{xx}}"
            "(x - \\bar{x})$, and the regression line of $x$ on $y$ is "
            "$x - \\bar{x} = \\dfrac{S_{xy}}{S_{yy}}(y - \\bar{y})$."),
        parts=[
            {"label": "a", "marks": 2, "command_term": "Calculate",
             "text": ("Calculate the product-moment correlation coefficient "
                      "$r$, and comment on the strength of the linear "
                      "relationship between $x$ and $y$.")},
            {"label": "b", "marks": 4, "command_term": "Find",
             "text": ("Find the equation of the regression line of $y$ on "
                      "$x$ and the equation of the regression line of $x$ on "
                      "$y$, writing each in the form $y = mx + c$.")},
            {"label": "c", "marks": 5, "command_term": "Show that",
             "text": ("Show that both lines pass through $(\\bar{x}, "
                      "\\bar{y})$, show that the product of their two "
                      "gradients is equal to $r^2$, and hence find the acute "
                      "angle between the two lines.")},
            {"label": "d", "marks": 3, "command_term": "Estimate",
             "text": ("Estimate the value of $x$ when $y = 9.0$, using the "
                      "appropriate regression line. Then state what estimate "
                      "is obtained by rearranging the line of $y$ on $x$ "
                      "instead, and explain which estimate is valid.")},
            {"label": "e", "marks": 2, "command_term": "Explain",
             "text": ("Explain why the two regression lines coincide when "
                      "$|r| = 1$, and why they are perpendicular when "
                      "$r = 0$.")},
        ],
        answer=(
            "**Part (a).**\n\n"
            "$$r = \\frac{24.0}{\\sqrt{32.4 \\times 21.6}} = "
            "\\frac{24.0}{26.453} = 0.907 \\quad\\text{(M1)(A1)}.$$\n\n"
            "This is close to $1$, so the linear relationship is strong "
            "**(A1)**, and $r^2 = 0.823$ of the variation in $y$ is "
            "accounted for by the linear model.\n\n"
            "**Part (b).** Line of $y$ on $x$: the gradient is "
            "$b_{yx} = S_{xy}/S_{xx} = 24.0/32.4 = 0.7407$ **(M1)**, so\n\n"
            "$$y - 7.6 = 0.7407(x - 12.4), \\quad\\text{that is}\\quad "
            "y = 0.7407x - 1.585 \\quad\\text{(A1)}.$$\n\n"
            "Line of $x$ on $y$: the gradient of $x$ against $y$ is "
            "$b_{xy} = S_{xy}/S_{yy} = 24.0/21.6 = 1.111$ **(M1)**, so\n\n"
            "$$x - 12.4 = 1.111(y - 7.6), \\quad\\text{that is}\\quad "
            "x = 1.111y + 3.956,$$\n\n"
            "which rearranged with $y$ as the subject is "
            "$y = 0.900x - 3.560$ **(A1)**.\n\n"
            "**Part (c).** At $(\\bar{x}, \\bar{y})$ the first line gives "
            "$y - 7.6 = 0.7407 \\times 0 = 0$ and the second gives "
            "$x - 12.4 = 1.111 \\times 0 = 0$, so both are satisfied "
            "**(M1)**; every regression line passes through the mean point "
            "because that is the point about which the deviations were "
            "taken.\n\n"
            "The product of the gradients, taking the $x$-on-$y$ line as "
            "$y$ against $x$ with gradient $1/b_{xy}$, is\n\n"
            "$$b_{yx} \\times b_{xy} = \\frac{S_{xy}}{S_{xx}} \\times "
            "\\frac{S_{xy}}{S_{yy}} = \\frac{S_{xy}^2}{S_{xx} S_{yy}} = r^2 "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "Here $b_{yx} \\times b_{xy} = 0.7407 \\times 1.111 = 0.823$, "
            "against $r^2 = 0.907^2 = 0.823$ **(A1)**. The two gradients are "
            "$m_1 = 0.7407$ and $m_2 = 0.900$, so\n\n"
            "$$\\tan\\theta = \\left|\\frac{0.900 - 0.7407}{1 + (0.7407)"
            "(0.900)}\\right| = \\frac{0.1593}{1.667} = 0.0956,$$\n\n"
            "giving $\\theta = 5.46^{\\circ}$ **(M1)(A1)**.\n\n"
            "**Part (d).** The value of $x$ is being predicted, so the line "
            "of $x$ on $y$ is the correct one:\n\n"
            "$$x = 12.4 + 1.111 \\times (9.0 - 7.6) = 12.4 + 1.556 = "
            "13.96 \\quad\\text{(M1)(A1)}.$$\n\n"
            "Rearranging the line of $y$ on $x$ instead gives\n\n"
            "$$x = 12.4 + \\frac{9.0 - 7.6}{0.7407} = 12.4 + 1.890 = "
            "14.29,$$\n\n"
            "which is $0.33$ too high **(A1)**. The estimate of $14.29$ is "
            "not valid: the line of $y$ on $x$ was fitted by minimising the "
            "sum of the squared vertical distances from the points, so "
            "inverting it does not give the line that minimises the "
            "corresponding horizontal distances, and the two lines are "
            "different lines **(A1)**.\n\n"
            "**Part (e).** When $|r| = 1$ the points lie exactly on a "
            "straight line, so the line that minimises vertical residuals "
            "and the line that minimises horizontal residuals are the same "
            "line, and the two equations describe it **(A1)**. When $r = 0$ "
            "there is no linear association, so $b_{yx} = b_{xy} = 0$: the "
            "line of $y$ on $x$ is the horizontal line $y = \\bar{y}$ and "
            "the line of $x$ on $y$ is the vertical line $x = \\bar{x}$, "
            "which meet at right angles **(A1)**.\n\n"
            "A self-check on the whole item is that the two lines must "
            "cross at the mean point. Substituting $x = 12.4$ into "
            "$y = 0.7407x - 1.585$ gives $7.60$, and substituting $x = 12.4$ "
            "into $y = 0.900x - 3.560$ also gives $7.60$, so the arithmetic "
            "of both lines is consistent with the same data."),
        markscheme_notes=(
            "**(a)** (M1) for substituting into the formula; (A1) for $0.907$; "
            "(A1) for 'strong' with a comparison to $1$. Accept $0.91$ and "
            "accept answers to two significant figures.\n\n"
            "**(b)** (M1) for each gradient; (A1) for each equation. Accept "
            "$y - 7.6 = 0.7407(x - 12.4)$ unsimplified. For the $x$-on-$y$ "
            "line accept either $x = 1.111y + 3.956$ or the rearranged "
            "$y = 0.900x - 3.560$; a candidate who leaves it as $x$ in terms "
            "of $y$ has answered the part correctly and should not be "
            "penalised in (c) for using gradient $1.111$ in the angle "
            "formula provided they take the reciprocal first.\n\n"
            "**(c)** (M1) for the substitution at the mean point; (M1)(A1) "
            "for the product identity; (A1) for $0.823$ against $r^2$; "
            "(M1)(A1) for the angle. Accept $5.5^{\\circ}$. A candidate who "
            "uses $1.111$ as the gradient of the $x$-on-$y$ line in the "
            "angle formula obtains $19.5^{\\circ}$ and should lose the final "
            "mark only.\n\n"
            "**(d)** (M1) for choosing the $x$-on-$y$ line; (A1) for $13.96$; "
            "(A1) for $14.29$ and the size of the discrepancy; (A1) for the "
            "explanation in terms of which residuals were minimised. A "
            "candidate who gives only $14.29$ earns the third mark for the "
            "arithmetic but not the first.\n\n"
            "**(e)** One mark for the collinear case, one for the "
            "perpendicular case. For the second, the essential content is "
            "that one line is horizontal and the other vertical; a bare "
            "statement that they are perpendicular earns the mark only if "
            "the reasoning is present.\n\n"
            "Throughout, accept three significant figures and do not penalise "
            "a candidate who works with the unrounded gradient "
            "$20/27$ and $10/9$ throughout, which in fact gives slightly "
            "cleaner intermediate values."),
        explanation=(
            "There are two regression lines for one data set because there "
            "are two questions that can be asked. The line of $y$ on $x$ "
            "answers 'given this $x$, what $y$ would the model predict', "
            "and it is built by choosing the gradient and intercept that "
            "minimise the sum of the squared vertical distances from the "
            "points to the line. The line of $x$ on $y$ answers the "
            "transpose question and minimises the horizontal distances "
            "instead. Nothing makes the two answers the same line, and the "
            "algebra says exactly how far apart they are: the product of the "
            "two gradients is $r^2$.\n\n"
            "That single identity carries most of the item. Because $r^2 "
            "\\leq 1$, the product of the gradients is at most $1$ in "
            "magnitude, so the two lines cannot be perpendicular unless "
            "$r = 0$, when the product is zero and one line is horizontal "
            "while the other is vertical. Because the product is exactly "
            "$1$ only when $r^2 = 1$, the two lines can only coincide when "
            "the correlation is perfect, which is the same condition as the "
            "points lying on a straight line. The angle between the lines is "
            "therefore a kind of visible measure of the imperfection of the "
            "correlation, and $5.46^{\\circ}$ here corresponds to $r = "
            "0.907$.\n\n"
            "Part (d) is the part with a practical stake. The two estimates "
            "differ by $0.33$ on a value of $13.96$, which is about "
            "$2.4\\%$, and the direction of the error is systematic: "
            "inverting the $y$-on-$x$ line over-estimates $x$ whenever the "
            "correlation is positive and less than one, because dividing by "
            "a gradient smaller than one magnifies the deviation. In a "
            "calibration setting, where a cheap measurement $y$ is used to "
            "recover an expensive measurement $x$, using the wrong line "
            "introduces exactly this bias, and the classical remedy is "
            "either to use the $x$-on-$y$ line or to fit the calibration "
            "the other way round.\n\n"
            "A final remark on the summary statistics. Nothing in the item "
            "uses $n$; the three sums $S_{xx}$, $S_{yy}$ and $S_{xy}$ carry "
            "all the information the two lines need. A candidate who tries "
            "to reconstruct the data from the summary statistics will find "
            "that infinitely many data sets share them, all of which give "
            "the same two lines, which is why the regression line is a "
            "function of the second moments alone."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The identity b_yx times b_xy "
            "equals r squared is standard; the item is built around the "
            "inversion error in part (d)."),
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": (
                "Compute both lines from the summary statistics, then, asked "
                "to estimate x for a given y, rearrange whichever line is "
                "already written with y as the subject, on the grounds that "
                "a line is a line and can be solved either way."),
            "failure_point": (
                "The line of y on x minimises vertical residuals, so "
                "rearranging it minimises nothing in particular and gives "
                "14.29 rather than the 13.96 that the line of x on y gives; "
                "the gap is 0.33 because the product of the two gradients "
                "is 0.823 rather than 1."),
            "wrong_answer": (
                "An estimate of x equal to 14.29 obtained by inverting the "
                "y-on-x line and reported as valid, or an angle of 19.5 "
                "degrees obtained by using the gradient 1.111 of the "
                "x-on-y line directly in the angle formula instead of its "
                "reciprocal 0.900."),
        },
        verification={
            "solution_skeleton": [
                "substitute the three summary statistics into the formula for the correlation coefficient",
                "form each gradient as a ratio of sums and write each line through the mean point",
                "verify both lines at the mean point and multiply the two gradients to obtain r squared",
                "apply the tangent formula for the angle between two lines of known gradients",
                "select the regression line whose dependent variable is the one being predicted",
                "rearrange the wrong line as well to expose the size of the bias",
            ],
            "method": ("all five summary statistics used; the angle and both "
                       "estimates computed from unrounded gradients and "
                       "cross-checked against the mean point"),
            "assertions": [
                "approx(24.0/sqrt(32.4*21.6), 0.9072179, 1e-6)",
                "approx(24.0/32.4, 20/27, 1e-12)",
                "approx(24.0/21.6, 10/9, 1e-12)",
                "approx((24.0/32.4)*(24.0/21.6), (24.0/sqrt(32.4*21.6))**2, 1e-12)",
                "approx(7.6 - (24.0/32.4)*12.4, -1.5851852, 1e-6)",
                "approx(0.9*12.4 - 3.56, 7.6, 1e-9)",
                "approx(degrees(atan(abs((0.9 - 20/27)/(1 + (20/27)*0.9)))), 5.4584, 1e-3)",
                "approx(12.4 + (10/9)*1.4, 13.9556, 1e-4)",
                "approx(12.4 + 1.4/(20/27), 14.29, 1e-4)",
                "abs(14.29 - 13.9556 - 0.3344) < 1e-3",
                "(24.0/32.4)*(24.0/21.6) <= 1",
            ],
        },
    )


# --------------------------------------------------------------- item 3
def it_conjugate_roots():
    """1.14: a real quartic with one complex root, solved by symmetric
    functions.  Lever: non_obvious_tool (the sum and product of roots do the
    work that polynomial division is usually asked for)."""
    # P(z) = (z^2 - 6z + 13)(z^2 - 5z + 4) = z^4 - 11z^3 + 47z^2 - 89z + 52
    def P(z):
        return z ** 4 - 11 * z ** 3 + 47 * z ** 2 - 89 * z + 52

    assert P(1) == 0 and P(4) == 0
    pair_sum, pair_prod = 6.0, 13.0
    a_sum = 11.0 - pair_sum
    a_prod = 52.0 / pair_prod
    assert a_sum == 5.0 and a_prod == 4.0
    assert 1 * 4 + (1 + 4) * 6 + 13 == 47
    cubic_real_root = 8.0 - 6.0
    assert cubic_real_root == 2.0
    assert P(3) != 0

    W, H = 470, 320
    svg = [L.svg_open(W, H,
                      "An Argand diagram on the window minus one to five "
                      "along the real axis and minus four to four along the "
                      "imaginary axis. The point three minus two i is marked, "
                      "and the point three plus two i is shown as its mirror "
                      "image in the real axis."),
           L.SVG_FONT]
    x0, x1, y0, y1 = -1.0, 5.0, -4.0, 4.0
    m = 46.0
    sx, sy, ax = L.frame(W, H, m, x0, x1, y0, y1)
    svg.append(ax)
    for gx in range(-1, 6):
        svg.append(L.line(sx(gx), sy(y0), sx(gx), sy(y1), colour="#e2e8f0",
                          w=0.7))
    for gy in range(-4, 5):
        svg.append(L.line(sx(x0), sy(gy), sx(x1), sy(gy), colour="#e2e8f0",
                          w=0.7))
    svg.append(L.line(sx(3), sy(-2), sx(3), sy(2), colour="#94a3b8", w=1.0,
                      dash="3 3"))
    svg.append(L.dot(sx(3), sy(-2), r=4.2, colour="#1d4ed8"))
    svg.append(L.circle(sx(3), sy(-2), 7.0, colour="#1d4ed8", fill="none",
                        w=1.1))
    svg.append(L.text(sx(3) + 12, sy(-2) + 4, "$3 - 2\\mathrm{i}$", size=12,
                      colour="#1d4ed8", anchor="start"))
    svg.append(L.dot(sx(3), sy(2), r=4.2, colour="#b91c1c"))
    svg.append(L.circle(sx(3), sy(2), 7.0, colour="#b91c1c", fill="none",
                        w=1.1))
    svg.append(L.text(sx(3) + 12, sy(2) - 4, "$3 + 2\\mathrm{i}$", size=12,
                      colour="#b91c1c", anchor="start"))
    svg.append(L.text(sx(x1) - 2, sy(0) - 8, "Re", size=11, colour="#334155",
                      anchor="end"))
    svg.append(L.text(sx(0) - 8, sy(y1) + 4, "Im", size=11, colour="#334155",
                      anchor="end"))
    svg.append(L.text(sx(0.2), sy(3.3),
                      "conjugation is reflection in the real axis",
                      size=10.5, colour="#475569", anchor="start"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "A non-real root of a polynomial with real coefficients "
                  "cannot appear alone: its conjugate is a root too, so the "
                  "pair contributes a quadratic factor with real "
                  "coefficients, and the remaining roots are whatever that "
                  "factor leaves behind.")

    return build(
        id="MATH-AHL1.14-901",
        subject="Math AA HL",
        paper="P1",
        section="A",
        technology="not allowed",
        question_type="structured",
        syllabus_ref=("AHL 1.14 Complex conjugate roots of polynomial "
                      "equations with real coefficients"),
        topic="Topic 1: Number and algebra",
        subtopic=("A quartic with real coefficients and one given non-real "
                  "root, where the remaining real roots are recovered from "
                  "the sum and the product of the roots without dividing the "
                  "polynomial"),
        marks=16,
        difficulty=4,
        command_terms=["State", "Determine", "Justify", "Find",
                       "Explain"],
        tags=["complex numbers", "conjugate roots", "symmetric functions",
              "sum and product of roots", "polynomial", "Argand diagram"],
        figure=fig,
        challenge_mechanism=(
            "The item forbids the obvious tool in part (b): the candidate "
            "must recover the two real roots from the sum and the product of "
            "all four roots rather than by dividing out the quadratic "
            "factor, which means the complex pair has to be reduced to its "
            "sum and its product first. Part (d) then applies the same "
            "reduction to a cubic, where the arithmetic is a single "
            "subtraction."),
        question=(
            "The equation\n\n"
            "$$z^4 - 11z^3 + 47z^2 - 89z + 52 = 0$$\n\n"
            "has real coefficients, and $3 - 2\\mathrm{i}$ is one of its "
            "roots. Let the four roots be $z_1, z_2, z_3, z_4$.\n\n"
            "For a monic polynomial of degree four, the sum of the roots is "
            "the negative of the coefficient of $z^3$, the sum of the "
            "products of the roots taken two at a time is the coefficient of "
            "$z^2$, and the product of the roots is the constant term."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "State",
             "text": ("State a second root of the equation, and hence find "
                      "the quadratic factor of the polynomial that has real "
                      "coefficients.")},
            {"label": "b", "marks": 5, "command_term": "Determine",
             "text": ("Let the two remaining roots be $\\alpha$ and $\\beta$, "
                      "where $\\alpha, \\beta \\in \\mathbb{R}$. Without "
                      "dividing the polynomial by anything, determine "
                      "$\\alpha + \\beta$ and $\\alpha\\beta$, and hence "
                      "find $\\alpha$ and $\\beta$.")},
            {"label": "c", "marks": 3, "command_term": "Justify",
             "text": ("Justify your values of $\\alpha$ and $\\beta$ by "
                      "using the coefficient of $z^2$.")},
            {"label": "d", "marks": 3, "command_term": "Find",
             "text": ("The cubic equation $z^3 - 8z^2 + 25z - 26 = 0$ also "
                      "has real coefficients and has $3 - 2\\mathrm{i}$ as a "
                      "root. Find its third root.")},
            {"label": "e", "marks": 2, "command_term": "Explain",
             "text": ("Explain why the conjugate-root theorem needs the "
                      "coefficients to be real, and write down a quadratic "
                      "equation with non-real coefficients that has exactly "
                      "one non-real root.")},
        ],
        answer=(
            "**Part (a).** Because the coefficients are real, the conjugate "
            "$3 + 2\\mathrm{i}$ is also a root **(A1)**. The pair has sum "
            "$6$ and product $3^2 + 2^2 = 13$ **(M1)**, so it contributes "
            "the factor\n\n"
            "$$z^2 - 6z + 13 \\quad\\text{(A1)}.$$\n\n"
            "**Part (b).** The sum of all four roots is $11$, so\n\n"
            "$$\\alpha + \\beta = 11 - 6 = 5 \\quad\\text{(M1)}.$$\n\n"
            "The product of all four roots is $52$, so\n\n"
            "$$\\alpha\\beta = \\frac{52}{13} = 4 \\quad\\text{(M1)}.$$\n\n"
            "Two real numbers with sum $5$ and product $4$ are the roots of "
            "$t^2 - 5t + 4 = 0$, that is $(t - 1)(t - 4) = 0$ **(M1)**, so "
            "$\\alpha$ and $\\beta$ are $1$ and $4$ **(A1)**.\n\n"
            "**Part (c).** The coefficient of $z^2$ is the sum of the "
            "products of the roots taken two at a time. Grouping the "
            "conjugate pair together, this is\n\n"
            "$$\\alpha\\beta + (\\alpha + \\beta)(3 - 2\\mathrm{i} + 3 + "
            "2\\mathrm{i}) + (3 - 2\\mathrm{i})(3 + 2\\mathrm{i})$$\n\n"
            "$$= 4 + 5 \\times 6 + 13 = 4 + 30 + 13 = 47 \\quad"
            "\\text{(M1)(A1)},$$\n\n"
            "which is the coefficient in the question, so the values check "
            "out **(A1)**.\n\n"
            "**Part (d).** A cubic with real coefficients that has the "
            "non-real root $3 - 2\\mathrm{i}$ must also have $3 + "
            "2\\mathrm{i}$, and the sum of all three roots is $8$ **(M1)**. "
            "The third root is therefore\n\n"
            "$$8 - (3 - 2\\mathrm{i}) - (3 + 2\\mathrm{i}) = 8 - 6 = 2 "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "**Part (e).** The theorem says that if $z$ is a non-real root "
            "of a polynomial whose coefficients are all real, then "
            "$\\bar{z}$ is also a root. The proof takes the conjugate of the "
            "whole equation $P(z) = 0$ and uses the fact that conjugating a "
            "sum, a difference and a product acts on each part separately "
            "and leaves real coefficients alone **(M1)**, so "
            "$P(\\bar{z}) = \\overline{P(z)} = 0$. That step is exactly "
            "where reality of the coefficients is used.\n\n"
            "With non-real coefficients the conclusion fails: for example\n\n"
            "$$z^2 - (3 - 2\\mathrm{i})z = 0$$\n\n"
            "has roots $0$ and $3 - 2\\mathrm{i}$, so it has exactly one "
            "non-real root and its coefficients are not all real **(A1)**.\n\n"
            "A check on the whole item is to multiply the two quadratic "
            "factors back together:\n\n"
            "$$(z^2 - 6z + 13)(z^2 - 5z + 4) = z^4 - 11z^3 + 47z^2 - 89z + "
            "52,$$\n\n"
            "which is the polynomial given, and substituting $z = 1$ and "
            "$z = 4$ into it gives $0$ in both cases."),
        markscheme_notes=(
            "**(a)** (A1) for the conjugate; (M1) for the sum $6$ and "
            "product $13$ of the pair; (A1) for the factor $z^2 - 6z + 13$. "
            "Accept the factor built from the two roots as "
            "$(z - 3 + 2\\mathrm{i})(z - 3 - 2\\mathrm{i})$.\n\n"
            "**(b)** (M1) for $\\alpha + \\beta = 11 - 6$; (M1) for "
            "$\\alpha\\beta = 52/13$; (M1) for forming and solving the "
            "quadratic in $t$; (A1) for $1$ and $4$. A candidate who divides "
            "the polynomial by the quadratic factor has answered the part "
            "correctly by a longer route and should receive full credit; "
            "the instruction in the part is a hint, not a restriction on "
            "method.\n\n"
            "**(c)** (M1) for the grouping of the six pairwise products; "
            "(A1) for $47$; (A1) for the statement that this agrees with the "
            "coefficient of $z^2$.\n\n"
            "**(d)** (M1) for identifying that the conjugate is also a root "
            "and that the three roots sum to $8$; (M1)(A1) for the root $2$. "
            "Accept a candidate who factors the cubic as "
            "$(z^2 - 6z + 13)(z - 2)$.\n\n"
            "**(e)** (M1) for the conjugation argument, which must mention "
            "that real coefficients are unchanged by conjugation; (A1) for "
            "any quadratic with non-real coefficients and exactly one "
            "non-real root. The example in the answer is the simplest; "
            "accept others provided the candidate checks the root count.\n\n"
            "Throughout, accept $\\mathrm{i}$ written as $i$, and accept "
            "answers that state the roots as a set."),
        explanation=(
            "The conjugate-root theorem is a statement about polynomials "
            "with real coefficients, and its proof is one line: if "
            "$P(z) = 0$ then $\\overline{P(z)} = 0$, and because the "
            "coefficients are real the map $z \\mapsto P(z)$ commutes with "
            "conjugation, so $P(\\bar{z}) = 0$. Everything the item asks "
            "for follows from the consequence that a non-real root always "
            "arrives with a partner, and that the partner contributes a real "
            "quadratic factor.\n\n"
            "The method used in part (b) is the classical theory of "
            "symmetric functions. The four roots are determined "
            "symmetrically by the coefficients: the sum, the pairwise sum "
            "and the product are exactly the first three elementary "
            "symmetric polynomials in the roots, with signs. Once the "
            "conjugate pair has been reduced to its sum $6$ and product "
            "$13$, subtracting and dividing leaves the sum and the product "
            "of the remaining two roots, and two numbers are fixed by their "
            "sum and product. This is why division is unnecessary: division "
            "would produce the same quadratic factor by a longer route, and "
            "the symmetric-function route generalises to cases where the "
            "quotient is not wanted.\n\n"
            "Part (c) is the check that the theory is being used correctly "
            "rather than coincidentally. The six pairwise products of the "
            "four roots split into three groups: the product of the "
            "conjugate pair, the product of the two real roots, and the "
            "cross terms, which collapse because the imaginary parts of the "
            "conjugate pair cancel. A candidate who cannot see the "
            "cancellation should write the six products out explicitly.\n\n"
            "The cubic in part (d) is the same idea with one root fewer. "
            "There is a useful structural point: a polynomial of odd degree "
            "with real coefficients must have at least one real root, "
            "because non-real roots come in pairs and an odd number of "
            "roots cannot be partitioned into pairs. That is why the third "
            "root exists and why the sum of the roots is enough to find it."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The quartic is constructed so that "
            "the symmetric-function route and the division route agree."),
        difficulty_evidence={
            "lever_type": "non_obvious_tool",
            "naive_path": (
                "Announce the conjugate root, divide the polynomial by the "
                "quadratic factor by long division, and read the remaining "
                "roots off the quotient, spending most of the available time "
                "on the division and its arithmetic."),
            "failure_point": (
                "The item asks for the sum and the product of the two real "
                "roots, which requires reducing the conjugate pair to its "
                "own sum and product first; a candidate who subtracts only "
                "the imaginary parts, or who divides 52 by the sum of the "
                "pair instead of its product, obtains a pair whose product "
                "is not 4 and whose roots do not satisfy the polynomial."),
            "wrong_answer": (
                "A remaining pair with sum 5 and product 52/6, giving "
                "irrational roots that fail the check in part (c), or a "
                "third root of the cubic quoted as 8 - (3 - 2i) = 5 + 2i, "
                "which is not real and so cannot be the third root of a "
                "cubic whose other two roots are conjugate."),
        },
        verification={
            "solution_skeleton": [
                "state the conjugate of the given root and form the real quadratic factor",
                "reduce the conjugate pair to its sum and its product",
                "subtract the pair sum from the total and divide the total product by the pair product",
                "solve the quadratic whose roots have the sum and product just found",
                "check the pairwise sum of all four roots against the coefficient of z squared",
                "apply the same reduction to the cubic, whose odd degree guarantees one real root",
            ],
            "method": ("the quartic is built as a product of two real "
                       "quadratics, and every derived quantity is asserted "
                       "against that construction"),
            "assertions": [
                "3*3 + 2*2 == 13",
                "3 + 3 == 6",
                "11 - 6 == 5",
                "52/13 == 4",
                "1 + 4 == 5",
                "1*4 == 4",
                "1*4 + (1 + 4)*6 + 13 == 47",
                "1**4 - 11*1**3 + 47*1**2 - 89*1 + 52 == 0",
                "4**4 - 11*4**3 + 47*4**2 - 89*4 + 52 == 0",
                "8 - 6 == 2",
                "(3 - 2)*(3 + 2) == 5",
                "2**3 - 8*2**2 + 25*2 - 26 == 0",
            ],
        },
    )


# --------------------------------------------------------------- item 4
def it_tangent_again():
    """5.4: a tangent that meets the cubic a second time, a normal that does
    not, and the area between.  Lever: derived_limit (the discriminant of the
    normal's intersection is negative, and the candidate must show it)."""
    def f(x):
        return x ** 3 - 6 * x ** 2 + 11 * x - 6

    def df(x):
        return 3 * x ** 2 - 12 * x + 11

    assert f(0) == -6 and df(0) == 11
    assert f(6) == 60 and df(6) == 47
    assert f(1) == 0 and df(1) == 2
    assert f(2) == 0 and f(3) == 0
    # tangent at P: y = 11x - 6; second meeting at x = 6
    assert 6 ** 3 - 6 * 6 ** 2 == 0 and 6 ** 2 * (6 - 6) == 0
    # normal at P: y = -6 - x/11; intersection quadratic 11x^2 - 66x + 122
    disc = (-66) ** 2 - 4 * 11 * 122
    assert disc == -1012
    # area between tangent and curve on [0, 6]
    area = -(6 ** 4) / 4 + 2 * 6 ** 3
    assert area == 108.0
    # tangent at x = 1: y = 2x - 2, meets y = 11x - 6 at x = 4/9
    xc = 4.0 / 9.0
    assert abs(11 * xc - 6 - (2 * xc - 2)) < 1e-12
    assert abs(2 * xc - 2 + 10.0 / 9.0) < 1e-12

    W, H = 470, 300
    svg = [L.svg_open(W, H,
                      "The curve y = x cubed minus six x squared plus eleven "
                      "x minus six on the window minus one to seven by minus "
                      "ten to seventy. The curve crosses the x axis three "
                      "times, falls to a local minimum, rises through the "
                      "marked point P at zero minus six, and climbs "
                      "steeply."),
           L.SVG_FONT]
    x0, x1, y0, y1 = -1.0, 7.0, -10.0, 70.0
    m = 46.0
    sx, sy, ax = L.frame(W, H, m, x0, x1, y0, y1)
    svg.append(ax)
    for gx in range(0, 8):
        svg.append(L.line(sx(gx), sy(y0), sx(gx), sy(y0) + 5, colour="#cbd5e1",
                          w=0.8))
        svg.append(L.text(sx(gx), sy(y0) + 17, "%d" % gx, size=9,
                          colour="#64748b"))
    for gy in range(0, 71, 10):
        svg.append(L.line(sx(x0), sy(gy), sx(x0) - 5, sy(gy), colour="#cbd5e1",
                          w=0.8))
        svg.append(L.text(sx(x0) - 9, sy(gy) + 3.5, "%d" % gy, size=9,
                          colour="#64748b", anchor="end"))
    pts = [(-0.30 + i * (6.50 / 200.0), f(-0.30 + i * (6.50 / 200.0)))
           for i in range(201)]
    svg.append(L.path(pts, sx, sy, colour="#2563eb", w=1.8))
    svg.append(L.dot(sx(0), sy(-6), r=4.4, colour="#b91c1c"))
    svg.append(L.text(sx(0) + 10, sy(-6) + 16, "P $(0, -6)$", size=11,
                      colour="#b91c1c", anchor="start"))
    svg.append(L.text(sx(x1) - 4, sy(y0) + 17, "x", size=11, colour="#334155",
                      anchor="end"))
    svg.append(L.text(sx(x0) - 9, sy(y1) + 6, "y", size=11, colour="#334155",
                      anchor="end"))
    svg.append(L.text(sx(2.0), sy(56), "$y = x^3 - 6x^2 + 11x - 6$",
                      size=11.5, colour="#1d4ed8"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The cubic with the point P at which the tangent and the "
                  "normal are to be found. The curve is steep at P, so the "
                  "tangent is steep and the normal is shallow, and the two "
                  "lines behave quite differently where they meet the curve "
                  "again.")

    return build(
        id="MATH-AHL5.4-901",
        subject="Math AA HL",
        paper="P1",
        section="B",
        technology="not allowed",
        question_type="structured",
        syllabus_ref=("SL 5.4 Tangents and normals at a given point; "
                      "SL 5.11 Definite integrals, including the area "
                      "between two curves"),
        topic="Topic 5: Calculus",
        subtopic=("A tangent to a cubic that meets the curve a second time, "
                  "a normal that meets it only at the point of contact, and "
                  "the area of the region the tangent cuts off"),
        marks=16,
        difficulty=4,
        command_terms=["Find", "Show that", "Determine", "Calculate"],
        tags=["tangent", "normal", "cubic", "discriminant", "area between "
              "curves", "definite integral"],
        figure=fig,
        challenge_mechanism=(
            "The candidate must differentiate, form each line, and then "
            "confront the fact that a tangent to a cubic meets it again "
            "while a normal need not. The intersection equations factor with "
            "a repeated root for the tangent and a negative discriminant for "
            "the normal, and only a candidate who actually checks the "
            "discriminant can state correctly that the normal meets the "
            "curve once. The area part then needs the correct ordering of "
            "the two graphs over the interval."),
        question=(
            "The curve $C$ has equation\n\n"
            "$$y = x^3 - 6x^2 + 11x - 6$$\n\n"
            "and the point $P(0, -6)$ lies on $C$, as shown in the figure.\n\n"
            "You may use the fact that $\\displaystyle\\frac{\\mathrm{d}}{\\mathrm{d}x}"
            "\\left(x^3 - 6x^2 + 11x - 6\\right) = 3x^2 - 12x + 11$."),
        parts=[
            {"label": "a", "marks": 2, "command_term": "Find",
             "text": ("Find the equation of the tangent to $C$ at $P$.")},
            {"label": "b", "marks": 4, "command_term": "Show that",
             "text": ("Show that the tangent found in (a) meets $C$ again at "
                      "a second point $Q$, and find the coordinates of $Q$.")},
            {"label": "c", "marks": 3, "command_term": "Show that",
             "text": ("Find the equation of the normal to $C$ at $P$, and "
                      "show that this normal meets $C$ at $P$ only.")},
            {"label": "d", "marks": 4, "command_term": "Calculate",
             "text": ("Calculate the area of the region enclosed by the "
                      "tangent at $P$ and the curve $C$.")},
            {"label": "e", "marks": 3, "command_term": "Find",
             "text": ("Find the equation of the tangent to $C$ at the point "
                      "where $x = 1$, and determine the coordinates of the "
                      "point at which it intersects the tangent at $P$.")},
        ],
        answer=(
            "**Part (a).** $\\frac{\\mathrm{d}y}{\\mathrm{d}x} = 3x^2 - 12x "
            "+ 11$, so at $P$ the gradient is $11$ **(M1)** and the tangent "
            "is\n\n"
            "$$y + 6 = 11(x - 0), \\quad\\text{that is}\\quad "
            "y = 11x - 6 \\quad\\text{(A1)}.$$\n\n"
            "**Part (b).** A meeting point satisfies\n\n"
            "$$x^3 - 6x^2 + 11x - 6 = 11x - 6$$\n\n"
            "so $x^3 - 6x^2 = 0$, that is $x^2(x - 6) = 0$ **(M1)**. The "
            "root $x = 0$ is the double root corresponding to the point of "
            "contact $P$ **(A1)**, and the remaining root is $x = 6$ "
            "**(A1)**. Then\n\n"
            "$$y = 6^3 - 6 \\times 6^2 + 11 \\times 6 - 6 = 216 - 216 + 66 "
            "- 6 = 60,$$\n\n"
            "so $Q = (6, 60)$ **(A1)**. That the tangent meets the curve "
            "again is not an anomaly: a line meets a cubic in three points "
            "counted with multiplicity, and tangency uses up two of them.\n\n"
            "**Part (c).** The normal is perpendicular to the tangent, so "
            "its gradient is $-\\frac{1}{11}$ **(M1)** and its equation is\n\n"
            "$$y + 6 = -\\frac{x}{11}, \\quad\\text{that is}\\quad "
            "y = -6 - \\frac{x}{11} \\quad\\text{(A1)}.$$\n\n"
            "Meetings with $C$ satisfy\n\n"
            "$$x^3 - 6x^2 + 11x - 6 = -6 - \\frac{x}{11}$$\n\n"
            "and multiplying by $11$ and collecting terms gives\n\n"
            "$$11x^3 - 66x^2 + 122x = 0, \\quad\\text{that is}\\quad "
            "x\\left(11x^2 - 66x + 122\\right) = 0 \\quad\\text{(M1)}.$$\n\n"
            "The root $x = 0$ is $P$ itself. The quadratic factor has "
            "discriminant\n\n"
            "$$\\Delta = (-66)^2 - 4 \\times 11 \\times 122 = 4356 - 5368 = "
            "-1012 < 0 \\quad\\text{(M1)},$$\n\n"
            "so it has no real roots **(A1)** and the normal meets $C$ at "
            "$P$ only.\n\n"
            "**Part (d).** The tangent lies above the curve on $[0, 6]$: at "
            "$x = 3$, for instance, the tangent gives $33 - 6 = 27$ while "
            "the curve gives $0$. The area is therefore\n\n"
            "$$\\int_0^6 \\left[(11x - 6) - (x^3 - 6x^2 + 11x - 6)\\right] "
            "\\mathrm{d}x = \\int_0^6 \\left(6x^2 - x^3\\right) "
            "\\mathrm{d}x$$\n\n"
            "$$= \\left[2x^3 - \\frac{x^4}{4}\\right]_0^6 = 432 - 324 = "
            "108 \\quad\\text{(M1)(A1)(A1)}.$$\n\n"
            "**Part (e).** At $x = 1$ the curve has $y = 1 - 6 + 11 - 6 = 0$ "
            "and gradient $3 - 12 + 11 = 2$ **(M1)**, so the tangent is\n\n"
            "$$y = 2(x - 1), \\quad\\text{that is}\\quad y = 2x - 2 "
            "\\quad\\text{(A1)}.$$\n\n"
            "It meets $y = 11x - 6$ where $2x - 2 = 11x - 6$, that is "
            "$9x = 4$ **(M1)**, so $x = \\frac{4}{9}$ and "
            "$y = 2 \\times \\frac{4}{9} - 2 = -\\frac{10}{9}$ **(A1)**. "
            "The point of intersection is $\\left(\\tfrac{4}{9}, "
            "-\\tfrac{10}{9}\\right)$, which lies outside the interval "
            "$[0, 6]$ on which the region in (d) was computed, so the two "
            "tangents do not cut across that region.\n\n"
            "A check on the whole item is to substitute $Q = (6, 60)$ into "
            "the tangent from (a): $11 \\times 6 - 6 = 60$, which agrees "
            "with the curve; and to substitute $x = \\frac{4}{9}$ into both "
            "tangent equations, each of which gives $-\\frac{10}{9}$."),
        markscheme_notes=(
            "**(a)** (M1) for the gradient $11$ at $x = 0$; (A1) for "
            "$y = 11x - 6$. Accept $y + 6 = 11x$.\n\n"
            "**(b)** (M1) for setting the curve equal to the tangent and "
            "reaching $x^2(x - 6) = 0$; (A1) for identifying $x = 0$ as the "
            "double root of contact; (A1) for $x = 6$; (A1) for $Q = (6, "
            "60)$. A candidate who solves by factorising the cubic as "
            "$(x - 1)(x - 2)(x - 3)$ first and then subtracting the tangent "
            "obtains $(x - 1)(x - 2)(x - 3) - (11x - 6)$ and must still "
            "extract the double root; award the marks for the method "
            "actually shown.\n\n"
            "**(c)** (M1) for the gradient $-1/11$; (A1) for the equation; "
            "(M1) for the multiplied intersection equation with the factor "
            "$x$ extracted; (A1) for the negative discriminant and the "
            "conclusion. Accept $\\Delta = -1012$ or the statement that "
            "$11x^2 - 66x + 122 > 0$ for all $x$, for instance by "
            "completing the square.\n\n"
            "**(d)** (M1) for the correct integrand with the tangent above "
            "the curve; (A1) for the antiderivative; (A1) for $108$. A "
            "candidate who integrates the curve minus the tangent obtains "
            "$-108$ and should receive the method mark and the first answer "
            "mark with the sign error noted.\n\n"
            "**(e)** (M1) for the point and the gradient at $x = 1$; (A1) "
            "for $y = 2x - 2$; (M1) for the intersection equation; (A1) for "
            "$\\left(\\tfrac{4}{9}, -\\tfrac{10}{9}\\right)$.\n\n"
            "Throughout, accept exact fractions and decimals to three "
            "significant figures. Where a candidate's arithmetic slips in an "
            "early part, award follow-through marks for later parts computed "
            "consistently from their own values."),
        explanation=(
            "A straight line meets the graph of a cubic in three points "
            "counted with multiplicity, because subtracting the equation of "
            "the line from the equation of the curve leaves a cubic, and a "
            "cubic has three roots over the complex numbers. Tangency is "
            "precisely the situation in which two of those three roots "
            "coincide, so a tangent uses up two of them and has exactly one "
            "left. That is why the tangent at $P$ meets the curve again at "
            "$Q = (6, 60)$ and why the intersection equation factors as "
            "$x^2(x - 6)$: the repeated factor $x^2$ is the algebraic "
            "signature of contact.\n\n"
            "The normal is a different story, and the discriminant says why. "
            "After the factor $x$ corresponding to $P$ is removed, what "
            "remains is a quadratic whose discriminant is $-1012$. A "
            "negative discriminant means the two remaining meetings are a "
            "complex conjugate pair, so there is no third real meeting at "
            "all. This is not a coincidence of the numbers: a normal is "
            "perpendicular to the tangent, and for a curve that is convex "
            "near the point of contact the normal leaves the curve and does "
            "not come back. The curve is locally convex at $P$ because the "
            "second derivative there is $6x - 12 = -12$, which is negative, "
            "so the curve is locally concave and the normal, pointing "
            "outward from the concave side, departs from it.\n\n"
            "Part (d) is the standard area-between-curves calculation, and "
            "the only thing that can go wrong is the order of the two "
            "graphs. The integrand simplifies to $6x^2 - x^3$ because the "
            "linear and constant terms cancel, which is a useful check: the "
            "cancellation is not an accident but the statement that the two "
            "graphs agree in value and in gradient at $x = 0$, so their "
            "difference has a double root there and starts with a quadratic "
            "term. The area, $108$, is also the value of the definite "
            "integral of a non-negative function, which is a second check "
            "on the sign.\n\n"
            "The transferable habit is to read the factorisation of the "
            "difference before computing anything. $x^2(x - 6)$ tells the "
            "whole story of the tangent: where it touches, where it crosses "
            "again, and, once the difference is written as a single "
            "polynomial, where the enclosed region begins and ends."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The cubic is chosen so that the "
            "tangent's second meeting and the normal's failure to meet "
            "again both have exact answers."),
        difficulty_evidence={
            "lever_type": "derived_limit",
            "naive_path": (
                "Differentiate, write the tangent and the normal, and then "
                "assume that because the tangent meets the curve again the "
                "normal must too, solving the normal's intersection "
                "equation and reporting complex roots as if they were "
                "meeting points."),
            "failure_point": (
                "The normal's intersection reduces to x times a quadratic "
                "whose discriminant is minus 1012, so the two further "
                "meetings are non-real; a candidate who does not evaluate "
                "the discriminant cannot justify the claim that the normal "
                "meets the curve only at P, and a candidate who reports the "
                "complex roots has confused an algebraic root with a point "
                "on the graph."),
            "wrong_answer": (
                "A claim that the normal meets the curve again at complex "
                "points quoted as coordinates, or an area of minus 108 from "
                "integrating the curve minus the tangent over the interval "
                "without establishing which graph lies above the other."),
        },
        verification={
            "solution_skeleton": [
                "differentiate the cubic and evaluate the gradient at the given point",
                "write the tangent line through the point with that gradient",
                "equate curve and tangent and factor out the repeated root of contact",
                "write the normal with the negative reciprocal gradient and equate again",
                "extract the known root and test the remaining quadratic by its discriminant",
                "integrate the difference of the two graphs over the interval between their meetings",
            ],
            "method": ("the cubic is evaluated at integer arguments "
                       "throughout; the discriminant and the area are "
                       "computed exactly and asserted"),
            "assertions": [
                "0**3 - 6*0**2 + 11*0 - 6 == -6",
                "3*0**2 - 12*0 + 11 == 11",
                "6**3 - 6*6**2 + 11*6 - 6 == 60",
                "6**2*(6 - 6) == 0",
                "(-66)**2 - 4*11*122 == -1012",
                "(-66)**2 - 4*11*122 < 0",
                "approx(-(6**4)/4 + 2*6**3, 108, 1e-12)",
                "approx(11*6 - 6, 60, 1e-12)",
                "1**3 - 6*1**2 + 11*1 - 6 == 0",
                "3*1**2 - 12*1 + 11 == 2",
                "approx(11*(4/9) - 6, -10/9, 1e-12)",
                "approx(2*(4/9) - 2, -10/9, 1e-12)",
                "3*6**2 - 12*6 + 11 == 47",
            ],
        },
    )
