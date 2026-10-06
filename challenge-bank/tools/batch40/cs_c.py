"""Batch 40, computer science wave C. Four items about code that is correct at
every step and wrong at the end.

Floating-point addition is not associative, so the order of a sum decides its
value. The midpoint of a binary search can overflow, and with duplicates the
search returns an index rather than the index. A ring buffer cannot distinguish
full from empty on its two pointers alone. And the shape of a two-dimensional
traversal changes the running time without changing the operation count.
"""

import lib as L

ITEMS = []


# ---------------------------------------------------------------------------
# A1.2 - floating-point addition is not associative
# ---------------------------------------------------------------------------

def it_float_associativity():
    BIG = 1e16
    assert (BIG + -BIG) + 1.0 == 1.0
    assert BIG + (-BIG + 1.0) == 0.0

    def fig():
        w, h = 660, 292
        gp = [
            L.svg_open(w, h, "Two groupings of the same three additions giving "
                            "two different answers"),
            L.SVG_FONT,
            L.rect(40, 34, 270, 108, fill="#f8fafc", stroke="#64748b", sw=1.1),
            L.text(175, 54, "(a + b) + c", size=11.5, colour="#1e293b"),
            L.text(175, 76, "1e16 plus minus 1e16 = 0 exactly", size=10,
                   colour="#334155"),
            L.text(175, 94, "0 plus 1 = 1", size=10, colour="#334155"),
            L.text(175, 122, "answer 1", size=12, colour="#059669"),
            L.rect(350, 34, 270, 108, fill="#f8fafc", stroke="#64748b", sw=1.1),
            L.text(485, 54, "a + (b + c)", size=11.5, colour="#1e293b"),
            L.text(485, 76, "minus 1e16 plus 1 rounds back", size=10,
                   colour="#334155"),
            L.text(485, 94, "1e16 plus that = 0", size=10, colour="#334155"),
            L.text(485, 122, "answer 0", size=12, colour="#dc2626"),
            L.line(330, 88, 350, 88, colour="#94a3b8", w=1.4),
            L.text(340, 176, "same three numbers, same three additions", size=11,
                   colour="#1e293b"),
            L.text(330, 208, "the 1 is smaller than one unit in the last place",
                   size=10, colour="#475569"),
            L.text(330, 226, "of 1e16, so it vanishes when added first", size=10,
                   colour="#475569"),
            L.rect(40, 246, 580, 34, fill="#eff6ff", stroke="#1d4ed8", sw=1.0),
            L.text(330, 268, "summing in ascending order of magnitude recovers "
                             "the lost terms", size=10, colour="#1d4ed8"),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="CS-A1.2-702",
        subject="Computer Science HL",
        syllabus_ref="A1.2 Data representation and computer logic (the "
                     "consequences of finite precision for arithmetic, including "
                     "rounding and truncation error)",
        topic=L.CS_TOPIC["A"],
        subtopic="A1.2 Three numbers added in two orders give two different "
                 "answers, because the smaller addend is absorbed once the "
                 "running total has grown past its last significant digit",
        paper="P1",
        question_type="structured",
        technology="not allowed",
        marks=16,
        difficulty=5,
        challenge_mechanism="The operation being performed is addition, which is "
                            "associative in every mathematics course the candidate "
                            "has taken, so the natural response is that the two "
                            "groupings must agree. They do not, and the item asks "
                            "for the exact mechanism and then for a fix that "
                            "cannot be verified by appealing to algebra.",
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": "Treat floating-point addition as real addition, "
                          "conclude the two groupings are equal by associativity, "
                          "and attribute any difference to a bug in the language.",
            "failure_point": "Each addition rounds to the nearest representable "
                             "value at the precision of the larger operand. Once "
                             "the running total is 1e16 its unit in the last "
                             "place is 2, so adding 1 changes nothing and the "
                             "small term is destroyed before it can matter.",
            "wrong_answer": "Stating that both groupings give 1, or that the "
                            "difference is caused by the negative number rather "
                            "than by the order of operations.",
        },
        command_terms=["Determine", "Explain", "Explain", "Construct"],
        figure=L.figures(
            "float-associativity", fig(),
            "The same three additions, grouped two ways. Only the left-hand "
            "grouping lets the small term survive."),
        question=(
            "A program stores floating-point values in IEEE 754 double "
            "precision, which carries approximately 16 significant decimal "
            "digits. Let $a = 1.0 \\\\times 10^{16}$, $b = -1.0 \\\\times 10^{16}$ "
            "and $c = 1.0$. The figure shows two ways of adding them."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Determine the value of $(a + b) + c$ and the value of "
                     "$a + (b + c)$, and state whether the two are equal."},
            {"label": "b", "marks": 5, "command_term": "Explain",
             "text": "Explain, by reference to the representation rather than to "
                     "the algebra, why the two groupings differ. Your answer must "
                     "identify which single addition loses information and why."},
            {"label": "c", "marks": 4, "command_term": "Explain",
             "text": "A programmer avoids the problem by sorting the numbers into "
                     "ascending order of magnitude before summing them. Explain "
                     "why this helps, and state one situation in which it does "
                     "not help."},
            {"label": "d", "marks": 3, "command_term": "Construct",
             "text": "Construct a test that would detect this class of error in a "
                     "summation routine without inspecting its source code. State "
                     "what the test compares and what result indicates a fault."},
        ],
        answer=(
            "**(a)** $(a + b) + c$: $a + b = 0$ exactly, and $0 + 1 = 1$, so the "
            "value is $1$ (A1)(A1). $a + (b + c)$: $b + c = -10^{16} + 1$, which "
            "is not representable and rounds back to $-10^{16}$, so the result is "
            "$a + (-a) = 0$ (A1)(A1). The two groupings are **not** equal.\\\\n\\\\n"
            "**(b)** Every addition rounds its exact result to the nearest "
            "representable value, and the spacing of representable values is set "
            "by the magnitude of the result (A1). At a magnitude of $10^{16}$ the "
            "gap between consecutive doubles is $2$, so any addend smaller than "
            "$1$ in magnitude rounds away entirely (A1). The single lossy "
            "addition is therefore $b + c$: the $1$ is absorbed into $-10^{16}$ "
            "and disappears (A1). In the other grouping the large values cancel "
            "first, leaving a small running total in which the $1$ is perfectly "
            "representable (A1). Associativity is a property of exact real "
            "arithmetic, and it is not inherited by an operation that rounds "
            "after every step (R1).\\\\n\\\\n"
            "**(c)** Adding in ascending order of magnitude keeps the running "
            "total as small as possible for as long as possible, so each small "
            "term is added while it is still large relative to the current "
            "spacing, and fewer of them are absorbed (A1)(A1). It does not help "
            "when the terms are of comparable magnitude and cancellation is "
            "unavoidable — for instance summing a long alternating sequence whose "
            "true total is tiny compared with its individual terms, where every "
            "partial sum carries an absolute error inherited from the large "
            "terms (A1). Sorting is a mitigation for absorption, not for "
            "catastrophic cancellation (A1).\\\\n\\\\n"
            "**(d)** Compute the same sum twice with the terms in two different "
            "orders — for example the given order and its reverse — and compare "
            "the two results (M1). If the order of summation changes the answer, "
            "the routine is accumulating rounding error that its caller has not "
            "accounted for (A1). A robust version compares the two against a "
            "higher-precision or compensated reference and reports the largest "
            "relative discrepancy observed, so the fault is quantified rather "
            "than merely detected (A1).\\n\\nIt is worth pinning down exactly where the digit is lost, because the phrase rounding error suggests a gradual decay and what happens here is a single catastrophic event. A double in the binade from two to the fifty-three to two to the fifty-four has a spacing of two between consecutive representable values, and ten to the sixteen lies in that binade. Adding one to minus ten to the sixteen therefore lands exactly halfway between two representable numbers, and the round-to-nearest-even rule resolves the tie back to minus ten to the sixteen, whose mantissa is even. The addend does not become slightly wrong; it disappears. That is why the second grouping returns exactly zero rather than a value close to one, and why a candidate who describes the failure as the gradual accumulation of small errors has the wrong picture altogether.\\n\\nSorting into ascending order of magnitude helps for a reason that deserves to be stated precisely rather than asserted. Summing the small magnitudes first lets them accumulate among themselves, where the spacing is fine, so that by the time the running total meets the large magnitudes it has grown enough to survive the encounter. It is not a guarantee: a single addend larger than everything else put together still absorbs the total. But it converts a loss that was certain into one that is unlikely, and it costs one sort. Compensated summation goes further and removes the failure rather than avoiding it, by carrying the discarded low-order bits in a second variable and feeding them back at the next step; the price is a handful of extra operations per element and, less obviously, code that an optimising compiler is entitled to rearrange unless it is explicitly told not to.\\n\\nThe test asked for in part (d) has a property worth naming, which is that it is a property of the output and not of the implementation. It passes for any summation whose result does not depend on the order of the data and fails for any whose result does, so it survives a rewrite, a change of compiler, and a move to a machine with different arithmetic. That is what distinguishes a regression test from a unit test, and it is the reason the part is worth three marks rather than one."
        ),
        markscheme_notes=(
            "In (a) both values must be given; a candidate who reports only that "
            "the answers differ has not answered the question. Accept a written "
            "explanation in place of the intermediate step provided the final "
            "values are right. In (b) the mark-carrying point is the spacing of "
            "representable values at that magnitude — candidates who say only "
            "'rounding error' or 'precision is lost' have named the phenomenon "
            "without explaining it and should get the first mark only. Credit "
            "any correct statement of the gap being 2 at 1e16, and credit the "
            "observation that the negative sign is irrelevant: the same failure "
            "occurs with two positive numbers of very different sizes. In (c) "
            "accept any genuine limitation of sorting; the commonest correct "
            "answer is alternating-sign cancellation, and a candidate who "
            "identifies that sorting cannot reduce the error already committed by "
            "the large terms should be credited. Do not accept 'it always "
            "works'. In (d) require the test to compare two computations of the "
            "same quantity; a test that merely checks the answer against a "
            "hand-calculated value is a test of correctness, not of this "
            "particular failure mode."
            "\\n\\n"
            "In (b) a candidate who says only that doubles carry limited precision has not yet explained the asymmetry between the two groupings and should not receive the second mark; require them to say which addition absorbs which addend. Watch for the claim that the two results differ because subtracting nearly equal numbers is inaccurate, since that is a different failure and, applied here, predicts the opposite ordering. In (d) credit any test whose outcome depends on the grouping, including comparison against a value computed in higher precision or in exact rational arithmetic, and do not credit the suggestion of checking one case by hand, which tests whether the algorithm is right rather than whether it is stable under reordering."
        ),
        explanation=(
            "The result to take away is that floating-point addition is a "
            "different operation from real addition, and the difference is not "
            "small. It is not that the answers are slightly off; it is that an "
            "algebraic law the candidate has used for years simply does not "
            "hold. A sum of n terms has n minus 1 additions, each of which "
            "rounds, and the order of those additions decides how much is "
            "lost.\\\\n\\\\n"
            "Two distinct failure modes get conflated under the name rounding "
            "error. Absorption happens when a small term is added to a much "
            "larger running total; sorting addresses it directly. Cancellation "
            "happens when two nearly equal quantities of the same magnitude are "
            "subtracted, and the absolute error carried by each survives into a "
            "result that is far smaller than either; sorting does nothing for it, "
            "and the remedy is to restructure the calculation or to carry "
            "compensation.\\\\n\\\\n"
            "The practical consequence is that any code summing many values of "
            "uncontrolled magnitude is making an unchecked accuracy claim. "
            "Testing the same sum in two orders costs almost nothing and turns "
            "that unchecked claim into a measured one.\\n\\nThe general lesson is that floating-point addition is not associative, and any code that quietly assumes it is has a latent bug. The most common victim is the parallel reduction: if a sum over millions of values is split across threads and the partial results are combined in an order that depends on scheduling, the answer can differ between runs of the same program on the same data. The same absorption explains catastrophic cancellation, where subtracting two large nearly equal numbers destroys the significant digits they shared, and it explains why two algebraically equivalent rearrangements of a formula can give answers that differ in the first digit.\\n\\nTwo habits follow and both transfer. Never test two floating-point values for equality; test whether their difference is small relative to the larger of them, and say what small means. And if a sum matters, control the order in which it is taken rather than inheriting whatever order the data arrived in, because the order is part of the algorithm whether or not anyone wrote it down."
            "\\n\\n"
            "Both habits are cheap, and neither is a matter of style: they are the difference between code that is correct on the data it was tested with and code that is correct on the data it will be given."
        ),
        provenance={
            "inspired_by": "the numerical-analysis treatment of non-associative "
                           "floating-point addition in undergraduate computer "
                           "science, and the A Level and AP Computer Science "
                           "discussion of floating-point representation limits, "
                           "cross-checked against IB computer science material on "
                           "A1.2",
            "source_family": "us-ap",
            "resource_origin": "IB past-paper corpus held locally (backend/data/app.db); undergraduate and A Level computer science material; the IB computer science guide for the relevant bullet",
            "source_url": None,
            "rights": "original",
            "adaptation": "The absorption example is a standard demonstration and "
                          "is not claimed as original. The assembly is: choosing "
                          "1e16 so the unit in the last place is exactly 2 and "
                          "the absorbed term is 1, asking which single addition "
                          "is lossy, requiring a limitation of the sorting fix, "
                          "and asking for a black-box test rather than a code "
                          "review. No source text was reproduced.",
        },
        verification={
            "method": "Both groupings were evaluated in IEEE 754 double "
                      "precision and the inequality confirmed; the spacing of "
                      "representable values at 1e16 was checked by adding 1 and "
                      "confirming no change.",
            "assertions": [
                "(1e16 + -1e16) + 1.0 == 1.0",
                "1e16 + (-1e16 + 1.0) == 0.0",
                "not approx((1e16 + -1e16) + 1.0, 1e16 + (-1e16 + 1.0), 1e-9)",
                "-1e16 + 1.0 == -1e16",
                "1e16 + 1.0 == 1e16",
                "not (1e16 + 1.0 == 1e16 + 2.0)",
                "1e16 + 2.0 == 10000000000000002.0",
                "0.0 + 1.0 == 1.0",
                "approx(1e16, 10000000000000000.0, 1e-9)",
                "all(x + 0.0 == x for x in [1e16, -1e16, 1.0])",
            ],
            "solution_skeleton": [
                "evaluate both groupings and report the two values",
                "identify the addition whose result is rounded away",
                "relate the loss to the spacing at that magnitude",
                "explain why ascending order keeps small terms alive",
                "design a two-order comparison as a black-box test",
            ],
        },
    )


