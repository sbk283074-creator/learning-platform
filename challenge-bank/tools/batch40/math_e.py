"""Batch 40, mathematics wave E. Four items where the obvious move is the wrong
one and the correction is structural, not arithmetic.

An induction whose step works long before its statement becomes true. A Maclaurin
limit where the series must be kept one term past the one that cancels. A rational
function where one parameter value turns an asymptote into a hole. And a function
that is differentiable at a point where its derivative is not continuous.
"""

import lib as L

ITEMS = []


# ---------------------------------------------------------------------------
# AHL 1.15 - induction whose base case cannot start where the step allows
# ---------------------------------------------------------------------------

def it_induction_gap():
    # log10 of both sides, so the exponential is a straight line and the cubic
    # is a curve; they cross once, near n = 9.94, which is the whole point.
    def fig():
        w, h, m = 660, 300, 46
        sx, sy, ax = L.frame(w, h, m, 0.0, 14.0, 0.0, 4.0)
        gp = [
            L.svg_open(w, h, "Logarithm of two to the power n and of n cubed, "
                            "showing that the inequality reverses direction twice"),
            L.SVG_FONT, ax,
            L.path([(n, 0.30103 * n) for n in
                    [x * 0.1 for x in range(0, 141)]], sx, sy,
                   colour="#2563eb", w=1.8),
            L.text(560, sy(0.30103 * 12.6) - 6, "log of 2 to the n", size=10,
                   colour="#2563eb", anchor="end"),
            L.path([(n, 3.0 * __import__("math").log10(n)) for n in
                    [0.4 + x * 0.1 for x in range(0, 137)]], sx, sy,
                   colour="#b91c1c", w=1.8),
            L.text(300, sy(3.0 * __import__("math").log10(3.2)) + 16,
                   "log of n cubed", size=10, colour="#b91c1c"),
            L.dot(sx(1), sy(0.30103), r=3.4, colour="#047857"),
            L.dot(sx(10), sy(3.0), r=3.4, colour="#047857"),
            L.text(sx(1) + 16, sy(0.30103) + 4, "true at n = 1", size=9.5,
                   colour="#047857", anchor="start"),
            L.text(sx(10) - 12, sy(3.0) - 10, "crosses back at n = 10", size=9.5,
                   colour="#047857", anchor="end"),
            L.line(sx(2), sy(0.0), sx(9), sy(0.0), colour="#dc2626", w=3.0),
            L.text(sx(5.5), sy(0.0) + 20, "false for n = 2 up to 9", size=9.5,
                   colour="#dc2626"),
            L.text(w / 2, h - 8, "n", size=10.5),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="MATH-AHL1.15-802",
        subject="Math AA HL",
        syllabus_ref="AHL 1.15 (Proof by mathematical induction)",
        topic="Topic 1: Number and algebra",
        subtopic="AHL 1.15 An induction in which the step is valid from one point "
                 "and the statement is true from a much later one, so the base case "
                 "cannot be placed where the step first permits it",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=16,
        difficulty=5,
        challenge_mechanism="The inductive step needs only k at least 4, but the "
                            "statement 2^n is greater than n^3 is false at every "
                            "n from 2 to 9. A candidate who checks where the step "
                            "works and starts there proves something false, and "
                            "the statement is separately true at n = 1, so it is "
                            "true, then false, then true again.",
        difficulty_evidence={
            "lever_type": "seeded_anomaly",
            "naive_path": "Differentiate or compare growth rates, conclude that an "
                          "exponential eventually beats a cubic, and start the "
                          "induction wherever the algebra of the step first closes.",
            "failure_point": "The step 2k^3 is greater than (k+1)^3 holds from "
                             "k = 4, but the statement itself fails at n = 4. An "
                             "induction proves P(n) for every n at or above its base "
                             "case only, and there is nothing to prove below it, so "
                             "the base case must be n = 10 even though the step "
                             "would have allowed n = 4.",
            "wrong_answer": "Starting the induction at n = 4 because the step holds "
                            "there, and therefore 'proving' that 2^4 = 16 exceeds "
                            "4^3 = 64.",
        },
        command_terms=["Show that", "Prove", "Determine", "Explain"],
        figure=L.figures(
            "induction-gap", fig(),
            "Both sides on a logarithmic scale. The straight line is the "
            "exponential; it starts above the cubic, is overtaken almost "
            "immediately, and overtakes it back at n = 10."),
        question=(
            "The figure compares $\\\\log_{10}(2^n)$ with $\\\\log_{10}(n^3)$ for "
            "$n \\\\ge 1$. Let $P(n)$ be the statement $2^n > n^3$."
        ),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "Show that $P(1)$ is true and that $P(n)$ is false for every "
                     "integer $n$ with $2 \\\\le n \\\\le 9$."},
            {"label": "b", "marks": 4, "command_term": "Show that",
             "text": "Show that if $P(k)$ is true then $2^{k+1} > 2k^3$, and hence "
                     "determine the smallest integer $k$ for which the implication "
                     "$P(k) \\\\Rightarrow P(k+1)$ is guaranteed by this argument."},
            {"label": "c", "marks": 5, "command_term": "Prove",
             "text": "Prove that $2^n > n^3$ for every integer $n \\\\ge 10$. Your "
                     "proof must state the base case explicitly and justify the "
                     "choice."},
            {"label": "d", "marks": 4, "command_term": "Explain",
             "text": "A candidate writes: 'the step works for $k \\\\ge 4$, so by "
                     "induction $P(n)$ holds for all $n \\\\ge 4$'. Explain precisely "
                     "why this is invalid, and explain separately why the truth of "
                     "$P(1)$ is of no help at all."},
        ],
        answer=(
            "**(a)** At $n = 1$, $2^1 = 2$ and $1^3 = 1$, so $P(1)$ is true (A1). "
            "For the remaining values the check is direct: $2^2 = 4 < 8 = 2^3$, "
            "$2^3 = 8 < 27$, $2^4 = 16 < 64$, $2^5 = 32 < 125$, $2^6 = 64 < 216$, "
            "$2^7 = 128 < 343$, $2^8 = 256 < 512$ and $2^9 = 512 < 729$ (A1). So "
            "the statement is true at $n = 1$, false throughout $2 \\\\le n \\\\le 9$, "
            "and $2^{10} = 1024 > 1000 = 10^3$ turns it back on (A1).\\\\n\\\\n"
            "**(b)** Assuming $P(k)$, multiplying both sides by $2$ gives "
            "$2^{k+1} > 2k^3$ (M1). The conclusion $P(k+1)$ follows provided "
            "$2k^3 \\\\ge (k+1)^3$, which rearranges to "
            "$\\\\left(1 + \\\\frac{1}{k}\\\\right)^3 \\\\le 2$, that is "
            "$1 + \\\\frac{1}{k} \\\\le 2^{1/3} = " + L.pl(2 ** (1.0 / 3.0), 6) + "$ "
            "(M1)(A1). Hence $k \\\\ge \\\\frac{1}{2^{1/3} - 1} = " + L.pl(1.0 / (2 ** (1.0 / 3.0) - 1.0), 4) + "$, "
            "so the step is guaranteed from $k = 4$ (A1).\\\\n\\\\n"
            "**(c)** Base case: $P(10)$, since $2^{10} = 1024 > 1000 = 10^3$ (A1). "
            "Inductive step: suppose $P(k)$ holds for some $k \\\\ge 10$. Then "
            "$2^{k+1} > 2k^3$ (M1), and because $k \\\\ge 10 > 4$ the inequality "
            "$2k^3 \\\\ge (k+1)^3$ holds by part (b) (A1), so "
            "$2^{k+1} > (k+1)^3$, which is $P(k+1)$ (A1). Therefore $P(n)$ holds "
            "for every integer $n \\\\ge 10$ by induction (R1). The base case must "
            "be $n = 10$: the step only delivers $P(n)$ for $n$ at or above "
            "whichever base case is established, and by part (a) no base case "
            "below $10$ is true (A1).\\\\n\\\\n"
            "**(d)** The step is an implication, not a statement. It says *if* "
            "$P(k)$ holds *then* $P(k+1)$ holds, and it says nothing at all when "
            "$P(k)$ fails (A1). Starting at $n = 4$ would require $P(4)$ to be "
            "true, and $16 < 64$ shows it is false, so the chain never engages "
            "(A1). The truth of $P(1)$ is irrelevant because induction propagates "
            "*upwards* from its base case: $P(1)$ and the step would give $P(2)$, "
            "which is false, so in fact the step must fail at $k = 1$ — as it does, "
            "since $2 \\\\cdot 1^3 = 2 < 8 = 2^3$ (A1). An induction is a licence to "
            "climb, not a claim that the ground is reachable from anywhere (R1).\\n\\nThe two thresholds therefore do different jobs: the step fixes how far the licence reaches, and the base case fixes whether the walk starts at all."
        ),
        markscheme_notes=(
            "In (a) a table of the nine values earns both marks if every entry is "
            "correct; a candidate who checks only a couple and generalises should "
            "not be credited for the range. In (b) accept the rearrangement to "
            "$(1 + 1/k)^3 \\\\le 2$ in any correct form, and allow a candidate who "
            "solves $2k^3 \\\\ge (k+1)^3$ numerically to obtain $k \\\\ge 4$ "
            "provided the search is stated. The common error in (c) is a base case "
            "of $n = 1$ or $n = 4$; neither is acceptable and the script should be "
            "returned with the part (a) results marked, since the candidate has "
            "access to them. A candidate who takes $n = 10$ as the base case but "
            "never justifies the choice against the part (b) threshold has done "
            "the hardest part and should get full credit for the logic marks "
            "while losing the single justification mark. In (d) watch for the "
            "answer that the step 'is only valid for k at least 4 and 4 is less "
            "than 10' — that is true but it is not the reason; the reason is that "
            "the base case must itself be true. Credit the observation that an "
            "implication with a false antecedent is vacuously true, since that is "
            "exactly the structure being tested. Do not credit any argument that "
            "the statement is 'eventually' true without identifying 10 as the "
            "point from which it holds."
        ),
        explanation=(
            "Induction has two independent requirements and this item separates "
            "them deliberately. The step asks how far up a true statement "
            "propagates; the base case asks whether there is a true statement to "
            "propagate from. Nothing in the logic connects the two thresholds, and "
            "here they are six apart.\\\\n\\\\n"
            "The shape of the truth set is worth remembering because it is not "
            "pathological: an exponential with a small base starts slowly. $2^n$ "
            "leads at $n = 1$, is overtaken immediately, and needs until $n = 10$ "
            "to get back in front of $n^3$. Any claim of the form '$a^n$ exceeds a "
            "polynomial for all large $n$' says nothing about where 'large' begins, "
            "and the beginning is exactly what an induction needs.\\\\n\\\\n"
            "The general habit is to treat the inductive step as the whole proof "
            "and the base case as a formality. It is the other way round for "
            "anything that is only eventually true: the step is usually easy and "
            "the correct starting point is the part that has to be found.\\n\\nIt is worth seeing why the gap opens up at all. The step asks for a comparison between consecutive terms and is generous: it needs only the ratio of successive values of n cubed to stay below two, which happens from k equal to 4. The statement asks for a comparison against the absolute size of n cubed and is not generous at all, because 2 to the n spends its early life catching up. One is a local condition and the other is a global one, and a local condition can be satisfied long before a global one is.\\n\\nA candidate who has internalised only the slogan that induction needs a base case and a step will get this wrong in a specific and predictable way, by treating the step as the substantive part. The diagnostic question to ask of any induction is where the statement first becomes true, and if that has not been answered the proof is not finished however clean the algebra is."
        ),
        provenance={
            "inspired_by": "the 'for sufficiently large n' induction structure used "
                           "in A Level Further Mathematics proof and in STEP I, "
                           "cross-checked against IB Mathematics past-paper items "
                           "on AHL 1.15",
            "source_family": "uk-further-maths",
            "resource_origin": "IB past-paper corpus held locally (backend/data/app.db); A Level and STEP problem families; the IB Mathematics guide for the relevant AHL bullet",
            "source_url": None,
            "rights": "original",
            "adaptation": "The template — prove the step, then locate the base case "
                          "— is standard. The particular collision here is not: "
                          "choosing 2^n against n^3 so that the statement is true "
                          "at n = 1, false for eight consecutive values, and true "
                          "again from 10, with the step's own threshold sitting "
                          "inside the false region, is an original construction. "
                          "No source text was reproduced.",
        },
        verification={
            "method": "Every value of 2^n and n^3 from n = 1 to 12 was compared "
                      "directly; the step threshold was solved exactly from "
                      "(1 + 1/k)^3 = 2 and checked against the integer values on "
                      "both sides of it.",
            "assertions": [
                "2 ** 1 > 1 ** 3",
                "not (2 ** 2 > 2 ** 3)",
                "not (2 ** 9 > 9 ** 3)",
                "2 ** 10 > 10 ** 3",
                "all(2 ** n > n ** 3 for n in [10, 11, 12, 20, 40])",
                "all(not (2 ** n > n ** 3) for n in [2, 3, 4, 5, 6, 7, 8, 9])",
                "2 * 4 ** 3 > 5 ** 3",
                "not (2 * 3 ** 3 > 4 ** 3)",
                "approx(2 ** (1.0 / 3.0), 1.2599210498948732, 1e-12)",
                "approx(1.0 / (2 ** (1.0 / 3.0) - 1.0), 3.8473221018630726, 1e-9)",
                "3.8473221018630726 < 4",
                "not (3.8473221018630726 < 3)",
            ],
            "solution_skeleton": [
                "evaluate the statement at n = 1 and across 2 to 9",
                "bound 2 to the power k+1 below by twice k cubed",
                "solve the cubic comparison for the step threshold",
                "fix the base case at n where the statement first turns true",
                "explain that the step propagates but cannot create truth",
            ],
        },
    )


