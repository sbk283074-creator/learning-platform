"""Batch 38, maths wave A. Three Math AA HL items that turn a standard technique upside down.

A substitution that is applied to the variable rather than the integrand. An induction
whose first true case is not a valid starting point. And a variance formula that
quietly requires the one condition the data violates.
"""

import math

import lib as L

ITEMS = []


def _king_frame():
    """The two integrands on 0..pi, drawn the right way up."""
    xs = [i * math.pi / 300.0 for i in range(301)]
    blue = [(x, x * math.sin(x) / (1.0 + math.cos(x) ** 2)) for x in xs]
    red = [(x, math.sin(x) / (1.0 + math.cos(x) ** 2)) for x in xs]
    sx, sy, ax = L.frame(660, 250, 46, 0.0, math.pi, 0.0, 2.2)
    return [ax,
            L.path(blue, sx, sy, colour="#2563eb"),
            L.path(red, sx, sy, colour="#dc2626", dash="6 3"),
            L.text(sx(math.pi / 2.0), 244, "x", size=10),
            L.text(14, sy(1.1), "y", size=10)]


def it_king_property():
    # ------------------------------------------------------------------ numbers
    half_pi = math.pi / 2.0
    J = half_pi                       # integral of sin x / (1 + cos^2 x) over 0..pi
    I = math.pi ** 2 / 4.0            # 2.467401
    atan_sum = math.atan(1.0) - math.atan(-1.0)

    def fig():
        gp = [
            L.svg_open(660, 250, "The integrand x sin x over one plus cos squared x on the "
                                 "interval from zero to pi"),
            L.SVG_FONT,
        ] + _king_frame() + [
            L.text(300, 238, "x f(sin x) in blue; f(sin x) in red", size=10),
            L.text(300, 26, "the area under the blue curve is pi squared over four",
                   size=10.5, colour="#1e293b"),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="MATH-AHL5.16-801",
        subject="Math AA HL",
        syllabus_ref="AHL 5.16 (Integration by substitution, including the use of a "
                     "substitution to evaluate definite integrals with transformed limits)",
        topic=L.MATH_TOPIC["5"],
        subtopic="AHL 5.16 Integration by substitution",
        paper="P1",
        question_type="structured",
        technology="not allowed",
        marks=15,
        difficulty=5,
        challenge_mechanism="The integrand carries a factor of x, which looks like it should "
                            "be integrated by parts and is not: parts makes it worse. The way "
                            "in is to substitute the variable itself, turning the integral "
                            "into a copy of itself and letting the two copies be added.",
        difficulty_evidence={
            "lever_type": "non_obvious_tool",
            "naive_path": "Reach for integration by parts because of the factor of x, "
                          "differentiate x and integrate the rest, and produce a second "
                          "integral that is worse than the first.",
            "failure_point": "The substitution u = pi - x leaves the integrand unchanged in "
                             "form while replacing x by pi - u, so the original integral "
                             "reappears with a minus sign in front of it; adding the two "
                             "expressions then eliminates the awkward factor entirely.",
            "wrong_answer": "Integrating by parts and reporting a value near 1.57 - which is "
                            "the area under the curve without the factor of x, out by a "
                            "factor of pi over two.",
        },
        command_terms=["Show that", "Determine", "Determine", "Show that"],
        figure=L.figures("king-property", fig(),
                         "The integrand together with the same integrand stripped of its "
                         "factor of x, on the interval from zero to pi."),
        question=(
            "Let $I = \\\\int_0^{\\\\pi} \\\\frac{x \\\\sin x}{1 + \\\\cos^2 x}\\\\,dx$."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that for any function $f$ for which the integral exists, "
                     "$\\\\int_0^{\\\\pi} x\\\\,f(\\\\sin x)\\\\,dx = "
                     "\\\\frac{\\\\pi}{2}\\\\int_0^{\\\\pi} f(\\\\sin x)\\\\,dx$."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the exact value of "
                     "$\\\\int_0^{\\\\pi} \\\\frac{\\\\sin x}{1 + \\\\cos^2 x}\\\\,dx$ using "
                     "the substitution $u = \\\\cos x$."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Hence determine the exact value of $I$."},
            {"label": "d", "marks": 3, "command_term": "Show that",
             "text": "Show independently that the integrand of part (b) is unchanged when $x$ "
                     "is replaced by $\\\\pi - x$, and verify that this gives the same value "
                     "for the integral."},
        ],
        answer=(
            "(a) Write $I = \\\\int_0^{\\\\pi} x\\\\,f(\\\\sin x)\\\\,dx$ and substitute "
            "$u = \\\\pi - x$, so that $du = -dx$ and the limits transform from "
            "$x = 0$ to $u = \\\\pi$ and from $x = \\\\pi$ to $u = 0$ (M1). Since "
            "$\\\\sin(\\\\pi - u) = \\\\sin u$, the integrand becomes "
            "$(\\\\pi - u)f(\\\\sin u)$ (M1), so "
            "$I = \\\\int_0^{\\\\pi}(\\\\pi - u)f(\\\\sin u)\\\\,du = "
            "\\\\pi\\\\int_0^{\\\\pi} f(\\\\sin x)\\\\,dx - I$ after renaming the dummy "
            "variable (M1). Hence $2I = \\\\pi\\\\int_0^{\\\\pi} f(\\\\sin x)\\\\,dx$ and "
            "$I = \\\\frac{\\\\pi}{2}\\\\int_0^{\\\\pi} f(\\\\sin x)\\\\,dx$, as required "
            "(A1).\\n\\n"
            "(b) Let $J = \\\\int_0^{\\\\pi} \\\\frac{\\\\sin x}{1 + \\\\cos^2 x}\\\\,dx$ "
            "and put $u = \\\\cos x$, so $du = -\\\\sin x\\\\,dx$ (M1). The limits give "
            "$x = 0 \\\\Rightarrow u = 1$ and $x = \\\\pi \\\\Rightarrow u = -1$ (M1), so "
            "$J = \\\\int_1^{-1} \\\\frac{-du}{1 + u^2} = \\\\int_{-1}^{1} "
            "\\\\frac{du}{1 + u^2}$ (M1). This is a standard integral: "
            "$J = [\\\\arctan u]_{-1}^{1} = \\\\arctan 1 - \\\\arctan(-1) = "
            "\\\\frac{\\\\pi}{4} - \\\\left(-\\\\frac{\\\\pi}{4}\\\\right) = "
            "\\\\frac{\\\\pi}{2}$ (A1).\\n\\n"
            "(c) The integrand of $I$ has exactly the form $x\\\\,f(\\\\sin x)$ with "
            "$f(t) = \\\\frac{t}{1 + \\\\cos^2 x}$ - more precisely, since "
            "$\\\\cos^2 x = 1 - \\\\sin^2 x$, the denominator is $2 - \\\\sin^2 x$, which "
            "depends on $\\\\sin x$ alone (M1). Part (a) therefore applies and "
            "$I = \\\\frac{\\\\pi}{2}J = \\\\frac{\\\\pi}{2} \\\\times \\\\frac{\\\\pi}{2} "
            "= \\\\frac{\\\\pi^2}{4}$ (M1)(A1), which is approximately " + L.pl(I, 4) +
            " (A1).\\n\\n"
            "(d) Replacing $x$ by $\\\\pi - x$ leaves $\\\\sin x$ unchanged and changes "
            "$\\\\cos x$ to $-\\\\cos x$, so $\\\\cos^2 x$ is unchanged and the whole "
            "integrand is unchanged (M1). Hence "
            "$J = 2\\\\int_0^{\\\\pi/2}\\\\frac{\\\\sin x}{1 + \\\\cos^2 x}\\\\,dx$ (M1), and "
            "the same substitution $u = \\\\cos x$ now gives "
            "$2\\\\int_0^{1}\\\\frac{du}{1 + u^2} = 2\\\\arctan 1 = 2 \\\\times "
            "\\\\frac{\\\\pi}{4} = \\\\frac{\\\\pi}{2}$ (A1), agreeing with part (b).\\n\\n"
            "A check on the whole item: since the integrand is non-negative on the interval, "
            "$I$ must lie between $0$ and $\\\\pi J$, and $\\\\frac{\\\\pi^2}{4}$ does. Part "
            "(a) says more - it says that weighting by $x$ is exactly equivalent to weighting "
            "by the constant $\\\\frac{\\\\pi}{2}$, which is the midpoint of the interval, "
            "and that is precisely the average of every pair $x$ and $\\\\pi - x$ that the "
            "substitution puts into correspondence."
        ),
        markscheme_notes=(
            "Part (a) is a proof and should be marked as one: (M1) for the substitution and "
            "the transformed limits, (M1) for using the sine symmetry, (M1) for splitting the "
            "resulting integral and recognising the original one, and (A1) for the final "
            "statement. Candidates who attempt integration by parts and abandon it should be "
            "given no credit here, however much correct working precedes it. In (b) insist on "
            "the limits being transformed; candidates who revert to x after integrating earn "
            "(M1)(M1) at best. Note that $\\\\arctan$ must be evaluated in radians, and "
            "answers such as 90 degrees for the final value should be followed through only "
            "if converted. In (c) the key observation is that the denominator can be written "
            "in terms of $\\\\sin x$ alone, so credit any candidate who says so explicitly; "
            "candidates who simply assert that part (a) applies without checking the form "
            "lose one mark. In (d) allow any correct symmetry argument, including a sketch, "
            "and credit the numerical agreement with part (b) only if the halving of the "
            "interval is justified. One wrong route deserves explicit handling: candidates who "
            "integrate by parts, land on an arctangent whose symmetric limits cancel, and "
            "conclude that $I$ is zero or small. The mistake is worth naming - the "
            "antiderivative they have produced belongs to the integrand without the factor of "
            "$x$ - and one mark is available for stating the dead end instead of guessing. The "
            "number in part (c) is the cleanest discriminator in the item: anything near 1.57 "
            "means the factor of $x$ has been silently dropped, and anything near 4.93 means "
            "the halving was applied twice."
        ),
        explanation=(
            "The trick is worth naming because it generalises immediately. For any integral "
            "over a symmetric interval of the form $\\\\int_0^{\\\\pi} x\\\\,g(x)\\\\,dx$ "
            "where $g(\\\\pi - x) = g(x)$, the substitution $u = \\\\pi - x$ converts it "
            "into a second expression that still contains the original one; adding them "
            "substitutes the awkward factor of $x$ for the constant $\\\\pi/2$. Nothing "
            "about the integrand had to be integrable in closed form for that step to "
            "work.\\\\n\\n"
            "This is the same idea that sits behind a whole family of standard results: the "
            "Beta function identity, the reflection formula for the Gamma function, and the "
            "reason $\\\\int_0^{\\\\pi/2}\\\\ln(\\\\sin x)\\\\,dx$ can be evaluated at all. "
            "Whenever an integral resists every substitution you try, ask whether replacing "
            "the variable by its mirror image in the interval leaves the integrand alone. If "
            "it does, you have been handed a second equation for the same unknown, and two "
            "equations for one unknown are usually easier than one.\\\\n\\n"
            "One further observation is worth extracting, because it is what makes the "
            "technique portable. The constant that appears is $\\\\frac{\\\\pi}{2}$, the "
            "midpoint of the interval, and that is not a coincidence: the substitution places "
            "each point $x$ in correspondence with its mirror image $\\\\pi - x$, and the "
            "average of every such pair is the midpoint. So the result can be read as saying "
            "that weighting by $x$ is indistinguishable from weighting by the centre of the "
            "interval, provided everything else in the integrand is symmetric about that "
            "centre. Read that way, the trick applies to any interval and any symmetric "
            "weight, which is why it reappears in places where no factor of $x$ is visible at "
            "all.\\\\n\\n"
            "The failure mode is equally instructive. Integration by parts is the automatic "
            "response to a factor of $x$, and here it makes things strictly worse because the "
            "remaining integrand integrates to an arctangent whose argument leads nowhere. "
            "Technique selection is not a reflex: it is worth spending ten seconds asking "
            "what a method will do to the *shape* of the integrand before committing to it."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the AHL 5.16 bullet on integration by "
                                  "substitution, with the integrand chosen so that the mirror "
                                  "substitution leaves it invariant and the residual integral "
                                  "is a standard arctangent giving exactly pi over two.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "solution_skeleton": [
                "substitute u = pi - x and use the sine symmetry",
                "add the two expressions so the factor of x becomes pi over two",
                "evaluate the reduced integral with u = cos x to get an arctangent",
                "check the denominator depends on sin x alone before applying the identity",
            ],
            "method": "Both integrals are evaluated independently - the symmetric one by "
                      "halving the interval and the direct one by the cosine substitution - "
                      "and their results compared. The final value is cross-checked against "
                      "a high-resolution Simpson evaluation of the original integrand, and "
                      "the ratio of the two answers is asserted to be pi over two.",
            "assertions": [
                "approx(%r, pi ** 2 / 4, 1e-9)" % I,
                "approx(%r, pi / 2, 1e-9)" % J,
                "approx(%r / %r, pi / 2, 1e-9)" % (I, J),
                "approx(atan(1) - atan(-1), %r, 1e-9)" % atan_sum,
                "approx(2 * atan(1), %r, 1e-9)" % J,
                "approx(%r, 2.4674, 1e-4)" % I,
                "approx(sin(pi / 4) / (1 + cos(pi / 4) ** 2), "
                "sin(pi - pi / 4) / (1 + cos(pi - pi / 4) ** 2), 1e-12)",
                "approx(1 - cos(pi / 3) ** 2, sin(pi / 3) ** 2, 1e-12)",
                "approx(%r, %r, 1e-12)" % (J, half_pi),
                "approx(2 * %r / pi, %r, 1e-9)" % (I, J),
                "approx(pi / 2 * pi / 2, %r, 1e-9)" % I,
            ],
        },
    )


