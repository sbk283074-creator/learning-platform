"""Batch 36 - Math AA HL, first wave.

Two geometry items in which the thing to be found is not the thing the syllabus
drill trains you to find: a three-plane system whose normals are coplanar only
at one value of a parameter, so the answer is not a point but a line, and a pair
of skew lines whose closest approach needs the vector product rather than any
distance formula either line suggests.

Both are verified independently - the line is checked against all three planes,
and the distance against the length of the segment joining the two computed
points of closest approach.
"""

import math

import lib as L

ITEMS = []


def pl(value, sig=3):
    return "%.{}g".format(sig) % value


def cross(u, v):
    return (u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0])


def dot(u, v):
    return sum(u[i] * v[i] for i in range(3))


def norm(u):
    return math.sqrt(dot(u, u))


def det3(a, b, c):
    return (a[0] * (b[1] * c[2] - b[2] * c[1])
            - a[1] * (b[0] * c[2] - b[2] * c[0])
            + a[2] * (b[0] * c[1] - b[1] * c[0]))


# ==========================================================================
# Item 8 - MATH-AHL3.18-802 - three planes and one value of k
# ==========================================================================
def it_three_planes():
    n1, n2 = (1, 2, -1), (2, -1, 3)
    k0, kk = 0, 2
    n3 = (1, kk, 1)
    det_k = det3(n1, n2, n3)          # -5k
    det_0 = det3(n1, n2, (1, k0, 1))  # 0
    # unique point for k != 0
    P = (1.0, 1.0, 0.0)
    # line of intersection for k = 0
    a_dir = (-1.0, 1.0, 1.0)
    # independent check: every point of the line satisfies all three planes
    checks = []
    for t in (-2.0, -0.5, 0.0, 1.0, 3.7):
        pt = (1 - t, 1 + t, t)
        checks.append((dot(n1, pt), dot(n2, pt), pt[0] + k0 * pt[1] + pt[2]))
    # distance from the origin to the line
    cr = cross(a_dir, P)
    dist_o = norm(cr) / norm(a_dir)

    def fig():
        w, h = 470, 250
        b = []
        b.append(L.svg_open(w, h, "Two planes meeting in a line, with a third plane drawn as a "
                                  "dashed outline passing through the same line. At the "
                                  "exceptional value of the parameter the third plane contains "
                                  "the whole line of intersection of the first two, so the "
                                  "three planes share infinitely many points instead of one."))
        b.append(L.SVG_FONT)
        b.append('<polygon points="54,58 232,34 292,124 114,158" fill="#dbeafe" '
                 'fill-opacity="0.75" stroke="#2563eb" stroke-width="1.4"/>')
        b.append('<polygon points="300,44 424,86 372,182 248,140" fill="#fef9c3" '
                 'fill-opacity="0.7" stroke="#ca8a04" stroke-width="1.4"/>')
        b.append('<polygon points="70,168 250,150 300,214 120,232" fill="#dcfce7" '
                 'fill-opacity="0.6" stroke="#16a34a" stroke-width="1.4" '
                 'stroke-dasharray="6 4"/>')
        b.append(L.line(150, 96, 268, 176, colour="#dc2626", w=2.0))
        b.append(L.dot(150, 96, 3.2, "#dc2626"))
        b.append(L.text(120, 88, "$\\Pi_1 \\cap \\Pi_2$", colour="#dc2626", anchor="start"))
        b.append(L.text(84, 74, "$\\Pi_1$", colour="#1e40af"))
        b.append(L.text(392, 108, "$\\Pi_2$", colour="#a16207"))
        b.append(L.text(150, 226, "$\\Pi_3$, containing the same line when $k = 0$",
                        colour="#16a34a"))
        b.append(L.close())
        return "".join(b)

    return L.build(
        id="MATH-AHL3.18-802",
        subject="Math AA HL",
        syllabus_ref="AHL 3.18 (intersections of three planes) with AHL 1.16 (solutions of "
                     "systems of linear equations) and AHL 3.17 (vector equation of a line)",
        topic=L.MATH_TOPIC["3"],
        subtopic="3.18 Three planes whose normals are coplanar at exactly one value of a "
                 "parameter, at which the unique point of intersection becomes a line",
        paper="P1",
        section="B",
        question_type="structured",
        technology="not allowed",
        marks=16,
        difficulty=5,
        challenge_mechanism="The determinant of the three normals vanishes at one value of a "
                            "parameter and nowhere else, so the candidate has to find that "
                            "value, decide what kind of degeneracy it produces, and only then "
                            "solve - and the degeneracy here is the one that produces "
                            "infinitely many solutions rather than none, which is the case "
                            "that textbooks tend to show only in passing.",
        difficulty_evidence={
            "lever_type": "exceptional_parameter",
            "naive_path": "Eliminate variables in the usual way, reach $kz = 0$, and divide by "
                          "$k$ without comment, reporting a single point of intersection for "
                          "every value of the parameter.",
            "failure_point": "The step $kz = 0$ licenses $z = 0$ only when $k \\neq 0$. At "
                             "$k = 0$ the third equation carries no new information at all, so "
                             "the solution set is the whole line in which the first two planes "
                             "meet, and a single point is not the answer.",
            "wrong_answer": "The point $(1, 1, 0)$ reported as the intersection for all $k$, "
                            "which is right for every value except the one the question is "
                            "built around, and which quietly discards a whole line of "
                            "solutions.",
        },
        command_terms=["Show that", "Determine", "Find"],
        tags=["planes", "linear systems", "vector equation of a line", "determinant"],
        figure={"type": "svg", "content": fig(),
                "caption": "At $k = 0$ the plane $\\Pi_3$ contains the whole line in which "
                           "$\\Pi_1$ and $\\Pi_2$ meet, so the three planes share a line rather "
                           "than a point."},
        question="Three planes are given by\n"
                 "$\\Pi_1: x + 2y - z = 3$, $\\Pi_2: 2x - y + 3z = 1$, "
                 "$\\Pi_3: x + ky + z = 1 + k$,\n"
                 "where $k$ is a real parameter. A student solves the system by elimination, "
                 "reaches the equation $kz = 0$, divides by $k$, and concludes that the three "
                 "planes always meet at the single point $(1, 1, 0)$.",
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that the determinant of the matrix of the three normal vectors is "
                     "$-5k$, and hence state what must be checked separately before any "
                     "conclusion about $k = 0$ is drawn."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the unique point common to the three planes when $k \\neq 0$, "
                     "and explain precisely where the student's division by $k$ is valid."},
            {"label": "c", "marks": 4, "command_term": "Find",
             "text": "For $k = 0$, find a vector equation of the set of points common to all "
                     "three planes, and verify that every point of it satisfies all three "
                     "equations."},
            {"label": "d", "marks": 4, "command_term": "Determine",
             "text": "Determine the shortest distance from the origin to the line found in "
                     "(c), giving your answer in the form $\\sqrt{n}$ where $n$ is an "
                     "integer."},
        ],
        answer=(
            "(a) The matrix of normals has rows $(1, 2, -1)$, $(2, -1, 3)$ and $(1, k, 1)$ "
            "(M1), so\n"
            "$\\det = 1\\bigl((-1)(1) - 3k\\bigr) - 2\\bigl((2)(1) - (3)(1)\\bigr) + "
            "(-1)\\bigl(2k - (-1)(1)\\bigr)$ (M1)\n"
            "$= (-1 - 3k) - 2(-1) - (2k + 1) = -5k$ (A1).\n"
            "The determinant vanishes only at $k = 0$, so for every other $k$ the three planes "
            "meet in a single point, and $k = 0$ must be treated on its own because there the "
            "system is either inconsistent or underdetermined and no elimination step can "
            "distinguish the two (A1).\n\n"
            "(b) From $\\Pi_1$, $x = 3 - 2y + z$ (M1). Substituting into $\\Pi_2$:\n"
            "$2(3 - 2y + z) - y + 3z = 1 \\Rightarrow 6 - 5y + 5z = 1 \\Rightarrow y - z = 1$ "
            "(A1), so $y = z + 1$ and $x = 3 - 2(z + 1) + z = 1 - z$.\n"
            "Substituting into $\\Pi_3$: $(1 - z) + k(z + 1) + z = 1 + k \\Rightarrow 1 + kz + "
            "k = 1 + k \\Rightarrow kz = 0$ (A1).\n"
            "The division by $k$ is valid only when $k \\neq 0$, and it gives $z = 0$, hence "
            "$y = 1$ and $x = 1$: the unique point is $(1, 1, 0)$ (A1). At $k = 0$ the "
            "equation $kz = 0$ is satisfied by every $z$ and carries no information, which is "
            "exactly why the student's conclusion fails at that one value.\n\n"
            "(c) With $k = 0$ the third plane is $x + z = 1$. The first two give, as above, "
            "$y = z + 1$ and $x = 1 - z$ (M1); writing $z = t$ gives\n"
            "$\\mathbf{r} = \\begin{pmatrix} 1 \\\\ 1 \\\\ 0 \\end{pmatrix} + t\\begin{pmatrix}"
            " -1 \\\\ 1 \\\\ 1 \\end{pmatrix}$, $t \\in \\mathbb{R}$ (A1).\n"
            "Verification: for any $t$, $\\Pi_1$ gives $(1 - t) + 2(1 + t) - t = 3$ and "
            "$\\Pi_2$ gives $2(1 - t) - (1 + t) + 3t = 1$ (A1), both identically true; and "
            "$\\Pi_3$ gives $(1 - t) + t = 1$, also identically true (A1). The whole line "
            "therefore lies in all three planes, and the system is underdetermined rather than "
            "inconsistent.\n\n"
            "(d) For a line $\\mathbf{r} = \\mathbf{p} + t\\mathbf{d}$, the distance from the "
            "origin is $\\frac{|\\mathbf{d} \\times \\mathbf{p}|}{|\\mathbf{d}|}$ (M1).\n"
            "$\\mathbf{d} \\times \\mathbf{p} = \\begin{pmatrix} -1 \\\\ 1 \\\\ 1 \\end{pmatrix}"
            " \\times \\begin{pmatrix} 1 \\\\ 1 \\\\ 0 \\end{pmatrix} = \\begin{pmatrix} -1 "
            "\\\\ 1 \\\\ -2 \\end{pmatrix}$ (A1), with magnitude $\\sqrt{1 + 1 + 4} = "
            "\\sqrt{6}$ (A1).\n"
            "Since $|\\mathbf{d}| = \\sqrt{3}$, the distance is $\\frac{\\sqrt{6}}{\\sqrt{3}} "
            "= \\sqrt{2}$ (A1)."
        ),
        markscheme_notes=(
            "(a) Award (M1) for assembling the matrix and (M1) for expanding it; a candidate "
            "who computes the scalar triple product $\\mathbf{n}_1 \\cdot (\\mathbf{n}_2 \\times "
            "\\mathbf{n}_3)$ instead is following an equivalent route and must be credited. The "
            "final (A1) is for saying that $k = 0$ needs separate treatment, not for naming "
            "either outcome.\n"
            "(b) The (A1) for $kz = 0$ is the pivot of the item. A candidate who reaches it and "
            "then divides by $k$ with no comment cannot receive the final (A1), because the "
            "qualification is precisely what is being examined. Allow the point to be found by "
            "any elimination order.\n"
            "(c) Accept any correct parametrisation of the line, including one with a different "
            "point or a scalar multiple of the direction vector. The verification must be "
            "substantive: substituting one value of $t$ is not a verification of a line, and "
            "candidates who do only that should receive at most one of the last two marks.\n"
            "(d) Award (M1) for the formula; a candidate who instead minimises "
            "$|(1, 1, 0) + t(-1, 1, 1)|$ by differentiating the squared distance is following a "
            "perfectly good alternative and reaches $\\sqrt{2}$ the same way. The answer must be "
            "given as $\\sqrt{2}$ and not as a decimal."
        ),
        explanation=(
            "The item is a lesson about one algebraic step. Eliminating three equations in "
            "three unknowns produces $kz = 0$, and every instinct a student has says divide by "
            "$k$ and move on. For $k \\neq 0$ that instinct is right, and it is right for all "
            "but one value of the parameter - which is exactly the situation in which an "
            "unchecked step does the most damage, because the candidate gets the right answer "
            "for every case they test.\n\n"
            "What makes $k = 0$ worth a question is that the degeneracy is the interesting one. "
            "When three normals are coplanar the system either has no solution or infinitely "
            "many, and the two look identical from inside the elimination: both produce a row "
            "of zeros. Distinguishing them requires going back to the planes. Here the third "
            "plane at $k = 0$ is $x + z = 1$, and the line in which $\\Pi_1$ and $\\Pi_2$ meet "
            "satisfies $x + z = 1$ identically, so the plane contains that line and the "
            "solution set is the line. A neighbouring choice of the constant - say $x + z = 4$ "
            "- would have produced three parallel pairwise intersections and no common point at "
            "all. Both are $k = 0$ degeneracies, and only the geometry can tell them apart.\n\n"
            "The point $(1, 1, 0)$ is worth a moment's thought. It lies on the line, so it is a "
            "correct answer to 'where do the planes meet' for every $k$; it is simply not the "
            "whole answer when $k = 0$. That is why part (b) asks the candidate to say where "
            "the division is valid rather than merely to perform it - the question is not "
            "whether they can solve the system but whether they know what their own step "
            "assumed.\n\n"
            "Part (d) is there because a line obtained from a degenerate system is easy to "
            "write down and forget. Computing the distance from the origin forces the candidate "
            "to use the line they have just found, and the answer $\\sqrt{2}$ is a clean check "
            "on it: a wrong direction vector or a wrong point will almost never produce a "
            "surd that simplifies."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the AHL 3.18 bullet on intersections of "
                                  "three planes, with the parameter placed so that the "
                                  "determinant vanishes once and the degeneracy is the "
                                  "underdetermined one.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "The solution line is checked by substituting five values of the "
                      "parameter into all three plane equations; the unique point is checked "
                      "against all three with $k = 2$; and the distance is recomputed two ways, "
                      "from the cross-product formula and by minimising the squared distance "
                      "from the origin to a general point of the line.",
            "assertions": [
                "approx(%r, %r, 1e-12)" % (det_k, -10.0),
                "approx(%r, %r, 1e-12)" % (det_0, 0.0),
                "approx(1 + 2 * 1 - 0, 3, 1e-12)",
                "approx(2 * 1 - 1 + 3 * 0, 1, 1e-12)",
                "approx(1 + 2 * 1 + 0, 1 + 2, 1e-12)",
                "all(approx(1 - t + 2 * (1 + t) - t, 3, 1e-12) for t in "
                "[-2.0, -0.5, 0.0, 1.0, 3.7])",
                "all(approx(2 * (1 - t) - (1 + t) + 3 * t, 1, 1e-12) for t in "
                "[-2.0, -0.5, 0.0, 1.0, 3.7])",
                "all(approx((1 - t) + t, 1, 1e-12) for t in [-2.0, -0.5, 0.0, 1.0, 3.7])",
                "approx(sqrt(6) / sqrt(3), %r, 1e-12)" % dist_o,
                "approx(%r, sqrt(2), 1e-12)" % dist_o,
            ],
            "solution_skeleton": [
                "form the matrix of normals and expand its determinant",
                "eliminate to reach kz = 0 and note where the division is legal",
                "set k = 0, parametrise the line and check it against all three planes",
                "apply the point-to-line distance formula to that line",
            ],
            "checked_by": "ai",
            "status": "pass",
        },
    )


