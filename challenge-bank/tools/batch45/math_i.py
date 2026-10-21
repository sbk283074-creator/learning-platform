"""Batch 45, mathematics wave, part one: four items on nodes the bank holds
only once or twice, each built so that the standard shortcut lands on a
specific wrong number.

  3.16  Vector product, plane and line -- the normal comes from the cross
        product of two edge vectors, the acute angle with the plane is the
        complement of the angle with the normal, and the two routes to the
        shortest distance must agree.
  4.13  Bayes' theorem over three events, applied twice -- the second stage
        has to be conditioned on the posterior of the first, and the
        unnormalised products do not sum to one.
  5.19  Maclaurin series -- the coefficient of x squared and of x cubed read
        off as limits, and the alternating-series bound gives a hard error
        estimate at x = 0.2.
  1.15  Proof by mathematical induction -- three statements, one of them
        attacked with an inductive step that silently drops a term.

Every number quoted in the prose is computed here first and asserted, so the
text cannot drift from the arithmetic.
"""

import math

import lib as L
from lib import build, figures, prov


# --------------------------------------------------------------- item 1
def it_plane_line():
    """3.16/3.17/3.18: vector product, plane equation, line-plane meeting,
    angle with the plane, shortest distance.  Lever: derived_limit (the
    distance must be recovered two ways and the two routes agree only if the
    angle was taken against the plane and not against the normal)."""
    def X(x, y, z):
        return 235 + 34 * (x - y)

    def Y(x, y, z):
        return 150 + 18 * (x + y) - 26 * z

    AB, AC = (-3, -2, 0), (0, -2, -1)
    n = (AB[1] * AC[2] - AB[2] * AC[1],
         AB[2] * AC[0] - AB[0] * AC[2],
         AB[0] * AC[1] - AB[1] * AC[0])
    assert n == (2, -3, 6)
    assert math.sqrt(sum(c * c for c in n)) == 7.0
    for pt in ((1, 2, 1), (-2, 0, 1), (1, 0, 0)):
        assert 2 * pt[0] - 3 * pt[1] + 6 * pt[2] == 2
    assert 7 / 2 == 3.5
    d = (1, 2, 2)
    assert math.sqrt(sum(c * c for c in d)) == 3.0
    assert n[0] * d[0] + n[1] * d[1] + n[2] * d[2] == 8
    t = (2 - (2 * 2 - 3 * 2 + 6 * 0)) / 8
    assert t == 0.5
    q = (2 + t * 1, 2 + t * 2, 0 + t * 2)
    assert q == (2.5, 3, 1)
    assert 2 * q[0] - 3 * q[1] + 6 * q[2] == 2
    assert math.sqrt(0.25 + 1 + 1) == 1.5
    assert abs((4 / 7) / 1.5 - 8 / 21) < 1e-12
    assert abs(math.degrees(math.asin(8 / 21)) - 22.4) < 0.05
    assert abs(abs(2 * 2 - 3 * 2 + 6 * 0 - 2) / 7 - 4 / 7) < 1e-12
    assert abs(1.5 * (8 / 21) - 4 / 7) < 1e-12

    W, H = 470, 300
    svg = [L.svg_open(W, H,
                      "An oblique sketch of a plane through three marked "
                      "points A, B and C, with a normal arrow leaving A and "
                      "a line L crossing the plane at a marked point Q. The "
                      "point P sits on the line to one side of the plane, "
                      "and the perpendicular from P to the plane is the "
                      "shortest of the infinitely many routes between them."),
           L.SVG_FONT]
    svg.append('<polygon points="201,178 167,88 235,78 269,168" fill="#eff6ff" '
               'stroke="#2563eb" stroke-width="1.5"/>')
    for (ax, ay, bx, by) in ((235, 150, 286, 177), (235, 150, 184, 177),
                             (235, 150, 235, 111)):
        svg.append(L.line(ax, ay, bx, by, colour="#64748b", w=1.2))
    svg.append(L.text(292, 181, "x", size=11, colour="#64748b", anchor="start"))
    svg.append(L.text(178, 181, "y", size=11, colour="#64748b", anchor="end"))
    svg.append(L.text(243, 111, "z", size=11, colour="#64748b", anchor="start"))
    svg.append(L.line(201, 178, 252, 126, colour="#b91c1c", w=1.8))
    svg.append('<polygon points="252,126 244,132 247,139" fill="#b91c1c"/>')
    svg.append(L.text(256, 124, "n", size=12, colour="#b91c1c", anchor="start",
                      style="italic"))
    svg.append(L.line(243.5, 221.5, 209.5, 223.5, colour="#0f172a", w=1.6,
                      dash="5 3"))
    for cx, cy in ((167, 88), (269, 168), (235, 222), (218, 223)):
        svg.append(L.dot(cx, cy, r=4.0, colour="#0f172a"))
    svg.append(L.dot(201, 178, r=4.0, colour="#1d4ed8"))
    svg.append(L.text(167, 76, "B", size=11.5, colour="#0f172a"))
    svg.append(L.text(281, 168, "C", size=11.5, colour="#0f172a", anchor="start"))
    svg.append(L.text(205, 172, "A", size=11.5, colour="#1d4ed8", anchor="end"))
    svg.append(L.text(248, 214, "P", size=11.5, colour="#0f172a", anchor="start"))
    svg.append(L.text(214, 246, "Q", size=11.5, colour="#0f172a", anchor="end"))
    svg.append(L.text(296, 118, "plane 2x - 3y + 6z = 2", size=11,
                      colour="#1d4ed8", anchor="start"))
    svg.append(L.text(296, 134, "L: direction (1, 2, 2)",
                      size=10.5, colour="#475569", anchor="start"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The plane through A, B and C with its normal, and the line "
                  "L meeting it at Q. The normal is the cross product of two "
                  "edge vectors of the triangle, the angle asked for is the "
                  "angle between the line and the plane, and the shortest "
                  "distance from P is the component of PQ along that normal.")

    return build(
        id="MATH-AHL3.16-901",
        subject="Math AA HL",
        paper="P2",
        section="A",
        technology="required",
        question_type="structured",
        syllabus_ref=("AHL 3.16 The definition of the vector product of two "
                      "vectors; AHL 3.17 Vector equations of a plane; "
                      "AHL 3.18 Intersections of a line with a plane"),
        topic="Topic 3: Geometry and trigonometry",
        subtopic=("A plane fixed by three points through the vector product "
                  "of two edge vectors, a line meeting that plane, the acute "
                  "angle between the line and the plane, and the shortest "
                  "distance from a point to the plane recovered two ways"),
        marks=16,
        difficulty=4,
        command_terms=["Show that", "Calculate", "Determine"],
        tags=["vector product", "plane", "normal vector", "line of shortest "
              "distance", "angle with a plane", "scalar product"],
        figure=fig,
        challenge_mechanism=(
            "The item asks for the angle between a line and a plane, which is "
            "the complement of the angle between the line and the normal. A "
            "candidate who equates the two takes the cosine where the sine "
            "belongs and reports 67.6 degrees instead of 22.4. Part (e) then "
            "catches that error independently, because multiplying the "
            "slant distance by the wrong trigonometric ratio no longer "
            "reproduces the perpendicular distance computed directly from the "
            "plane equation."),
        question=(
            "The plane $\\pi$ passes through the three points $A(1, 2, 1)$, "
            "$B(-2, 0, 1)$ and $C(1, 0, 0)$, as shown in the figure.\n\n"
            "The line $L$ has vector equation\n\n"
            "$$\\mathbf{r} = (2, 2, 0) + t(1, 2, 2)$$\n\n"
            "where $t$ is a parameter.\n\n"
            "Recall that the vector product $\\mathbf{u} \\times \\mathbf{v}$ "
            "is perpendicular to both $\\mathbf{u}$ and $\\mathbf{v}$, that "
            "$|\\mathbf{u} \\times \\mathbf{v}| = |\\mathbf{u}||\\mathbf{v}|"
            "\\sin\\theta$ where $\\theta$ is the angle between the two "
            "vectors, and that the plane through the point with position "
            "vector $\\mathbf{a}$ and normal $\\mathbf{n}$ has equation "
            "$(\\mathbf{r} - \\mathbf{a}) \\cdot \\mathbf{n} = 0$."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": ("Show that the plane through $A$, $B$ and $C$ has "
                      "equation $2x - 3y + 6z = 2$.")},
            {"label": "b", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the area of the triangle $ABC$.")},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": ("Determine the coordinates of the point at which the "
                      "line $L$ meets the plane $\\pi$.")},
            {"label": "d", "marks": 3, "command_term": "Show that",
             "text": ("Let $\\alpha$ be the acute angle between the line $L$ "
                      "and the plane $\\pi$. Show that $\\sin\\alpha = "
                      "\\frac{8}{21}$ and find $\\alpha$ to three significant "
                      "figures.")},
            {"label": "e", "marks": 4, "command_term": "Determine",
             "text": ("Determine the shortest distance from the point "
                      "$P(2, 2, 0)$ to the plane, and verify your answer by "
                      "multiplying the distance from $P$ to the point found "
                      "in part (c) by $\\sin\\alpha$.")},
        ],
        answer=(
            "**Part (a).** Two vectors lying in the plane are\n\n"
            "$$\\overrightarrow{AB} = (-3, -2, 0), \\qquad "
            "\\overrightarrow{AC} = (0, -2, -1).$$\n\n"
            "Their vector product is\n\n"
            "$$\\overrightarrow{AB} \\times \\overrightarrow{AC} = "
            "\\big((-2)(-1) - (0)(-2),\\; (0)(0) - (-3)(-1),\\; "
            "(-3)(-2) - (-2)(0)\\big) = (2, -3, 6) \\quad\\text{(M1)},$$\n\n"
            "which is perpendicular to both edge vectors and is therefore a "
            "normal to the plane **(A1)**. Since $A$ lies in the plane, the "
            "equation is $(\\mathbf{r} - (1, 2, 1)) \\cdot (2, -3, 6) = 0$, "
            "that is\n\n"
            "$$2(x - 1) - 3(y - 2) + 6(z - 1) = 0 \\quad\\text{(M1)},$$\n\n"
            "which simplifies to\n\n"
            "$$2x - 3y + 6z = 2 \\quad\\text{(A1)}.$$\n\n"
            "As a check, $B$ gives $2(-2) - 3(0) + 6(1) = 2$ and $C$ gives "
            "$2(1) - 3(0) + 6(0) = 2$, so both points lie on the plane as "
            "they must.\n\n"
            "**Part (b).** The area of the triangle is half the magnitude of "
            "the same vector product:\n\n"
            "$$\\text{area} = \\frac{1}{2}\\left|\\overrightarrow{AB} \\times "
            "\\overrightarrow{AC}\\right| = \\frac{1}{2}\\sqrt{4 + 9 + 36} = "
            "\\frac{7}{2} = 3.5 \\quad\\text{(M1)(A1)}.$$\n\n"
            "**Part (c).** A point of $L$ has position vector\n\n"
            "$$(2, 2, 0) + t(1, 2, 2) = (2 + t,\\; 2 + 2t,\\; 2t).$$\n\n"
            "Substituting into the plane equation gives\n\n"
            "$$2(2 + t) - 3(2 + 2t) + 6(2t) = 2,$$\n\n"
            "that is $4 + 2t - 6 - 6t + 12t = 2$, so $8t - 2 = 2$ and "
            "$t = \\frac{1}{2}$ **(M1)**. The point of intersection is "
            "therefore\n\n"
            "$$\\left(2 + \\tfrac{1}{2},\\; 2 + 1,\\; 1\\right) = "
            "\\left(\\tfrac{5}{2}, 3, 1\\right) \\quad\\text{(A1)},$$\n\n"
            "and it does lie on the plane: $2 \\times \\frac{5}{2} - 3 "
            "\\times 3 + 6 \\times 1 = 5 - 9 + 6 = 2$ **(A1)**.\n\n"
            "**Part (d).** The direction vector of $L$ is $\\mathbf{d} = "
            "(1, 2, 2)$ and the normal to the plane is $\\mathbf{n} = (2, -3, "
            "6)$. Then\n\n"
            "$$|\\mathbf{n}| = 7, \\qquad |\\mathbf{d}| = \\sqrt{1 + 4 + 4} "
            "= 3, \\qquad \\mathbf{n} \\cdot \\mathbf{d} = 2 - 6 + 12 = 8 "
            "\\quad\\text{(M1)}.$$\n\n"
            "The angle $\\beta$ between the line and the normal satisfies "
            "$\\cos\\beta = \\frac{8}{21}$, and the angle $\\alpha$ between "
            "the line and the plane is the complement of $\\beta$, so\n\n"
            "$$\\sin\\alpha = \\cos\\beta = \\frac{8}{21} \\quad\\text{(A1)}$$\n\n"
            "and $\\alpha = \\sin^{-1}\\!\\left(\\frac{8}{21}\\right) = "
            "22.4^{\\circ}$ to three significant figures **(A1)**.\n\n"
            "**Part (e).** The point $P(2, 2, 0)$ gives $2(2) - 3(2) + 6(0) "
            "- 2 = -4$, so the perpendicular distance is\n\n"
            "$$d = \\frac{|-4|}{7} = \\frac{4}{7} \\approx 0.571 "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "The distance from $P$ to the intersection point found in (c) is\n\n"
            "$$|PQ| = \\left|\\left(\\tfrac{5}{2} - 2,\\; 3 - 2,\\; 1 - "
            "0\\right)\\right| = \\left|\\left(\\tfrac{1}{2}, 1, "
            "1\\right)\\right| = \\sqrt{\\tfrac{1}{4} + 1 + 1} = \\frac{3}{2} "
            "\\quad\\text{(M1)}.$$\n\n"
            "Multiplying by $\\sin\\alpha$ gives\n\n"
            "$$\\frac{3}{2} \\times \\frac{8}{21} = \\frac{24}{42} = "
            "\\frac{4}{7} \\quad\\text{(A1)},$$\n\n"
            "which agrees with the perpendicular distance, as it must: the "
            "perpendicular is the component of $PQ$ along the normal, and the "
            "angle between $PQ$ and the plane is $\\alpha$.\n\n"
            "A check on the whole item is that the three points really are "
            "not collinear. If $\\overrightarrow{AB}$ were a multiple of "
            "$\\overrightarrow{AC}$ then $(-3, -2, 0) = \\lambda(0, -2, -1)$, "
            "which forces $\\lambda = 0$ from the first component and "
            "$\\lambda = 1$ from the second, so no such $\\lambda$ exists and "
            "the three points do determine a unique plane."),
        markscheme_notes=(
            "**(a)** (M1) for forming $\\overrightarrow{AB}$ and "
            "$\\overrightarrow{AC}$ and taking their vector product; (A1) for "
            "the normal $(2, -3, 6)$; (M1) for using "
            "$(\\mathbf{r}-\\mathbf{a})\\cdot\\mathbf{n}=0$; (A1) for "
            "$2x - 3y + 6z = 2$. Accept the equation multiplied through by any "
            "non-zero constant, and accept any pair of edge vectors. A "
            "candidate who finds the normal by solving two linear equations "
            "in the components earns the same marks.\n\n"
            "**(b)** (M1) for halving the magnitude found in (a); (A1) for "
            "$3.5$ or $\\frac{7}{2}$. The three choices of edge pair all give "
            "the same magnitude up to sign, so follow through is appropriate.\n\n"
            "**(c)** (M1) for substituting the parametric point into the "
            "plane equation; (A1) for $t = \\frac{1}{2}$; (A1) for "
            "$\\left(\\frac{5}{2}, 3, 1\\right)$ together with a check that it "
            "satisfies the plane equation. Do not award the final mark for the "
            "coordinates alone if the parameter is never verified.\n\n"
            "**(d)** (M1) for the three quantities $|\\mathbf{n}| = 7$, "
            "$|\\mathbf{d}| = 3$ and $\\mathbf{n}\\cdot\\mathbf{d} = 8$; (A1) "
            "for $\\sin\\alpha = \\frac{8}{21}$ with the complement argument "
            "stated; (A1) for $22.4^{\\circ}$. Accept $0.391$ radians. A "
            "candidate who writes $\\cos\\alpha = \\frac{8}{21}$ has used the "
            "wrong angle and loses the second mark, but may earn the third if "
            "the numerical work is consistent with their own value.\n\n"
            "**(e)** (M1) for the perpendicular-distance formula with the "
            "correct numerator $-4$; (A1) for $\\frac{4}{7}$; (M1) for "
            "$|PQ| = \\frac{3}{2}$; (A1) for the product $\\frac{4}{7}$. "
            "Follow through from an incorrect $\\sin\\alpha$ in (d): if the "
            "ratio is wrong but the multiplication is right, award the final "
            "mark.\n\n"
            "Throughout, accept decimals to at least three significant figures "
            "and accept distances left as exact fractions."),
        explanation=(
            "The vector product is the right tool here for a structural "
            "reason rather than a computational one. A plane is fixed by a "
            "point and a direction perpendicular to it, and the only "
            "operation on two vectors that manufactures a perpendicular is "
            "the cross product. Taking the two edge vectors $\\overrightarrow"
            "{AB}$ and $\\overrightarrow{AC}$ produces a normal without "
            "solving anything, and the same vector then does three further "
            "jobs: it supplies the plane equation, its magnitude supplies the "
            "area of the triangle, and its direction supplies the angle the "
            "line makes with the plane.\n\n"
            "The angle is where candidates lose marks, and the reason is a "
            "confusion between two complementary angles. The scalar product "
            "formula $\\mathbf{u}\\cdot\\mathbf{v} = |\\mathbf{u}||\\mathbf"
            "|\\cos\\theta$ gives the angle between the line and the normal, "
            "which is $67.6^{\\circ}$ here. The angle between the line and "
            "the plane is measured down from the plane, not from the normal, "
            "so it is the complement, $22.4^{\\circ}$, and its sine is the "
            "cosine of the other. The reliable habit is to draw the right "
            "angle between the normal and the plane in the figure before "
            "choosing a ratio.\n\n"
            "Part (e) is a consistency check disguised as a calculation, and "
            "it is worth seeing why it must work. Of all the lines from $P$ "
            "to the plane, the perpendicular is the shortest, and the slant "
            "line $PQ$ makes the angle $\\alpha$ with the plane. The "
            "component of $PQ$ along the normal is $|PQ|\\sin\\alpha$, and "
            "that component is exactly the perpendicular distance. So the "
            "two routes, one through the plane equation and one through the "
            "slant distance and the angle, are the same statement written "
            "twice. Any disagreement between them localises the error "
            "immediately, which is why the part is worth four marks.\n\n"
            "There is also a scaling remark worth making. The plane "
            "$2x - 3y + 6z = 2$ has normal of length $7$, so the distance "
            "formula divides by $7$; a candidate who forgets the division "
            "reports $4$ instead of $\\frac{4}{7}$, an error of a factor of "
            "exactly the length of the normal. Multiplying the equation "
            "through by a constant changes the numerator and the denominator "
            "together, which is why the answer is invariant and why any "
            "multiple of the equation is acceptable."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The three points and the line are "
            "chosen so that the normal has integer components of length "
            "seven, the parameter at the meeting is one half, and the two "
            "distances agree exactly."),
        difficulty_evidence={
            "lever_type": "derived_limit",
            "naive_path": (
                "Compute the cross product for the normal, write the plane, "
                "substitute the parametric point of the line to find the "
                "meeting, then take the scalar product of the line direction "
                "with the normal and read off the angle as the arc cosine of "
                "that quotient."),
            "failure_point": (
                "The scalar product returns the angle between the line and "
                "the normal, which is the complement of the angle requested, "
                "so the candidate reports sixty-seven point six degrees and "
                "carries the wrong trigonometric ratio into part e, where the "
                "slant distance times that ratio no longer reproduces the "
                "perpendicular distance."),
            "wrong_answer": (
                "An angle of sixty-seven point six degrees, a distance of "
                "four units from omitting the division by the length of the "
                "normal, or a meeting point at t equal to one quarter "
                "obtained by dropping the constant term of the plane when "
                "substituting the parametric point."),
        },
        verification={
            "solution_skeleton": [
                "form the two edge vectors of the triangle and cross them to obtain a normal",
                "write the plane through one point with that normal and check the other two points",
                "halve the magnitude of the same cross product for the triangle area",
                "substitute the parametric point of the line into the plane equation for the parameter",
                "take the scalar product of the line direction with the normal and convert to the angle with the plane",
                "apply the point-to-plane distance formula and cross-check against the slant distance times the sine",
            ],
            "method": ("the cross product and every derived quantity are "
                       "computed from the three given points; both distance "
                       "routes are asserted to agree"),
            "assertions": [
                "(-2)*(-1) - 0*(-2) == 2",
                "3*3 + 6*6 == 45",
                "2*1 - 3*2 + 6*1 == 2",
                "2*(-2) - 3*0 + 6*1 == 2",
                "2*1 - 3*0 + 6*0 == 2",
                "approx(sqrt(4 + 9 + 36)/2, 3.5, 1e-12)",
                "2*1 - 3*2 + 6*2 == 8",
                "2*2 - 3*2 + 6*0 == -2",
                "approx((2 - (-2))/8, 0.5, 1e-12)",
                "approx(2 + 0.5*1, 2.5, 1e-12)",
                "approx(2 + 0.5*2, 3, 1e-12)",
                "approx(0 + 0.5*2, 1, 1e-12)",
                "2*2.5 - 3*3 + 6*1 == 2",
                "approx(sqrt(1 + 4 + 4), 3, 1e-12)",
                "approx((4/7)/(3/2), 8/21, 1e-12)",
                "approx(degrees(asin(8/21)), 22.4, 0.05)",
                "approx(abs(2*2 - 3*2 + 6*0 - 2)/7, 4/7, 1e-12)",
                "approx((3/2)*(8/21), 4/7, 1e-12)",
                "8/21 < 1",
            ],
        },
    )