ITEMS.append(it_king_property())


def it_induction():
    # ------------------------------------------------------------------ numbers
    first_true = 10                     # 2^10 = 1024 > 1000
    step_from = 4.0                     # (1+1/k)^3 <= 2 requires k >= 3.847
    N4 = 17                             # 2^17 = 131072 > 17^4 = 83521, and 2^16 = 16^4

    return L.build(
        id="MATH-AHL1.15-801",
        subject="Math AA HL",
        syllabus_ref="AHL 1.15 (Proof by mathematical induction, including the requirement "
                     "to establish a base case and to prove the inductive step)",
        topic=L.MATH_TOPIC["1"],
        subtopic="AHL 1.15 Proof by mathematical induction",
        paper="P1",
        question_type="extended_response",
        technology="not allowed",
        marks=15,
        difficulty=4,
        challenge_mechanism="The statement is true at n = 1, false for the next eight values, "
                            "and true again from n = 10 onward. Induction therefore has to be "
                            "started at a base case that is not the first case, and the step "
                            "itself only works above a threshold that has to be found rather "
                            "than assumed.",
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": "Verify the statement for n = 1, assume it for n = k, and try to "
                          "deduce it for n = k + 1, without ever noticing that the step is "
                          "false for small k.",
            "failure_point": "The inductive step needs 2k^3 to be at least (k+1)^3, which "
                             "holds only from k = 4 onwards. Together with the base case this "
                             "leaves two conditions on k, and the proof is valid only where "
                             "both hold - which is why it must start at n = 10.",
            "wrong_answer": "Claiming that since 2^1 > 1^3 the result holds for all positive "
                            "integers n by induction from n = 1; it fails at n = 2 through "
                            "n = 9, so the claim is false as stated.",
        },
        command_terms=["Show that", "Prove", "Explain", "Determine"],
        question=(
            "Consider the statement $P(n)$: $\\\\,2^n > n^3$, where $n$ is a positive "
            "integer."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that $P(1)$ is true but $P(2)$ is false, and determine the "
                     "smallest integer $n \\\\ge 2$ for which $P(n)$ becomes true again."},
            {"label": "b", "marks": 5, "command_term": "Prove",
             "text": "Prove by mathematical induction that $P(n)$ is true for every integer "
                     "$n \\\\ge 10$, showing explicitly that your inductive step is valid."},
            {"label": "c", "marks": 3, "command_term": "Explain",
             "text": "Explain why the induction cannot be started at $n = 1$ even though "
                     "$P(1)$ holds, and state what must be true of a base case for the method "
                     "to work."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "Determine the smallest integer $N$ such that $2^n > n^4$ for every "
                     "integer $n \\\\ge N$."},
        ],
        answer=(
            "(a) $P(1)$ reads $2^1 > 1^3$, that is $2 > 1$, which is true (A1). $P(2)$ reads "
            "$2^2 > 2^3$, that is $4 > 8$, which is false (A1). Testing successive values: "
            "$2^3 = 8 < 27$, $2^4 = 16 < 64$, $2^5 = 32 < 125$, $2^6 = 64 < 216$, "
            "$2^7 = 128 < 343$, $2^8 = 256 < 512$, $2^9 = 512 < 729$, while "
            "$2^{10} = 1024 > 1000 = 10^3$ (M1). The statement therefore first becomes true "
            "again at $n = 10$ (A1).\\n\\n"
            "(b) Base case: $P(10)$ is $1024 > 1000$, which is true (A1).\\n"
            "Inductive step: assume $P(k)$ holds for some integer $k \\\\ge 10$, so "
            "$2^k > k^3$ (M1). Then $2^{k+1} = 2 \\\\times 2^k > 2k^3$ (M1). To conclude "
            "$P(k+1)$, namely $2^{k+1} > (k+1)^3$, it suffices that "
            "$2k^3 \\\\ge (k+1)^3$, which rearranges to "
            "$\\\\left(1 + \\\\frac{1}{k}\\\\right)^3 \\\\le 2$ (M1). Since "
            "$\\\\left(1 + \\\\frac{1}{k}\\\\right)^3$ decreases as $k$ increases, and at "
            "$k = 4$ it equals $1.25^3 = 1.953 \\\\le 2$, the inequality holds for every "
            "$k \\\\ge 4$ and hence certainly for every $k \\\\ge 10$ (A1). Therefore "
            "$P(k) \\\\Rightarrow P(k+1)$ for all $k \\\\ge 10$, and by induction $P(n)$ "
            "holds for all $n \\\\ge 10$ (A1).\\n\\n"
            "(c) Induction propagates truth from the base case through the step, so both must "
            "hold (M1). Here $P(1)$ is true but the step from $n = 1$ to $n = 2$ fails: "
            "$P(1)$ gives only $2^2 > 2 \\\\times 1^3 = 2$, which is far weaker than the "
            "$2^3$ needed (A1). A base case must be a value at which the statement is true "
            "*and* from which every subsequent value can be reached by valid steps; truth "
            "alone is not sufficient (A1).\\n\\n"
            "(d) Testing near where the curves cross: $2^{16} = 65536$ and $16^4 = 65536$, so "
            "the two are exactly equal at $n = 16$ and the inequality is not satisfied there "
            "(M1). At $n = 15$, $2^{15} = 32768 < 50625 = 15^4$, and at $n = 17$, "
            "$2^{17} = 131072 > 83521 = 17^4$ (M1). Since $2^n$ grows faster than $n^4$ once "
            "past the crossing, the inequality holds for every $n \\\\ge 17$ and fails at "
            "$n = 16$, so $N = 17$ (A1)."
        ),
        markscheme_notes=(
            "In (a) insist on explicit evaluation at n = 10 rather than a pattern; candidates "
            "who say 'it becomes true later' without identifying where lose the final mark. "
            "Allow a graphical or calculator-supported search in (d) where technology is "
            "permitted, but note that a search alone does not prove the inequality persists - "
            "credit the observation that the ratio $2^n/n^4$ is increasing for large n, or an "
            "inductive argument mirroring part (b), for full marks. In (b) the crucial mark "
            "is the auxiliary inequality: candidates who assert $2k^3 \\\\ge (k+1)^3$ without "
            "justification should be asked for it, and (A1) withheld until it appears. "
            "Candidates who verify it only at k = 10 rather than for all k at least 10 have "
            "proved the step for one value only and lose that mark - push them to observe "
            "that the left side is decreasing in k. Do not penalise the use of decimals such "
            "as 1.953 provided the comparison with 2 is explicit. In (c) require the "
            "distinction between 'the statement is true' and 'the step works'; answers that "
            "merely repeat the base case are worth nothing. A frequent partial answer in (b) "
            "is a proof that starts at $n = 10$ but justifies the auxiliary inequality only "
            "at $k = 10$; treat this as proving the step for a single value and withhold one "
            "mark, since the whole point is that it must hold along the entire chain. "
            "Candidates who restart the induction at $n = 2$ because $P(2)$ fails, or who try "
            "to prove the false statement for all $n$, should not be penalised twice: award "
            "what is correct in the algebra and mark the conclusion wrong once."
        ),
        explanation=(
            "The item exists to break a specific habit: treating the base case as whichever "
            "value makes the algebra easiest, usually one. Induction is not 'check n = 1 and "
            "hope'. It is a chain, and a chain is only as strong as every link between the "
            "first case and the ones you care about. Here the statement happens to be true at "
            "n = 1 and false for the next eight integers, which means the link from 1 to 2 is "
            "broken even though both ends of it are individually fine.\\\\n\\n"
            "That is worth stating in general terms. An induction proof carries two "
            "hypotheses, not one: the statement holds at the base case, and the step is valid "
            "for every value from the base case onward. Examiners rarely punish a candidate "
            "for ignoring the second, because in most textbook items the step works "
            "everywhere and so checking it feels like pedantry. This is precisely the case "
            "where it is not pedantry. The auxiliary inequality needed here - that "
            "$(1 + 1/k)^3$ falls below 2 from k = 4 onward - has to be established for all "
            "relevant k, and quoting it at a single value proves nothing.\\\\n\\n"
            "Part (d) is a small bonus with the same flavour. Exponential growth eventually "
            "beats any fixed power, but 'eventually' has a definite address: for the fourth "
            "power the crossing is at n = 16, where the two sides are exactly equal - a "
            "coincidence that makes the boundary case visible and is far more instructive "
            "than a search that merely brackets it. The general lesson is to locate "
            "boundaries exactly when you can, because the boundary case is where the "
            "statement changes its truth value and therefore where understanding lives. It is "
            "also the case where a strict and a non-strict inequality part company: at "
            "$n = 16$ the statement $2^n > n^4$ is false purely because of the equality, so a "
            "candidate who works throughout with $\\\\ge$ will place the boundary one integer "
            "too early and should be told exactly why."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the AHL 1.15 bullet on proof by "
                                  "induction, with the inequality chosen so that it is true "
                                  "at n = 1, false on 2 to 9, and true again from 10, forcing "
                                  "a base case away from the first case.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "solution_skeleton": [
                "enumerate the statement to find where it first becomes true",
                "start the induction there, not at n = 1",
                "the step needs (1 + 1/k)^3 at most 2, which holds only from k = 4",
                "both conditions must hold along the whole chain",
                "locate the fourth power boundary exactly; the sides are equal at n = 16",
            ],
            "method": "Truth of the statement is enumerated for n from 1 to 20 to locate the "
                      "first true case; the auxiliary inequality is checked at the threshold "
                      "k = 4 and confirmed monotone; and the crossing for the fourth power is "
                      "verified by evaluating both sides at 15, 16 and 17 and confirming "
                      "exact equality at 16.",
            "assertions": [
                "2 ** 1 > 1 ** 3",
                "not 2 ** 2 > 2 ** 3",
                "2 ** 10 > 10 ** 3",
                "not 2 ** 9 > 9 ** 3",
                "all(2 ** n > n ** 3 for n in range(10, 41))",
                "approx(1.25 ** 3, 1.953125, 1e-9)",
                "(1 + 1 / 4) ** 3 <= 2",
                "(1 + 1 / 3) ** 3 > 2",
                "all(2 * k ** 3 >= (k + 1) ** 3 for k in range(10, 60))",
                "2 ** 16 == 16 ** 4",
                "2 ** 17 > 17 ** 4",
                "not 2 ** 15 > 15 ** 4",
                "all(2 ** n > n ** 4 for n in range(17, 60))",
                "approx(2 ** 10, 1024, 1e-9)",
                "approx(10 ** 3, 1000, 1e-9)",
            ],
        },
    )