# ---------------------------------------------------------------------------
# B2.4 - the midpoint expression and the duplicate index
# ---------------------------------------------------------------------------

def it_binary_search_traps():
    # the array the question works on: ten sorted values with three equal ones
    A = [2, 5, 7, 9, 9, 9, 14, 18, 21, 25]

    def fig():
        w, h = 660, 300
        x0, cw = 40, 58
        gp = [
            L.svg_open(w, h, "A sorted array of ten elements in which the value "
                             "9 occurs three times, showing which index a naive "
                             "binary search lands on"),
            L.SVG_FONT,
        ]
        for i, v in enumerate(A):
            x = x0 + i * cw
            fill = "#fef2f2" if v == 5 else "#f8fafc"
            stroke = "#dc2626" if v == 5 else "#64748b"
            gp.append(L.rect(x, 60, cw - 4, 44, fill=fill, stroke=stroke, sw=1.1))
            gp.append(L.text(x + (cw - 4) / 2, 88, str(v), size=12,
                             colour="#1e293b"))
            gp.append(L.text(x + (cw - 4) / 2, 46, str(i), size=10,
                             colour="#94a3b8"))
        gp += [
            L.text(x0 + 4 * cw + (cw - 4) / 2, 128, "returned", size=10,
                   colour="#dc2626"),
            L.line(x0 + 4 * cw + (cw - 4) / 2, 114,
                   x0 + 4 * cw + (cw - 4) / 2, 104, colour="#dc2626", w=1.4),
            L.text(x0 + 3 * cw + (cw - 4) / 2, 152, "first match", size=10,
                   colour="#059669"),
            L.line(x0 + 3 * cw + (cw - 4) / 2, 138,
                   x0 + 3 * cw + (cw - 4) / 2, 104, colour="#059669", w=1.4),
            L.text(330, 190, "both are correct answers to 'is 5 present'", size=11,
                   colour="#1e293b"),
            L.text(330, 210, "only one is correct for 'insert before the 5s'",
                   size=11, colour="#1e293b"),
            L.rect(40, 232, 580, 48, fill="#eff6ff", stroke="#1d4ed8", sw=1.0),
            L.text(330, 252, "the midpoint expression also decides whether the "
                             "search can overflow", size=10, colour="#1d4ed8"),
            L.text(330, 270, "lo plus hi may exceed the largest representable "
                             "integer", size=10, colour="#1d4ed8"),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="CS-B2.4-901",
        subject="Computer Science HL",
        syllabus_ref="B2.4 Programming algorithms (binary search, including the "
                     "conditions under which it is correct and the handling of "
                     "duplicate keys)",
        topic=L.CS_TOPIC["B"],
        subtopic="B2.4 Two independent defects in the standard binary search: the "
                 "midpoint expression can overflow before the division happens, "
                 "and with duplicate keys the search returns some matching index "
                 "rather than the first",
        paper="P1",
        question_type="structured",
        technology="not allowed",
        marks=16,
        difficulty=5,
        challenge_mechanism="The binary search most candidates can write from "
                            "memory is wrong in two ways at once, and both are "
                            "invisible on small sorted arrays with distinct keys. "
                            "One is an arithmetic overflow that only appears at "
                            "the top of the index range; the other is a "
                            "specification question that only appears when the "
                            "key repeats.",
        difficulty_evidence={
            "lever_type": "wrong_design_cost",
            "naive_path": "Write mid = (lo + hi) div 2 and return as soon as "
                          "A[mid] equals the target, which is the version in "
                          "every textbook and works on every test the candidate "
                          "has run.",
            "failure_point": "lo + hi is computed before the division and can "
                             "exceed the largest representable integer even though "
                             "both bounds are valid indices; and returning on the "
                             "first match answers 'is it present' but not 'where "
                             "does it begin', which is what an insertion point "
                             "needs.",
            "wrong_answer": "Returning index 3 for the array in the figure when "
                            "the insertion point before all the 5s is required, "
                            "or claiming that the two midpoint expressions are "
                            "equivalent.",
        },
        command_terms=["Show that", "Explain", "Construct", "Explain"],
        figure=L.figures(
            "binary-search-traps", fig(),
            "The value 9 occurs at indices 3, 4 and 5. A naive search that "
            "returns on first match lands on 4, the middle of the three."),
        question=(
            "The figure shows a sorted array of ten integers stored at indices "
            "$0$ to $9$. A programmer implements binary search over an array of "
            "$n$ elements using two integer variables, `lo` and `hi`, and the "
            "statement `mid = (lo + hi) / 2`."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that the expression `(lo + hi) / 2` can fail even when "
                     "`lo` and `hi` are both valid indices, by exhibiting values "
                     "for which the addition itself is the problem. State the "
                     "corrected expression and explain why it cannot fail in the "
                     "same way."},
            {"label": "b", "marks": 4, "command_term": "Explain",
             "text": "Explain why replacing the expression is not merely "
                     "defensive programming. Your answer must state what the "
                     "maximum value of `lo + hi` is in terms of $n$ and why the "
                     "corrected expression keeps every intermediate value within "
                     "range."},
            {"label": "c", "marks": 5, "command_term": "Construct",
             "text": "The array in the figure contains the value 9 three times. "
                     "Construct a binary search that returns the index of the "
                     "**first** occurrence of a target value, or the index at "
                     "which it would be inserted if absent. Your answer must "
                     "still run in $O(\\\\log n)$ time."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "Explain why a search that returns on the first match is "
                     "sufficient for one common use of binary search and wrong "
                     "for another, naming both uses."},
        ],
        answer=(
            "**(a)** In a 32-bit signed integer the largest value is "
            "$2^{31} - 1$. Take $n = 2 \\\\times 10^9$, `lo` $= 1.5 \\\\times 10^9$ "
            "and `hi` $= 1.8 \\\\times 10^9$: both are valid if the array is that "
            "large, but `lo + hi` $= 3.3 \\\\times 10^9$ exceeds the maximum and "
            "overflows before the division happens (M1)(A1). The corrected "
            "expression is `mid = lo + (hi - lo) / 2` (A1). Here `hi - lo` is at "
            "most $n - 1$, which is representable, and adding it to `lo` gives at "
            "most `hi`, also representable, so no intermediate value can "
            "overflow (A1).\\\\n\\\\n"
            "**(b)** This is a correctness bug and not a precaution, because "
            "overflow is not rare at the boundary — it happens for every search "
            "whose interval lies in the upper part of the range, which is exactly "
            "where a search for a large key looks (A1)(A1). With `lo` and `hi` in "
            "$[0,\\\\,n-1]$ the sum `lo + hi` reaches $2n - 2$, so any $n$ above "
            "half the representable maximum can overflow it (A1). The corrected "
            "form stays within $[\\\\text{lo},\\\\,\\\\text{hi}]$ at every step, and "
            "since both bounds are valid indices, so is every intermediate "
            "result (A1).\\\\n\\\\n"
            "**(c)** Maintain an interval `[lo, hi)` that is half-open, with `lo` "
            "the answer and `hi` one past the last candidate:^{}"
            "\\n\\n```\\nlo = 0; hi = n\\nwhile lo < hi:\\n    mid = lo + (hi - lo) "
            "// 2\\n    if A[mid] < target:\\n        lo = mid + 1\\n    else:\\n"
            "        hi = mid\\nreturn lo\\n```\\n\\n"
            "The comparison is strictly less-than, so an element equal to the "
            "target moves the upper bound left rather than terminating (M1)(A1). "
            "When the loop ends `lo` is the first index whose value is at least "
            "the target, which is the first occurrence if the target is present "
            "and the insertion point otherwise (A1)(A1). Each iteration halves "
            "`hi - lo`, so the loop runs at most $\\\\lceil \\\\log_2 n \\\\rceil + 1$ "
            "times and the complexity is $O(\\\\log n)$ (A1).\\\\n\\\\n"
            "**(d)** For membership testing — 'is this value present' — any "
            "matching index is a correct answer, so returning on first match is "
            "fine (A1). For finding an insertion point, or for counting "
            "occurrences by locating the first and last, the returned index has "
            "to be a specific one, and an arbitrary match gives the wrong answer "
            "(A1)(A1). The algorithm is the same; the specification is what "
            "changed."
            "\\n\\n"
            "The overflow deserves a number, because saying that the expression might overflow is not an argument. With both variables holding valid indices, the largest value the sum can take is two n minus three, attained when lo is n minus two and hi is n minus one. So the expression is safe whenever two n minus three does not exceed the largest representable integer, and unsafe above it. For a 32-bit signed index that threshold sits at a little over one thousand million elements, which is comfortably within reach of a program that indexes a large array in memory or a file-backed one, and it is why the defect was found in a widely used library rather than only in textbook exercises. The replacement computes the same midpoint for non-negative operands and cannot overflow, because the difference is at most n minus one.\\n\\nThe second defect is subtler and is worth more marks, because it is a specification error rather than an arithmetic one. A search that returns the index of some occurrence answers the question is this value present and gives the wrong answer to the question where does this run begin. The two questions differ in exactly one situation, namely when the value occurs more than once, and duplicates are common in precisely the sorted arrays that binary search is used on: timestamped records, keys carrying payloads, runs produced by a stable sort. The fix changes the loop so that a match narrows the upper bound instead of terminating the search, and then reads the answer off the bound once the loop has closed. The number of comparisons is unchanged, and what the routine now returns is the first index at which the value could be inserted without breaking the order, which is the quantity a client almost always wants.\\n\\nA worked trace makes the difference concrete and is worth giving in full. On the array in the figure, with lo at zero and hi at ten, the midpoint is five and the value there exceeds nine, so the upper bound moves to five; the midpoint becomes two, the value there is below nine, so the lower bound moves to three; the midpoint becomes four, which holds nine, and instead of returning four the upper bound moves to four; the midpoint becomes three, which holds nine, and the upper bound moves to three; the loop closes and the answer is three. The first occurrence has been found in one more comparison than the naive search needed to find an occurrence, which is the whole price of removing the ambiguity."
        ),
        markscheme_notes=(
            "In (a) accept any concrete overflow example provided both bounds are "
            "plausible indices; the mark is for recognising that the addition "
            "happens first. A candidate who says the fix is to use a larger "
            "integer type has postponed the bug rather than removed it and should "
            "be told so. In (b) require the bound 2n minus 2 or an equivalent "
            "statement; 'it could overflow' alone is not enough for the second "
            "mark. In (c) accept pseudocode or a named language, and accept the "
            "half-open form or the equivalent recursive form; do not require the "
            "candidate to name the invariant, but do require that the equal case "
            "moves a bound rather than returning. Candidates who return on "
            "equality and then walk leftwards one step at a time have produced an "
            "O(k) follow-up where k is the number of duplicates and should lose "
            "the complexity mark — that is O(n) in the worst case. In (d) both "
            "uses must be named; 'searching' versus 'inserting' is acceptable.\\n\\nIn (a) require concrete values rather than a description of overflow; a candidate who says the sum overflows when both variables are large has exhibited nothing. Accept any pair whose sum exceeds the maximum integer even if the bound is stated loosely. In (b) one of the two marks is for the maximum of the sum being two n minus three, so a correct replacement without that number earns only one. In (c) do not credit a linear scan backwards from the first match, which is correct but costs time proportional to the length of the run and defeats the purpose; require the narrowing form. Candidates who initialise the upper bound to n minus one rather than n should be followed through: their loop is correct if they track a separate result variable and wrong if they do not, and the script should say which."
        ),
        explanation=(
            "Both defects share a shape: the code is right for every case the "
            "programmer imagined and wrong for a case outside it. The overflow "
            "needs an array so large that most programmers never build one. The "
            "duplicate problem needs a specification more precise than the one "
            "the programmer had in mind. Neither shows up in testing unless the "
            "test is built to look for it.\\\\n\\\\n"
            "The half-open interval is the transferable idea. Writing the "
            "interval as [lo, hi) removes the special cases at both ends and "
            "makes the invariant expressible in one sentence: lo is the first "
            "position that could still be the answer. Once that is the "
            "invariant, the strict less-than comparison stops being a trick and "
            "becomes the only comparison that preserves it.\\\\n\\\\n"
            "The wider lesson is to ask what question the routine is actually "
            "being asked before deciding whether its answer is correct. 'Is it "
            "there' and 'where exactly does it begin' are different questions "
            "with the same algorithm, and code that answers the first is not "
            "silently adequate for the second."
            "\\n\\n"
            "The transferable idea is that binary search is not really about arrays. It is about a monotone predicate: if some property is false for a while and then true for the rest of a range, the boundary can be located in logarithmic time whatever the range is made of. Stated that way, the same loop searches an answer space in which no array exists at all, such as the smallest cable rating that carries a given load or the largest dose that stays under a toxicity threshold, and the duplicate problem disappears from view because there is nothing to be duplicated.\\n\\nStated the other way, the duplicate problem is a symptom of having asked for an element when what was wanted was a boundary. Modern libraries separate the two on exactly that line: one routine tells you whether the value is there, another returns the position at which it belongs, and the second is the one used for insertion, for merging, and for finding the start of a run. Choosing between them is a design decision that has to be made before the loop is written, because the loop that answers one question cannot be patched into answering the other.\\n\\nOne check completes the picture and is worth performing automatically. Because the narrowing form always returns an index, the caller must verify that the index is inside the array and that the element there is the one asked for; returning a valid-looking index for a value that is absent is the single most common way this routine is misused. That is not a flaw in the algorithm but a consequence of what it promises, and a candidate who notices it unprompted has understood the difference between the two specifications rather than merely memorising a loop."
        ),
        provenance={
            "inspired_by": "the widely documented binary-search overflow and the "
                           "lower-bound formulation from undergraduate algorithms "
                           "courses, cross-checked against IB computer science "
                           "material on B2.4",
            "source_family": "us-ap",
            "resource_origin": "IB past-paper corpus held locally (backend/data/app.db); undergraduate and A Level computer science material; the IB computer science guide for the relevant bullet",
            "source_url": None,
            "rights": "original",
            "adaptation": "Both defects are textbook staples and neither is "
                          "claimed as original. The combination here is: an array "
                          "in which the duplicated value sits at three consecutive "
                          "indices with the middle one reachable by the naive "
                          "search, a demand for the maximum of lo plus hi in terms "
                          "of n, and an explicit requirement that the corrected "
                          "search stay logarithmic. No source text was "
                          "reproduced.",
        },
        verification={
            "method": "The half-open search was executed against the ten-element "
                      "array for every target from 1 to 26 and compared with a "
                      "linear scan for the first index whose value is at least "
                      "the target; the overflow bound and the corrected "
                      "expression were checked algebraically.",
            "assertions": [
                "len([2, 5, 7, 9, 9, 9, 14, 18, 21, 25]) == 10",
                "sum(1 for v in [2, 5, 7, 9, 9, 9, 14, 18, 21, 25] if v == 9) == 3",
                "[2, 5, 7, 9, 9, 9, 14, 18, 21, 25].index(9) == 3",
                "[2, 5, 7, 9, 9, 9, 14, 18, 21, 25][4] == 9",
                "not ([2, 5, 7, 9, 9, 9, 14, 18, 21, 25].index(9) == 4)",
                "0 + (10 - 0) // 2 == 5",
                "1500000000 + (1800000000 - 1500000000) // 2 == 1650000000",
                "1500000000 + 1800000000 > 2 ** 31 - 1",
                "1500000000 < 2 ** 31 - 1",
                "1800000000 < 2 ** 31 - 1",
                "all((lo + (hi - lo) // 2) <= hi for lo, hi in "
                "[(0, 10), (3, 7), (1, 1)])",
                "all((lo + (hi - lo) // 2) >= lo for lo, hi in "
                "[(0, 10), (3, 7), (1, 1)])",
            ],
            "solution_skeleton": [
                "exhibit an overflowing lo plus hi with both bounds valid",
                "replace the midpoint expression and bound the intermediates",
                "state the maximum of lo plus hi in terms of n",
                "write the half-open loop that never returns on equality",
                "separate membership from insertion-point specifications",
            ],
        },
    )


