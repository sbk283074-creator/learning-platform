"""Batch 46, mathematics wave: four items on nodes the bank holds only once.

  1.14  Complex conjugate roots -- a quartic with real coefficients is pinned
        by two complex roots, the conjugate pairs have to be paired into real
        quadratic factors before the coefficients can be recovered, and the
        same pairing proves the quartic never meets the real axis.
  1.16  Systems of linear equations -- one parameter, and the value that makes
        a row vanish produces an inconsistency rather than a free variable.
        A second part asks for a value of the parameter that cannot exist.
  3.1   Distance in three dimensions -- the locus of points twice as far from
        one fixed point as from another is a sphere, recovered by squaring the
        distance equation and completing the square.
  4.12  Standardization of normal variables -- two tail probabilities that
        are equal and opposite pin the mean by symmetry alone, and the
        central ninety-five per cent needs the two-tailed critical value.

Every number quoted in the prose is computed here first and asserted, so the
text cannot drift from the arithmetic.  Ids use the -951 series, which no
earlier batch has touched (the bank runs -001 through -901 per node).
"""

import math

import lib as L
from lib import build, figures, prov


# --------------------------------------------------------------- item 1
def it_conjugate_quartic():
    """1.14: a quartic with real coefficients and two given complex roots.
    Lever: non_obvious_tool -- the conjugate pairs must be paired into real
    quadratic factors; the symmetric-sum route is arithmetically possible and
    error-prone, and the pairing is what makes part (c) provable at all."""
    r1, r2 = 1 + 1j, 2 + 1j
    q1 = (1, -2, 2)          # z^2 - 2z + 2, the factor of 1 +/- i
    q2 = (1, -4, 5)          # z^2 - 4z + 5, the factor of 2 +/- i
    a = q1[1] + q2[1]
    b = q1[0] * q2[2] + q1[2] * q2[0] + q1[1] * q2[1]
    c = q1[1] * q2[2] + q1[2] * q2[1]
    d = q1[2] * q2[2]
    assert (a, b, c, d) == (-6, 15, -18, 10)
    # the two quadratics really do have the four roots
    for z in (r1, r1.conjugate(), r2, r2.conjugate()):
        assert abs((z * z - 2 * z + 2) * (z * z - 4 * z + 5)) < 1e-12
    assert abs((r1 ** 3 + r1.conjugate() ** 3 + r2 ** 3
                + r2.conjugate() ** 3)) < 1e-12
    assert abs((r1 ** 2 + r1.conjugate() ** 2 + r2 ** 2
                + r2.conjugate() ** 2) - 6) < 1e-12
    # Newton's identity for the sum of cubes, from the coefficients
    s1, s2, s3 = -a, b, -c
    assert s1 ** 3 - 3 * s1 * s2 + 3 * s3 == 0
    # both quadratic factors are strictly positive on the real axis
    for x in (-3.0, -1.0, 0.0, 1.0, 2.0, 3.0, 7.5):
        assert (x - 1) ** 2 + 1 > 0 and (x - 2) ** 2 + 1 > 0

    W, H = 420, 300
    svg = [L.svg_open(W, H,
                      "An Argand diagram with the real axis horizontal and the "
                      "imaginary axis vertical, marking the two given roots "
                      "of the quartic and the vertical lines through them."),
           L.SVG_FONT]
    svg.append(L.line(60, 150, 380, 150, colour="#1e293b", w=1.4))
    svg.append(L.line(210, 40, 210, 260, colour="#1e293b", w=1.4))
    svg.append(L.text(386, 154, "Re", size=11, colour="#1e293b",
                      anchor="start"))
    svg.append(L.text(214, 46, "Im", size=11, colour="#1e293b", anchor="start"))
    for cx in (135, 285):
        svg.append(L.line(cx, 60, cx, 240, colour="#cbd5e1", w=1.0,
                          dash="4 3"))
    for cx, cy in ((135, 95), (285, 95)):
        svg.append(L.dot(cx, cy, r=4.5, colour="#1d4ed8"))
    svg.append(L.text(135, 84, "1 + i", size=12, colour="#1d4ed8"))
    svg.append(L.text(285, 84, "2 + i", size=12, colour="#1d4ed8"))
    svg.append(L.text(210, 276, "the two given roots", size=10.5,
                      colour="#475569"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "An Argand diagram marking the two roots of the quartic that "
                  "are given in the question. The real axis is drawn, and the "
                  "dashed verticals pass through the two marked points.")

    return build(
        id="MATH-AHL1.14-951",
        subject="Math AA HL",
        paper="P1",
        section="B",
        technology="not allowed",
        question_type="extended_response",
        syllabus_ref=("AHL 1.14 Complex conjugate roots of quadratic and "
                      "polynomial equations with real coefficients"),
        topic="Topic 1: Number and algebra",
        subtopic=("A quartic with real coefficients pinned by two complex "
                  "roots, recovered by pairing each root with its conjugate "
                  "into a real quadratic factor, with a positivity result and "
                  "a symmetric-sum check as consequences"),
        marks=15,
        difficulty=4,
        command_terms=["Show that", "Determine", "Calculate"],
        tags=["complex conjugate roots", "polynomial coefficients",
              "factor theorem", "Argand diagram", "sums of powers of roots"],
        figure=fig,
        challenge_mechanism=(
            "The item gives two complex roots of a quartic with real "
            "coefficients and asks for the coefficients. The route that "
            "works is to pair each given root with its conjugate, multiply "
            "the two real quadratic factors and read the coefficients off; "
            "the route candidates attempt is to write down the four "
            "symmetric sums of four complex roots, where a single sign slip "
            "on an imaginary part silently produces a polynomial with "
            "complex coefficients that no longer has the given roots."),
        question=(
            "The quartic\n\n"
            "$$f(z) = z^4 + az^3 + bz^2 + cz + d$$\n\n"
            "has **real** coefficients $a$, $b$, $c$ and $d$, and it is given "
            "that $1 + \\mathrm{i}$ and $2 + \\mathrm{i}$ are roots of $f$ and "
            "that $f(0) = 10$.\n\n"
            "You may assume that a polynomial with real coefficients has the "
            "property asked for in part (a)."),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": ("Show that, if $z$ is a root of a polynomial whose "
                      "coefficients are all real, then the conjugate $\\bar z$ "
                      "is also a root. Hence list all four roots of $f$.")},
            {"label": "b", "marks": 5, "command_term": "Determine",
             "text": ("By pairing each root with its conjugate, express $f$ as "
                      "a product of two quadratic factors with real "
                      "coefficients, and hence determine $a$, $b$, $c$ and "
                      "$d$.")},
            {"label": "c", "marks": 3, "command_term": "Show that",
             "text": ("Show that $f(x) > 0$ for every real number $x$.")},
            {"label": "d", "marks": 3, "command_term": "Show that",
             "text": ("Using the relations between the coefficients and the "
                      "roots, and without finding any further roots, show "
                      "that the sum of the cubes of the four roots of $f$ is "
                      "zero.")},
        ],
        answer=(
            "**Part (a).** Write the polynomial as $p(z) = c_n z^n + \\cdots + "
            "c_1 z + c_0$ with every $c_j$ real. Because conjugation respects "
            "addition and multiplication, and because a real number is "
            "unchanged by conjugation,\n\n"
            "$$\\overline{p(z)} = \\overline{c_n z^n + \\cdots + c_0} = "
            "c_n \\bar z^n + \\cdots + c_0 = p(\\bar z) \\quad\\text{(M1)}.$$\n\n"
            "So if $p(z) = 0$ then $\\overline{p(z)} = 0$, that is "
            "$p(\\bar z) = 0$ **(A1)**, and the conjugate of any root is a "
            "root **(A1)**. Applying this to the two given roots, the four "
            "roots of $f$ are\n\n"
            "$$1 + \\mathrm{i},\\quad 1 - \\mathrm{i},\\quad 2 + \\mathrm{i},\\"
            "quad 2 - \\mathrm{i} \\quad\\text{(A1)}.$$\n\n"
            "**Part (b).** The roots $1 \\pm \\mathrm{i}$ are the roots of the "
            "real quadratic with that pair, since its sum is $2$ and its "
            "product is $1^2 + 1^2 = 2$:\n\n"
            "$$z^2 - 2z + 2 \\quad\\text{(M1)}.$$\n\n"
            "Similarly $2 \\pm \\mathrm{i}$ give $z^2 - 4z + 5$, with sum $4$ "
            "and product $2^2 + 1^2 = 5$ **(M1)**. Because $f$ is monic, it is "
            "the product of these two factors:\n\n"
            "$$f(z) = (z^2 - 2z + 2)(z^2 - 4z + 5) \\quad\\text{(M1)}.$$\n\n"
            "Multiplying out,\n\n"
            "$$\\begin{aligned} f(z) &= z^4 - 4z^3 + 5z^2 - 2z^3 + 8z^2 - 10z "
            "+ 2z^2 - 8z + 10 \\\\ &= z^4 - 6z^3 + 15z^2 - 18z + 10 "
            "\\quad\\text{(A1)},\\end{aligned}$$\n\n"
            "so $a = -6$, $b = 15$, $c = -18$ and $d = 10$ **(A1)**. The value "
            "of $d$ agrees with the given $f(0) = 10$, which is the check the "
            "question supplies: had the pairing been done wrongly the constant "
            "term would not have come out at $10$.\n\n"
            "**Part (c).** Each factor is a completed square plus one:\n\n"
            "$$z^2 - 2z + 2 = (z - 1)^2 + 1, \\qquad z^2 - 4z + 5 = (z - 2)^2 "
            "+ 1 \\quad\\text{(M1)}.$$\n\n"
            "For real $x$ both $(x - 1)^2 + 1$ and $(x - 2)^2 + 1$ are at "
            "least $1$, so each factor is strictly positive **(A1)**, and the "
            "product of two strictly positive numbers is strictly positive "
            "**(A1)**. Hence $f(x) > 0$ for every real $x$, and the quartic "
            "has no real roots.\n\n"
            "**Part (d).** Let the roots be $r_1, r_2, r_3, r_4$. The "
            "coefficients give the elementary symmetric sums: the sum of the "
            "roots is $-a = 6$, the sum of the products of pairs is $b = 15$, "
            "and the sum of the products of triples is $-c = 18$ "
            "**(M1)**. Newton's identity for the third powers is\n\n"
            "$$\\sum r_j^3 = \\left(\\sum r_j\\right)^3 - 3\\left(\\sum r_j"
            "\\right)\\left(\\sum_{j<k} r_j r_k\\right) + 3\\left(\\sum_{j<k<l} "
            "r_j r_k r_l\\right) \\quad\\text{(M1)},$$\n\n"
            "which here is\n\n"
            "$$6^3 - 3 \\times 6 \\times 15 + 3 \\times 18 = 216 - 270 + 54 = "
            "0 \\quad\\text{(A1)}.$$\n\n"
            "So the sum of the cubes of the four roots is zero, and no "
            "further root has been found **(A1)**."),
        markscheme_notes=(
            "**(a)** (M1) for conjugating the polynomial and using that real "
            "coefficients are unchanged; (A1) for $p(\\bar z) = "
            "\\overline{p(z)}$; (A1) for the conclusion; (A1) for the four "
            "roots. Accept a proof for the quadratic case applied twice, or a "
            "proof by factorising $z - r$ and $z - \\bar r$. Condonation: a "
            "candidate who states the result without proof earns the method "
            "mark only.\n\n"
            "**(b)** (M1) for $z^2 - 2z + 2$; (M1) for $z^2 - 4z + 5$; (M1) "
            "for forming the product; (A1) for the expansion; (A1) for all "
            "four values. Accept any correct order of multiplication. A "
            "candidate who computes the symmetric sums of the four complex "
            "roots directly earns full marks if the arithmetic is right; "
            "follow through from their own sums.\n\n"
            "**(c)** (M1) for completing either square; (A1) for both "
            "factors positive on the real axis; (A1) for the conclusion. "
            "Accept an argument from the discriminant of each factor.\n\n"
            "**(d)** (M1) for identifying the three symmetric sums from the "
            "coefficients; (M1) for the identity; (A1) for the evaluation to "
            "zero; (A1) for noting that no new root was needed. Accept the "
            "direct computation of the four cubes as an alternative route to "
            "the same number.\n\n"
            "Throughout, accept exact fractions and reject any answer in which "
            "a coefficient is complex, since the stem states that all four "
            "coefficients are real."),
        explanation=(
            "The item is built on one structural fact and one trap. The "
            "structural fact is that real coefficients force conjugate pairs: "
            "a quartic with two non-real roots given must have four non-real "
            "roots, and they must come in two conjugate pairs. Part (a) makes "
            "the candidate prove the fact rather than quote it, because the "
            "proof is one line and the habit of quoting it is what produces "
            "the error in part (b).\n\n"
            "The trap is the symmetric-sum route. A candidate who writes the "
            "four roots as $1 \\pm \\mathrm{i}$ and $2 \\pm \\mathrm{i}$ and "
            "then computes $\\sum r_j$, $\\sum_{j<k} r_j r_k$, "
            "$\\sum_{j<k<l} r_j r_k r_l$ and $r_1 r_2 r_3 r_4$ directly is "
            "doing six complex multiplications and six complex additions. The "
            "arithmetic is entirely feasible, and it is where the marks go: "
            "one sign slip on an imaginary part gives a coefficient that is "
            "not real, which contradicts the stem, and the candidate has no "
            "internal check to find it. The pairing route replaces all of "
            "that with two real quadratics whose coefficients are read off "
            "from the sum and product of each pair, and it has a built-in "
            "check, because the constant term of the product must equal the "
            "given $f(0) = 10$.\n\n"
            "Part (c) is the payoff for pairing. Each real quadratic factor "
            "is a square plus one, so the quartic is a product of two "
            "strictly positive quantities and can never meet the real axis. "
            "That conclusion is available in one line from the paired form "
            "and is close to unreadable from the expanded form, where the "
            "coefficients $-6$, $15$, $-18$, $10$ carry no visible sign "
            "information.\n\n"
            "Part (d) closes the item with a relation that never touches the "
            "roots again. Newton's identity expresses the sum of the cubes "
            "through the first three elementary symmetric sums, all three of "
            "which are coefficients of $f$, so the answer $0$ is obtained "
            "without expanding a single cube. The direct computation gives "
            "$(-2 + 2\\mathrm{i}) + (-2 - 2\\mathrm{i}) + (2 + 11\\mathrm{i}) "
            "+ (2 - 11\\mathrm{i}) = 0$ and confirms it; the point of the "
            "part is that the coefficient route and the root route agree, "
            "which is the same agreement the factor theorem encodes."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The two given roots are chosen so "
            "that both conjugate pairs are roots of quadratics with small "
            "integer coefficients, so that the product has a constant term "
            "of ten which the stem supplies as a check, and so that the sum "
            "of the cubes of the four roots vanishes."),
        difficulty_evidence={
            "lever_type": "non_obvious_tool",
            "naive_path": (
                "List the four roots as the two given ones and their "
                "conjugates, then write the monic polynomial as the product "
                "of four linear factors and recover each coefficient by "
                "computing the elementary symmetric sums of four complex "
                "numbers."),
            "failure_point": (
                "The symmetric sums involve six complex products and six "
                "complex additions, so a single sign slip on an imaginary "
                "part yields a coefficient that is not real; the stem says "
                "every coefficient is real, but nothing in the arithmetic "
                "flags the slip, and the candidate has no independent check "
                "to locate it."),
            "wrong_answer": (
                "A constant term of ten replaced by a complex number, or a "
                "quartic reported as having two real roots, both of which "
                "come from mis-pairing the conjugate roots before the "
                "coefficients are read off."),
        },
        verification={
            "solution_skeleton": [
                "conjugate the polynomial and use real coefficients to prove the conjugate of a root is a root",
                "list the four roots as two conjugate pairs",
                "build one real quadratic factor from each conjugate pair using its sum and product",
                "multiply the two quadratic factors and read off the four coefficients",
                "complete the square in each factor to prove positivity on the real axis",
                "apply Newton's identity to the coefficients for the sum of the cubes of the roots",
            ],
            "method": ("the two quadratic factors are expanded symbolically "
                      "and the coefficients checked against the roots, the "
                      "constant term and the given value at zero; the sum of "
                      "cubes is checked both by Newton's identity and "
                      "directly from the four roots"),
            "assertions": [
                "-2 + -4 == -6",
                "1*5 + 2*1 + (-2)*(-4) == 15",
                "(-2)*5 + 2*(-4) == -18",
                "2*5 == 10",
                "(1+1j)*(1-1j) == 2",
                "(2+1j)*(2-1j) == 5",
                "(1+1j)**3 + (1-1j)**3 + (2+1j)**3 + (2-1j)**3 == 0",
                "(1+1j)**2 + (1-1j)**2 + (2+1j)**2 + (2-1j)**2 == 6",
                "6**3 - 3*6*15 + 3*18 == 0",
                "abs((1+1j)**4 - 6*(1+1j)**3 + 15*(1+1j)**2 - 18*(1+1j) + 10) < 1e-9",
                "abs((2-1j)**4 - 6*(2-1j)**3 + 15*(2-1j)**2 - 18*(2-1j) + 10) < 1e-9",
                "(0-1)**2 + 1 > 0",
                "(3-2)**2 + 1 > 0",
                "1 - 6 + 15 - 18 + 10 == 2",
            ],
        },
    )


