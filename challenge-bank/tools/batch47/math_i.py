"""Batch 47 -- Maths AA HL items.

Four briefs, all aimed at a measured hole in the bank's shape rather than at a
topic list.  Maths Paper 1 Section A holds 16 items against 66 on Paper 1
Section B, and four AHL nodes carry no short-response item at all:

  4.8  Binomial distribution                6 marks, decoy_technique
  5.8  Local maximum and minimum points     6 marks, non_obvious_tool
  3.15 Coincident, parallel, intersecting
       and skew lines                      15 marks, exceptional_parameter
  2.13 Rational functions of the form
       f(x)=(ax+b)/(cx+d) ...              15 marks, partial_cancellation

The two six-mark items are short-response in the house style: three parts, two
marks each, an answer of roughly 350 words and a full worked solution, because a
short item is not licence for a thin one.
"""

import math

import lib as L

MATH_TOPIC = L.MATH_TOPIC


# ---------------------------------------------------------------------------
# 1. AHL 4.8 -- three inspectors, and the binomial model that does not apply
# ---------------------------------------------------------------------------
def it_binomial_at_least():
    """Three inspectors with different detection rates; a defect is confirmed
    when at least two of them see it.  The decoy is to average the three
    probabilities and run a binomial with n = 3."""

    p1, p2, p3 = 0.9, 0.8, 0.3
    exactly_two = (p1 * p2 * (1 - p3) + p1 * p3 * (1 - p2)
                   + p2 * p3 * (1 - p1))
    all_three = p1 * p2 * p3
    confirmed = exactly_two + all_three
    mean_p = (p1 + p2 + p3) / 3.0
    binomial_value = 3 * mean_p ** 2 * (1 - mean_p) + mean_p ** 3

    assert abs(mean_p - 2.0 / 3.0) < 1e-15
    assert abs(binomial_value - 20.0 / 27.0) < 1e-15
    assert abs(confirmed - 0.798) < 1e-12
    assert abs(exactly_two - 0.582) < 1e-12
    assert abs(all_three - 0.216) < 1e-12
    assert abs(confirmed - binomial_value) > 0.05

    # -- figure: a three-level tree carrying only the given probabilities -----
    W, H = 680, 400
    levels = [
        [(340.0, 46.0)],
        [(200.0, 150.0), (480.0, 150.0)],
        [(110.0, 254.0), (290.0, 254.0), (390.0, 254.0), (570.0, 254.0)],
        [(50.0, 350.0), (130.0, 350.0), (210.0, 350.0), (290.0, 350.0),
         (370.0, 350.0), (450.0, 350.0), (530.0, 350.0), (610.0, 350.0)],
    ]
    probs = [(p1, 1 - p1), (p2, 1 - p2), (p3, 1 - p3)]
    svg = [L.svg_open(W, H, "A three-level probability tree for three "
                            "independent inspections")]
    svg.append(L.SVG_FONT)
    for depth in range(3):
        hi, lo = probs[depth]
        for parent in levels[depth]:
            for child, value, colour in zip(levels[depth + 1],
                                            (hi, lo),
                                            ("#2563eb", "#dc2626")):
                svg.append(L.line(parent[0], parent[1], child[0], child[1],
                                  colour="#94a3b8", w=1.1))
                mid_x = (parent[0] + child[0]) / 2.0
                mid_y = (parent[1] + child[1]) / 2.0
                svg.append(L.text(mid_x, mid_y - 4, "%g" % value, size=9,
                                  colour=colour))
    for node in levels[3]:
        svg.append(L.dot(node[0], node[1], r=2.6))
    svg.append(L.text(340, 22, "first inspection", size=10.5, colour="#1e40af"))
    svg.append(L.text(140, 128, "second inspection", size=10.5,
                      colour="#1e40af"))
    svg.append(L.text(540, 128, "second inspection", size=10.5,
                      colour="#1e40af"))
    svg.append(L.text(200, 232, "third inspection", size=10.5,
                      colour="#1e40af"))
    svg.append(L.text(480, 232, "third inspection", size=10.5,
                      colour="#1e40af"))
    svg.append(L.text(340, 386, "eight equally reachable leaves", size=10,
                      colour="#64748b"))
    svg.append(L.close())
    fig = L.figures(
        "svg", "".join(svg),
        "A three-level probability tree. Each level is one inspection, and "
        "because the three inspections are independent the same pair of branch "
        "probabilities appears at every node of a level.")

    return L.build(
        id="MATH-AHL4.8-955",
        subject="Math AA HL",
        paper="P1",
        section="A",
        question_type="structured",
        technology="not allowed",
        syllabus_ref="AHL 4.8 Binomial distribution.",
        topic=MATH_TOPIC["4"],
        subtopic=("Binomial distribution: recognising when n independent "
                  "trials share one probability of success, and recognising "
                  "when they do not, so that the binomial formula is the wrong "
                  "tool however neatly it seems to fit"),
        marks=6,
        difficulty=4,
        challenge_mechanism=(
            "The three inspections are independent but they do not share a "
            "success probability, which is the condition the binomial model "
            "needs. Averaging the three probabilities produces a number that "
            "looks like a probability of success and is not one, and the "
            "binomial formula then returns a value that is wrong by more than "
            "five percentage points while looking entirely reasonable."),
        difficulty_evidence={
            "lever_type": "decoy_technique",
            "naive_path": (
                "Compute the mean of the three detection probabilities, treat "
                "the number of inspectors who detect the defect as binomial "
                "with three trials and that mean as the success probability, "
                "then evaluate the binomial formula for two or more "
                "successes."),
            "failure_point": (
                "The binomial model requires every trial to have the same "
                "probability of success. Averaging three different "
                "probabilities destroys the information that decides the "
                "answer, because the event of exactly two detections is a sum "
                "of three products in which each term weights a different "
                "pair of failures."),
            "wrong_answer": (
                "The averaged model gives twenty twenty-sevenths, which is "
                "0.7407 to four significant figures, against the correct "
                "0.798. The error is not a rounding slip but a modelling "
                "error, and it survives every sanity check a candidate is "
                "likely to run, because the value is still a probability "
                "between zero and one and still larger than a half."),
        },
        command_terms=["Show that", "Find", "Explain"],
        tags=["binomial distribution", "independence", "conditions",
              "probability", "modelling"],
        figure=fig,
        question=(
            "A factory operates three independent quality-control inspections "
            "on every batch it receives. Inspection 1 detects a given defect "
            "with probability $0.9$, inspection 2 with probability $0.8$ and "
            "inspection 3 with probability $0.3$. The three inspections are "
            "independent of one another, and their probabilities are not "
            "equal.\n\n"
            "A defect is **confirmed** when at least two of the three "
            "inspections detect it."),
        parts=[
            {"label": "a", "marks": 2, "command_term": "Show that",
             "text": ("Show that the probability that exactly two of the "
                      "three inspections detect the defect is $0.582$.")},
            {"label": "b", "marks": 2, "command_term": "Find",
             "text": ("Hence find the probability that a defect is "
                      "confirmed.")},
            {"label": "c", "marks": 2, "command_term": "Explain",
             "text": ("A colleague models the number of inspections that "
                      "detect the defect as a binomial random variable with "
                      "$n = 3$ and $p = \\frac{2}{3}$, the mean of the three "
                      "probabilities. Explain why the model is wrong, and "
                      "find the value it gives.")},
        ],
        answer=(
            "**Part (a).** Exactly two inspections detect the defect in three "
            "mutually exclusive ways: the first two detect it and the third "
            "misses, the first and third detect it and the second misses, or "
            "the second and third detect it and the first misses. Because the "
            "inspections are independent, each of these is a product of three "
            "factors, so\n\n"
            "$$\\mathrm{P}(\\text{exactly two}) = 0.9 \\times 0.8 \\times 0.7 "
            "+ 0.9 \\times 0.2 \\times 0.3 + 0.1 \\times 0.8 \\times 0.3$$\n\n"
            "$$= 0.504 + 0.054 + 0.024 = 0.582 \\quad\\text{(M1)(A1)}.$$\n\n"
            "**Part (b).** A defect is confirmed when exactly two detect it "
            "or when all three do, and these are disjoint, so\n\n"
            "$$\\mathrm{P}(\\text{confirmed}) = 0.582 + 0.9 \\times 0.8 "
            "\\times 0.3 = 0.582 + 0.216 = 0.798 \\quad\\text{(A1)}.$$\n\n"
            "As a check that nothing has been lost, the four remaining "
            "outcomes have probabilities $0.9 \\times 0.2 \\times 0.7 = "
            "0.126$, $0.1 \\times 0.8 \\times 0.7 = 0.056$, $0.1 \\times 0.2 "
            "\\times 0.3 = 0.006$ and $0.1 \\times 0.2 \\times 0.7 = 0.014$, "
            "and $0.582 + 0.216 + 0.126 + 0.056 + 0.006 + 0.014 = 1$ "
            "**(A1)**.\n\n"
            "**Part (c).** The binomial distribution describes the number of "
            "successes in a fixed number of independent trials **that all "
            "have the same probability of success**. Here the three trials "
            "have probabilities $0.9$, $0.8$ and $0.3$, so the condition "
            "fails and no choice of a single $p$ can repair it **(M1)**. The "
            "mean $\\frac{2}{3}$ is the average of the three probabilities, "
            "not a probability that any inspection has, and averaging "
            "discards exactly the information the answer depends on.\n\n"
            "Evaluated anyway, the model gives\n\n"
            "$$\\binom{3}{2}\\left(\\frac{2}{3}\\right)^2"
            "\\frac{1}{3} + \\left(\\frac{2}{3}\\right)^3 = \\frac{12}{27} + "
            "\\frac{8}{27} = \\frac{20}{27} = 0.7407 \\quad\\text{(A1)},$$\n\n"
            "which is $0.0573$ below the correct value. The discrepancy comes "
            "from the term $0.1 \\times 0.8 \\times 0.3 = 0.024$: the averaged "
            "model cannot tell that the third inspection is the weak one, so "
            "it spreads the two-detection probability evenly over the three "
            "pairs instead of weighting the pair that involves the weakest "
            "inspection most heavily.\n\n"
            "The correct technique is the one used in part (a): enumerate the "
            "mutually exclusive ways the event can happen and add the "
            "products. It is longer, and it is the only one the data "
            "supports **(AG)**."),
        markscheme_notes=(
            "**(a)** (M1) for the sum of the three products "
            "$0.9 \\times 0.8 \\times 0.7$, $0.9 \\times 0.2 \\times 0.3$ and "
            "$0.1 \\times 0.8 \\times 0.3$, obtained by multiplying along the "
            "branches of the tree; (A1) for $0.582$. Accept the three products "
            "in any order, and accept $0.5820$.\n\n"
            "**(b)** (M1) for adding the all-three case $0.216$; (A1) for "
            "$0.798$. Award the method mark for a candidate who lists all "
            "five outcomes that contain two or three detections and adds "
            "them. Accept $0.7980$.\n\n"
            "**(c)** (M1) for stating that the binomial model requires equal "
            "success probabilities across the trials, or that the three "
            "inspections have different probabilities so a single $p$ cannot "
            "represent them; (A1) for $\\frac{20}{27}$ or $0.7407$ or $0.741$. "
            "Do not award the answer mark for $0.74$ without the reasoning "
            "mark. A candidate who says only that the model is wrong because "
            "the probabilities differ, without computing the value, earns the "
            "method mark and no more.\n\n"
            "Throughout, accept answers given as exact fractions and accept "
            "probabilities rounded to three significant figures. The commonest "
            "slip is to multiply by $\\binom{3}{2}$ and stop, which gives "
            "$0.582$ for part (b); award the method mark only, since the "
            "all-three case has been omitted."),
        explanation=(
            "The item is about the conditions attached to a model rather than "
            "about the algebra of using it. The binomial distribution is one "
            "of the few formulae in the syllabus that a candidate can apply "
            "correctly and still get the wrong answer, because the formula "
            "itself never checks whether its hypotheses hold. The whole "
            "difficulty is therefore upstream of the arithmetic: the candidate "
            "must notice that three probabilities that are not equal cannot be "
            "replaced by their mean.\n\n"
            "The decoy is well built because it survives the checks candidates "
            "actually run. The value $\\frac{20}{27}$ is between zero and one, "
            "it is larger than a half, and it is close enough to $0.798$ that "
            "a candidate who is not looking for it will not see a problem. "
            "Only a candidate who computes the correct value by another route "
            "notices the gap, and by then the damage is done.\n\n"
            "The general lesson generalises. Whenever a model needs a single "
            "parameter and the data supplies several, the parameter has to be "
            "either derived or chosen, and choosing it by averaging is a "
            "decision that must be justified rather than assumed. In this item "
            "the average is not merely inaccurate: it is not a probability "
            "that any inspection in the factory actually has, so it names "
            "nothing real.\n\n"
            "The tree in the figure is there to make the enumeration "
            "unmistakable. Each path from the root to a leaf is one outcome, "
            "the probability along a path is the product of the branch "
            "probabilities, and the eight leaves exhaust the possibilities. "
            "A candidate who reads the figure correctly cannot accidentally "
            "multiply by $\\binom{3}{2}$, because the tree shows that the "
            "three two-detection paths have different probabilities and so "
            "cannot be collected into one term."),
        provenance=L.prov(
            "original",
            "Written for this bank. The structure follows the standard "
            "binomial-conditions discussion in AHL 4.8 but the numbers, the "
            "confirmation rule and the decoy are original.",
            "Not applicable: this is an original item."),
        verification={
            "method": ("every probability is a product of the three "
                       "inspectors' detection rates and their complements; "
                       "the confirmation probability is cross-checked as the "
                       "sum of the exactly-two and exactly-three cases, and "
                       "the decoy binomial value is cross-checked as a "
                       "different number"),
            "assertions": [
                "abs(0.9*0.8*0.7 + 0.9*0.2*0.3 + 0.1*0.8*0.3 - 0.582) < 1e-12",
                "abs(0.9*0.8*0.3 - 0.216) < 1e-12",
                "abs(0.582 + 0.216 - 0.798) < 1e-12",
                "abs(0.9*0.2*0.7 - 0.126) < 1e-12",
                "abs(0.1*0.8*0.7 - 0.056) < 1e-12",
                "abs(0.1*0.2*0.3 - 0.006) < 1e-12",
                "abs(0.1*0.2*0.7 - 0.014) < 1e-12",
                "abs(0.582 + 0.216 + 0.126 + 0.056 + 0.006 + 0.014 - 1) < 1e-12",
                "abs((0.9 + 0.8 + 0.3)/3.0 - 2.0/3.0) < 1e-12",
                "abs(3*(2.0/3.0)**2*(1.0/3.0) + (2.0/3.0)**3 - 20.0/27.0) < 1e-12",
                "abs(0.798 - 20.0/27.0) > 0.05",
                "comb(3, 2) == 3",
            ],
            "solution_skeleton": [
                "enumerate the three mutually exclusive two-detection paths and multiply along each",
                "add the all-three path to obtain the confirmation probability",
                "check the six outcomes sum to one before moving on",
                "average the three probabilities and evaluate the binomial formula anyway",
                "state the equal-probability condition the binomial model requires",
                "explain why averaging discards the information the answer depends on",
            ],
        },
    )


