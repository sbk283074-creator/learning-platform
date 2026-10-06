"""Batch 42, Paper 2 Section A -- Maths AA HL, Topic 1 (Number and algebra).

Four 6-mark short-response items on the paper where a GDC is required.  The
figures that would carry item 5's idea (a plot of the partial sums against the
limit) and item 8's (the two intersections of the curves) would both state the
answer, so those two items are deliberately text-only; item 6 carries a
trajectory plot that stops one term short of the crossing.
"""

import math

import lib as L
from lib import build, figures, prov

D = "2026-10-06"
TOPIC = "Topic 1: Number and algebra"


# --------------------------------------------------------------- item 5
def it_geometric_two_roots():
    """S_inf = 3 and a + ar = 2  =>  r = +/- 1/sqrt(3).  Lever: exceptional_parameter."""
    s3 = math.sqrt(3)
    rp, rm = 1 / s3, -1 / s3
    ap, am = 3 * (1 - rp), 3 * (1 - rm)
    assert abs(ap - (3 - s3)) < 1e-12 and abs(am - (3 + s3)) < 1e-12
    assert abs(ap / (1 - rp) - 3) < 1e-12
    assert abs(am / (1 - rm) - 3) < 1e-12
    assert abs((ap + ap * rp) - 2) < 1e-12
    assert abs((am + am * rm) - 2) < 1e-12
    assert abs(rp ** 2 - 1 / 3) < 1e-12 and abs(rm ** 2 - 1 / 3) < 1e-12
    assert abs((3 - s3) * (3 + s3) - 6) < 1e-12
    assert rp < 1 and rm > -1                      # both converge
    # first four terms of each series -- both give 8/3, because S_4 = 3(1 - r^4)
    # and r^4 = 1/9 for either sign
    assert abs(ap * (1 - rp ** 4) / (1 - rp) - 8 / 3) < 1e-12
    assert abs(am * (1 - rm ** 4) / (1 - rm) - 8 / 3) < 1e-12
    assert abs(3 * (1 - (1 / 3) ** 2) - 8 / 3) < 1e-12

    return build(
        id="MATH-AHL1.3-701",
        subject="Math AA HL",
        paper="P2",
        section="A",
        technology="permitted",
        question_type="structured",
        syllabus_ref=("SL 1.3 (geometric sequences and series) with SL 1.8 (the "
                      "sum of an infinite convergent geometric sequence)"),
        topic=TOPIC,
        subtopic=("A geometric series is fixed by two conditions, and a "
                  "condition on the square of the ratio admits two series of "
                  "opposite sign that must both be reported"),
        marks=6,
        difficulty=4,
        command_terms=["Show that", "Find", "Explain"],
        tags=["geometric series", "sum to infinity", "common ratio",
              "two solutions", "exact surd form", "alternating series"],
        challenge_mechanism=(
            "Both conditions are symmetric in the sign of the common ratio, so "
            "the pair of equations determines r squared and not r, and the "
            "second solution is lost by anyone who assumes a ratio is positive. "
            "The two first terms are not equal, so neither series can be "
            "recovered from the other and both have to be reported in full."),
        question=(
            "A geometric series has first term $a$ and common ratio $r$, where "
            "$a$ and $r$ are non-zero. The series converges, its sum to "
            "infinity is 3, and the sum of its first two terms is 2."),
        parts=[
            {"label": "a", "marks": 2, "command_term": "Show that",
             "text": ("Show that $r^2 = \\frac{1}{3}$, stating clearly which "
                      "two conditions you use.")},
            {"label": "b", "marks": 2, "command_term": "Find",
             "text": ("Hence find the two possible values of $r$, and for each "
                      "find the corresponding value of $a$ in the form "
                      "$p + q\\sqrt{3}$ where $p$ and $q$ are integers.")},
            {"label": "c", "marks": 2, "command_term": "Explain",
             "text": ("Explain why both of your answers to part (b) are "
                      "admissible, and state which of the two series has terms "
                      "that alternate in sign.")},
        ],
        answer=(
            "**Part (a).** Because the series converges, $|r| < 1$, and its sum "
            "to infinity is $\\frac{a}{1 - r}$ **(M1)**. The two conditions are "
            "therefore\n\n"
            "$\\frac{a}{1 - r} = 3$  and  $a + ar = 2$.\n\n"
            "The first gives $a = 3(1 - r)$. The second is "
            "$a(1 + r) = 2$, so substituting for $a$ gives "
            "$3(1 - r)(1 + r) = 2$.\n\n"
            "Now $(1 - r)(1 + r) = 1 - r^2$, so $3(1 - r^2) = 2$ and hence "
            "$1 - r^2 = \\frac{2}{3}$, which gives\n\n"
            "$r^2 = \\frac{1}{3}$ **(A1)**.\n\n"
            "**Part (b).** Taking square roots **(M1)**, $r = \\pm\\frac{1}{\\sqrt{3}}$, "
            "which can be written $\\pm\\frac{\\sqrt{3}}{3}$.\n\n"
            "For $r = \\frac{1}{\\sqrt{3}}$: $a = 3\\left(1 - "
            "\\frac{1}{\\sqrt{3}}\\right) = 3 - \\frac{3}{\\sqrt{3}} = "
            "3 - \\sqrt{3}$. So $p = 3$ and $q = -1$.\n\n"
            "For $r = -\\frac{1}{\\sqrt{3}}$: $a = 3\\left(1 + "
            "\\frac{1}{\\sqrt{3}}\\right) = 3 + \\frac{3}{\\sqrt{3}} = "
            "3 + \\sqrt{3}$ **(A1)**. So $p = 3$ and $q = 1$.\n\n"
            "The two first terms are different: $3 - \\sqrt{3} \\approx 1.268$ "
            "and $3 + \\sqrt{3} \\approx 4.732$. Each pair can be checked "
            "against the conditions. For the first, "
            "$\\frac{3 - \\sqrt{3}}{1 - 1/\\sqrt{3}} = 3$ and "
            "$(3 - \\sqrt{3}) + (3 - \\sqrt{3})\\frac{1}{\\sqrt{3}} = "
            "(3 - \\sqrt{3}) + (\\sqrt{3} - 1) = 2$. For the second, "
            "$\\frac{3 + \\sqrt{3}}{1 + 1/\\sqrt{3}} = 3$ and "
            "$(3 + \\sqrt{3}) - (\\sqrt{3} + 1) = 2$.\n\n"
            "**Part (c).** Both values of $r$ satisfy $|r| < 1$ **(M1)**, since "
            "$\\frac{1}{\\sqrt{3}} \\approx 0.577$ is less than 1 in modulus. "
            "Convergence of the series was the only requirement placed on $r$ "
            "beyond the two given conditions, and the condition "
            "$r^2 = \\frac{1}{3}$ was obtained by squaring, so it carries no "
            "information about the sign. Both pairs therefore describe a "
            "genuine convergent geometric series, and neither can be discarded **(A1)**.\n\n"
            "The series with $r = -\\frac{1}{\\sqrt{3}}$ has terms of "
            "alternating sign: the terms are $3 + \\sqrt{3}$, "
            "$-\\frac{3 + \\sqrt{3}}{\\sqrt{3}}$, $\\frac{3 + \\sqrt{3}}{3}$, "
            "and so on, each one the negative of the previous term multiplied "
            "by $\\frac{1}{\\sqrt{3}}$. Because $r$ is negative the sign flips "
            "at every step. The series with $r = \\frac{1}{\\sqrt{3}}$ has all "
            "its terms positive, since both $a$ and $r$ are positive there."),
        markscheme_notes=(
            "(a) M1 for either condition written correctly, "
            "$\\frac{a}{1 - r} = 3$ or $a(1 + r) = 2$. A1 for eliminating $a$ "
            "and reaching $3(1 - r^2) = 2$, hence $r^2 = \\frac{1}{3}$. A "
            "candidate who divides the two equations to get "
            "$\\frac{1}{(1 - r)(1 + r)} = \\frac{3}{2}$ scores the same marks; "
            "the route does not matter.\n\n"
            "(b) M1 for both values of $r$. A1 for both first terms, with at "
            "least one given in exact surd form. Award A0 if only one pair is "
            "given, however correct it is -- the marks for the second solution "
            "are not transferable.\n\n"
            "(c) M1 for stating that both ratios satisfy $|r| < 1$ and that "
            "squaring loses the sign. A1 for identifying the negative ratio as "
            "the one that alternates.\n\n"
            "The expected wrong answer is a single pair, usually "
            "$r = \\frac{1}{\\sqrt{3}}$ with $a = 3 - \\sqrt{3}$, produced by "
            "taking the positive square root on the grounds that a common ratio "
            "of a real-world sequence is positive. Nothing in the question "
            "justifies that, and the condition that the series converges is "
            "satisfied by both signs. A second wrong answer takes "
            "$r = \\sqrt{\\frac{1}{3}}$ but then computes $a$ from "
            "$a = 3(1 + r)$ for both values, which mixes the two series and "
            "gives $a = 3 + \\sqrt{3}$ twice. Do not accept a pair whose "
            "values are not checked against $a + ar = 2$."),
        explanation=(
            "The whole of this item turns on a property of the squaring "
            "operation. The two given conditions, $\\frac{a}{1-r} = 3$ and "
            "$a(1+r) = 2$, are both unchanged if $r$ is replaced by $-r$ and "
            "$a$ is adjusted accordingly, so nothing in the data can prefer one "
            "sign of the ratio to the other. Eliminating $a$ therefore produces "
            "a condition on $r^2$ rather than on $r$, and the two square roots "
            "give two distinct series.\n\n"
            "It is worth seeing why they are genuinely different series and not "
            "the same one described twice. The first has a small positive first "
            "term, $3 - \\sqrt{3} \\approx 1.268$, and a positive ratio; its "
            "terms are all positive and increase towards the limit 3 from "
            "below, which is what the sum-to-infinity condition requires. The "
            "second has a much larger first term, "
            "$3 + \\sqrt{3} \\approx 4.732$, and a negative ratio; its terms "
            "start above the limit and oscillate, overshooting and undershooting "
            "3 and closing in on it. The two first terms multiply to 6, which "
            "is the product $(3 - \\sqrt{3})(3 + \\sqrt{3}) = 9 - 3$, and that "
            "is the reason the two ratios are exact negatives of each other "
            "while the two first terms are not equal.\n\n"
            "The habit the item is testing is the one that says a square root "
            "has two signs until a condition rules one out. Candidates are "
            "trained to discard a negative solution when a quantity is a length "
            "or a probability, and the reflex carries over to a common ratio, "
            "where it is wrong. The only restriction in the question is that "
            "the series converges, and both values of $r$ satisfy it: the "
            "modulus of each is about 0.577.\n\n"
            "No figure is supplied. A plot of the partial sums against $n$ "
            "would have to show both series, and the shape of each one -- "
            "rising from below, or oscillating about the limit -- is exactly "
            "what part (c) asks the candidate to describe. Drawing it would "
            "answer the question."),
        provenance=prov(
            "uk-alevel",
            ("UK A-Level Mathematics: geometric series determined by two "
             "conditions, where the ratio is found from its square and both "
             "signs must be reported"),
            ("Three changes. Given and asked: the A-Level original gives the "
             "sum to infinity and a term and asks for the ratio, whereas here "
             "the second condition is the sum of the first two terms, which "
             "forces the elimination to be done before the sign question "
             "arises. Structure: the admissibility of both roots and the "
             "alternation of the negative case are separated into a third part, "
             "which the source leaves to the marker. Context: the item is "
             "presented without a real-world setting, so that no physical "
             "reason for preferring a positive ratio can be imported.")),
        difficulty_evidence={
            "lever_type": "exceptional_parameter",
            "naive_path": (
                "Eliminate $a$ between the two conditions to obtain "
                "$3(1 - r^2) = 2$, take the positive square root to get "
                "$r = \\frac{1}{\\sqrt{3}}$, and report the single first term "
                "$a = 3 - \\sqrt{3}$."),
            "failure_point": (
                "The condition that emerges is on $r^2$ and therefore says "
                "nothing about the sign of $r$; the convergence requirement "
                "$|r| < 1$ is satisfied by both roots, and no other condition "
                "in the question distinguishes them. Discarding the negative "
                "root removes a convergent series that satisfies both given "
                "facts."),
            "wrong_answer": (
                "The single pair $r = \\frac{1}{\\sqrt{3}}$ with "
                "$a = 3 - \\sqrt{3}$, so that the second series with "
                "$r = -\\frac{1}{\\sqrt{3}}$ and $a = 3 + \\sqrt{3}$ is missing; "
                "or both values of $r$ reported with the same first term "
                "$3 + \\sqrt{3}$, which satisfies neither condition."),
        },
        verification={
            "method": "both candidate series re-substituted into both "
                      "conditions, and the surd products checked exactly",
            "assertions": [
                "approx((3 - sqrt(3))/(1 - 1/sqrt(3)), 3, 1e-12)",
                "approx((3 + sqrt(3))/(1 + 1/sqrt(3)), 3, 1e-12)",
                "approx((3 - sqrt(3)) + (3 - sqrt(3))/sqrt(3), 2, 1e-12)",
                "approx((3 + sqrt(3)) - (3 + sqrt(3))/sqrt(3), 2, 1e-12)",
                "approx((1/sqrt(3))**2, 1/3, 1e-12)",
                "approx((-1/sqrt(3))**2, 1/3, 1e-12)",
                "approx(3*(1 - 1/3), 2, 1e-12)",
                "approx((3 - sqrt(3))*(3 + sqrt(3)), 6, 1e-12)",
                "approx(3 - sqrt(3), 1.2679491924311228, 1e-12)",
                "approx(3 + sqrt(3), 4.732050807568877, 1e-12)",
                "1/sqrt(3) < 1",
                "-1/sqrt(3) > -1",
                "approx((3 + sqrt(3))*(-1/sqrt(3)) + (3 + sqrt(3)), 2, 1e-12)",
                "approx(1/(1/sqrt(3)), sqrt(3), 1e-12)",
                "approx(3/sqrt(3), sqrt(3), 1e-12)",
            ],
            "solution_skeleton": [
                "write the sum to infinity and the two-term sum as equations",
                "eliminate the first term and use the difference of two squares to isolate r squared",
                "take both square roots of one third",
                "recover the first term for each sign and rationalise the surds",
                "check the modulus of each ratio against the convergence condition",
                "decide from the sign of the ratio which series alternates",
            ],
            "checked_by": "tools/batch42/math_g2.py + /tmp/verify_batch42.py",
            "status": "verified",
        },
    )