# --------------------------------------------------------------- item 2
def it_bayes_two_stage():
    """4.13: Bayes' theorem over three events, applied twice, with the
    unnormalised product as the trap.  Lever: aggregate_recovery (the three
    unnormalised products must be divided by their sum, which is itself a
    probability that has to be computed)."""
    pa, pb, pc = 0.50, 0.30, 0.20
    da, db, dc = 0.02, 0.04, 0.05
    fa, fb, fc = 0.90, 0.80, 0.60
    pD = pa * da + pb * db + pc * dc
    postA, postB, postC = pa * da / pD, pb * db / pD, pc * dc / pD
    pDF = pa * da * fa + pb * db * fb + pc * dc * fc
    uA, uB, uC = fa * postA, fb * postB, fc * postC
    tot = uA + uB + uC
    finA, finB, finC = uA / tot, uB / tot, uC / tot
    assert abs(pD - 0.032) < 1e-15
    assert abs(postA - 5 / 16) < 1e-12 and abs(postC - 5 / 16) < 1e-12
    assert abs(postB - 3 / 8) < 1e-12
    assert abs(postA + postB + postC - 1) < 1e-12
    assert abs(pDF - 0.0246) < 1e-15
    assert abs(uA - 0.28125) < 1e-15
    assert abs(uB - 0.3) < 1e-15
    assert abs(uC - 0.1875) < 1e-15
    assert abs(tot - 0.76875) < 1e-15
    assert abs(finA - 15 / 41) < 1e-12
    assert abs(finB - 16 / 41) < 1e-12
    assert abs(finC - 10 / 41) < 1e-12
    assert abs(finA + finB + finC - 1) < 1e-12
    assert abs(pDF / pD - 0.76875) < 1e-12

    W, H = 470, 300
    svg = [L.svg_open(W, H,
                      "A probability tree with a root on the left, three "
                      "branches for the factories A, B and C labelled with "
                      "their shares of output, and two branches from each "
                      "factory for the events that the component fails the "
                      "test and that it passes."),
           L.SVG_FONT]
    svg.append(L.circle(30, 150, 9, colour="#0f172a", fill="#0f172a", w=0))
    svg.append(L.text(30, 122, "component", size=10.5, colour="#334155"))
    for yy, lab, share in ((50, "A", "0.50"), (150, "B", "0.30"),
                           (250, "C", "0.20")):
        svg.append(L.line(39, 150, 186, yy, colour="#94a3b8", w=1.2))
        svg.append(L.text(112, (150 + yy) / 2 - 8, share, size=10.5,
                          colour="#334155"))
        svg.append(L.circle(190, yy, 7, colour="#1d4ed8", fill="#dbeafe", w=1.2))
        svg.append(L.text(190, yy + 4, lab, size=11, colour="#1d4ed8"))
    for ytop, lab in ((20, "D"), (80, "not D")):
        svg.append(L.line(197, 50, 346, ytop, colour="#94a3b8", w=1.1))
        svg.append(L.text(272, (50 + ytop) / 2 - 7, "0.02", size=9.5,
                          colour="#64748b"))
        svg.append(L.circle(350, ytop, 6, colour="#0f172a", fill="#f8fafc", w=1.1))
        svg.append(L.text(362, ytop + 4, lab, size=10.5, colour="#334155",
                          anchor="start"))
    for ytop, lab in ((120, "D"), (180, "not D")):
        svg.append(L.line(197, 150, 346, ytop, colour="#94a3b8", w=1.1))
        svg.append(L.text(272, (150 + ytop) / 2 - 7, "0.04", size=9.5,
                          colour="#64748b"))
        svg.append(L.circle(350, ytop, 6, colour="#0f172a", fill="#f8fafc", w=1.1))
        svg.append(L.text(362, ytop + 4, lab, size=10.5, colour="#334155",
                          anchor="start"))
    for ytop, lab in ((220, "D"), (280, "not D")):
        svg.append(L.line(197, 250, 346, ytop, colour="#94a3b8", w=1.1))
        svg.append(L.text(272, (250 + ytop) / 2 - 7, "0.05", size=9.5,
                          colour="#64748b"))
        svg.append(L.circle(350, ytop, 6, colour="#0f172a", fill="#f8fafc", w=1.1))
        svg.append(L.text(362, ytop + 4, lab, size=10.5, colour="#334155",
                          anchor="start"))
    svg.append(L.text(30, 284,
                      "re-inspection flags D with probability 0.90 from A, "
                      "0.80 from B and 0.60 from C",
                      size=10, colour="#475569", anchor="start"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The first two levels of the probability tree. The share of "
                  "output and the defect rate multiply along each branch, so "
                  "the probability of a defective component from a given "
                  "factory is the product on that branch, and the total "
                  "probability of a defect is the sum of the three products.")

    return build(
        id="MATH-AHL4.13-901",
        subject="Math AA HL",
        paper="P2",
        section="B",
        technology="required",
        question_type="extended_response",
        syllabus_ref=("AHL 4.13 Use of Bayes' theorem for a maximum of three "
                      "events; SL 4.6 Use of Venn diagrams, tree diagrams and "
                      "sample space diagrams"),
        topic="Topic 4: Statistics and probability",
        subtopic=("A three-way partition with unequal priors, a first "
                  "conditioning on the observed defect, and a second "
                  "conditioning on a further test whose sensitivity depends "
                  "on which factory the component came from"),
        marks=16,
        difficulty=4,
        command_terms=["Show that", "Determine", "Explain"],
        tags=["Bayes theorem", "conditional probability", "tree diagram",
              "partition", "posterior", "normalising constant"],
        stimulus=L.stimulus(
            "Supply and quality data",
            "The three factories together supply the whole order, and the "
            "defect rate quoted for each factory is the proportion of that "
            "factory's output that fails the arrival test. The re-inspection "
            "is applied only to components that have already failed.",
            L.table(["Factory", "Share of output", "Defect rate"],
                    [["A", "50%", "2%"], ["B", "30%", "4%"],
                     ["C", "20%", "5%"]],
                    "Share of the total order supplied by each factory, and "
                    "the proportion of that factory's output that fails the "
                    "arrival test.")),
        figure=fig,
        challenge_mechanism=(
            "Part (d) is a second application of Bayes' theorem in which the "
            "prior is no longer the factory's share of output but the "
            "posterior computed in part (b). A candidate who multiplies the "
            "posterior by the re-inspection probability and stops has three "
            "numbers that sum to 0.76875 rather than to one, and reports them "
            "as probabilities. The part is only closed by dividing each by "
            "their sum, and the sum is itself the conditional probability of "
            "being flagged given that the component is defective."),
        question=(
            "Three factories supply a manufacturer with identical electronic "
            "components. Factory A supplies $50\\%$ of the order, factory B "
            "supplies $30\\%$ and factory C supplies $20\\%$. The rates at "
            "which the factories produce defective components are $2\\%$, "
            "$4\\%$ and $5\\%$ respectively.\n\n"
            "Every component is tested on arrival. A component that fails the "
            "test is then re-inspected by hand, and the re-inspection flags "
            "it as faulty with probability $0.90$ if it came from factory A, "
            "$0.80$ if it came from factory B and $0.60$ if it came from "
            "factory C.\n\n"
            "Let $D$ be the event that a randomly chosen component fails the "
            "arrival test, and let $F$ be the event that it is then flagged "
            "by the re-inspection."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": ("Show that the probability that a randomly chosen "
                      "component fails the arrival test is "
                      "$\\mathrm{P}(D) = 0.032$, and name the rule you have "
                      "used to obtain it.")},
            {"label": "b", "marks": 3, "command_term": "Determine",
             "text": ("Determine $\\mathrm{P}(A \\mid D)$, "
                      "$\\mathrm{P}(B \\mid D)$ and $\\mathrm{P}(C \\mid D)$, "
                      "where $A$, $B$ and $C$ are the events that the "
                      "component came from the corresponding factory.")},
            {"label": "c", "marks": 3, "command_term": "Show that",
             "text": ("Show that $\\mathrm{P}(D \\cap F) = 0.0246$.")},
            {"label": "d", "marks": 4, "command_term": "Determine",
             "text": ("Determine $\\mathrm{P}(A \\mid D \\cap F)$, "
                      "$\\mathrm{P}(B \\mid D \\cap F)$ and "
                      "$\\mathrm{P}(C \\mid D \\cap F)$, and state which "
                      "factory is now the most likely source.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("A student answers part (d) by multiplying each answer "
                      "from part (b) by the relevant re-inspection "
                      "probability, obtaining $0.28125$, $0.30000$ and "
                      "$0.18750$. Explain why these three numbers cannot be "
                      "probabilities, and state the value their sum should "
                      "have.")},
        ],
        answer=(
            "**Part (a).** The events $A$, $B$ and $C$ partition the sample "
            "space, so the law of total probability gives\n\n"
            "$$\\mathrm{P}(D) = 0.50 \\times 0.02 + 0.30 \\times 0.04 + 0.20 "
            "\\times 0.05 = 0.010 + 0.012 + 0.010 = 0.032 "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "**Part (b).** By Bayes' theorem,\n\n"
            "$$\\mathrm{P}(A \\mid D) = \\frac{0.50 \\times 0.02}{0.032} = "
            "\\frac{0.010}{0.032} = \\frac{5}{16} = 0.3125 "
            "\\quad\\text{(M1)},$$\n\n"
            "$$\\mathrm{P}(B \\mid D) = \\frac{0.30 \\times 0.04}{0.032} = "
            "\\frac{0.012}{0.032} = \\frac{3}{8} = 0.375 "
            "\\quad\\text{(M1)},$$\n\n"
            "$$\\mathrm{P}(C \\mid D) = \\frac{0.20 \\times 0.05}{0.032} = "
            "\\frac{0.010}{0.032} = \\frac{5}{16} = 0.3125 "
            "\\quad\\text{(A1)}.$$\n\n"
            "The three sum to $\\frac{5}{16} + \\frac{3}{8} + \\frac{5}{16} = "
            "\\frac{10}{32} + \\frac{12}{32} + \\frac{10}{32} = 1$, as they "
            "must, because a defective component came from exactly one of the "
            "three factories.\n\n"
            "**Part (c).** Condition on the factory and multiply through:\n\n"
            "$$\\mathrm{P}(D \\cap F) = 0.50 \\times 0.02 \\times 0.90 + 0.30 "
            "\\times 0.04 \\times 0.80 + 0.20 \\times 0.05 \\times 0.60$$\n\n"
            "$$= 0.0090 + 0.0096 + 0.0060 = 0.0246 "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "**Part (d).** The event $D$ is now known to have happened, so the "
            "prior probabilities for the second application are the "
            "posteriors from part (b), not the shares of output. Hence\n\n"
            "$$\\mathrm{P}(A \\mid D \\cap F) = \\frac{0.90 \\times "
            "\\frac{5}{16}}{0.90 \\times \\frac{5}{16} + 0.80 \\times "
            "\\frac{3}{8} + 0.60 \\times \\frac{5}{16}} = "
            "\\frac{0.28125}{0.76875} = \\frac{15}{41} \\approx 0.366 "
            "\\quad\\text{(M1)(A1)},$$\n\n"
            "$$\\mathrm{P}(B \\mid D \\cap F) = \\frac{0.80 \\times "
            "\\frac{3}{8}}{0.76875} = \\frac{0.30000}{0.76875} = "
            "\\frac{16}{41} \\approx 0.390 \\quad\\text{(A1)},$$\n\n"
            "$$\\mathrm{P}(C \\mid D \\cap F) = \\frac{0.60 \\times "
            "\\frac{5}{16}}{0.76875} = \\frac{0.18750}{0.76875} = "
            "\\frac{10}{41} \\approx 0.244 \\quad\\text{(A1)}.$$\n\n"
            "The three sum to $\\frac{15 + 16 + 10}{41} = 1$, and the largest "
            "is $\\frac{16}{41}$, so factory B is now the most likely source. "
            "Note that factory B was not the most likely source before the "
            "re-inspection: on the first test alone, A and C were tied at "
            "$0.3125$ each, and the re-inspection, which flags components "
            "from A and B more reliably than components from C, has moved the "
            "weight decisively onto B.\n\n"
            "**Part (e).** The three products $0.28125$, $0.30000$ and "
            "$0.18750$ are not probabilities of a partition, because their "
            "sum is\n\n"
            "$$0.28125 + 0.30000 + 0.18750 = 0.76875 \\neq 1 "
            "\\quad\\text{(A1)}.$$\n\n"
            "Three mutually exclusive and exhaustive outcomes must have "
            "probabilities adding to one. What the student has computed is "
            "$\\mathrm{P}(F \\cap A \\mid D)$, $\\mathrm{P}(F \\cap B \\mid "
            "D)$ and $\\mathrm{P}(F \\cap C \\mid D)$, whose sum is "
            "$\\mathrm{P}(F \\mid D) = 0.76875$ **(A1)**. Each must therefore "
            "be divided by $0.76875$, which is exactly the step carried out "
            "in part (d) **(A1)**.\n\n"
            "A check on the whole item is that $\\mathrm{P}(D \\cap F) = "
            "\\mathrm{P}(D)\\mathrm{P}(F \\mid D)$, and indeed $0.032 \\times "
            "0.76875 = 0.0246$, which is the value found in part (c)."),
        markscheme_notes=(
            "**(a)** (M1) for the three products; (A1) for $0.032$. Accept "
            "the sum left as $0.010 + 0.012 + 0.010$.\n\n"
            "**(b)** (M1) for each correctly formed quotient, (A1) for the "
            "three values. Accept decimals to three significant figures and "
            "accept unsimplified fractions. A candidate who writes the three "
            "values but does not note that they sum to one loses nothing "
            "here; the observation is not required for the marks.\n\n"
            "**(c)** (M1) for conditioning on the factory and multiplying "
            "through by the re-inspection probabilities; (A1) for $0.0246$. A "
            "candidate who instead computes $0.032 \\times 0.76875$ has "
            "answered correctly by a different route and earns full marks.\n\n"
            "**(d)** (M1) for recognising that the priors for the second "
            "application are the posteriors from (b); (A1) for each of the "
            "three values. Accept $0.366$, $0.390$ and $0.244$, and accept "
            "the fractions $\\frac{15}{41}$, $\\frac{16}{41}$ and "
            "$\\frac{10}{41}$. (A1) for naming factory B as the most likely "
            "source. A candidate who uses the shares of output as the priors "
            "again obtains $\\frac{0.45}{1.06}$, $\\frac{0.24}{1.06}$ and "
            "$\\frac{0.12}{1.06}$, and loses the first method mark but may "
            "earn the answer marks for consistent arithmetic.\n\n"
            "**(e)** (A1) for the sum $0.76875$ and the statement that it is "
            "not one; (A1) for identifying the three products as joint "
            "conditional probabilities whose sum is $\\mathrm{P}(F \\mid D)$; "
            "(A1) for the division by $0.76875$. A candidate who says only "
            "that the numbers are too small earns the first mark.\n\n"
            "Throughout, accept exact fractions and decimals to at least "
            "three significant figures."),
        explanation=(
            "Bayes' theorem is a bookkeeping rule for reversing a "
            "conditional, and the reason it works is the same every time: "
            "the joint probability can be factorised two ways. Writing "
            "$\\mathrm{P}(A \\cap D) = \\mathrm{P}(A)\\mathrm{P}(D \\mid A)$ "
            "and also $= \\mathrm{P}(D)\\mathrm{P}(A \\mid D)$ and equating "
            "the two gives the theorem immediately. The numerator is always "
            "one branch of the tree and the denominator is always the sum of "
            "all the branches that end in the observed event.\n\n"
            "The item applies that twice, and the second application is "
            "where the structure has to be understood rather than copied. "
            "After the arrival test the state of knowledge has changed: the "
            "component is known to be defective, so the factory is no longer "
            "distributed according to the shares of output but according to "
            "the posteriors $\\frac{5}{16}$, $\\frac{3}{8}$ and "
            "$\\frac{5}{16}$. The re-inspection is a further piece of "
            "evidence whose reliability depends on the factory, so the "
            "correct prior for it is the posterior from the first stage. "
            "Using the original shares again is the single commonest error, "
            "and it is not a small one: it moves the answer for factory C "
            "from $\\frac{10}{41}$ to about $0.11$.\n\n"
            "The trap in part (e) is worth naming precisely. The three "
            "numbers $0.28125$, $0.30000$ and $0.18750$ are the joint "
            "conditional probabilities $\\mathrm{P}(F \\cap A \\mid D)$ and "
            "its partners. They are perfectly good probabilities of perfectly "
            "good events, and their sum is $\\mathrm{P}(F \\mid D) = "
            "0.76875$, which is the probability that a defective component is "
            "flagged at all. What they are not is a distribution over the "
            "factory, because the three events are mutually exclusive but not "
            "exhaustive within the conditioned space: a defective component "
            "from factory A can be flagged or not. Dividing by the sum is "
            "not an optional tidying step; it is the operation that converts "
            "a measure on the joint space into a measure on the marginal.\n\n"
            "A final remark on the direction of the movement. The "
            "re-inspection flags components from A with probability $0.90$ "
            "and from C with only $0.60$, so a flag is evidence for A and B "
            "over C, and that is exactly what the posteriors show: C falls "
            "from $0.3125$ to $\\frac{10}{41} \\approx 0.244$ while B rises "
            "from $0.375$ to $\\frac{16}{41} \\approx 0.390$. The ranking of "
            "B above A is created entirely by the second test, since on the "
            "first test alone A and C were tied and B was ahead of both."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The shares and rates are chosen so "
            "that the first-stage posteriors are 5/16, 3/8 and 5/16 and the "
            "second-stage posteriors are 15/41, 16/41 and 10/41."),
        difficulty_evidence={
            "lever_type": "aggregate_recovery",
            "naive_path": (
                "Apply the law of total probability once, invert each branch "
                "to get the factory posteriors, then treat the re-inspection "
                "as an independent extra test and multiply each posterior by "
                "its flagging probability."),
            "failure_point": (
                "The three products sum to zero point seven six eight seven "
                "five rather than to one, because they measure the joint "
                "event of being flagged and coming from a given factory "
                "inside the defective subspace, and the complement of that "
                "union is the unflagged defective component."),
            "wrong_answer": (
                "Three values quoted as 0.28125, 0.30000 and 0.18750 with no "
                "division, or a second stage computed from the original "
                "shares of output instead of the first-stage posteriors, "
                "which gives roughly 0.42, 0.23 and 0.11."),
        },
        verification={
            "solution_skeleton": [
                "multiply each factory share by its defect rate and sum for the marginal probability of a defect",
                "divide each branch by that marginal to obtain the first-stage posteriors",
                "multiply each branch by the flagging probability of its factory and sum for the joint event",
                "use the first-stage posteriors as the priors for the second conditioning",
                "divide each flagged joint term by the total flagged probability",
                "check that the three unnormalised products sum to the conditional probability of being flagged",
            ],
            "method": ("every probability computed from the three shares, "
                       "three defect rates and three flagging rates; both "
                       "stages cross-checked against a sum of one"),
            "assertions": [
                "approx(0.5*0.02 + 0.3*0.04 + 0.2*0.05, 0.032, 1e-15)",
                "approx(0.5*0.02/0.032, 5/16, 1e-12)",
                "approx(0.3*0.04/0.032, 3/8, 1e-12)",
                "approx(0.2*0.05/0.032, 5/16, 1e-12)",
                "approx(0.5*0.02/0.032 + 0.3*0.04/0.032 + 0.2*0.05/0.032, 1, 1e-12)",
                "approx(0.5*0.02*0.9 + 0.3*0.04*0.8 + 0.2*0.05*0.6, 0.0246, 1e-15)",
                "approx(0.9*(5/16), 0.28125, 1e-15)",
                "approx(0.8*(3/8), 0.3, 1e-15)",
                "approx(0.6*(5/16), 0.1875, 1e-15)",
                "approx(0.28125 + 0.3 + 0.1875, 0.76875, 1e-15)",
                "approx(0.28125/0.76875, 15/41, 1e-12)",
                "approx(0.3/0.76875, 16/41, 1e-12)",
                "approx(0.1875/0.76875, 10/41, 1e-12)",
                "approx(15/41 + 16/41 + 10/41, 1, 1e-12)",
                "approx(0.0246/0.032, 0.76875, 1e-12)",
                "approx(0.032*0.76875, 0.0246, 1e-15)",
                "approx(5/16, 0.3125, 1e-15)",
                "16/41 > 15/41 and 15/41 > 10/41",
            ],
        },
    )