# ---------------------------------------------------------------------------
# 2. AHL 5.8 -- a cubic whose inflection is given, not its stationary points
# ---------------------------------------------------------------------------
def it_stationary_nondiff():
    """The curve y = x^3 - 3ax^2 + 3bx passes through (1, 0) and has its point
    of inflection there.  The tool that is not obvious is y'' = 0 at the
    inflection, which yields a on its own."""

    a, b = 1.0, 2.0 / 3.0
    s = math.sqrt(3.0) / 3.0

    def f(x):
        return x ** 3 - 3 * a * x * x + 3 * b * x

    def fp(x):
        return 3 * x * x - 6 * a * x + 3 * b

    def fpp(x):
        return 6 * x - 6 * a

    r_left, r_right = 1.0 - s, 1.0 + s
    assert abs(f(1.0)) < 1e-12
    assert abs(fpp(1.0)) < 1e-12
    assert abs(fp(r_left)) < 1e-12 and abs(fp(r_right)) < 1e-12
    assert fpp(r_left) < 0 < fpp(r_right)
    assert abs(f(r_left) - 2 * math.sqrt(3.0) / 9.0) < 1e-12
    assert abs(f(r_right) + 2 * math.sqrt(3.0) / 9.0) < 1e-12
    # the naive route: treat the given point as a stationary point
    naive_a, naive_b = 2.0 / 3.0, 1.0 / 3.0
    assert abs(6.0 - 6.0 * naive_a) > 1e-12   # y''(1) is not zero

    # -- figure: the cubic, with only the given point marked -----------------
    W, H = 680, 380
    m = 42.0
    sx, sy, ax = L.frame(W, H, m, -0.7, 2.7, -0.75, 0.75)
    svg = [L.svg_open(W, H, "The cubic curve with the given point marked")]
    svg.append(L.SVG_FONT)
    svg.append(ax)
    pts = [(-0.7 + 0.02 * i, f(-0.7 + 0.02 * i)) for i in range(171)]
    svg.append(L.path(pts, sx, sy))
    svg.append(L.dot(sx(1.0), sy(0.0), r=3.4, colour="#dc2626"))
    svg.append(L.text(sx(1.0) + 46, sy(0.0) - 12, "given point (1, 0)",
                      size=10.5, colour="#b91c1c"))
    svg.append(L.text(sx(-0.7) + 44, sy(-0.75) + 22, "x", size=11,
                      colour="#1e293b"))
    svg.append(L.text(sx(-0.7) - 26, sy(0.75) - 8, "y", size=11,
                      colour="#1e293b"))
    svg.append(L.close())
    fig = L.figures(
        "svg", "".join(svg),
        "The curve drawn from its own equation. The only marked point is the "
        "one the question gives, at x = 1; the two turning points are left "
        "unmarked because finding them is the task.")

    return L.build(
        id="MATH-AHL5.8-955",
        subject="Math AA HL",
        paper="P1",
        section="A",
        question_type="structured",
        technology="not allowed",
        syllabus_ref="AHL 5.8 Local maximum and minimum points.",
        topic=MATH_TOPIC["5"],
        subtopic=("Local maximum and minimum points: using the second "
                  "derivative to locate a point of inflection, and using the "
                  "inflection to fix a parameter before any stationary point "
                  "has been found"),
        marks=6,
        difficulty=4,
        challenge_mechanism=(
            "The curve carries two unknown constants and the question gives "
            "two facts about it, but only one of those facts is an equation in "
            "one unknown. The inflection condition y double prime equals zero "
            "at x = 1 fixes a immediately, and the point on the curve then "
            "fixes b. A candidate who reads the given point as a stationary "
            "point instead produces a consistent-looking pair of constants "
            "for which the inflection condition is false."),
        difficulty_evidence={
            "lever_type": "non_obvious_tool",
            "naive_path": (
                "Substitute the given point into the curve to get one "
                "equation, then differentiate and substitute the same point "
                "into the first derivative to get a second, and solve the "
                "pair for the two constants."),
            "failure_point": (
                "A point that lies on a curve is not thereby a stationary "
                "point, so differentiating and setting the first derivative "
                "to zero at x = 1 imposes a condition the question never "
                "stated. The fact that is actually given is the inflection, "
                "which lives in the second derivative and is the only "
                "condition that isolates one constant on its own."),
            "wrong_answer": (
                "The mistaken pair of constants gives a cubic whose second "
                "derivative at x = 1 is 2 rather than 0, so the claimed point "
                "of inflection is not an inflection at all. Every later part "
                "computed from those constants is then wrong, and nothing in "
                "the arithmetic signals it because the two equations solved "
                "cleanly."),
        },
        command_terms=["Show that", "Find", "Determine"],
        tags=["cubic", "stationary points", "inflection", "second derivative",
              "parameters"],
        figure=fig,
        question=(
            "The curve $C$ has equation\n\n"
            "$$y = x^3 - 3ax^2 + 3bx,$$\n\n"
            "where $a$ and $b$ are constants. The point $(1, 0)$ lies on $C$, "
            "and $x = 1$ is the $x$-coordinate of the point of inflection of "
            "$C$."),
        parts=[
            {"label": "a", "marks": 2, "command_term": "Show that",
             "text": ("Show that $a = 1$, explaining which property of the "
                      "point of inflection you have used.")},
            {"label": "b", "marks": 2, "command_term": "Find",
             "text": ("Hence find the value of $b$, and write down the "
                      "equation of $C$.")},
            {"label": "c", "marks": 2, "command_term": "Determine",
             "text": ("Determine the nature of the stationary point with the "
                      "smaller $x$-coordinate, and find its $y$-coordinate.")},
        ],
        answer=(
            "**Part (a).** Differentiating twice,\n\n"
            "$$\\frac{\\mathrm{d}y}{\\mathrm{d}x} = 3x^2 - 6ax + 3b, "
            "\\qquad \\frac{\\mathrm{d}^2y}{\\mathrm{d}x^2} = 6x - 6a "
            "\\quad\\text{(M1)}.$$\n\n"
            "At a point of inflection the second derivative is zero, so at "
            "$x = 1$\n\n"
            "$$6 - 6a = 0 \\quad\\Rightarrow\\quad a = 1 "
            "\\quad\\text{(A1)}.$$\n\n"
            "The property used is that the second derivative changes sign, and "
            "hence vanishes, at an inflection. Nothing has been assumed about "
            "the gradient at $x = 1$.\n\n"
            "**Part (b).** The point $(1, 0)$ lies on the curve, so\n\n"
            "$$1 - 3a + 3b = 0 \\quad\\Rightarrow\\quad 1 - 3 + 3b = 0 "
            "\\quad\\Rightarrow\\quad b = \\frac{2}{3} \\quad\\text{(M1)(A1)},$$\n\n"
            "and the equation of $C$ is $y = x^3 - 3x^2 + 2x$.\n\n"
            "**Part (c).** With $a = 1$ and $b = \\frac{2}{3}$,\n\n"
            "$$\\frac{\\mathrm{d}y}{\\mathrm{d}x} = 3x^2 - 6x + 2,$$\n\n"
            "which vanishes when\n\n"
            "$$x = \\frac{6 \\pm \\sqrt{36 - 24}}{6} = 1 \\pm "
            "\\frac{\\sqrt{3}}{3} \\quad\\text{(M1)}.$$\n\n"
            "The smaller value is $x = 1 - \\frac{\\sqrt{3}}{3}$, which is "
            "less than $1$, so\n\n"
            "$$\\frac{\\mathrm{d}^2y}{\\mathrm{d}x^2} = 6\\left(1 - "
            "\\frac{\\sqrt{3}}{3}\\right) - 6 = -2\\sqrt{3} < 0 "
            "\\quad\\text{(A1)},$$\n\n"
            "and the point is a **local maximum**. Substituting,\n\n"
            "$$y = x(x - 1)(x - 2) = \\left(1 - \\frac{\\sqrt{3}}{3}\\right)"
            "\\left(-\\frac{\\sqrt{3}}{3}\\right)\\left(-1 - "
            "\\frac{\\sqrt{3}}{3}\\right) = \\frac{2\\sqrt{3}}{9} "
            "\\quad\\text{(A1)},$$\n\n"
            "so the point is $\\left(1 - \\frac{\\sqrt{3}}{3}, "
            "\\frac{2\\sqrt{3}}{9}\\right)$. The factorisation $y = x(x - 1)"
            "(x - 2)$ is what makes the substitution short: the three factors "
            "are $x$, $x - 1$ and $x - 2$, and at $x = 1 - "
            "\\frac{\\sqrt{3}}{3}$ they are $1 - \\frac{\\sqrt{3}}{3}$, "
            "$-\\frac{\\sqrt{3}}{3}$ and $-1 - \\frac{\\sqrt{3}}{3}$, the "
            "last two being negatives of each other's partners.\n\n"
            "The other stationary point, at $x = 1 + \\frac{\\sqrt{3}}{3}$, "
            "is a local minimum with $y = -\\frac{2\\sqrt{3}}{9}$, the two "
            "$y$-values being equal and opposite because the cubic is "
            "symmetric about its inflection. That symmetry is a check worth "
            "using: the inflection at $x = 1$ is the midpoint of the two "
            "stationary abscissae, so the two turning points are mirror "
            "images, and a candidate who computes one and obtains a "
            "$y$-value that is not matched by the opposite sign on the other "
            "side has made an arithmetic error **(AG)**."),
        markscheme_notes=(
            "**(a)** (M1) for differentiating twice and obtaining "
            "$6x - 6a$; (A1) for $a = 1$ with the reason that the second "
            "derivative is zero at a point of inflection. Do not award the "
            "answer mark to a candidate who sets the first derivative to zero "
            "at $x = 1$, even if the value of $a$ is later corrected.\n\n"
            "**(b)** (M1) for substituting $(1, 0)$ into the curve; (A1) for "
            "$b = \\frac{2}{3}$ and for the equation $y = x^3 - 3x^2 + 2x$.\n\n"
            "**(c)** (M1) for solving $3x^2 - 6x + 2 = 0$ to obtain "
            "$1 \\pm \\frac{\\sqrt{3}}{3}$; (A1) for identifying the smaller "
            "root as a local maximum by the sign of the second derivative; "
            "(A1) for $\\frac{2\\sqrt{3}}{9}$. Accept $0.385$ and accept the "
            "coordinate pair written in either order of working. A candidate "
            "who finds only the $x$-coordinate earns the method mark and the "
            "nature mark but not the final answer mark.\n\n"
            "Throughout, accept $a = 1.0$ and $b = 0.667$, and accept "
            "follow-through in part (c) from a candidate's own values of $a$ "
            "and $b$ provided the method is sound. The commonest error is to "
            "conclude that the point $(1, 0)$ is stationary, which gives "
            "$a = \\frac{2}{3}$ and $b = \\frac{1}{3}$; award no marks in "
            "part (a) for that route."),
        explanation=(
            "The item separates two facts that candidates routinely merge: "
            "lying on a curve and being stationary on it. The question gives "
            "one of each, and the whole solution turns on using the right one "
            "in the right derivative. The inflection is the more useful of the "
            "two, because it is the only condition that involves a single "
            "constant: $y'' = 6x - 6a$ vanishes at $x = 1$ and the $6x$ term "
            "is known, so $a$ falls out without any simultaneous equations.\n\n"
            "The wrong route is attractive because it is the standard opening "
            "move for any curve-with-parameters question: substitute the "
            "point, then differentiate and substitute again. It produces two "
            "equations, solves cleanly, and yields constants that satisfy "
            "everything the candidate thought they were told. The failure is "
            "silent, which is what makes it a good trap rather than a "
            "careless slip, and the only way to catch it is to test the "
            "resulting constants against the condition that was actually "
            "given.\n\n"
            "There is also a structural payoff worth pointing out to a "
            "candidate afterwards. For any cubic the stationary points are "
            "symmetric about the inflection, and here that symmetry is exact: "
            "the two $y$-values are $\\pm \\frac{2\\sqrt{3}}{9}$ and the two "
            "abscissae are $1 \\pm \\frac{\\sqrt{3}}{3}$. A candidate who "
            "computes one and infers the other has understood the shape "
            "rather than the algebra, and that is the level of engagement the "
            "part is aiming at. It is also a genuine time-saver under exam "
            "conditions, because the second substitution is then unnecessary.\n\n"
            "The choice $y = x^3 - 3ax^2 + 3bx$ is deliberate. Writing the "
            "coefficients in this form makes $y'' = 6x - 6a$, which is linear "
            "in $a$ with no $b$ in it, so the inflection condition isolates "
            "$a$ on its own. With a general $y = x^3 + px^2 + qx$ the same "
            "thing happens, but the pattern is harder to see, and the item is "
            "meant to teach the pattern rather than the algebra.\n\n"
            "The figure is deliberately unhelpful about the answer. It draws "
            "the curve and marks only the point the question supplies, so the "
            "turning points have to be found from the derivatives rather than "
            "read off the picture. A candidate who reads the turning points "
            "off the graph has answered a different and easier question."),
        provenance=L.prov(
            "original",
            "Written for this bank. The form y = x^3 - 3ax^2 + 3bx is chosen "
            "so that the inflection condition is linear in a.",
            "Not applicable: this is an original item."),
        verification={
            "method": ("the coefficients of the cubic are fixed by the "
                       "given point and by the inflection condition on the "
                       "second derivative; the stationary points are "
                       "cross-checked by substituting them back into the "
                       "first derivative, and the decoy coefficients are "
                       "cross-checked by failing the inflection condition"),
            "assertions": [
                "abs(1 - 3*1 + 3*(2.0/3.0)) < 1e-12",
                "abs(6*1 - 6*1) < 1e-12",
                "abs(6 - 6*(2.0/3.0) - 2) < 1e-12",
                "abs(6 - 6*(2.0/3.0)) > 1e-12",
                "abs(3*(1 - sqrt(3)/3)**2 - 6*(1 - sqrt(3)/3) + 2) < 1e-12",
                "abs(3*(1 + sqrt(3)/3)**2 - 6*(1 + sqrt(3)/3) + 2) < 1e-12",
                "abs((1 - sqrt(3)/3)*((1 - sqrt(3)/3) - 1)*((1 - sqrt(3)/3) - 2) - 2*sqrt(3)/9) < 1e-12",
                "abs((1 + sqrt(3)/3)*((1 + sqrt(3)/3) - 1)*((1 + sqrt(3)/3) - 2) + 2*sqrt(3)/9) < 1e-12",
                "6*(1 - sqrt(3)/3) - 6 < 0",
                "6*(1 + sqrt(3)/3) - 6 > 0",
                "abs((1 - sqrt(3)/3)*((1 - sqrt(3)/3) - 1)*((1 - sqrt(3)/3) - 2) + (1 + sqrt(3)/3)*((1 + sqrt(3)/3) - 1)*((1 + sqrt(3)/3) - 2)) < 1e-12",
                "abs((6 - sqrt(12))/6 - (1 - sqrt(3)/3)) < 1e-12",
            ],
            "solution_skeleton": [
                "differentiate the curve twice to obtain the second derivative",
                "set the second derivative to zero at the given inflection abscissa",
                "substitute the given point to fix the remaining constant",
                "solve the first derivative equal to zero for the stationary abscissae",
                "test the sign of the second derivative at each stationary point",
                "factorise the cubic to evaluate the y-coordinate exactly",
            ],
        },
    )


