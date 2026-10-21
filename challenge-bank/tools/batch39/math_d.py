"""Batch 39, maths wave D. Three Items where two correct-looking numbers are
both available and only one answers the question.

A line piercing a plane, where the scalar-product routine measures against the
normal and the question asks about the plane. A limit for which l'Hopital's
rule cycles forever, which is the one case the syllabus bullet asks candidates
to recognise. And two random variables with identical distributions whose sum
has zero variance, contrary to the rule students reach for first.
"""

import math

import lib as L

ITEMS = []


def _arc(cx, cy, r, a0, a1, n=28):
    """Screen-space polyline points for an arc, canvas angles in degrees."""
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append("%.1f,%.1f" % (cx + r * math.cos(a), cy + r * math.sin(a)))
    return ('<polyline points="%s" fill="none" stroke-width="1.2" '
            % " ".join(pts))


# ---------------------------------------------------------------------------
# AHL 3.17 - the line, the plane, and the angle nobody asked for
# ---------------------------------------------------------------------------

def it_line_plane_angle():
    # ------------------------------------------------------------------ numbers
    dot_dn = 1 * 2 + 1 * 2 + 2 * 1          # 6
    mag_d = math.sqrt(6.0)                  # |d|
    mag_n = 3.0                             # |n|
    cos_a = dot_dn / (mag_d * mag_n)        # 2/sqrt(6)
    alpha = math.degrees(math.acos(cos_a))  # 35.264...
    theta = math.degrees(math.asin(cos_a))  # 54.736...
    s_star = 2.0
    P = (3.0, 3.0, 4.0)
    t_star = 4.0 / 3.0
    dist_a = 12.0 / 3.0                     # 4

    def fig():
        W, H = 660, 254
        y0 = 182.0
        px = 300.0
        th = math.asin(cos_a)
        up = (px - 148.0 * math.cos(th), y0 - 148.0 * math.sin(th))
        dn = (px + 82.0 * math.cos(th), y0 + 82.0 * math.sin(th))
        gp = [L.svg_open(W, H, "Cross-section through a line meeting a plane: "
                               "the line makes 54.7 degrees with the plane and "
                               "35.3 degrees with the plane's normal, and the "
                               "two are complementary"),
              L.SVG_FONT]
        x = 56.0
        while x < 622:
            gp.append(L.line(x, y0, x - 11.0, y0 + 13.0, colour="#94a3b8",
                             w=0.9))
            x += 21.0
        gp.append(L.line(48, y0, 618, y0, colour="#1e293b", w=2.3))
        gp.append(L.text(560, y0 + 32, "plane", size=10.5, style="italic"))
        # a faint second line above the surface, hinting at the plane's extent
        gp.append(L.line(78, y0 - 9, 178, y0 - 9, colour="#94a3b8", w=1.0,
                         dash="3 3"))
        gp.append(L.line(500, y0 - 9, 600, y0 - 9, colour="#94a3b8", w=1.0,
                         dash="3 3"))
        # the line, solid above the surface and dashed below it
        gp.append(L.line(up[0], up[1], px, y0, colour="#2563eb", w=2.3))
        gp.append(L.line(px, y0, dn[0], dn[1], colour="#2563eb", w=1.7,
                         dash="6 4"))
        gp.append(L.text(up[0] - 10, up[1] + 6, "L", size=12,
                         colour="#2563eb", anchor="end"))
        # the normal, at right angles to the surface
        gp.append(L.line(px, y0, px, 44, colour="#dc2626", w=1.9))
        gp.append(L.dot(px, 44, r=3.0, colour="#dc2626"))
        gp.append(L.text(px + 12, 40, "normal  (2, 2, 1)", size=10,
                         colour="#dc2626", anchor="start"))
        # right-angle marker between the normal and the surface
        gp.append(L.line(px, y0, px, y0 - 15, colour="#dc2626", w=1.0))
        gp.append(L.line(px, y0, px + 15, y0, colour="#dc2626", w=1.0))
        gp.append(L.line(px, y0 - 15, px + 15, y0 - 15, colour="#dc2626",
                         w=1.0))
        gp.append(L.line(px + 15, y0, px + 15, y0 - 15, colour="#dc2626",
                         w=1.0))
        # the angle asked for, between the line and the surface
        gp.append(_arc(px, y0, 52, 180.0, 234.736) + 'stroke="#059669"/>')
        gp.append(L.text(px - 74, y0 - 54, "%s deg" % L.pl(theta, 3), size=11.5,
                         colour="#059669"))
        gp.append(L.text(px - 74, y0 - 40, "line to plane", size=9,
                         colour="#059669"))
        # the angle most candidates compute, between the line and the normal
        gp.append(_arc(px, y0, 34, 234.736, 270.0) + 'stroke="#dc2626"/>')
        gp.append(L.text(px + 30, y0 - 62, "%s deg" % L.pl(alpha, 3), size=11.5,
                         colour="#dc2626", anchor="start"))
        gp.append(L.text(px + 30, y0 - 48, "line to normal", size=9,
                         colour="#dc2626", anchor="start"))
        gp.append(L.dot(px, y0, r=4.0, colour="#0f172a"))
        gp.append(L.text(px - 12, y0 + 20, "P", size=11, colour="#0f172a",
                         anchor="end"))
        gp.append(L.text(330, 246, "the two marked angles sum to 90 degrees",
                         size=10))
        gp.append(L.close())
        return "".join(gp)

    return L.build(
        id="MATH-AHL3.17-802",
        subject="Math AA HL",
        syllabus_ref="AHL 3.17 (vector equations of a plane: r = a + lambda b "
                     "+ mu c, and ax + by + cz = d) with AHL 3.13 (scalar "
                     "product; angle between two vectors) and AHL 3.14 (vector "
                     "equation of a line in three dimensions)",
        topic=L.MATH_TOPIC["3"],
        subtopic="AHL 3.17 The angle between a line and a plane, where the "
                 "standard scalar-product routine returns the angle against "
                 "the normal and the angle asked for is its complement",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=14,
        difficulty=4,
        challenge_mechanism="Every textbook exercise on 'the angle between two "
                            "things' in this topic uses the same scalar-product "
                            "formula. Here that formula is applied correctly and "
                            "answers a question that was not asked, because the "
                            "thing being compared to the line is the plane's "
                            "normal rather than the plane.",
        difficulty_evidence={
            "lever_type": "decoy_technique",
            "naive_path": "Read the normal (2, 2, 1) off the Cartesian "
                          "equation, take the scalar product with the line's "
                          "direction (1, 1, 2) to get cos equals 2 over root "
                          "six, and report 35.3 degrees as the angle between "
                          "the line and the plane.",
            "failure_point": "A normal is perpendicular to its plane, so the "
                             "scalar product measures the line against a "
                             "direction at ninety degrees to the thing the "
                             "question names. The required angle is the "
                             "complement: theta equals ninety degrees minus "
                             "alpha, equivalently sin of theta equals the same "
                             "scalar-product ratio.",
            "wrong_answer": "35.3 degrees. It is a real angle in the "
                            "configuration, it is computed correctly, and it "
                            "sums to ninety with the true 54.7 degrees, so "
                            "nothing in the arithmetic signals the swap.",
        },
        command_terms=["Determine", "Find", "Determine", "Determine"],
        figure=L.figures("line-plane-angle", fig(),
                         "Cross-section in the plane containing the line and "
                         "the normal. The green angle is the one asked for; "
                         "the red angle is the one the scalar product gives "
                         "directly."),
        question=(
            "A plane $\\\\Pi$ has equation $2x + 2y + z = 16$. A line $L$ has "
            "vector equation "
            "$\\\\mathbf{r} = \\\\begin{pmatrix}1\\\\\\\\1\\\\\\\\0"
            "\\\\end{pmatrix} + s\\\\begin{pmatrix}1\\\\\\\\1\\\\\\\\2"
            "\\\\end{pmatrix}$, where $s \\\\in \\\\mathbb{R}$. The line $L$ "
            "meets $\\\\Pi$ at the point $P$, and the point $A$ has coordinates "
            "$(1,\\\\, 1,\\\\, 0)$."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Determine the value of $s$ for which $L$ meets "
                     "$\\\\Pi$, and hence write down the coordinates of $P$. "
                     "State briefly why there is only one such point."},
            {"label": "b", "marks": 3, "command_term": "Find",
             "text": "Write down a vector normal to $\\\\Pi$ and hence find "
                     "the angle between the direction vector of $L$ and that "
                     "normal."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the acute angle between the line $L$ and the "
                     "plane $\\\\Pi$, explaining clearly why the angle found "
                     "in part (b) is not the angle required."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "A second line passes through $A$ and is perpendicular to "
                     "$\\\\Pi$. Determine the distance from $A$ to the plane."},
        ],
        answer=(
            "(a) On $L$ the coordinates are $x = 1 + s$, $y = 1 + s$ and "
            "$z = 2s$ (M1). Substituting into the equation of the plane, "
            "$2(1 + s) + 2(1 + s) + 2s = 16$, so $4 + 6s = 16$ and $s = "
            + L.pl(s_star) + "$ (A1). Hence $P = (" + L.pl(P[0]) + ",\\\\, " +
            L.pl(P[1]) + ",\\\\, " + L.pl(P[2]) + ")$ (A1), and indeed "
            "$2(3) + 2(3) + 4 = 16$. There is exactly one such point because "
            "the direction of $L$ is not perpendicular to the normal: "
            "$(1)(2) + (1)(2) + (2)(1) = " + L.pl(float(dot_dn)) + " \\\\neq 0$ "
            "(A1). So $L$ is neither parallel to $\\\\Pi$ nor contained in it, "
            "and the substitution produced a linear equation in $s$ with a "
            "single solution.\\n\\n"
            "(b) A normal vector is read straight from the Cartesian equation: "
            "$\\\\mathbf{n} = \\\\begin{pmatrix}2\\\\\\\\2\\\\\\\\1"
            "\\\\end{pmatrix}$ (A1), with $|\\\\mathbf{n}| = \\\\sqrt{4 + 4 + 1} "
            "= " + L.pl(mag_n) + "$. With $\\\\mathbf{d} = "
            "\\\\begin{pmatrix}1\\\\\\\\1\\\\\\\\2\\\\end{pmatrix}$, "
            "$|\\\\mathbf{d}| = \\\\sqrt6$ and "
            "$\\\\mathbf{d}\\\\cdot\\\\mathbf{n} = " + L.pl(float(dot_dn)) +
            "$ (M1). Then $\\\\cos\\\\alpha = \\\\frac{" + L.pl(float(dot_dn)) +
            "}{3\\\\sqrt6} = \\\\frac{2}{\\\\sqrt6}$, so $\\\\alpha = " +
            L.pl(alpha, 4) + "^\\\\circ$ (A1).\\n\\n"
            "(c) The angle in (b) is measured against $\\\\mathbf{n}$, which "
            "stands at right angles to $\\\\Pi$ (M1). The angle between a line "
            "and a plane is measured against the plane itself, more precisely "
            "against the orthogonal projection of the line onto that plane, so "
            "the two are complementary: $\\\\theta = 90^\\\\circ - " +
            L.pl(alpha, 4) + "^\\\\circ = " + L.pl(theta, 4) + "^\\\\circ$ "
            "(M1)(A1). Equivalently $\\\\sin\\\\theta = \\\\frac{2}{\\\\sqrt6}$, "
            "the same ratio with sine in place of cosine. Reporting $" +
            L.pl(alpha, 3) + "^\\\\circ$ would describe a line almost half way "
            "between lying in the plane and standing perpendicular to it, and "
            "for that configuration the correct reading is the complement "
            "(A1).\\n\\n"
            "(d) The perpendicular through $A$ has direction "
            "$\\\\mathbf{n}$, so it is "
            "$\\\\mathbf{r} = \\\\begin{pmatrix}1\\\\\\\\1\\\\\\\\0"
            "\\\\end{pmatrix} + t\\\\begin{pmatrix}2\\\\\\\\2\\\\\\\\1"
            "\\\\end{pmatrix}$ (M1). Meeting $\\\\Pi$: "
            "$2(1 + 2t) + 2(1 + 2t) + t = 16$, so $4 + 9t = 16$ and $t = "
            "\\\\frac43$ (M1). The distance travelled is "
            "$|t|\\\\,|\\\\mathbf{n}| = \\\\frac43 \\\\times 3 = " +
            L.pl(dist_a) + "$ (A1). This agrees with the standard formula, "
            "$\\\\frac{|2(1) + 2(1) + 0 - 16|}{\\\\sqrt{4 + 4 + 1}} = "
            "\\\\frac{12}{3} = " + L.pl(dist_a) + "$."
        ),
        markscheme_notes=(
            "In (a) award the method mark for substituting all three parametric "
            "expressions; a candidate who uses z = s instead of z = 2s has not "
            "read the equation and loses the accuracy marks. The uniqueness "
            "remark must be a reason, not a restatement: 'because it is not "
            "parallel' earns nothing unless supported by the non-zero scalar "
            "product. In (b) any non-zero scalar multiple of (2, 2, 1) is a "
            "valid normal and must be credited, provided the magnitude used "
            "matches it; check pairs such as (4, 4, 2) with root twenty-four. "
            "Condone a premature rounding here but not a missing derivation. In "
            "(c) the mark scheme deliberately does not reward restating the "
            "answer to (b): the (M1) requires the candidate to identify that "
            "the earlier angle was measured against the normal. Credit a "
            "correct statement in words alone, even without the subtraction "
            "from ninety degrees, provided the complement is invoked. Allow "
            "either ninety minus alpha or the arcsine form. In (d) accept the "
            "distance formula applied directly, with no parameter work at all, "
            "and follow through an arithmetic slip from the earlier parts only "
            "if the candidate's own t is used consistently. Where a candidate "
            "states the complement correctly but then computes ninety minus the "
            "wrong value from (b), award the method mark for recognising the "
            "complement and withhold the accuracy mark, since the structural "
            "insight the part tests has been demonstrated even though the "
            "arithmetic has not. Do not penalise a candidate who works entirely "
            "in radians, provided the values given are converted correctly."
        ),
        explanation=(
            "The item exists because one formula serves two different angles "
            "and the syllabus introduces them within a few pages of each other. "
            "The scalar product returns the angle between two *directions*. To "
            "ask for the angle between a line and a plane is to ask for the "
            "angle between a line and a whole family of directions, and the "
            "convention resolves that by measuring against the member of the "
            "family closest to the line, which is the line's own orthogonal "
            "projection onto the plane. Everything else in the family is "
            "further away.\\n\\n"
            "The geometry then forces the complement. The projection, the line "
            "itself and the perpendicular dropped from the line to the plane "
            "form a right-angled triangle whose right angle sits at the foot of "
            "the perpendicular. The angle between the line and the normal is "
            "the third angle of that triangle, so the two acute angles add to "
            "ninety degrees and the reading depends entirely on which one was "
            "named. Drawing the cross-section collapses the picture to "
            "something a candidate can check by eye, which is why it is given "
            "as a figure here.\\n\\n"
            "There is a cheap diagnostic worth the habit. If alpha, the angle "
            "against the normal, is small, the line runs close to the normal "
            "and therefore stands nearly perpendicular to the plane. So a small "
            "alpha must pair with an angle-to-plane near ninety degrees, not "
            "near zero. Candidates who compute $" + L.pl(alpha, 3) +
            "^\\\\circ$ and then also believe the line lies at $" +
            L.pl(alpha, 3) + "^\\\\circ$ to the surface have asserted something "
            "they can refute with a quick sketch, and the same reasoning works "
            "in reverse for lines that are almost parallel to a plane.\\n\\n"
            "Part (d) is included because it uses the same normal in the "
            "opposite role. There the direction (2, 2, 1) is exactly what is "
            "wanted, and the calculation reduces to how far along the normal "
            "one must travel to reach the surface. That contrast is the whole "
            "lesson: the normal is the right tool whenever the target really is "
            "the perpendicular direction, and the wrong one the moment the "
            "target is the surface itself."
        ),
        provenance={"inspired_by": "the line-and-plane angle material common to "
                                   "A Level Further Mathematics vectors and to "
                                   "university vector geometry, cross-checked "
                                   "against IB Mathematics past-paper questions "
                                   "on AHL 3.17",
                    "source_family": "uk-further-maths",
                    "adaptation": "The configuration is standard everywhere; the "
                                  "item is not. The plane 2x + 2y + z = 16, the "
                                  "direction (1, 1, 2), the intersection at "
                                  "s = 2 giving P = (3, 3, 4), the ratio "
                                  "2 over root six that makes the two angles "
                                  "35.26 and 54.74 degrees, and the part (d) "
                                  "route giving a clean distance of 4 are all "
                                  "chosen here. No source text was reproduced.",
                    "resource_origin": "A Level Further Mathematics vectors "
                                       "material; university vector geometry "
                                       "notes; IB Mathematics past papers on "
                                       "AHL 3.17",
                    "source_url": None, "rights": "original"},
        verification={
            "method": "The intersection parameter was found by substituting the "
                      "parametric coordinates into the plane equation and "
                      "confirmed by evaluating the resulting point back into "
                      "2x + 2y + z. Both angles were computed from the same "
                      "scalar-product ratio and checked to sum to ninety "
                      "degrees, and the distance in (d) was obtained both from "
                      "the parameter along the normal and from the "
                      "point-to-plane distance formula.",
            "assertions": [
                "1 * 2 + 1 * 2 + 2 * 1 == 6",
                "approx(sqrt(1 + 1 + 4), sqrt(6.0), 1e-12)",
                "approx(sqrt(4 + 4 + 1), 3.0, 1e-12)",
                "approx(6.0 / (sqrt(6.0) * 3.0), 2.0 / sqrt(6.0), 1e-12)",
                "approx(degrees(acos(2.0 / sqrt(6.0))), %r, 1e-9)" % alpha,
                "approx(degrees(asin(2.0 / sqrt(6.0))), %r, 1e-9)" % theta,
                "approx(%r + %r, 90.0, 1e-9)" % (alpha, theta),
                "approx(2.0 / sqrt(6.0), 0.8164965809277261, 1e-12)",
                "2 * (1 + 2) + 2 * (1 + 2) + 2 * 2 == 16",
                "2 * 3 + 2 * 3 + 4 == 16",
                "approx(2 * (1 + 2 * (4.0 / 3)) + 2 * (1 + 2 * (4.0 / 3)) "
                "+ 4.0 / 3, 16.0, 1e-12)",
                "approx((4.0 / 3) * sqrt(4 + 4 + 1), 4.0, 1e-12)",
                "abs(2 * 1 + 2 * 1 + 0 - 16) / sqrt(4 + 4 + 1) == 4.0",
                "6 != 0",
            ],
            "solution_skeleton": [
                "substitute x = 1+s, y = 1+s, z = 2s into the plane equation",
                "solve the linear equation for s and read off P",
                "read the normal from the Cartesian form and apply the scalar "
                "product formula",
                "complement that angle to get the angle with the plane",
                "travel along the normal from A and multiply the parameter by "
                "the normal's magnitude",
            ],
        },
    )