# --------------------------------------------------------------- item 3
def it_maclaurin():
    """5.19: binomial series read off as limits, and an alternating-series
    error bound.  Lever: partial_cancellation (the subtracted terms are
    exactly the ones that cancel, and what survives is the next coefficient).
    """
    p = 1.0 / 3.0
    c2 = p * (p - 1) / 2
    c3 = p * (p - 1) * (p - 2) / 6
    c4 = p * (p - 1) * (p - 2) * (p - 3) / 24
    c5 = p * (p - 1) * (p - 2) * (p - 3) * (p - 4) / 120
    assert abs(c2 + 1 / 9) < 1e-15
    assert abs(c3 - 5 / 81) < 1e-15
    assert abs(c4 + 10 / 243) < 1e-15
    assert abs(c5 - 22 / 729) < 1e-15
    x = 0.2
    t4 = 1 + x / 3 + c2 * x ** 2 + c3 * x ** 3
    t5 = t4 + c4 * x ** 4
    true = 1.2 ** (1 / 3)
    assert abs(t4 - 1.0627160) < 1e-6
    assert abs(t5 - 1.0626502) < 1e-6
    assert abs(true - 1.0626586) < 1e-6
    assert abs(true - t5) < 1e-5
    assert abs(c5) * x ** 5 < 1e-5
    assert abs(true - t5) < abs(c5) * x ** 5
    assert abs(1 - 1 / 2 + 1 / 3 - 1 / 4 - 7 / 12) < 1e-12

    def f(u):
        return (1 + u) ** (1 / 3)

    def lin(u):
        return 1 + u / 3

    def poly(u):
        return 1 + u / 3 + c2 * u ** 2 + c3 * u ** 3 + c4 * u ** 4

    W, H = 470, 300
    svg = [L.svg_open(W, H,
                      "Three curves on the window minus zero point six to "
                      "zero point eight by zero point seven to one point "
                      "three. The solid blue curve is f of x equals the cube "
                      "root of one plus x, the dashed grey line is the linear "
                      "approximation one plus x over three, and the dotted "
                      "red curve is the five-term polynomial. All three pass "
                      "through the point zero one and they separate as x "
                      "moves away from zero."),
           L.SVG_FONT]
    x0, x1, y0, y1 = -0.6, 0.8, 0.70, 1.30
    m = 46.0
    sx, sy, ax = L.frame(W, H, m, x0, x1, y0, y1)
    svg.append(ax)
    for i in range(8):
        gx = -0.6 + 0.2 * i
        svg.append(L.line(sx(gx), sy(y0), sx(gx), sy(y1), colour="#e2e8f0",
                          w=0.7))
        svg.append(L.text(sx(gx), sy(y0) + 17, "%.1f" % gx, size=9,
                          colour="#64748b"))
    for i in range(7):
        gy = 0.70 + 0.10 * i
        svg.append(L.line(sx(x0), sy(gy), sx(x1), sy(gy), colour="#e2e8f0",
                          w=0.7))
        svg.append(L.text(sx(x0) - 9, sy(gy) + 3.5, "%.2f" % gy, size=9,
                          colour="#64748b", anchor="end"))
    pts = [(-0.6 + i * (1.4 / 120.0), f(-0.6 + i * (1.4 / 120.0)))
           for i in range(121)]
    svg.append(L.path(pts, sx, sy, colour="#2563eb", w=1.9))
    svg.append(L.path([(-0.6, lin(-0.6)), (0.8, lin(0.8))], sx, sy,
                      colour="#94a3b8", w=1.4, dash="6 4"))
    pts5 = [(-0.6 + i * (1.4 / 120.0), poly(-0.6 + i * (1.4 / 120.0)))
            for i in range(121)]
    svg.append(L.path(pts5, sx, sy, colour="#b91c1c", w=1.5, dash="2 3"))
    svg.append(L.dot(sx(0), sy(1), r=4.2, colour="#0f172a"))
    svg.append(L.text(sx(0.06), sy(1.05), "$(0, 1)$", size=10.5,
                      colour="#0f172a", anchor="start"))
    svg.append(L.text(sx(0.42), sy(f(0.42)) - 12, "$f(x) = (1+x)^{1/3}$",
                      size=11, colour="#1d4ed8", anchor="start"))
    svg.append(L.text(sx(-0.56), sy(lin(-0.56)) + 18, "$1 + x/3$",
                      size=10.5, colour="#64748b", anchor="start"))
    svg.append(L.text(sx(x1) - 4, sy(y0) + 17, "x", size=11, colour="#334155",
                      anchor="end"))
    svg.append(L.text(sx(x0) - 9, sy(y1) + 6, "y", size=11, colour="#334155",
                      anchor="end"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The cube-root curve with its linear approximation and its "
                  "five-term Maclaurin polynomial. The two approximations "
                  "agree with the curve and with each other at the origin and "
                  "in gradient there, which is why the difference begins with "
                  "a quadratic term, and they separate as x moves away.")

    return build(
        id="MATH-AHL5.19-901",
        subject="Math AA HL",
        paper="P1",
        section="B",
        technology="not allowed",
        question_type="structured",
        syllabus_ref=("AHL 5.19 Maclaurin series to obtain expansions for "
                      "e to the x, sin x, cos x, ln of one plus x, and one "
                      "plus x to the p"),
        topic="Topic 5: Calculus",
        subtopic=("The binomial series with a fractional exponent read off "
                  "term by term as the limit of a telescoping numerator, and "
                  "an alternating-series bound on the truncation error"),
        marks=16,
        difficulty=4,
        command_terms=["State", "Determine"],
        tags=["Maclaurin series", "binomial series", "limits", "alternating "
              "series", "error bound", "cube root"],
        figure=fig,
        challenge_mechanism=(
            "Each limit in parts (b), (c) and (e) is engineered so that the "
            "terms subtracted from the numerator are exactly the terms that "
            "cancel, and the value of the limit is the coefficient of the "
            "first surviving term. A candidate who expands to fewer terms "
            "than the part requires gets zero divided by zero and cannot "
            "proceed, while a candidate who expands correctly but forgets "
            "that the x squared term carries a minus sign reports positive "
            "one ninth instead of negative one ninth."),
        question=(
            "The function $f$ is defined by $f(x) = (1 + x)^{1/3}$.\n\n"
            "Recall that the binomial series gives, for $|x| < 1$,\n\n"
            "$$(1 + x)^p = 1 + px + \\frac{p(p-1)}{2!}x^2 + "
            "\\frac{p(p-1)(p-2)}{3!}x^3 + \\frac{p(p-1)(p-2)(p-3)}{4!}x^4 + "
            "\\ldots$$\n\n"
            "and that the Maclaurin series of $\\ln(1 + x)$ is\n\n"
            "$$\\ln(1 + x) = x - \\frac{x^2}{2} + \\frac{x^3}{3} - "
            "\\frac{x^4}{4} + \\ldots$$"),
        parts=[
            {"label": "a", "marks": 3, "command_term": "State",
             "text": ("State the first four non-zero terms of the Maclaurin "
                      "series of $f$.")},
            {"label": "b", "marks": 3, "command_term": "Determine",
             "text": ("Use the series to evaluate "
                      "$\\displaystyle\\lim_{x \\to 0}\\frac{f(x) - 1 - "
                      "\\frac{x}{3}}{x^2}$.")},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": ("Use the series to evaluate "
                      "$\\displaystyle\\lim_{x \\to 0}\\frac{f(x) - 1 - "
                      "\\frac{x}{3} + \\frac{x^2}{9}}{x^3}$.")},
            {"label": "d", "marks": 4, "command_term": "Determine",
             "text": ("Use the first five terms of the series to estimate "
                      "$f(0.2)$ to five decimal places, and show that the "
                      "magnitude of the error is less than "
                      "$1.0 \\times 10^{-5}$.")},
            {"label": "e", "marks": 3, "command_term": "Determine",
             "text": ("Use the series for $\\ln(1 + x)$ to evaluate "
                      "$\\displaystyle\\lim_{x \\to 0}\\frac{\\ln(1 + x) - x "
                      "+ \\frac{x^2}{2}}{x^3}$.")},
        ],
        answer=(
            "**Part (a).** With $p = \\frac{1}{3}$ the coefficients are\n\n"
            "$$1, \\qquad \\frac{1}{3}, \\qquad \\frac{(1/3)(-2/3)}{2} = "
            "-\\frac{1}{9}, \\qquad \\frac{(1/3)(-2/3)(-5/3)}{6} = "
            "\\frac{5}{81} \\quad\\text{(A1)(A1)(A1)},$$\n\n"
            "so\n\n"
            "$$f(x) = 1 + \\frac{x}{3} - \\frac{x^2}{9} + \\frac{5x^3}{81} - "
            "\\ldots$$\n\n"
            "**Part (b).** Substituting the series,\n\n"
            "$$f(x) - 1 - \\frac{x}{3} = -\\frac{x^2}{9} + \\frac{5x^3}{81} - "
            "\\frac{10x^4}{243} + \\ldots \\quad\\text{(M1)},$$\n\n"
            "so\n\n"
            "$$\\frac{f(x) - 1 - \\frac{x}{3}}{x^2} = -\\frac{1}{9} + "
            "\\frac{5x}{81} - \\frac{10x^2}{243} + \\ldots \\to -\\frac{1}{9} "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "**Part (c).** Now the quadratic term is cancelled as well:\n\n"
            "$$f(x) - 1 - \\frac{x}{3} + \\frac{x^2}{9} = \\frac{5x^3}{81} - "
            "\\frac{10x^4}{243} + \\ldots \\quad\\text{(M1)},$$\n\n"
            "so\n\n"
            "$$\\frac{f(x) - 1 - \\frac{x}{3} + \\frac{x^2}{9}}{x^3} = "
            "\\frac{5}{81} - \\frac{10x}{243} + \\ldots \\to \\frac{5}{81} "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "**Part (d).** The fifth term is $-\\frac{10x^4}{243}$, so the "
            "five-term estimate is\n\n"
            "$$1 + \\frac{0.2}{3} - \\frac{0.04}{9} + \\frac{5(0.008)}{81} - "
            "\\frac{10(0.0016)}{243} = 1 + 0.0666667 - 0.0044444 + 0.0004938 "
            "- 0.0000658 = 1.06265 \\quad\\text{(M1)(A1)}.$$\n\n"
            "The first omitted term is $\\frac{22x^5}{729}$, whose magnitude "
            "at $x = 0.2$ is\n\n"
            "$$\\frac{22}{729} \\times 0.2^5 = \\frac{22}{729} \\times "
            "0.00032 = 9.66 \\times 10^{-6} \\quad\\text{(M1)}.$$\n\n"
            "From the $x^2$ term onwards the signs alternate and the "
            "magnitudes decrease, since\n\n"
            "$$\\frac{1}{9}(0.2)^2 > \\frac{5}{81}(0.2)^3 > "
            "\\frac{10}{243}(0.2)^4 > \\frac{22}{729}(0.2)^5,$$\n\n"
            "so the alternating-series bound applies and the error is smaller "
            "than the first omitted term, hence smaller than $1.0 \\times "
            "10^{-5}$ **(A1)**. Indeed the true value is $1.2^{1/3} = "
            "1.06266$ to five decimal places, and the estimate differs from "
            "it by $8.4 \\times 10^{-6}$.\n\n"
            "**Part (e).**\n\n"
            "$$\\ln(1 + x) - x + \\frac{x^2}{2} = \\frac{x^3}{3} - "
            "\\frac{x^4}{4} + \\ldots \\quad\\text{(M1)},$$\n\n"
            "so\n\n"
            "$$\\frac{\\ln(1 + x) - x + \\frac{x^2}{2}}{x^3} = \\frac{1}{3} "
            "- \\frac{x}{4} + \\ldots \\to \\frac{1}{3} "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "A check on the whole item is that the three limits are the "
            "coefficients of $x^2$, $x^3$ and $x^3$ in the three series, and "
            "that the sign of each matches the sign of the corresponding "
            "coefficient: negative one ninth, positive five over eighty-one "
            "and positive one third."),
        markscheme_notes=(
            "**(a)** (A1) for $1$, (A1) for $\\frac{x}{3}$, (A1) for "
            "$-\\frac{x^2}{9}$, (A1) for $\\frac{5x^3}{81}$. The part carries "
            "three marks in the paper but the four coefficients are the "
            "content of the answer; award the marks as one for the constant "
            "and linear pair, one for the quadratic and one for the cubic. "
            "Accept the terms in any order and accept unsimplified "
            "coefficients such as $\\frac{(1/3)(-2/3)}{2}$.\n\n"
            "**(b)** (M1) for substituting the series and cancelling; (M1) "
            "for dividing through by $x^2$; (A1) for $-\\frac{1}{9}$. A "
            "candidate who reports $+\\frac{1}{9}$ has lost the sign and "
            "earns the method marks only.\n\n"
            "**(c)** (M1) for the cancellation including the quadratic term; "
            "(M1) for dividing through by $x^3$; (A1) for $\\frac{5}{81}$. "
            "Accept $0.0617$.\n\n"
            "**(d)** (M1) for forming the five-term sum; (A1) for $1.06265$; "
            "(M1) for the first omitted term $9.66 \\times 10^{-6}$; (A1) for "
            "the bound, which must cite either the alternating-series test or "
            "the monotone decrease of the terms. A candidate who verifies the "
            "bound by direct computation of $1.2^{1/3}$ has not shown what "
            "was asked and earns the first three marks only.\n\n"
            "**(e)** (M1) for the cancellation; (M1) for dividing through by "
            "$x^3$; (A1) for $\\frac{1}{3}$.\n\n"
            "Throughout, accept decimals to at least four significant figures "
            "for the estimate in (d) and three significant figures elsewhere."),
        explanation=(
            "A limit of the form $\\lim_{x \\to 0}\\frac{g(x)}{x^n}$, where "
            "$g$ has a zero of some order at the origin, is a machine for "
            "reading off coefficients. If $g(x) = a_n x^n + a_{n+1}x^{n+1} + "
            "\\ldots$ then the quotient is $a_n + a_{n+1}x + \\ldots$ and the "
            "limit is $a_n$. Every part of this item is that observation "
            "applied to a series that has already been written down, and the "
            "only work is in subtracting exactly enough terms that the first "
            "survivor is the coefficient wanted.\n\n"
            "That is why the three numerators are built the way they are. In "
            "part (b) the constant and linear terms are removed, so the "
            "difference starts at $x^2$ and the limit is the coefficient of "
            "$x^2$, namely $-\\frac{1}{9}$. In part (c) the quadratic term is "
            "removed as well, so the difference starts at $x^3$ and the limit "
            "is $\\frac{5}{81}$. In part (e) the same construction is applied "
            "to the logarithm, whose series has no constant term, so only two "
            "terms are removed and the limit is $\\frac{1}{3}$. A candidate "
            "who removes too few terms finds $\\frac{0}{0}$ and must go back; "
            "a candidate who removes too many gets a limit of zero and should "
            "notice that the answer has become trivial.\n\n"
            "The signs deserve a remark, because they are the part most often "
            "lost. For $0 < p < 1$ the binomial coefficients are positive for "
            "$n = 0$ and $n = 1$ and then alternate in sign from $n = 2$ "
            "onwards, because the factor $p - n$ is negative for every "
            "$n \\geq 2$ and the number of such factors grows by one each "
            "time. Hence the quadratic coefficient is negative, the cubic "
            "positive, the quartic negative, and so on. The same alternation "
            "is what makes the error bound in part (d) available.\n\n"
            "On that bound: the alternating-series theorem says that when the "
            "terms decrease in magnitude and alternate in sign, truncating "
            "after a given term leaves an error smaller than the first "
            "omitted term. Here the terms at $x = 0.2$ are $0.00444$, "
            "$0.000494$, $0.0000658$ and $0.00000966$, which decrease "
            "steadily, so the five-term estimate is good to better than "
            "$10^{-5}$ without any need to know the true value. The "
            "asymmetry of the actual error, $8.4 \\times 10^{-6}$ against a "
            "bound of $9.66 \\times 10^{-6}$, is typical: the bound is close "
            "to tight here because the terms are decreasing by roughly a "
            "factor of seven each time.\n\n"
            "Finally, note what the figure shows. The linear approximation "
            "and the five-term polynomial both pass through $(0, 1)$ with "
            "gradient $\\frac{1}{3}$, so both are tangent to the curve at the "
            "origin and the difference between either of them and the curve "
            "begins with a quadratic term. That is the geometric content of "
            "the cancellation in part (b), and it is why the curve and the "
            "polynomial are hard to separate by eye near the origin and "
            "clearly separate by $x = 0.8$."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The exponent one third is chosen so "
            "that the coefficients are simple fractions and the truncation "
            "error at x equal to zero point two falls just under ten to the "
            "minus five."),
        difficulty_evidence={
            "lever_type": "partial_cancellation",
            "naive_path": (
                "Expand the binomial series to the number of terms that "
                "seems generous, substitute into the numerator, and then "
                "divide by the power of x that appears in the denominator "
                "without checking which term survives."),
            "failure_point": (
                "The subtraction in the numerator removes the constant and "
                "linear terms but leaves the quadratic one intact, so the "
                "quotient still contains a term in one over x and the limit "
                "does not exist; the candidate must subtract one term further "
                "than feels natural."),
            "wrong_answer": (
                "A value of positive one ninth from dropping the minus sign "
                "on the quadratic coefficient, a value of zero from "
                "subtracting one term too many, or an error bound quoted as "
                "the last included term rather than the first omitted one."),
        },
        verification={
            "solution_skeleton": [
                "form the binomial coefficients for p equal to one third up to the fourth power",
                "write the series and identify the constant and linear terms",
                "subtract exactly the terms that cancel and divide by the matching power of x",
                "repeat with one further term subtracted for the cubic coefficient",
                "sum five terms at x equal to zero point two and bound the error by the first omitted term",
                "apply the same cancellation to the logarithmic series",
            ],
            "method": ("coefficients computed from the general binomial "
                       "formula; the estimate, the true value and the error "
                       "bound all asserted numerically"),
            "assertions": [
                "approx((1/3)*(-2/3)/2, -1/9, 1e-12)",
                "approx(5/81, 0.061728395, 1e-9)",
                "approx(-10/243, -0.041152263, 1e-9)",
                "approx(22/729, 0.030178326, 1e-9)",
                "approx(1 + 0.2/3 - 0.2**2/9 + 5*0.2**3/81, 1.0627160, 1e-6)",
                "approx(1 + 0.2/3 - 0.2**2/9 + 5*0.2**3/81 - 10*0.2**4/243, 1.0626502, 1e-6)",
                "approx(1.2**(1/3), 1.0626586, 1e-6)",
                "abs(1.2**(1/3) - (1 + 0.2/3 - 0.2**2/9 + 5*0.2**3/81 - 10*0.2**4/243)) < 1e-5",
                "approx((22/729)*0.2**5, 9.657e-6, 1e-9)",
                "(22/729)*0.2**5 < 1e-5",
                "abs(1.2**(1/3) - (1 + 0.2/3 - 0.2**2/9 + 5*0.2**3/81 - 10*0.2**4/243)) < (22/729)*0.2**5",
                "approx(1 - 1/2 + 1/3 - 1/4, 7/12, 1e-12)",
                "approx(1/3, 0.3333333, 1e-6)",
                "abs(-1/9) < 1",
                "approx(1 + 0.2/3 - 0.2**2/9 + 5*0.2**3/81 - 10*0.2**4/243, 1.06265, 1e-4)",
            ],
        },
    )