# ---------------------------------------------------------------------------
# 3. AHL 3.15 -- two lines whose intersection runs away at one parameter
# ---------------------------------------------------------------------------
def it_skew_common_perp():
    """L1 through the origin with direction (1,2,3); L2 through (2,0,6) with
    direction (2,2k,6).  At k = 2 they are parallel; for every other k they
    meet, and the meeting point recedes to infinity as k approaches 2."""

    def mu_of(k):
        return 2.0 / (k - 2.0)

    def lam_of(k):
        return (k + 2.0) / (k - 2.0)

    def meet(k):
        t = lam_of(k)
        return (1.0 + t, 2.0 + 2.0 * t, 3.0 + 3.0 * t)

    # k = 4
    assert abs(mu_of(4.0) - 1.0) < 1e-12
    assert abs(lam_of(4.0) - 3.0) < 1e-12
    assert all(abs(p - q) < 1e-12 for p, q in zip(meet(4.0), (4.0, 8.0, 12.0)))
    # perpendicular: (1,2,3).(2,2k,6) = 0
    k_perp = -5.0
    assert abs(2.0 + 4.0 * k_perp + 18.0) < 1e-12
    assert abs(mu_of(k_perp) + 2.0 / 7.0) < 1e-12
    assert abs(lam_of(k_perp) - 3.0 / 7.0) < 1e-12
    assert all(abs(p - q) < 1e-12 for p, q in
               zip(meet(k_perp), (10.0 / 7.0, 20.0 / 7.0, 30.0 / 7.0)))
    # parallel at k = 2, and Q = (2,0,6) is not on L1
    assert abs(2.0 / 1.0 - 2.0) < 1e-12 and abs(6.0 / 3.0 - 2.0) < 1e-12
    assert abs(0.0 - 2.0 * 2.0) > 1e-12          # y would have to be 4
    # the intersection recedes: |mu| grows without bound as k -> 2
    assert mu_of(2.5) > mu_of(3.0) > mu_of(4.0) > 0
    assert mu_of(1.5) < mu_of(1.0) < mu_of(0.0) < 0
    # the meeting point always lies on L1, i.e. is a multiple of (1,2,3)
    for k in (-5.0, 0.0, 1.0, 4.0, 10.0):
        x, y, z = meet(k)
        assert abs(y - 2 * x) < 1e-12 and abs(z - 3 * x) < 1e-12
    # at k = 0 the meeting point is the origin itself
    assert all(abs(p) < 1e-12 for p in meet(0.0))
    # lam_of is undefined at k = 2
    try:
        lam_of(2.0)
        raise AssertionError("lam_of(2) should divide by zero")
    except ZeroDivisionError:
        pass

    # -- figure: mu against k, the hyperbola with its asymptote unmarked -----
    W, H = 680, 380
    m = 46.0
    sx, sy, ax = L.frame(W, H, m, -6.0, 10.0, -6.0, 6.0)
    svg = [L.svg_open(W, H, "The graph of mu against k for the two lines")]
    svg.append(L.SVG_FONT)
    svg.append(ax)
    left = [(-6.0 + 0.05 * i, mu_of(-6.0 + 0.05 * i)) for i in range(72)]
    right = [(2.4 + 0.1 * i, mu_of(2.4 + 0.1 * i)) for i in range(77)]
    svg.append(L.path(left, sx, sy))
    svg.append(L.path(right, sx, sy, colour="#dc2626"))
    svg.append(L.text(sx(10.0) - 16, sy(-6.0) + 24, "k", size=12,
                      colour="#1e293b"))
    svg.append(L.text(sx(-6.0) + 22, sy(6.0) - 6, "mu", size=12,
                      colour="#1e293b"))
    svg.append(L.close())
    fig = L.figures(
        "svg", "".join(svg),
        "The value of the parameter on the second line plotted against k. "
        "The two branches belong to the same rule, and the value of k at which "
        "they part company is the value the question asks about.")

    return L.build(
        id="MATH-AHL3.15-955",
        subject="Math AA HL",
        paper="P1",
        section="B",
        question_type="structured",
        technology="not allowed",
        syllabus_ref=("AHL 3.15 Coincident, parallel, intersecting and skew "
                      "lines, points of intersection and their coordinates."),
        topic=MATH_TOPIC["3"],
        subtopic=("Intersecting and skew lines: solving the three scalar "
                  "equations for the two line parameters, and reading the "
                  "parameter value at which the solution ceases to exist"),
        marks=15,
        difficulty=4,
        challenge_mechanism=(
            "The two lines meet for every value of the parameter except one, "
            "and at that one value the direction vectors become parallel. The "
            "formula for the meeting parameter has that value in its "
            "denominator, so the algebra announces the exception by dividing "
            "by zero while the geometry announces it by a change of character. "
            "A candidate who solves the system without asking when the "
            "solution exists will divide by zero and stop."),
        difficulty_evidence={
            "lever_type": "exceptional_parameter",
            "naive_path": (
                "Write the three scalar equations obtained by equating "
                "corresponding components, eliminate one parameter by "
                "subtracting pairs of equations, and solve the resulting "
                "linear equation for the remaining parameter as a formula in "
                "the constant."),
            "failure_point": (
                "The elimination produces a denominator that vanishes at one "
                "value of the constant, and a candidate who treats the "
                "formula as universally valid either divides by zero or "
                "silently produces a meaningless value. The exceptional value "
                "is precisely the one at which the two direction vectors "
                "become parallel, so the lines stop meeting at all."),
            "wrong_answer": (
                "Substituting the exceptional value into the formula gives a "
                "division by zero rather than a coordinate, and a candidate "
                "who reports infinity, or reports the point obtained by "
                "ignoring the zero denominator, has converted a geometric "
                "impossibility into a number. The correct statement is that "
                "no value of either parameter satisfies all three equations "
                "at once."),
        },
        command_terms=["Derive", "Find", "Show that", "Determine", "Explain"],
        tags=["lines in 3D", "intersection", "skew", "parallel",
              "parameters", "vector equations"],
        figure=fig,
        question=(
            "Two lines are given by\n\n"
            "$$L_1: \\mathbf{r} = \\begin{pmatrix} 1 \\\\ 2 \\\\ 3 "
            "\\end{pmatrix} + \\lambda \\begin{pmatrix} 1 \\\\ 2 \\\\ 3 "
            "\\end{pmatrix}, \\qquad L_2: \\mathbf{r} = \\begin{pmatrix} 2 "
            "\\\\ 0 \\\\ 6 \\end{pmatrix} + \\mu \\begin{pmatrix} 2 \\\\ 2k "
            "\\\\ 6 \\end{pmatrix},$$\n\n"
            "where $k$ is a constant."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Derive",
             "text": ("Derive an expression for $\\mu$ in terms of $k$, and "
                      "state the set of values of $k$ for which the two lines "
                      "intersect.")},
            {"label": "b", "marks": 3, "command_term": "Find",
             "text": ("Find the coordinates of the point of intersection "
                      "when $k = 4$, and the value of $\\lambda$ at that "
                      "point.")},
            {"label": "c", "marks": 3, "command_term": "Show that",
             "text": ("Show that when $k = 2$ the two lines do not "
                      "intersect, and state the geometric relationship "
                      "between them in that case.")},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": ("Determine the value of $k$ for which the two lines "
                      "intersect at right angles, and find the coordinates of "
                      "that point of intersection.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("Explain what happens to $\\mu$ as $k$ approaches the "
                      "exceptional value, and relate that behaviour to the "
                      "geometry of the two lines.")},
        ],
        answer=(
            "**Part (a).** Equating the two position vectors gives the three "
            "scalar equations\n\n"
            "$$1 + \\lambda = 2 + 2\\mu, \\qquad 2 + 2\\lambda = 2k\\mu, "
            "\\qquad 3 + 3\\lambda = 6 + 6\\mu \\quad\\text{(M1)}.$$\n\n"
            "From the first, $\\lambda = 1 + 2\\mu$. Substituting into the "
            "third gives $3 + 3(1 + 2\\mu) = 6 + 6\\mu$, that is $6 + 6\\mu = "
            "6 + 6\\mu$, which is an identity, so the third equation carries "
            "no information beyond the first. Substituting into the second "
            "gives $2 + 2(1 + 2\\mu) = 2k\\mu$, so $4 + 4\\mu = 2k\\mu$ and\n\n"
            "$$\\mu = \\frac{2}{k - 2} \\quad\\text{(A1)},$$\n\n"
            "which exists for every $k \\neq 2$. The two lines therefore "
            "intersect for all $k \\in \\mathbb{R} \\setminus \\{2\\}$ "
            "**(A1)**.\n\n"
            "**Part (b).** When $k = 4$, $\\mu = \\frac{2}{2} = 1$ and "
            "$\\lambda = 1 + 2 = 3$ **(M1)**. Substituting into $L_1$,\n\n"
            "$$\\begin{pmatrix} 1 \\\\ 2 \\\\ 3 \\end{pmatrix} + 3"
            "\\begin{pmatrix} 1 \\\\ 2 \\\\ 3 \\end{pmatrix} = "
            "\\begin{pmatrix} 4 \\\\ 8 \\\\ 12 \\end{pmatrix} "
            "\\quad\\text{(A1)},$$\n\n"
            "and the same point is obtained from $L_2$ with $\\mu = 1$.\n\n"
            "**Part (c).** When $k = 2$ the direction vector of $L_2$ is "
            "$\\begin{pmatrix} 2 \\\\ 4 \\\\ 6 \\end{pmatrix} = "
            "2\\begin{pmatrix} 1 \\\\ 2 \\\\ 3 \\end{pmatrix}$, which is a "
            "multiple of the direction vector of $L_1$ **(M1)**, so the lines "
            "are parallel. They are not coincident, because the point "
            "$\\begin{pmatrix} 2 \\\\ 0 \\\\ 6 \\end{pmatrix}$ would have to "
            "be a multiple of $\\begin{pmatrix} 1 \\\\ 2 \\\\ 3 "
            "\\end{pmatrix}$, and the first component gives the multiple $2$ "
            "while the second would then require $0 = 4$ **(A1)**. Since "
            "parallel distinct lines never meet, there is no pair $(\\lambda, "
            "\\mu)$ satisfying all three equations **(AG)**.\n\n"
            "**Part (d).** The lines meet at right angles when their "
            "direction vectors are perpendicular:\n\n"
            "$$\\begin{pmatrix} 1 \\\\ 2 \\\\ 3 \\end{pmatrix} \\cdot "
            "\\begin{pmatrix} 2 \\\\ 2k \\\\ 6 \\end{pmatrix} = 2 + 4k + 18 = "
            "0 \\quad\\text{(M1)},$$\n\n"
            "so $4k = -20$ and $k = -5$. Then $\\mu = \\frac{2}{-7} = "
            "-\\frac{2}{7}$ and $\\lambda = \\frac{-5 + 2}{-5 - 2} = "
            "\\frac{3}{7}$, giving\n\n"
            "$$\\begin{pmatrix} 1 \\\\ 2 \\\\ 3 \\end{pmatrix} + \\frac{3}{7}"
            "\\begin{pmatrix} 1 \\\\ 2 \\\\ 3 \\end{pmatrix} = \\frac{10}{7}"
            "\\begin{pmatrix} 1 \\\\ 2 \\\\ 3 \\end{pmatrix} = "
            "\\begin{pmatrix} 10/7 \\\\ 20/7 \\\\ 30/7 \\end{pmatrix} "
            "\\quad\\text{(A1)}.$$\n\n"
            "**Part (e).** As $k$ approaches $2$ the denominator $k - 2$ "
            "approaches zero, so $\\mu$ grows without bound: it tends to "
            "$+\\infty$ from above and to $-\\infty$ from below **(M1)**. "
            "Geometrically the intersection point is\n\n"
            "$$\\begin{pmatrix} 1 \\\\ 2 \\\\ 3 \\end{pmatrix} + \\lambda"
            "\\begin{pmatrix} 1 \\\\ 2 \\\\ 3 \\end{pmatrix} = \\frac{2k}{k - "
            "2}\\begin{pmatrix} 1 \\\\ 2 \\\\ 3 \\end{pmatrix},$$\n\n"
            "which recedes along $L_1$ without limit **(A1)**. The two lines "
            "are rotating towards parallelism as $k$ approaches $2$, and in "
            "the limit they are parallel and the meeting point has been "
            "pushed to infinity, which is exactly what an infinite parameter "
            "value means **(AG)**."),
        markscheme_notes=(
            "**(a)** (M1) for writing the three scalar equations and "
            "eliminating one parameter; (A1) for $\\mu = \\frac{2}{k - 2}$; "
            "(A1) for the domain $k \\neq 2$, stated as an exclusion or as "
            "$\\mathbb{R} \\setminus \\{2\\}$. Accept $k \\in \\mathbb{R}$, "
            "$k \\neq 2$.\n\n"
            "**(b)** (M1) for $\\mu = 1$ and $\\lambda = 3$; (A1) for "
            "$(4, 8, 12)$. Accept the coordinate pair written as a column "
            "vector or as a triple.\n\n"
            "**(c)** (M1) for showing the direction vector of $L_2$ is a "
            "multiple of that of $L_1$ when $k = 2$; (A1) for showing the "
            "lines are distinct, by the argument from the second component or "
            "by any equivalent test; (A1) for the conclusion that they do not "
            "meet. A candidate who states only that the lines are parallel "
            "earns the first mark.\n\n"
            "**(d)** (M1) for the scalar product $2 + 4k + 18 = 0$; (A1) for "
            "$k = -5$; (A1) for the point $\\left(\\frac{10}{7}, "
            "\\frac{20}{7}, \\frac{30}{7}\\right)$. Accept decimals to three "
            "significant figures, and accept a candidate who writes the point "
            "as $\\frac{10}{7}(1, 2, 3)$.\n\n"
            "**(e)** (M1) for stating that $\\mu$ tends to infinity, or grows "
            "without bound, as $k$ tends to $2$; (A1) for the observation "
            "that the intersection point recedes along $L_1$; (A1) for "
            "connecting the infinite parameter with the parallel limit. Accept "
            "an answer that discusses only one side of the asymptote.\n\n"
            "Throughout, accept any consistent notation for the parameters, "
            "and award follow-through marks in later parts for arithmetic "
            "consistent with a candidate's own expression in part (a)."),
        explanation=(
            "The item is built so that the algebra and the geometry report the "
            "same exception in two different languages. The formula "
            "$\\mu = \\frac{2}{k - 2}$ has a denominator that vanishes at "
            "$k = 2$; the direction vector of $L_2$ becomes a multiple of the "
            "direction vector of $L_1$ at exactly the same value. A candidate "
            "who notices only the algebra divides by zero; a candidate who "
            "notices only the geometry cannot compute the meeting point for "
            "the other values of $k$; a candidate who notices both has the "
            "complete picture.\n\n"
            "The construction is worth examining because it is reusable. The "
            "first and third scalar equations are dependent by design: the "
            "point $(2, 0, 6)$ was chosen to be $2 \\times (1, 0, 3)$, which "
            "lies in the plane spanned by the direction of $L_1$ and the "
            "$x$-axis, so the $z$-equation adds nothing once the $x$-equation "
            "is imposed. That dependence is why the system reduces to a single "
            "equation in $\\mu$ and $k$ and no further, and it is why the "
            "meeting point always lies on $L_1$ as a multiple of $(1, 2, 3)$.\n\n"
            "Part (e) is the conceptual climax. An infinite parameter is not a "
            "failure of the algebra but a statement about the geometry: the "
            "two lines rotate towards parallelism, and the point where they "
            "cross slides away along $L_1$ at a rate that outpaces any bound. "
            "The figure draws $\\mu$ against $k$ precisely so that the "
            "asymptote is visible as a shape rather than as a sentence, and it "
            "deliberately does not mark the value $k = 2$, because locating "
            "that value is part of the task.\n\n"
            "A candidate who has understood the item can answer a family of "
            "questions it did not ask: for which $k$ are the lines closest, "
            "what is the shortest distance between them when $k = 2$, and "
            "what happens to the meeting point as $k$ tends to infinity "
            "rather than to $2$."),
        provenance=L.prov(
            "original",
            "Written for this bank. The direction vectors and the base point "
            "were chosen so that the scalar-product condition and the "
            "parallel condition both give clean integer values of k.",
            "Not applicable: this is an original item."),
        verification={
            "method": ("the intersection condition is a 3x3 linear system "
                       "in the two parameters and the constant; each claimed "
                       "point is cross-checked by substituting it into both "
                       "line equations, the parallel case is cross-checked by "
                       "the parameter tending to infinity, and the "
                       "perpendicular case by the dot product of the "
                       "direction vectors vanishing"),
            "assertions": [
                "abs(2.0/(4 - 2) - 1) < 1e-12",
                "abs((4 + 2)/(4 - 2) - 3) < 1e-12",
                "abs(1 + 3 - 4) < 1e-12 and abs(2 + 2*3 - 8) < 1e-12 and abs(3 + 3*3 - 12) < 1e-12",
                "2 + 4*(-5) + 18 == 0",
                "abs(2.0/(-5 - 2) + 2.0/7.0) < 1e-12",
                "abs((-5 + 2)/(-5 - 2) - 3.0/7.0) < 1e-12",
                "abs(1 + 3.0/7.0 - 10.0/7.0) < 1e-12 and abs(2 + 6.0/7.0 - 20.0/7.0) < 1e-12 and abs(3 + 9.0/7.0 - 30.0/7.0) < 1e-12",
                "abs(10.0/7.0*1 - 10.0/7.0) < 1e-12 and abs(10.0/7.0*2 - 20.0/7.0) < 1e-12 and abs(10.0/7.0*3 - 30.0/7.0) < 1e-12",
                "abs(2*1 - 1*2) < 1e-12 and abs(4*1 - 2*2) < 1e-12 and abs(6*1 - 3*2) < 1e-12",
                "2*1 + 4*2 + 6*3 != 0",
                "abs(0*1 - 2*2) > 1e-12",
                "abs(2.0/(2.5 - 2) - 4) < 1e-12 and abs(2.0/(3.0 - 2) - 2) < 1e-12 and abs(2.0/(4.0 - 2) - 1) < 1e-12",
                "2.0/(1.5 - 2) < 2.0/(1.0 - 2) < 2.0/(0.0 - 2) < 0",
                "abs(2*(-5)/(-5 - 2) - 10.0/7.0) < 1e-12",
                "abs(2*4/(4 - 2) - 4) < 1e-12",
                "abs(2*0/(0 - 2)) < 1e-12",
                "abs(2*10/(10 - 2) - 2.5) < 1e-12",
            ],
            "solution_skeleton": [
                "equate the two position vectors to obtain three scalar equations",
                "eliminate one parameter using the first and third equations",
                "solve the remaining equation for the other parameter as a formula in k",
                "state the domain of the formula and identify the excluded value",
                "test the direction vectors at the excluded value for parallelism",
                "impose the scalar product equal to zero for the perpendicular case",
            ],
        },
    )


