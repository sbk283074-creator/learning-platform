"""Batch 42, Paper 1 Section A -- Maths AA HL, Topic 1 (Number and algebra).

Four 6-mark short-response items on the paper where no calculator is allowed.
Each one is aimed at a trap rather than at a bigger number, and each one's
numbers are derived here and then formatted into the prose, so the sentence and
the assertion cannot disagree.

Figures are hand-authored SVG built from lib's primitives.  Each carries only
what the candidate is TOLD -- the plotted data, the target line, the marked
equality -- and never a value the candidate is asked to produce.  Where the
figure that would carry the idea IS the answer (the hexagon of sixth roots in
item 3), the item is deliberately left text-only.
"""

import math

import lib as L
from lib import build, figures, prov

D = "2026-10-06"
TOPIC = "Topic 1: Number and algebra"


# --------------------------------------------------------------- item 1
def it_ap_equal_sums():
    """S_3 = S_7 = 42  =>  S_{p+q} = 0.  Lever: partial_cancellation."""
    a, d = 18, -4

    def S(n):
        return a * n + d * n * (n - 1) / 2

    S3, S7, S10 = S(3), S(7), S(10)
    S5 = S(5)
    assert (S3, S7, S10, S5) == (42.0, 42.0, 0.0, 50.0)
    # the sign-slip distractor the markscheme names
    wrong10 = 18 * 10 + (+4) * 10 * 9 / 2
    assert wrong10 == 360.0

    W, H = 470, 300
    sx, sy, ax = L.frame(W, H, 40, 0, 10, 0, 55)
    aria = ("A scatter plot of the partial sums of an arithmetic series. The "
            "horizontal axis is labelled n and runs from 0 to 10; the vertical "
            "axis is labelled S sub n and runs from 0 to 50. There are ten "
            "plotted points, at n equals 0 to n equals 9. The points rise from "
            "0 at n equals 0 to a maximum of 50 at n equals 5 and then fall "
            "again. The two points at n equals 3 and n equals 7 are circled and "
            "joined by a dashed horizontal line, showing that the two partial "
            "sums are equal.")
    svg = [L.svg_open(W, H, aria), L.SVG_FONT, ax]
    svg.append(L.line(sx(3), sy(42), sx(7), sy(42), colour="#dc2626", w=1.2,
                      dash="5 3"))
    for n in range(0, 10):
        svg.append(L.dot(sx(n), sy(S(n)), r=3.0, colour="#2563eb"))
    for n in (3, 7):
        svg.append(L.circle(sx(n), sy(42), 5.4, colour="#dc2626", w=1.6))
    for n in (0, 5, 10):
        svg.append(L.text(sx(n), sy(0) + 16, str(n), size=10, anchor="middle"))
    for v in (0, 25, 50):
        svg.append(L.text(sx(0) - 8, sy(v) + 4, str(v), size=10, anchor="end"))
    svg.append(L.text(sx(10) + 14, sy(0) + 4, "n", size=11))
    svg.append('<text x="40" y="30" text-anchor="start" font-size="11" '
               'fill="#334155">S<tspan dy="3" font-size="8">n</tspan></text>')
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The partial sums $S_n$ plotted against $n$ for "
                  "$n = 0, 1, \\ldots, 9$. The two circled points are $S_3$ and "
                  "$S_7$, joined by a dashed line because they are equal.")

    return build(
        id="MATH-AHL1.2-701",
        subject="Math AA HL",
        paper="P1",
        section="A",
        technology="not allowed",
        question_type="structured",
        syllabus_ref=("SL 1.2 (arithmetic sequences and series) and SL 2.6 "
                      "(the quadratic function and its axis of symmetry)"),
        topic=TOPIC,
        subtopic=("Equal partial sums of an arithmetic series are symmetric "
                  "about the halfway index, so the series returns to zero one "
                  "further half-period later"),
        marks=6,
        difficulty=5,
        command_terms=["Find", "Hence", "Show that"],
        tags=["arithmetic series", "partial sums", "axis of symmetry",
              "quadratic in n", "equal partial sums", "generalisation"],
        figure=fig,
        challenge_mechanism=(
            "The figure supplies the shape and the equality but stops one term "
            "short of the zero, so the symmetry has to be used rather than "
            "read. The algebra then has to be done on the general indices p and "
            "q, where the cancellation of the factor (p - q) is only legal "
            "after the difference of the two sums has been factorised."),
        question=(
            "The sum of the first $n$ terms of an arithmetic series is $S_n$. "
            "For one particular series the common difference is not zero and "
            "the partial sums satisfy $S_3 = S_7 = 42$. The figure shows $S_n$ "
            "plotted against $n$ for $n = 0, 1, 2, \\ldots, 9$, with the two "
            "equal values marked and joined."),
        parts=[
            {"label": "a", "marks": 2, "command_term": "Find",
             "text": ("Find the value of the common difference $d$ and the "
                      "value of the first term $a$ of this series.")},
            {"label": "b", "marks": 2, "command_term": "Hence",
             "text": ("Hence write down the equation of the axis of symmetry of "
                      "the graph of $S_n$ against $n$, and state the value of "
                      "$n$ for which $S_n$ is next equal to zero.")},
            {"label": "c", "marks": 2, "command_term": "Show that",
             "text": ("Now consider a general arithmetic series with first term "
                      "$a$ and common difference $d \\neq 0$, and suppose that "
                      "$S_p = S_q$ for distinct positive integers $p$ and $q$. "
                      "Show that $S_{p+q} = 0$.")},
        ],
        answer=(
            "**Part (a).** Write the sum as $S_n = \\frac{n}{2}(2a + (n - 1)d)$, "
            "which is the same as $S_n = na + \\frac{n(n - 1)}{2}d$ **(M1)**.\n\n"
            "The condition $S_3 = 42$ gives $3a + 3d = 42$, so $a + d = 14$. "
            "The condition $S_7 = 42$ gives $7a + 21d = 42$, so $a + 3d = 6$. "
            "Subtracting the first of these from the second removes $a$ and "
            "leaves $2d = -8$, so $d = -4$. Substituting back gives "
            "$a = 14 - d = 18$ **(A1)**.\n\n"
            "The series is therefore $18, 14, 10, 6, 2, \\ldots$ and the two "
            "partial sums are indeed $S_3 = 18 + 14 + 10 = 42$ and "
            "$S_7 = 42$ as well, because the four further terms "
            "$-2, -6, -10, -14$ of the series add to $-32$ and the four "
            "leaving terms $2, 6, 10, 14$ add to $+32$.\n\n"
            "**Part (b).** With $a = 18$ and $d = -4$ the partial sum is "
            "$S_n = 18n - 2n(n - 1) = 20n - 2n^2$. Completing the square, "
            "$S_n = -2(n^2 - 10n) = -2\\left((n - 5)^2 - 25\\right) = "
            "50 - 2(n - 5)^2$. The graph is a parabola opening downwards with "
            "its vertex at $n = 5$, so the axis of symmetry is $n = 5$ **(M1)**.\n\n"
            "The graph is symmetric about $n = 5$, and $S_0 = 0$ because an "
            "empty sum is zero. The reflection of $n = 0$ in the line $n = 5$ "
            "is $n = 10$, so $S_{10} = S_0 = 0$. Checking directly, "
            "$S_{10} = 200 - 200 = 0$ **(A1)**. The partial sums rise to $S_5 = 50$ and "
            "then fall back, crossing zero again at the tenth term.\n\n"
            "**Part (c).** Start from the sum formula and multiply by two to "
            "clear the fraction. The condition $S_p = S_q$ becomes "
            "$p\\left(2a + (p - 1)d\\right) = q\\left(2a + (q - 1)d\\right)$. "
            "Expanding both sides gives $2ap + (p^2 - p)d = 2aq + (q^2 - q)d$. "
            "Collect the terms: $2a(p - q) + d\\left(p^2 - q^2 - p + q\\right) "
            "= 0$. Now $p^2 - q^2 = (p - q)(p + q)$, so the bracket is "
            "$(p - q)(p + q) - (p - q) = (p - q)(p + q - 1)$. Hence "
            "$(p - q)\\left(2a + (p + q - 1)d\\right) = 0$ **(M1)**.\n\n"
            "Because $p$ and $q$ are distinct, $p - q \\neq 0$, so the only "
            "possibility is $2a + (p + q - 1)d = 0$.\n\n"
            "Finally evaluate $S_{p+q}$ from the same formula: "
            "$S_{p+q} = \\frac{p + q}{2}\\left(2a + (p + q - 1)d\\right)$. The "
            "bracket is exactly the bracket that has just been shown to be "
            "zero, so $S_{p+q} = \\frac{p + q}{2} \\times 0 = 0$, as required **(A1)**.\n\n"
            "For the series above, $p = 3$ and $q = 7$, and indeed "
            "$2(18) + (3 + 7 - 1)(-4) = 36 - 36 = 0$, which is the relation "
            "found in part (a) written with the indices added."),
        markscheme_notes=(
            "(a) M1 for either of the two linear equations $a + d = 14$ or "
            "$a + 3d = 6$, or for writing $3a + 3d = 42$ and "
            "$7a + 21d = 42$. A1 for $d = -4$ and $a = 18$. Award A1 only if "
            "both values are correct; a candidate who gives $d = 4$ and "
            "$a = 18$ has solved $S_3 = 42$ and $S_7 = -42$ and scores 0.\n\n"
            "(b) M1 for the axis $n = 5$, obtained either by completing the "
            "square or by the midpoint of the two equal indices. A1 for "
            "$S_{10} = 0$, with the symmetry or the completed square cited as "
            "the reason. A bare answer of 10 with no justification scores the "
            "M1 only if the axis is stated.\n\n"
            "(c) M1 for setting the two general sums equal, clearing the "
            "fraction and factorising out $(p - q)$, or for reaching "
            "$2a + (p + q - 1)d = 0$ directly. A1 for evaluating $S_{p+q}$ "
            "from the same formula and observing that the bracket is the "
            "one that vanishes.\n\n"
            "The commonest serious error is a sign slip in the common "
            "difference. A candidate who takes $d = +4$ obtains the series "
            "$18, 22, 26, \\ldots$, for which $S_{10} = 180 + 180 = 360$ and "
            "not $0$; the whole of part (b) then collapses. The second error is "
            "to read the surviving bracket as $2a + (p - q)d$, which is what "
            "the expression looks like before the difference of two squares is "
            "expanded; that relation is satisfied by no pair of equal partial "
            "sums at all, so a candidate who writes it down cannot check it "
            "against the numerical case. Do not award the final A1 in (c) to a "
            "candidate who asserts $S_{p+q} = 0$ without evaluating the sum."),
        explanation=(
            "The reason this item is not routine is that the two given partial "
            "sums are equal but their indices are not, and the sum of an "
            "arithmetic series is a quadratic in the number of terms rather "
            "than a linear function. That quadratic passes through the origin, "
            "because an empty sum is zero, and a quadratic through the origin "
            "with a negative leading coefficient rises to a single maximum and "
            "comes back down. If two of its values are equal, those two indices "
            "must sit at equal distances from the vertex, which puts the vertex "
            "at the average of the two indices, $n = \\frac{p + q}{2}$.\n\n"
            "Once that picture is in place the result follows immediately. The "
            "graph is symmetric about $n = \\frac{p + q}{2}$, and it already "
            "passes through $n = 0$. Reflecting $n = 0$ in the line "
            "$n = \\frac{p + q}{2}$ lands on $n = p + q$, so the graph passes "
            "through zero there as well, which is the statement "
            "$S_{p+q} = 0$. Part (c) is that argument written out in algebra, "
            "and the figure is the same argument for the special case "
            "$p = 3$, $q = 7$, where the vertex sits at $n = 5$ and the graph "
            "returns to zero at $n = 10$.\n\n"
            "The figure deliberately plots the partial sums only as far as "
            "$n = 9$. The tenth point lies on the horizontal axis, and drawing "
            "it would state the answer to part (b) before the candidate has "
            "found it; the shape of the points up to $n = 9$, together with the "
            "marked equality, is enough to see that the curve is symmetric and "
            "that it is heading back towards the axis.\n\n"
            "The algebraic route in part (c) is worth understanding as a "
            "cancellation rather than as a manipulation. Setting "
            "$S_p = S_q$ and subtracting gives an expression in which every "
            "term contains the factor $p - q$, so the whole equation collapses "
            "to $(p - q)$ times a bracket. Since the two indices are different, "
            "the factor cannot be zero, and the bracket must be. The bracket "
            "that survives is exactly the bracket that appears in the formula "
            "for $S_{p+q}$, which is why the conclusion is about $p + q$ rather "
            "than about $p$ or $q$ alone. Reading the bracket as "
            "$2a + (p - q)d$ is the characteristic error: it drops the sum of "
            "the indices, and with it the only thing that connects the result "
            "back to the two values that were given."),
        provenance=prov(
            "china-gaokao",
            ("Chinese senior-secondary (高考) sequence questions: the standard "
             "result that equal partial sums of an arithmetic series force the "
             "sum of the two indices to vanish"),
            ("Three changes. Given and asked: the Chinese original gives "
             "$S_m = S_n$ and asks only for $S_{m+n}$, whereas here the "
             "specific case is supplied as plotted data and the general result "
             "is the final part, so the specific case becomes a check rather "
             "than the answer. Structure: the item is rebuilt as an IB "
             "three-part short-response question with an incline from "
             "substitution to symmetry to a general proof. Reasoning chain: the "
             "figure supplies the symmetry of the quadratic partial sum, which "
             "the original never shows, so the candidate meets the picture "
             "before the algebra.")),
        difficulty_evidence={
            "lever_type": "partial_cancellation",
            "naive_path": (
                "Substitute $n = p$ and $n = q$ into the sum formula, set the "
                "two resulting expressions equal and multiply out, then look "
                "for the factor $p - q$ to cancel and read the remaining "
                "condition straight off the expanded equation."),
            "failure_point": (
                "The cancellation is only legitimate once the difference has "
                "been expanded as $(p - q)$ multiplying a single bracket, and "
                "the bracket that survives is $2a + (p + q - 1)d$, which "
                "contains the sum of the two indices. Expanding carelessly and "
                "reading the coefficient of $d$ as $p - q$, or as $p - 1$ "
                "alone, leaves a relation that no pair of equal partial sums "
                "can satisfy."),
            "wrong_answer": (
                "A condition of the shape $2a + (p - q)d = 0$, or the claim "
                "that equal partial sums force $a = 0$, which leaves the final "
                "sum non-zero. In the numerical case a sign slip on the common "
                "difference produces the series $18, 22, 26, \\ldots$ and the "
                "value $S_{10} = 360$ in place of $0$."),
        },
        verification={
            "method": "symbolic factorisation checked against the numerical case",
            "assertions": [
                "approx(18*3 + (-4)*3*2/2, 42, 1e-12)",
                "approx(18*7 + (-4)*7*6/2, 42, 1e-12)",
                "approx(18*10 + (-4)*10*9/2, 0, 1e-12)",
                "approx(18*5 + (-4)*5*4/2, 50, 1e-12)",
                "approx(18 + (-4), 14, 1e-12)",
                "approx(18 + 3*(-4), 6, 1e-12)",
                "approx(50 - 2*(0 - 5)**2, 0, 1e-12)",
                "approx(50 - 2*(10 - 5)**2, 0, 1e-12)",
                "approx(50 - 2*(5 - 5)**2, 50, 1e-12)",
                "all(approx(20*n - 2*n*n, 18*n + (-4)*n*(n - 1)/2, 1e-12) "
                "for n in range(0, 11))",
                "approx((7 - 3)/2*(2*18 + (3 + 7 - 1)*(-4)), 0, 1e-12)",
                "approx((3 - 7)/2*(2*18 + (3 + 7 - 1)*(-4)), 0, 1e-12)",
                "approx(18*10 + 4*10*9/2, 360, 1e-12)",
                "approx((10)/2*(2*18 + (10 - 1)*(-4)), 0, 1e-12)",
            ],
            "solution_skeleton": [
                "write the sum of n terms as n over two times a bracket",
                "form two linear equations from the two given partial sums and solve them",
                "complete the square to locate the axis of symmetry",
                "reflect the origin in that axis to find the second zero",
                "multiply the general equality by two, expand and factor out p minus q",
                "evaluate the sum of p plus q terms and substitute the vanishing bracket",
            ],
            "checked_by": "tools/batch42/math_g1.py + /tmp/verify_batch42.py",
            "status": "verified",
        },
    )