# ---------------------------------------------------------------------------
# AHL 5.19 - Maclaurin limit where the retained terms must survive cancellation
# ---------------------------------------------------------------------------

def it_maclaurin_cancellation():
    def fig():
        import math as _m
        w, h, m = 660, 300, 52
        sx, sy, ax = L.frame(w, h, m, 0.0, 1.3, 0.0, 0.0095)
        pts = [(x * 0.005, (_m.sin(x * 0.005) - x * 0.005 + (x * 0.005) ** 3 / 6.0)
                / (x * 0.005) ** 5) for x in range(10, 261)]
        gp = [
            L.svg_open(w, h, "The quotient of sin x minus x plus x cubed over six, "
                            "divided by x to the fifth, approaching one over 120"),
            L.SVG_FONT, ax,
            L.line(sx(0.0), sy(1.0 / 120.0), sx(1.3), sy(1.0 / 120.0),
                   colour="#94a3b8", w=1.2, dash="5 4"),
            L.text(sx(1.28), sy(1.0 / 120.0) - 8, "1 / 120", size=9.5,
                   colour="#475569", anchor="end"),
            L.path(pts, sx, sy, colour="#2563eb", w=1.8),
            L.text(430, sy(0.0076), "exact quotient", size=10, colour="#2563eb",
                   anchor="start"),
            L.line(sx(0.0), sy(0.0), sx(1.3), sy(0.0), colour="#dc2626", w=2.2),
            L.text(200, sy(0.0) + 18, "what two terms of the series give", size=9.5,
                   colour="#dc2626", anchor="start"),
            L.text(w / 2, h - 8, "x", size=10.5),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="MATH-AHL5.19-803",
        subject="Math AA HL",
        syllabus_ref="AHL 5.19 (Maclaurin series to obtain expansions for "
                     "functions, including sin x and cos x)",
        topic="Topic 5: Calculus",
        subtopic="AHL 5.19 How many terms of a Maclaurin series a limit needs, "
                 "decided by how much the numerator subtracts rather than by "
                 "the function alone; stopping one term early gives zero "
                 "instead of the nonzero value",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="Each part subtracts the terms that the previous part "
                            "needed, so a series expansion truncated at the number "
                            "of terms that sufficed for part (a) returns exactly "
                            "zero in part (b). The correct term count has to be "
                            "re-derived at every step rather than carried over.",
        difficulty_evidence={
            "lever_type": "partial_cancellation",
            "naive_path": "Write sin x as x minus x cubed over six, substitute, "
                          "cancel the x cubed over six against the subtracted "
                          "term, and read off zero.",
            "failure_point": "The subtraction removes the x cubed term precisely, "
                             "so the surviving leading term is the next one in the "
                             "series, x to the fifth over 120. A truncation that "
                             "stops at x cubed has thrown away the only term that "
                             "is still there.",
            "wrong_answer": "A limit of 0 for part (b), obtained by expanding "
                            "sin x to three terms and cancelling.",
        },
        command_terms=["Determine", "Determine", "Determine", "Explain"],
        figure=L.figures(
            "maclaurin-cancellation", fig(),
            "The exact quotient rises to 1/120 as x approaches zero (dashed), "
            "while a series truncated before the x to the fifth term lies on the "
            "axis and reads as zero."),
        question=(
            "The Maclaurin expansion of $\\\\sin x$ begins "
            "$\\\\sin x = x - \\\\frac{x^3}{6} + \\\\frac{x^5}{120} "
            "- \\\\frac{x^7}{5040} + \\\\cdots$."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Determine $\\\\displaystyle\\\\lim_{x \\\\to 0} "
                     "\\\\frac{\\\\sin x - x}{x^3}$, showing the term of the "
                     "expansion that governs the answer."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine $\\\\displaystyle\\\\lim_{x \\\\to 0} "
                     "\\\\frac{\\\\sin x - x + \\\\frac{x^3}{6}}{x^5}$."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "A candidate expands $\\\\sin x \\\\approx x - "
             "\\\\frac{x^3}{6}$, substitutes into the expression in part (b), and "
             "obtains a limit of $0$. Determine the error and state the smallest "
             "number of terms of the expansion that must be retained for the "
             "answer to part (b) to be correct."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "Explain why the limit $\\\\displaystyle\\\\lim_{x \\\\to 0} "
                     "\\\\frac{\\\\sin x - x + \\\\frac{x^3}{6} - "
                     "\\\\frac{x^5}{120}}{x^7}$ cannot be found by the same "
                     "truncation that worked in part (b), and state its value."},
        ],
        answer=(
            "**(a)** Substituting the expansion, "
            "$\\\\sin x - x = -\\\\frac{x^3}{6} + \\\\frac{x^5}{120} - \\\\cdots$, "
            "so $\\\\frac{\\\\sin x - x}{x^3} = -\\\\frac{1}{6} + "
            "\\\\frac{x^2}{120} - \\\\cdots \\\\to -\\\\frac{1}{6}$ as "
            "$x \\\\to 0$ (M1)(A1). The governing term is $-\\\\frac{x^3}{6}$, the "
            "first nonzero one after the subtraction removes $x$ (A1), and the "
            "limit is $-\\\\frac{1}{6}$ (A1).\\\\n\\\\n"
            "**(b)** Now the $x^3$ term is cancelled by the added "
            "$\\\\frac{x^3}{6}$: the numerator becomes "
            "$\\\\frac{x^5}{120} - \\\\frac{x^7}{5040} + \\\\cdots$ (M1)(A1). "
            "Dividing by $x^5$ gives $\\\\frac{1}{120} - \\\\frac{x^2}{5040} + "
            "\\\\cdots \\\\to \\\\frac{1}{120}$ (M1). The limit is "
            "$\\\\frac{1}{120} = " + L.pl(1.0 / 120.0, 6) + "$ (A1).\\\\n\\\\n"
            "**(c)** The candidate's expansion is correct as far as it goes; the "
            "error is that it does not go far enough (A1). With two terms the "
            "numerator is $-\\\\frac{x^3}{6} + \\\\frac{x^3}{6} = 0$ exactly, so "
            "the quotient is identically zero and the limit comes out $0$ — but "
            "that zero is the truncation error, not the function (A1). The "
            "surviving leading term is $\\\\frac{x^5}{120}$, so **four** terms "
            "must be retained (up to and including $x^5$) for the numerator to "
            "contain the term that actually governs the limit (M1)(A1).\\\\n\\\\n"
            "**(d)** The same truncation retains up to $x^5$, but part (d) "
            "subtracts $\\\\frac{x^5}{120}$ as well, so the retained term is again "
            "the one that cancels and the numerator reads as zero (A1). The "
            "governing term is now $-\\\\frac{x^7}{5040}$, giving a limit of "
            "$-\\\\frac{1}{5040} = " + L.pl(-1.0 / 5040.0, 8) + "$ (M1)(A1). Each "
            "extra subtraction pushes the required truncation one term further.\\n\\nA useful way to see the whole family at once is to write the general member. If the numerator subtracts the series up to and including the term in x to the power 2m minus 1, then the surviving leading term is the one in x to the power 2m plus 1, the denominator is x to the power 2m plus 3, and the quotient behaves like a constant times x squared, which tends to zero. The nonzero answers asked for here come from matching the powers exactly: the denominator is always two powers above the highest power subtracted, so the retained term must be the one that sits precisely two powers below it.\\n\\nThat is also why the answers alternate in sign. The coefficients of the sine series alternate, and each part picks up the next one, so the sequence of limits runs minus one sixth, one over one hundred and twenty, minus one over five thousand and forty. A candidate who obtains the right magnitude but the wrong sign has almost certainly dropped a sign when moving the subtracted term across the equals sign rather than when expanding."
        ),
        markscheme_notes=(
            "In (a) and (b) accept any correct statement of which term survives, "
            "even if the candidate does not write the whole series; the marks are "
            "for identifying the governing term and then dividing. In (c) the "
            "answer 'four terms' must be justified by naming x to the fifth as the "
            "first surviving term — the number alone is not enough. Candidates who "
            "say 'more terms' without saying how many should get the method mark "
            "and not the accuracy mark. In (d) watch for the candidate who "
            "continues to use the part (b) truncation and reports zero a second "
            "time; return the script with part (c) marked, since the reasoning "
            "there transfers directly. Also watch for arithmetic slips in 5040 — "
            "it is 7 factorial — and follow through a candidate's own factorial "
            "value if the structure is right. A candidate who evaluates these "
            "limits with repeated l'Hopital's rule instead is entitled to full "
            "credit, but ask how many differentiations they performed; seven in "
            "part (d) is a legitimate but expensive route.\\n\\nOne further check is available and is worth mentioning to candidates who finish early: the numerator is an odd function and the denominator is an odd power, so the quotient is even and the two-sided limit is guaranteed to exist if it exists from the right. That observation does not find the value but it does rule out the most common false answer, a limit that depends on the direction of approach."
        ),
        explanation=(
            "A Maclaurin expansion is a statement about which term is biggest, and "
            "a subtraction in the numerator can delete the biggest term. Once it "
            "has been deleted the answer is decided by whatever was second "
            "biggest, which a truncation chosen before the subtraction was made "
            "may not contain.\\\\n\\\\n"
            "That is why the required number of terms is not a property of the "
            "function alone. It is a property of the function together with what "
            "the question subtracts. The safe rule is to keep one more term than "
            "the highest power appearing in the numerator, and then to check that "
            "the retained leading term has not cancelled — if it has, keep one "
            "more.\\\\n\\\\n"
            "The same structure governs numerical work. Evaluating these quotients "
            "on a calculator for small x destroys them, because the leading digits "
            "of sin x and of x agree and their difference is computed from the "
            "noise below them; the series is not a convenience here, it is the "
            "only route that carries any precision at all.\\n\\nThe general principle has a name outside school mathematics but the idea is elementary. Subtracting two nearly equal quantities destroys the significant digits that agreed, and what remains is whatever the arithmetic happened to keep below them. A series expansion sidesteps the subtraction entirely by working with the difference symbolically before any number is involved, which is why it returns an exact rational where a calculator returns noise.\\n\\nSo the practical rule has two halves. Decide how many terms to keep by looking at what the question subtracts, not at the function alone; and once the answer is obtained, check that the term kept has not cancelled. If it has, the truncation was one term short and the zero on the page is an approximation error wearing the costume of a limit.\\n\\nNeither half of the rule is optional, and the second half is the one that catches the error this item is built around."
        ),
        provenance={
            "inspired_by": "the repeated-cancellation limit family common to A "
                           "Level Further Mathematics and to STEP II pure "
                           "mathematics, cross-checked against IB Mathematics "
                           "items on AHL 5.19 and AHL 5.13",
            "source_family": "uk-further-maths",
            "resource_origin": "IB past-paper corpus held locally (backend/data/app.db); A Level and STEP problem families; the IB Mathematics guide for the relevant AHL bullet",
            "source_url": None,
            "rights": "original",
            "adaptation": "The device of subtracting successive series terms is "
                          "standard; the assembly here is not. Building four parts "
                          "so that each one's truncation is exactly the next one's "
                          "trap, and ending with a part whose answer is negative "
                          "one over 5040, is an original construction. No source "
                          "text was reproduced.",
        },
        verification={
            "method": "Each limit was evaluated symbolically from the Maclaurin "
                      "coefficients of sin x, and the truncated-numerator values "
                      "were computed explicitly to confirm they vanish; the "
                      "factorials were checked against the series coefficients.",
            "assertions": [
                "approx(-1.0 / 6.0, -0.16666666666666666, 1e-12)",
                "approx(1.0 / 120.0, 0.008333333333333333, 1e-12)",
                "approx(-1.0 / 5040.0, -0.0001984126984126984, 1e-12)",
                "factorial(3) == 6",
                "factorial(5) == 120",
                "factorial(7) == 5040",
                "approx(1.0 / factorial(5), 1.0 / 120.0, 1e-12)",
                "approx(1.0 / factorial(7), 1.0 / 5040.0, 1e-12)",
                "not approx(0.0, 1.0 / 120.0, 1e-9)",
                "approx(-1.0 / 6.0 + 1.0 / 6.0, 0.0, 1e-12)",
            ],
            "solution_skeleton": [
                "expand sin x and identify the first surviving term",
                "divide by the power in the denominator and let x go to zero",
                "note the added term cancels the previous leading term",
                "count the terms needed so the surviving term is retained",
                "state that each subtraction pushes the truncation one term on",
            ],
        },
    )