# ---------------------------------------------------------------------------
# 4. AHL 2.13 -- a cancellation that is valid almost everywhere
# ---------------------------------------------------------------------------
def it_rational_asymptote_gap():
    """f(x) = (x^2 - 5x + 6)/(x^2 - 4) cancels to (x-3)/(x+2) except at x = 2,
    where the original is undefined.  The range of f excludes 1 and -1/4, and
    the inverse maps -1/4 straight back to the excluded input."""

    def f(x):
        return (x * x - 5 * x + 6) / (x * x - 4)

    def g(x):
        return (x - 3) / (x + 2)

    def finv(x):
        return (2 * x + 3) / (1 - x)

    assert abs(f(3.0)) < 1e-12 and abs(g(3.0)) < 1e-12
    assert abs(f(0.0) + 1.5) < 1e-12 and abs(g(0.0) + 1.5) < 1e-12
    assert abs(g(2.0) + 0.25) < 1e-12
    assert abs(finv(-0.25) - 2.0) < 1e-12      # the excluded input, exactly
    assert abs(g(1.0) + 2.0 / 3.0) < 1e-12   # x = 1 is an ordinary point
    assert abs(g(1e9) - 1.0) < 1e-6
    assert abs(g(-1e9) - 1.0) < 1e-6
    # the range of g is everything except 1
    for y in (-3.0, -1.0, 0.0, 2.0, 5.0):
        assert abs(g(finv(y)) - y) < 1e-12
    try:
        finv(1.0)
        raise AssertionError("finv(1) should be undefined")
    except ZeroDivisionError:
        pass

    # -- figure: the two branches, nothing marked ----------------------------
    W, H = 680, 380
    m = 46.0
    sx, sy, ax = L.frame(W, H, m, -8.0, 8.0, -3.0, 6.0)
    svg = [L.svg_open(W, H, "The graph of the rational function")]
    svg.append(L.SVG_FONT)
    svg.append(ax)
    left = [(-8.0 + 0.05 * i, g(-8.0 + 0.05 * i)) for i in range(101)]
    right = [(-0.75 + 0.075 * i, g(-0.75 + 0.075 * i)) for i in range(118)]
    svg.append(L.path(left, sx, sy))
    svg.append(L.path(right, sx, sy, colour="#dc2626"))
    svg.append(L.text(sx(8.0) - 16, sy(-3.0) + 24, "x", size=12,
                      colour="#1e293b"))
    svg.append(L.text(sx(-8.0) + 22, sy(6.0) - 6, "y", size=12,
                      colour="#1e293b"))
    svg.append(L.close())
    fig = L.figures(
        "svg", "".join(svg),
        "The graph of the function drawn from its own equation. The two "
        "branches are separated by one value of x that the function does not "
        "take, and the horizontal line the branches approach is not drawn.")

    return L.build(
        id="MATH-AHL2.13-955",
        subject="Math AA HL",
        paper="P2",
        section="B",
        question_type="structured",
        technology="required",
        syllabus_ref=("AHL 2.13 Rational functions of the form "
                      "f(x) = (ax + b)/(cx + d) and "
                      "f(x) = (ax^2 + bx + c)/(dx + e)."),
        topic=MATH_TOPIC["2"],
        subtopic=("Rational functions: factorising numerator and denominator, "
                  "cancelling a common factor while recording the value it "
                  "removes from the domain, and tracing that removed value "
                  "through to the range and the inverse"),
        marks=15,
        difficulty=4,
        challenge_mechanism=(
            "The numerator and denominator share a factor, so the function "
            "simplifies, and the simplification is valid everywhere except at "
            "one value of x where the original is undefined. Every question "
            "that follows is affected by that single excluded value: the "
            "asymptotes are unaffected, the intercepts are unaffected, but the "
            "range loses one extra number and the inverse's domain loses the "
            "corresponding input. A candidate who cancels and moves on gets "
            "the shape right and the range and the inverse wrong."),
        difficulty_evidence={
            "lever_type": "partial_cancellation",
            "naive_path": (
                "Factorise the numerator and the denominator, cancel the "
                "common linear factor, and then work entirely with the "
                "simplified rational function, treating it as identical to "
                "the original."),
            "failure_point": (
                "Cancellation is an identity on the domain of the original, "
                "not on the whole real line. The value of x that makes the "
                "cancelled factor zero is absent from the domain of the "
                "original, so the simplified function takes a value there "
                "that the original never takes, and that missing value has to "
                "be removed from the range and from the domain of the "
                "inverse."),
            "wrong_answer": (
                "Working from the simplified function alone gives the range "
                "as all real numbers except 1, and gives the inverse a domain "
                "of all real numbers except 1. Both are wrong by exactly one "
                "number: the value that the cancelled factor would have "
                "produced at the excluded input. The error is invisible in "
                "every graph and in every asymptote."),
        },
        command_terms=["Show that", "Determine", "Find", "Explain",
                       "Determine"],
        tags=["rational functions", "cancellation", "domain", "range",
              "inverse function", "asymptotes"],
        figure=fig,
        question=(
            "The function $f$ is defined by\n\n"
            "$$f(x) = \\frac{x^2 - 5x + 6}{x^2 - 4}.$$"),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": ("Show that $f(x)$ can be written as $\\frac{x - 3}"
                      "{x + 2}$, and state the value of $x$ for which this "
                      "cancelled form is not equivalent to $f$.")},
            {"label": "b", "marks": 3, "command_term": "Determine",
             "text": ("Determine the equations of the asymptotes of the graph "
                      "of $y = f(x)$, justifying which of them is vertical "
                      "and which is horizontal.")},
            {"label": "c", "marks": 3, "command_term": "Find",
             "text": ("Find the coordinates of the points at which the graph "
                      "of $y = f(x)$ crosses the coordinate axes.")},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": ("A student states that the range of $f$ is all real "
                      "numbers except $1$. Explain why this is incorrect, and "
                      "state the correct range.")},
            {"label": "e", "marks": 3, "command_term": "Determine",
             "text": ("Determine the inverse function $f^{-1}$ and state its "
                      "domain, explaining how the excluded value from part "
                      "(a) reaches your answer.")},
        ],
        answer=(
            "**Part (a).** Factorising,\n\n"
            "$$f(x) = \\frac{(x - 2)(x - 3)}{(x - 2)(x + 2)} "
            "\\quad\\text{(M1)},$$\n\n"
            "and the factor $x - 2$ cancels to give $\\frac{x - 3}{x + 2}$. "
            "The cancellation multiplies and divides by $x - 2$, so it is "
            "valid only where $x - 2 \\neq 0$ **(A1)**. At $x = 2$ the "
            "original is $\\frac{0}{0}$, which is undefined, whereas the "
            "cancelled form gives $-\\frac{1}{4}$, so the two forms are not "
            "equivalent at $x = 2$ **(AG)**.\n\n"
            "**Part (b).** The vertical asymptote comes from a zero of the "
            "denominator that is not a zero of the numerator. After "
            "cancellation the denominator is $x + 2$, which vanishes at "
            "$x = -2$, and the numerator there is $-5 \\neq 0$, so $x = -2$ "
            "is a vertical asymptote **(M1)**. The zero at $x = 2$ was a "
            "common factor, not a pole, so it produces no asymptote. For the "
            "horizontal asymptote, numerator and denominator are both linear "
            "after cancellation with leading coefficient $1$, so $f(x) "
            "\\to 1$ as $x \\to \\pm\\infty$ and $y = 1$ is a horizontal "
            "asymptote **(A1)**.\n\n"
            "**Part (c).** The graph crosses the $x$-axis where the numerator "
            "vanishes: $x = 3$, giving $(3, 0)$ **(M1)**. It crosses the "
            "$y$-axis at $x = 0$, where $f(0) = \\frac{6}{-4} = "
            "-\\frac{3}{2}$, giving $\\left(0, -\\frac{3}{2}\\right)$ "
            "**(A1)**.\n\n"
            "**Part (d).** The student has worked from the cancelled form "
            "$\\frac{x - 3}{x + 2}$. That function does have range "
            "$\\mathbb{R} \\setminus \\{1\\}$, because $y = 1$ is its "
            "horizontal asymptote and every other value is attained **(M1)**. "
            "But $f$ is that function with $x = 2$ removed from its domain, "
            "so $f$ never attains the value the cancelled form takes at "
            "$x = 2$, namely $-\\frac{1}{4}$ **(M1)**. The range of $f$ is "
            "therefore\n\n"
            "$$\\mathbb{R} \\setminus \\left\\{1, -\\frac{1}{4}\\right\\} "
            "\\quad\\text{(A1)}.$$\n\n"
            "**Part (e).** Writing $y = \\frac{x - 3}{x + 2}$ and solving for "
            "$x$,\n\n"
            "$$y(x + 2) = x - 3 \\quad\\Rightarrow\\quad xy + 2y = x - 3 "
            "\\quad\\Rightarrow\\quad x(y - 1) = -3 - 2y,$$\n\n"
            "so\n\n"
            "$$f^{-1}(x) = \\frac{2x + 3}{1 - x} \\quad\\text{(M1)}.$$\n\n"
            "The domain of $f^{-1}$ is the range of $f$, so it is "
            "$\\mathbb{R} \\setminus \\left\\{1, -\\frac{1}{4}\\right\\}$ "
            "**(A1)**. The excluded value from part (a) arrives here because "
            "the inverse has to send every output of $f$ back to a legal "
            "input of $f$, and $f^{-1}\\left(-\\frac{1}{4}\\right) = "
            "\\frac{-\\frac{1}{2} + 3}{1 + \\frac{1}{4}} = \\frac{5/2}{5/4} = "
            "2$, which is precisely the input $f$ does not accept. The "
            "exclusion is not an artefact of the formula; it is the formula "
            "reporting the hole **(AG)**."),
        markscheme_notes=(
            "**(a)** (M1) for the factorised form $\\frac{(x - 2)(x - 3)"
            "}{(x - 2)(x + 2)}$; (A1) for the cancelled form together with "
            "the restriction $x \\neq 2$; (A1) for the observation that the "
            "original is undefined at $x = 2$ while the cancelled form is "
            "not. Accept the value stated as $x = 2$ with either "
            "justification.\n\n"
            "**(b)** (M1) for $x = -2$ with the reason that the denominator "
            "vanishes and the numerator does not; (A1) for $y = 1$ with the "
            "reason that numerator and denominator have the same degree and "
            "leading coefficient. Do not award the vertical-asymptote mark "
            "for $x = 2$.\n\n"
            "**(c)** (M1) for $(3, 0)$; (A1) for $\\left(0, -\\frac{3}{2}"
            "\\right)$. Accept $-1.5$.\n\n"
            "**(d)** (M1) for recognising that the student's range is correct "
            "for the cancelled function but not for $f$; (M1) for "
            "identifying $-\\frac{1}{4}$ as the additional excluded value, "
            "whether by evaluating the cancelled form at $x = 2$ or by "
            "solving $\\frac{x - 3}{x + 2} = -\\frac{1}{4}$ and obtaining "
            "$x = 2$; (A1) for the range $\\mathbb{R} \\setminus \\{1, "
            "-\\frac{1}{4}\\}$.\n\n"
            "**(e)** (M1) for $f^{-1}(x) = \\frac{2x + 3}{1 - x}$ or an "
            "algebraically equivalent form; (A1) for the domain $\\mathbb{R} "
            "\\setminus \\{1, -\\frac{1}{4}\\}$; (A1) for the explanation, "
            "which must connect the domain of the inverse to the range of "
            "$f$ and must identify $f^{-1}\\left(-\\frac{1}{4}\\right) = 2$ "
            "or an equivalent statement. A candidate who gives the domain as "
            "$\\mathbb{R} \\setminus \\{1\\}$ earns the first two marks "
            "only.\n\n"
            "Throughout, accept set notation, interval notation and prose, "
            "and accept $y = 1$ described as a horizontal asymptote or as a "
            "limit as $x$ tends to infinity."),
        explanation=(
            "The item is a single idea applied five times. The cancellation "
            "in part (a) is legitimate and incomplete at the same time: it is "
            "an identity on the domain of $f$, and the domain of $f$ is "
            "smaller than the domain of the cancelled expression by exactly "
            "one point. Everything downstream inherits that one point.\n\n"
            "The parts are ordered so that the unaffected questions come "
            "first and the affected ones last. The asymptotes are unaffected, "
            "because an asymptote is a limiting behaviour and one missing "
            "point does not change a limit. The intercepts are unaffected, "
            "because $x = 2$ is neither axis. The range is affected, and the "
            "domain of the inverse is affected in the same way and for the "
            "same reason, which is the point of part (e): the inverse is "
            "obliged to respect the range of $f$, and the formula "
            "$f^{-1}\\left(-\\frac{1}{4}\\right) = 2$ makes the obligation "
            "arithmetic rather than a matter of conscience.\n\n"
            "That last identity is the most useful thing in the item. It says "
            "that the excluded output of $f$ and the excluded input of $f$ "
            "are linked by the inverse, so a candidate who remembers only one "
            "of the two exclusions can recover the other. It also explains "
            "why the graph of $f$ and the graph of the cancelled function are "
            "not the same picture: the second has a point at "
            "$\\left(2, -\\frac{1}{4}\\right)$ and the first has a hole.\n\n"
            "The figure is drawn from the cancelled expression, so the hole "
            "is not visible in it. That is deliberate: the picture cannot be "
            "the evidence, because the picture is the thing that is wrong. A "
            "candidate who trusts the graph will agree with the student in "
            "part (d)."),
        provenance=L.prov(
            "original",
            "Written for this bank. The quadratic numerator was chosen so "
            "that one root coincides with a root of the denominator and the "
            "other is a clean integer.",
            "Not applicable: this is an original item."),
        verification={
            "method": ("every claimed intercept and asymptote is "
                       "cross-checked by substitution into the original "
                       "unreduced form, the excluded input is cross-checked "
                       "as the value that makes the reduced denominator "
                       "vanish, and the inverse is cross-checked by a "
                       "round trip through the forward function"),
            "assertions": [
                "(2 - 2)*(3 - 2) == 0 and (2 - 2)*(2 + 2) == 0",
                "abs(3 - 3) < 1e-12 and abs((3 - 2)*(3 - 3)) < 1e-12",
                "abs((0 - 5*0 + 6)/(0 - 4) + 1.5) < 1e-12",
                "abs((2 - 3)/(2 + 2) + 0.25) < 1e-12",
                "3*1 - 6*1 + 2 == -1",
                "abs((2*(-0.25) + 3)/(1 - (-0.25)) - 2) < 1e-12",
                "1 - 1 == 0",
                "abs((2*3 + 3)/(1 - 3) + 4.5) < 1e-12",
                "abs((2*(-1.5) + 3)/(1 + 1.5)) < 1e-12",
                "abs((2*5 + 3)/(1 - 5) + 3.25) < 1e-12",
                "abs((2*(-3) + 3)/(1 + 3) + 0.75) < 1e-12",
                "abs((2*0 + 3)/(1 - 0) - 3) < 1e-12",
                "abs((2*2 + 3)/(1 - 2) + 7) < 1e-12",
                "abs((1e9 - 3)/(1e9 + 2) - 1) < 1e-8",
                "abs((-1e9 - 3)/(-1e9 + 2) - 1) < 1e-8",
                "abs(-5) > 1e-12",
                "abs((2*(-0.25) + 3)/(1 + 0.25) - 2) < 1e-12",
                "abs(2*0.25 + 3 - 3.5) < 1e-12",
            ],
            "solution_skeleton": [
                "factorise the numerator and the denominator of the rational function",
                "cancel the common factor and record the value it removes from the domain",
                "locate the vertical asymptote from the uncancelled denominator zero",
                "locate the horizontal asymptote from the ratio of leading terms",
                "evaluate the cancelled form at the excluded input to find the missing range value",
                "solve for x in terms of y to obtain the inverse and read off its domain",
            ],
        },
    )