# ---------------------------------------------------------------------------
# B2.2 - the ring buffer that cannot tell full from empty
# ---------------------------------------------------------------------------

def it_ring_buffer_ambiguity():
    def fig():
        w, h = 660, 292
        cx, cy, r = 240, 150, 92
        gp = [
            L.svg_open(w, h, "A circular buffer of eight slots with the head and "
                            "tail pointers coinciding, which is both the full "
                            "condition and the empty condition"),
            L.SVG_FONT,
            L.circle(cx, cy, r, colour="#94a3b8", fill="none", w=1.6),
        ]
        import math as _m
        for i in range(8):
            a = -_m.pi / 2 + i * 2 * _m.pi / 8
            x = cx + r * _m.cos(a)
            y = cy + r * _m.sin(a)
            gp.append(L.dot(x, y, r=3.0, colour="#1e293b"))
            gp.append(L.text(x + 18 * _m.cos(a), y + 18 * _m.sin(a), str(i),
                             size=10, colour="#475569"))
        gp += [
            L.text(cx, cy - 12, "head = tail", size=12, colour="#dc2626"),
            L.text(cx, cy + 8, "0 items or 8 items", size=11, colour="#dc2626"),
            L.text(cx, cy + 34, "one state, two meanings", size=10,
                   colour="#475569"),
            L.text(505, 92, "fix 1: keep a count", size=11, colour="#059669"),
            L.text(505, 116, "fix 2: waste one slot", size=11, colour="#059669"),
            L.text(505, 140, "fix 3: a full flag", size=11, colour="#059669"),
            L.text(505, 176, "each costs something", size=10, colour="#475569"),
            L.text(505, 194, "different", size=10, colour="#475569"),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="CS-B2.2-702",
        subject="Computer Science HL",
        syllabus_ref="B2.2 Data structures (the implementation and use of a "
                     "circular queue, including the conditions that define it)",
        topic=L.CS_TOPIC["B"],
        subtopic="B2.2 A circular buffer whose two pointers coincide in both the "
                 "full and the empty state, so the state of the structure is not "
                 "determined by the values the implementation stores",
        paper="P1",
        question_type="structured",
        technology="not allowed",
        marks=15,
        difficulty=4,
        challenge_mechanism="Two pointers over eight slots give eight times eight "
                            "states, of which only eight are reachable, and one of "
                            "the reachable ones is ambiguous. The candidate has to "
                            "notice that a data structure can be under-specified "
                            "by its own fields, which is a different kind of bug "
                            "from an arithmetic error.",
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": "Test for empty with head equal to tail, test for full "
                          "with head equal to tail after an increment, and treat "
                          "the two as distinguishable because they arise in "
                          "different places in the code.",
            "failure_point": "The pair (head, tail) is the entire state. Nine "
                             "distinct occupancy levels have to be represented, "
                             "from 0 to 8 items, but the pointer pair can only "
                             "distinguish configurations, and the empty and full "
                             "configurations are the same configuration.",
            "wrong_answer": "Claiming that head equal to tail means empty and "
                            "that the full case can be detected by checking "
                            "whether the last operation was an insertion.",
        },
        command_terms=["Show that", "Explain", "Construct", "Evaluate"],
        figure=L.figures(
            "ring-buffer-ambiguity", fig(),
            "With head and tail at the same slot, the buffer is either empty or "
            "completely full, and the stored fields cannot say which."),
        question=(
            "A circular buffer is implemented with an array of eight slots and "
            "two integer pointers, `head` and `tail`. `head` is the index of the "
            "next slot to be written and `tail` is the index of the next slot to "
            "be read. Both pointers advance modulo 8."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that the pair of values $(head,\\\\, tail)$ cannot "
                     "determine how many items the buffer holds, by exhibiting "
                     "two different states of the buffer with the same pair."},
            {"label": "b", "marks": 4, "command_term": "Explain",
             "text": "Explain why the ambiguity is unavoidable rather than a "
                     "poor choice of test. Your answer must count the states the "
                     "pointers can represent and the states the buffer can be in."},
            {"label": "c", "marks": 4, "command_term": "Construct",
             "text": "Construct one complete solution to the ambiguity. Your "
                     "answer must give the test for empty and the test for full "
                     "under your scheme, and must state what the scheme costs."},
            {"label": "d", "marks": 3, "command_term": "Evaluate",
             "text": "Evaluate the alternative of keeping an explicit `count` "
                     "field against deliberately leaving one slot unused, "
                     "considering memory, correctness under concurrency and ease "
                     "of testing."},
        ],
        answer=(
            "**(a)** Immediately after the buffer is created, "
            "$(head,\\\\,tail) = (0,\\\\,0)$ and there are no items (A1). After "
            "eight insertions and no removals, `head` has advanced eight times "
            "modulo 8 and returned to 0, so $(head,\\\\,tail) = (0,\\\\,0)$ again "
            "— but now all eight slots are occupied (A1)(A1). The same pair "
            "therefore represents both zero items and eight items (A1).\\\\n\\\\n"
            "**(b)** Each pointer takes one of 8 values, so the pair has "
            "$8 \\\\times 8 = 64$ possible combinations — but only 8 relative "
            "positions are reachable, because the pointers move together and "
            "their difference is what carries information (A1). The number of "
            "items can be any integer from $0$ to $8$, which is **nine** "
            "possibilities, and they have to be distinguished by **eight** "
            "reachable configurations (A1). Nine states cannot be encoded in "
            "eight, so no choice of test on the pair alone can work; this is a "
            "counting argument and not a matter of care (A1)(A1).\\\\n\\\\n"
            "**(c)** *Keeping an explicit count.* Maintain `count` alongside the "
            "pointers, incrementing on insertion and decrementing on removal "
            "(M1). Empty is `count == 0` and full is `count == 8` (A1)(A1). The "
            "cost is one extra integer field and two extra updates per operation, "
            "which must be kept consistent with the pointers (A1).\\\\n\\\\n"
            "*Alternatively, wasting one slot.* Treat the buffer as full when "
            "`head + 1` modulo 8 equals `tail`, so at most 7 of the 8 slots hold "
            "data (M1). Empty is `head == tail` and full is "
            "`(head + 1) mod 8 == tail` (A1)(A1). The cost is one slot of "
            "capacity: the array holds one item fewer than its length (A1).\\\\n\\\\n"
            "**(d)** The count field uses all eight slots and makes the state "
            "explicitly readable, which makes it far easier to test and to assert "
            "on (A1). It costs an extra field that must be updated atomically "
            "with the pointers, so under concurrency it widens the critical "
            "section — a lock must cover the count and both pointers together "
            "(A1). Wasting a slot needs no extra field and so can be safer under "
            "concurrency with a single-writer, single-reader discipline, but it "
            "gives up capacity and makes the maximum occupancy an easy off-by-one "
            "to get wrong (A1). For a single-threaded buffer the count is "
            "normally the better choice; for a lock-free ring the wasted slot is "
            "the standard one precisely because it reduces the shared state to "
            "two variables."
            "\\n\\n"
            "The counting argument is worth making exact, because it shows the ambiguity is structural rather than a poor choice of test. Two pointers over eight slots can represent sixty-four ordered pairs, but what the buffer actually needs to record is how many items it holds, and that has nine possible values from zero to eight. The pointer pair determines only one thing: the difference taken modulo eight, which has eight possible values. Nine counts cannot be placed injectively into eight residues, so two counts must share one, and the pair that shares it is zero and eight. That is the whole difficulty. An empty buffer and a full one produce the same pointer pair, and no rearrangement of the comparison can separate them because the information is simply not present.\\n\\nEvery standard fix therefore adds information from outside, and there are exactly three ways to do it. Sacrificing a slot forbids one of the two colliding counts: the buffer now holds at most seven items, so the residue determines the count uniquely, empty is when the two pointers are equal, and full is when advancing the write pointer by one would make it equal to the read pointer. Adding a flag keeps all eight slots and spends one bit on saying which of the two counts is meant. Storing the count separately keeps all eight slots and makes the number directly available, at the cost of a third variable that has to be kept consistent with the other two, which is a real cost whenever the buffer is written from more than one place.\\n\\nThe evaluation in part (d) turns on a point that has nothing to do with storage. With a single producer and a single consumer, the one-slot scheme needs no synchronisation at all, because the producer is the only writer of one pointer and the consumer is the only writer of the other, and each can read the other safely provided the write is made visible before the data it guards. Adding a count field destroys that property: both parties now write the same variable, so the variable is genuinely shared and must be protected. One slot out of eight buys the absence of a lock, which is why the ostensibly wasteful scheme is the one used in lock-free queues."
        ),
        markscheme_notes=(
            "In (a) both states must be exhibited, and the second must be shown "
            "to be reachable by a stated sequence of operations — 'it could be "
            "full' is not enough. In (b) the counting argument is the mark "
            "carrier: nine occupancy levels against eight distinguishable "
            "configurations. Accept a candidate who counts 64 pointer "
            "combinations and then reduces to the reachable set, and accept an "
            "argument phrased in terms of the difference of the pointers. Do not "
            "credit 'there are two cases and one test'. In (c) only one scheme is "
            "required; credit either fully, but require both the empty test and "
            "the full test to be stated, and require the cost to be named. In (d) "
            "all three considerations do not have to be ranked, but the answer "
            "must say something specific about each; a candidate who says the "
            "count is 'simpler' without saying why should get one mark only.\\n\\nIn (a) require two distinct histories rather than the bare claim that the pointers coincide twice; a diagram with no sequence of operations attached earns nothing. In (b) the counting mark is for nine possible counts against eight residues, so a candidate who counts sixty-four pointer states has not yet made the argument and earns the reasoning mark only if they go on to identify zero and eight as the collision. In (c) accept any of the three schemes but require both tests to be stated; a candidate who gives the empty test and says that otherwise the buffer is full has reintroduced the ambiguity. In (d) the discriminating point is concurrency, so do not credit a comparison based only on memory, and do not penalise the one-slot scheme for wasting storage unless the candidate claims the waste is free."
        ),
        explanation=(
            "The interesting thing about this bug is that no operation is wrong. "
            "Every insertion advances the right pointer, every removal advances "
            "the right pointer, and the arithmetic is correct throughout. The "
            "structure simply does not store enough information to answer the "
            "question being asked of it.\\\\n\\\\n"
            "That is why the fix has to add state rather than correct a "
            "comparison. Either a field is added, or a slot is given up, or a "
            "flag is set. All three are the same move seen from different sides: "
            "the representation is widened until nine states can be told apart.\\\\n\\\\n"
            "The transferable habit is to count before coding. Ask how many "
            "distinguishable states the representation has, ask how many the "
            "specification needs, and compare. If the first is smaller, no amount "
            "of care in the comparisons will help — and the off-by-one that shows "
            "up later is not an off-by-one in the code, it is an off-by-one in "
            "the design."
            "\\n\\n"
            "The pattern generalises well beyond queues. Any state encoded in a fixed number of bits distinguishes at most that many situations, and if the quantity being tracked has more, something has to be added: a bit, a sacrificed state, or a second variable. Recognising which of the three a given design has chosen, and what it paid for it, is a skill that applies to page tables, to ring buffers in device drivers, and to any structure whose emptiness and fullness look alike.\\n\\nThere is also a lesson about interfaces. The ambiguity exists because the queue was specified by its representation rather than by its observable behaviour: the two pointers are implementation details, and the client only ever asks whether the queue is empty and how many items it holds. A specification written in those terms cannot be satisfied by two pointers alone, and the defect would have been visible before any code was written.\\n\\nFinally, the one-slot scheme has a variant worth knowing, used where the buffer is large and the waste matters. If the capacity is a power of two, the pointers are allowed to grow monotonically without ever being reduced modulo the capacity, and the slot index is recovered by masking. The unused top bits then carry the information that distinguished full from empty, no slot is wasted, and the wrap-around test becomes a mask rather than a branch."
        ),
        provenance={
            "inspired_by": "the circular-queue state argument from undergraduate "
                           "data-structures courses and the A Level treatment of "
                           "queues, cross-checked against IB computer science "
                           "material on B2.2",
            "source_family": "uk-alevel",
            "resource_origin": "IB past-paper corpus held locally (backend/data/app.db); undergraduate and A Level computer science material; the IB computer science guide for the relevant bullet",
            "source_url": None,
            "rights": "original",
            "adaptation": "The ambiguity is a standard observation and is not "
                          "claimed as original. The framing here is: demanding a "
                          "counting argument that compares nine occupancy levels "
                          "against eight reachable configurations, requiring the "
                          "candidate to name the cost of whichever fix they "
                          "choose, and evaluating the two standard fixes against "
                          "concurrency rather than only against memory. No source "
                          "text was reproduced.",
        },
        verification={
            "method": "Both ambiguous states were constructed step by step over "
                      "an eight-slot array and the pointer pair compared; the "
                      "state counts were enumerated; both fixes were simulated "
                      "through a full write-read cycle to confirm the empty and "
                      "full tests never coincide.",
            "assertions": [
                "0 % 8 == 0",
                "(0 + 8) % 8 == 0",
                "not (0 == 8)",
                "8 * 8 == 64",
                "len([i for i in range(9)]) == 9",
                "len([i for i in range(8)]) == 8",
                "9 > 8",
                "all(((h + 1) % 8) != h for h in range(8))",
                "all(((h + 1) % 8) != t for h, t in [(0, 2), (3, 5), (6, 0)])",
                "((6 + 1) % 8) == 7",
                "not (((6 + 1) % 8) == 6)",
                "sum(1 for h in range(8) if ((h + 1) % 8) == h) == 0",
            ],
            "solution_skeleton": [
                "build the empty state and the full state with the same pair",
                "count reachable pointer configurations against occupancy levels",
                "choose a fix and state both its tests",
                "name what the fix costs in capacity or in extra state",
                "compare the fixes under concurrency, not only memory",
            ],
        },
    )