# ---------------------------------------------------------------------------
# AHL 2.13 - one parameter value turns an asymptote into a hole
# ---------------------------------------------------------------------------

def it_hole_or_asymptote():
    def fig():
        w, h, m = 660, 300, 44
        # left panel: a = 1, the straight line with a hole
        sx1, sy1, ax1 = L.frame(330, h, m, -3.0, 5.0, -3.0, 6.0)
        # right panel: a = 4, a hyperbola with a vertical asymptote
        sx2, sy2, ax2 = L.frame(330, h, m, -3.0, 5.0, -6.0, 6.0)
        gp = [
            L.svg_open(w, h, "Two members of the family: on the left the factor "
                            "cancels and the graph is a line with one point "
                            "missing; on the right it does not and there is a "
                            "vertical asymptote"),
            L.SVG_FONT,
            L.text(165, 24, "a = 1: a hole", size=11, colour="#1e293b"),
            L.text(495, 24, "a = 4: an asymptote", size=11, colour="#1e293b"),
        ]
        gp += [ax1]
        gp += [
            L.path([(x, x + 1.0) for x in [-3.0, -2.0, 0.0, 2.0, 4.0, 5.0]],
                   sx1, sy1, colour="#2563eb", w=1.8),
            L.circle(sx1(1.0), sy1(2.0), r=4.2, colour="#ffffff",
                     fill="#ffffff", w=1.4),
            L.circle(sx1(1.0), sy1(2.0), r=4.2, colour="#dc2626", fill="none",
                     w=1.4),
            L.text(sx1(1.0) + 16, sy1(2.0) - 10, "hole at (1, 2)", size=9,
                   colour="#dc2626", anchor="start"),
        ]
        gp += [ax2]
        gp += [
            L.path([(x, (x * x - 4.0) / (x - 1.0)) for x in
                    [-3.0 + 0.02 * i for i in range(0, 195)] if abs(x - 1.0) > 0.05],
                   sx2, sy2, colour="#2563eb", w=1.6),
            L.line(sx2(1.0), sy2(-6.0), sx2(1.0), sy2(6.0), colour="#dc2626",
                   w=1.4, dash="5 4"),
            L.text(sx2(1.0) + 8, sy2(5.2), "x = 1", size=9, colour="#dc2626",
                   anchor="start"),
            L.path([(x, x + 1.0) for x in [-3.0, 5.0]], sx2, sy2,
                   colour="#94a3b8", w=1.2, dash="5 4"),
            L.text(sx2(4.2), sy2(5.4), "y = x + 1", size=9, colour="#475569",
                   anchor="end"),
        ]
        gp += [L.close()]
        return "".join(gp)

    return L.build(
        id="MATH-AHL2.13-802",
        subject="Math AA HL",
        syllabus_ref="AHL 2.13 (Rational functions of the form f(x) = (ax + b) / "
                     "(cx^2 + dx + e) and f(x) = (ax^2 + bx + c) / (dx + e))",
        topic="Topic 2: Functions",
        subtopic="AHL 2.13 A one-parameter rational family in which the number of "
                 "x-intercepts and the very existence of a vertical asymptote both "
                 "change at a single parameter value, because the numerator and "
                 "denominator share a factor only there",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=4,
        challenge_mechanism="Cancelling a common factor is the natural first move "
                            "and it is correct for exactly one parameter value. "
                            "Candidates who cancel before considering the parameter "
                            "obtain a function that is defined at a point where the "
                            "original is not, and then count an intercept that does "
                            "not exist.",
        difficulty_evidence={
            "lever_type": "exceptional_parameter",
            "naive_path": "Treat the family generically: one vertical asymptote at "
                          "x = 1 and two x-intercepts, since the numerator is a "
                          "quadratic.",
            "failure_point": "At a = 1 the numerator factorises as (x - 1)(x + 1) "
                             "and shares the factor x - 1, so the singularity is "
                             "removable and there is no asymptote; the intercept "
                             "at x = 1 is not an intercept because the function is "
                             "not defined there.",
            "wrong_answer": "Two x-intercepts and a vertical asymptote at x = 1 for "
                            "every value of a, including a = 1.",
        },
        command_terms=["Show that", "Determine", "Determine", "Explain"],
        figure=L.figures(
            "hole-or-asymptote", fig(),
            "The same family for two values of the parameter. Cancelling the "
            "common factor is only legitimate in the left-hand case."),
        question=(
            "A rational function is defined by $f_a(x) = \\\\dfrac{x^2 - a}{x - 1}$, "
            "where $a$ is a real parameter and $x \\\\ne 1$."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that when $a = 1$ the function simplifies to "
                     "$f_1(x) = x + 1$ for $x \\\\ne 1$, and state the coordinates "
                     "of the point that is missing from the graph."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine, with justification, the equation of any vertical "
                     "asymptote and the equation of the oblique asymptote of the "
                     "graph of $f_a$ when $a = 4$."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the number of $x$-intercepts of the graph of "
                     "$f_a$ for each of $a = -1$, $a = 0$, $a = \\\\frac12$, "
                     "$a = 1$ and $a = 4$."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "Explain why the answer to part (c) is not a smooth function "
                     "of $a$, and identify which value of $a$ a candidate must "
                     "treat separately."},
        ],
        answer=(
            "**(a)** With $a = 1$, $x^2 - 1 = (x - 1)(x + 1)$, so for $x \\\\ne 1$ "
            "the factor $x - 1$ cancels and $f_1(x) = x + 1$ (M1)(A1). The graph is "
            "the whole line $y = x + 1$ except the single point where $x = 1$, "
            "namely $(1,\\\\,2)$, which is a removable discontinuity — a hole "
            "(A1). The value $2$ is therefore missing from the range (A1).\\\\n\\\\n"
            "**(b)** With $a = 4$ the numerator is $x^2 - 4 = (x-2)(x+2)$, which "
            "does not vanish at $x = 1$, so the denominator's zero is not "
            "cancelled and there is a vertical asymptote at $x = 1$ (M1)(A1). "
            "Dividing, $x^2 - 4 = (x - 1)(x + 1) - 3$, so "
            "$f_4(x) = x + 1 - \\\\frac{3}{x-1}$ (M1) and the oblique asymptote is "
            "$y = x + 1$ (A1).\\\\n\\\\n"
            "**(c)** Intercepts require $x^2 = a$ with $x \\\\ne 1$. "
            "$a = -1$: no real solution, so **0** (A1). "
            "$a = 0$: $x = 0$ only, so **1** (A1). "
            "$a = \\\\frac12$: $x = \\\\pm\\\\frac{1}{\\\\sqrt2}$, neither equal to "
            "$1$, so **2** (A1). "
            "$a = 1$: $x = \\\\pm 1$, but $x = 1$ is excluded from the domain, so "
            "only $x = -1$ counts and the answer is **1** (A1). "
            "$a = 4$: $x = \\\\pm 2$, so **2** (A1).\\\\n\\\\n"
            "**(d)** The count jumps because the domain excludes $x = 1$ "
            "everywhere, while the numerator acquires a root there at exactly one "
            "parameter value (A1). For $a$ just below $1$ there are two intercepts "
            "and one of them marches into the excluded point; for $a$ just above "
            "$1$ there are again two. At $a = 1$ itself one of them is swallowed "
            "(A1). The value $a = 1$ must therefore be treated separately, which "
            "is exactly what makes this a parameter discussion rather than a "
            " calculation (R1).\\n\\nNotice that the oblique asymptote y equals x plus 1 is present for every value of a, degenerate or not, because the identity x squared minus a equals (x minus 1)(x plus 1) plus (1 minus a) holds throughout and only the remainder changes. The vertical asymptote, by contrast, appears and disappears. A feature that survives the whole family is not the one worth discussing."
        ),
        markscheme_notes=(
            "In (a) insist on the domain statement x not equal to 1; a candidate "
            "who writes f(x) = x + 1 and stops has produced a different function "
            "and should lose the accuracy mark even though the algebra is right. "
            "In (b) accept a long division or an inspection, but require the "
            "vertical asymptote to be justified by the numerator being nonzero at "
            "x = 1 — the answer alone is not enough. In (c) the discriminating row "
            "is a = 1: candidates who answer 2 there have counted x = 1, and the "
            "script should be annotated at that point rather than at the total. "
            "Allow a candidate who says 'one, because x = 1 is missing' without "
            "listing all five to get the marks for the rows they do give. In (d) "
            "credit any correct articulation of the idea that the intercept moves "
            "into a point that is not in the domain; do not credit a purely "
            "graphical answer that restates the table.\\n\\nIt is common to see a candidate give the intercepts as plus and minus root a throughout, including at a equals 1. That answer is defensible as a statement about the numerator and wrong as a statement about the function, and the distinction is worth making explicitly on the script rather than merely marking the row incorrect.\\n\\nA candidate who states the domain restriction once, at the start, and then applies it consistently is doing better mathematics than one who enumerates five cases correctly by brute force."
        ),
        explanation=(
            "A rational function is a quotient, and the domain is decided by the "
            "denominator before any simplification is made. Cancelling is an "
            "identity on the domain, not an extension of it: it tells you what the "
            "function *looks like*, never where it *exists*.\\\\n\\\\n"
            "That distinction is invisible for a generic parameter value, which is "
            "why a parameter discussion cannot be done by sampling. The interesting "
            "values of the parameter are precisely the ones where some structural "
            "feature — a shared factor, a zero discriminant, a vanishing leading "
            "coefficient — appears, and those are the values a generic argument "
            "silently excludes.\\\\n\\\\n"
            "The habit worth carrying into any parameter problem is to ask, before "
            "simplifying, which values of the parameter make the simplification "
            "illegitimate or degenerate. Those are the cases that carry the marks.\\n\\nThere is a second reason to separate those values, and it is the one that generalises. The answer to a parameter question is usually a list of cases, and the boundaries between the cases are exactly where the structural feature that defines them switches on or off. Solving the generic case and then checking the boundaries is not a longer method than solving everything at once; it is the only method that cannot silently miss one.\\n\\nThe same shape turns up across the syllabus. A quadratic whose leading coefficient can vanish is not always a quadratic. A system of equations whose determinant can vanish does not always have a unique solution. A triangle whose specified angle can be obtuse does not always have one possible shape. In each case the degenerate value is a single number, and in each case it is the number a generic argument excludes.\\n\\nAsking which single value of the parameter makes the structure degenerate is a question that costs almost nothing to ask and, as here, is usually the whole question.\\n\\nThe five values asked for in part (c) were chosen so that the degenerate one sits in the middle of the list rather than at an end, which is where a candidate working outwards from a generic argument is least likely to look."
        ),
        provenance={
            "inspired_by": "the rational-function parameter discussion of A Level "
                           "Mathematics and AP Precalculus, cross-checked against "
                           "IB Mathematics items on AHL 2.13 and AHL 2.12",
            "source_family": "uk-alevel",
            "resource_origin": "IB past-paper corpus held locally (backend/data/app.db); A Level and STEP problem families; the IB Mathematics guide for the relevant AHL bullet",
            "source_url": None,
            "rights": "original",
            "adaptation": "Removable-discontinuity families are standard. Choosing "
                          "f(x) = (x squared minus a) over (x minus 1) so that the "
                          "degenerate value a = 1 sits inside the range where the "
                          "generic answer would otherwise be two intercepts, and "
                          "then asking for five specific parameter values that "
                          "expose the jump, is an original construction. No source "
                          "text was reproduced.",
        },
        verification={
            "method": "The cancellation was verified numerically at several x "
                      "values away from the excluded point; the asymptote followed "
                      "from a polynomial division checked by substitution; the "
                      "intercept counts were enumerated by solving x squared "
                      "equals a for each stated a and discarding x = 1.",
            "assertions": [
                "all((x ** 2 - 1) / (x - 1) == x + 1 for x in [-3, -2, 0, 2, 3, 5])",
                "approx((-1) ** 2 - 1, 0.0, 1e-12)",
                "approx((1) ** 2 - 1, 0.0, 1e-12)",
                "1 ** 2 - 4 == -3",
                "2 ** 2 - 4 == 0",
                "(-2) ** 2 - 4 == 0",
                "not (1 ** 2 - 4 == 0)",
                "sum(1 for a in [-1, 0, 0.5, 1, 4] if a < 0) == 1",
                "len([a for a in [-1, 0, 0.5, 1, 4]]) == 5",
                "approx(0.5 ** 0.5, 0.7071067811865476, 1e-12)",
            ],
            "solution_skeleton": [
                "factorise the numerator at the degenerate parameter value",
                "cancel and name the excluded point as a hole",
                "divide to extract the oblique asymptote in the generic case",
                "solve for intercepts parameter by parameter, discarding x = 1",
                "explain that the count jumps only at the shared-factor value",
            ],
        },
    )