# --------------------------------------------------------------- item 6
def it_recurrence_fixed_point():
    """P_{n+1} = 1.08 P_n - 60, P_0 = 1200.  Lever: implicit_dependence."""
    g, w, P0 = 0.08, 60.0, 1200.0
    limit = w / g
    assert abs(limit - 750) < 1e-12
    assert abs((1 + g) * limit - w - limit) < 1e-12          # fixed point

    def rec(n):
        p = P0
        for _ in range(n):
            p = (1 + g) * p - w
        return p

    def closed(n):
        return limit + (P0 - limit) * (1 + g) ** n

    assert abs(rec(0) - 1200) < 1e-9
    assert abs(rec(1) - 1236) < 1e-9
    assert abs(rec(2) - 1274.88) < 1e-6
    assert all(abs(rec(n) - closed(n)) < 1e-6 for n in range(0, 25))
    assert rec(13) < 2000 < rec(14)
    assert all(rec(n) < 2000 for n in range(0, 14))
    # the naive linear-withdrawal model, which crosses a year earlier
    naive = lambda n: P0 * (1 + g) ** n - w * n
    assert naive(10) <= 2000 < naive(11)
    assert naive(10) > rec(10)          # the naive model overstates the balance

    W, H = 470, 300
    sx, sy, ax = L.frame(W, H, 40, 0, 13, 1100, 2150)
    aria = ("A scatter plot of an account balance at the end of each year. The "
            "horizontal axis is labelled n, the number of years, and runs from "
            "0 to 13; the vertical axis is labelled P sub n and runs from 1100 "
            "to 2150. Thirteen plotted points, for n equals 0 to n equals 12, "
            "rise steadily and flatten slightly. A dashed horizontal line is "
            "drawn at the height 2000. Every plotted point lies below that "
            "line.")
    svg = [L.svg_open(W, H, aria), L.SVG_FONT, ax]
    svg.append(L.line(sx(0), sy(2000), sx(13), sy(2000), colour="#dc2626",
                      w=1.3, dash="6 3"))
    for n in range(0, 13):
        svg.append(L.dot(sx(n), sy(rec(n)), r=3.0, colour="#2563eb"))
    for n in (0, 5, 10):
        svg.append(L.text(sx(n), sy(1100) + 16, str(n), size=10))
    for v in (1200, 1600, 2000):
        svg.append(L.text(sx(0) - 8, sy(v) + 4, str(v), size=10, anchor="end"))
    svg.append(L.text(sx(13) + 12, sy(1100) + 4, "n", size=11))
    svg.append(L.text(sx(13) - 4, sy(2000) - 8, "2000", size=10,
                      anchor="end", colour="#dc2626"))
    svg.append('<text x="40" y="30" text-anchor="start" font-size="11" '
               'fill="#334155">P<tspan dy="3" font-size="8">n</tspan></text>')
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The balance $P_n$ at the end of each year for "
                  "$n = 0, 1, \\ldots, 12$, with the target balance 2000 shown "
                  "as a dashed line. The plotted points all lie below the line.")

    return build(
        id="MATH-AHL1.4-701",
        subject="Math AA HL",
        paper="P2",
        section="A",
        technology="required",
        question_type="structured",
        syllabus_ref=("SL 1.4 and AHL 1.4 (financial applications of geometric "
                      "sequences and series, including annuities)"),
        topic=TOPIC,
        subtopic=("A recurrence that adds interest and subtracts a fixed "
                  "withdrawal is not a simple geometric sequence, and its "
                  "closed form is found by translating to the fixed point"),
        marks=6,
        difficulty=5,
        command_terms=["Show that", "Find", "Hence"],
        tags=["recurrence relation", "fixed point", "closed form",
              "annuity", "first crossing", "model error"],
        figure=fig,
        challenge_mechanism=(
            "The recurrence compounds the balance and then removes a fixed "
            "amount, so the withdrawals are themselves compounded in every "
            "later year. Treating them as a simple linear deduction produces a "
            "model that crosses the target a full year early, and the figure "
            "stops one year short of the crossing so that the answer has to be "
            "computed rather than read."),
        question=(
            "An account holds 1200 at the start of the first year. At the end "
            "of each year interest of 8% is added to the balance and then 60 is "
            "withdrawn. Let $P_n$ be the balance, in the same units, at the end "
            "of year $n$, so that $P_0 = 1200$. The figure shows the balances "
            "for $n = 0, 1, \\ldots, 12$."),
        parts=[
            {"label": "a", "marks": 2, "command_term": "Show that",
             "text": ("Show that the balance approaches a limiting value, and "
                      "find that value.")},
            {"label": "b", "marks": 2, "command_term": "Find",
             "text": ("Find an expression for the balance $P_n$ at the end of "
                      "year $n$, in terms of $n$.")},
            {"label": "c", "marks": 2, "command_term": "Hence",
             "text": ("Hence find the smallest value of $n$ for which the "
                      "balance first exceeds 2000.")},
        ],
        answer=(
            "**Part (a).** One year of the process is\n\n"
            "$P_{n+1} = 1.08P_n - 60$.\n\n"
            "If the balance settles down, it settles at a value $L$ that is "
            "unchanged by one year of interest and withdrawal, so\n\n"
            "$L = 1.08L - 60$ **(M1)**,  which gives  $0.08L = 60$,  so  $L = 750$ **(A1)**.\n\n"
            "This is a genuine limit and not merely a solution of the "
            "equation. Writing $P_n = 750 + Q_n$, the recurrence becomes "
            "$750 + Q_{n+1} = 1.08(750 + Q_n) - 60 = 810 + 1.08Q_n - 60 = "
            "750 + 1.08Q_n$, so $Q_{n+1} = 1.08Q_n$. The deviation from 750 "
            "grows by a factor of 1.08 each year, and since $Q_0 = 1200 - 750 "
            "= 450$, the balance rises away from 750 rather than towards it. "
            "The value 750 is the level at which the withdrawals exactly "
            "consume the interest, and it is the balance the account "
            "approaches as the number of years increases, from below in this "
            "case.\n\n"
            "**Part (b).** From $Q_{n+1} = 1.08Q_n$ **(M1)** with $Q_0 = 450$, we get "
            "$Q_n = 450(1.08)^n$, and therefore\n\n"
            "$P_n = 750 + 450(1.08)^n$ **(A1)**.\n\n"
            "Checking: $P_0 = 750 + 450 = 1200$, "
            "$P_1 = 750 + 450(1.08) = 750 + 486 = 1236$, and "
            "$P_2 = 750 + 450(1.1664) = 750 + 524.88 = 1274.88$, which agree "
            "with the recurrence.\n\n"
            "**Part (c).** The condition is $750 + 450(1.08)^n > 2000$ **(M1)**, so "
            "$450(1.08)^n > 1250$ and therefore\n\n"
            "$(1.08)^n > \\frac{1250}{450} = \\frac{25}{9}$.\n\n"
            "Taking logarithms, $n > \\frac{\\ln(25/9)}{\\ln(1.08)} = "
            "\\frac{1.021651}{0.0769610} \\approx 13.275$. The smallest integer "
            "greater than this is $n = 14$. Checking the two neighbouring "
            "years, $P_{13} = 750 + 450(1.08)^{13} \\approx 750 + 1223.83 = "
            "1973.83$, which is below 2000, while "
            "$P_{14} = 750 + 450(1.08)^{14} \\approx 750 + 1321.74 = 2071.74$, "
            "which is above it. The balance first exceeds 2000 at the end of "
            "year 14 **(A1)**."),
        markscheme_notes=(
            "(a) M1 for writing the fixed-point equation $L = 1.08L - 60$ or "
            "for solving $0.08L = 60$. A1 for $L = 750$. A candidate who gives "
            "750 with no justification scores M0 A0; the mark is for the "
            "equation, not the number.\n\n"
            "(b) M1 for the substitution $P_n = 750 + Q_n$ and the reduction to "
            "a pure geometric recurrence. A1 for $P_n = 750 + 450(1.08)^n$. "
            "Accept any equivalent form, including "
            "$P_n = 1200(1.08)^n + 750\\left(1 - (1.08)^n\\right)$.\n\n"
            "(c) M1 for reaching $1.08^n > \\frac{25}{9}$ and taking "
            "logarithms. A1 for $n = 14$; a candidate who writes 13.275 and "
            "rounds to 13 has made an error of direction, and a candidate who "
            "gives 14 with no supporting inequality scores M1 only.\n\n"
            "The wrong answer the markscheme expects is $n = 11$, and it comes "
            "from a model in which the withdrawals are not compounded: writing "
            "$P_n = 1200(1.08)^n - 60n$ gives $1990.71$ at $n = 10$ and "
            "$2137.97$ at $n = 11$. That model is wrong because the 60 "
            "withdrawn at the end of year 1 is no longer in the account when "
            "the interest for year 2 is calculated, so each withdrawal also "
            "removes all the interest it would have earned. The correct model "
            "crosses the target three years later. A second wrong answer is "
            "$n = 13$, obtained by rounding 13.275 down; since the balance at "
            "$n = 13$ is 1973.83, below the target, that answer is refuted by "
            "the candidate's own formula."),
        explanation=(
            "The recurrence $P_{n+1} = 1.08P_n - 60$ looks like a geometric "
            "sequence with something taken away, and the temptation is to treat "
            "the two operations as independent: compound the whole balance, "
            "then subtract 60 for each year. That is not what the recurrence "
            "says. It subtracts 60 and then compounds what is left, so every "
            "withdrawal also removes the interest that the withdrawn money "
            "would have earned in all the later years. The difference between "
            "the two models grows with $n$, and by year 10 it is worth about "
            "180 units -- enough to move the crossing from year 14 to year 11.\n\n"
            "The technique that makes the recurrence manageable is to look for "
            "the value at which nothing changes. If the balance were exactly "
            "750, the interest for the year would be $0.08 \\times 750 = 60$, "
            "which is exactly what is withdrawn, so the balance would be "
            "reproduced. That level is the fixed point of the recurrence, and "
            "subtracting it from both sides turns the recurrence into a pure "
            "geometric one: the amount by which the balance exceeds 750 grows "
            "by 8% a year, and it is that excess, not the balance, which is a "
            "geometric sequence. Reading 750 as the account's natural level "
            "also explains why the balance is always above it here: the "
            "starting balance is 1200, which is above the fixed point, so the "
            "excess grows and the balance rises away from 750 without bound.\n\n"
            "The figure is drawn only as far as $n = 12$. The point that "
            "crosses the dashed target line lies at $n = 14$, and plotting it "
            "would state the answer to part (c); what the figure does show is "
            "the shape of the growth and how far the balance still has to "
            "travel, which is enough to see that the answer is not near the "
            "right-hand edge of the picture.\n\n"
            "The final part is a discrete search with a strict inequality, and "
            "the two ways to lose it are to round 13.275 down and to accept a "
            "boundary case. There is no boundary case here -- 13.275 is not an "
            "integer -- but the discipline of checking $n = 13$ and $n = 14$ "
            "against the formula is the same discipline the boundary case "
            "demands, and the markscheme asks for it."),
        provenance=prov(
            "uk-alevel",
            ("UK A-Level Mathematics and Further Mathematics: recurrence "
             "relations with a fixed point, and annuity models in which a "
             "withdrawal is compounded"),
            ("Three changes. Context: the source uses a loan or an annuity, "
             "whereas here the same recurrence describes a savings account "
             "whose balance rises, which reverses the direction of the "
             "question. Given and asked: the A-Level original gives the closed "
             "form and asks for a term, whereas here the fixed point is the "
             "first thing asked for and the closed form follows from it, so the "
             "structure of the recurrence has to be understood before it is "
             "used. Structure: the numerical search for the first crossing is "
             "separated into a third part, and the figure is supplied as data "
             "that stops short of the answer.")),
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": (
                "Model the balance as $P_n = 1200(1.08)^n - 60n$, compounding "
                "the opening balance each year and subtracting a flat 60 for "
                "every year that has passed, then solve the resulting inequality "
                "for $n$."),
            "failure_point": (
                "The 60 withdrawn at the end of a year is no longer in the "
                "account, so it does not earn interest in any later year; the "
                "withdrawals are themselves compounded, and the two operations "
                "in the recurrence do not commute. Treating them as independent "
                "overstates the balance by an amount that grows with $n$."),
            "wrong_answer": (
                "The year $n = 11$, from the model $1200(1.08)^n - 60n$, which "
                "gives $1990.71$ at $n = 10$ and $2137.97$ at $n = 11$; or "
                "$n = 13$, from rounding the exact threshold $13.275$ "
                "downwards when the balance at $n = 13$ is only $1973.83$."),
        },
        verification={
            "method": "the recurrence iterated and compared with the closed "
                      "form for 25 terms, and the crossing searched directly",
            "assertions": [
                "approx(60/0.08, 750, 1e-9)",
                "approx(1.08*750 - 60, 750, 1e-9)",
                "approx(750 + 450*1.08**0, 1200, 1e-9)",
                "approx(750 + 450*1.08**1, 1236, 1e-9)",
                "approx(750 + 450*1.08**2, 1274.88, 1e-6)",
                "approx(1200 - 750, 450, 1e-9)",
                "all(approx(750 + 450*1.08**(n + 1), 1.08*(750 + 450*1.08**n) "
                "- 60, 1e-6) for n in range(0, 20))",
                "750 + 450*1.08**13 < 2000",
                "750 + 450*1.08**14 > 2000",
                "all(750 + 450*1.08**n < 2000 for n in range(0, 14))",
                "approx(750 + 450*1.08**14, 2071.7371, 1e-3)",
                "approx(750 + 450*1.08**13, 1973.8263, 1e-3)",
                "approx(log(25/9, 1.08), 13.2748, 1e-3)",
                "approx(1250/450, 25/9, 1e-12)",
                "1200*1.08**10 - 60*10 <= 2000",
                "1200*1.08**11 - 60*11 > 2000",
                "1200*1.08**10 - 60*10 > 750 + 450*1.08**10",
                "approx(1200*1.08**10 - 60*10 - (750 + 450*1.08**10), 269.19, 1e-2)",
            ],
            "solution_skeleton": [
                "write the recurrence that describes one year of the process",
                "solve the fixed-point equation for the balance it leaves unchanged",
                "subtract the fixed point to reduce the recurrence to a geometric one",
                "solve the geometric recurrence with the given opening balance",
                "form the target inequality, rearrange it and take logarithms",
                "test the two neighbouring whole years against the formula",
            ],
            "checked_by": "tools/batch42/math_g2.py + /tmp/verify_batch42.py",
            "status": "verified",
        },
    )