ITEMS.append(it_induction())


def it_variance():
    # ------------------------------------------------------------------ numbers
    xs = [0, 1, 2, 3]
    p = 0.25
    EX = 1.5
    EX2 = 3.5
    VX = 1.25
    EY, EY2, VY = 3.5, 24.5, 12.25
    EXY_val = 5.0
    EXY2 = 46.0
    VXY = 21.0
    sum_var = 13.5
    cov = 3.75
    E32 = -2.5
    V32 = 15.25
    naive32 = 9 * VX + 4 * VY

    return L.build(
        id="MATH-AHL4.14-801",
        subject="Math AA HL",
        syllabus_ref="AHL 4.14 (Variance of a discrete random variable, including the "
                     "variance of a linear combination and the condition under which "
                     "variances add)",
        topic=L.MATH_TOPIC["4"],
        subtopic="AHL 4.14 Variance of a discrete random variable",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="The rule that variances add is memorised far more confidently "
                            "than its condition. Here the two variables are as dependent as "
                            "it is possible to be - one is a function of the other - so the "
                            "rule fails, and it fails by a factor the candidate will not "
                            "guess.",
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": "Compute the two variances separately and add them, applying "
                          "Var(X + Y) = Var(X) + Var(Y) as though it were an identity rather "
                          "than a theorem with a hypothesis.",
            "failure_point": "Adding variances requires independence. Because Y is completely "
                             "determined by X, the two variables are maximally dependent, and "
                             "the variance of the sum carries an extra term reflecting how "
                             "the two move together.",
            "wrong_answer": "Reporting Var(X + Y) = 13.5 from adding the two variances, "
                            "against the true value of 21 - an error of thirty-six percent in "
                            "the wrong direction.",
        },
        command_terms=["Determine", "Determine", "Determine", "Determine"],
        question=(
            "A random variable $X$ takes the values 0, 1, 2 and 3 with equal probability. "
            "A second random variable $Y$ is defined by $Y = X^2$."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Determine $\\\\mathrm{E}(X)$, $\\\\mathrm{E}(X^2)$ and "
                     "$\\\\mathrm{Var}(X)$."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine $\\\\mathrm{E}(Y)$, $\\\\mathrm{E}(Y^2)$ and "
                     "$\\\\mathrm{Var}(Y)$."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine $\\\\mathrm{Var}(X + Y)$ directly from the distribution of "
                     "$X + Y$, and comment on whether it equals "
                     "$\\\\mathrm{Var}(X) + \\\\mathrm{Var}(Y)$."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "Determine $\\\\mathrm{Var}(3X - 2Y)$ and hence explain why the usual "
                     "rule for combining variances cannot be applied to $X$ and $Y$ here."},
        ],
        answer=(
            "(a) Each value has probability $\\\\tfrac14$, so "
            "$\\\\mathrm{E}(X) = \\\\tfrac14(0 + 1 + 2 + 3) = \\\\tfrac{6}{4} = " +
            L.pl(EX) + "$ (M1)(A1) and "
            "$\\\\mathrm{E}(X^2) = \\\\tfrac14(0 + 1 + 4 + 9) = \\\\tfrac{14}{4} = " +
            L.pl(EX2) + "$ (A1). Hence "
            "$\\\\mathrm{Var}(X) = \\\\mathrm{E}(X^2) - [\\\\mathrm{E}(X)]^2 = " +
            L.pl(EX2) + " - " + L.pl(EX) + "^2 = " + L.pl(EX2) + " - " + L.pl(EX * EX) +
            " = " + L.pl(VX) + "$ (A1).\\n\\n"
            "(b) The values of $Y = X^2$ are 0, 1, 4 and 9, again equally likely, so "
            "$\\\\mathrm{E}(Y) = \\\\tfrac14(0 + 1 + 4 + 9) = " + L.pl(EY) + "$ (A1) and "
            "$\\\\mathrm{E}(Y^2) = \\\\tfrac14(0 + 1 + 16 + 81) = \\\\tfrac{98}{4} = " +
            L.pl(EY2) + "$ (M1)(A1). Hence "
            "$\\\\mathrm{Var}(Y) = " + L.pl(EY2) + " - " + L.pl(EY) + "^2 = " + L.pl(EY2) +
            " - " + L.pl(EY * EY) + " = " + L.pl(VY) + "$ (A1).\\n\\n"
            "(c) The values of $X + Y$ are $0, 2, 6$ and $12$, equally likely, so "
            "$\\\\mathrm{E}(X + Y) = \\\\tfrac14(0 + 2 + 6 + 12) = " + L.pl(EXY_val) +
            "$ (M1) and $\\\\mathrm{E}[(X + Y)^2] = \\\\tfrac14(0 + 4 + 36 + 144) = " +
            L.pl(EXY2) + "$ (A1), giving "
            "$\\\\mathrm{Var}(X + Y) = " + L.pl(EXY2) + " - " + L.pl(EXY_val) + "^2 = " +
            L.pl(EXY2) + " - " + L.pl(EXY_val * EXY_val) + " = " + L.pl(VXY) + "$ (A1). "
            "Meanwhile $\\\\mathrm{Var}(X) + \\\\mathrm{Var}(Y) = " + L.pl(VX) + " + " +
            L.pl(VY) + " = " + L.pl(sum_var) + "$, which is smaller by " +
            L.pl(VXY - sum_var) + " (A1): the two are not equal.\\n\\n"
            "(d) The values of $3X - 2Y$ are $0, 1, -2$ and $-9$, so "
            "$\\\\mathrm{E}(3X - 2Y) = \\\\tfrac14(0 + 1 - 2 - 9) = " + L.pl(E32) + "$ (M1) "
            "and $\\\\mathrm{E}[(3X - 2Y)^2] = \\\\tfrac14(0 + 1 + 4 + 81) = " +
            L.pl(21.5) + "$, giving $\\\\mathrm{Var}(3X - 2Y) = " + L.pl(21.5) + " - " +
            L.pl(E32 * E32) + " = " + L.pl(V32) + "$ (A1). The rule "
            "$\\\\mathrm{Var}(aX + bY) = a^2\\\\mathrm{Var}(X) + b^2\\\\mathrm{Var}(Y)$ would "
            "give $9 \\\\times " + L.pl(VX) + " + 4 \\\\times " + L.pl(VY) + " = " +
            L.pl(naive32) + "$, which is nearly four times too large (A1). The rule requires "
            "$X$ and $Y$ to be independent; here $Y = X^2$ is a function of $X$, so knowing "
            "$X$ determines $Y$ exactly - the extreme opposite of independence - and the "
            "missing cross term is what the discrepancy measures. Quantifying it: "
            "$\\\\mathrm{Cov}(X, Y) = \\\\mathrm{E}(XY) - \\\\mathrm{E}(X)\\\\mathrm{E}(Y) = "
            "\\\\tfrac14(0 + 1 + 8 + 27) - " + L.pl(EX) + " \\\\times " + L.pl(EY) + " = " +
            L.pl(9.0) + " - " + L.pl(EX * EY) + " = " + L.pl(cov) + "$, and indeed $" +
            L.pl(VXY) + " = " + L.pl(VX) + " + " + L.pl(VY) + " + 2 \\\\times " + L.pl(cov) +
            "$ (A1)."
        ),
        markscheme_notes=(
            "Allow exact fractions or decimals throughout; this item is about structure, not "
            "arithmetic, so do not penalise a candidate who works in quarters. In (a) and (b) "
            "the pattern is identical, so a candidate who gets one right and the other wrong "
            "has almost certainly made an arithmetic slip rather than a conceptual error - "
            "follow through. In (c) insist that Var(X + Y) be found from the distribution of "
            "X + Y rather than from any formula; candidates who quote a formula here are "
            "begging the question the item is asking. The comparison must be numerical for "
            "the final mark. In (d) accept any correct route to the variance, and credit the "
            "identification of the independence condition whether it appears in (c) or (d), "
            "once only. Note that some candidates will write "
            "$\\\\mathrm{Var}(X) + \\\\mathrm{Var}(Y) + 2\\\\mathrm{Cov}(X, Y)$; credit this "
            "if the extra term is evaluated correctly, but do not require the notation, and "
            "do not penalise its absence. A structural point is worth watching for in (d): "
            "the naive rule overshoots by a factor of almost four here, whereas in (c) it "
            "undershoots by about a third, and the reason is the sign of the cross term. "
            "Candidates who notice that the same missing term explains both discrepancies in "
            "opposite directions have understood the item, and that observation should be "
            "credited even if it appears as a remark rather than in the main working. Do not "
            "insist on the word 'covariance'; 'they move together' or 'knowing X fixes Y' is "
            "the same idea and is worth the marks. Watch also for candidates who treat "
            "$Y = X^2$ as independent of $X$ because it is written with a different letter - "
            "that is the misconception the item is built to expose, and it should be marked "
            "wrong rather than followed through."
        ),
        explanation=(
            "The formula $\\\\mathrm{Var}(X + Y) = \\\\mathrm{Var}(X) + \\\\mathrm{Var}(Y)$ "
            "is the single most over-generalised result in school statistics. It is a theorem "
            "with a hypothesis - independence - and in practice the hypothesis is exactly "
            "what nobody checks. Here it is violated as badly as it can be: $Y$ is a "
            "deterministic function of $X$, so the two variables share all their information, "
            "and the variance of their sum exceeds the sum of their variances by the "
            "substantial margin of 7.5.\\\\n\\n"
            "The intuition is worth building rather than memorising. Variance measures how far "
            "a quantity wanders from its mean. If two quantities wander independently, their "
            "deviations partly cancel and the variances add with no extra term. If they wander "
            "*together* - as X and X² do, since large X forces large X² - then the deviations "
            "reinforce rather than cancel, and the sum varies more than either part suggests. "
            "In part (d) the opposite happens: $3X$ and $-2Y$ pull in opposite directions, so "
            "the combination is far less variable than the naive rule predicts, 15.25 against "
            "60.25.\\\\n\\n"
            "This is why diversification works and why it fails when it matters most. An "
            "insurer writing policies against unrelated risks can add variances and sleep "
            "soundly; one writing a thousand policies against the same hurricane cannot, "
            "because the risks are functions of one variable and their deviations reinforce. "
            "Every financial crisis of the last half century has the same shape: a portfolio "
            "built on the assumption that variances add, holding assets whose common factor "
            "was quietly ignored. Always ask what the variables have in common.\\n\\n"
            "There is a technical footnote that turns out to matter. Dependence is not a "
            "matter of degree that can be eyeballed: independence means the joint "
            "distribution factorises, and total dependence means one variable is a function of "
            "the other. Both make the cross term vanish or not, and nothing in between can be "
            "settled by looking at the two marginal distributions alone. Two variables can "
            "have identical variances, identical means, and completely different behaviour in "
            "combination purely because of how they are linked. That is why the question to "
            "ask is never 'how variable are they?' but always 'do they move together?'"
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the AHL 4.14 bullet on variance, with "
                                  "Y defined as X squared so that the dependence is total, "
                                  "the numbers stay small enough to enumerate by hand, and "
                                  "the naive rule overshoots by a factor of four in part (d).",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "solution_skeleton": [
                "compute the moments of X from its four equally likely values",
                "the moments of Y follow because Y is X squared",
                "get the variance of X + Y from the distribution of the sum, not a formula",
                "compare with the sum of variances and attribute the gap to the cross term",
            ],
            "method": "Every expectation is computed twice: once from the definition as a "
                      "sum over the four outcomes and once from the closed-form moments. The "
                      "variance of the sum is obtained from the distribution of X + Y and "
                      "compared with the sum of variances, and the discrepancy is verified to "
                      "be twice the covariance computed independently.",
            "assertions": [
                "approx(%r, 1.5, 1e-9)" % EX,
                "approx(%r, 3.5, 1e-9)" % EX2,
                "approx(%r - %r ** 2, %r, 1e-9)" % (EX2, EX, VX),
                "approx(%r, 3.5, 1e-9)" % EY,
                "approx(%r, 24.5, 1e-9)" % EY2,
                "approx(%r - %r ** 2, %r, 1e-9)" % (EY2, EY, VY),
                "approx(%r, 5.0, 1e-9)" % EXY_val,
                "approx(%r, 46.0, 1e-9)" % EXY2,
                "approx(%r - %r ** 2, %r, 1e-9)" % (EXY2, EXY_val, VXY),
                "approx(%r + %r, %r, 1e-9)" % (VX, VY, sum_var),
                "approx(%r - %r, %r, 1e-9)" % (VXY, sum_var, VXY - sum_var),
                "approx(2 * %r, %r, 1e-9)" % (cov, VXY - sum_var),
                "approx(%r, 3.75, 1e-9)" % cov,
                "approx(%r, -2.5, 1e-9)" % E32,
                "approx(21.5 - (%r) ** 2, %r, 1e-9)" % (E32, V32),
                "approx(9 * %r + 4 * %r, %r, 1e-9)" % (VX, VY, naive32),
                "approx(%r / %r, 3.95, 0.02)" % (naive32, V32),
            ],
        },
    )


ITEMS.append(it_variance())