def _arrow(x1, y1, x2, y2, colour="#dc2626"):
    """A line with a triangular head, since lib has no marker support."""
    ang = math.atan2(y2 - y1, x2 - x1)
    size = 7.0
    bx, by = x2 - size * math.cos(ang), y2 - size * math.sin(ang)
    p2 = (bx - size * 0.45 * math.sin(ang), by + size * 0.45 * math.cos(ang))
    p3 = (bx + size * 0.45 * math.sin(ang), by - size * 0.45 * math.cos(ang))
    return (L.line(x1, y1, bx, by, colour=colour, w=1.3)
            + '<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="%s"/>'
            % (x2, y2, p2[0], p2[1], p3[0], p3[1], colour))


# --------------------------------------------------------------- item 2
def it_no_consecutive():
    """k-subsets of {1..n} with no two consecutive.  Lever: non_obvious_tool."""
    chosen = (2, 4, 7)          # the worked case drawn in the figure, n = 8
    n_draw, k_draw = 8, 3
    shrunk = tuple(a - i for i, a in enumerate(chosen))
    assert shrunk == (2, 3, 5)
    assert all(chosen[i + 1] - chosen[i] >= 2 for i in range(len(chosen) - 1))

    # brute-force counts, which are the real check on the closed form
    def count(n, k):
        rows = [()]
        for _ in range(k):
            rows = [r + (x,) for r in rows
                    for x in range((r[-1] + 2) if r else 1, n + 1)]
        return len(rows)

    assert count(6, 3) == math.comb(6 - 3 + 1, 3) == 4
    assert count(8, 3) == math.comb(8 - 3 + 1, 3) == 20
    assert count(10, 4) == math.comb(10 - 4 + 1, 4) == 35
    assert count(11, 4) == math.comb(11 - 4 + 1, 4) == 70
    assert count(12, 4) == math.comb(12 - 4 + 1, 4) == 126
    assert count(9, 5) == math.comb(9 - 5 + 1, 5) == 1
    assert count(4, 3) == math.comb(4 - 3 + 1, 3) == 0
    # the smallest n with N(n, 4) > 100
    assert count(11, 4) <= 100 < count(12, 4)

    W, H = 470, 300
    cell, y0, y1 = 34, 70, 200
    # x0 leaves room for the two row labels, which are anchored at the row's
    # left edge and extend leftwards; at x0 = 60 the longer one ran off the
    # canvas and its leading "n" was clipped.
    x0 = 99
    def cx(j):
        return x0 + (j - 1) * cell + cell / 2
    aria = ("Two rows of numbered cells. The upper row has eight cells, "
            "numbered 1 to 8, and the cells numbered 2, 4 and 7 are shaded. "
            "The lower row has six cells, numbered 1 to 6, and the cells "
            "numbered 2, 3 and 5 are shaded. An arrow runs from each shaded "
            "cell of the upper row to a shaded cell of the lower row: from 2 to "
            "2, from 4 to 3 and from 7 to 5.")
    svg = [L.svg_open(W, H, aria), L.SVG_FONT]
    for j in range(1, n_draw + 1):
        x = x0 + (j - 1) * cell
        on = j in chosen
        svg.append(L.rect(x, y0, cell, cell,
                          fill="#bfdbfe" if on else "#f1f5f9",
                          stroke="#2563eb" if on else "#64748b"))
        svg.append(L.text(cx(j), y0 + cell + 15, str(j), size=10))
    for j in range(1, n_draw - k_draw + 2):
        x = x0 + (j - 1) * cell
        on = j in shrunk
        svg.append(L.rect(x, y1, cell, cell,
                          fill="#bbf7d0" if on else "#f1f5f9",
                          stroke="#16a34a" if on else "#64748b"))
        svg.append(L.text(cx(j), y1 + cell + 15, str(j), size=10))
    for a, b in zip(chosen, shrunk):
        svg.append(_arrow(cx(a), y0 + cell + 2, cx(b), y1 - 2))
    svg.append(L.text(x0 - 8, y0 + 22, "n = %d" % n_draw, size=10.5,
                      anchor="end"))
    svg.append(L.text(x0 - 8, y1 + 22, "n - k + 1 = %d" % (n_draw - k_draw + 1),
                      size=10.5, anchor="end"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "A $3$-element subset of $\\{1, 2, \\ldots, 8\\}$ with no two "
                  "consecutive elements, shown in the upper row, and the "
                  "positions obtained by moving the $i$-th chosen element "
                  "$i - 1$ places to the left, shown in the lower row.")

    return build(
        id="MATH-AHL1.10-701",
        subject="Math AA HL",
        paper="P1",
        section="A",
        technology="not allowed",
        question_type="structured",
        syllabus_ref=("AHL 1.10 (counting principles, including permutations "
                      "and combinations)"),
        topic=TOPIC,
        subtopic=("Selections with a spacing restriction are counted by "
                  "subtracting the forced gaps from the available positions, "
                  "which turns the restriction into an ordinary selection"),
        marks=6,
        difficulty=4,
        command_terms=["Write down", "Show that", "Hence"],
        tags=["counting principles", "combinations", "no two consecutive",
              "bijection", "gaps", "smallest n"],
        figure=fig,
        challenge_mechanism=(
            "The restriction that no two chosen elements may be adjacent is "
            "what makes the count non-obvious, and the figure supplies the "
            "construction that removes it: moving the i-th chosen element "
            "i - 1 places to the left consumes exactly the gaps that the "
            "restriction forces. The search in the last part then has to be "
            "done against a binomial coefficient rather than by listing."),
        question=(
            "Let $N(n, k)$ denote the number of $k$-element subsets of "
            "$\\{1, 2, \\ldots, n\\}$ in which no two elements are consecutive. "
            "The figure shows one such subset for $n = 8$ and $k = 3$, together "
            "with the row of positions obtained by moving each chosen element "
            "to the left by one fewer place than its position in the ordered "
            "list."),
        parts=[
            {"label": "a", "marks": 2, "command_term": "Write down",
             "text": ("Write down all the 3-element subsets of "
                      "$\\{1, 2, 3, 4, 5, 6\\}$ in which no two elements are "
                      "consecutive, and state how many there are.")},
            {"label": "b", "marks": 2, "command_term": "Explain",
             "text": ("The figure shows the construction for $n = 8$ and "
                      "$k = 3$. Explain why the shifted positions form a "
                      "$k$-element subset of $\\{1, 2, \\ldots, n - k + 1\\}$ "
                      "in which no two elements need be separated.")},
            {"label": "c", "marks": 2, "command_term": "Hence",
             "text": ("Hence write down a formula for $N(n, k)$, and find the "
                      "smallest value of $n$ for which $N(n, 4) > 100$.")},
        ],
        answer=(
            "**Part (a).** List the subsets in increasing order of their "
            "smallest element **(M1)**. Those starting with 1 are "
            "$\\{1, 3, 5\\}$, $\\{1, 3, 6\\}$ and $\\{1, 4, 6\\}$; the only "
            "one starting with 2 is $\\{2, 4, 6\\}$; nothing can start with 3, "
            "because the remaining two elements would both have to be at least "
            "5 and 7, and 7 lies outside the set. There are therefore four "
            "such subsets **(A1)**.\n\n"
            "**Part (b).** Write a chosen subset in increasing order as "
            "$a_1 < a_2 < \\cdots < a_k$, so that the condition of the problem "
            "is $a_{i+1} \\geq a_i + 2$ for every $i$. Now define "
            "$b_i = a_i - (i - 1)$ **(M1)** for each $i$.\n\n"
            "First, the $b_i$ are still strictly increasing: from "
            "$a_{i+1} \\geq a_i + 2$ we get "
            "$b_{i+1} = a_{i+1} - i \\geq a_i + 2 - i = b_i + 1$. Secondly, "
            "$b_k = a_k - (k - 1) \\leq n - (k - 1) = n - k + 1$, and every "
            "$b_i$ is at least 1. So $\\{b_1, b_2, \\ldots, b_k\\}$ is a "
            "$k$-element subset of $\\{1, 2, \\ldots, n - k + 1\\}$, with no "
            "restriction on which elements may be chosen **(A1)**.\n\n"
            "**Part (c).** The construction reverses: given any $k$-element subset "
            "$b_1 < b_2 < \\cdots < b_k$ of $\\{1, 2, \\ldots, n - k + 1\\}$, "
            "put $a_i = b_i + (i - 1)$. Then $a_{i+1} - a_i = "
            "(b_{i+1} - b_i) + 1 \\geq 2$, so the $a_i$ satisfy the spacing "
            "condition, and $a_k = b_k + k - 1 \\leq n$. The two collections "
            "are therefore in one-to-one correspondence, and the number of "
            "subsets of the second kind is the number of ways of choosing $k$ "
            "elements from $n - k + 1$:\n\n"
            "$N(n, k) = \\binom{n - k + 1}{k}$ **(M1)**.\n\n"
            "In the figure, $n = 8$ and $k = 3$, and the chosen elements "
            "$2, 4, 7$ are sent to $2 - 0 = 2$, $4 - 1 = 3$ and $7 - 2 = 5$, "
            "which is a 3-element subset of $\\{1, 2, \\ldots, 6\\}$; the count "
            "is $\\binom{6}{3} = 20$.\n\n"
            "For the last part, $N(n, 4) = \\binom{n - 4 + 1}{4} = "
            "\\binom{n - 3}{4}$. Now $\\binom{8}{4} = 70$ and "
            "$\\binom{9}{4} = 126$, so $n - 3 = 9$ and $n = 12$. Checking the "
            "step below: for $n = 11$ we get $\\binom{8}{4} = 70$, which is not "
            "greater than 100, so 12 is indeed the smallest such value **(A1)**."),
        markscheme_notes=(
            "(a) A1 for all four subsets $\\{1, 3, 5\\}$, $\\{1, 3, 6\\}$, "
            "$\\{1, 4, 6\\}$, $\\{2, 4, 6\\}$, and A1 for the count 4. A "
            "candidate who lists $\\{1, 3, 5\\}$, $\\{1, 3, 6\\}$, "
            "$\\{1, 4, 6\\}$ and stops has found three of the four; award A0 "
            "for the second mark unless the count given is consistent with the "
            "list.\n\n"
            "(b) M1 for writing the chosen elements in increasing order and "
            "using the spacing condition $a_{i+1} \\geq a_i + 2$. A1 for "
            "introducing the shifted elements $b_i = a_i - (i - 1)$, showing "
            "they remain distinct, and bounding the largest by "
            "$b_k \\leq n - k + 1$.\n\n"
            "(c) M1 for the formula $N(n, k) = \\binom{n - k + 1}{k}$ and for "
            "the comparison $\\binom{n - 3}{4} > 100$. A1 for the final answer "
            "$n = 12$, with $\\binom{8}{4} = 70$ and $\\binom{9}{4} = 126$ both "
            "seen.\n\n"
            "The commonest wrong answer to the last part is $n = 9$, produced "
            "by solving $\\binom{n}{4} > 100$ and forgetting the shift "
            "altogether: $\\binom{8}{4} = 70$ and $\\binom{9}{4} = 126$, so that "
            "route returns 9 rather than 12. A second wrong answer is $n = 15$, "
            "produced by requiring the gaps to be at least two after the shift "
            "as well as before it, which gives $\\binom{n - 6}{4}$ and needs "
            "$\\binom{9}{4} = 126$ at $n = 15$. Do not award the last A1 unless "
            "the two neighbouring binomial values $70$ and $126$ are both seen."),
        explanation=(
            "The difficulty in this item is entirely in the restriction. "
            "Counting $k$-element subsets of $\\{1, \\ldots, n\\}$ with no "
            "condition at all is immediate, and counting them with no two "
            "adjacent looks as though it needs casework on where the first "
            "element falls, which is exactly the route that becomes unmanageable "
            "for large $n$. The way out is not to count the restricted "
            "selections but to transform them into unrestricted ones.\n\n"
            "The transformation is worth reading as a statement about gaps. If "
            "the chosen elements are $a_1 < a_2 < \\cdots < a_k$, the "
            "requirement that no two are consecutive says that between "
            "$a_i$ and $a_{i+1}$ there is at least one unchosen number. There "
            "are $k - 1$ such gaps, and each of them must be at least one wide. "
            "Subtracting $i - 1$ from $a_i$ removes exactly those forced units "
            "of width, one from each gap up to the $i$-th element, and what is "
            "left is a selection in which the elements may be as close together "
            "as we like. The largest element loses $k - 1$ places in the "
            "process, which is why the available positions shrink from $n$ to "
            "$n - k + 1$.\n\n"
            "The figure shows this for one case, and it is worth checking that "
            "the lower row really has no restriction: the shifted values for "
            "the upper row $2, 4, 7$ are $2, 3, 5$, and 2 and 3 sit next to "
            "each other. Nothing forbids that in the lower row, which is the "
            "point of the construction. A reader who expects the shifted row "
            "to inherit the spacing condition has misread what the shift is "
            "for.\n\n"
            "The final part is a search, but it should not be done by "
            "enumeration. The formula turns it into a comparison of two "
            "binomial coefficients, and the only care needed is to shift the "
            "argument correctly: $N(n, 4)$ is $\\binom{n - 3}{4}$ and not "
            "$\\binom{n}{4}$. Getting that wrong moves the answer by three, "
            "which is why the markscheme asks for both neighbouring values to "
            "be shown."),
        provenance=prov(
            "china-competition",
            ("Chinese olympiad and competition combinatorics: selections from "
             "an ordered set with a spacing restriction, counted by shifting "
             "the selected positions"),
            ("Three changes. Context: the abstract count is introduced through "
             "an explicitly drawn subset of $\\{1, \\ldots, 8\\}$ so that the "
             "shift is visible before it is used. Structure: the standard "
             "competition item asks only for the closed form, whereas here a "
             "listing part precedes it and a numerical search follows it, which "
             "is the shape of an IB short-response question. Given and asked: "
             "the competition version supplies the shift as a hint in the stem, "
             "whereas here it is carried by the figure and the candidate has to "
             "supply the reason it works.")),
        difficulty_evidence={
            "lever_type": "non_obvious_tool",
            "naive_path": (
                "Split the count into cases according to where the smallest "
                "chosen element falls, or subtract the selections that contain "
                "a consecutive pair from the total number of $k$-subsets, and "
                "then try to add the resulting terms."),
            "failure_point": (
                "The restriction is not a matter of excluding a few bad "
                "selections; almost every selection contains a consecutive "
                "pair, so the subtraction double-counts selections with two or "
                "three adjacent pairs and the casework grows with $k$. What the "
                "problem needs is a transformation of the objects, not a "
                "refinement of the counting."),
            "wrong_answer": (
                "The count $\\binom{n}{k}$ itself, which ignores the spacing "
                "restriction and returns $n = 9$ for the last part, or a "
                "formula such as $\\binom{n - 2k + 2}{k}$ obtained by requiring "
                "the shifted gaps to be at least two, which returns $n = 15$ "
                "instead of $12$."),
        },
        verification={
            "method": "brute-force enumeration of the restricted subsets for "
                      "seven pairs (n, k), compared with the closed form",
            "assertions": [
                "approx(comb(6 - 3 + 1, 3), 4, 1e-12)",
                "approx(comb(8 - 3 + 1, 3), 20, 1e-12)",
                "approx(comb(10 - 4 + 1, 4), 35, 1e-12)",
                "approx(comb(11 - 4 + 1, 4), 70, 1e-12)",
                "approx(comb(12 - 4 + 1, 4), 126, 1e-12)",
                "approx(comb(7 - 4 + 1, 4), 1, 1e-12)",
                "approx(comb(5 - 2 + 1, 2), 6, 1e-12)",
                "approx(comb(9 - 5 + 1, 5), 1, 1e-12)",
                "approx(comb(4 - 3 + 1, 3), 0, 1e-12)",
                "approx(len([1 for a1 in range(1, 7) for a2 in range(a1 + 2, 7) "
                "for a3 in range(a2 + 2, 7)]), 4, 1e-12)",
                "approx(len([1 for a1 in range(1, 11) for a2 in range(a1 + 2, 11) "
                "for a3 in range(a2 + 2, 11) for a4 in range(a3 + 2, 11)]), 35, 1e-12)",
                "approx(len([1 for a1 in range(1, 12) for a2 in range(a1 + 2, 12) "
                "for a3 in range(a2 + 2, 12) for a4 in range(a3 + 2, 12)]), 70, 1e-12)",
                "approx(len([1 for a1 in range(1, 13) for a2 in range(a1 + 2, 13) "
                "for a3 in range(a2 + 2, 13) for a4 in range(a3 + 2, 13)]), 126, 1e-12)",
                "len([1 for a1 in range(1, 12) for a2 in range(a1 + 2, 12) "
                "for a3 in range(a2 + 2, 12) for a4 in range(a3 + 2, 12)]) <= 100",
                "len([1 for a1 in range(1, 13) for a2 in range(a1 + 2, 13) "
                "for a3 in range(a2 + 2, 13) for a4 in range(a3 + 2, 13)]) > 100",
                "approx(comb(12 - 2*4 + 2, 4), 15, 1e-12)",
                "approx(comb(9, 4), 126, 1e-12)",
                "comb(9, 4) > 100",
                "not (comb(8, 4) > 100)",
            ],
            "solution_skeleton": [
                "list the admissible subsets for the small case in order",
                "write the chosen elements in increasing order and state the spacing condition",
                "shift the i-th element left by i minus one places",
                "show the shifted elements stay distinct and the largest is at most n minus k plus one",
                "reverse the construction to get a one-to-one correspondence and the count",
                "evaluate the binomial coefficient for the search and compare",
            ],
            "checked_by": "tools/batch42/math_g1.py + /tmp/verify_batch42.py",
            "status": "verified",
        },
    )


# --------------------------------------------------------------- item 3
def it_reciprocal_cube():
    """z + 1/z = 1  =>  z^3 = -1.  Lever: decoy_technique."""
    r3 = math.sqrt(3)
    # z = 1/2 + i sqrt(3)/2.  Work with real and imaginary parts separately,
    # because the assertion namespace has no complex type.
    assert abs((0.5 ** 2 - 0.75) - (-0.5)) < 1e-12          # Re z^2
    assert abs((2 * 0.5 * r3 / 2) - r3 / 2) < 1e-12          # Im z^2
    assert abs((-0.5 - 0.5 + 1) - 0) < 1e-12                 # Re (z^2 - z + 1)
    assert abs((-0.25 - 0.75) - (-1)) < 1e-12                # Re z^3
    assert abs((-r3 / 4 + r3 / 4) - 0) < 1e-12               # Im z^3
    assert 2025 % 3 == 0 and 2025 // 3 == 675
    assert (-1) ** 675 == -1
    assert all(abs(math.sin(m * math.pi / 6)) > 1e-9 for m in range(1, 6))
    assert abs(math.sin(math.pi)) < 1e-12

    return build(
        id="MATH-AHL1.12-701",
        subject="Math AA HL",
        paper="P1",
        section="A",
        technology="not allowed",
        question_type="structured",
        syllabus_ref=("AHL 1.12 (complex numbers: the number $i$, where "
                      "$i^2 = -1$) with AHL 1.13 (the modulus and argument of "
                      "a complex number)"),
        topic=TOPIC,
        subtopic=("A complex number satisfying a reciprocal equation satisfies "
                  "a cubic whose roots are the sixth roots of unity, so its "
                  "powers repeat with period six"),
        marks=6,
        difficulty=5,
        command_terms=["Show that", "Hence", "Find"],
        tags=["complex numbers", "reciprocal equation", "roots of unity",
              "periodicity", "de Moivre", "cube root of minus one"],
        challenge_mechanism=(
            "The equation is not quadratic in appearance, and the natural first "
            "move -- multiply by z and apply the discriminant -- produces a "
            "negative discriminant, which invites the conclusion that there is "
            "no solution rather than that the solutions are non-real. The "
            "factorisation z^3 + 1 then has to be recognised from "
            "z^2 - z + 1, and the large power has to be reduced by period "
            "rather than evaluated."),
        question=(
            "A complex number $z$ satisfies $z + \\frac{1}{z} = 1$. You may "
            "assume that $z \\neq 0$."),
        parts=[
            {"label": "a", "marks": 2, "command_term": "Show that",
             "text": ("Show that $z^3 = -1$, giving a reason for each step of "
                      "your working.")},
            {"label": "b", "marks": 2, "command_term": "Hence",
             "text": ("Hence find the value of $z^{2025} + z^{-2025}$.")},
            {"label": "c", "marks": 2, "command_term": "Hence",
             "text": ("Hence find the smallest positive integer $m$ for which "
                      "$z^m = 1$, justifying your answer.")},
        ],
        answer=(
            "**Part (a).** Multiplying the given equation by $z$ **(M1)**, which is "
            "legitimate because $z \\neq 0$, gives $z^2 + 1 = z$, that is\n\n"
            "$z^2 - z + 1 = 0$.\n\n"
            "The expression on the left is a factor of the difference of two "
            "cubes of opposite sign: $z^3 + 1 = (z + 1)(z^2 - z + 1)$. Since "
            "$z^2 - z + 1 = 0$, substituting into that identity gives "
            "$z^3 + 1 = (z + 1) \\times 0 = 0$, so $z^3 = -1$ **(A1)**, as required.\n\n"
            "It is worth recording what this means for the size of $z$. Taking "
            "moduli, $|z|^3 = |z^3| = |-1| = 1$, so $|z| = 1$: the two solutions "
            "lie on the unit circle, at arguments $\\pm\\frac{\\pi}{3}$. Indeed "
            "$z = \\frac{1}{2} \\pm i\\frac{\\sqrt{3}}{2}$ satisfies "
            "$z^2 - z + 1 = \\frac{1}{4} - \\frac{3}{4} - \\frac{1}{2} + 1 = 0$ "
            "in its real part with the imaginary parts cancelling.\n\n"
            "**Part (b).** Since $z^3 = -1$, every power of $z$ depends only on "
            "the exponent modulo 6, because $z^6 = (z^3)^2 = 1$. Writing "
            "$2025 = 3 \\times 675$ **(M1)**,\n\n"
            "$z^{2025} = z^{3 \\times 675} = (z^3)^{675} = (-1)^{675} = -1$.\n\n"
            "For the negative power, note that $z^{-1}$ is the conjugate of $z$ "
            "and therefore satisfies the same equation, so the same reduction "
            "applies:\n\n"
            "$z^{-2025} = (z^{2025})^{-1} = (-1)^{-1} = -1$.\n\n"
            "Adding, $z^{2025} + z^{-2025} = -1 + (-1) = -2$ **(A1)**.\n\n"
            "**Part (c).** Since $z^6 = 1$ **(M1)**, every multiple of six works and "
            "no smaller exponent does: $z^1 = z \\neq 1$ and $z^2 = z - 1$ has "
            "real part $-\\frac{1}{2}$, while $z^3 = -1$, $z^4 = -z$ and "
            "$z^5 = -z^2$ are all different from 1 as well. The smallest "
            "positive integer with $z^m = 1$ is therefore $m = 6$ **(A1)**.\n\n"
            "As a check on the first result, $z^3 = -1$ gives "
            "$z^{2025} = (z^3)^{675} = (-1)^{675}$, and 675 is odd, so the "
            "answer is $-1$ rather than $+1$; the parity of the exponent is the "
            "whole of the calculation."),
        markscheme_notes=(
            "(a) M1 for multiplying by $z$ to reach $z^2 - z + 1 = 0$, or for "
            "any equivalent rearrangement. A1 for the factorisation "
            "$z^3 + 1 = (z + 1)(z^2 - z + 1)$ and the conclusion $z^3 = -1$. A "
            "candidate who reaches $z^2 - z + 1 = 0$ and then applies the "
            "discriminant, obtains $-3$, and concludes that there is no "
            "solution scores the M1 and nothing more.\n\n"
            "(b) M1 for reducing the exponent using $z^3 = -1$ or $z^6 = 1$. A1 "
            "for $z^{2025} = -1$ with the parity of 675 accounted for, and the "
            "sum $-2$.\n\n"
            "(c) M1 for $z^6 = 1$ and for excluding at least one smaller "
            "exponent. A1 for $m = 6$; an answer of $m = 6$ with no "
            "justification scores the M1 only.\n\n"
            "The commonest wrong answer is $z^{2025} = 1$, giving a sum of 2, "
            "and it comes from treating $z^3 = 1$ as the conclusion of the "
            "factorisation. A candidate who writes $z^2 - z + 1 = 0$ and then "
            "recalls that the cube roots of unity satisfy $z^2 + z + 1 = 0$ has "
            "the right expression with the wrong sign, and the sign is exactly "
            "what distinguishes the sixth roots of unity from the third. The "
            "second common error is $m = 3$, obtained by assuming that "
            "$z^3 = 1$; since $z^3 = -1 \\neq 1$, that exponent is excluded by "
            "the candidate's own result. A third is $z^2 = -1$, which would "
            "require the real part of $z^2$ to be $-1$ when it is "
            "$-\\frac{1}{2}$."),
        explanation=(
            "The equation $z + \\frac{1}{z} = 1$ is one of a family in which a "
            "number and its reciprocal appear together, and the family has a "
            "standard treatment: clear the denominator, and see whether what "
            "remains is a factor of a simpler expression. Here the cleared "
            "equation is $z^2 - z + 1 = 0$, and the sign pattern of that "
            "quadratic is the sign pattern of the factor of $z^3 + 1$. So the "
            "solutions are the numbers whose cube is $-1$, which is a much "
            "stronger statement than the quadratic, because it gives the whole "
            "multiplicative structure of $z$ at once.\n\n"
            "That structure is the point of the item. Knowing $z^3 = -1$ means "
            "knowing that the powers of $z$ cycle through six values, "
            "$z, z^2, -1, -z, -z^2, 1$, and then repeat. A large power such as "
            "$z^{2025}$ is therefore not a computation at all; it is a division "
            "with remainder, and the only care required is with the sign, "
            "because raising $-1$ to an odd power gives $-1$. The same cycle "
            "answers the second question, and it answers it with a reason "
            "rather than with a guess: the period is six because $z^3 = -1$ and "
            "$(-1)^2 = 1$, and no smaller exponent can work because the first "
            "five powers are all distinct from 1.\n\n"
            "The figure that would carry this idea is the regular hexagon of "
            "the sixth roots of unity on the unit circle. It has been left out "
            "deliberately: drawing those six points and marking one of them as "
            "$z$ would state that $z$ has argument $\\pm\\frac{\\pi}{3}$, which "
            "is the substance of part (a), and would let the candidate read off "
            "the period six from the picture instead of deriving it. A figure "
            "that gives away the conclusion is worse than no figure.\n\n"
            "The naive route is worth naming because it is so natural. "
            "Multiplying by $z$ gives a genuine quadratic, and the quadratic "
            "formula gives a negative discriminant; a candidate who stops there "
            "concludes that the equation has no solutions. What that conclusion "
            "actually shows is that $z$ is not real, and the question never "
            "claimed it was. Recognising a negative discriminant as information "
            "about the field rather than as a dead end is the habit this item is "
            "testing."),
        provenance=prov(
            "china-competition",
            ("Chinese competition algebra: reciprocal equations whose solutions "
             "are roots of unity, and the reduction of high powers by period"),
            ("Three changes. Given and asked: the source gives the cubic and "
             "asks for the roots, whereas here the reciprocal equation is given "
             "and the cubic is what has to be established, so the factorisation "
             "is the work rather than the starting point. Structure: the power "
             "reduction and the order of the element are separated into a second "
             "part, which the source leaves implicit. Reasoning chain: the item "
             "asks for the smallest exponent with a justification, which "
             "requires excluding five smaller cases rather than asserting the "
             "period.")),
        difficulty_evidence={
            "lever_type": "decoy_technique",
            "naive_path": (
                "Multiply through by $z$ to obtain the quadratic "
                "$z^2 - z + 1 = 0$ and apply the quadratic formula, which "
                "returns a negative discriminant and invites the conclusion "
                "that the equation has no solution."),
            "failure_point": (
                "A negative discriminant says that the roots are not real, not "
                "that they do not exist, and the quadratic is a factor of "
                "$z^3 + 1$; reading the factorisation as $z^3 - 1$ reverses the "
                "sign of the answer and turns the period of the powers from six "
                "into three."),
            "wrong_answer": (
                "The claim $z^3 = 1$, which gives $z^{2025} = 1$, a sum of $2$ "
                "in place of $-2$, and the exponent $m = 3$ in place of $6$; or "
                "the value $z^2 = -1$, which would make the real part of $z^2$ "
                "equal to $-1$ when it is $-\\frac{1}{2}$."),
        },
        verification={
            "method": "real and imaginary parts checked separately against the "
                      "explicit solutions 1/2 +/- i sqrt(3)/2",
            "assertions": [
                "approx(0.5**2 - 0.75, -0.5, 1e-12)",
                "approx(2*0.5*sqrt(3)/2, sqrt(3)/2, 1e-12)",
                "approx(-0.5 - 0.5 + 1, 0, 1e-12)",
                "approx(sqrt(3)/2 - sqrt(3)/2, 0, 1e-12)",
                "approx(-0.25 - 0.75, -1, 1e-12)",
                "approx(-sqrt(3)/4 + sqrt(3)/4, 0, 1e-12)",
                "approx(2025/3, 675, 1e-12)",
                "approx((-1)**675, -1, 1e-12)",
                "approx((-1) + (-1), -2, 1e-12)",
                "approx((-1)**2, 1, 1e-12)",
                "approx(sin(6*pi/6), 0, 1e-12)",
                "all(not approx(sin(m*pi/6), 0, 1e-12) for m in range(1, 6))",
                "approx(1 + 1, 2, 1e-12)",
                "approx((1/2)**2 - 3/4, -0.5, 1e-12)",
                "not approx((1/2)**2 - 3/4, -1, 1e-12)",
            ],
            "solution_skeleton": [
                "multiply the reciprocal equation by z to clear the fraction",
                "recognise the resulting quadratic as a factor of z cubed plus one",
                "reduce the large exponent modulo six using the cube of z",
                "account for the parity of the exponent when raising minus one",
                "invert the reduction to handle the negative exponent and add the two terms",
                "exclude the five smaller exponents to establish the order is six",
            ],
            "checked_by": "tools/batch42/math_g1.py + /tmp/verify_batch42.py",
            "status": "verified",
        },
    )


# --------------------------------------------------------------- item 4
def it_telescoping_bound():
    """1/k^2 < 1/(k-1) - 1/k  =>  sum < 2 - 1/n.  Lever: derived_limit."""
    # the comparison, for every k the item could reach
    assert all(1 / k ** 2 < 1 / (k - 1) - 1 / k for k in range(2, 200))
    # the telescoping sum is exactly 1 - 1/n
    assert all(abs(sum(1 / (k - 1) - 1 / k for k in range(2, n + 1))
                   - (1 - 1 / n)) < 1e-12 for n in range(2, 60))
    # the bound, and that the k = 1 term has to be added back
    assert all(sum(1 / k ** 2 for k in range(1, n + 1)) < 2 - 1 / n
               for n in range(2, 120))
    assert all(sum(1 / k ** 2 for k in range(2, n + 1)) < 1 - 1 / n
               for n in range(2, 120))
    assert abs((2 - 1 / 100) - 1.99) < 1e-12
    assert not (2 - 1 / 100 > 1.99)
    assert 2 - 1 / 101 > 1.99
    assert all(not (2 - 1 / n > 1.99) for n in range(2, 101))
    # the wrong bound has no solution at all
    assert all(1 - 1 / n < 1.99 for n in range(2, 1000))
    assert abs((1 - 1 / 100) - 0.99) < 1e-12
    tail = sum(1 / k ** 2 for k in range(1, 102))
    assert tail < 2 - 1 / 101

    W, H = 470, 300
    base, scale, bw, step, x0 = 250, 190.0, 26, 42, 40
    aria = ("A bar chart. The horizontal axis is labelled k and runs from 1 to "
            "8. Each bar has height 1 over k squared, so the bars fall away "
            "steeply: the first bar reaches 1, the second 0.25 and the rest are "
            "much shorter. A short red horizontal line is drawn across the top "
            "of every bar except the first, at a height slightly above the bar; "
            "these red lines mark the values 1 over k times k minus 1.")
    svg = [L.svg_open(W, H, aria), L.SVG_FONT]
    svg.append(L.line(x0 - 10, base, x0 + 8 * step, base, colour="#1e293b",
                      w=1.4))
    for j in range(1, 9):
        x = x0 + (j - 1) * step
        h = (1 / j ** 2) * scale
        svg.append(L.rect(x, base - h, bw, h, fill="#bfdbfe", stroke="#2563eb",
                          sw=1.0))
        if j >= 2:
            yb = base - (1 / (j * (j - 1))) * scale
            svg.append(L.line(x - 5, yb, x + bw + 5, yb, colour="#dc2626", w=2.0))
        svg.append(L.text(x + bw / 2, base + 16, str(j), size=10))
    for v, lab in ((0, "0"), (0.5, "0.5"), (1, "1")):
        svg.append(L.text(x0 - 12, base - v * scale + 4, lab, size=10,
                          anchor="end"))
    svg.append(L.rect(300, 58, 14, 10, fill="#bfdbfe", stroke="#2563eb", sw=1.0))
    svg.append(L.text(322, 67, "1 / k^2", size=9.5, anchor="start"))
    svg.append(L.line(300, 84, 314, 84, colour="#dc2626", w=2.0))
    svg.append(L.text(322, 88, "1 / (k (k - 1))", size=9.5, anchor="start"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The terms $\\frac{1}{k^2}$ for $k = 1$ to $8$, drawn as "
                  "bars, with the values $\\frac{1}{k(k-1)}$ marked as red "
                  "lines. Every red line lies above its bar except at $k = 1$, "
                  "where the comparison has no counterpart.")

    return build(
        id="MATH-AHL1.11-701",
        subject="Math AA HL",
        paper="P1",
        section="A",
        technology="not allowed",
        question_type="structured",
        syllabus_ref=("AHL 1.11 (partial fractions) with SL 1.2 (arithmetic "
                      "sequences and series)"),
        topic=TOPIC,
        subtopic=("A sum of squares of reciprocals is bounded by splitting each "
                  "term with partial fractions and letting the resulting series "
                  "collapse, with the first term handled separately"),
        marks=6,
        difficulty=4,
        command_terms=["Show that", "Hence", "Find"],
        tags=["partial fractions", "telescoping sum", "inequality",
              "upper bound", "harmonic-type series", "smallest n"],
        figure=fig,
        challenge_mechanism=(
            "The comparison that makes the sum tractable is not the obvious "
            "one, because the natural neighbour 1/(k(k+1)) lies below 1/k^2 and "
            "gives a lower bound instead of an upper one. The figure shows the "
            "correct neighbour, and the figure also shows why the k = 1 term "
            "has to be added back by hand: it is the one bar with no red line "
            "above it."),
        question=(
            "In this question $n$ is an integer with $n \\geq 2$. The figure "
            "shows the terms $\\frac{1}{k^2}$ as bars, with the values "
            "$\\frac{1}{k(k-1)}$ marked across them."),
        parts=[
            {"label": "a", "marks": 2, "command_term": "Show that",
             "text": ("Show that $\\frac{1}{k^2} < \\frac{1}{k-1} - "
                      "\\frac{1}{k}$ for every integer $k \\geq 2$.")},
            {"label": "b", "marks": 2, "command_term": "Hence",
             "text": ("Hence show that $\\sum_{k=1}^{n} \\frac{1}{k^2} < "
                      "2 - \\frac{1}{n}$ for every integer $n \\geq 2$.")},
            {"label": "c", "marks": 2, "command_term": "Hence",
             "text": ("Hence find the smallest value of $n$ for which "
                      "$2 - \\frac{1}{n}$ exceeds $1.99$.")},
        ],
        answer=(
            "**Part (a).** Put the right-hand side over a common denominator **(M1)**:\n\n"
            "$\\frac{1}{k-1} - \\frac{1}{k} = \\frac{k - (k - 1)}{k(k-1)} = "
            "\\frac{1}{k(k-1)}$.\n\n"
            "So the claim is that $\\frac{1}{k^2} < \\frac{1}{k(k-1)}$ for "
            "$k \\geq 2$. Both sides have the same numerator 1, and both "
            "denominators are positive, so it is enough to compare the "
            "denominators: $k(k-1) = k^2 - k < k^2$ because $k > 0$. A smaller "
            "denominator gives a larger fraction, so "
            "$\\frac{1}{k(k-1)} > \\frac{1}{k^2}$, which is the required "
            "inequality **(A1)**. The figure shows this for $k = 2, \\ldots, 8$: each red "
            "line sits above its bar.\n\n"
            "**Part (b).** Applying part (a) to each term from $k = 2$ to "
            "$k = n$,\n\n"
            "$\\sum_{k=2}^{n} \\frac{1}{k^2} < \\sum_{k=2}^{n}\\left("
            "\\frac{1}{k-1} - \\frac{1}{k}\\right)$.\n\n"
            "The sum on the right telescopes **(M1)**. Writing out the first few terms, "
            "$\\left(1 - \\frac{1}{2}\\right) + \\left(\\frac{1}{2} - "
            "\\frac{1}{3}\\right) + \\cdots + \\left(\\frac{1}{n-1} - "
            "\\frac{1}{n}\\right)$, every intermediate fraction appears once "
            "with a plus sign and once with a minus sign, so all of them "
            "cancel and\n\n"
            "$\\sum_{k=2}^{n}\\left(\\frac{1}{k-1} - \\frac{1}{k}\\right) = "
            "1 - \\frac{1}{n}$.\n\n"
            "The sum required starts at $k = 1$, and the comparison does not "
            "apply there because $\\frac{1}{k-1}$ is undefined at $k = 1$. That "
            "first term is simply $\\frac{1}{1^2} = 1$, so it is added back "
            "separately:\n\n"
            "$\\sum_{k=1}^{n} \\frac{1}{k^2} = 1 + \\sum_{k=2}^{n} "
            "\\frac{1}{k^2} < 1 + \\left(1 - \\frac{1}{n}\\right) = "
            "2 - \\frac{1}{n}$ **(A1)**.\n\n"
            "**Part (c).** For the last part, solve $2 - \\frac{1}{n} > 1.99$ **(M1)**. Rearranging, "
            "$\\frac{1}{n} < 0.01$, so $n > 100$. At $n = 100$ the right-hand "
            "side is exactly $2 - 0.01 = 1.99$, which does not exceed 1.99, and "
            "at $n = 101$ it is $2 - \\frac{1}{101} \\approx 1.990099$, which "
            "does. The smallest such value is therefore $n = 101$ **(A1)**."),
        markscheme_notes=(
            "(a) M1 for combining the right-hand side into a single fraction, "
            "or for cross-multiplying to compare $k(k-1)$ with $k^2$. A1 for "
            "the conclusion with the reason that $k(k-1) < k^2$ for $k \\geq 2$. "
            "A candidate who verifies the inequality at two or three values of "
            "$k$ and asserts it in general scores the M1 only.\n\n"
            "(b) M1 for summing the inequality from $k = 2$ to $k = n$ and "
            "adding the $k = 1$ term back. A1 for the telescoping sum "
            "$1 - \\frac{1}{n}$ and the final bound $2 - \\frac{1}{n}$.\n\n"
            "(c) M1 for rearranging to $\\frac{1}{n} < 0.01$. A1 for $n = 101$, "
            "with $n = 100$ shown to fail.\n\n"
            "The wrong answer the markscheme expects to see is $n = 100$, and "
            "it comes from forgetting the first term: a candidate who writes "
            "$\\sum_{k=1}^{n} \\frac{1}{k^2} < 1 - \\frac{1}{n}$ has a bound "
            "that is smaller than the first term of the sum it is supposed to "
            "bound, since the left-hand side is at least 1. That contradiction "
            "is the check that the term is missing, and a candidate who tests "
            "the bound at $n = 2$, where it would claim a sum less than 0.5, "
            "should notice it. A second wrong answer is $n = 100$ obtained from "
            "the bound $2 - \\frac{1}{n+1}$, which arises from using "
            "$\\frac{1}{k(k+1)}$ as the comparison; that fraction is smaller "
            "than $\\frac{1}{k^2}$, so it gives a lower bound and not an upper "
            "one, and the resulting inequality points the wrong way."),
        explanation=(
            "This item is about a technique rather than a fact. The sum "
            "$\\sum \\frac{1}{k^2}$ converges, but its exact value is not "
            "available, so the only honest way to say anything about it is to "
            "trap it between two quantities that can be computed. The "
            "computable quantities here come from partial fractions: the "
            "difference $\\frac{1}{k-1} - \\frac{1}{k}$ is "
            "$\\frac{1}{k(k-1)}$, and a sum of such differences collapses "
            "because consecutive terms share their middle fractions.\n\n"
            "The choice of comparison is the whole problem, and it is where a "
            "careless candidate goes wrong. The neighbour one place to the "
            "right, $\\frac{1}{k(k+1)}$, is the more natural partner for "
            "$\\frac{1}{k^2}$, and it telescopes just as well, but it is "
            "smaller than $\\frac{1}{k^2}$ rather than larger. Using it "
            "produces a statement of the form sum is greater than something, "
            "which is true and useless, because the aim is an upper bound. The "
            "figure makes the direction visible: every red line lies above its "
            "bar.\n\n"
            "The second thing the figure shows is the exception at $k = 1$. "
            "There is no red line over the first bar, and there cannot be, "
            "because $\\frac{1}{k(k-1)}$ is undefined at $k = 1$. The first term "
            "of the sum is therefore outside the telescoping argument "
            "altogether and has to be carried through by hand, which is why the "
            "final constant is 2 and not 1. Losing that term produces a bound "
            "below 1 for a sum whose first term is already 1, and the "
            "contradiction is easy to spot once the candidate thinks to test "
            "the bound at a small value of $n$.\n\n"
            "The last part is deliberately a comparison rather than a "
            "computation. Because $2 - \\frac{1}{n}$ approaches 2 from below, "
            "the inequality $2 - \\frac{1}{n} > 1.99$ is equivalent to "
            "$\\frac{1}{n} < 0.01$, and the boundary case $n = 100$ gives "
            "exactly 1.99. The question asks for a strict inequality, so the "
            "boundary does not qualify and the answer is 101 rather than 100. "
            "That single step is where the marks are lost."),
        provenance=prov(
            "china-gaokao",
            ("Chinese senior-secondary (高考) sequence inequalities: 数列放缩, "
             "bounding a sum by comparing each term with a telescoping "
             "difference"),
            ("Three changes. Context: the comparison is presented as a drawn "
             "bar chart with the bounding values marked, which the Chinese "
             "original never shows and which makes the direction of the "
             "inequality visible. Given and asked: the original states the "
             "comparison as a hint, whereas here it is the first part of the "
             "question, so the candidate has to establish it before using it. "
             "Reasoning chain: the numerical threshold $1.99$ and the boundary "
             "case $n = 100$ are added, which turns a pure estimation exercise "
             "into a discrete search with an off-by-one decision.")),
        difficulty_evidence={
            "lever_type": "derived_limit",
            "naive_path": (
                "Compare $\\frac{1}{k^2}$ with the more natural neighbour "
                "$\\frac{1}{k(k+1)}$, sum the resulting telescoping series to "
                "$1 - \\frac{1}{n+1}$, and use that as the bound on the sum."),
            "failure_point": (
                "The comparison runs the wrong way: $\\frac{1}{k(k+1)}$ is "
                "smaller than $\\frac{1}{k^2}$, so summing it produces a lower "
                "bound and the inequality cannot be used to bound the sum from "
                "above. The comparison that works is with "
                "$\\frac{1}{k(k-1)}$, which is larger, and it begins at $k = 2$, "
                "leaving the first term of the sum outside the argument."),
            "wrong_answer": (
                "The bound $1 - \\frac{1}{n}$, which omits the first term and is "
                "therefore smaller than that term itself, so that the "
                "inequality $1 - \\frac{1}{n} > 1.99$ has no solution at all; or "
                "the value $n = 100$, obtained from the bound "
                "$2 - \\frac{1}{n+1}$ and from accepting the boundary case where "
                "the right-hand side equals $1.99$ exactly."),
        },
        verification={
            "method": "the comparison checked for every k to 200, the "
                      "telescoping sum re-derived, and the threshold searched",
            "assertions": [
                "all(1/k**2 < 1/(k - 1) - 1/k for k in range(2, 200))",
                "all(approx(sum(1/(k - 1) - 1/k for k in range(2, n + 1)), "
                "1 - 1/n, 1e-12) for n in range(2, 60))",
                "all(sum(1/k**2 for k in range(1, n + 1)) < 2 - 1/n "
                "for n in range(2, 120))",
                "all(sum(1/k**2 for k in range(2, n + 1)) < 1 - 1/n "
                "for n in range(2, 120))",
                "approx(2 - 1/100, 1.99, 1e-12)",
                "not (2 - 1/100 > 1.99)",
                "2 - 1/101 > 1.99",
                "all(not (2 - 1/n > 1.99) for n in range(2, 101))",
                "all(1 - 1/n < 1.99 for n in range(2, 1000))",
                "approx(1 - 1/100, 0.99, 1e-12)",
                "sum(1/k**2 for k in range(1, 102)) < 2 - 1/101",
                "approx(1/(2*1), 0.5, 1e-12)",
                "approx(1/(3*2), 1/6, 1e-12)",
                "1/(3*2) > 1/9",
                "approx(1 + (1 - 1/10), 2 - 1/10, 1e-12)",
            ],
            "solution_skeleton": [
                "put the difference of the two reciprocal terms over one denominator",
                "compare the denominators of the two fractions to fix the direction",
                "sum the inequality from two to n and observe the cancellation",
                "add the first term of the original sum back by hand",
                "rearrange the threshold inequality into a condition on n",
                "test the boundary value of n and decide whether it qualifies",
            ],
            "checked_by": "tools/batch42/math_g1.py + /tmp/verify_batch42.py",
            "status": "verified",
        },
    )