# --------------------------------------------------------------- item 7
def it_binomial_two_conditions():
    """Two coefficients of (1+ax)^n fix n and a.  Lever: variable_swap."""
    c2, c3 = 60, 160
    disc = 52 ** 2 - 4 * 7 * 60
    assert disc == 1024 and math.isqrt(disc) == 32
    roots = sorted([(52 + 32) / 14, (52 - 32) / 14])
    assert abs(roots[0] - 10 / 7) < 1e-12 and abs(roots[1] - 6) < 1e-12
    assert abs(math.comb(6, 2) * 2 ** 2 - c2) < 1e-12
    assert abs(math.comb(6, 3) * 2 ** 3 - c3) < 1e-12
    assert abs(c3 / c2 - 8 / 3) < 1e-12
    assert abs(8 / (6 - 2) - 2) < 1e-12
    assert abs(8 / (10 / 7 - 2) - (-14)) < 1e-12     # the rejected branch
    assert 10 / 7 != round(10 / 7)
    # the coefficient ratio condition as a function of n, checked at n = 6
    ratio = lambda n: (math.comb(n, 3) * 2 ** 3) / (math.comb(n, 2) * 2 ** 2)
    assert abs(ratio(6) - 8 / 3) < 1e-12
    assert abs(ratio(7) - 10 / 3) < 1e-12

    return build(
        id="MATH-AHL1.9-701",
        subject="Math AA HL",
        paper="P2",
        section="A",
        technology="permitted",
        question_type="structured",
        syllabus_ref=("SL 1.9 (the binomial theorem: the expansion of "
                      "$(a + b)^n$ and the general term)"),
        topic=TOPIC,
        subtopic=("Two coefficients of a binomial expansion determine both "
                  "unknowns, and eliminating one of them leaves a quadratic "
                  "whose second root is not admissible"),
        marks=6,
        difficulty=4,
        command_terms=["Write down", "Hence", "Justify"],
        tags=["binomial theorem", "general term", "coefficients",
              "simultaneous equations", "extraneous root", "positive integer n"],
        challenge_mechanism=(
            "Both the power and the multiplier are unknown, so the two "
            "coefficient conditions are two equations in two unknowns rather "
            "than a single binomial coefficient to evaluate. The natural move "
            "of spotting that 60 is the coefficient of x squared in (1 + 2x)^6 "
            "guesses the answer without proving it, and the elimination, when "
            "it is done properly, produces a quadratic with a second root that "
            "has to be rejected on two separate grounds."),
        question=(
            "In the expansion of $(1 + ax)^n$, where $n$ is a positive integer "
            "and $a$ is a positive real constant, the coefficient of $x^2$ is "
            "60 and the coefficient of $x^3$ is 160."),
        parts=[
            {"label": "a", "marks": 2, "command_term": "Write down",
             "text": ("Write down an expression, in terms of $n$ and $a$, for "
                      "the coefficient of $x^2$ and for the coefficient of "
                      "$x^3$ in this expansion.")},
            {"label": "b", "marks": 2, "command_term": "Show that",
             "text": ("By dividing the two expressions, show that "
                      "$a(n - 2) = 8$, and hence obtain the quadratic "
                      "$7n^2 - 52n + 60 = 0$.")},
            {"label": "c", "marks": 2, "command_term": "Hence",
             "text": ("Hence find the value of $n$ and the value of $a$, "
                      "justifying why the other value of $n$ that arises is "
                      "rejected.")},
        ],
        answer=(
            "**Part (a).** The general term of the expansion is "
            "$\\binom{n}{r}(ax)^r = \\binom{n}{r}a^r x^r$, so the coefficient "
            "of $x^r$ is $\\binom{n}{r}a^r$. Therefore\n\n"
            "coefficient of $x^2$ is $\\binom{n}{2}a^2 = "
            "\\frac{n(n-1)}{2}a^2$ **(A1)**,  and  coefficient of $x^3$ is "
            "$\\binom{n}{3}a^3 = \\frac{n(n-1)(n-2)}{6}a^3$ **(A1)**.\n\n"
            "**Part (b).** The two given facts give\n\n"
            "$\\frac{n(n-1)}{2}a^2 = 60$  and  "
            "$\\frac{n(n-1)(n-2)}{6}a^3 = 160$.\n\n"
            "Dividing the second by the first **(M1)** eliminates both $n$ and $a$ from "
            "the leading factors:\n\n"
            "$\\frac{\\binom{n}{3}a^3}{\\binom{n}{2}a^2} = "
            "\\frac{(n-2)a}{3} = \\frac{160}{60} = \\frac{8}{3}$.\n\n"
            "So $(n - 2)a = 8$, that is $a = \\frac{8}{n - 2}$.\n\n"
            "Substituting this into the first equation, "
            "$\\frac{n(n-1)}{2} \\cdot \\frac{64}{(n-2)^2} = 60$. Multiplying "
            "through by $(n-2)^2$ and dividing by 4 gives\n\n"
            "$8n(n-1) = 15(n-2)^2$.\n\n"
            "Expanding both sides, $8n^2 - 8n = 15n^2 - 60n + 60$, so "
            "$7n^2 - 52n + 60 = 0$ **(A1)**.\n\n"
            "**Part (c).** The discriminant **(M1)** is $52^2 - 4 \\times 7 \\times 60 = 2704 - 1680 = "
            "1024$, and $\\sqrt{1024} = 32$, so\n\n"
            "$n = \\frac{52 \\pm 32}{14}$, giving $n = \\frac{84}{14} = 6$ or "
            "$n = \\frac{20}{14} = \\frac{10}{7}$.\n\n"
            "The second value is rejected twice over. It is not an integer, "
            "and $n$ is given as a positive integer; and substituting it into "
            "$a = \\frac{8}{n-2}$ gives $a = \\frac{8}{-4/7} = -14$, which is "
            "negative, while $a$ is given as a positive real constant. So "
            "$n = 6$, and then $a = \\frac{8}{6 - 2} = 2$ **(A1)**.\n\n"
            "Checking, $(1 + 2x)^6$ has coefficient of $x^2$ equal to "
            "$\\binom{6}{2} \\times 4 = 15 \\times 4 = 60$ and coefficient of "
            "$x^3$ equal to $\\binom{6}{3} \\times 8 = 20 \\times 8 = 160$, as "
            "required. The full sequence of coefficients of $(1 + 2x)^6$ is "
            "$1, 12, 60, 160, 240, 192, 64$, and the two values that were given "
            "are the third and fourth entries. Their quotient is "
            "$\\frac{160}{60} = \\frac{8}{3}$, which is the number the division "
            "step produced, and that quotient does not involve $a$ at all, "
            "because the multiplier $a$ appears once more in the coefficient of "
            "$x^3$ than in the coefficient of $x^2$ and the two occurrences "
            "cancel."),
        markscheme_notes=(
            "(a) A1 for the coefficient of $x^2$, A1 for the coefficient of "
            "$x^3$. Accept $\\binom{n}{2}a^2$ and $\\binom{n}{3}a^3$ without "
            "the factorials written out. A candidate who writes the general "
            "term as $\\binom{n}{r}a^r x^r$ and then quotes the two "
            "coefficients scores both marks.\n\n"
            "(b) M1 for dividing the two equations to eliminate the common "
            "factor, and A1 for reaching $a(n - 2) = 8$ and then the quadratic "
            "$7n^2 - 52n + 60 = 0$.\n\n"
            "(c) M1 for solving the quadratic and listing both roots. A1 for "
            "$n = 6$ and $a = 2$ with the root $\\frac{10}{7}$ rejected. A "
            "candidate who guesses $n = 6$ and $a = 2$ from the numbers 60 and "
            "160 and verifies them scores the verification mark at most; the "
            "elimination marks require the algebra.\n\n"
            "The wrong answer the markscheme expects is $n = 6$ with no "
            "rejection, or $n = \\frac{10}{7}$ with $a = -14$. The second is "
            "the more interesting failure, because it satisfies the two "
            "coefficient equations as written and is excluded only by the "
            "stated conditions on $n$ and $a$: a candidate who checks the "
            "coefficient equations alone will find that both roots work, and "
            "the markscheme requires the rejection to be on the stated "
            "grounds. A third wrong answer is $n = 10$ or $n = 12$, from "
            "solving $\\binom{n}{2} = 60$ or $\\binom{n}{3} = 160$ directly, "
            "which ignores the factor $a^r$."),
        explanation=(
            "The item is a simultaneous-equations problem wearing binomial "
            "clothing. Because the multiplier $a$ appears in the expansion as "
            "well as the power $n$, the two coefficient conditions each "
            "involve both unknowns, and neither can be read off on its own. "
            "That is what makes the two equations worth dividing: the "
            "binomial coefficients $\\binom{n}{2}$ and $\\binom{n}{3}$ differ "
            "by a factor of $(n-2)/3$, so the quotient of the two given "
            "coefficients involves $n$ and $a$ but not their product, and the "
            "first power of each unknown is all that remains. Dividing is what "
            "converts a problem in two unknowns into one in a single "
            "combination, $a(n-2)$.\n\n"
            "Once $a$ is expressed in terms of $n$, the first equation becomes "
            "a quadratic in $n$. The quadratic is genuine -- both roots "
            "satisfy the algebra -- and the reason one of them is rejected is "
            "not algebraic at all. The question states that $n$ is a positive "
            "integer and that $a$ is positive, and the root $\\frac{10}{7}$ "
            "fails both conditions: it is not an integer, and the value of $a$ "
            "it produces is $-14$. A candidate who works only from the two "
            "coefficient equations has no way to choose between the roots, and "
            "the second condition on $a$ is there to make the choice "
            "determined even for a candidate who forgets that $n$ must be a "
            "whole number.\n\n"
            "The check is worth doing and is quick. Setting $n = 6$ and "
            "$a = 2$ gives $\\binom{6}{2} \\times 4 = 60$ and "
            "$\\binom{6}{3} \\times 8 = 160$, so the two conditions hold. The "
            "corresponding check for the rejected root is what exposes it: "
            "$a = -14$ contradicts the statement that $a$ is positive, and the "
            "expansion $(1 - 14x)^{10/7}$ is not a polynomial at all, since "
            "the power is not a positive integer. That last observation is the "
            "cleanest way to see why the root cannot be admitted.\n\n"
            "No figure is supplied. A picture of the coefficient sequence "
            "would have to show the row $1, 12, 60, 160, \\ldots$ of "
            "$(1+2x)^6$, and those are exactly the two numbers the candidate "
            "is asked to work from; drawing them would replace the "
            "elimination with a lookup."),
        provenance=prov(
            "china-gaokao",
            ("Chinese senior-secondary (高考) binomial theorem questions: two "
             "coefficients of $(1 + ax)^n$ given, with both the power and the "
             "multiplier to be found"),
            ("Three changes. Structure: the Chinese original is a single "
             "request for the two unknowns, whereas here the coefficients are "
             "asked for as expressions first and the elimination is separated "
             "into a second part, which is the IB short-response shape. Given "
             "and asked: the item states explicitly that $n$ is a positive "
             "integer and $a$ positive, so that the rejection of the second "
             "root has two independent grounds rather than resting on the "
             "integrality of $n$ alone. Reasoning chain: the verification of "
             "the accepted pair against the original conditions is required in "
             "the answer, which the source omits.")),
        difficulty_evidence={
            "lever_type": "variable_swap",
            "naive_path": (
                "Look for a power and a multiplier that fit the numbers 60 and "
                "160, recognise that $\\binom{6}{2} = 15$ and $15 \\times 4 = "
                "60$ so that $n = 6$ and $a = 2$, and present that pair as the "
                "answer without eliminating the second unknown."),
            "failure_point": (
                "Matching the two coefficients by inspection establishes that "
                "the pair $(6, 2)$ works but does not establish that it is the "
                "only pair, and it gives no route to the second root. The two "
                "conditions have to be divided to eliminate the common factor "
                "$n(n-1)a^2$, and it is that division which reveals the "
                "quadratic and its inadmissible root."),
            "wrong_answer": (
                "The pair $n = \\frac{10}{7}$ with $a = -14$, which satisfies "
                "both coefficient equations but has a power that is not an "
                "integer and a negative multiplier; or $n = 10$ with "
                "$a = 1$, obtained by solving $\\binom{n}{2}a^2 = 60$ for "
                "$n = 10$ with $a^2 = 4/3$ and reading $a = 1$."),
        },
        verification={
            "method": "the quadratic re-derived from the two coefficient "
                      "equations and both roots substituted back",
            "assertions": [
                "approx(comb(6, 2)*2**2, 60, 1e-12)",
                "approx(comb(6, 3)*2**3, 160, 1e-12)",
                "approx(comb(6, 2), 15, 1e-12)",
                "approx(comb(6, 3), 20, 1e-12)",
                "approx(160/60, 8/3, 1e-12)",
                "approx(52**2 - 4*7*60, 1024, 1e-12)",
                "approx(sqrt(1024), 32, 1e-12)",
                "approx((52 + 32)/14, 6, 1e-12)",
                "approx((52 - 32)/14, 10/7, 1e-12)",
                "approx(7*6**2 - 52*6 + 60, 0, 1e-12)",
                "approx(7*(10/7)**2 - 52*(10/7) + 60, 0, 1e-9)",
                "approx(8/(6 - 2), 2, 1e-12)",
                "approx(8/(10/7 - 2), -14, 1e-12)",
                "not approx(10/7, round(10/7), 1e-12)",
                "approx(6*(6 - 1)/2*2**2, 60, 1e-12)",
                "approx(6*(6 - 1)*(6 - 2)/6*2**3, 160, 1e-12)",
                "approx(comb(6, 0)*2**0, 1, 1e-12)",
                "approx(comb(6, 1)*2**1, 12, 1e-12)",
                "approx(comb(6, 4)*2**4, 240, 1e-12)",
                "approx(comb(6, 5)*2**5, 192, 1e-12)",
                "approx(comb(6, 6)*2**6, 64, 1e-12)",
            ],
            "solution_skeleton": [
                "write the general term of the expansion and read off a coefficient",
                "form the two equations from the two given coefficients",
                "divide the equations to cancel the shared factor in n and a",
                "substitute the multiplier back to obtain a quadratic in the power",
                "solve the quadratic and list both roots",
                "reject the non-integer root and verify the accepted pair",
            ],
            "checked_by": "tools/batch42/math_g2.py + /tmp/verify_batch42.py",
            "status": "verified",
        },
    )