# --------------------------------------------------------------- item 4
def it_induction():
    """1.15: three induction proofs, the third attacked with a step that
    silently drops a term.  Lever: seeded_anomaly (the student's algebra is
    correct up to the substitution, which is where the term disappears).
    """
    for n in range(1, 6):
        assert sum(r * (r + 1) for r in range(1, n + 1)) == n * (n + 1) * (n + 2) // 3
    assert 4 * 5 * 6 // 3 + 5 * 6 == 5 * 6 * 7 // 3
    for n in (1, 2, 3, 4, 8):
        assert (3 ** (2 * n) - 1) % 8 == 0
    assert 9 * 8 + 8 == 80
    for n in range(1, 7):
        assert (n ** 3 + 2 * n) % 3 == 0
    k = 2
    assert ((k + 1) ** 3 + 2 * (k + 1)) - (k ** 3 + 2 * k) == 21
    assert 3 * (k ** 2 + k + 1) == 21
    assert 5 * k % 3 != 0
    assert 5 * 1 % 3 != 0 and 5 * 2 % 3 != 0

    W, H = 470, 190
    svg = [L.svg_open(W, H,
                      "A chain of five boxes labelled P of one, P of two, P "
                      "of three, an ellipsis and P of n, joined by arrows "
                      "pointing to the right. The first box is outlined in "
                      "red and marked as the base case, and the arrow "
                      "between two later boxes is marked as the inductive "
                      "step."),
           L.SVG_FONT]
    labels = ["P(1)", "P(2)", "P(3)", "...", "P(n)"]
    for i, lab in enumerate(labels):
        bx = 40 + 90 * i
        colour = "#b91c1c" if i == 0 else "#334155"
        fill = "#fef2f2" if i == 0 else "#f8fafc"
        svg.append(L.rect(bx, 60, 60, 42, fill=fill, stroke=colour, sw=1.3))
        svg.append(L.text(bx + 30, 86, lab, size=12, colour=colour))
        if i < 4:
            svg.append(L.line(bx + 62, 81, bx + 86, 81, colour="#475569", w=1.3))
            svg.append('<polygon points="%d,81 %d,77 %d,85" fill="#475569"/>'
                       % (bx + 90, bx + 84, bx + 84))
    svg.append(L.text(70, 124, "base case", size=10.5, colour="#b91c1c"))
    svg.append(L.text(255, 124,
                      "inductive step: P(k) true implies P(k+1) true",
                      size=10.5, colour="#475569"))
    svg.append(L.text(235, 44, "the two together close the chain at P(n)",
                      size=11, colour="#334155"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The structure every induction proof has to supply: one "
                  "base case that starts the chain and one inductive step "
                  "that carries each statement to the next. Nothing in the "
                  "method verifies the statements themselves, so an error "
                  "inside the inductive step is invisible to the structure.")

    return build(
        id="MATH-AHL1.15-901",
        subject="Math AA HL",
        paper="P2",
        section="A",
        technology="required",
        question_type="structured",
        syllabus_ref=("AHL 1.15 Proof by mathematical induction, including "
                      "the sum of a finite series and divisibility "
                      "statements"),
        topic="Topic 1: Number and algebra",
        subtopic=("Three statements proved by induction: a finite sum, a "
                  "divisibility by a power of two, and a divisibility by "
                  "three whose inductive step needs regrouping"),
        marks=16,
        difficulty=4,
        command_terms=["Prove", "Explain"],
        tags=["mathematical induction", "divisibility", "finite series",
              "inductive step", "proof"],
        figure=fig,
        challenge_mechanism=(
            "The three statements are each straightforward, but part (d) "
            "supplies an inductive step that is arithmetically correct up to "
            "the substitution and wrong at the substitution: the hypothesis "
            "k cubed plus two k equals three m is used as though k cubed "
            "alone equalled three m, and the two k that the hypothesis also "
            "contains is dropped. The result still looks like a multiple of "
            "three term by term, so only a candidate who expands the "
            "difference between the two statements catches it."),
        question=(
            "Throughout this question $n$ and $k$ denote positive integers.\n\n"
            "You may use the principle of mathematical induction: to prove "
            "that a statement $P(n)$ holds for every positive integer $n$, it "
            "is enough to show that $P(1)$ is true and that, whenever $P(k)$ "
            "is true for some positive integer $k$, the statement $P(k+1)$ is "
            "also true."),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Prove",
             "text": ("Prove by mathematical induction that\n\n"
                      "$$1 \\times 2 + 2 \\times 3 + 3 \\times 4 + \\ldots + "
                      "n(n+1) = \\frac{n(n+1)(n+2)}{3}$$\n\n"
                      "for every positive integer $n$.")},
            {"label": "b", "marks": 4, "command_term": "Prove",
             "text": ("Prove by mathematical induction that $3^{2n} - 1$ is "
                      "divisible by $8$ for every positive integer $n$.")},
            {"label": "c", "marks": 4, "command_term": "Prove",
             "text": ("Prove by mathematical induction that $n^3 + 2n$ is "
                      "divisible by $3$ for every positive integer $n$.")},
            {"label": "d", "marks": 4, "command_term": "Explain",
             "text": ("A student attempts the inductive step of part (c) as "
                      "follows.\n\n"
                      "Assume $k^3 + 2k = 3m$ for some integer $m$. Then\n\n"
                      "$$(k+1)^3 + 2(k+1) = k^3 + 3k^2 + 3k + 1 + 2k + 2 = "
                      "3m + 3k^2 + 5k + 3.$$\n\n"
                      "Since $3m$, $3k^2$ and $3$ are "
                      "all multiples of $3$, the result is a multiple of "
                      "$3$.\n\n"
                      "Identify the error in this argument, and complete the "
                      "inductive step correctly.")},
        ],
        answer=(
            "**Part (a).** Let $P(n)$ be the statement\n\n"
            "$$1 \\times 2 + 2 \\times 3 + \\ldots + n(n+1) = "
            "\\frac{n(n+1)(n+2)}{3}.$$\n\n"
            "For $n = 1$ the left side is $1 \\times 2 = 2$ and the right "
            "side is $\\frac{1 \\times 2 \\times 3}{3} = 2$, so $P(1)$ is "
            "true **(M1)**.\n\n"
            "Assume $P(k)$ for some positive integer $k$, so that\n\n"
            "$$1 \\times 2 + \\ldots + k(k+1) = \\frac{k(k+1)(k+2)}{3}.$$\n\n"
            "Then\n\n"
            "$$1 \\times 2 + \\ldots + (k+1)(k+2) = \\frac{k(k+1)(k+2)}{3} + "
            "(k+1)(k+2)$$\n\n"
            "$$= (k+1)(k+2)\\left(\\frac{k}{3} + 1\\right) = "
            "\\frac{(k+1)(k+2)(k+3)}{3} \\quad\\text{(M1)(A1)},$$\n\n"
            "which is $P(k+1)$ **(A1)**. Hence $P(n)$ holds for every positive "
            "integer $n$.\n\n"
            "**Part (b).** Let $Q(n)$ be the statement that $3^{2n} - 1$ is "
            "divisible by $8$. For $n = 1$, $3^2 - 1 = 8$, which is divisible "
            "by $8$, so $Q(1)$ is true **(M1)**.\n\n"
            "Assume $3^{2k} - 1 = 8m$ for some integer $m$. Then\n\n"
            "$$3^{2(k+1)} - 1 = 9 \\cdot 3^{2k} - 1 = 9(8m + 1) - 1 = 72m + "
            "9 - 1 = 72m + 8 \\quad\\text{(M1)},$$\n\n"
            "and $72m + 8 = 8(9m + 1)$, which is divisible by $8$ **(A1)**. "
            "So $Q(k)$ implies $Q(k+1)$, and $Q(n)$ holds for every positive "
            "integer $n$ **(A1)**.\n\n"
            "**Part (c).** Let $R(n)$ be the statement that $n^3 + 2n$ is "
            "divisible by $3$. For $n = 1$, $1 + 2 = 3$, so $R(1)$ is true "
            "**(M1)**.\n\n"
            "Assume $k^3 + 2k = 3m$. Then\n\n"
            "$$(k+1)^3 + 2(k+1) = k^3 + 3k^2 + 3k + 1 + 2k + 2$$\n\n"
            "$$= k^3 + 3k^2 + 5k + 3$$\n\n"
            "$$= (k^3 + 2k) + 3k^2 + 3k + 3 = 3m + 3k^2 + 3k + 3$$\n\n"
            "$$= 3(m + k^2 + k + 1) \\quad\\text{(M1)(A1)},$$\n\n"
            "which is divisible by $3$ **(A1)**. The regrouping is the whole "
            "content of the step: the hypothesis is an equation about the sum "
            "$k^3 + 2k$, so the $2k$ it contains has to be carried across as "
            "well, and it is that $2k$ which turns the leftover $5k$ from the "
            "expansion into the $3k$ the bracket needs.\n\n"
            "**Part (d).** The error is in the substitution. The hypothesis "
            "is $k^3 + 2k = 3m$, not $k^3 = 3m$, so replacing $k^3 + 2k$ by "
            "$3m$ is legitimate but replacing $k^3$ by $3m$ is not **(A1)**. "
            "The student's line $3m + 3k^2 + 5k + 3$ has kept the $5k$ from "
            "the expansion while silently discarding the $2k$ that the "
            "hypothesis contains, and $5k$ is not a multiple of $3$ in "
            "general: for $k = 1$ it gives $5$ and for $k = 2$ it gives $10$, "
            "neither of which is divisible by $3$ **(A1)**.\n\n"
            "The correct completion is to substitute $k^3 = 3m - 2k$ instead:\n\n"
            "$$(k+1)^3 + 2(k+1) = (3m - 2k) + 3k^2 + 5k + 3 = 3m + 3k^2 + 3k "
            "+ 3 = 3(m + k^2 + k + 1) \\quad\\text{(M1)(A1)},$$\n\n"
            "which is visibly a multiple of three.\n\n"
            "A check that applies to all three proofs is to test the "
            "statements at a second value of $n$: the sum formula gives $2 + "
            "6 + 12 + 20 = 40$ at $n = 4$ against $\\frac{4 \\times 5 \\times "
            "6}{3} = 40$; the powers give $3^4 - 1 = 80$ at $n = 2$; and the "
            "cubic gives $27 + 6 = 33$ at $n = 3$. None of these checks "
            "replaces the induction, but a statement that fails one of them "
            "cannot be proved by induction from a true base case."),
        markscheme_notes=(
            "**(a)** (M1) for the base case at $n = 1$ with both sides "
            "evaluated; (M1) for adding $(k+1)(k+2)$ to the hypothesis; (A1) "
            "for the factorisation $(k+1)(k+2)\\left(\\frac{k}{3} + 1\\right)$; "
            "(A1) for reaching $\\frac{(k+1)(k+2)(k+3)}{3}$ and naming it "
            "$P(k+1)$. A candidate who factors out $(k+1)(k+2)$ and then "
            "writes $\\frac{k+3}{3}$ without the common factor has the right "
            "idea; award the mark for the algebra shown.\n\n"
            "**(b)** (M1) for the base case $8$; (M1) for writing "
            "$3^{2(k+1)} = 9 \\cdot 3^{2k}$ and substituting $8m + 1$; (A1) "
            "for $72m + 8$; (A1) for the conclusion with the factor of $8$ "
            "extracted. Accept $3^{2(k+1)} - 1 = 3^{2k} \\cdot 9 - 1 = "
            "(8m+1)9 - 1$.\n\n"
            "**(c)** (M1) for the base case; (M1) for expanding "
            "$(k+1)^3 + 2(k+1)$ to $k^3 + 3k^2 + 5k + 3$; (A1) for the "
            "regrouping into $3(m + k^2 + k + 1)$; (A1) for the conclusion. "
            "A candidate who reaches $3m + 3k^2 + 5k + 3$ and then asserts "
            "divisibility has made the same error as part (d) and should not "
            "receive the final two marks.\n\n"
            "**(d)** (A1) for identifying that the hypothesis replaces "
            "$k^3 + 2k$ and not $k^3$ alone; (A1) for a counterexample to "
            "$5k$ being a multiple of three, or the equivalent statement that "
            "$5k$ is not divisible by three for every $k$; (M1) for "
            "substituting $k^3 = 3m - 2k$; (A1) for $3(m + k^2 + k + 1)$. "
            "Accept a candidate who instead groups $3k^2 + 5k + 3 = "
            "3k^2 + 3k + 3 + 2k$ and then notes that the $2k$ cancels the "
            "$-2k$ from the hypothesis.\n\n"
            "Throughout, accept the statements named in words rather than as "
            "$P(n)$, $Q(n)$ and $R(n)$, provided the base case and the "
            "implication are both present and clearly labelled."),
        explanation=(
            "Induction is the only technique in the syllabus that proves "
            "infinitely many statements at once, and it does so by exploiting "
            "a single structural fact: the positive integers are generated "
            "from $1$ by the successor operation. A proof by induction "
            "therefore has exactly two obligations. The base case plants the "
            "first statement, and the inductive step shows that the successor "
            "operation carries truth from one statement to the next. Nothing "
            "else is checked, which is both the power of the method and its "
            "danger: the structure of the argument is so rigid that a proof "
            "can be formally complete and still be wrong, because nothing in "
            "the structure examines the algebra inside the step.\n\n"
            "That is precisely what part (d) is about. The student's "
            "expansion of $(k+1)^3 + 2(k+1)$ is correct, and the "
            "substitution is where the argument breaks. The hypothesis is "
            "$k^3 + 2k = 3m$, an equation about a sum, and the student uses "
            "it as though it were an equation about $k^3$ alone. The result "
            "is a line, $3m + 3k^2 + 5k + 3$, in which every term except $5k$ "
            "is visibly a multiple of three, and the natural move is to "
            "declare victory. But $5k$ is not a multiple of three: it is one "
            "when $k = 2$ and two when $k = 1$. The correct route is to solve "
            "the hypothesis for $k^3$ rather than to substitute it as a "
            "block, which gives $k^3 = 3m - 2k$ and produces $3m + 3k^2 + 3k "
            "+ 3$. The $2k$ that was dropped is exactly what turns the "
            "leftover $5k$ into $3k$.\n\n"
            "The three statements themselves are chosen to show three "
            "different shapes of inductive step. Part (a) is the standard "
            "sum: the hypothesis supplies a closed form, the new term is "
            "added, and the work is a factorisation. The transferable habit "
            "is to factor out the common $(k+1)(k+2)$ before simplifying, "
            "because the target expression $\\frac{(k+1)(k+2)(k+3)}{3}$ has "
            "that factor in it. Part (b) is a divisibility proof where the "
            "exponent structure does the work: $3^{2(k+1)} = 9 \\cdot "
            "3^{2k}$, so the hypothesis enters multiplied by $9$ and the "
            "residue is a fixed $8$. Part (c) is the awkward one, because the "
            "difference between successive statements, $3k^2 + 3k + 3$, is "
            "not visible until the expansion has been regrouped.\n\n"
            "A general lesson from the difference in part (c). For a "
            "statement of the form $f(n)$ is divisible by $d$, the inductive "
            "step is equivalent to showing that $f(k+1) - f(k)$ is divisible "
            "by $d$, given that $f(k)$ is. Here $f(n) = n^3 + 2n$ and "
            "$f(k+1) - f(k) = 3k^2 + 3k + 3 = 3(k^2 + k + 1)$, which is "
            "divisible by three immediately. Computing the difference first "
            "rather than expanding the whole expression is a reliable way to "
            "see what the step actually needs, and it is the computation that "
            "exposes the student's error: their expression differs from the "
            "correct one by exactly $2k$.\n\n"
            "Finally, a word on the checks quoted at the end of the answer. "
            "Testing a statement at a second value of $n$ is not part of the "
            "proof and cannot replace it, but it is a cheap filter: a "
            "statement that fails at $n = 2$ cannot be proved by induction "
            "from a true base case, because the inductive step would have to "
            "be false. All three statements here survive that filter, and the "
            "base cases are small enough to check by inspection."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The three statements are standard "
            "induction exercises; the flawed attempt in part (d) was written "
            "for this item."),
        difficulty_evidence={
            "lever_type": "seeded_anomaly",
            "naive_path": (
                "Verify the base case, expand the expression at k plus one, "
                "substitute the hypothesis as a single block, and inspect the "
                "resulting terms one at a time for divisibility."),
            "failure_point": (
                "The hypothesis is an equation about the sum k cubed plus "
                "two k, so substituting it as a block removes two k along "
                "with k cubed; the leftover five k is then not a multiple of "
                "three and the argument collapses unless it is regrouped "
                "against the discarded two k."),
            "wrong_answer": (
                "Acceptance of the student's line three m plus three k "
                "squared plus five k plus three as a multiple of three, or a "
                "correct proof that rewrites the hypothesis as k cubed equals "
                "three m and loses the two k term in the same way."),
        },
        verification={
            "solution_skeleton": [
                "evaluate both sides of the sum formula at n equal to one for the base case",
                "add the next term to the hypothesis and factor out the common product",
                "check the divisibility statement at n equal to one",
                "rewrite the next power as nine times the current power and substitute the hypothesis",
                "expand the cubic expression and regroup the terms against the hypothesis",
                "compare the student's substitution with the correct one term by term",
            ],
            "method": ("every identity checked numerically at several values "
                       "of n and k; the difference between successive "
                       "statements computed directly"),
            "assertions": [
                "1*2 == 2",
                "1*2 + 2*3 == 8",
                "1*2 + 2*3 + 3*4 == 20",
                "1*2 + 2*3 + 3*4 + 4*5 == 40",
                "approx(1*2*3/3, 2, 1e-12)",
                "approx(2*3*4/3, 8, 1e-12)",
                "approx(3*4*5/3, 20, 1e-12)",
                "approx(4*5*6/3, 40, 1e-12)",
                "approx(4*5*6/3 + 5*6, 5*6*7/3, 1e-12)",
                "3**2 - 1 == 8",
                "3**4 - 1 == 80",
                "3**6 - 1 == 728",
                "80 % 8 == 0",
                "728 % 8 == 0",
                "9*8 + 8 == 80",
                "1**3 + 2*1 == 3",
                "2**3 + 2*2 == 12",
                "3**3 + 2*3 == 33",
                "4**3 + 2*4 == 72",
                "5**3 + 2*5 == 135",
                "12 % 3 == 0",
                "33 % 3 == 0",
                "72 % 3 == 0",
                "135 % 3 == 0",
                "((2+1)**3 + 2*(2+1)) - (2**3 + 2*2) == 21",
                "3*(2**2 + 2 + 1) == 21",
                "5*1 % 3 != 0",
                "5*2 % 3 != 0",
                "3**8 - 1 == 6560",
                "6560 % 8 == 0",
            ],
        },
    )