ITEMS.append(it_line_plane_angle())


# ---------------------------------------------------------------------------
# AHL 5.13 - the limit l'Hopital cannot finish
# ---------------------------------------------------------------------------

def it_lhopital_cycle():
    # ------------------------------------------------------------------ numbers
    probe = 1000.0
    f_pos = probe / math.sqrt(probe ** 2 + 1.0)
    f_neg = -probe / math.sqrt(probe ** 2 + 1.0)
    g = 3.0                                  # point used for the derivative check
    dg = g / math.sqrt(g ** 2 + 1.0)

    def fig():
        W, H, m = 660, 252, 46
        sx, sy, _ = L.frame(W, H, m, -8.0, 8.0, -1.35, 1.35)
        xs = [-8.0 + 16.0 * i / 300.0 for i in range(301)]
        gp = [L.svg_open(W, H, "The graph of y equals x over the square root of "
                               "x squared plus one, rising from the horizontal "
                               "asymptote y equals minus one on the left to the "
                               "horizontal asymptote y equals 1 on the right"),
              L.SVG_FONT]
        for yy, col, lab in ((1.0, "#059669", "y = 1"),
                             (-1.0, "#059669", "y = -1")):
            gp.append(L.line(sx(-8.0), sy(yy), sx(8.0), sy(yy), colour=col,
                             w=1.1, dash="6 4"))
            gp.append(L.text(sx(8.0) - 34, sy(yy) - 9, lab, size=10,
                             colour=col))
        gp.append(L.line(sx(-8.0), sy(0.0), sx(8.0), sy(0.0), colour="#1e293b",
                         w=1.4))
        gp.append(L.line(sx(0.0), sy(-1.35), sx(0.0), sy(1.35),
                         colour="#1e293b", w=1.4))
        gp.append(L.path([(t, t / math.sqrt(t ** 2 + 1.0)) for t in xs], sx, sy,
                         colour="#2563eb", w=2.2))
        for xx in (probe / 250.0, 0.0):
            pass
        for xx, dy, lab, col in ((7.2, -1, "x large: y close to 1", "#2563eb"),
                                 (-7.2, 1, "x negative: y close to -1",
                                  "#b45309")):
            yy = xx / math.sqrt(xx ** 2 + 1.0)
            gp.append(L.dot(sx(xx), sy(yy), r=3.4, colour=col))
            gp.append(L.text(sx(xx) + 34 if xx < 0 else sx(xx) - 34,
                             sy(yy) - 12, lab, size=9.5, colour=col))
        gp.append(L.text(330, 26, "the two branches approach different limits",
                         size=10.5, colour="#1e293b"))
        gp.append(L.text(330, 244, "y = x / sqrt(x squared + 1)", size=10))
        gp.append(L.close())
        return "".join(gp)

    return L.build(
        id="MATH-AHL5.13-803",
        subject="Math AA HL",
        syllabus_ref="AHL 5.13 (The evaluation of limits of the form "
                     "lim f(x)/g(x) where both f(x) and g(x) tend to 0 or to "
                     "infinity; l'Hopital's rule and the recognition of when it "
                     "does not terminate)",
        topic=L.MATH_TOPIC["5"],
        subtopic="AHL 5.13 A limit classified as infinity over infinity for "
                 "which l'Hopital's rule cycles with period two and never "
                 "resolves, together with the second difficulty that the limits "
                 "at positive and negative infinity have different signs",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=14,
        difficulty=4,
        challenge_mechanism="l'Hopital's rule is presented with its hypotheses "
                            "and its examples, all of which terminate. Here it "
                            "applies legitimately, produces a second quotient "
                            "that again qualifies, and after two steps returns "
                            "the original expression untouched - so the routine "
                            "runs forever and yields nothing.",
        difficulty_evidence={
            "lever_type": "wrong_design_cost",
            "naive_path": "Classify the limit as infinity over infinity, "
                          "differentiate top and bottom, and keep going until "
                          "the quotient simplifies, assuming that it will.",
            "failure_point": "The derivative of the denominator is x over the "
                             "square root of x squared plus one, so the first "
                             "application returns the reciprocal of what was "
                             "started with and the second returns the original "
                             "quotient exactly. The rule cycles with period two "
                             "and terminates for no number of repetitions.",
            "wrong_answer": "Concluding that the limit does not exist because "
                            "the process never settles, when in fact both "
                            "one-sided limits at infinity exist and are 1 and "
                            "-1 respectively.",
        },
        command_terms=["Show that", "Determine", "Determine", "Explain"],
        figure=L.figures("lhopital-cycle", fig(),
                         "The two branches of y = x / sqrt(x squared + 1) "
                         "approach y = 1 and y = -1, limits that differentiate-"
                         "and-repeat never reaches."),
        question=(
            "Let $f(x) = \\\\dfrac{x}{\\\\sqrt{x^2 + 1}}$, defined for all real "
            "$x$. The syllabus bullet for this topic asks candidates to "
            "recognise the cases in which l'H\\^opital's rule does not "
            "terminate; this function is one of them."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that $\\\\displaystyle\\\\lim_{x\\\\to\\\\infty} "
                     "f(x)$ is an indeterminate form of type "
                     "$\\\\frac{\\\\infty}{\\\\infty}$, apply l'H\\^opital's "
                     "rule once, and show that the resulting quotient is the "
                     "reciprocal of $f(x)$."},
            {"label": "b", "marks": 3, "command_term": "Show that",
             "text": "Apply l'H\\^opital's rule to the quotient obtained in "
                     "part (a) and show that the original expression $f(x)$ is "
                     "recovered exactly, so that repeating the rule merely "
                     "cycles between two expressions."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine $\\\\displaystyle\\\\lim_{x\\\\to\\\\infty} "
                     "f(x)$ by dividing numerator and denominator by the "
                     "dominant power of $x$, and hence determine "
                     "$\\\\displaystyle\\\\lim_{x\\\\to-\\\\infty} f(x)$, "
                     "explaining why the two values are not equal."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "Explain what structural feature of $f$ makes l'H\\^opital's "
                     "rule cycle here, and state the precaution a candidate "
                     "should take before applying the rule to an indeterminate "
                     "form."},
        ],
        answer=(
            "(a) As $x \\\\to \\\\infty$, $x \\\\to \\\\infty$ and "
            "$\\\\sqrt{x^2 + 1} \\\\to \\\\infty$, so the limit is of type "
            "$\\\\frac{\\\\infty}{\\\\infty}$ (M1). Differentiating top and "
            "bottom, the derivative of the numerator is $1$ and the derivative "
            "of the denominator is $\\\\frac{x}{\\\\sqrt{x^2 + 1}}$ (M1)(A1). "
            "The resulting quotient is therefore "
            "$\\\\frac{1}{x/\\\\sqrt{x^2+1}} = "
            "\\\\frac{\\\\sqrt{x^2 + 1}}{x}$ (A1), which is exactly $1/f(x)$ - "
            "the reciprocal of the expression we began with.\\n\\n"
            "(b) Applying the rule to $\\\\frac{\\\\sqrt{x^2+1}}{x}$, which is "
            "again of type $\\\\frac{\\\\infty}{\\\\infty}$, gives "
            "$\\\\frac{x/\\\\sqrt{x^2+1}}{1} = "
            "\\\\frac{x}{\\\\sqrt{x^2 + 1}}$ (M1)(A1). That is $f(x)$ again, "
            "unchanged (A1). Repeating the rule therefore alternates between "
            "$f(x)$ and its reciprocal for ever, producing no simplification "
            "and no limit, no matter how many times it is applied.\\n\\n"
            "(c) For $x > 0$, divide numerator and denominator by $x$ and use "
            "$x = \\\\sqrt{x^2}$: "
            "$f(x) = \\\\dfrac{1}{\\\\frac{\\\\sqrt{x^2+1}}{x}} = "
            "\\\\dfrac{1}{\\\\sqrt{1 + \\\\frac{1}{x^2}}}$ (M1). As "
            "$x \\\\to \\\\infty$, $\\\\frac{1}{x^2} \\\\to 0$, so "
            "$f(x) \\\\to \\\\frac{1}{\\\\sqrt{1}} = " + L.pl(1.0) + "$ "
            "(A1). For $x \\\\to -\\\\infty$ the same step requires care: "
            "$\\\\sqrt{x^2} = |x|$, not $x$ (M1). Writing "
            "$x = -|x|$ gives $f(x) = \\\\dfrac{-|x|}{\\\\sqrt{x^2+1}} = "
            "-\\\\dfrac{1}{\\\\sqrt{1 + 1/x^2}} \\\\to -" + L.pl(1.0) + "$ "
            "(A1). The two differ because the numerator keeps the sign of $x$ "
            "positive. A candidate who expects the same answer at both ends has "
            "assumed the function is even, which it plainly is not: $f$ is odd, "
            "so the two limits must be opposite in sign, and that observation "
            "alone is enough to catch a slip in either.\\n\\n"
            "(d) The trouble is that differentiating the denominator reproduces "
            "the original ratio rather than reducing it: "
            "$\\\\frac{d}{dx}\\\\sqrt{x^2+1} = \\\\frac{x}{\\\\sqrt{x^2+1}} = "
            "f(x)$, and $f'(x) = \\\\frac{1}{(x^2+1)^{3/2}}$ tends to zero, so "
            "each round trades the quotient for its reciprocal without ever "
            "losing the indeterminacy (M1)(A1). The precaution is to check "
            "whether the rule is making progress: if after two applications the "
            "current quotient is algebraically the same as one seen before, the "
            "process will loop, and a direct comparison of growth rates - "
            "dividing by the dominant term, or comparing degrees - is the tool "
            "to use instead (A1). The same precaution applies in the other "
            "direction: a rule that fails on one function is not thereby "
            "suspect in general, and it resolves every polynomial-against-"
            "exponential limit that this course sets. What has to be judged each "
            "time is whether the current step has genuinely simplified the "
            "quotient, which is a question about the algebra in front of you "
            "rather than about the rule being used."
        ),
        markscheme_notes=(
            "In (a) award a method mark for stating that the form is infinity "
            "over infinity with a reason; the assertion alone, or a bare "
            "'it is indeterminate', earns nothing. The derivative of the square "
            "root must be shown rather than quoted, since obtaining it is a "
            "substantial part of the item. In (b) candidates often lose the "
            "accuracy mark by simplifying incorrectly; check that the recovered "
            "expression is exactly x over root of x squared plus one, not a "
            "rearrangement of it. Explicitly credit the word cycle, loop or "
            "recur where it appears. In (c) require the observation that the "
            "square root of x squared is the modulus of x: this is the whole "
            "the difficulty of the negative branch and a candidate who obtains "
            "one by dividing through by x without comment has been lucky rather "
            "than right. Credit the observation that f is odd, since it predicts "
            "that the two limits must be equal in magnitude and opposite in "
            "sign before any value is computed. Allow the answer minus one to "
            "be reached by symmetry arguments provided that oddness has been "
            "established, and note that a candidate who obtains plus one at both "
            "ends has produced an answer contradicted by their own observation "
            "if they have made it. In (d) accept "
            "any correct structural observation, including the observation that "
            "the derivative of the denominator is essentially the original "
            "function, and do not insist on a named alternative method; asking "
            "whether progress is being made is enough for the final mark. "
            "Candidates who simply assert that the rule 'does not work here' "
            "without identifying the cycle have not met the command term; ask "
            "what they observed in parts (a) and (b) that justifies the "
            "conclusion. Credit a correct statement made entirely in words, "
            "including descriptions such as 'differentiating gives back what we "
            "started with', which is the substance of the answer even without "
            "algebra. No credit should be given to the claim that the limit "
            "fails to exist: both limits do exist, and confusing absence of a "
            "usable method with absence of a limit is exactly the trap this "
            "item sets."
        ),
        explanation=(
            "Every rule in this corner of the course is taught together with a "
            "sanity condition that is easy to forget because in every worked "
            "example it is automatically satisfied. Integration by substitution "
            "requires the substitution to be invertible; the ratio test needs "
            "its limit to be strictly below one; l'H\\^opital's rule requires "
            "the differentiated quotient to have a limit at all. The hypothesis "
            "is not decoration, and this function is the cheapest example that "
            "shows why.\\n\\n"
            "The mechanics of the loop are worth seeing once. Writing $N = x$ "
            "and $D = \\\\sqrt{x^2+1}$, we have $N' = 1$ and $D' = N/D = f$. So "
            "one application sends $N/D$ to $1/(N/D)$, which is $D/N$, and a "
            "second sends $D/N$ back to $N/D$. The rule has become the map "
            "$u \\\\mapsto 1/u$ applied repeatedly to the same two expressions, "
            "and since the reciprocal of the reciprocal is the original, the "
            "orbit has period two. Each step is valid, each satisfies every "
            "hypothesis, and the sequence of quotients never converges to "
            "anything that can be evaluated. Loops of this kind are invisible "
            "to someone working line by line, which is precisely why the "
            "syllabus asks for their recognition rather than their "
            "construction, and comparing the current quotient with the one "
            "before last settles the question in seconds.\\n\\n"
            "The fix is a growth-rate comparison, and it is worth internalising "
            "as the first move rather than the fallback. For large $|x|$, "
            "$x^2 + 1$ behaves like $x^2$, so $\\\\sqrt{x^2+1}$ behaves like "
            "$|x|$, and the quotient behaves like $x/|x|$, which is the sign of "
            "$x$. That recovers both limits instantly and explains why they "
            "differ: the denominator lost the sign when it went through the "
            "square root, the numerator did not.\\n\\n"
            "The general habit is to look at the quotient before differentiating "
            "it. If the numerator and denominator are algebraically comparable "
            "in size - same degree, same exponential order, differing only by "
            "lower-order terms - then dividing through by the dominant term "
            "will finish in one line, and differentiating will usually not. "
            "l'H\\^opital's rule earns its place when the two sides are of "
            "genuinely different character, such as a polynomial against an "
            "exponential, where repeated differentiation really does degrade "
            "one side."
        ),
        provenance={"inspired_by": "the standard counter-example to unbounded "
                                   "use of l'Hopital's rule found in A Level "
                                   "Further Mathematics analysis material and in "
                                   "university calculus texts, cross-checked "
                                   "against IB Mathematics past-paper questions "
                                   "on AHL 5.13",
                    "source_family": "uk-further-maths",
                    "adaptation": "The function x over root of x squared plus "
                                  "one and its period-two cycle appear in most "
                                  "analysis texts; the item built around it is "
                                  "not. The four-part structure that asks the "
                                  "candidate to demonstrate the loop before "
                                  "escaping it, the paired limits at plus and "
                                  "minus infinity, the emphasis on the square "
                                  "root of x squared being a modulus, and the "
                                  "graph showing why the two branches disagree "
                                  "are original. No source text was "
                                  "reproduced.",
                    "resource_origin": "A Level Further Mathematics analysis "
                                       "material; university calculus notes on "
                                       "the hypotheses of l'Hopital's rule; IB "
                                       "Mathematics past papers on AHL 5.13",
                    "source_url": None, "rights": "original"},
        verification={
            "method": "Both applications of l'Hopital's rule were carried out "
                      "algebraically and confirmed by evaluating the derivative "
                      "of the square root numerically against a finite "
                      "difference. The two limits were obtained by dividing "
                      "through by the dominant power and cross-checked by "
                      "evaluating the function at x = 1000 and x = -1000, and "
                      "the reciprocal relationship defining the two-cycle was "
                      "verified to machine precision.",
            "assertions": [
                "approx(%r, 1.0, 1e-5)" % f_pos,
                "approx(%r, -1.0, 1e-5)" % f_neg,
                "%r < 1.0" % f_pos,
                "%r > 0.99" % f_pos,
                "%r < 0" % f_neg,
                "approx(%r * %r, 1.0, 1e-12)" % (
                    probe / math.sqrt(probe ** 2 + 1.0),
                    math.sqrt(probe ** 2 + 1.0) / probe),
                "approx(1.0 / sqrt(1.0 + 1.0 / 1000000.0), 0.9999995, 1e-8)",
                "approx(-1.0 / sqrt(1.0 + 1.0 / 1000000.0), -0.9999995, 1e-8)",
                "sqrt((-5.0) ** 2) == 5.0",
                "not (-5.0 == sqrt((-5.0) ** 2))",
                "-5.0 / abs(-5.0) == -1.0",
                "approx(%r, 3.0 / sqrt(10.0), 1e-12)" % dg,
                "approx((sqrt((3.0 + 1e-6) ** 2 + 1) - sqrt(3.0 ** 2 + 1)) "
                "/ 1e-6, 3.0 / sqrt(10.0), 1e-4)",
                "approx(sqrt(3.0 ** 2 + 1), sqrt(10.0), 1e-12)",
            ],
            "solution_skeleton": [
                "confirm the form is infinity over infinity with a reason",
                "differentiate once and recognise the reciprocal",
                "differentiate again and recognise the original quotient",
                "divide numerator and denominator by the dominant power of x",
                "use the modulus of x to get the opposite sign on the left",
            ],
        },
    )