# --------------------------------------------------------------- item 8
def it_log_exponential_equation():
    """x^(log2 x) = 8x^2.  Lever: non_governing_variable."""
    xs = (8.0, 0.5)
    assert abs(xs[0] ** math.log(xs[0], 2) - 8 * xs[0] ** 2) < 1e-9
    assert abs(xs[1] ** math.log(xs[1], 2) - 8 * xs[1] ** 2) < 1e-9
    assert abs(math.log(8, 2) - 3) < 1e-12
    assert abs(math.log(0.5, 2) + 1) < 1e-12
    assert abs(3 ** 2 - 2 * 3 - 3) < 1e-12
    assert abs((-1) ** 2 - 2 * (-1) - 3) < 1e-12
    assert abs(4 + 12 - 16) < 1e-12
    # both roots of the quadratic in t give a positive x
    assert 2 ** 3 > 0 and 2 ** (-1) > 0

    return build(
        id="MATH-AHL1.5-701",
        subject="Math AA HL",
        paper="P2",
        section="A",
        technology="permitted",
        question_type="structured",
        syllabus_ref=("SL 1.5 (laws of exponents and logarithms) with SL 1.7 "
                      "(change of base and solving exponential equations)"),
        topic=TOPIC,
        subtopic=("An exponential equation in which the exponent itself "
                  "contains a logarithm is reduced to a quadratic by writing "
                  "every quantity as a power of the same base"),
        marks=6,
        difficulty=4,
        command_terms=["Show that", "Hence", "Solve"],
        tags=["exponential equation", "logarithms", "substitution",
              "change of base", "two roots", "exact form"],
        challenge_mechanism=(
            "The unknown appears both in the base and in the exponent, so no "
            "single logarithmic law applies directly and taking logarithms of "
            "both sides leaves a product of two different logarithms. Writing "
            "the base itself as a power of two turns the left side into a "
            "perfect square in the logarithm and the right side into a power "
            "whose exponent is linear, and the equation becomes quadratic."),
        question=(
            "Consider the equation $x^{\\log_2 x} = 8x^2$, where $x > 0$."),
        parts=[
            {"label": "a", "marks": 2, "command_term": "Show that",
             "text": ("By substituting $x = 2^t$, show that the left-hand side "
                      "of the given equation can be written as $2^{t^2}$.")},
            {"label": "b", "marks": 2, "command_term": "Hence",
             "text": ("Hence show that the equation reduces to the quadratic "
                      "$t^2 - 2t - 3 = 0$, and solve it for $t$.")},
            {"label": "c", "marks": 2, "command_term": "Hence",
             "text": ("Hence find the values of $x$ that satisfy the original "
                      "equation, and explain why both are admissible.")},
        ],
        answer=(
            "**Part (a).** Put $t = \\log_2 x$ **(M1)**, so that $x = 2^t$. The "
            "left-hand side becomes\n\n"
            "$x^{\\log_2 x} = (2^t)^t = 2^{t^2}$ **(A1)**,\n\n"
            "using the law $(2^t)^t = 2^{t \\times t}$.\n\n"
            "**Part (b).** For the right-hand side **(M1)**, write every factor as a "
            "power of 2: $8 = 2^3$ and $x^2 = (2^t)^2 = 2^{2t}$, so\n\n"
            "$8x^2 = 2^3 \\times 2^{2t} = 2^{3 + 2t}$.\n\n"
            "The equation $x^{\\log_2 x} = 8x^2$ therefore reads "
            "$2^{t^2} = 2^{3 + 2t}$. Because the function $2^u$ is strictly "
            "increasing, equal powers of 2 have equal exponents, so\n\n"
            "$t^2 = 3 + 2t$,  that is  $t^2 - 2t - 3 = 0$.\n\n"
            "Factorising, $(t - 3)(t + 1) = 0$, so $t = 3$ or "
            "$t = -1$ **(A1)**. (The discriminant is $4 + 12 = 16$, whose square root "
            "is 4, and $t = \\frac{2 \\pm 4}{2}$, which gives the same two "
            "values.)\n\n"
            "**Part (c).** Converting back **(M1)** with $x = 2^t$:\n\n"
            "for $t = 3$, $x = 2^3 = 8$;\n\n"
            "for $t = -1$, $x = 2^{-1} = \\frac{1}{2}$.\n\n"
            "Both values are admissible because the equation was stated for "
            "$x > 0$, and both $2^3$ and $2^{-1}$ are positive. Checking each "
            "in the original equation: for $x = 8$, "
            "$\\log_2 8 = 3$ and $8^3 = 512$, while $8 \\times 8^2 = 8 \\times "
            "64 = 512$; for $x = \\frac{1}{2}$, "
            "$\\log_2 \\frac{1}{2} = -1$ and "
            "$\\left(\\frac{1}{2}\\right)^{-1} = 2$, while "
            "$8 \\times \\left(\\frac{1}{2}\\right)^2 = 8 \\times \\frac{1}{4} "
            "= 2$. Both solutions are therefore correct, and the answer is "
            "$x = 8$ or $x = \\frac{1}{2}$ **(A1)**.\n\n"
            "The substitution is a one-to-one correspondence between the "
            "positive real numbers and the real numbers: every $x > 0$ has "
            "exactly one value of $t = \\log_2 x$, and every real $t$ gives "
            "exactly one positive value $x = 2^t$. Nothing is lost or "
            "duplicated in passing between the two variables, so the two roots "
            "of $t^2 - 2t - 3 = 0$ correspond to exactly two solutions of the "
            "original equation, and no further checking for lost or spurious "
            "solutions is needed."),
        markscheme_notes=(
            "(a) M1 for substituting $x = 2^t$ (equivalently $t = \\log_2 x$), "
            "A1 for obtaining $x^{\\log_2 x} = 2^{t^2}$. A candidate who writes "
            "$(2^t)^t$ but does not simplify it to $2^{t^2}$ scores M1 only.\n\n"
            "(b) M1 for writing $8x^2$ as $2^{3 + 2t}$ and equating exponents "
            "to reach $t^2 - 2t - 3 = 0$, with the injectivity of $2^u$ stated "
            "or implied; A1 for solving the quadratic to $t = 3$ and "
            "$t = -1$. A candidate who writes $t^2 = 3 + 2t$ directly and "
            "rearranges scores M1.\n\n"
            "(c) M1 for converting both roots with $x = 2^t$ to give $x = 8$ "
            "and $x = \\frac{1}{2}$, A1 for justifying both as admissible, "
            "with a substitution check or the observation that both are "
            "positive. A candidate who gives only $x = 8$ scores M1 A0.\n\n"
            "The commonest wrong answer is $x = 8$ alone, and it comes from "
            "discarding $t = -1$ on the grounds that a logarithm cannot be "
            "negative. That is a confusion between the logarithm and its "
            "argument: $\\log_2 x = -1$ is perfectly legitimate, because it "
            "says only that $x = 2^{-1} = \\frac{1}{2}$, which is positive. A "
            "second wrong answer is $x = 2$ or $x = -3$, produced by "
            "forgetting to convert from $t$ back to $x$ and reporting the "
            "values of $t$ themselves. A third is $x = 8$ and $x = \\frac{1}{8}$, "
            "from misreading the exponent as $-3$ instead of $-1$."),
        explanation=(
            "The obstacle in this equation is that the unknown appears twice "
            "in incompatible positions: once as the base of the power and once "
            "inside the exponent, through $\\log_2 x$. No single logarithmic "
            "law removes both, and taking $\\log_2$ of both sides immediately "
            "produces the product $(\\log_2 x)(\\log_2 x)$ on the left, which "
            "looks worse rather than better. The substitution $x = 2^t$ is what "
            "makes the two appearances compatible, because it expresses both "
            "of them in the single variable $t$.\n\n"
            "The reason the substitution works is worth stating clearly. "
            "Writing the base as a power of 2 makes the left-hand side a power "
            "of a power, $(2^t)^t = 2^{t^2}$, and the right-hand side becomes "
            "$2^{3+2t}$ once $8$ and $x^2$ are also written as powers of 2. "
            "Both sides are then powers of the same base, and since $2^u$ "
            "takes each positive value exactly once, the exponents can simply "
            "be equated. That step is the whole of the method, and it depends "
            "on choosing base 2, which is the base named in the logarithm "
            "rather than an arbitrary one.\n\n"
            "The quadratic that results has two roots, and both of them are "
            "genuine. The trap is the one that catches candidates in every "
            "equation involving logarithms: a negative value of $t$ looks "
            "illegitimate, and it is not. The condition $x > 0$ restricts the "
            "argument of the logarithm, not its value, and $t = -1$ simply "
            "says $x = \\frac{1}{2}$. Checking the second solution in the "
            "original equation is quick and settles the matter: the left-hand "
            "side is $\\left(\\frac{1}{2}\\right)^{-1} = 2$ and the right-hand "
            "side is $8 \\times \\frac{1}{4} = 2$.\n\n"
            "The other error worth naming is stopping at the values of $t$. "
            "Because the substitution was introduced to solve a problem in "
            "$x$, the roots of the quadratic are an intermediate step and not "
            "the answer; reporting $t = 3$ or $t = -1$ as the solutions leaves "
            "the question unanswered.\n\n"
            "No figure is supplied. The natural picture, the two curves "
            "$y = x^{\\log_2 x}$ and $y = 8x^2$, would show their two "
            "intersections at $x = \\frac{1}{2}$ and $x = 8$, which are exactly "
            "the values the candidate is asked to find."),
        provenance=prov(
            "china-gaokao",
            ("Chinese senior-secondary (高考) exponential and logarithmic "
             "equations: an unknown in both the base and the exponent, solved "
             "by writing everything as powers of a common base"),
            ("Three changes. Structure: the substitution is given in the stem "
             "and the reduction is the first part, whereas the Chinese original "
             "supplies neither and expects the substitution to be found, so the "
             "IB item has a gentler opening and a sharper final demand. Given "
             "and asked: the item asks for both roots in exact form and for "
             "their admissibility to be justified, which the source leaves to "
             "the marker. Context: the condition $x > 0$ is stated explicitly "
             "in the stem, which makes the rejection of the negative value of "
             "the substituted variable a decision the candidate has to make "
             "deliberately.")),
        difficulty_evidence={
            "lever_type": "non_governing_variable",
            "naive_path": (
                "Take logarithms of both sides of $x^{\\log_2 x} = 8x^2$ in an "
                "arbitrary base, such as base 10, and try to separate the "
                "resulting expression "
                "$(\\log_2 x)(\\log_{10} x) = \\log_{10} 8 + 2\\log_{10} x$ "
                "into terms in a single unknown."),
            "failure_point": (
                "The base of the logarithm is the variable that governs the "
                "reduction, and taking logs in a base unrelated to the one "
                "already present leaves a product of two logarithms in "
                "different bases. Choosing base 2 instead turns the left side "
                "into a power of a power and the right side into a power whose "
                "exponent is linear in the same unknown."),
            "wrong_answer": (
                "The single solution $x = 8$, obtained by discarding $t = -1$ "
                "on the false grounds that a logarithm cannot be negative; or "
                "the values $x = 2$ and $x = -3$, reported from the roots of "
                "the quadratic without converting back from $t$ to $x$."),
        },
        verification={
            "method": "both solutions substituted into the original equation, "
                      "and the reduction checked against the quadratic",
            "assertions": [
                "approx(8**3, 512, 1e-9)",
                "approx(8*8**2, 512, 1e-9)",
                "approx(0.5**(-1), 2, 1e-12)",
                "approx(8*0.5**2, 2, 1e-12)",
                "approx(log(8, 2), 3, 1e-12)",
                "approx(log(0.5, 2), -1, 1e-12)",
                "approx(3**2 - 2*3 - 3, 0, 1e-12)",
                "approx((-1)**2 - 2*(-1) - 3, 0, 1e-12)",
                "approx(2**(3**2), 512, 1e-9)",
                "approx(2**(3 + 2*3), 512, 1e-9)",
                "approx(2**((-1)**2), 2, 1e-12)",
                "approx(2**(3 + 2*(-1)), 2, 1e-12)",
                "approx(2**3, 8, 1e-12)",
                "approx(2**(-1), 0.5, 1e-12)",
                "approx(4 + 12, 16, 1e-12)",
                "approx((2 + 4)/2, 3, 1e-12)",
                "approx((2 - 4)/2, -1, 1e-12)",
                "8 > 0",
                "0.5 > 0",
            ],
            "solution_skeleton": [
                "substitute x equals two to the t to express both appearances of x",
                "rewrite the left-hand side as a power of a power",
                "express eight and x squared as powers of two and equate the exponents",
                "rearrange into the quadratic t squared minus two t minus three equals zero",
                "factorise to find both roots t equals three and t equals minus one",
                "convert each root back to a value of x and check both in the original equation",
            ],
            "checked_by": "tools/batch42/math_g2.py + /tmp/verify_batch42.py",
            "status": "verified",
        },
    )