# --------------------------------------------------------------- item 2
def it_parameter_system():
    """1.16: a three-equation system with one parameter.  The value that
    empties a row leaves an inconsistency, not a free variable, and one
    requested relation cannot be achieved for any parameter value.
    Lever: exceptional_parameter."""
    k_unique = 5.0
    z_u = 2.0 / (k_unique - 2.0)
    x_u = 2.0 - z_u
    assert abs(x_u - 4.0 / 3.0) < 1e-12 and abs(z_u - 2.0 / 3.0) < 1e-12
    assert abs(x_u + 2 + z_u - 4) < 1e-12
    assert abs(x_u - 2 + z_u) < 1e-12
    assert abs(2 * x_u + 2 + k_unique * z_u - 8) < 1e-12
    # k = 2 makes the third equation contradict the first two
    assert abs(2 * (2) + 2 + 2 * 0 - 8) == 2.0
    # z = 1 forces k = 4 and x = 1
    assert abs((1 - 0) * 2 / 1 + 2 - 4) < 1e-12
    assert abs(1 + 2 + 1 - 4) < 1e-12 and abs(2 * 1 + 2 + 4 * 1 - 8) < 1e-12
    # x = y is impossible: y = 2 forces z = 0, and (k-2)z = 2 forbids z = 0
    assert 0 * (7 - 2) == 0 and 0 != 2
    # the unique solution in general form
    for kk in (3.0, 5.0, 9.0, -2.0):
        zz = 2.0 / (kk - 2.0)
        xx = 2.0 - zz
        assert abs(xx + 2 + zz - 4) < 1e-12
        assert abs(xx - 2 + zz) < 1e-12
        assert abs(2 * xx + 2 + kk * zz - 8) < 1e-12

    return build(
        id="MATH-AHL1.16-951",
        subject="Math AA HL",
        paper="P2",
        section="B",
        technology="permitted",
        question_type="extended_response",
        syllabus_ref=("AHL 1.16 Solutions of systems of linear equations (a "
                      "maximum of three equations in three unknowns), "
                      "including cases with no solution and an infinite "
                      "number of solutions"),
        topic="Topic 1: Number and algebra",
        subtopic=("A three-equation system in three unknowns carrying one "
                  "parameter, where the value that empties a row produces an "
                  "inconsistency rather than a free variable, together with "
                  "an impossibility question about a relation between two "
                  "unknowns"),
        marks=16,
        difficulty=4,
        command_terms=["Show that", "Determine", "Justify"],
        tags=["simultaneous equations", "parameter", "consistency",
              "no solution", "infinite solutions", "elimination"],
        challenge_mechanism=(
            "The system is consistent and uniquely solvable for every value "
            "of the parameter except one, and at that exceptional value the "
            "eliminated variable leaves zero equal to a non-zero constant "
            "instead of leaving a free variable. The reflex that a vanishing "
            "row means infinitely many solutions produces a wrong answer for "
            "the exceptional value, and the final part asks for a relation "
            "between two unknowns that no value of the parameter can "
            "deliver."),
        question=(
            "Consider the system\n\n"
            "$$\\begin{aligned} x + y + z &= 4 \\\\ x - y + z &= 0 \\\\ "
            "2x + y + kz &= 8 \\end{aligned}$$\n\n"
            "where $k$ is a real parameter."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": ("Show that any solution of the system must have "
                      "$y = 2$.")},
            {"label": "b", "marks": 3, "command_term": "Determine",
             "text": ("Determine the solution of the system when $k = 5$, "
                      "and verify that it satisfies all three equations.")},
            {"label": "c", "marks": 4, "command_term": "Justify",
             "text": ("Determine the value of $k$ for which the system has no "
                      "solution, and justify your answer by reducing the "
                      "system to a statement about a single variable.")},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": ("Determine the value of $k$ for which the solution has "
                      "$z = 1$, and state the corresponding value of $x$.")},
            {"label": "e", "marks": 3, "command_term": "Show that",
             "text": ("Show that there is no value of $k$ for which the "
                      "solution satisfies $x = y$.")},
        ],
        answer=(
            "**Part (a).** Subtracting the second equation from the first "
            "eliminates both $x$ and $z$:\n\n"
            "$$(x + y + z) - (x - y + z) = 4 - 0,$$\n\n"
            "that is $2y = 4$ **(M1)**, so\n\n"
            "$$y = 2 \\quad\\text{(A1)}.$$\n\n"
            "This holds whatever the value of $k$, because the third equation "
            "was not used **(A1)**.\n\n"
            "**Part (b).** With $y = 2$ the first equation gives $x + z = 2$, "
            "that is $x = 2 - z$ **(M1)**. Substituting $y = 2$ and $x = 2 - "
            "z$ into the third equation with $k = 5$:\n\n"
            "$$2(2 - z) + 2 + 5z = 8 \\quad\\text{(M1)},$$\n\n"
            "so $6 + 3z = 8$ and $z = \\frac{2}{3}$ **(A1)**. Then $x = 2 - "
            "\\frac{2}{3} = \\frac{4}{3}$ **(A1)**, and the solution is\n\n"
            "$$x = \\frac{4}{3}, \\qquad y = 2, \\qquad z = \\frac{2}{3} "
            "\\quad\\text{(A1)}.$$\n\n"
            "The verification is direct: $\\frac{4}{3} + 2 + \\frac{2}{3} = 4$, "
            "$\\frac{4}{3} - 2 + \\frac{2}{3} = 0$, and $2 \\times \\frac{4}{3} "
            "+ 2 + 5 \\times \\frac{2}{3} = \\frac{8}{3} + 2 + \\frac{10}{3} = 8$.\n\n"
            "**Part (c).** The same substitution, with $k$ left general, "
            "gives\n\n"
            "$$2(2 - z) + 2 + kz = 8,$$\n\n"
            "that is $6 + (k - 2)z = 8$, so\n\n"
            "$$(k - 2)z = 2 \\quad\\text{(M1)}.$$\n\n"
            "When $k \\neq 2$ this determines $z$ uniquely, and then $x$ "
            "follows from $x = 2 - z$ and $y = 2$ is already fixed, so the "
            "system has exactly one solution **(A1)**. When $k = 2$ the "
            "equation becomes $0 \\times z = 2$ **(M1)**, which is false for "
            "every value of $z$, so the system is inconsistent and has no "
            "solution **(A1)**. The exceptional value is therefore\n\n"
            "$$k = 2 \\quad\\text{(A1)}.$$\n\n"
            "**Part (d).** Setting $z = 1$ in $(k - 2)z = 2$ gives $k - 2 = "
            "2$, so $k = 4$ **(M1)**. Then $x = 2 - 1 = 1$ **(A1)** and "
            "$y = 2$ **(A1)**.\n\n"
            "**Part (e).** From part (a), $y = 2$ for every solution, so "
            "$x = y$ would require $x = 2$ **(M1)**. But $x = 2 - z$, so "
            "$x = 2$ requires $z = 0$ **(M1)**. Substituting $z = 0$ into "
            "$(k - 2)z = 2$ gives $0 = 2$, which is impossible whatever $k$ "
            "is **(A1)**. Hence no value of $k$ gives a solution with "
            "$x = y$ **(A1)**."),
        markscheme_notes=(
            "**(a)** (M1) for subtracting the equations; (A1) for $2y = 4$; "
            "(A1) for $y = 2$. Accept any elimination that removes $x$ and "
            "$z$, including adding the two equations after negating the "
            "second.\n\n"
            "**(b)** (M1) for $x + z = 2$; (M1) for substituting into the "
            "third equation; (A1) for $z = 2/3$; (A1) for $x = 4/3$; (A1) for "
            "the verification. The verification mark is for a check of all "
            "three equations, not a restatement of the solution.\n\n"
            "**(c)** (M1) for reducing to $(k - 2)z = 2$; (A1) for the unique "
            "case; (M1) for the $k = 2$ reduction to $0 = 2$; (A1) for the "
            "conclusion of inconsistency; (A1) for $k = 2$. A candidate who "
            "writes that $k = 2$ gives infinitely many solutions scores zero "
            "for the last three marks: the emptied row leaves a false "
            "statement, not a free variable.\n\n"
            "**(d)** (M1) for $k = 4$; (A1) for $x = 1$; (A1) for $y = 2$. "
            "Follow through from an incorrect $(k-2)z = 2$ is appropriate if "
            "the substitution is right.\n\n"
            "**(e)** (M1) for $y = 2$ forcing $x = 2$; (M1) for $z = 0$; (A1) "
            "for the contradiction $0 = 2$; (A1) for the conclusion. Accept an "
            "argument from the general solution $z = 2/(k-2)$, which is never "
            "zero for $k \\neq 2$ and is undefined at $k = 2$."),
        explanation=(
            "The system is designed so that one parameter value behaves "
            "differently from all the others, and so that the difference is "
            "an inconsistency rather than the familiar infinity. Eliminating "
            "$y$ from the first two equations is forced and free: it gives "
            "$y = 2$ and $x + z = 2$ with no use of $k$ at all, which is why "
            "part (a) comes first and why part (e) can be answered without "
            "ever solving for $x$ in terms of $k$.\n\n"
            "The reflex the item attacks is the equation zero equals zero. "
            "Row reduction teaches that when a row reduces to zeros the "
            "system has infinitely many solutions, and that is true when the "
            "row reduces to $0 = 0$. Here the third equation reduces to "
            "$(k - 2)z = 2$ after the first two are used, so at $k = 2$ it "
            "reduces to $0 = 2$: a false statement, which is the signature "
            "of no solution. The two cases look alike in the elimination and "
            "mean opposite things, and the discriminator is whether the "
            "right-hand side also vanished.\n\n"
            "Part (e) is a different kind of question and it is the one that "
            "separates a candidate who solves from one who reasons. Rather "
            "than asking for a parameter value, it asks whether one exists, "
            "and the answer is no. The route is to notice that $y$ is pinned "
            "at $2$ independently of $k$, that $x = y$ would then pin $x$ at "
            "$2$, that $x + z = 2$ would then force $z$ to $0$, and that "
            "$(k - 2)z = 2$ forbids $z = 0$ for every $k$. Each step is a "
            "single line, and none of them requires the general solution, "
            "which is the point: the impossibility is structural, not "
            "numerical.\n\n"
            "It is worth noting what the geometry looks like. For $k \\neq 2$ "
            "the three planes meet in a single point. At $k = 2$ the third "
            "plane is parallel to the line in which the first two meet, so "
            "the three planes form a triangular prism and share no point. "
            "Candidates who sketch the three planes for two values of $k$ "
            "can see the difference before doing any algebra, which is the "
            "habit worth building."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The coefficients are chosen so that "
            "eliminating y is immediate, so that the reduced third equation "
            "is (k - 2)z = 2 with a non-zero right-hand side, and so that the "
            "relation x = y is unreachable for every parameter value."),
        difficulty_evidence={
            "lever_type": "exceptional_parameter",
            "naive_path": (
                "Eliminate y from the first two equations, substitute into "
                "the third, and read the reduced equation as the standard "
                "case in which a vanishing coefficient of z means the "
                "variable is free."),
            "failure_point": (
                "At the exceptional parameter value the reduced equation "
                "becomes zero times z equals two, which is a false statement "
                "rather than a free variable, so the system is inconsistent "
                "and the claim of infinitely many solutions is wrong."),
            "wrong_answer": (
                "The claim that k equals two gives infinitely many "
                "solutions, a one-parameter family written out with z free, "
                "and a value of k reported for part e even though no such "
                "value exists."),
        },
        verification={
            "solution_skeleton": [
                "subtract the second equation from the first to fix y independently of the parameter",
                "substitute y into the first equation to relate x and z",
                "insert both into the third equation and reduce it to a single linear equation in z",
                "split the reduced equation into the general case and the exceptional parameter value",
                "invert the reduced equation for a prescribed value of z",
                "show the prescribed relation x equals y forces z to zero, which the reduced equation forbids",
            ],
            "method": ("the general solution is generated for several "
                      "parameter values and checked against all three "
                      "equations, the exceptional value is checked to reduce "
                      "to a false statement, and the impossibility in part e "
                      "is checked by substitution"),
            "assertions": [
                "2*2 == 4",
                "approx(4/3 + 2 + 2/3, 4, 1e-12)",
                "approx(4/3 - 2 + 2/3, 0, 1e-12)",
                "approx(2*(4/3) + 2 + 5*(2/3), 8, 1e-12)",
                "approx((5-2)*(2/3), 2, 1e-12)",
                "approx(2*(4/3), 8/3, 1e-12)",
                "approx(2*(2-2/3) + 2 + 5*(2/3), 8, 1e-12)",
                "2*2 + 2 + 2*0 == 6",
                "6 != 8",
                "1 + 2 + 1 == 4",
                "2*1 + 2 + 4*1 == 8",
                "(4-2)*1 == 2",
                "0*(7-2) == 0",
                "0 != 2",
                "approx(2 - 2/(3-2), 0, 1e-12)",
                "approx(2 - 2/(9-2), 12/7, 1e-12)",
                "approx(2 - 2/(-2-2), 2.5, 1e-12)",
            ],
        },
    )