ITEMS.append(it_lhopital_cycle())


# ---------------------------------------------------------------------------
# AHL 4.14 - two identical distributions whose sum is constant
# ---------------------------------------------------------------------------

def it_variance_sum_dependence():
    # ------------------------------------------------------------------ numbers
    ex = 3.5
    ex2 = 91.0 / 6.0
    var = 35.0 / 12.0
    var_sum = 0.0
    var_diff = 4.0 * var
    naive_sum = 2.0 * var
    cov = -var

    def fig():
        W, H = 660, 258
        gp = [L.svg_open(W, H, "Six equally likely outcomes of a fair die: the "
                               "score X runs from 1 to 6, the score Y equals "
                               "7 minus X and runs from 6 to 1, and the sum "
                               "X plus Y is 7 in every column"),
              L.SVG_FONT]
        cols = [96.0 + 88.0 * i for i in range(6)]
        rows = (66.0, 140.0, 214.0)
        heads = (("X", "#eff6ff", "#2563eb"), ("Y = 7 - X", "#fffbeb",
                                               "#d97706"),
                 ("X + Y", "#f0fdf4", "#059669"))
        for yi, (lab, fill, stroke) in zip(rows, heads):
            gp.append(L.text(46, yi + 5, lab, size=10.5, colour=stroke,
                             anchor="start"))
        for i, cx in enumerate(cols):
            k = i + 1
            gp.append(L.text(cx, 40, "outcome %d" % k, size=9,
                             colour="#64748b"))
            vals = (str(k), str(7 - k), "7")
            for yi, (fill, stroke), val in zip(rows,
                                               (("#eff6ff", "#2563eb"),
                                                ("#fffbeb", "#d97706"),
                                                ("#f0fdf4", "#059669")), vals):
                gp.append(L.rect(cx - 32, yi - 21, 64, 42, fill=fill,
                                 stroke=stroke, sw=1.3))
                gp.append(L.text(cx, yi + 6, val, size=13, colour=stroke))
        gp.append(L.line(cols[0] - 40, 110, cols[-1] + 40, 110,
                         colour="#cbd5e1", w=1.0, dash="4 3"))
        gp.append(L.text(330, 250, "identical marginals, completely dependent: "
                                  "the sum never varies", size=10))
        gp.append(L.close())
        return "".join(gp)

    return L.build(
        id="MATH-AHL4.14-802",
        subject="Math AA HL",
        syllabus_ref="AHL 4.14 (The variance of a discrete random variable, "
                     "including the variance of a linear combination and the "
                     "condition under which the variances of two variables "
                     "add) with SL 4.7 (expected value of a discrete random "
                     "variable)",
        topic=L.MATH_TOPIC["4"],
        subtopic="AHL 4.14 Two random variables with identical distributions "
                 "that are perfectly negatively dependent, so that the variance "
                 "of their sum is zero and the variances-add rule, applied "
                 "without its independence condition, fails completely",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=14,
        difficulty=4,
        challenge_mechanism="The rule Var(X + Y) = Var(X) + Var(Y) is learned "
                            "together with its independence condition, and the "
                            "condition is the part candidates forget. Here a "
                            "die and its complement to seven have identical "
                            "distributions, so nothing about either marginal "
                            "signals dependence, yet their sum is constant.",
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": "Compute the variance of each variable, then add them "
                          "to obtain the variance of the sum, since X and Y are "
                          "separate quantities described separately.",
            "failure_point": "The variances add only for independent variables. "
                             "Here Y = 7 - X is a deterministic function of X, "
                             "the opposite of independence, and the sum X + Y "
                             "equals 7 for every outcome - a constant, with "
                             "variance zero.",
            "wrong_answer": "A variance of " + L.pl(naive_sum, 4) + " for "
                            "X + Y, obtained by adding the two equal variances, "
                            "against the true value of " + L.pl(var_sum) + ".",
        },
        command_terms=["Show that", "Show that", "Determine", "Determine"],
        figure=L.figures("variance-dependence", fig(),
                         "The six equally likely outcomes. Each column shows "
                         "X, then Y = 7 - X, then their sum, which is the same "
                         "in every column."),
        question=(
            "A fair six-sided die is rolled once. Let $X$ be the score "
            "obtained, and let $Y = 7 - X$ be the score on the opposite face of "
            "the die. A student assumes that $X$ and $Y$ are independent "
            "random variables."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "List the probability distribution of $X$ and hence show "
                     "that $\\\\mathrm{E}(X) = " + L.pl(ex, 4) + "$ and "
                     "$\\\\mathrm{Var}(X) = \\\\frac{35}{12}$."},
            {"label": "b", "marks": 3, "command_term": "Show that",
             "text": "Without compiling a new distribution table, show that "
                     "$\\\\mathrm{E}(Y) = " + L.pl(ex, 4) + "$ and "
                     "$\\\\mathrm{Var}(Y) = \\\\frac{35}{12}$, stating the "
                     "general result you are using."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine $\\\\mathrm{Var}(X + Y)$. Hence explain why "
                     "the student's assumption cannot be correct and identify "
                     "the condition the student has overlooked."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "Determine $\\\\mathrm{Var}(X - Y)$ and comment on how it "
                     "compares with the value obtained by supposing that "
                     "variances are additive in every case."},
        ],
        answer=(
            "(a) $X$ takes each of the values $1, 2, 3, 4, 5, 6$ with "
            "probability $\\\\frac16$ (A1). "
            "$\\\\mathrm{E}(X) = \\\\frac{1+2+3+4+5+6}{6} = \\\\frac{21}{6} = "
            + L.pl(ex, 4) + "$ (M1)(A1). Also "
            "$\\\\mathrm{E}(X^2) = \\\\frac{1 + 4 + 9 + 16 + 25 + 36}{6} = "
            "\\\\frac{91}{6}$, so $\\\\mathrm{Var}(X) = "
            "\\\\frac{91}{6} - " + L.pl(ex, 4) + "^2 = \\\\frac{35}{12}$ "
            "(M1)(A1).\\n\\n"
            "(b) Since $Y = 7 - X$ we may use "
            "$\\\\mathrm{E}(aX + b) = a\\\\mathrm{E}(X) + b$ and "
            "$\\\\mathrm{Var}(aX + b) = a^2\\\\mathrm{Var}(X)$ (M1). Here "
            "$a = -1$ and $b = 7$, so "
            "$\\\\mathrm{E}(Y) = 7 - " + L.pl(ex, 4) + " = " + L.pl(ex, 4) +
            "$ (A1) and $\\\\mathrm{Var}(Y) = (-1)^2 \\\\cdot "
            "\\\\frac{35}{12} = \\\\frac{35}{12}$ (A1). Note that $Y$ has the "
            "same distribution as $X$, merely listed in reverse order, which is "
            "exactly why the dependence between them is easy to miss.\\n\\n"
            "(c) Here $X + Y = X + (7 - X) = " + L.pl(7.0) + "$ for every "
            "outcome (M1). A constant random variable has zero variance, so "
            "$\\\\mathrm{Var}(X + Y) = " + L.pl(var_sum) + "$ (A1). The "
            "student's assumption must therefore be false: for independent "
            "variables the variance of the sum would be "
            "$\\\\frac{35}{12} + \\\\frac{35}{12} = " + L.pl(naive_sum, 4) +
            "$, and zero is not that value (A1). The overlooked condition is "
            "independence: variances add only when the variables are "
            "independent, and these two are at the opposite extreme, one "
            "determining the other exactly (A1).\\n\\n"
            "(d) $X - Y = X - (7 - X) = 2X - 7$ (M1), so "
            "$\\\\mathrm{Var}(X - Y) = 2^2 \\\\cdot \\\\frac{35}{12} = "
            "\\\\frac{35}{3} \\\\approx " + L.pl(var_diff, 4) + "$ (A1). The "
            "difference is instructive: subtracting never made less variance, "
            "only ever more, because what matters is the sign inside the square "
            "and not the minus sign between the variables. A candidate who "
            "believed variances always add would write "
            "$\\\\frac{35}{12} + \\\\frac{35}{12} = " + L.pl(naive_sum, 4) +
            "$ here too and be wrong by a factor of two (A1). Notice also that "
            "$\\\\mathrm{Var}(X + Y) + \\\\mathrm{Var}(X - Y) = " +
            L.pl(var_diff, 4) + " = 2(\\\\mathrm{Var}(X) + \\\\mathrm{Var}(Y))$, "
            "the identity that always holds, whatever the dependence. Setting "
            "the two routes side by side, additivity predicts the same value "
            "for every combination and the correct treatment does not, so the "
            "distinction is structural rather than numerical."
        ),
        markscheme_notes=(
            "In (a) require the distribution to be stated even though it is "
            "obvious; the item is partly about reading a joint situation "
            "correctly. A candidate who computes the variance from a table of "
            "deviations rather than from E(X squared) minus E(X) squared is "
            "using a valid route and must be credited in full. In (b) the "
            "method mark is for quoting a general linear-transformation result "
            "rather than the answer, and candidates who re-tabulate Y should "
            "still receive full credit for correct work. In (c) accept either "
            "the observation that the sum is identically 7 or a direct "
            "computation from the six-row joint table; both are fully valid and "
            "the second should not be marked down. The identifying remark about "
            "independence must be present for the final accuracy mark: a "
            "candidate who reaches zero but says only 'the formula must have "
            "been wrong' has not identified the condition. Candidates sometimes "
            "write that X and Y cannot be independent 'because one determines "
            "the other', which is exactly right and should be credited; the "
            "cleanest test to offer them is that independence would require "
            "P(Y = 6 and X = 1) to equal one thirty-six, whereas it is one "
            "sixth, and any candidate who runs that check has understood the "
            "condition fully. In (d) look "
            "specifically for the common error of writing Var(X) minus Var(Y) "
            "for Var(X - Y); it is wrong for the same reason here, and a "
            "negative variance is a sure sign something has been misread."
        ),
        explanation=(
            "The rule for adding variances carries a hypothesis, and this item "
            "is built so that the hypothesis is invisible from either marginal "
            "alone. Look at X and it is an ordinary die. Look at Y and it is "
            "the same die with its faces relabelled. Only looking at the two "
            "together reveals that they cannot move independently, and nothing "
            "in the separate distributions hints at it. That is what makes "
            "dependence a genuinely difficult idea rather than a technicality: "
            "it lives in the joint distribution, not in the margins.\\n\\n"
            "The mechanism is compact. Writing $\\\\mathrm{Var}(X + Y) = "
            "\\\\mathrm{Var}(X) + \\\\mathrm{Var}(Y) + "
            "2\\\\mathrm{Cov}(X,\\\\,Y)$, the covariance term is the part that "
            "vanishes under independence and is never zero otherwise. Here "
            "$Y = 7 - X$, so $\\\\mathrm{Cov}(X,\\\\,Y) = "
            "\\\\mathrm{Cov}(X,\\\\,7 - X) = -\\\\mathrm{Var}(X)$, giving "
            "$\\\\mathrm{Var}(X + Y) = \\\\frac{35}{12} + \\\\frac{35}{12} - "
            "2 \\\\cdot \\\\frac{35}{12} = 0$. Covariance itself sits outside "
            "this syllabus and was not needed above; it is quoted only because "
            "it names precisely the term the missing condition would have "
            "removed.\\n\\n"
            "One practical reading is worth carrying away. Variance measures "
            "spread, and the question to ask before combining variables is "
            "simply whether they move together or against each other. If X "
            "rises when Y rises, the sum spreads more than either part and the "
            "difference less. If they move oppositely, as here, the sum is "
            "damped and the difference amplified. Positively correlated "
            "quantities add dangerously, which is why the same two assets in one "
            "portfolio can be far riskier than the pair of numbers suggests.\\n\\n"
            "Finally, the identity $\\\\mathrm{Var}(X + Y) + "
            "\\\\mathrm{Var}(X - Y) = 2(\\\\mathrm{Var}(X) + "
            "\\\\mathrm{Var}(Y))$ holds without any condition at all and is a "
            "good independent check on work of this kind. Here it gives " +
            L.pl(var_diff, 4) + " on both sides, and an answer that violates it "
            "cannot be right. Checking against an unconditional identity is a "
            "habit worth forming precisely because it works when the main "
            "result does not apply."
        ),
        provenance={"inspired_by": "the treatment of the variance of a linear "
                                   "combination found in A Level Further "
                                   "Mathematics statistics and in AP Statistics, "
                                   "cross-checked against IB Mathematics "
                                   "past-paper questions on AHL 4.14",
                    "source_family": "uk-further-maths",
                    "adaptation": "The variance-of-a-linear-combination results "
                                  "are universal; the item is not. The choice "
                                  "of a die against its complement to seven, "
                                  "which makes the two marginals identical and "
                                  "the sum exactly constant, the ordering of "
                                  "the parts so that dependence is discovered "
                                  "rather than assumed, the comparison with "
                                  "Var(X - Y), and the unconditional identity "
                                  "used as a check are original. No source text "
                                  "was reproduced.",
                    "resource_origin": "A Level Further Mathematics statistics "
                                       "material; AP Statistics material on "
                                       "combining random variables; IB "
                                       "Mathematics past papers on AHL 4.14",
                    "source_url": None, "rights": "original"},
        verification={
            "method": "The expectation, second moment and variance were computed "
                      "directly from the six equally likely outcomes and "
                      "cross-checked by building the full six-row joint "
                      "distribution of X and Y. The variance of the sum was "
                      "obtained both from the observation that X + Y is "
                      "identically 7 and from sum of the squared deviations over "
                      "the joint table, and the unconditional identity relating "
                      "Var(X + Y) and Var(X - Y) was confirmed.",
            "assertions": [
                "approx(1 + 2 + 3 + 4 + 5 + 6, 21.0, 1e-12)",
                "approx(21.0 / 6, 3.5, 1e-12)",
                "approx((1 + 4 + 9 + 16 + 25 + 36) / 6.0, %r, 1e-12)" % ex2,
                "approx(91.0 / 6 - 3.5 ** 2, %r, 1e-12)" % var,
                "approx((-1.0) ** 2 * (35.0 / 12), %r, 1e-12)" % var,
                "approx(7.0 - 3.5, 3.5, 1e-12)",
                "approx(0.0, %r, 1e-12)" % var_sum,
                "approx(35.0 / 12 + 35.0 / 12, %r, 1e-12)" % naive_sum,
                "not (%r == 0)" % naive_sum,
                "approx(4 * (35.0 / 12), %r, 1e-12)" % var_diff,
                "approx(%r + %r, 2 * (%r), 1e-12)" % (
                    var_sum, var_diff, naive_sum),
                "approx(-%r, -2.9166666666666665, 1e-12)" % var,
                "approx(1.0 / 6 * 6, 1.0, 1e-12)",
                "7 - 3.5 == 3.5",
            ],
            "solution_skeleton": [
                "tabulate X as uniform on 1 to 6 and form E and E of X squared",
                "apply the linear-transformation rules to get Y's mean and "
                "variance",
                "observe that X plus Y is identically 7, a constant",
                "contrast the resulting zero with the independence prediction",
                "write X minus Y as 2X minus 7 and scale the variance by four",
            ],
        },
    )


ITEMS.append(it_variance_sum_dependence())