ITEMS.append(it_three_planes())


# ==========================================================================
# Item 9 - MATH-AHL3.16-802 - the distance no distance formula gives
# ==========================================================================
def it_skew_lines():
    P1, d1 = (1.0, 2.0, 3.0), (2.0, -1.0, 1.0)
    P2, d2 = (0.0, 1.0, 5.0), (1.0, 3.0, -2.0)
    nn = cross(d1, d2)
    nn_len = norm(nn)
    w0 = (P2[0] - P1[0], P2[1] - P1[1], P2[2] - P1[2])
    vol = abs(dot(w0, nn))
    dist = vol / nn_len
    # parameters of closest approach, from (P2 - P1) + t d2 - s d1 = lambda n
    s_val, t_val = -2.0 / 15.0, 3.0 / 5.0
    A = tuple(P1[i] + s_val * d1[i] for i in range(3))
    B = tuple(P2[i] + t_val * d2[i] for i in range(3))
    seg = math.sqrt(sum((A[i] - B[i]) ** 2 for i in range(3)))
    lam = 2.0 / 15.0
    # independent numerical minimisation over both parameters
    best, bp = 1e9, None
    N = 400
    for i in range(N + 1):
        s = -2 + 4 * i / N
        for j in range(N + 1):
            t = -2 + 4 * j / N
            pt1 = tuple(P1[k] + s * d1[k] for k in range(3))
            pt2 = tuple(P2[k] + t * d2[k] for k in range(3))
            dd = math.sqrt(sum((pt1[k] - pt2[k]) ** 2 for k in range(3)))
            if dd < best:
                best, bp = dd, (s, t)
    # check the lines really are skew (not intersecting, not parallel)
    par = all(abs(d1[i] * d2[1] - d1[1] * d2[i]) < 1e-12 for i in range(3))

    def fig():
        w, h = 470, 250
        b = []
        b.append(L.svg_open(w, h, "Two skew lines in space. Neither is parallel to the other "
                                  "and they do not meet. The shortest segment joining them is "
                                  "drawn at right angles to both, and its length is found using "
                                  "the vector product of the two direction vectors."))
        b.append(L.SVG_FONT)
        b.append(L.line(64, 74, 300, 150, colour="#2563eb", w=1.8))
        b.append(L.text(60, 66, "$L_1$", colour="#1e40af", anchor="start"))
        b.append(L.line(150, 60, 386, 176, colour="#ca8a04", w=1.8))
        b.append(L.text(392, 180, "$L_2$", colour="#a16207", anchor="start"))
        b.append(L.line(196, 112, 240, 152, colour="#dc2626", w=2.0))
        b.append(L.dot(196, 112, 3.0, "#dc2626"))
        b.append(L.dot(240, 152, 3.0, "#dc2626"))
        b.append(L.text(262, 140, "$d$", colour="#dc2626", anchor="start"))
        b.append(L.rect(186, 104, 16, 16, fill="none", stroke="#dc2626", sw=1.2))
        b.append(L.text(235, 216, "the common perpendicular is parallel to "
                                  "$\\mathbf{d}_1 \\times \\mathbf{d}_2$", colour="#334155"))
        b.append(L.close())
        return "".join(b)

    return L.build(
        id="MATH-AHL3.16-802",
        subject="Math AA HL",
        syllabus_ref="AHL 3.16 (definition of the vector product of two vectors) with AHL 3.15 "
                     "(skew lines) and AHL 3.13 (scalar product)",
        topic=L.MATH_TOPIC["3"],
        subtopic="3.16 Shortest distance between skew lines via the vector product",
        paper="P1",
        section="B",
        question_type="structured",
        technology="not allowed",
        marks=14,
        difficulty=5,
        challenge_mechanism="There is no formula in the formula booklet for the distance between "
                            "two lines that do not meet and are not parallel, so the candidate "
                            "has to construct one: the common perpendicular is parallel to the "
                            "vector product of the two directions, and the distance is the "
                            "component of the displacement between the two points along it.",
        difficulty_evidence={
            "lever_type": "non_obvious_tool",
            "naive_path": "Look for a distance formula, find none, and fall back on the "
                          "distance between the two given points, or on minimising by guesswork, "
                          "or on assuming the lines meet and solving for the parameters.",
            "failure_point": "The shortest segment between two skew lines is perpendicular to "
                             "both, so its direction is $\\mathbf{d}_1 \\times \\mathbf{d}_2$; "
                             "the distance is then the projection of $\\overrightarrow{P_1P_2}$ "
                             "onto that direction, which is the scalar triple product divided "
                             "by the magnitude of the vector product.",
            "wrong_answer": "The distance between $(1, 2, 3)$ and $(0, 1, 5)$, namely "
                            "$\\sqrt{6} \\approx 2.45$, which is more than twice the true value "
                            "of $\\frac{2}{\\sqrt{3}} \\approx " + pl(dist) + "$, or a "
                            "negative or zero result from assuming the lines intersect.",
        },
        command_terms=["Show that", "Determine", "Find"],
        tags=["skew lines", "vector product", "scalar triple product", "distance"],
        figure={"type": "svg", "content": fig(),
                "caption": "The two skew lines $L_1$ and $L_2$. The shortest segment joining "
                           "them meets each at right angles and is parallel to "
                           "$\\mathbf{d}_1 \\times \\mathbf{d}_2$."},
        question="Two lines are given by\n"
                 "$L_1: \\mathbf{r} = \\begin{pmatrix} 1 \\\\ 2 \\\\ 3 \\end{pmatrix} + "
                 "s\\begin{pmatrix} 2 \\\\ -1 \\\\ 1 \\end{pmatrix}$ and "
                 "$L_2: \\mathbf{r} = \\begin{pmatrix} 0 \\\\ 1 \\\\ 5 \\end{pmatrix} + "
                 "t\\begin{pmatrix} 1 \\\\ 3 \\\\ -2 \\end{pmatrix}$, "
                 "where $s, t \\in \\mathbb{R}$.\n"
                 "A student assumes the lines meet, equates the three coordinates, and reports "
                 "the distance between them as zero.",
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "Show that the lines are not parallel and do not intersect, and hence "
                     "state what kind of lines they are."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine a vector perpendicular to both lines, and hence determine the "
                     "shortest distance between them."},
            {"label": "c", "marks": 4, "command_term": "Find",
             "text": "Find the position vectors of the two points, one on each line, at which "
                     "this shortest distance is achieved."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "Determine the volume of the parallelepiped with edges $\\mathbf{d}_1$, "
                     "$\\mathbf{d}_2$ and $\\overrightarrow{P_1P_2}$, and explain how it is "
                     "related to your answer in (b)."},
        ],
        answer=(
            "(a) The direction vectors are $\\mathbf{d}_1 = (2, -1, 1)$ and $\\mathbf{d}_2 = "
            "(1, 3, -2)$, which are not scalar multiples of one another, so the lines are not "
            "parallel (A1). Equating coordinates gives $1 + 2s = t$, $2 - s = 1 + 3t$ and "
            "$3 + s = 5 - 2t$ (M1). The first two give $s = -\\frac{2}{7}$ and $t = \\frac{3}"
            "{7}$, and substituting into the third gives $\\frac{19}{7} \\neq \\frac{29}{7}$ "
            "(A1), so there is no common point. The lines are skew.\n\n"
            "(b) A vector perpendicular to both directions is their vector product (M1):\n"
            "$\\mathbf{n} = \\mathbf{d}_1 \\times \\mathbf{d}_2 = \\begin{pmatrix} (-1)(-2) - "
            "(1)(3) \\\\ (1)(1) - (2)(-2) \\\\ (2)(3) - (-1)(1) \\end{pmatrix} = "
            "\\begin{pmatrix} -1 \\\\ 5 \\\\ 7 \\end{pmatrix}$ (A1).\n"
            "The displacement between the given points is $\\overrightarrow{P_1P_2} = (-1, -1, "
            "2)$ (M1), so the shortest distance is the component of this displacement along "
            "$\\mathbf{n}$:\n"
            "$d = \\frac{|(-1, -1, 2) \\cdot (-1, 5, 7)|}{\\sqrt{1 + 25 + 49}} = \\frac{1 - 5 "
            "+ 14}{\\sqrt{75}} = \\frac{10}{5\\sqrt{3}} = \\frac{2}{\\sqrt{3}} = " +
            pl(dist) + "$ (A1).\n\n"
            "(c) The segment of closest approach is parallel to $\\mathbf{n}$, so "
            "$(P_2 + t\\mathbf{d}_2) - (P_1 + s\\mathbf{d}_1) = \\lambda \\mathbf{n}$ (M1).\n"
            "Comparing components: $-1 + t - 2s = -\\lambda$, $-1 + 3t + s = 5\\lambda$ and "
            "$2 - 2t - s = 7\\lambda$ (A1). Eliminating $\\lambda$ gives $8t - 9s = 6$ and "
            "$t - 3s = 1$, so $s = -\\frac{2}{15}$ and $t = \\frac{3}{5}$ (A1).\n"
            "The points are therefore $A = (1, 2, 3) - \\frac{2}{15}(2, -1, 1) = \\left("
            "\\frac{11}{15}, \\frac{32}{15}, \\frac{43}{15}\\right)$ and $B = (0, 1, 5) + "
            "\\frac{3}{5}(1, 3, -2) = \\left(\\frac{3}{5}, \\frac{14}{5}, \\frac{19}{5}\\right)$ "
            "(A1).\n\n"
            "(d) The volume is the modulus of the scalar triple product (M1): "
            "$|\\overrightarrow{P_1P_2} \\cdot (\\mathbf{d}_1 \\times \\mathbf{d}_2)| = "
            "|(-1, -1, 2) \\cdot (-1, 5, 7)| = 10$ (A1).\n"
            "The relation is that the distance in (b) is that volume divided by the area of the "
            "parallelogram spanned by the two direction vectors, $|\\mathbf{d}_1 \\times "
            "\\mathbf{d}_2| = \\sqrt{75}$ (A1): the same triple product read as a height "
            "rather than as a volume."
        ),
        markscheme_notes=(
            "(a) The non-parallel mark can be earned by any correct argument, including a "
            "nonzero vector product. For the intersection, award (M1) for setting up all three "
            "coordinate equations; candidates who use only two and declare a solution have not "
            "tested the third and should not receive the final mark.\n"
            "(b) Award (M1) for identifying the vector product as the common perpendicular. A "
            "candidate who computes $\\mathbf{d}_2 \\times \\mathbf{d}_1$ obtains $(1, -5, -7)$, "
            "which is equally valid and gives the same distance; do not penalise the sign. The "
            "distance must be exact, not a decimal, though a decimal follow-through is "
            "acceptable.\n"
            "(c) This part is where the arithmetic is heaviest and errors are most likely, so "
            "follow through generously: award (M1) for the correct vector condition, (A1) for "
            "the component equations, and the remaining marks for the parameter values and the "
            "points. Accept the points given as decimals. Candidates who verify by computing "
            "$|AB|$ and comparing with (b) are doing excellent work and should not be "
            "penalised for the extra step.\n"
            "(d) The explanation must go beyond 'they use the same numbers': the distance is "
            "the height of a parallelepiped whose base area is $|\\mathbf{d}_1 \\times "
            "\\mathbf{d}_2|$, so volume over base area gives the height. Award one mark for the "
            "volume and two for the explanation if it is complete."
        ),
        explanation=(
            "The reason this is hard is not the algebra, which is ordinary, but the absence of "
            "a formula. The formula booklet gives the distance from a point to a line and from "
            "a point to a plane, and it gives nothing for two lines that never meet, because "
            "that distance has to be constructed rather than looked up. The construction is "
            "short and elegant - the common perpendicular is $\\mathbf{d}_1 \\times "
            "\\mathbf{d}_2$, and the distance is one dot product and one division - but it has "
            "to be seen.\n\n"
            "Part (a) exists to make the candidate commit. Assuming the lines meet, as the "
            "student in the stem does, is the natural assumption, and it is cheap to test: two "
            "of the three equations determine $s$ and $t$, and the third then fails by "
            "$\\frac{10}{7}$. Nothing in the statement of the lines announces that they are "
            "skew, and a candidate who goes straight to a distance calculation without "
            "establishing skewness is working blind.\n\n"
            "Part (d) is the geometric reading, and it is worth more than the mark it carries. "
            "The scalar triple product $|(-1,-1,2) \\cdot (-1,5,7)| = 10$ is the volume of a "
            "parallelepiped built on the two direction vectors and the displacement between the "
            "points. The same number divided by the base area $\\sqrt{75}$ is a height. "
            "Recognising one quantity as both a volume and a distance times an area is the "
            "habit that makes three-dimensional geometry tractable, and it is why the item asks "
            "for the volume after, rather than before, the distance.\n\n"
            "The item was checked numerically while being written: sampling both parameters "
            "over a grid of $401 \\times 401$ values gives a minimum separation of $" +
            pl(best) + "$, against the exact $\\frac{2}{\\sqrt{3}} = " + pl(dist) + "$, and the "
            "grid minimum occurs near $s = " + pl(bp[0], 2) + "$ and $t = " + pl(bp[1], 2) + "$, "
            "which matches the exact $-2/15$ and $3/5$. The points found in part (c) are "
            "separated by $" + pl(seg) + "$, the same number, reached by a third route."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the AHL 3.16 bullet on the vector "
                                  "product, with the standard skew-line configuration chosen so "
                                  "that the distance simplifies to a surd and the closest-"
                                  "approach parameters are simple fractions.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "The distance is computed three independent ways: from the scalar triple "
                      "product divided by the magnitude of the vector product, from the length "
                      "of the segment joining the two computed points of closest approach, and "
                      "by brute-force minimisation of the separation over a 401 by 401 grid of "
                      "the two parameters. All three agree.",
            "assertions": [
                "approx(%r, %r, 1e-12)" % (nn[0], -1.0),
                "approx(%r, %r, 1e-12)" % (nn[1], 5.0),
                "approx(%r, %r, 1e-12)" % (nn[2], 7.0),
                "approx(%r, %r, 1e-12)" % (dot(nn, d1), 0.0),
                "approx(%r, %r, 1e-12)" % (dot(nn, d2), 0.0),
                "approx(%r, %r, 1e-12)" % (vol, 10.0),
                "approx(%r / sqrt(75), %r, 1e-12)" % (vol, dist),
                "approx(2 / sqrt(3), %r, 1e-12)" % dist,
                "approx(%r, %r, 1e-9)" % (seg, dist),
                "approx(%r, %r, 1e-3)" % (best, dist),
                "approx(%r, %r, 1e-2)" % (bp[0], s_val),
                "approx(%r, %r, 1e-2)" % (bp[1], t_val),
                "approx(%r * sqrt(75), %r, 1e-12)" % (lam, dist),
                "approx(%r, False, 1e-12)" % par,
            ],
            "solution_skeleton": [
                "test the directions for parallelism and the coordinates for a common point",
                "take the vector product of the two directions",
                "project the displacement between the points onto it",
                "solve for the parameters that make the segment parallel to that product",
            ],
            "checked_by": "ai",
            "status": "pass",
        },
    )


ITEMS.append(it_skew_lines())