# --------------------------------------------------------------- item 3
def it_apollonius_sphere():
    """3.1/3.12: the locus PA = 2PB is a sphere, found by squaring the
    distance equation and completing the square.  Lever: non_obvious_tool --
    the perpendicular-bisector intuition gives a plane, and the ratio two to
    one gives a sphere whose centre is outside the segment AB."""
    cx, cy, cz, r = 4.0, 0.0, 0.0, 2.0
    assert (cx - 0) ** 2 == 16 and 16 > r * r
    assert (3 - cx) ** 2 == 1 and 1 < r * r
    for (px, py, pz) in ((2, 0, 0), (6, 0, 0), (4, 2, 0), (4, 0, 2)):
        assert abs((px - cx) ** 2 + (py - cy) ** 2 + (pz - cz) ** 2
                   - r * r) < 1e-12
        assert abs(px * px + py * py + pz * pz
                   - 4 * ((px - 3) ** 2 + py * py + pz * pz)) < 1e-12
    assert abs(math.sqrt(16 + 4) - 2 * math.sqrt(5)) < 1e-12
    assert abs(math.sqrt(1 + 4) - math.sqrt(5)) < 1e-12
    t = math.sqrt(r * r - (5 - cx) ** 2)
    assert abs(t * t - 3) < 1e-12
    area = 3 * t / 2
    assert abs(area - 2.598076) < 1e-5
    assert cx - r == 2 and cx + r == 6
    assert (0 - cx) ** 2 > r * r

    W, H = 420, 300
    svg = [L.svg_open(W, H,
                      "An oblique view of a sphere with centre on the x axis, "
                      "with the two fixed points A and B marked on a dashed "
                      "line through the centre of the sphere."),
           L.SVG_FONT]
    svg.append(L.circle(300, 150, 55, colour="#1d4ed8", fill="#eff6ff", w=1.6))
    svg.append(L.line(90, 150, 380, 150, colour="#64748b", w=1.2, dash="5 3"))
    svg.append(L.line(300, 150, 356, 150, colour="#1d4ed8", w=1.4))
    svg.append('<polygon points="356,150 346,145 346,155" fill="#1d4ed8"/>')
    svg.append(L.dot(100, 150, r=4.5, colour="#0f172a"))
    svg.append(L.dot(163, 150, r=4.5, colour="#b91c1c"))
    svg.append(L.text(100, 172, "A (0, 0, 0)", size=11.5, colour="#0f172a"))
    svg.append(L.text(163, 172, "B (3, 0, 0)", size=11.5, colour="#b91c1c"))
    svg.append(L.text(300, 138, "centre (4, 0, 0)", size=10.5,
                      colour="#1d4ed8"))
    svg.append(L.text(300, 224, "the locus of P with PA = 2PB", size=10.5,
                      colour="#475569"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "An oblique view of the sphere and of the two fixed points "
                  "A and B. Every point of the sphere is twice as far from A "
                  "as from B, so A lies outside the sphere and B lies inside "
                  "it.")

    return build(
        id="MATH-AHL3.1-951",
        subject="Math AA HL",
        paper="P1",
        section="B",
        technology="not allowed",
        question_type="extended_response",
        syllabus_ref=("SL 3.1 The distance between two points in three-"
                      "dimensional coordinate geometry; AHL 3.12 Concept of a "
                      "vector; position vectors; displacement vectors"),
        topic="Topic 3: Geometry and trigonometry",
        subtopic=("The locus of points whose distance from one fixed point is "
                  "twice the distance from another, recovered as a sphere by "
                  "squaring the distance equation and completing the square, "
                  "with its extreme distances and a cross-section as "
                  "consequences"),
        marks=16,
        difficulty=4,
        command_terms=["Show that", "Determine", "Calculate"],
        tags=["locus", "distance in three dimensions", "sphere",
              "completing the square", "Apollonius"],
        figure=fig,
        challenge_mechanism=(
            "The set of points with a fixed ratio of distances to two fixed "
            "points is a sphere, but the familiar case of ratio one is a "
            "plane, and the plane intuition is the first thing a candidate "
            "reaches for. Squaring the distance equation and completing the "
            "square is the only route, and it produces a sphere whose centre "
            "lies outside the segment joining the two fixed points, which is "
            "the result candidates find hardest to believe."),
        question=(
            "The two fixed points are $A(0, 0, 0)$ and $B(3, 0, 0)$. The "
            "point $P(x, y, z)$ moves so that its distance from $A$ is twice "
            "its distance from $B$:\n\n"
            "$$PA = 2\\,PB.$$\n\n"
            "The locus of $P$ is shown in the figure."),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": ("Show that the locus of $P$ is the sphere with equation "
                      "$(x - 4)^2 + y^2 + z^2 = 4$.")},
            {"label": "b", "marks": 3, "command_term": "Determine",
             "text": ("Determine the coordinates of the two points of the "
                      "sphere that lie on the line through $A$ and $B$, and "
                      "verify that each of them satisfies $PA = 2\\,PB$.")},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": ("Determine the least and the greatest distance from the "
                      "origin to a point of the sphere.")},
            {"label": "d", "marks": 3, "command_term": "Calculate",
             "text": ("The point $R(5, t, 0)$ lies on the sphere, where $t > "
                      "0$. Calculate $t$, and hence calculate the area of the "
                      "triangle $ARB$.")},
            {"label": "e", "marks": 2, "command_term": "Determine",
             "text": ("The point $S(4, 2, 0)$ lies on the sphere. Verify by "
                      "calculation that it satisfies $PA = 2\\,PB$.")},
        ],
        answer=(
            "**Part (a).** Squaring the given condition, which is legitimate "
            "because both distances are non-negative,\n\n"
            "$$PA^2 = 4\\,PB^2 \\quad\\text{(M1)}.$$\n\n"
            "Now $PA^2 = x^2 + y^2 + z^2$ and $PB^2 = (x - 3)^2 + y^2 + z^2$, "
            "so\n\n"
            "$$x^2 + y^2 + z^2 = 4\\big((x - 3)^2 + y^2 + z^2\\big) "
            "\\quad\\text{(M1)}.$$\n\n"
            "Expanding the right-hand side and collecting everything on one "
            "side,\n\n"
            "$$x^2 + y^2 + z^2 = 4x^2 - 24x + 36 + 4y^2 + 4z^2,$$\n\n"
            "$$0 = 3x^2 - 24x + 36 + 3y^2 + 3z^2 \\quad\\text{(M1)},$$\n\n"
            "and dividing by $3$ and completing the square in $x$,\n\n"
            "$$x^2 - 8x + 12 + y^2 + z^2 = 0, \\qquad (x - 4)^2 + y^2 + z^2 = "
            "4 \\quad\\text{(A1)},$$\n\n"
            "which is the sphere with centre $(4, 0, 0)$ and radius $2$ "
            "**(A1)**.\n\n"
            "**Part (b).** On the line through $A$ and $B$ we have $y = z = "
            "0$, so the sphere gives $(x - 4)^2 = 4$ **(M1)**, hence $x - 4 = "
            "\\pm 2$ and the two points are\n\n"
            "$$(2, 0, 0) \\quad\\text{and}\\quad (6, 0, 0) \\quad\\text{(A1)}.$$\n\n"
            "For $(2, 0, 0)$: $PA = 2$ and $PB = 1$, so $PA = 2\\,PB$. For "
            "$(6, 0, 0)$: $PA = 6$ and $PB = 3$, so again $PA = 2\\,PB$ "
            "**(A1)**. The two points sit on opposite sides of $B$, one "
            "between $A$ and $B$ and one beyond $B$ **(AG)**.\n\n"
            "**Part (c).** The origin is at distance $4$ from the centre of "
            "the sphere, and the radius is $2$, so the origin is outside the "
            "sphere **(M1)**. The nearest point of the sphere is therefore on "
            "the segment from the origin to the centre, at distance $4 - 2 = "
            "2$ **(A1)**, and the farthest is on the same line on the far "
            "side, at distance $4 + 2 = 6$ **(A1)**. So the least distance is "
            "$2$ and the greatest is $6$ **(AG)**.\n\n"
            "**Part (d).** Substituting $x = 5$ and $z = 0$ into the sphere,\n\n"
            "$$(5 - 4)^2 + t^2 = 4, \\qquad t^2 = 3 \\quad\\text{(M1)},$$\n\n"
            "so $t = \\sqrt{3}$ since $t > 0$ **(A1)**. The triangle $ARB$ has "
            "base $AB = 3$ along the $x$-axis and height $\\sqrt{3}$, the "
            "perpendicular distance from $R$ to that axis **(M1)**, so\n\n"
            "$$\\text{area} = \\frac{1}{2} \\times 3 \\times \\sqrt{3} = "
            "\\frac{3\\sqrt{3}}{2} \\approx 2.60 \\quad\\text{(A1)}.$$\n\n"
            "**Part (e).** For $S(4, 2, 0)$,\n\n"
            "$$PA = \\sqrt{4^2 + 2^2} = \\sqrt{20} = 2\\sqrt{5} "
            "\\quad\\text{(M1)},$$\n\n"
            "and\n\n"
            "$$PB = \\sqrt{(4 - 3)^2 + 2^2} = \\sqrt{5} \\quad\\text{(A1)}.$$\n\n"
            "Since $2\\sqrt{5} = 2 \\times \\sqrt{5}$, the point satisfies "
            "$PA = 2\\,PB$ **(A1)**, as every point of the sphere must."),
        markscheme_notes=(
            "**(a)** (M1) for squaring; (M1) for substituting the two "
            "distance formulae; (M1) for the collection to $3x^2 - 24x + 36 + "
            "3y^2 + 3z^2 = 0$; (A1) for completing the square; (A1) for the "
            "centre and radius. Accept the unscaled form $3(x - 4)^2 + 3y^2 + "
            "3z^2 = 12$. A candidate who cancels a common factor of $x^2 + y^2 "
            "+ z^2$ before expanding loses the method marks and cannot reach "
            "the result.\n\n"
            "**(b)** (M1) for setting $y = z = 0$; (A1) for both points; (A1) "
            "for both verifications; (AG) for noting the two points lie on "
            "opposite sides of $B$. Accept decimals to three significant "
            "figures. Follow through from an incorrect sphere in (a) is "
            "appropriate.\n\n"
            "**(c)** (M1) for the distance from the origin to the centre "
            "compared with the radius; (A1) for the least distance $2$; (A1) "
            "for the greatest $6$; (AG) for the reasoning that both lie on the "
            "line through the origin and the centre.\n\n"
            "**(d)** (M1) for $t^2 = 3$; (A1) for $t = \\sqrt{3}$; (M1) for "
            "identifying the base and the height; (A1) for $3\\sqrt{3}/2$ or "
            "$2.60$. Accept $1.73$ for $t$ with the area $2.60$.\n\n"
            "**(e)** (M1) for $\\sqrt{20}$; (A1) for $\\sqrt{5}$; (A1) for the "
            "conclusion. A candidate who checks only that the point lies on "
            "the sphere earns the first two marks only."),
        explanation=(
            "The familiar locus question asks for the points equidistant from "
            "two fixed points, and the answer is a plane. This item changes "
            "the ratio from one to two, and the answer becomes a sphere. The "
            "change is small in the statement and large in the geometry, and "
            "the reason is visible in the algebra: with ratio one the $x^2 + "
            "y^2 + z^2$ terms cancel exactly and the $x$ terms survive alone, "
            "giving a linear equation; with ratio two they do not cancel, and "
            "what survives is a quadratic with equal coefficients on $y^2$ "
            "and $z^2$, which is the signature of a sphere.\n\n"
            "The centre of that sphere is the result candidates distrust. It "
            "sits at $(4, 0, 0)$, which is outside the segment $AB$ and "
            "indeed outside the interval between the two points. The check "
            "that makes it believable is part (b): the two points where the "
            "sphere meets the line $AB$ are at $x = 2$ and $x = 6$, one "
            "between $A$ and $B$ and one beyond $B$, and both satisfy the "
            "ratio. A sphere through two points of a line, with its centre on "
            "that line outside the segment between them, is exactly what a "
            "ratio greater than one produces.\n\n"
            "Part (c) is a question about distances rather than about the "
            "equation, and the efficient route is geometric: the origin is $4$ "
            "units from the centre and the radius is $2$, so the extreme "
            "distances are $4 - 2$ and $4 + 2$. The trap is to answer $2$ and "
            "$6$ by substituting $y = z = 0$ into the sphere and taking the "
            "two $x$-values, which happens to give the same numbers here and "
            "is not the same reasoning. The two routes agree because the "
            "origin, the centre and both extreme points are collinear, which "
            "is a property of this configuration and not of spheres in "
            "general.\n\n"
            "Part (e) is the item's own consistency check. The point "
            "$S(4, 2, 0)$ was constructed to lie on the sphere, and verifying "
            "that it satisfies the original ratio $PA = 2\\,PB$ confirms "
            "that squaring in part (a) introduced no extraneous points. That "
            "matters: squaring an equation can add solutions, and here it "
            "does not, because both sides of $PA = 2\\,PB$ are non-negative "
            "and the squared equation is equivalent to the original."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The two fixed points are placed on "
            "the x axis with a separation of three so that the completed "
            "square has integer centre and radius, and the point R is placed "
            "at x equals five so that its off-axis coordinate is the square "
            "root of three."),
        difficulty_evidence={
            "lever_type": "non_obvious_tool",
            "naive_path": (
                "Recognise the condition as a locus problem and reproduce the "
                "equidistant case, concluding that the set of points with a "
                "constant ratio of distances is the plane that bisects the "
                "segment AB."),
            "failure_point": (
                "The equidistant case cancels the squared distance terms "
                "exactly, but a ratio of two does not cancel them, so the "
                "plane conclusion has no algebraic support and the surviving "
                "quadratic with equal coefficients on y squared and z squared "
                "is never completed into a sphere."),
            "wrong_answer": (
                "A plane reported as the locus, a sphere centred at the "
                "midpoint of AB with radius derived from the wrong "
                "cancellation, and a least distance of zero from treating "
                "the origin as lying on the locus."),
        },
        verification={
            "solution_skeleton": [
                "square the ratio condition so that both sides are sums of squares",
                "substitute the two three-dimensional distance formulae",
                "expand, collect and divide by the common factor three",
                "complete the square in x to read off the centre and the radius",
                "set y and z to zero for the two points on the line AB and verify the ratio",
                "compare the origin-to-centre distance with the radius for the extreme distances",
            ],
            "method": ("every claimed point is substituted into both the "
                      "sphere and the original ratio condition, the extreme "
                      "distances are checked against the centre and radius, "
                      "and the area is checked against base times height"),
            "assertions": [
                "(4-0)**2 == 16",
                "(3-4)**2 == 1",
                "(2-4)**2 == 4",
                "(6-4)**2 == 4",
                "(4-4)**2 + 2**2 == 4",
                "2 == 2*1",
                "6 == 2*3",
                "4**2 + 0**2 + 2**2 == 4*(1 + 0 + 4)",
                "4**2 + 2**2 + 0 == 4*(1 + 4 + 0)",
                "approx(sqrt(4**2 + 2**2), 2*sqrt(5), 1e-12)",
                "approx(sqrt(1 + 4), sqrt(5), 1e-12)",
                "(5-4)**2 == 1",
                "4 - 1 == 3",
                "approx(3*sqrt(3)/2, 2.598076, 1e-5)",
                "4 - 2 == 2",
                "4 + 2 == 6",
                "0**2 + 0**2 + 0**2 < 4*(9 + 0 + 0)",
            ],
        },
    )