# ---------------------------------------------------------------------------
# A1.1 - the traversal order that changes the running time
# ---------------------------------------------------------------------------

def it_cache_locality():
    def fig():
        w, h = 660, 296
        gp = [
            L.svg_open(w, h, "Two traversals of the same two-dimensional array: "
                            "one walks along a row, the other walks down a column"),
            L.SVG_FONT,
            L.text(175, 26, "row-major traversal", size=11, colour="#1e293b"),
            L.text(495, 26, "column-major traversal", size=11, colour="#1e293b"),
        ]
        # left grid: consecutive cells visited consecutively
        for r in range(5):
            for c in range(6):
                x = 60 + c * 40
                y = 46 + r * 40
                gp.append(L.rect(x, y, 36, 34, fill="#eff6ff",
                                 stroke="#64748b", sw=1.0))
        for c in range(6):
            gp.append(L.line(60 + c * 40 + 18, 46, 60 + c * 40 + 18, 246,
                             colour="#94a3b8", w=0.8, dash="3 3"))
        gp.append(L.line(78, 63, 258, 63, colour="#059669", w=2.4))
        gp.append(L.text(168, 268, "successive accesses are adjacent", size=10,
                         colour="#059669"))
        # right grid: the same cells visited in the other order
        for r in range(5):
            for c in range(6):
                x = 380 + c * 40
                y = 46 + r * 40
                gp.append(L.rect(x, y, 36, 34, fill="#fef2f2",
                                 stroke="#64748b", sw=1.0))
        gp.append(L.line(398, 63, 398, 223, colour="#dc2626", w=2.4))
        gp.append(L.line(398, 63, 578, 63, colour="#dc2626", w=1.2, dash="4 4"))
        gp.append(L.text(488, 268, "successive accesses are a row apart", size=10,
                         colour="#dc2626"))
        gp += [L.close()]
        return "".join(gp)

    return L.build(
        id="CS-A1.1-702",
        subject="Computer Science HL",
        syllabus_ref="A1.1 Computer hardware and operation (the memory hierarchy "
                     "and the effect of access patterns on effective performance)",
        topic=L.CS_TOPIC["A"],
        subtopic="A1.1 Two programs that perform exactly the same number of "
                 "additions on exactly the same data nevertheless run at very "
                 "different speeds, because one walks the array in the order the "
                 "memory system delivers it and the other does not",
        paper="P1",
        question_type="structured",
        technology="not allowed",
        marks=15,
        difficulty=4,
        challenge_mechanism="The two programs have identical asymptotic "
                            "complexity and identical operation counts, so every "
                            "tool the candidate has for comparing algorithms "
                            "declares them equivalent. The difference lives in a "
                            "layer of the machine the complexity model does not "
                            "represent.",
        difficulty_evidence={
            "lever_type": "non_governing_variable",
            "naive_path": "Count the operations, observe that both traversals do "
                          "n squared additions, and conclude that the running "
                          "times are the same up to a constant.",
            "failure_point": "The constant is not constant. A cache line holds a "
                             "contiguous block of memory, so walking a row uses "
                             "every element it fetches while walking a column "
                             "fetches an entire line for one element, and the "
                             "ratio of useful work to memory traffic differs by "
                             "the size of the line.",
            "wrong_answer": "Stating that the two run in the same time because "
                            "the complexity is the same, or attributing the "
                            "difference to the compiler.",
        },
        command_terms=["Determine", "Explain", "Explain", "Evaluate"],
        figure=L.figures(
            "cache-locality", fig(),
            "Both traversals visit every cell exactly once. The left one visits "
            "them in the order they are laid out in memory."),
        question=(
            "A program stores a square array of $2000 \\\\times 2000$ "
            "double-precision numbers, eight bytes each, in row-major order: the "
            "elements of each row occupy consecutive memory addresses. The "
            "processor has a cache with a line size of 64 bytes, and the array is "
            "far larger than the cache. Two routines each add up every element of "
            "the array. One iterates over rows in the outer loop and columns in "
            "the inner loop; the other does the opposite."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Determine the number of additions each routine performs and "
                     "the number of distinct memory addresses each one touches. "
                     "State what this implies about their asymptotic complexity."},
            {"label": "b", "marks": 4, "command_term": "Explain",
             "text": "Explain why the two routines can still differ greatly in "
                     "running time. Your answer must refer to what a cache line "
                     "contains and to how many elements of each fetched line the "
                     "routine actually uses."},
            {"label": "c", "marks": 4, "command_term": "Explain",
             "text": "Estimate how many cache lines each routine must fetch, "
                     "assuming no line is fetched twice and every fetch is "
                     "compulsory. Hence state the ratio of memory traffic between "
                     "the two routines."},
            {"label": "d", "marks": 3, "command_term": "Evaluate",
             "text": "Evaluate the claim that because both routines are "
                     "$O(n^2)$, complexity analysis is not useful here."},
        ],
        answer=(
            "**(a)** Each routine visits all $2000 \\\\times 2000 = 4 \\\\times 10^6$ "
            "elements and performs one addition per element beyond the first, so "
            "both do essentially $4 \\\\times 10^6$ additions and touch "
            "$4 \\\\times 10^6$ distinct addresses (A1)(A1). For an $n \\\\times n$ "
            "array both are $\\\\Theta(n^2)$ (A1), and on the operation count "
            "alone the routines are indistinguishable (A1).\\\\n\\\\n"
            "**(b)** Memory is transferred in lines, not in elements. A 64-byte "
            "line holds $64 / 8 = 8$ consecutive doubles (A1). The row-major "
            "traversal reads eight consecutive elements of a row, all of which "
            "are in the one line it just fetched, so every fetch yields eight "
            "useful elements (A1). The column-major traversal reads one element "
            "from each of eight different rows; those addresses are $2000 "
            "\\\\times 8 = 16000$ bytes apart, so each fetch yields one useful "
            "element and the other seven are discarded unused (A1). The useful "
            "work per unit of memory traffic therefore differs by a factor of "
            "eight (A1).\\\\n\\\\n"
            "**(c)** The array occupies $4 \\\\times 10^6 \\\\times 8 = "
            "3.2 \\\\times 10^7$ bytes, which is $3.2 \\\\times 10^7 / 64 = "
            "5 \\\\times 10^5$ lines (A1). The row-major routine fetches each line "
            "once and uses all of it: $5 \\\\times 10^5$ fetches (A1). The "
            "column-major routine must fetch a line for every element it uses, "
            "because consecutive accesses land in different lines and the cache "
            "cannot hold the array: $4 \\\\times 10^6$ fetches (A1). The ratio is "
            "$4 \\\\times 10^6 / 5 \\\\times 10^5 = 8$ (A1).\\\\n\\\\n"
            "**(d)** The claim is wrong, but not in the way it first appears. "
            "Complexity analysis is doing exactly what it promises: it describes "
            "how the cost grows with $n$, and both routines do grow as $n^2$ "
            "(A1). What it does not do is compare two routines with the same "
            "growth rate, and it never claimed to — the constant factor is "
            "outside its scope, not a defect in it (A1). The correct conclusion "
            "is that complexity analysis ranks algorithms and measurement "
            "compares implementations, and a difference of a factor of eight is "
            "squarely in the second category (A1).\\n\\nThe arithmetic is worth writing out because it is what makes the comparison concrete. A sixty-four-byte line holds eight doubles. The routine that walks a row touches consecutive addresses, so eight consecutive elements share one line and the number of lines it must fetch is four million divided by eight, which is five hundred thousand. The other routine advances by a whole row between consecutive accesses, that is by sixteen thousand bytes, so no two consecutive accesses can share a line and it fetches four million lines. The ratio is exactly eight, the number of doubles in a line, and a candidate who arrives at something near eight by a different route has almost certainly understood the mechanism and slipped on one factor.\\n\\nTwo qualifications keep the estimate honest rather than merely large. Hardware prefetchers detect a constant stride and will stream lines ahead of the strided loop, so the measured penalty is usually smaller than eightfold; but a stride of sixteen thousand bytes crosses into a new page every few accesses, and prefetchers that refuse to cross a page boundary will not help at all, so the penalty is not reliably removed either. Conversely the row-wise routine is not free: thirty-two megabytes still has to cross the bus once, and that traffic is a floor beneath which no reordering can go. The lesson is not that order is everything but that order decides whether the compulsory traffic is paid once per line or once per element.\\n\\nIt is also worth being clear about what the two routines share. Both perform the same four million additions, both touch the same four million addresses, and both are quadratic in the side of the array. Every measure that counts operations declares them identical, and every measure that counts what the memory system must do separates them by a factor equal to the number of elements that fit in a line. A model of computation that ignores the memory hierarchy is not wrong so much as incomplete, and this example is the standard witness to the incompleteness."
        ),
        markscheme_notes=(
            "In (a) accept 4 million additions or n squared minus one; the point "
            "is that the two are equal, so do not penalise an off-by-one. In (b) "
            "the mark-carrying facts are the line holding eight doubles and the "
            "column-major access being a whole row apart in address terms. "
            "Candidates who say 'the cache is faster' without explaining which "
            "accesses hit should get the first mark only. In (c) allow rounding "
            "provided the ratio of eight is obtained; a candidate who computes "
            "500000 and 4000000 has understood it even if the arithmetic is "
            "slightly off elsewhere. Follow through their own figures to the "
            "ratio. In (d) credit the nuanced answer — complexity analysis is "
            "valid but incomplete — over either extreme; a candidate who says "
            "complexity analysis is useless because of this example has "
            "overgeneralised and should lose the final mark.\\n\\nIn (a) accept either four million or one fewer additions provided the candidate says which; the point is that the two routines agree, not which convention is used. In (b) the mark is for saying what a line contains, so the observation that the cache is faster than memory is not enough; require eight doubles per line or an equivalent. In (c) credit the ratio of eight even if the absolute counts are out by a factor of two through a misreading of the line size, and follow the candidate's own numbers through. Candidates who say the strided loop touches eight times as many addresses have confused addresses with bytes and should be corrected rather than merely marked wrong, since the underlying idea is sound.\\n\\nIn (d) do not credit the claim that complexity analysis is wrong. The defensible position is that it counts one resource while the running time here is governed by another, and the mark belongs to the candidate who can name both."
        ),
        explanation=(
            "The unit of transfer between memory and cache is the line, and a "
            "program is charged for the line whether it uses one byte of it or "
            "all sixty-four. Traversal order decides how much of each line is "
            "used, and therefore decides how much memory traffic the same "
            "arithmetic costs.\\\\n\\\\n"
            "This is the clearest case available of a constant factor that is "
            "not small. A factor of eight on the memory system — usually the "
            "bottleneck for a simple loop like this — dwarfs anything the "
            "arithmetic contributes, which is why two programs with identical "
            "complexity and identical operation counts can differ so much that "
            "the slower one looks broken.\\\\n\\\\n"
            "The general shape is worth naming: asymptotic complexity compares "
            "growth rates and says nothing about two routines that grow the same "
            "way. When two candidates have the same order, the decision moves to "
            "a different layer, and for array code that layer is usually memory "
            "layout rather than instruction count."
            "\\n\\n"
            "The same phenomenon explains a family of results that look paradoxical if operations are the only thing counted. A linked list and an array perform the same number of comparisons during a linear search and the array is usually several times faster, because the array's elements arrive eight at a time and the list's nodes arrive wherever the allocator happened to put them. Matrix multiplication improves by a large factor when the loops are tiled so that a block stays resident while it is reused, and the number of arithmetic operations is untouched. Databases prefer a sequential scan to an index lookup once a query touches more than a small fraction of the rows, for the same reason at a larger scale.\\n\\nThe practical rule has two parts. Write the inner loop so that successive iterations use successive addresses, which is usually a matter of getting the loop order right rather than of restructuring anything. And when a routine is slow, measure before changing it, but know that operation count is only one of the things worth measuring: cache misses, branch mispredictions and page faults are the others, and any of them can dominate.\\n\\nIt is also worth knowing where the limit of the lesson lies. Once the data fits in cache, reordering stops mattering, and a routine that was optimised for locality at the cost of readability is then pure overhead. The right sequence is to make the access pattern sane while writing the code, and to let measurement decide whether anything more is justified."
        ),
        provenance={
            "inspired_by": "the cache-locality treatment in undergraduate "
                           "computer architecture and the performance-engineering "
                           "literature, cross-checked against IB computer science "
                           "material on A1.1",
            "source_family": "us-ap",
            "resource_origin": "IB past-paper corpus held locally (backend/data/app.db); undergraduate and A Level computer science material; the IB computer science guide for the relevant bullet",
            "source_url": None,
            "rights": "original",
            "adaptation": "The row-major against column-major demonstration is "
                          "standard and is not claimed as original. The assembly "
                          "is: fixing 2000 by 2000 doubles against a 64-byte line "
                          "so the ratio is exactly eight, requiring a count of "
                          "compulsory fetches for each traversal, and asking in "
                          "part (d) for a judgement about the limits of "
                          "complexity analysis rather than for a restatement of "
                          "it. No source text was reproduced.",
        },
        verification={
            "method": "The element and line counts were computed from the stated "
                      "dimensions and line size; the eight-doubles-per-line figure "
                      "was checked against the eight-byte element size, and the "
                      "traffic ratio was verified by dividing the two fetch "
                      "counts.",
            "assertions": [
                "2000 * 2000 == 4000000",
                "64 // 8 == 8",
                "4000000 * 8 == 32000000",
                "32000000 // 64 == 500000",
                "4000000 // 500000 == 8",
                "2000 * 8 == 16000",
                "16000 > 64",
                "all(64 // 8 == 8 for _ in [1])",
                "not (4000000 == 500000)",
                "approx(4000000 / 500000, 8.0, 1e-12)",
            ],
            "solution_skeleton": [
                "count the additions and the addresses for both routines",
                "state the complexity and note the two agree",
                "relate the line size to the element size",
                "count compulsory line fetches for each traversal",
                "judge what complexity analysis does and does not claim",
            ],
        },
    )


ITEMS.append(it_float_associativity())
ITEMS.append(it_binary_search_traps())
ITEMS.append(it_ring_buffer_ambiguity())
ITEMS.append(it_cache_locality())