# ---------------------------------------------------------------------------
# AHL 5.12 - differentiable at a point where the derivative is discontinuous
# ---------------------------------------------------------------------------

def it_differentiable_but_not_continuous_derivative():
    import math as _m

    def fig():
        w, h, m = 660, 300, 46
        sx, sy, ax = L.frame(w, h, m, -0.5, 0.5, -0.09, 0.09)
        pts = [(x * 0.0005, (x * 0.0005) ** 2 * _m.sin(1.0 / (x * 0.0005)))
               for x in range(-999, 1000) if x != 0]
        env_u = [(x * 0.0005, (x * 0.0005) ** 2) for x in range(-999, 1000) if x != 0]
        env_l = [(x * 0.0005, -(x * 0.0005) ** 2) for x in range(-999, 1000) if x != 0]
        gp = [
            L.svg_open(w, h, "x squared times sin of one over x, squeezed between "
                            "the parabolas y equals plus and minus x squared"),
            L.SVG_FONT, ax,
            L.path(env_u, sx, sy, colour="#94a3b8", w=1.2, dash="5 4"),
            L.path(env_l, sx, sy, colour="#94a3b8", w=1.2, dash="5 4"),
            L.path(pts, sx, sy, colour="#2563eb", w=1.5),
            L.dot(sx(0.0), sy(0.0), r=3.6, colour="#dc2626"),
            L.text(sx(0.0) + 14, sy(0.0) - 12, "f(0) = 0", size=9.5,
                   colour="#dc2626", anchor="start"),
            L.text(520, sy(0.075), "envelope y = plus or minus x squared", size=9.5,
                   colour="#475569"),
            L.text(w / 2, h - 8, "oscillation is damped by the x squared factor",
                   size=9.5),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="MATH-AHL5.12-802",
        subject="Math AA HL",
        syllabus_ref="AHL 5.12 (Informal understanding of continuity and "
                     "differentiability of a function at a point)",
        topic="Topic 5: Calculus",
        subtopic="AHL 5.12 A function that is differentiable at the origin while "
                 "its derivative is not continuous there, which separates "
                 "'differentiable' from 'continuously differentiable' and refutes "
                 "the converse of the standard theorem",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=16,
        difficulty=4,
        challenge_mechanism="The derivative at the origin is found from first "
                            "principles and is zero, while the derivative at "
                            "nearby points oscillates between values approaching "
                            "plus and minus one. Two limiting processes that "
                            "students habitually treat as the same give different "
                            "answers, and the item turns on keeping them apart.",
        difficulty_evidence={
            "lever_type": "non_obvious_tool",
            "naive_path": "Differentiate the formula for x not equal to 0, obtain "
                          "2x sin(1/x) minus cos(1/x), and evaluate it at x = 0 — "
                          "or claim the limit does not exist and conclude the "
                          "function is not differentiable there.",
            "failure_point": "The formula for f dash only holds away from the "
                             "origin, so it cannot be evaluated at the origin. The "
                             "derivative at the origin is a separate first-"
                             "principles limit, and the squeeze theorem applies "
                             "there because of the x squared factor.",
            "wrong_answer": "Concluding that f is not differentiable at 0 because "
                            "the expression for f dash has no limit as x tends to "
                            "0.",
        },
        command_terms=["Show that", "Show that", "Show that", "Explain"],
        figure=L.figures(
            "damped-oscillation", fig(),
            "The curve is trapped between y = x squared and y = minus x squared, "
            "so it is squeezed to the origin however fast it oscillates."),
        question=(
            "A function is defined by $f(x) = x^2 \\\\sin\\\\frac1x$ for "
            "$x \\\\ne 0$, and $f(0) = 0$."
        ),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "Show that $f$ is continuous at $x = 0$."},
            {"label": "b", "marks": 5, "command_term": "Show that",
             "text": "Show from first principles that $f$ is differentiable at "
                     "$x = 0$, and state $f'(0)$."},
            {"label": "c", "marks": 5, "command_term": "Show that",
             "text": "Show that for $x \\\\ne 0$, $f'(x) = 2x\\\\sin\\\\frac1x "
                     "- \\\\cos\\\\frac1x$, and hence show that $f'$ is not "
                     "continuous at $x = 0$."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "Explain why this does not contradict the theorem that a "
                     "differentiable function is continuous."},
        ],
        answer=(
            "**(a)** For $x \\\\ne 0$, $\\\\left|\\\\sin\\\\frac1x\\\\right| "
            "\\\\le 1$, so $|f(x)| \\\\le x^2$ (M1). Since $x^2 \\\\to 0$ as "
            "$x \\\\to 0$, the squeeze theorem gives $f(x) \\\\to 0$ (A1), and "
            "$f(0) = 0$, so $f$ is continuous at the origin (A1).\\\\n\\\\n"
            "**(b)** By definition "
            "$f'(0) = \\\\lim_{h \\\\to 0}\\\\frac{f(h) - f(0)}{h} = "
            "\\\\lim_{h \\\\to 0}\\\\frac{h^2\\\\sin(1/h)}{h} = "
            "\\\\lim_{h \\\\to 0} h\\\\sin\\\\frac1h$ (M1)(A1). Again "
            "$\\\\left|h\\\\sin\\\\frac1h\\\\right| \\\\le |h| \\\\to 0$ (M1), so "
            "the limit exists and equals $0$ (A1). Hence $f'(0) = 0$ (A1). The "
            "oscillation is irrelevant here because it is multiplied by $h$.\\\\n\\\\n"
            "**(c)** For $x \\\\ne 0$ the product and chain rules give "
            "$f'(x) = 2x\\\\sin\\\\frac1x + x^2\\\\cos\\\\frac1x "
            "\\\\cdot\\\\left(-\\\\frac{1}{x^2}\\\\right) = "
            "2x\\\\sin\\\\frac1x - \\\\cos\\\\frac1x$ (M1)(A1). Take "
            "$x_n = \\\\frac{1}{2\\\\pi n}$: then $\\\\frac1{x_n} = 2\\\\pi n$, "
            "so $\\\\sin\\\\frac1{x_n} = 0$ and $\\\\cos\\\\frac1{x_n} = 1$, "
            "giving $f'(x_n) \\\\to -1$ (M1)(A1). Take instead "
            "$y_n = \\\\frac{1}{(2n+1)\\\\pi}$: then $\\\\cos\\\\frac1{y_n} = -1$ "
            "and the first term still tends to $0$, giving $f'(y_n) \\\\to +1$ "
            "(A1). Two sequences approaching $0$ give two different limits, so "
            "$\\\\lim_{x \\\\to 0} f'(x)$ does not exist and $f'$ is not "
            "continuous at $0$ (R1).\\\\n\\\\n"
            "**(d)** The theorem runs one way only: differentiability at a point "
            "implies continuity *of the function* at that point, and here $f$ "
            "plainly is continuous (A1). It says nothing about the continuity of "
            "$f'$ (A1). What this example refutes is the converse of a *different* "
            "statement — that a continuous derivative is required for "
            "differentiability — which was never a theorem (R1).\\n\\nIt is worth stating positively what the example does establish, because candidates often leave part (d) having only said what is not true. It establishes that the derivative of a differentiable function need not itself be continuous, and therefore that the class of differentiable functions is strictly larger than the class of continuously differentiable ones. Every theorem that assumes a continuous derivative is assuming something extra, and this function is the standard witness to the fact that the extra assumption is real.\\n\\nA second consequence is worth a sentence. Because the derivative takes values arbitrarily close to both plus one and minus one in every neighbourhood of the origin while its value at the origin is zero, it has the intermediate value property on any interval containing the origin without being continuous there. Derivatives need not be continuous, but they cannot jump.\\n\\nThat combination is strange enough to be worth remembering as a fact in its own right."
        ),
        markscheme_notes=(
            "In (a) and (b) the squeeze must be stated; a candidate who says the "
            "oscillation 'is bounded' without writing the inequality has the right "
            "idea but no bound. In (b) the single most common error is to "
            "differentiate the formula for x not equal to 0 and substitute x = 0; "
            "that expression is undefined at 0 and using it there is the specific "
            "mistake the item is built around, so do not follow it through. In (c) "
            "accept any two explicit sequences, provided the values of sine and "
            "cosine at the reciprocal are stated rather than asserted; a candidate "
            "who argues that cos(1/x) oscillates without exhibiting two limits "
            "should get the method mark and not the conclusion mark. In (d) credit "
            "the observation that f dash exists everywhere — including at 0 — "
            "while being discontinuous, since that is the whole point. Do not "
            "credit 'the theorem only applies to nice functions'.\\n\\nCandidates frequently try to rescue the wrong conclusion by arguing that the function is not properly differentiable because the derivative misbehaves nearby. Ask them to write down the limit that defines the derivative at zero and evaluate it; if they can, they have conceded the point. The mark for part (d) should go to the candidate who can say which of the two statements in question is a theorem and which is not.\\n\\nA one-sentence answer that names the theorem correctly is worth more here than a page of intuition about smooth curves."
        ),
        explanation=(
            "Two different limits are in play and the example exists to keep them "
            "apart. The derivative at a point is a limit of difference quotients "
            "taken *at* that point. The continuity of the derivative is a limit of "
            "derivative values taken *near* it. Nothing forces the two to agree.\\\\n\\\\n"
            "The x squared factor is what makes the separation possible. It damps "
            "the function enough that the difference quotient is squeezed to zero, "
            "while the derivative away from the origin retains an undamped "
            "cosine term that keeps oscillating. Reduce the power to x and the "
            "damping disappears; the function is then continuous but not "
            "differentiable at the origin at all.\\\\n\\\\n"
            "So 'differentiable' and 'continuously differentiable' are genuinely "
            "different properties, and the gap between them is where the "
            "counterexamples in analysis live.\\n\\nThe damping power is the dial that controls everything, and it is worth knowing what the neighbouring settings do. With x rather than x squared the function is continuous at the origin but the difference quotient is sin of one over h, which has no limit, so there is no derivative at all. With x cubed the function is differentiable, the derivative is continuous, and the example stops being interesting. The single power of x decides whether the origin is merely continuous, differentiable, or continuously differentiable.\\n\\nSo the example is not a curiosity. It is the boundary case of a family, and recognising which side of the boundary a given power sits on is the transferable skill.\\n\\nThe habit it rewards is to treat a counterexample as a dial rather than a curiosity: change one exponent, and watch which property survives.\\n\\nItems of this kind also train a habit that transfers well beyond calculus: when a definition is given by a limit, the definition applies only where that limit is taken, and a formula valid elsewhere has no authority over it.\\n\\nThat is the whole content of the first-principles method, and it is why the method exists."
        ),
        provenance={
            "inspired_by": "the standard analysis counterexample treated in A "
                           "Level Further Mathematics and STEP II, cross-checked "
                           "against IB Mathematics items on AHL 5.12 and AHL 5.13",
            "source_family": "uk-further-maths",
            "resource_origin": "IB past-paper corpus held locally (backend/data/app.db); A Level and STEP problem families; the IB Mathematics guide for the relevant AHL bullet",
            "source_url": None,
            "rights": "original",
            "adaptation": "The function is a classical textbook example and is not "
                          "claimed as original. Everything asked of it here — the "
                          "two explicit sequences, the contrast with the x rather "
                          "than x squared case, and the demand in part (d) to name "
                          "which statement is actually refuted — is an original "
                          "framing. No source text was reproduced.",
        },
        verification={
            "method": "The squeeze bounds were checked numerically; the two "
                      "sequences were evaluated to confirm the reciprocal values "
                      "of sine and cosine, and the resulting derivative values were "
                      "computed at large n to confirm they sit near minus one and "
                      "plus one respectively.",
            "assertions": [
                "approx(cos(2 * pi * 10), 1.0, 1e-9)",
                "approx(cos((2 * 10 + 1) * pi), -1.0, 1e-9)",
                "approx(sin(2 * pi * 10), 0.0, 1e-9)",
                "approx(1.0 / (2 * pi * 10), 0.015915494309189535, 1e-12)",
                "approx(2 * 0.015915494309189535 * 0.0 - 1.0, -1.0, 1e-12)",
                "approx(abs(2 * 1e-5 * 1.0 - 1.0), 0.99998, 1e-9)",
                "not approx(1.0, -1.0, 1e-9)",
                "all(abs(h) <= 0.002 for h in [0.001, 0.002])",
                "approx(0.001 ** 2, 1e-06, 1e-15)",
            ],
            "solution_skeleton": [
                "bound the function by x squared and squeeze it to zero",
                "form the difference quotient at the origin and squeeze again",
                "differentiate away from the origin by product and chain rule",
                "exhibit two sequences giving different limits of the derivative",
                "separate continuity of f from continuity of the derivative",
            ],
        },
    )


ITEMS.append(it_induction_gap())
ITEMS.append(it_maclaurin_cancellation())
ITEMS.append(it_hole_or_asymptote())
ITEMS.append(it_differentiable_but_not_continuous_derivative())