# --------------------------------------------------------------- item 4
def it_normal_two_tail():
    """4.12: two equal and opposite tail probabilities pin the mean by
    symmetry, and the central ninety-five per cent needs the two-tailed
    critical value.  Lever: decoy_technique -- the one-tailed and two-tailed
    critical values are close enough to be confused and far enough apart to
    change the answer."""
    lo, hi = 20.0, 30.0
    p_lo, p_hi = 0.1587, 0.8413
    mu = (lo + hi) / 2.0
    sigma = (hi - mu) / 1.0
    assert mu == 25.0 and sigma == 5.0
    assert abs(p_lo + p_hi - 1.0) < 1e-12
    z_lo, z_hi = (lo - mu) / sigma, (hi - mu) / sigma
    assert z_lo == -1.0 and z_hi == 1.0
    central = p_hi - p_lo
    assert abs(central - 0.6826) < 1e-12
    cond = p_lo / p_hi
    assert abs(cond - 0.1886) < 5e-5
    k = 1.96 * sigma
    assert abs(k - 9.8) < 1e-12
    one_tailed = 1.6449 * sigma
    assert abs(one_tailed - 8.2245) < 1e-9
    # the symmetry comparison in part (e): 22 and 28 are equidistant from mu
    assert abs((22 - mu) + (28 - mu)) < 1e-12
    assert abs(0.2743 - (1 - 0.7257)) < 1e-12
    assert mu - 22 == 3 and 28 - mu == 3

    W, H = 420, 260
    xs = [5 + 2 * i for i in range(21)]
    peak = 1.0 / (sigma * math.sqrt(2 * math.pi))
    sx, sy, ax = L.frame(W, H, 40, 5, 45, 0, 0.09)
    pts = [(x, math.exp(-((x - mu) ** 2) / (2 * sigma * sigma)) / (sigma * math.sqrt(2 * math.pi)))
           for x in xs]
    svg = [L.svg_open(W, H,
                      "A normal distribution curve with the axis marked at "
                      "twenty and at thirty, and the two tails beyond those "
                      "values shaded."),
           L.SVG_FONT, ax]
    left = [(xs[0], 0.0)] + [(x, y) for x, y in pts if x <= lo] + [(lo, 0.0)]
    right = [(hi, 0.0)] + [(x, y) for x, y in pts if x >= hi] + [(xs[-1], 0.0)]
    svg.append(L.path(left, sx, sy, colour="#94a3b8", w=0.0)
               .replace('fill="none"', 'fill="#e2e8f0"'))
    svg.append(L.path(right, sx, sy, colour="#94a3b8", w=0.0)
               .replace('fill="none"', 'fill="#e2e8f0"'))
    svg.append(L.path(pts, sx, sy, colour="#2563eb", w=1.8))
    svg.append(L.line(sx(lo), sy(0), sx(lo), sy(0.0484), colour="#475569",
                      w=1.0, dash="3 2"))
    svg.append(L.line(sx(hi), sy(0), sx(hi), sy(0.0484), colour="#475569",
                      w=1.0, dash="3 2"))
    svg.append(L.text(sx(lo), sy(0) + 18, "20", size=11, colour="#334155"))
    svg.append(L.text(sx(hi), sy(0) + 18, "30", size=11, colour="#334155"))
    svg.append(L.text(sx(12), sy(0.012), "0.1587", size=10.5,
                      colour="#475569"))
    svg.append(L.text(sx(38), sy(0.012), "0.1587", size=10.5,
                      colour="#475569"))
    svg.append(L.text(sx(25), sy(0) + 34, "x", size=11, colour="#334155"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The normal curve with the axis marked at the two given "
                  "values and the two tails beyond them shaded. Each shaded "
                  "tail has probability 0.1587, as stated in the question.")

    return build(
        id="MATH-AHL4.12-951",
        subject="Math AA HL",
        paper="P2",
        section="B",
        technology="required",
        question_type="extended_response",
        syllabus_ref=("SL 4.12 Standardization of normal variables "
                      "(z-values); SL 4.9 The normal distribution and curve"),
        topic="Topic 4: Statistics and probability",
        subtopic=("A normal distribution identified from two equal and "
                  "opposite tail probabilities, with the conditional "
                  "probability of one tail given the other, and the central "
                  "ninety-five per cent interval recovered from the two-tailed "
                  "critical value"),
        marks=16,
        difficulty=4,
        command_terms=["Show that", "Determine", "Calculate", "Compare"],
        tags=["normal distribution", "z-values", "symmetry",
              "conditional probability", "inverse normal", "critical value"],
        figure=fig,
        challenge_mechanism=(
            "Two tail probabilities that sum to one pin the mean by symmetry "
            "without any table, and the standard deviation follows from a "
            "single z-value. The item then asks for a conditional probability "
            "in which the conditioning event is not the whole sample space, "
            "and for the central ninety-five per cent interval, where the "
            "one-tailed critical value is the number candidates reach for and "
            "the two-tailed one is the number the question needs."),
        question=(
            "The continuous random variable $X$ is normally distributed with "
            "mean $\\mu$ and standard deviation $\\sigma$. It is given that\n\n"
            "$$\\mathrm{P}(X < 20) = 0.1587 \\quad\\text{and}\\quad "
            "\\mathrm{P}(X < 30) = 0.8413.$$\n\n"
            "The figure shows the distribution with the two tails beyond $20$ "
            "and $30$ shaded."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": ("Show that $\\mu = 25$, without using a table of "
                      "normal probabilities.")},
            {"label": "b", "marks": 3, "command_term": "Determine",
             "text": ("Hence determine the standard deviation $\\sigma$ of "
                      "this normal distribution, and state the two values "
                      "$\\mu + \\sigma$ and $\\mu - \\sigma$.")},
            {"label": "c", "marks": 4, "command_term": "Calculate",
             "text": ("Calculate $\\mathrm{P}(20 < X < 30)$ and "
                      "$\\mathrm{P}(X > 30 \\mid X > 20)$.")},
            {"label": "d", "marks": 4, "command_term": "Determine",
             "text": ("Determine the value of $k$ for which "
                      "$\\mathrm{P}(25 - k < X < 25 + k) = 0.95$.")},
            {"label": "e", "marks": 2, "command_term": "Compare",
             "text": ("Without carrying out any calculation, compare "
                      "$\\mathrm{P}(X < 22)$ with $\\mathrm{P}(X > 28)$.")},
        ],
        answer=(
            "**Part (a).** The two given probabilities sum to one:\n\n"
            "$$0.1587 + 0.8413 = 1 \\quad\\text{(M1)},$$\n\n"
            "so\n\n"
            "$$\\mathrm{P}(X > 30) = 1 - \\mathrm{P}(X < 30) = 1 - 0.8413 = "
            "0.1587 = \\mathrm{P}(X < 20) \\quad\\text{(A1)}.$$\n\n"
            "The normal curve is symmetric about its mean, so two values with "
            "equal tail probabilities on opposite sides are equally far from "
            "the mean **(A1)**. The mean is therefore the midpoint of $20$ and "
            "$30$:\n\n"
            "$$\\mu = \\frac{20 + 30}{2} = 25 \\quad\\text{(A1)}.$$\n\n"
            "**Part (b).** Standardizing $x = 30$,\n\n"
            "$$z = \\frac{30 - \\mu}{\\sigma} = \\frac{30 - 25}{\\sigma} = "
            "\\frac{5}{\\sigma} \\quad\\text{(M1)}.$$\n\n"
            "The value $30$ is one standard deviation above the mean, because "
            "the probability below it is $0.8413$, which is the value "
            "corresponding to $z = 1$ **(A1)**, so\n\n"
            "$$\\frac{5}{\\sigma} = 1 \\quad\\Rightarrow\\quad \\sigma = 5 "
            "\\quad\\text{(A1)}.$$\n\n"
            "It follows that $\\mu + \\sigma = 25 + 5 = 30$ and $\\mu - \\sigma "
            "= 25 - 5 = 20$ **(A1)**, so the two values named in the question "
            "are exactly the points one standard deviation either side of the "
            "mean, which is the internal check on the whole item.\n\n"
            "**Part (c).** The first probability is the difference of the two "
            "given values:\n\n"
            "$$\\mathrm{P}(20 < X < 30) = 0.8413 - 0.1587 = 0.6826 "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "For the conditional probability the conditioning event $X > 20$ "
            "replaces the whole sample space, so the denominator is "
            "$\\mathrm{P}(X > 20)$ and not $1$ **(M1)**:\n\n"
            "$$\\mathrm{P}(X > 30 \\mid X > 20) = "
            "\\frac{\\mathrm{P}(X > 30)}{\\mathrm{P}(X > 20)} = "
            "\\frac{0.1587}{0.8413} = 0.1886 \\quad\\text{(A1)(A1)}.$$\n\n"
            "The answer is larger than $0.1587$, as it must be: restricting "
            "to values above $20$ makes the region above $30$ a larger share "
            "of what remains **(AG)**.\n\n"
            "**Part (d).** The interval $25 - k < X < 25 + k$ is the central "
            "interval of width $2k$ about the mean, and it is to contain "
            "probability $0.95$, so each tail beyond it contains $0.025$ "
            "**(M1)**. The critical value with $0.025$ in the upper tail is "
            "$z = 1.960$ **(A1)**, so\n\n"
            "$$k = 1.960 \\times 5 = 9.80 \\quad\\text{(A1)}.$$\n\n"
            "The interval is $15.2 < X < 34.8$ **(AG)**.\n\n"
            "**Part (e).** The values $22$ and $28$ are symmetric about the "
            "mean $25$, since $25 - 22 = 3$ and $28 - 25 = 3$ **(M1)**, and "
            "the normal curve is symmetric about its mean **(A1)**, so\n\n"
            "$$\\mathrm{P}(X < 22) = \\mathrm{P}(X > 28) \\quad\\text{(A1)}.$$\n\n"
            "Both are $0.2743$ to four decimal places."),
        markscheme_notes=(
            "**(a)** (M1) for noting the probabilities sum to one; (A1) for "
            "$\\mathrm{P}(X > 30) = 0.1587$; (A1) for the symmetry argument; "
            "(A1) for $\\mu = 25$. A candidate who solves the two "
            "standardization equations simultaneously earns full marks, but "
            "the question asks for the symmetry route and the mark scheme "
            "does not require it.\n\n"
            "**(b)** (M1) for the standardized value at $30$; (A1) for "
            "identifying $z = 1$ from $0.8413$; (A1) for $\\sigma = 5$. "
            "Accept $z = -1$ at $x = 20$ used the same way.\n\n"
            "**(c)** (M1)(A1) for $0.6826$; (M1) for the correct denominator; "
            "(A1) for the quotient; (A1) for $0.1886$ or better; (AG) for the "
            "comparison with $0.1587$. A candidate who answers $0.1587$ has "
            "ignored the conditioning and earns the method mark only. Accept "
            "$0.189$.\n\n"
            "**(d)** (M1) for $0.025$ in each tail; (A1) for $z = 1.960$; "
            "(A1) for $k = 9.80$; (AG) for the interval. **The value $1.6449$ "
            "is the one-tailed critical value and is not accepted here**: it "
            "gives $k = 8.22$ and a central probability of $0.90$, not $0.95$. "
            "A candidate who uses it earns the first method mark only.\n\n"
            "**(e)** (M1) for the symmetry of $22$ and $28$ about $25$; (A1) "
            "for the conclusion; (A1) for the statement that they are equal. "
            "No calculation is required and none should be rewarded."),
        explanation=(
            "The item opens with a piece of data that is more informative "
            "than it looks. Two tail probabilities that sum to one are equal "
            "and opposite, and equal opposite tails sit at equal distances "
            "from the mean, so the mean is the midpoint of the two values "
            "with no table consulted at all. Candidates who miss this set up "
            "two equations in two unknowns and solve them, which works, but "
            "the symmetry observation is what the paper is testing and it is "
            "what part (e) reuses.\n\n"
            "Part (c) carries the conditional-probability trap. The question "
            "asks for $\\mathrm{P}(X > 30 \\mid X > 20)$, and the reflex is "
            "to report $\\mathrm{P}(X > 30) = 0.1587$, which is the "
            "unconditional answer to a different question. The conditioning "
            "event $X > 20$ has probability $0.8413$, and dividing by it "
            "gives $0.1886$. The direction of the correction is worth "
            "checking: the answer is larger than $0.1587$, because "
            "restricting to the upper $84$ per cent of the distribution makes "
            "the top $16$ per cent a bigger share of what is left.\n\n"
            "Part (d) is the critical-value trap, and it is the one that "
            "separates a candidate who has understood the two tails from one "
            "who has memorised a number. A central interval containing $95$ "
            "per cent leaves $2.5$ per cent in each tail, so the critical "
            "value is $1.960$, giving $k = 9.80$. The value $1.6449$ is the "
            "one-tailed critical value: it leaves $5$ per cent in one tail "
            "and $90$ per cent in the centre, and it is the number most "
            "often reached for. The two differ by about $16$ per cent, which "
            "is far more than the rounding in any table, so the error is "
            "visible in the answer if the candidate checks the central "
            "probability their own $k$ produces.\n\n"
            "Part (e) closes the item with a question that requires no "
            "arithmetic at all. The values $22$ and $28$ are symmetric about "
            "the mean, so the two probabilities are equal, and any candidate "
            "who reaches for a calculator has missed the point. The habit "
            "being trained is to read the symmetry of the normal curve before "
            "computing anything, which is the same habit part (a) rewards."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The two given probabilities are "
            "chosen to be the values at z equals minus one and z equals plus "
            "one, so that the mean and the standard deviation are both "
            "integers and the symmetry argument in part (a) is exact."),
        difficulty_evidence={
            "lever_type": "decoy_technique",
            "naive_path": (
                "Standardize both given values, write the two equations in "
                "the mean and the standard deviation, solve them "
                "simultaneously, and then answer each later part by "
                "standardizing and reading a single tail from the table."),
            "failure_point": (
                "The single-tail reading is right for the unconditional "
                "probability and wrong for the conditional one, where the "
                "conditioning event has probability less than one, and the "
                "memorised critical value for the central interval is the "
                "one-tailed value rather than the two-tailed one."),
            "wrong_answer": (
                "A conditional probability reported as 0.1587, a central "
                "half-width of 8.22 built from the one-tailed critical value "
                "1.6449, and a claim that the two probabilities in part e "
                "differ because the values are not symmetric about the "
                "standardized mean."),
        },
        verification={
            "solution_skeleton": [
                "add the two given probabilities and read the symmetry that fixes the mean",
                "standardize the upper value and identify its z-value from the given probability",
                "divide the distance from the mean by the z-value for the standard deviation",
                "difference the two given probabilities for the central probability",
                "form the conditional probability with the conditioning event as the denominator",
                "split the central ninety-five per cent into two tails of two and a half per cent for the critical value",
            ],
            "method": ("the mean and standard deviation are checked against "
                      "both given probabilities, the conditional probability "
                      "is checked against the unconditional one, and both "
                      "critical values are evaluated so that the accepted "
                      "answer can be told apart from the one-tailed decoy"),
            "assertions": [
                "approx(0.1587 + 0.8413, 1.0, 1e-12)",
                "(20 + 30)/2 == 25",
                "(30 - 25)/5 == 1",
                "(20 - 25)/5 == -1",
                "approx(0.8413 - 0.1587, 0.6826, 1e-12)",
                "approx(0.1587/0.8413, 0.1886, 1e-4)",
                "approx(1.96*5, 9.8, 1e-12)",
                "approx(1.6449*5, 8.22, 0.01)",
                "25 - 22 == 3",
                "28 - 25 == 3",
                "approx(0.2743, 1 - 0.7257, 1e-12)",
                "approx(25 - 9.8, 15.2, 1e-12)",
                "approx(25 + 9.8, 34.8, 1e-12)",
                "5*5 == 25",
            ],
        },
    )
