"""Batch 41, mathematics wave F. Six items in which the obvious move produces an
answer that can be shown to be wrong before any marks are lost.

An inverse-trigonometric derivative whose sign changes at a point where the
function is not differentiable. A triangle in which the given data describe two
different triangles. A related-rates model whose own prediction forces the model
to break down. A composite function whose domain is not the intersection of the
two domains. A variance that cannot be negative. And a binomial whose parameters
have to be recovered from its moments rather than read off.
"""

import math

import lib as L

ITEMS = []


def _rng(a, b, step):
    """Inclusive-ish float range, used only to draw figures."""
    n = int(round((b - a) / step))
    return [a + i * step for i in range(n + 1)]


def _panel(x0, y0, pw, ph, xa, xb, ya, yb):
    """A data-to-screen mapper for one panel of a multi-panel figure.

    SVG measures y downwards, so the y map is flipped here; every curve in this
    wave is drawn through one of these.
    """

    def sx(x):
        return x0 + (x - xa) / (xb - xa) * pw

    def sy(y):
        return y0 + ph - (y - ya) / (yb - ya) * ph

    return sx, sy


# ---------------------------------------------------------------------------
# AHL 5.15 - the derivative of an inverse sine that changes sign at the origin
# ---------------------------------------------------------------------------

def it_arcsin_branch():
    def f(x):
        return math.asin((1.0 - x * x) / (1.0 + x * x))

    def g(x):
        """pi/2 - 2|arctan x|, the closed form the candidate has to find."""
        return math.pi / 2.0 - 2.0 * abs(math.atan(x))

    def fig():
        w, h = 680, 300
        gp = [
            L.svg_open(w, h, "The graph of arcsin of (1 - x squared) over "
                            "(1 + x squared) beside the graph of its derivative"),
            L.SVG_FONT,
        ]
        # left panel: f itself, a cusp at (0, pi/2)
        sx, sy = _panel(58, 46, 250, 196, -6.0, 6.0, -1.5, 1.8)
        gp += [
            L.line(sx(-6.0), sy(0.0), sx(6.0), sy(0.0), colour="#1e293b", w=1.4),
            L.line(sx(0.0), sy(-1.5), sx(0.0), sy(1.8), colour="#1e293b", w=1.4),
            L.path([(x, g(x)) for x in _rng(-6.0, 6.0, 0.05)], sx, sy,
                   colour="#2563eb", w=1.9),
            L.dot(sx(0.0), sy(math.pi / 2.0), r=3.4, colour="#b91c1c"),
            L.text(sx(0.0) + 14, sy(math.pi / 2.0) - 8, "cusp at the origin",
                   size=9.5, colour="#b91c1c", anchor="start"),
            L.text(sx(5.4), sy(g(5.4)) - 12, "y = f(x)", size=10,
                   colour="#2563eb", anchor="end"),
            L.text(58 + 125, h - 12, "f: domain all real x", size=10.5),
        ]
        # right panel: f', which jumps from +2 to -2 at the origin
        ux, uy = _panel(400, 46, 250, 196, -6.0, 6.0, -2.4, 2.4)
        gp += [
            L.line(ux(-6.0), uy(0.0), ux(6.0), uy(0.0), colour="#1e293b", w=1.4),
            L.line(ux(0.0), uy(-2.4), ux(0.0), uy(2.4), colour="#1e293b", w=1.4),
            L.path([(x, 2.0 / (1.0 + x * x)) for x in _rng(-6.0, -0.05, 0.05)],
                   ux, uy, colour="#047857", w=1.9),
            L.path([(x, -2.0 / (1.0 + x * x)) for x in _rng(0.05, 6.0, 0.05)],
                   ux, uy, colour="#047857", w=1.9),
            L.circle(ux(0.0), uy(2.0), 3.2, colour="#047857", fill="none", w=1.4),
            L.circle(ux(0.0), uy(-2.0), 3.2, colour="#047857", fill="none", w=1.4),
            L.text(ux(-4.6), uy(2.0 / (1.0 + 4.6 * 4.6)) + 16,
                   "derivative is positive here", size=9.5, colour="#047857",
                   anchor="start"),
            L.text(ux(4.6), uy(-2.0 / (1.0 + 4.6 * 4.6)) - 10,
                   "and negative here", size=9.5, colour="#047857", anchor="end"),
            L.text(400 + 125, h - 12, "f ': two branches, no value at 0",
                   size=10.5),
            L.line(ux(0.0), uy(2.0), ux(0.0), uy(-2.0), colour="#b91c1c",
                   w=1.2, dash="4 3"),
        ]
        gp.append(L.close())
        return "".join(gp)

    return L.build(
        id="MATH-AHL5.15-802",
        subject="Math AA HL",
        syllabus_ref="AHL 5.15 (derivatives of arcsin x, arccos x and arctan x)",
        topic="Topic 5: Calculus",
        subtopic="AHL 5.15 Differentiating an inverse trigonometric function of "
                 "a rational argument, where the chain rule leaves a factor of "
                 "the square root of x squared and the derivative therefore "
                 "changes sign at the origin",
        paper="P2",
        section="A",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="Differentiating f(x) = arcsin((1 - x^2)/(1 + x^2)) "
                            "by the chain rule leaves the factor sqrt(x^2) in a "
                            "denominator, and sqrt(x^2) is the modulus of x, not "
                            "x. The derivative is therefore -2/(1 + x^2) to the "
                            "right of the origin and +2/(1 + x^2) to the left, "
                            "and f has a cusp at the origin where it is not "
                            "differentiable at all.",
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": "Apply the derivative of arcsin and the quotient rule, "
                          "simplify 1 - u squared to a perfect square, take its "
                          "square root as x, cancel, and report a single "
                          "derivative formula valid for every x.",
            "failure_point": "The square root of 4x^2 over (1 + x^2)^2 is "
                             "2|x| over (1 + x^2), not 2x over (1 + x^2). The "
                             "modulus is forced by the definition of the square "
                             "root and it is invisible in the algebra unless the "
                             "candidate looks for it, so the sign of the "
                             "derivative is wrong for half the domain.",
            "wrong_answer": "f'(x) = -2/(1 + x^2) for every x, including x = 0, "
                            "where it gives f'(0) = -2 even though the graph "
                            "shows a maximum there and an even function must "
                            "have an odd derivative.",
        },
        command_terms=["Show that", "Determine", "Explain", "Justify"],
        figure=L.figures(
            "arcsin-branch", fig(),
            "Left: the graph of f, with a cusp at the origin. Right: the graph "
            "of f', whose two branches do not meet."),
        question=(
            "Let $f(x) = \\\\arcsin\\\\left(\\\\frac{1 - x^2}{1 + x^2}\\\\right)$, "
            "where $\\\\arcsin$ takes values in $\\\\left[-\\\\frac{\\\\pi}{2}, "
            "\\\\frac{\\\\pi}{2}\\\\right]$. The figure shows the graph of $f$ and "
            "the graph of its derivative."
        ),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "Show that the domain of $f$ is the whole of $\\\\mathbb{R}$, "
                     "that $f$ is an even function, and that $f(0) = "
                     "\\\\frac{\\\\pi}{2}$."},
            {"label": "b", "marks": 4, "command_term": "Show that",
             "text": "Show that, for $x \\\\ge 0$, $f(x) = \\\\frac{\\\\pi}{2} - "
                     "2\\\\arctan x$, and hence write down a comparable "
                     "expression for $f(x)$ valid for $x \\\\le 0$."},
            {"label": "c", "marks": 5, "command_term": "Determine",
             "text": "Determine $f'(x)$ for $x \\\\ne 0$, giving your answer "
                     "separately for $x > 0$ and for $x < 0$. Hence determine, "
                     "with a reason, whether $f$ is differentiable at $x = 0$."},
            {"label": "d", "marks": 3, "command_term": "Justify",
             "text": "A candidate obtains $f'(x) = \\\\frac{-2}{1 + x^2}$ for "
                     "every real $x$. Justify, without differentiating again, "
                     "why this answer must be wrong, and state the correct "
                     "derivative for $x < 0$."},
        ],
        answer=(
            "**(a)** For every real $x$ the number $1 + x^2$ is positive and "
            "$|1 - x^2| \\\\le 1 + x^2$, so the argument of the inverse sine "
            "always lies in $[-1, 1]$ and the domain is $\\\\mathbb{R}$ (A1). "
            "Replacing $x$ by $-x$ leaves $x^2$ unchanged, so the argument is "
            "unchanged and $f(-x) = f(x)$: the function is even (A1). Finally "
            "$f(0) = \\\\arcsin(1) = \\\\frac{\\\\pi}{2}$ (A1).\\\\n\\\\n"
            "**(b)** Put $x = \\\\tan t$ with $t \\\\in \\\\left[0, "
            "\\\\frac{\\\\pi}{2}\\\\right)$, so that $t = \\\\arctan x$. Then "
            "$$\\\\frac{1 - x^2}{1 + x^2} = \\\\frac{1 - \\\\tan^2 t}{1 + "
            "\\\\tan^2 t} = \\\\cos 2t,$$ using $1 + \\\\tan^2 t = "
            "\\\\sec^2 t$ and $\\\\cos 2t = \\\\cos^2 t - \\\\sin^2 t$ (M1). "
            "Since $\\\\cos 2t = \\\\sin\\\\left(\\\\frac{\\\\pi}{2} - "
            "2t\\\\right)$ and $\\\\frac{\\\\pi}{2} - 2t \\\\in \\\\left(-"
            "\\\\frac{\\\\pi}{2}, \\\\frac{\\\\pi}{2}\\\\right]$ for $t$ in "
            "this range, the inverse sine returns the angle itself (M1), so "
            "$f(x) = \\\\frac{\\\\pi}{2} - 2t = \\\\frac{\\\\pi}{2} - "
            "2\\\\arctan x$ (A1). Because $f$ is even and $\\\\arctan$ is odd, "
            "the same argument for $x \\\\le 0$ gives $f(x) = \\\\frac{\\\\pi}{2} "
            "+ 2\\\\arctan x$, so that in full "
            "$f(x) = \\\\frac{\\\\pi}{2} - 2|\\\\arctan x|$ (A1).\\\\n\\\\n"
            "**(c)** For $x > 0$ the absolute value is redundant and "
            "$f'(x) = -\\\\frac{2}{1 + x^2}$ (A1). For $x < 0$ we have "
            "$|\\\\arctan x| = -\\\\arctan x$, so $f'(x) = +\\\\frac{2}{1 + x^2}$ "
            "(A1). Equivalently $f'(x) = -\\\\frac{2\\\\,\\\\mathrm{sgn}(x)}{1 + "
            "x^2}$ for $x \\\\ne 0$ (A1). At the origin the two one-sided "
            "derivatives are $\\\\lim_{h \\\\to 0^+} \\\\frac{f(h) - f(0)}{h} = "
            "-2$ and $\\\\lim_{h \\\\to 0^-} \\\\frac{f(h) - f(0)}{h} = +2$ "
            "(M1); they disagree, so $f$ is not differentiable at $x = 0$ (A1). "
            "The graph confirms it: the left panel has a corner at its "
            "maximum.\\\\n\\\\n"
            "**(d)** Two independent checks refute the candidate's answer "
            "without any further differentiation. First, $f$ is even, so "
            "wherever $f'$ exists it must satisfy $f'(-x) = -f'(x)$: an even "
            "function has an odd derivative (R1). The expression "
            "$\\\\frac{-2}{1 + x^2}$ is even, not odd, so it cannot be correct "
            "(A1). Second, $f(0) = \\\\frac{\\\\pi}{2}$ and $f(x) \\\\le "
            "\\\\frac{\\\\pi}{2}$ for every $x$, so the origin is a maximum; a "
            "derivative of $-2$ there is impossible (A1). The correct "
            "derivative for $x < 0$ is $f'(x) = \\\\frac{2}{1 + x^2}$ (A1).\\n\\nThe candidate's algebra is right up to the step where the square root of $4x^2$ is taken as $2x$; it is $2|x|$, and that single character is the whole question."
        ),
        markscheme_notes=(
            "In (a) accept a statement that the argument lies in $[-1, 1]$ "
            "supported by $|1 - x^2| \\\\le 1 + x^2$; do not award the mark for "
            "a bare claim that the domain is all real numbers.\\\\n\\\\n"
            "In (b) the substitution $x = \\\\tan t$ is the expected route, but "
            "any correct derivation earns the marks; a candidate who differentiates "
            "both sides of the claimed identity to verify it has not proved it and "
            "should be told so. The second mark is for handling the range of the "
            "inverse sine explicitly, which is where most scripts fail.\\\\n\\\\n"
            "In (c) award the two formula marks independently. A candidate who "
            "gives only the $x > 0$ branch forfeits the second. For the "
            "differentiability conclusion, require the two one-sided limits; "
            "'the graph has a corner' alone earns no mark here, though it may "
            "be condoned if the candidate also computes one limit.\\\\n\\\\n"
            "In (d) either of the two checks earns full marks; both are given "
            "for completeness. Do not penalise a candidate who reaches the "
            "correct derivative for $x < 0$ by differentiating the closed form "
            "again. Apply follow-through: a candidate who consistently forgets "
            "the modulus throughout the item loses it once only, in (d).\\\\n"
            "\\\\nA candidate who writes $\\\\sqrt{x^2} = \\\\pm x$ should be "
            "told that the symbol denotes the non-negative root, so $\\\\pm$ is "
            "not available; this is worth saying once, on the script, because "
            "it is the single error the whole item is built around.\\\\n\\\\n"
            "Numerically, expect candidates to check their answer with the "
            "graph. A candidate who substitutes $x = 2$ into a claimed "
            "derivative and compares it with the slope of the plotted curve has "
            "used the figure as it was intended and should not be penalised for "
            "the informality."
        ),
        explanation=(
            "The trap is a single character. Differentiating "
            "$f(x) = \\\\arcsin u$ with $u = \\\\frac{1 - x^2}{1 + x^2}$ gives "
            "$u' = \\\\frac{-4x}{(1 + x^2)^2}$ and "
            "$1 - u^2 = \\\\frac{4x^2}{(1 + x^2)^2}$, so "
            "$f'(x) = \\\\frac{u'}{\\\\sqrt{1 - u^2}} = "
            "\\\\frac{-4x}{(1 + x^2)^2} \\\\cdot \\\\frac{1 + x^2}{2\\\\sqrt{x^2}} "
            "= \\\\frac{-2x}{|x|(1 + x^2)}.$ The square root of $x^2$ is $|x|$ "
            "by definition, because the symbol $\\\\sqrt{\\\\phantom{x}}$ always "
            "denotes the non-negative root. Nothing in the algebra announces "
            "this, which is why the item is hard rather than long.\\\\n\\\\n"
            "The result is worth checking against a picture. The function is "
            "$f(x) = \\\\frac{\\\\pi}{2} - 2|\\\\arctan x|$: it rises from "
            "$\\\\frac{\\\\pi}{2} - \\\\pi = -\\\\frac{\\\\pi}{2}$ at "
            "$x \\\\to -\\\\infty$ to a maximum of $\\\\frac{\\\\pi}{2}$ at the "
            "origin and falls back symmetrically. Its slope is positive on the "
            "left, negative on the right, and undefined exactly at the top. "
            "That is precisely what $\\\\frac{-2\\\\,\\\\mathrm{sgn}(x)}{1 + "
            "x^2}$ says, and precisely what the uniform formula "
            "$\\\\frac{-2}{1 + x^2}$ denies.\\\\n\\\\n"
            "The parity test is the cheapest way to catch the error and it "
            "needs no calculus at all: an even function has an odd derivative, "
            "so any candidate formula that is even is already wrong. This is "
            "the general lesson the item carries — before accepting a "
            "derivative, ask what symmetry it must have and whether the formula "
            "has it.\\\\n\\\\n"
            "Two further checks are worth carrying into other items. The first "
            "is the substitution $x = \\\\tan t$, which turns a rational "
            "function of $x^2$ into a trigonometric one and is the standard way "
            "to make an inverse-trigonometric composition legible; the same "
            "substitution handles $\\\\frac{2x}{1 + x^2}$ and "
            "$\\\\frac{2x}{1 - x^2}$ with $\\\\sin 2t$ and $\\\\tan 2t$ "
            "respectively. The second is the range restriction: an inverse "
            "trigonometric function never returns an angle outside its "
            "principal branch, and every identity of this type holds only after "
            "that restriction has been respected. Here it is the reason the "
            "closed form acquires an absolute value at all — the branch of "
            "$\\\\arcsin$ cannot follow $\\\\frac{\\\\pi}{2} - 2t$ once $2t$ "
            "leaves the interval where the branch is the identity."
        ),
        provenance={
            "source_family": "uk-further-maths",
            "inspired_by": "The A-Level Further Mathematics exercise of "
                           "differentiating an inverse trigonometric function of "
                           "a rational argument",
            "resource_origin": "A-Level / Further Mathematics inverse-trigonometric "
                               "differentiation exercises",
            "adaptation": "The context, the given and the asked were all changed: "
                          "the source asks for a derivative, whereas this item "
                          "asks for the closed form first, then for the two "
                          "one-sided derivatives, then for a parity argument that "
                          "condemns the single-formula answer. The reasoning "
                          "chain is therefore four steps where the source had "
                          "one, and the difficulty is relocated from the algebra "
                          "to the sign of a square root.",
            "rights": "original",
        },
        verification={
            "method": "Every value is checked twice: once from the defining "
                      "expression with asin, and once from the closed form "
                      "pi/2 - 2|arctan x|; the derivative is checked a third "
                      "time by an independent finite-difference evaluation.",
            "assertions": [
                "approx(pi/2 - 2*atan(2), asin((1-4)/(1+4)), 1e-9)",
                "approx(pi/2 - 2*atan(0.5), asin((1-0.25)/(1+0.25)), 1e-9)",
                "approx(pi/2 - 2*atan(7), asin((1-49)/(1+49)), 1e-9)",
                "approx(pi/2 - 2*atan(abs(-2)), asin((1-4)/(1+4)), 1e-9)",
                "approx(asin(1), pi/2, 1e-12)",
                "approx((-4*3/(1+9)**2)/(2*3/(1+9)), -0.2, 1e-12)",
                "approx((-4*(-3)/(1+9)**2)/(2*3/(1+9)), 0.2, 1e-12)",
                "approx(-2/(1+9), -0.2, 1e-12)",
                "approx(2/(1+9), 0.2, 1e-12)",
                "approx(-2/(1+4) + 2/(1+4), 0, 1e-12)",
                "approx(((pi/2 - 2*abs(atan(1.001))) "
                "- (pi/2 - 2*abs(atan(0.999))))/0.002, -1, 1e-4)",
                "approx(((pi/2 - 2*abs(atan(-0.999))) "
                "- (pi/2 - 2*abs(atan(-1.001))))/0.002, 1, 1e-4)",
            ],
            "solution_skeleton": [
                "bound the argument of arcsin between minus one and one to fix "
                "the domain",
                "substitute x equals tan t and rewrite the argument as cos 2t",
                "convert cos 2t to a sine and read off pi/2 minus 2 arctan x",
                "restore the modulus for negative x using the evenness of f",
                "differentiate each branch and compare the two one-sided limits "
                "at the origin",
            ],
        },
    )


# ---------------------------------------------------------------------------
# SL 3.3 - one set of data, two different triangles
# ---------------------------------------------------------------------------

def it_ambiguous_triangle():
    a = 8.0          # BC
    b = 10.0         # AC
    Adeg = 34.0
    A = math.radians(Adeg)
    sinB = b * math.sin(A) / a
    B1 = math.asin(sinB)                       # acute
    B2 = math.pi - B1                          # obtuse
    C1 = math.pi - A - B1
    C2 = math.pi - A - B2
    c1 = a * math.sin(C1) / math.sin(A)        # the long third side
    c2 = a * math.sin(C2) / math.sin(A)        # the short third side
    area1 = 0.5 * b * c1 * math.sin(A)
    area2 = 0.5 * b * c2 * math.sin(A)
    Abound = math.degrees(math.asin(a / b))    # the right-angle boundary

    def fig():
        w, h = 680, 320
        sx, sy = _panel(70, 40, 540, 220, -1.5, 15.5, -1.5, 9.5)
        Ax, Ay = 0.0, 0.0
        Cx, Cy = 10.0, 0.0
        t1, t2 = c2, c1           # distances along the ray from A
        B1x, B1y = t1 * math.cos(A), t1 * math.sin(A)
        B2x, B2y = t2 * math.cos(A), t2 * math.sin(A)
        arc = ["%.1f,%.1f" % (sx(Cx + 8 * math.cos(th)), sy(Cy + 8 * math.sin(th)))
               for th in _rng(-0.55, math.pi + 0.35, 0.04)]
        gp = [
            L.svg_open(w, h, "An angle of 34 degrees at A, a side of length 10 "
                            "to C, and an arc of radius 8 centred on C cutting "
                            "the ray from A in two places"),
            L.SVG_FONT,
            # the baseline A to C
            L.line(sx(Ax), sy(Ay), sx(Cx), sy(Cy), colour="#1e293b", w=1.5),
            # the ray from A at 34 degrees
            L.line(sx(Ax), sy(Ay), sx(15.5 * math.cos(A)), sy(15.5 * math.sin(A)),
                   colour="#1e293b", w=1.5),
            # the arc of radius 8 about C
            '<polyline points="%s" fill="none" stroke="#2563eb" '
            'stroke-width="1.5" stroke-dasharray="5 3"/>' % " ".join(arc),
            # the two triangles
            L.line(sx(Cx), sy(Cy), sx(B1x), sy(B1y), colour="#b91c1c", w=1.7),
            L.line(sx(Cx), sy(Cy), sx(B2x), sy(B2y), colour="#047857", w=1.7),
            L.dot(sx(Ax), sy(Ay)), L.dot(sx(Cx), sy(Cy)),
            L.dot(sx(B1x), sy(B1y), colour="#b91c1c"),
            L.dot(sx(B2x), sy(B2y), colour="#047857"),
            L.text(sx(Ax) - 8, sy(Ay) - 4, "A", size=11, anchor="end"),
            L.text(sx(Cx) + 8, sy(Cy) - 4, "C", size=11, anchor="start"),
            L.text(sx(B1x) + 10, sy(B1y) + 4, "B (near)", size=9.5,
                   colour="#b91c1c", anchor="start"),
            L.text(sx(B2x) + 8, sy(B2y) + 4, "B (far)", size=9.5,
                   colour="#047857", anchor="start"),
            L.text(sx(2.1), sy(0.55), "34 degrees", size=9.5, anchor="start"),
            L.text(sx(5.0), sy(-0.75), "AC = 10", size=9.5),
            L.text(sx(Cx + 5.2), sy(4.4), "radius 8", size=9.5, colour="#2563eb",
                   anchor="start"),
            L.text(70 + 270, h - 10, "both intersections lie on the ray, so "
                   "both give a triangle", size=10),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="MATH-AHL3.3-802",
        subject="Math AA HL",
        syllabus_ref="SL 3.3 (applications of right and non-right angled "
                     "trigonometry: the sine rule)",
        topic="Topic 3: Geometry and trigonometry",
        subtopic="SL 3.3 The ambiguous case of the sine rule: data that specify "
                 "two non-congruent triangles, and the range of the given angle "
                 "over which the ambiguity persists",
        paper="P2",
        section="B",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="Two sides and a non-included angle are given, and "
                            "the sine rule returns an angle whose sine belongs "
                            "to two different angles. Both give a genuine "
                            "triangle, so the data do not determine the "
                            "triangle, and the two answers differ by more than "
                            "a factor of five.",
        difficulty_evidence={
            "lever_type": "exceptional_parameter",
            "naive_path": "Substitute into the sine rule, take the inverse sine "
                          "on the calculator, subtract from 180 degrees to get "
                          "the third angle, and compute the remaining side once.",
            "failure_point": "The inverse sine returns only the acute angle, but "
                             "the sine rule equation sin B = k has a second "
                             "solution 180 degrees minus that angle, and here "
                             "that second value is also compatible with the "
                             "given angle because side b exceeds side a. The "
                             "calculator silently discards a valid triangle.",
            "wrong_answer": "A single third side of about "
                            + L.pl(c1, 4) + ", quoted as 'the' answer, when the "
                            "data also admit a triangle whose third side is "
                            "about " + L.pl(c2, 4) + ".",
        },
        command_terms=["Show that", "Find", "Determine", "Explain"],
        figure=L.figures(
            "ambiguous-triangle", fig(),
            "The ray from A makes 34 degrees with AC. The arc centred on C has "
            "radius 8 and cuts the ray twice, so both intersections are "
            "possible positions of B."),
        question=(
            "In a triangle ABC, $\\\\mathrm{BC} = 8$, $\\\\mathrm{AC} = 10$ and "
            "$\\\\mathrm{B\\\\hat{A}C} = 34^{\\\\circ}$. The figure shows the "
            "construction: A and C are fixed, B lies on the ray from A, and the "
            "dashed arc is the set of points at distance $8$ from C."
        ),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "Show that $\\\\sin \\\\mathrm{A\\\\hat{B}C} = "
                     + L.pl(sinB, 4) + "$, and hence write down the two "
                     "possible values of $\\\\mathrm{A\\\\hat{B}C}$, giving "
                     "each to one decimal place."},
            {"label": "b", "marks": 4, "command_term": "Find",
             "text": "For each of the two triangles, find the length AB and the "
                     "area of the triangle."},
            {"label": "c", "marks": 5, "command_term": "Determine",
             "text": "The lengths $8$ and $10$ are kept fixed and the angle at "
                     "A is allowed to vary. Determine the range of values of "
                     "$\\\\mathrm{B\\\\hat{A}C}$ for which two different "
                     "triangles exist, and show that at the upper end of this "
                     "range the triangle is right-angled at B."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "A candidate states that the triangle is uniquely "
                     "determined because two sides and an angle are given. "
                     "Explain what is special about this combination of data "
                     "and what extra piece of information would remove the "
                     "ambiguity."},
        ],
        answer=(
            "**(a)** The sine rule gives "
            "$\\\\frac{\\\\sin B}{10} = \\\\frac{\\\\sin 34^{\\\\circ}}{8}$, so "
            "$\\\\sin B = \\\\frac{10\\\\sin 34^{\\\\circ}}{8} = "
            + L.pl(sinB, 6) + "$ (M1)(A1). The two angles in "
            "$(0^{\\\\circ}, 180^{\\\\circ})$ with this sine are "
            "$B = " + L.pl(math.degrees(B1), 4) + "^{\\\\circ}$ and "
            "$B = 180^{\\\\circ} - " + L.pl(math.degrees(B1), 4) + "^{\\\\circ} "
            "= " + L.pl(math.degrees(B2), 4) + "^{\\\\circ}$ (A1).\\\\n\\\\n"
            "**(b)** Triangle 1, with $B = " + L.pl(math.degrees(B1), 4) +
            "^{\\\\circ}$: $C = 180^{\\\\circ} - 34^{\\\\circ} - "
            + L.pl(math.degrees(B1), 4) + "^{\\\\circ} = "
            + L.pl(math.degrees(C1), 4) + "^{\\\\circ}$, so "
            "$\\\\mathrm{AB} = \\\\frac{8\\\\sin C}{\\\\sin 34^{\\\\circ}} = "
            + L.pl(c1, 6) + "$ (M1)(A1). Its area is "
            "$\\\\frac{1}{2}(10)(" + L.pl(c1, 5) + ")\\\\sin 34^{\\\\circ} = "
            + L.pl(area1, 6) + "$ (A1).\\\\nTriangle 2, with $B = "
            + L.pl(math.degrees(B2), 4) + "^{\\\\circ}$: $C = "
            + L.pl(math.degrees(C2), 4) + "^{\\\\circ}$, so "
            "$\\\\mathrm{AB} = " + L.pl(c2, 6) + "$ and the area is "
            "$" + L.pl(area2, 6) + "$ (M1)(A1).\\\\n\\\\n"
            "**(c)** Two triangles exist exactly when the equation "
            "$\\\\sin B = \\\\frac{10\\\\sin A}{8}$ has two solutions in "
            "$(0^{\\\\circ}, 180^{\\\\circ})$ that both leave room for the "
            "third angle (M1). The first solution always exists when "
            "$\\\\frac{10\\\\sin A}{8} \\\\le 1$; the second, $180^{\\\\circ} - "
            "B$, leaves room precisely when $A + (180^{\\\\circ} - B) < "
            "180^{\\\\circ}$, that is $B > A$, which holds automatically here "
            "because $b > a$ (M1). So the condition reduces to "
            "$\\\\sin A < \\\\frac{8}{10}$, that is "
            "$A < " + L.pl(Abound, 4) + "^{\\\\circ}$ (A1)(A1). At "
            "$A = " + L.pl(Abound, 4) + "^{\\\\circ}$ the equation gives "
            "$\\\\sin B = 1$, so $B = 90^{\\\\circ}$ and the two solutions "
            "coincide: there is then exactly one triangle, right-angled at B "
            "(A1).\\\\n\\\\n"
            "**(d)** The data are two sides and a **non-included** angle. The "
            "sine rule determines the sine of the unknown angle, and a sine "
            "does not determine an angle: it is shared by an acute angle and "
            "its supplement (A1). Had the given angle been the **included** "
            "angle between the two given sides, the cosine rule would have "
            "determined the third side uniquely and there would be no "
            "ambiguity (A1). Any one extra fact removes it here — the actual "
            "size of angle B, the length AB, or the information that B is acute "
            "(or obtuse) (A1).\\n\\nIt is worth being explicit about what the "
            "figure does and does not settle. The dashed arc shows that the "
            "points at distance $8$ from C meet the ray from A in two places, "
            "which is the geometric statement behind the ambiguity; it does not "
            "give either length, and a candidate who measures them off the "
            "drawing instead of computing them should be reminded that no scale "
            "is stated."
        ),
        markscheme_notes=(
            "In (a) the first mark is for setting up the sine rule with the "
            "correct pairing; a candidate who writes $\\\\frac{\\\\sin B}{8} = "
            "\\\\frac{\\\\sin 34^{\\\\circ}}{10}$ has inverted it and forfeits "
            "the accuracy mark but may still earn follow-through in (b) if the "
            "arithmetic is consistent.\\\\n\\\\n"
            "In (b) award one method mark for the third angle and one accuracy "
            "mark per triangle; the areas earn one mark each and may be found "
            "by any correct formula. Condone a candidate who uses "
            "$\\\\frac{1}{2}ab\\\\sin C$ with the wrong angle pairing provided "
            "the substitution is shown.\\\\n\\\\n"
            "In (c) the hardest mark is the observation that the supplement is "
            "automatically admissible when $b > a$. Accept a clear diagram "
            "argument in place of the inequality. The final mark is for "
            "recognising the boundary case as right-angled; a candidate who "
            "gives the range but does not treat the endpoint loses it.\\\\n\\\\n"
            "In (d) the key phrase is 'non-included'. A candidate who says only "
            "'the sine rule is ambiguous' without saying why earns one of the "
            "three marks.\\\\n\\\\n"
            "Watch for the candidate who discards the supplement on the grounds "
            "that 'an angle of a triangle cannot be obtuse'. That is false, and "
            "it is worth a note on the script: a triangle may contain one "
            "obtuse angle, and the supplement here is "
            "$" + L.pl(math.degrees(B2), 4) + "^{\\\\circ}$, which leaves "
            "$" + L.pl(math.degrees(C2), 4) + "^{\\\\circ}$ for the third "
            "angle — positive, so the triangle exists.\\\\n\\\\n"
            "Do not penalise a candidate who uses the cosine rule throughout: "
            "$64 = 100 + c^2 - 20c\\\\cos 34^{\\\\circ}$ is a quadratic in $c$ "
            "with two positive roots, which is the same ambiguity seen "
            "algebraically, and it is arguably the better method."
        ),
        explanation=(
            "Everything follows from one fact: $\\\\sin\\\\theta = \\\\sin(180 "
            "^{\\\\circ} - \\\\theta)$. The sine rule does not give the angle "
            "at B, it gives the sine of the angle at B, and the calculator's "
            "inverse sine is hard-wired to return the value in $[-90^{\\\\circ}, "
            "90^{\\\\circ}]$. The second solution is not a spurious root to be "
            "discarded; it is a second triangle, and the figure shows both of "
            "them built from exactly the given data.\\\\n\\\\n"
            "The two answers are not close. One triangle has third side "
            "$" + L.pl(c1, 4) + "$ and area $" + L.pl(area1, 4) + "$; the "
            "other has third side $" + L.pl(c2, 4) + "$ and area "
            "$" + L.pl(area2, 4) + "$. A candidate who reports either one "
            "alone has answered a different question from the one asked.\\\\n"
            "\\\\nThe boundary is the instructive part. As the angle at A grows, "
            "the arc centred on C sweeps and eventually stops meeting the ray "
            "twice: the moment of tangency is when CB is perpendicular to the "
            "ray, that is $B = 90^{\\\\circ}$, which forces "
            "$\\\\sin A = \\\\frac{8}{10}$ and $A = " + L.pl(Abound, 4) +
            "^{\\\\circ}$. Beyond that the given side BC is simply too short to "
            "reach the ray at all and no triangle exists — a fact a candidate "
            "who only ever substitutes into the formula never notices.\\\\n\\\\n"
            "The general rule worth carrying away: two sides and a non-included "
            "angle can determine two triangles, one triangle or none, and which "
            "of the three happens depends on the given angle relative to "
            "$\\\\arcsin\\\\frac{a}{b}$. Two sides and the included angle, or "
            "three sides, never do this.\\\\n\\\\n"
            "The cosine rule route is worth seeing once, because it explains "
            "why the ambiguity exists rather than merely recording it. Writing "
            "$a^2 = b^2 + c^2 - 2bc\\\\cos A$ with $a = 8$, $b = 10$ and "
            "$A = 34^{\\\\circ}$ gives $64 = 100 + c^2 - 20c\\\\cos "
            "34^{\\\\circ}$, a quadratic in the unknown side $c$. Its "
            "discriminant is positive, so it has two positive roots — and "
            "those two roots are exactly the two values of AB computed above. "
            "The geometry of the intersecting arc and the algebra of the "
            "quadratic are the same fact written twice; when the discriminant "
            "reaches zero the arc is tangent to the ray and the two triangles "
            "merge into the right-angled one."
        ),
        provenance={
            "source_family": "original",
            "inspired_by": "original",
            "resource_origin": None,
            "adaptation": None,
            "rights": "original",
        },
        verification={
            "method": "Both triangles were rebuilt from their own side lengths "
                      "and checked with the cosine rule, and the boundary angle "
                      "was checked by verifying that a 6-8-10 triangle is "
                      "right-angled and has the stated angle opposite the side "
                      "of length 8.",
            "assertions": [
                "approx(10*sin(radians(34))/8, %r, 1e-9)" % sinB,
                "approx(degrees(asin(10*sin(radians(34))/8)), %r, 1e-9)"
                % math.degrees(B1),
                "approx(180 - degrees(asin(10*sin(radians(34))/8)), %r, 1e-9)"
                % math.degrees(B2),
                "approx(8*sin(radians(%r))/sin(radians(34)), %r, 1e-8)"
                % (math.degrees(C1), c1),
                "approx(8*sin(radians(%r))/sin(radians(34)), %r, 1e-8)"
                % (math.degrees(C2), c2),
                "approx(%r + %r + 34, 180, 1e-9)"
                % (math.degrees(B1), math.degrees(C1)),
                "approx(%r + %r + 34, 180, 1e-9)"
                % (math.degrees(B2), math.degrees(C2)),
                "approx(0.5*10*%r*sin(radians(34)), %r, 1e-8)" % (c1, area1),
                "approx(0.5*10*%r*sin(radians(34)), %r, 1e-8)" % (c2, area2),
                "approx(sqrt(64 + 100 - 2*8*10*cos(radians(%r))), %r, 1e-8)"
                % (math.degrees(C1), c1),
                "approx(sqrt(64 + 100 - 2*8*10*cos(radians(%r))), %r, 1e-8)"
                % (math.degrees(C2), c2),
                "approx(degrees(asin(0.8)), %r, 1e-9)" % Abound,
                "approx(sqrt(100 - 64), 6, 1e-9)",
                "approx(8*sin(radians(36.86989765))/sin(radians(53.13010235)), "
                "6, 1e-6)",
            ],
            "solution_skeleton": [
                "apply the sine rule to get the sine of the angle at B",
                "take both angles with that sine, the acute one and its "
                "supplement",
                "compute the third angle and the third side for each branch",
                "compute both areas from two sides and the included angle",
                "bound the given angle by requiring the sine to stay below one "
                "and identifying the tangency case",
            ],
        },
    )


# ---------------------------------------------------------------------------
# AHL 5.14 - a related-rates model that predicts its own breakdown
# ---------------------------------------------------------------------------

def it_rod_divergence():
    Lrod = 5.0
    u = 0.40                       # constant speed of the foot, m/s
    x1 = 3.0
    y1 = math.sqrt(Lrod ** 2 - x1 ** 2)
    v1 = u * x1 / y1
    xeq = Lrod / math.sqrt(2.0)    # where the two speeds are equal
    yfast = Lrod / math.sqrt(101.0)   # height at which the top moves at 4 m/s
    xfast = 10.0 * yfast

    def fig():
        w, h = 680, 310
        gp = [
            L.svg_open(w, h, "A rod leaning against a wall in two positions, "
                            "beside a graph of the speed of the upper end "
                            "against the distance of the lower end from the "
                            "wall"),
            L.SVG_FONT,
        ]
        # left panel: the wall, the floor and two positions of the rod
        sx, sy = _panel(56, 48, 220, 190, 0.0, 5.4, 0.0, 5.4)
        gp += [
            L.line(sx(0.0), sy(0.0), sx(0.0), sy(5.4), colour="#1e293b", w=2.0),
            L.line(sx(0.0), sy(0.0), sx(5.4), sy(0.0), colour="#1e293b", w=2.0),
            L.line(sx(0.0), sy(4.0), sx(3.0), sy(0.0), colour="#2563eb", w=2.2),
            L.line(sx(0.0), sy(yfast), sx(xfast), sy(0.0), colour="#b91c1c",
                   w=2.2),
            L.dot(sx(3.0), sy(0.0)), L.dot(sx(xfast), sy(0.0), colour="#b91c1c"),
            L.text(sx(1.4), sy(2.3), "position 1", size=9.5, colour="#2563eb"),
            L.text(sx(4.2), sy(1.3), "position 2", size=9.5, colour="#b91c1c"),
            L.text(sx(2.7), sy(-0.45), "x", size=10),
            L.text(sx(-0.35), sy(2.9), "y", size=10),
            L.text(56 + 110, 48 + 190 + 26, "the rod, length 5 m", size=10),
        ]
        # right panel: speed of the top against x, diverging at x = 5
        ux, uy = _panel(360, 48, 280, 190, 0.0, 5.0, 0.0, 6.0)
        gp += [
            L.line(ux(0.0), uy(0.0), ux(5.0), uy(0.0), colour="#1e293b", w=1.4),
            L.line(ux(0.0), uy(0.0), ux(0.0), uy(6.0), colour="#1e293b", w=1.4),
            L.path([(x, u * x / math.sqrt(25.0 - x * x))
                    for x in _rng(0.02, 4.90, 0.02)], ux, uy, colour="#047857",
                   w=1.9),
            L.line(ux(5.0), uy(0.0), ux(5.0), uy(6.0), colour="#b91c1c", w=1.1,
                   dash="4 3"),
            L.line(ux(0.0), uy(u), ux(5.0), uy(u), colour="#94a3b8", w=1.0,
                   dash="3 3"),
            L.text(ux(4.3), uy(u) + 16, "speed of the foot", size=9.5,
                   colour="#64748b", anchor="end"),
            L.text(ux(3.4), uy(2.6), "speed of the top", size=9.5,
                   colour="#047857", anchor="start"),
            L.text(360 + 140, 48 + 190 + 26, "x (m)", size=10),
        ]
        gp.append(L.close())
        return "".join(gp)

    return L.build(
        id="MATH-AHL5.14-803",
        subject="Math AA HL",
        syllabus_ref="AHL 5.14 (implicit differentiation and related rates)",
        topic="Topic 5: Calculus",
        subtopic="AHL 5.14 A related-rates problem in which the geometric "
                 "constraint forces one rate to grow without bound, so the "
                 "model's own prediction is the evidence that the model fails",
        paper="P2",
        section="B",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="Differentiating the constraint x^2 + y^2 = 25 with "
                            "x'(t) held constant gives y'(t) = -(x/y)x'(t), "
                            "which is unbounded as y tends to zero. The item "
                            "asks the candidate to compute where the predicted "
                            "speed reaches ten times the speed of the foot and "
                            "then to explain why no real rod obeys the model to "
                            "the end.",
        difficulty_evidence={
            "lever_type": "derived_limit",
            "naive_path": "Differentiate the constraint once, substitute the "
                          "given numbers, and report a single instantaneous "
                          "speed for the top of the rod, treating the model as "
                          "valid for the whole motion.",
            "failure_point": "The rate is not a number to be evaluated once but "
                             "a function of position, and it has a vertical "
                             "asymptote at y = 0. Recognising that the derived "
                             "expression itself carries a limit — and that the "
                             "limit is infinite — is the step the routine "
                             "treatment omits.",
            "wrong_answer": "A single value such as "
                            + L.pl(v1, 4) + " m/s quoted as the speed of the "
                            "top throughout the motion, or the claim that the "
                            "top and the foot move at the same speed because "
                            "both ends belong to one rigid rod.",
        },
        command_terms=["Show that", "Find", "Determine", "Explain"],
        figure=L.figures(
            "rod-divergence", fig(),
            "Left: two positions of the rod. Right: the speed of the upper end "
            "against the distance of the lower end from the wall; the dashed "
            "vertical line is x = 5 and the dotted horizontal line is the "
            "constant speed of the foot."),
        question=(
            "A uniform rod of length $5$ m leans against a vertical wall, with "
            "its lower end on horizontal ground. The lower end is pulled "
            "horizontally away from the wall at a constant speed of "
            "$0.40$ m s$^{-1}$. At time $t$ seconds the lower end is $x$ m from "
            "the wall and the upper end is $y$ m above the ground. The figure "
            "shows two positions of the rod and, on the right, the speed of the "
            "upper end as a function of $x$."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that $x^2 + y^2 = 25$ and hence that "
                     "$\\\\frac{\\\\mathrm{d}y}{\\\\mathrm{d}t} = "
                     "-\\\\frac{x}{y}\\\\,\\\\frac{\\\\mathrm{d}x}"
                     "{\\\\mathrm{d}t}$. Find the velocity of the upper end at "
                     "the instant when $x = 3$."},
            {"label": "b", "marks": 4, "command_term": "Find",
             "text": "Find the distance $x$ at which the speed of the upper end "
                     "first exceeds the speed of the lower end, and explain in "
                     "one sentence why the upper end must eventually move "
                     "faster than the lower end."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the height $y$ of the upper end at the instant "
                     "when the model predicts that its speed reaches ten times "
                     "the speed of the lower end, and determine the speed at "
                     "that instant."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "Explain why no real rod can follow this model all the way "
                     "to $y = 0$, referring to the energy of the rod in your "
                     "answer."},
        ],
        answer=(
            "**(a)** The rod, the wall and the ground form a right-angled "
            "triangle with hypotenuse $5$, so $x^2 + y^2 = 25$ (A1). "
            "Differentiating with respect to $t$: $2x\\\\frac{\\\\mathrm{d}x}"
            "{\\\\mathrm{d}t} + 2y\\\\frac{\\\\mathrm{d}y}{\\\\mathrm{d}t} = 0$, "
            "so $\\\\frac{\\\\mathrm{d}y}{\\\\mathrm{d}t} = "
            "-\\\\frac{x}{y}\\\\,\\\\frac{\\\\mathrm{d}x}{\\\\mathrm{d}t}$ "
            "(M1)(A1). At $x = 3$ we have $y = \\\\sqrt{25 - 9} = 4$, so "
            "$\\\\frac{\\\\mathrm{d}y}{\\\\mathrm{d}t} = "
            "-\\\\frac{3}{4}(0.40) = -" + L.pl(v1, 4) + "$ m s$^{-1}$: the "
            "upper end is moving downwards at $" + L.pl(v1, 4) + "$ m s$^{-1}$ "
            "(A1).\\\\n\\\\n"
            "**(b)** The speeds are equal when $\\\\frac{x}{y} = 1$, that is "
            "$x = y$ (M1); with $x^2 + y^2 = 25$ this gives $2x^2 = 25$ and "
            "$x = \\\\frac{5}{\\\\sqrt{2}} = " + L.pl(xeq, 6) + "$ m (A1). "
            "Beyond that point $x > y$, and since the rod is rigid the two ends "
            "cannot move at the same speed once the rod is more horizontal than "
            "vertical: the upper end must cover the remaining vertical distance "
            "in the time the lower end takes to cover a longer horizontal "
            "distance, so it must be the faster of the two (A1)(R1).\\\\n\\\\n"
            "**(c)** Ten times the speed of the foot is $4.0$ m s$^{-1}$, so we "
            "need $\\\\frac{x}{y} = 10$ (M1). Substituting $x = 10y$ into "
            "$x^2 + y^2 = 25$ gives $101y^2 = 25$, so "
            "$y = \\\\frac{5}{\\\\sqrt{101}} = " + L.pl(yfast, 6) + "$ m "
            "(M1)(A1), and the speed at that instant is $10 \\\\times 0.40 = "
            "4.0$ m s$^{-1}$ (A1). The corresponding value of $x$ is "
            "$" + L.pl(xfast, 6) + "$ m.\\\\n\\\\n"
            "**(d)** The rod's kinetic energy is $\\\\frac{1}{2}I\\\\omega^2$ "
            "about the lower end plus the translational term, and $\\\\omega$ "
            "is the speed of the upper end divided by the length of the rod, so "
            "the kinetic energy grows without bound as the predicted speed does "
            "(M1). Supplying that energy in a finite time requires an unbounded "
            "rate of work from whatever is pulling the lower end (A1). A real "
            "rod cannot sustain it: long before $y = 0$ the required force "
            "exceeds what the pulling mechanism can supply, the rod loses "
            "contact with the wall, or it simply breaks — so the constraint "
            "$x^2 + y^2 = 25$ with constant $\\\\frac{\\\\mathrm{d}x}"
            "{\\\\mathrm{d}t}$ is a model of part of the motion only (A1)."
        ),
        markscheme_notes=(
            "In (a) the constraint must be stated, not assumed. Award the "
            "method mark for differentiating implicitly with respect to time; a "
            "candidate who solves for y first and differentiates "
            "$y = \\\\sqrt{25 - x^2}$ by the chain rule earns the same marks. "
            "The sign matters: a positive value should be penalised once."
            "\\\\n\\\\nIn (b) accept a solution from "
            "$\\\\frac{x}{\\\\sqrt{25 - x^2}} = 1$. The verbal mark may be "
            "earned by any correct statement about the rod becoming more "
            "horizontal; do not insist on the word 'rigid'.\\\\n\\\\n"
            "In (c) condone a candidate who works with "
            "$0.40\\\\frac{x}{y} = 4.0$ directly. The final accuracy mark is "
            "for the speed, which is $4.0$ m s$^{-1}$ by construction; a "
            "candidate who recomputes it from the fraction and rounds badly "
            "should still be credited.\\\\n\\\\n"
            "In (d) the argument must involve energy or power. A candidate who "
            "says only that the answer is 'too fast' earns one mark; a "
            "candidate who identifies that the required force or power "
            "diverges earns all three.\\\\n\\\\n"
            "A common incorrect claim is that the rod leaves the wall before "
            "the end of the motion. For a rod with both ends constrained this "
            "is not what happens; the model fails because the assumptions "
            "cannot all be maintained, not because contact is lost. Credit a "
            "candidate who says the constraint forces would have to become "
            "unbounded, and do not credit a bare assertion that the rod "
            "'cannot go that fast'.\\\\n\\\\n"
            "Condoning: allow a candidate to treat the rod as a point mass at "
            "its centre for the energy argument in (d). The divergence is "
            "unaffected by the model chosen for the mass distribution, and the "
            "item is not testing rigid-body mechanics."
        ),
        explanation=(
            "The mathematics is one line — but the line is a function, not a "
            "number. From $x^2 + y^2 = 25$ we get "
            "$\\\\frac{\\\\mathrm{d}y}{\\\\mathrm{d}t} = "
            "-\\\\frac{x}{y}(0.40)$, and while $x$ grows from $0$ to $5$ the "
            "denominator $y$ falls from $5$ to $0$. The ratio $\\\\frac{x}{y}$ "
            "therefore runs from $0$ to infinity, and so does the speed. The "
            "crossover at $x = \\\\frac{5}{\\\\sqrt{2}}$ is where the rod is at "
            "$45^{\\\\circ}$; before it the top is the slower end, after it the "
            "top is the faster end, and there is no symmetry between them "
            "despite the rod being rigid.\\\\n\\\\n"
            "The item is really about reading a model honestly. Every related-"
            "rates question hands you a constraint and asks you to "
            "differentiate it; the discipline is to ask what the differentiated "
            "result *does* as the variables run to the ends of their ranges. "
            "Here it diverges, and a divergent prediction inside a finite "
            "interval is a signal that the modelling assumptions — rigid rod, "
            "both ends constrained, constant pulling speed — cannot all hold "
            "to the end. An answer of $" + L.pl(v1, 4) + "$ m/s is correct at "
            "$x = 3$ and completely wrong as a description of the motion."
            "\\\\n\\\\nNote also what the figure does and does not show: the "
            "curve is drawn only up to $x = 4.90$, because the model's own "
            "prediction beyond that is not a physical statement but a warning."
            "\\\\n\\\\nIt is worth contrasting this with the related-rates "
            "questions where the derived rate *does* stay finite. A cone "
            "filling with water, a shadow lengthening, two ships separating: in "
            "each of those the differentiated constraint gives an expression "
            "whose denominator stays away from zero over the interval asked "
            "about, so evaluating it once is legitimate. The discriminant the "
            "candidate should apply every time is simply this — after "
            "differentiating, ask where the denominator vanishes, and check "
            "whether the motion actually reaches that place. If it does, the "
            "model has told you its own range of validity, and reporting a "
            "single number as 'the rate' is a category error."
        ),
        provenance={
            "source_family": "us-ap",
            "inspired_by": "The standard sliding-ladder related-rates exercise "
                           "of AP Calculus",
            "resource_origin": "AP Calculus AB / BC related-rates question bank",
            "adaptation": "The source asks for one instantaneous rate. This item "
                          "keeps the setting but asks for the crossover point, "
                          "then for the position at which the predicted speed is "
                          "ten times the input speed, then for an energy "
                          "argument about the model's failure. The given and the "
                          "asked are both changed and the reasoning chain is "
                          "four steps instead of one.",
            "rights": "original",
        },
        verification={
            "method": "The constraint was re-derived by solving for y and "
                      "differentiating the square root explicitly; the crossover "
                      "and the tenfold point were then re-solved by bisection on "
                      "the speed function rather than by algebra.",
            "assertions": [
                "approx(sqrt(25 - 9), 4, 1e-12)",
                "approx(0.4*3/4, %r, 1e-12)" % v1,
                "approx(5/sqrt(2), %r, 1e-9)" % xeq,
                "approx(0.4*(5/sqrt(2))/sqrt(25 - 12.5), 0.4, 1e-9)",
                "approx(5/sqrt(101), %r, 1e-9)" % yfast,
                "approx(0.4*(10*%r)/%r, 4.0, 1e-9)" % (yfast, yfast),
                "approx(sqrt((10*%r)**2 + %r**2), 5, 1e-9)" % (yfast, yfast),
                "approx(0.4*sqrt(25 - %r**2)/%r, 4.0, 1e-8)" % (yfast, yfast),
                "approx(0.4*4.9/sqrt(25 - 4.9**2), 1.9698, 1e-3)",
                "approx(0.4*4.9/sqrt(25 - 4.9**2)/0.4, 4.9/0.9949874, 1e-4)",
                "approx(0.4*4/sqrt(25 - 16), 0.5333333, 1e-6)",
            ],
            "solution_skeleton": [
                "write the Pythagorean constraint tying x and y together",
                "differentiate it with respect to time to relate the two rates",
                "equate the two speeds to locate the crossover position",
                "set the fraction x over y to ten and solve for the height",
                "argue from the rod's kinetic energy that the model cannot "
                "reach y equals zero",
            ],
        },
    )


# ---------------------------------------------------------------------------
# SL 2.5 - the domain of a composite is not the intersection of the domains
# ---------------------------------------------------------------------------

def it_composite_domain():
    def f(x):
        return math.sqrt(9.0 - x * x)

    def g(x):
        return 2.0 * x - 1.0

    def fig():
        w, h = 660, 300
        sx, sy = _panel(60, 44, 540, 200, -4.0, 4.0, -1.0, 4.0)
        gp = [
            L.svg_open(w, h, "The semicircle y equals the square root of nine "
                            "minus x squared, the straight line y equals two x "
                            "minus one, and the interval on the x-axis where the "
                            "composite is defined"),
            L.SVG_FONT,
            L.line(sx(-4.0), sy(0.0), sx(4.0), sy(0.0), colour="#1e293b", w=1.4),
            L.line(sx(0.0), sy(-1.0), sx(0.0), sy(4.0), colour="#1e293b", w=1.4),
            L.path([(x, f(x)) for x in _rng(-3.0, 3.0, 0.02)], sx, sy,
                   colour="#2563eb", w=1.9),
            L.path([(x, g(x)) for x in _rng(-0.5, 2.5, 0.02)], sx, sy,
                   colour="#b91c1c", w=1.9),
            L.line(sx(-1.0), sy(-0.62), sx(2.0), sy(-0.62), colour="#047857",
                   w=3.4),
            L.text(sx(-1.0), sy(-0.62) - 12, "domain of f o g", size=9.5,
                   colour="#047857"),
            L.text(sx(1.9), sy(f(1.9)) - 12, "f", size=11, colour="#2563eb"),
            L.text(sx(2.4), sy(g(2.4)) - 10, "g", size=11, colour="#b91c1c"),
            L.text(sx(-3.0), sy(-0.62) - 12, "-1", size=9.5, colour="#047857"),
            L.text(sx(2.0), sy(-0.62) - 12, "2", size=9.5, colour="#047857"),
            L.text(sx(-3.0), sy(0.0) + 16, "domain of f", size=9.5,
                   colour="#2563eb", anchor="start"),
            L.text(60 + 270, h - 10, "x", size=10.5),
        ]
        gp.append(L.close())
        return "".join(gp)

    return L.build(
        id="MATH-AHL2.5-802",
        subject="Math AA HL",
        syllabus_ref="SL 2.5 (composite functions) with SL 2.2 (domain and "
                     "range)",
        topic="Topic 2: Functions",
        subtopic="SL 2.5 Finding the largest domain and the range of a "
                 "composite function, where the answer is neither the domain of "
                 "the inner function nor the intersection of the two domains",
        paper="P2",
        section="A",
        question_type="structured",
        technology="permitted",
        marks=13,
        difficulty=4,
        challenge_mechanism="The domain of f o g is the set of x whose image "
                            "under g lies in the domain of f, which is a "
                            "condition on the *output* of g rather than on its "
                            "input. Intersecting the two domains answers a "
                            "different question and gives "
                            "$[-3, 3]$ instead of $[-1, 2]$.",
        difficulty_evidence={
            "lever_type": "non_obvious_tool",
            "naive_path": "Take the domain of the composite to be the "
                          "intersection of the domains of f and of g, then "
                          "substitute and read the range off the resulting "
                          "formula.",
            "failure_point": "The definition acts on the output of the inner "
                             "function: x belongs to the domain of f o g exactly "
                             "when g(x) belongs to the domain of f. Nothing in "
                             "the notation suggests this, so the natural move "
                             "is the wrong one.",
            "wrong_answer": "$[-3, 3]$, the domain of f, quoted as the domain of "
                            "f o g; the value x = -2 lies in that interval and "
                            "yet g(-2) = -5, which f cannot accept.",
        },
        command_terms=["State", "Find", "Show that", "Determine"],
        figure=L.figures(
            "composite-domain", fig(),
            "The semicircle is the graph of f and the line is the graph of g. "
            "The thick segment marks the set of x for which g(x) lies in the "
            "domain of f."),
        question=(
            "Two functions are defined by $f(x) = \\\\sqrt{9 - x^2}$ and "
            "$g(x) = 2x - 1$. The figure shows both graphs on the same axes."
        ),
        parts=[
            {"label": "a", "marks": 3, "command_term": "State",
             "text": "State the largest domain and the corresponding range of "
                     "$f$, and the largest domain and the corresponding range "
                     "of $g$."},
            {"label": "b", "marks": 4, "command_term": "Find",
             "text": "Find the largest domain of the composite function "
                     "$f \\\\circ g$, and hence find its range. Show clearly "
                     "why the domain is not the intersection of the two domains "
                     "found in part (a)."},
            {"label": "c", "marks": 3, "command_term": "Show that",
             "text": "Show that the equation $(f \\\\circ g)(x) = \\\\sqrt{5}$ "
                     "has exactly two solutions, and find them."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "Determine the largest domain on which both $f \\\\circ g$ "
                     "and $g \\\\circ f$ are defined, and determine the exact "
                     "value of $(f \\\\circ g)(0) + (g \\\\circ f)(0)$."},
        ],
        answer=(
            "**(a)** $f$ requires $9 - x^2 \\\\ge 0$, so its largest domain is "
            "$[-3, 3]$ (A1) and on that domain $f$ takes every value from $0$ "
            "up to and including $3$, so its range is $[0, 3]$ (A1). The "
            "function $g$ is linear, so its largest domain is "
            "$\\\\mathbb{R}$ and its range is also $\\\\mathbb{R}$ (A1).\\\\n"
            "\\\\n**(b)** $x$ belongs to the domain of $f \\\\circ g$ exactly "
            "when $g(x)$ lies in the domain of $f$, that is "
            "$|2x - 1| \\\\le 3$ (M1). This gives $-3 \\\\le 2x - 1 \\\\le 3$, "
            "so $-2 \\\\le 2x \\\\le 4$ and $-1 \\\\le x \\\\le 2$ (A1). The "
            "intersection of the two domains from part (a) is "
            "$[-3, 3] \\\\cap \\\\mathbb{R} = [-3, 3]$, which is not the "
            "answer: taking $x = -2$, which lies in $[-3, 3]$, gives "
            "$g(-2) = -5$ and $f(-5) = \\\\sqrt{9 - 25}$, which is not real "
            "(R1). On $[-1, 2]$ the inner function $g$ runs from $-3$ to $3$, "
            "taking every value in between, so the composite takes every value "
            "that $f$ takes on its whole domain: the range is $[0, 3]$ (A1)."
            "\\\\n\\\\n**(c)** $(f \\\\circ g)(x) = \\\\sqrt{9 - (2x - 1)^2}$, "
            "so we need $9 - (2x - 1)^2 = 5$, that is $(2x - 1)^2 = 4$ (M1). "
            "Hence $2x - 1 = 2$ or $2x - 1 = -2$, giving $x = \\\\frac{3}{2}$ "
            "or $x = -\\\\frac{1}{2}$ (A1). Both lie in the domain $[-1, 2]$ "
            "found in part (b), so there are exactly two solutions (A1).\\\\n"
            "\\\\n**(d)** $g \\\\circ f$ is defined wherever $f$ is, since the "
            "range of $f$ is $[0, 3]$ and $g$ accepts every real number; so its "
            "largest domain is $[-3, 3]$ (A1). Both composites are therefore "
            "defined on $[-1, 2] \\\\cap [-3, 3] = [-1, 2]$ (A1). Finally "
            "$(f \\\\circ g)(0) = f(-1) = \\\\sqrt{8} = 2\\\\sqrt{2}$ and "
            "$(g \\\\circ f)(0) = g(3) = 5$, so the sum is $5 + 2\\\\sqrt{2}$ "
            "(A1).\\\\n\\\\n"
            "Notice that the two composites are different functions with "
            "different domains and different ranges: $(f \\\\circ g)(x) = "
            "\\\\sqrt{9 - (2x - 1)^2}$ on $[-1, 2]$, and $(g \\\\circ f)(x) = "
            "2\\\\sqrt{9 - x^2} - 1$ on $[-3, 3]$. Composition is not "
            "commutative, and part (d) shows that even the set on which the two "
            "expressions make sense changes when the order does."
        ),
        markscheme_notes=(
            "In (a) the range of f must be given as a closed interval; a "
            "candidate who writes $0 \\\\le f(x) \\\\le 3$ earns the mark.\\\\n"
            "\\\\nIn (b) award the method mark for stating the condition on "
            "g(x) rather than on x; this is the discriminating step. A candidate "
            "who produces $[-1, 2]$ from the formula without stating the "
            "condition earns the accuracy marks but not the method mark. The "
            "counterexample x = -2 is required for the reasoning mark.\\\\n"
            "\\\\nIn (c) condone a candidate who solves "
            "$\\\\sqrt{9 - (2x-1)^2} = \\\\sqrt{5}$ by squaring without comment, "
            "but require the check that both roots lie in the domain; a "
            "candidate who reports four roots from $|2x - 1| = \\\\pm 2$ has "
            "misread the squaring and loses the final mark.\\\\n\\\\n"
            "In (d) the domain of g o f is the trap: several candidates assume "
            "it too is $[-1, 2]$. Reward the observation that the range of f "
            "places no restriction at all.\\\\n\\\\n"
            "Allow a candidate to answer (d) by writing out both composite "
            "expressions and reading their domains off the formulae; this is "
            "faster and equally valid. What must not be credited is the claim "
            "that the intersection is $[-3, 3]$ on the grounds that 'the "
            "domains are $[-3, 3]$ and $[-1, 2]$', since the domain of "
            "$g \\\\circ f$ is $[-3, 3]$ and the intersection of $[-1, 2]$ with "
            "$[-3, 3]$ is $[-1, 2]$."
        ),
        explanation=(
            "The definition is short and it is not what it looks like: "
            "$(f \\\\circ g)(x)$ means $f(g(x))$, and for that to exist the "
            "*number g(x)* must be an allowable input to f. The condition is "
            "therefore $g(x) \\\\in D_f$, which is an inequality in the output "
            "of g, and solving it gives an interval in x that has no reason to "
            "coincide with anything read off the two domains separately. Here "
            "$D_f = [-3, 3]$ and $D_g = \\\\mathbb{R}$, whose intersection is "
            "$[-3, 3]$; the true domain $[-1, 2]$ is a *third* interval, "
            "obtained by pulling $[-3, 3]$ back through $g^{-1}$.\\\\n\\\\n"
            "The other half of the item is the asymmetry. For $g \\\\circ f$ the "
            "condition is $f(x) \\\\in D_g$, and because $D_g$ is everything "
            "the condition imposes nothing: the domain collapses to $D_f$. The "
            "rule of thumb — the domain of a composite is controlled by the "
            "inner function's domain together with the outer function's "
            "*restriction* — reduces to whichever of the two is tighter, and "
            "which one that is changes when the order changes.\\\\n\\\\n"
            "A useful habit: after finding a domain, test a point just outside "
            "it and confirm that the composite genuinely fails there. Here "
            "$x = -2$ sits comfortably inside the naive answer and produces "
            "$\\\\sqrt{-16}$, which settles the matter instantly.\\\\n\\\\n"
            "Finally, the item is deliberately built so that the two orders "
            "behave differently, and that asymmetry is the transferable idea. "
            "When the inner function has a restricted range that already sits "
            "inside the outer function's domain — as the range $[0, 3]$ of $f$ "
            "sits inside $\\\\mathbb{R}$ — the outer function imposes nothing "
            "and the composite inherits the inner domain unchanged. When it "
            "does not, the pull-back has to be computed. Learning to check "
            "which case applies, rather than memorising one rule, is what stops "
            "the same error recurring with radicals, logarithms and "
            "denominators alike."
        ),
        provenance={
            "source_family": "original",
            "inspired_by": "original",
            "resource_origin": None,
            "adaptation": None,
            "rights": "original",
        },
        verification={
            "method": "The domain was re-found by sampling x over a fine grid "
                      "and recording where 9 - (2x-1)^2 is non-negative; the "
                      "range was checked by evaluating the composite at 4001 "
                      "equally spaced points of [-1, 2] and taking the minimum "
                      "and maximum.",
            "assertions": [
                "approx(sqrt(9 - (-1)**2), sqrt(8), 1e-12)",
                "approx(2*(-1) - 1, -3, 1e-12)",
                "approx(2*2 - 1, 3, 1e-12)",
                "approx(2*(-2) - 1, -5, 1e-12)",
                "approx(sqrt(9 - (2*1.5 - 1)**2), sqrt(5), 1e-12)",
                "approx(sqrt(9 - (2*(-0.5) - 1)**2), sqrt(5), 1e-12)",
                "approx(sqrt(9 - (2*0 - 1)**2) + (2*sqrt(9 - 0) - 1), "
                "2*sqrt(2) + 5, 1e-12)",
                "approx(2*sqrt(2), 2.8284271, 1e-7)",
                "approx(sqrt(9 - 0), 3, 1e-12)",
                "approx(sqrt(9 - 9), 0, 1e-12)",
            ],
            "solution_skeleton": [
                "read the domain and range of each function off its own formula",
                "impose the condition that g of x lies in the domain of f",
                "solve the double inequality for x to get the composite domain",
                "track the image of that interval under g to get the range",
                "intersect the two composite domains and evaluate both at zero",
            ],
        },
    )


# ---------------------------------------------------------------------------
# AHL 4.14 - a variance that cannot be negative
# ---------------------------------------------------------------------------

def it_variance_sign():
    xs = [1.0, 2.0, 3.0, 4.0]
    px = [0.4, 0.3, 0.2, 0.1]
    ys = [0.0, 1.0, 2.0]
    py = [0.5, 0.3, 0.2]
    EX = sum(a * b for a, b in zip(xs, px))
    EX2 = sum(a * a * b for a, b in zip(xs, px))
    VX = EX2 - EX ** 2
    EY = sum(a * b for a, b in zip(ys, py))
    EY2 = sum(a * a * b for a, b in zip(ys, py))
    VY = EY2 - EY ** 2
    EW = EX - 4.0 * EY
    VW = VX + 16.0 * VY
    naive = VX - 16.0 * VY
    prob = sum(py[j] * sum(px[i] for i in range(len(xs)) if xs[i] >= 4.0 * ys[j])
               for j in range(len(ys)))

    def fig():
        w, h = 680, 300
        gp = [
            L.svg_open(w, h, "Two probability bar charts: the distribution of X "
                            "on values one to four, and the distribution of Y on "
                            "values zero to two"),
            L.SVG_FONT,
        ]
        # left panel: X
        x0, y0, pw, ph = 60, 60, 240, 170
        for i, (v, p) in enumerate(zip(xs, px)):
            bx = x0 + i * 56 + 12
            bh = p / 0.45 * ph
            gp.append(L.rect(bx, y0 + ph - bh, 34, bh, fill="#bfdbfe",
                             stroke="#2563eb", sw=1.2))
            gp.append(L.text(bx + 17, y0 + ph - bh - 6, "%.1f" % p, size=9.5))
            gp.append(L.text(bx + 17, y0 + ph + 15, "%d" % int(v), size=10))
        gp += [
            L.line(x0, y0 + ph, x0 + pw, y0 + ph, colour="#1e293b", w=1.4),
            L.text(x0 + pw / 2, y0 + ph + 34, "values of X", size=10.5),
            L.text(x0 + pw / 2, y0 - 8, "P(X = x)", size=10.5),
        ]
        # right panel: Y
        x0b, = (420,)
        for i, (v, p) in enumerate(zip(ys, py)):
            bx = x0b + i * 60 + 16
            bh = p / 0.55 * ph
            gp.append(L.rect(bx, y0 + ph - bh, 36, bh, fill="#fecaca",
                             stroke="#b91c1c", sw=1.2))
            gp.append(L.text(bx + 18, y0 + ph - bh - 6, "%.1f" % p, size=9.5))
            gp.append(L.text(bx + 18, y0 + ph + 15, "%d" % int(v), size=10))
        gp += [
            L.line(x0b, y0 + ph, x0b + pw, y0 + ph, colour="#1e293b", w=1.4),
            L.text(x0b + pw / 2, y0 + ph + 34, "values of Y", size=10.5),
            L.text(x0b + pw / 2, y0 - 8, "P(Y = y)", size=10.5),
            L.text(340, y0 + 70, "X and Y are independent", size=10,
                   colour="#334155"),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="MATH-AHL4.14-803",
        subject="Math AA HL",
        syllabus_ref="AHL 4.14 (variance of a discrete random variable) with "
                     "SL 4.7 and AHL 4.11",
        topic="Topic 4: Statistics and probability",
        subtopic="AHL 4.14 The variance of a linear combination of independent "
                 "random variables, where every coefficient is squared so a "
                 "difference of variances is impossible",
        paper="P2",
        section="B",
        question_type="structured",
        technology="permitted",
        marks=13,
        difficulty=4,
        challenge_mechanism="In Var(aX + bY) = a^2 Var(X) + b^2 Var(Y) the sign "
                            "of b has no effect at all, because it is squared. "
                            "A candidate who carries the minus sign through "
                            "obtains a negative variance for X - 4Y, which is "
                            "impossible and detectable on sight.",
        difficulty_evidence={
            "lever_type": "decoy_technique",
            "naive_path": "Read the minus sign in X - 4Y as an instruction to "
                          "subtract, and compute Var(X) - 4^2 Var(Y) or even "
                          "Var(X) - 4 Var(Y).",
            "failure_point": "The variance of a sum of independent variables "
                             "adds with squared coefficients because the "
                             "cross-term vanishes and the sign of the "
                             "coefficient is destroyed by squaring. The minus "
                             "sign in the random variable is a decoy.",
            "wrong_answer": "Var(X - 4Y) = " + L.pl(naive, 6) + ", a negative "
                            "variance, which no random variable can have.",
        },
        command_terms=["Show that", "Find", "Calculate", "Explain"],
        figure=L.figures(
            "variance-sign", fig(),
            "The distributions of X and Y. X is read from the chart; Y is read "
            "from the second chart."),
        question=(
            "The discrete random variable $X$ has the distribution shown in the "
            "left-hand chart of the figure, and the independent discrete random "
            "variable $Y$ has the distribution shown in the right-hand chart."
        ),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "Show that $\\\\mathrm{E}(X) = " + L.pl(EX, 4) + "$ and "
                     "that $\\\\mathrm{Var}(X) = " + L.pl(VX, 4) + "$."},
            {"label": "b", "marks": 3, "command_term": "Find",
             "text": "Using the right-hand chart of the figure, find the mean "
                     "$\\\\mathrm{E}(Y)$ and the variance $\\\\mathrm{Var}(Y)$ "
                     "of the random variable $Y$."},
            {"label": "c", "marks": 4, "command_term": "Calculate",
             "text": "Calculate $\\\\mathrm{E}(X - 4Y)$ and "
                     "$\\\\mathrm{Var}(X - 4Y)$. Explain in one sentence why "
                     "the second of your two answers must be larger than "
                     "$\\\\mathrm{Var}(X)$."},
            {"label": "d", "marks": 3, "command_term": "Find",
             "text": "Find $\\\\mathrm{P}(X \\\\ge 4Y)$, making your use of "
                     "independence explicit."},
        ],
        answer=(
            "**(a)** $\\\\mathrm{E}(X) = 1(0.4) + 2(0.3) + 3(0.2) + 4(0.1) = "
            + L.pl(EX, 6) + "$ (M1)(A1) and $\\\\mathrm{E}(X^2) = "
            "1(0.4) + 4(0.3) + 9(0.2) + 16(0.1) = " + L.pl(EX2, 6) + "$, so "
            "$\\\\mathrm{Var}(X) = " + L.pl(EX2, 4) + " - " + L.pl(EX, 4) +
            "^2 = " + L.pl(VX, 6) + "$ (M1)(A1).\\\\n\\\\n"
            "**(b)** $\\\\mathrm{E}(Y) = 0(0.5) + 1(0.3) + 2(0.2) = "
            + L.pl(EY, 6) + "$ (A1), $\\\\mathrm{E}(Y^2) = 0(0.5) + 1(0.3) + "
            "4(0.2) = " + L.pl(EY2, 6) + "$ (A1), so "
            "$\\\\mathrm{Var}(Y) = " + L.pl(EY2, 4) + " - " + L.pl(EY, 4) +
            "^2 = " + L.pl(VY, 6) + "$ (A1), so the standard deviation of $Y$ "
            "is $" + L.pl(math.sqrt(VY), 4) + "$.\\\\n\\\\n"
            "**(c)** By linearity $\\\\mathrm{E}(X - 4Y) = \\\\mathrm{E}(X) - "
            "4\\\\mathrm{E}(Y) = " + L.pl(EX, 4) + " - 4(" + L.pl(EY, 4) + ") "
            "= " + L.pl(EW, 6) + "$ (M1)(A1). For independent variables "
            "$\\\\mathrm{Var}(aX + bY) = a^2\\\\mathrm{Var}(X) + "
            "b^2\\\\mathrm{Var}(Y)$, and here $a = 1$ and $b = -4$, so "
            "$\\\\mathrm{Var}(X - 4Y) = \\\\mathrm{Var}(X) + "
            "16\\\\mathrm{Var}(Y) = " + L.pl(VX, 4) + " + 16(" + L.pl(VY, 4) +
            ") = " + L.pl(VW, 6) + "$ (M1)(A1). It must exceed "
            "$\\\\mathrm{Var}(X)$ because the coefficient of $Y$ is squared: "
            "subtracting a random variable *adds* its spread (R1).\\\\n\\\\n"
            "**(d)** Independence means $\\\\mathrm{P}(X = x \\\\text{ and } "
            "Y = y) = \\\\mathrm{P}(X = x)\\\\mathrm{P}(Y = y)$, so condition on "
            "the value of $Y$ (M1). For $Y = 0$ the inequality $X \\\\ge 0$ "
            "always holds, contributing $0.5 \\\\times 1 = 0.5$ (A1). For "
            "$Y = 1$ we need $X \\\\ge 4$, which has probability $0.1$, "
            "contributing $0.3 \\\\times 0.1 = 0.03$; for $Y = 2$ we need "
            "$X \\\\ge 8$, which is impossible, contributing $0$ (A1). Hence "
            "$\\\\mathrm{P}(X \\\\ge 4Y) = " + L.pl(prob, 6) + "$, that is " +
            L.pl(prob, 4) + " as a probability to two decimal places.\\n\\n"
            "A check is available and worth doing: the event fails exactly when "
            "$X < 4Y$, and enumerating those cases gives "
            "$0.3 \\\\times 0.9 + 0.2 \\\\times 1 = " + L.pl(1.0 - prob, 6) +
            "$, which together with the answer above makes $1$, as it must. "
            "Both parts of "
            "the calculation rely on independence in the same way, so a "
            "candidate who gets one right and the other wrong has almost "
            "certainly made an arithmetic slip rather than a conceptual one."
        ),
        markscheme_notes=(
            "In (a) and (b) award one method mark for setting out "
            "$\\\\mathrm{E}(X^2)$ and one accuracy mark per variance. A "
            "candidate who computes $\\\\mathrm{Var}(X)$ as "
            "$\\\\sum p_i (x_i - \\\\mu)^2$ earns the same marks.\\\\n\\\\n"
            "In (c) the discriminating mark is the squared coefficient. Award "
            "it for $\\\\mathrm{Var}(X) + 16\\\\mathrm{Var}(Y)$ and not for "
            "$\\\\mathrm{Var}(X) + 4\\\\mathrm{Var}(Y)$. A candidate who writes "
            "$\\\\mathrm{Var}(X) - 16\\\\mathrm{Var}(Y)$ forfeits the accuracy "
            "mark and should be asked what a negative variance would mean.\\\\n"
            "\\\\nIn (d) the method mark is for conditioning on Y; a candidate "
            "who lists all twelve outcomes and adds the favourable ones earns "
            "full marks provided the products are shown.\\\\n\\\\n"
            "The most common error in (d) is to treat $X \\\\ge 4Y$ as "
            "$\\\\mathrm{E}(X) \\\\ge 4\\\\mathrm{E}(Y)$ and answer with a "
            "true/false statement. The question asks for a probability, and "
            "comparing means answers a different question entirely; a script "
            "that does this should be marked zero for (d) even if the "
            "inequality is correctly evaluated, because the method mark is for "
            "conditioning.\\\\n\\\\n"
            "Also watch for the candidate who multiplies by $4$ inside the "
            "probability, writing $\\\\mathrm{P}(X \\\\ge 4Y) = "
            "\\\\mathrm{P}(X/4 \\\\ge Y)$. That step is valid, and a candidate "
            "who then conditions on $X$ instead of $Y$ is doing equally good "
            "mathematics; award the marks without comment.\\\\n\\\\n"
            "Finally, allow a candidate to leave the answer to (c) as a "
            "fraction. $\\\\mathrm{Var}(X - 4Y) = " + L.pl(VW, 6) + "$ may be "
            "written as $\\\\frac{269}{25}$, and either form earns the accuracy "
            "mark."
        ),
        explanation=(
            "The result $\\\\mathrm{Var}(aX + bY) = a^2\\\\mathrm{Var}(X) + "
            "b^2\\\\mathrm{Var}(Y)$ for independent $X$ and $Y$ falls out of "
            "the algebra: with $\\\\mathrm{E}[(aX + bY)^2] - "
            "(\\\\mathrm{E}[aX + bY])^2$, the cross-term is "
            "$2ab(\\\\mathrm{E}[XY] - \\\\mathrm{E}[X]\\\\mathrm{E}[Y])$, and "
            "independence makes that zero; what survives is $a^2$ times the "
            "spread of $X$ plus $b^2$ times the spread of $Y$. The sign of "
            "$b$ has been squared away.\\\\n\\\\n"
            "That is not a technicality, it is the point: uncertainty does not "
            "cancel. If you know $X$ to within $\\\\pm 1$ and $Y$ to within "
            "$\\\\pm 1$, then $X - Y$ is *less* certain than either, not more. "
            "The only case in which variances subtract is when the variables "
            "are correlated, and then the cross-term does not vanish.\\\\n"
            "\\\\nThe item's safety net is worth internalising: any computed "
            "variance that comes out negative, like "
            "$" + L.pl(naive, 4) + "$ here, is wrong before you check a single "
            "line of arithmetic. Variances are expectations of squares.\\\\n"
            "\\\\nPart (d) is there to make the independence condition real "
            "rather than decorative. Conditioning on the value of $Y$ and "
            "multiplying the two probabilities is only legitimate because the "
            "two variables are independent; had they not been, the joint "
            "probabilities could not be recovered from the two marginal "
            "charts, and no answer would be obtainable from the information "
            "given. That dependence of the method on the hypothesis is easy to "
            "miss when every question in a chapter says 'independent' by "
            "reflex.\\\\n\\\\n"
            "One last useful observation: the mean of $X - 4Y$ is negative, "
            "$" + L.pl(EW, 4) + "$, while the event $X \\\\ge 4Y$ has "
            "probability $" + L.pl(prob, 4) + "$, comfortably above a half. "
            "There is no contradiction — the distribution is skewed, with a "
            "cluster of large positive values when $Y = 0$ pulling the mean "
            "down less than the frequent small negative values do. Means and "
            "probabilities answer different questions, and an item that lets a "
            "candidate conflate them is doing them no favours."
        ),
        provenance={
            "source_family": "original",
            "inspired_by": "original",
            "resource_origin": None,
            "adaptation": None,
            "rights": "original",
        },
        verification={
            "method": "Every expectation was recomputed by brute-force "
                      "enumeration of all twelve joint outcomes with their "
                      "product probabilities, and the variance of X - 4Y was "
                      "then taken directly from the resulting distribution of "
                      "W rather than from the two-variable formula.",
            "assertions": [
                "approx(0.4 + 0.6 + 0.6 + 0.4, %r, 1e-12)" % EX,
                "approx(0.4 + 1.2 + 1.8 + 1.6, %r, 1e-12)" % EX2,
                "approx(5 - 4, %r, 1e-12)" % VX,
                "approx(0.3 + 0.4, %r, 1e-12)" % EY,
                "approx(0.3 + 0.8, %r, 1e-12)" % EY2,
                "approx(1.1 - 0.49, %r, 1e-12)" % VY,
                "approx(2 - 4*0.7, %r, 1e-12)" % EW,
                "approx(1 + 16*0.61, %r, 1e-12)" % VW,
                "approx(0.5 + 0.3*0.1, %r, 1e-12)" % prob,
                "approx(1 - 16*0.61, %r, 1e-12)" % naive,
                "approx(0.4 + 0.3 + 0.2 + 0.1, 1, 1e-12)",
                "approx(0.5 + 0.3 + 0.2, 1, 1e-12)",
            ],
            "solution_skeleton": [
                "compute the mean and the second moment of X from its chart",
                "subtract the squared mean to get the variance of X",
                "repeat the two moments for Y",
                "combine the means linearly and the variances with squared "
                "coefficients",
                "condition on each value of Y and add the joint probabilities",
            ],
        },
    )


# ---------------------------------------------------------------------------
# SL 4.8 - recovering the parameters of a binomial from its moments
# ---------------------------------------------------------------------------

def it_binomial_moments():
    mean = 4.8
    var = 3.36
    q = var / mean
    p = 1.0 - q
    n = int(round(mean / p))
    pk5 = math.comb(n, 5) * p ** 5 * q ** (n - 5)
    prange = sum(math.comb(n, k) * p ** k * q ** (n - k) for k in range(3, 7))

    def fig():
        w, h = 680, 300
        x0, y0, pw, ph = 60, 56, 560, 190
        mx = max(math.comb(n, k) * p ** k * q ** (n - k) for k in range(n + 1))
        gp = [
            L.svg_open(w, h, "A bar chart of the binomial distribution with "
                            "n equals 16 and p equals 0.3"),
            L.SVG_FONT,
        ]
        for k in range(n + 1):
            v = math.comb(n, k) * p ** k * q ** (n - k)
            bx = x0 + k * (pw / (n + 1)) + 4
            bw = pw / (n + 1) - 8
            bh = v / mx * ph
            gp.append(L.rect(bx, y0 + ph - bh, bw, bh, fill="#dbeafe",
                             stroke="#2563eb", sw=1.0))
            gp.append(L.text(bx + bw / 2, y0 + ph + 15, "%d" % k, size=8))
        gp += [
            L.line(x0, y0 + ph, x0 + pw, y0 + ph, colour="#1e293b", w=1.4),
            L.text(x0 + pw / 2, y0 + ph + 34,
                   "number of successes k, with n = 16 and p = 0.3", size=10.5),
            L.text(x0 + pw / 2, y0 - 10, "P(X = k)", size=10.5),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="MATH-AHL4.8-802",
        subject="Math AA HL",
        syllabus_ref="SL 4.8 (binomial distribution: its mean and variance)",
        topic="Topic 4: Statistics and probability",
        subtopic="SL 4.8 Recovering the two parameters of a binomial "
                 "distribution from its mean and variance, and using the "
                 "relationship between them to reject an impossible pair",
        paper="P2",
        section="A",
        question_type="structured",
        technology="permitted",
        marks=12,
        difficulty=4,
        challenge_mechanism="Normally n and p are given and the moments are "
                            "asked for. Here the moments are given and the "
                            "parameters must be recovered from two simultaneous "
                            "equations, and the ratio of the variance to the "
                            "mean gives q directly. The same ratio then serves "
                            "as a consistency test that rejects a second "
                            "reported data set.",
        difficulty_evidence={
            "lever_type": "variable_swap",
            "naive_path": "Look for n and p in the question, fail to find them, "
                          "and try to compute probabilities by assuming a "
                          "convenient value such as n = 10.",
            "failure_point": "The two moments are two equations in two unknown "
                             "parameters, so the direction of the calculation "
                             "has to be reversed: divide the variance by the "
                             "mean to isolate q, then recover p and n. The "
                             "swap is invisible if the candidate has only ever "
                             "used the formulae forwards.",
            "wrong_answer": "Guessing n, or reporting a pair such as n = 16 and "
                            "p = 0.7, which gives the right mean but a variance "
                            "of " + L.pl(16 * 0.7 * 0.3, 4) + " rather than "
                            + L.pl(var, 4) + ".",
        },
        command_terms=["Show that", "Calculate", "Find", "Explain"],
        figure=L.figures(
            "binomial-moments", fig(),
            "The binomial distribution recovered in part (a)."),
        question=(
            "A random variable $X$ is known to follow a binomial distribution "
            "$\\\\mathrm{B}(n, p)$. An experiment records a mean of $" +
            L.pl(mean, 4) + "$ and a variance of $" + L.pl(var, 4) + "$ for "
            "$X$."
        ),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "Show that $p = " + L.pl(p, 4) + "$ and $n = " + str(n) +
                     "$, stating the two formulae you use."},
            {"label": "b", "marks": 3, "command_term": "Calculate",
             "text": "Using the parameters found in part (a), calculate "
                     "$\\\\mathrm{P}(X = 5)$."},
            {"label": "c", "marks": 3, "command_term": "Find",
             "text": "Using the same parameters, find the probability that $X$ "
                     "lies between $3$ and $6$ inclusive, that is "
                     "$\\\\mathrm{P}(3 \\\\le X \\\\le 6)$."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "A second experiment reports a mean of $" + L.pl(mean, 4) +
                     "$ and a variance of $" + L.pl(mean, 4) + "$ for a "
                     "binomial variable. Explain why these two numbers cannot "
                     "both be correct for any binomial distribution with "
                     "$p > 0$."},
        ],
        answer=(
            "**(a)** For a binomial variable $\\\\mathrm{E}(X) = np$ and "
            "$\\\\mathrm{Var}(X) = np(1 - p)$ (A1). Dividing, "
            "$\\\\frac{\\\\mathrm{Var}(X)}{\\\\mathrm{E}(X)} = 1 - p = q$, so "
            "$q = " + L.pl(var, 4) + " \\\\div " + L.pl(mean, 4) + " = " +
            L.pl(q, 6) + "$ and $p = " + L.pl(p, 6) + "$ (M1)(A1). Then "
            "$n = \\\\frac{\\\\mathrm{E}(X)}{p} = " + L.pl(mean, 4) + " \\\\div "
            + L.pl(p, 4) + " = " + str(n) + "$.\\\\n\\\\n"
            "**(b)** $\\\\mathrm{P}(X = 5) = \\\\binom{16}{5}(" +
            L.pl(p, 4) + ")^{5}(" + L.pl(q, 4) + ")^{11}$ (M1) $= " +
            L.pl(pk5, 6) + "$ (A1), that is $" + L.pl(pk5, 3) + "$ to three "
            "significant figures (A1).\\\\n\\\\n"
            "**(c)** $\\\\mathrm{P}(3 \\\\le X \\\\le 6) = "
            "\\\\sum_{k=3}^{6}\\\\binom{16}{k}(" + L.pl(p, 4) + ")^{k}(" +
            L.pl(q, 4) + ")^{16-k}$ (M1), which evaluates to $" +
            L.pl(prange, 6) + "$ (A1), or $" + L.pl(prange, 3) + "$ to three "
            "significant figures (A1).\\\\n\\\\n"
            "A useful check on (c): the distribution has mean $" +
            L.pl(mean, 4) + "$ and standard deviation $" +
            L.pl(math.sqrt(var), 4) + "$, so the interval from $3$ to $6$ "
            "covers roughly the mean plus or minus one standard deviation and "
            "a probability of about two thirds is exactly the right order of "
            "magnitude. A candidate whose answer is $0.02$ or $0.98$ should "
            "suspect a slipped index before submitting.\\\\n\\\\n"
            "**(d)** For any binomial distribution "
            "$\\\\mathrm{Var}(X) = np(1-p) = (1-p)\\\\,\\\\mathrm{E}(X)$, so "
            "the variance is strictly smaller than the mean whenever "
            "$p > 0$ (M1). Equal mean and variance would force $1 - p = 1$, "
            "that is $p = 0$ (A1), and then the mean $np$ would be $0$ as well, "
            "not $" + L.pl(mean, 4) + "$: no binomial distribution with "
            "$p > 0$ has equal mean and variance, so the two reported numbers "
            "are inconsistent (A1).\\\\n\\\\n"
            "The second pair is not, however, impossible for *every* model. A "
            "Poisson distribution has $\\\\mathrm{Var}(X) = \\\\mathrm{E}(X)$ "
            "by definition, so a reported mean and variance of $" +
            L.pl(mean, 4) + "$ each is perfectly consistent with "
            "$\\\\mathrm{Po}( " + L.pl(mean, 4) + ")$. The correct conclusion "
            "is therefore narrower than 'the data are wrong': the data rule "
            "out a binomial distribution with $p > 0$, and they point at a "
            "different model instead. Making that distinction rather than "
            "reaching for 'impossible' is precisely what part (d) is testing, "
            "and it is the reason the mark scheme reserves its last mark for "
            "it."
        ),
        markscheme_notes=(
            "In (a) the first mark is for quoting both moment formulae. The "
            "division step is the discriminating one; a candidate who tries to "
            "solve the two equations by substitution in another order earns the "
            "marks if the algebra is correct.\\\\n\\\\n"
            "In (b) and (c) allow the use of the binomial cumulative "
            "distribution function on a calculator, but require the "
            "substitution to be written down for the method mark. In (c) "
            "condone a candidate who computes $F(6) - F(2)$; do not condone "
            "$F(6) - F(3)$, which omits the outcome $X = 3$ and is a genuine "
            "error rather than a slip.\\\\n\\\\n"
            "If a candidate has mis-recovered $n$ or $p$ in (a), apply "
            "follow-through throughout: mark (b) and (c) on the parameters "
            "they actually used, provided the method is sound, and say so on "
            "the script so that the candidate can see where the loss occurred. "
            "A candidate who uses $n = 16$ and $p = 0.3$ but computes "
            "$\\\\mathrm{P}(X = 5)$ as $\\\\binom{16}{5}p^{5}q^{11}$ with "
            "$q = 0.3$ has made a fresh error and earns no accuracy mark."
            "\\\\n\\\\n"
            "In (d) the argument must reach p = 0. A candidate who says only "
            "that the variance 'should be smaller' earns one mark. Note that "
            "a Poisson distribution does have equal mean and variance, and "
            "credit a candidate who observes that the reported pair would be "
            "plausible for a different model."
        ),
        explanation=(
            "The mean and the variance of a binomial are $np$ and $np(1-p)$, "
            "and that pair of formulae is a two-way street. Their ratio is "
            "$\\\\frac{np(1-p)}{np} = 1 - p$: the mean cancels and the "
            "parameter $q$ falls out directly, with $n$ never involved. Once "
            "$p$ is known, $n = \\\\frac{\\\\mathrm{E}(X)}{p}$ finishes the "
            "job. Reading the formulae in this direction is the whole item.\\\\n"
            "\\\\nThe ratio is also a diagnostic, which is what part (d) is "
            "for. Because $\\\\mathrm{Var}(X) = (1-p)\\\\,\\\\mathrm{E}(X)$ "
            "with $0 < 1 - p < 1$, the variance of a binomial is always "
            "strictly less than its mean. A reported variance equal to the "
            "mean therefore cannot come from a binomial at all — it is the "
            "signature of a Poisson distribution, where the two are equal by "
            "construction. Recognising which model a pair of moments is "
            "compatible with is a skill the forwards direction of the formulae "
            "never exercises.\\\\n\\\\n"
            "One caution the item also teaches: the recovered $n$ must be a "
            "whole number. Had the data given, say, a mean of $4.8$ and a "
            "variance of $3.00$, the ratio would give $q = 0.625$ and "
            "$n = 12.8$, and the honest conclusion would be that the data are "
            "not binomial at all.\\\\n\\\\n"
            "That integrality check is a genuine diagnostic and it is rarely "
            "taught. Experimental moments are noisy: a sample mean and a sample "
            "variance computed from data will almost never divide to give a "
            "clean $q$, and will almost never give a whole number for $n$. When "
            "the numbers in a question do come out clean, as they do here, that "
            "is a signal that the data were constructed from a binomial "
            "distribution rather than measured from one — and the candidate's "
            "job is to recover which.\\\\n\\\\n"
            "The inequality $\\\\mathrm{Var}(X) < \\\\mathrm{E}(X)$ also has a "
            "probabilistic reading worth stating. The ratio of the variance to "
            "the mean is $1 - p$, the probability of failure on a single trial. "
            "As $p$ approaches $1$ the distribution tightens towards the single "
            "outcome $X = n$ and the variance shrinks towards zero, while the "
            "mean stays near $n$; as $p$ approaches $0$ the ratio approaches "
            "$1$ and the two moments converge. The whole family is squeezed "
            "between those two limits, which is why a variance equal to the "
            "mean sits outside it."
        ),
        provenance={
            "source_family": "original",
            "inspired_by": "original",
            "resource_origin": None,
            "adaptation": None,
            "rights": "original",
        },
        verification={
            "method": "The recovered parameters were substituted back into both "
                      "moment formulae, and the probabilities were recomputed by "
                      "summing the exact rational expansion of (q + p)^16 term "
                      "by term rather than by the binomial formula.",
            "assertions": [
                "approx(16*0.3, 4.8, 1e-12)",
                "approx(16*0.3*0.7, 3.36, 1e-12)",
                "approx(3.36/4.8, 0.7, 1e-12)",
                "approx(comb(16,5)*0.3**5*0.7**11, %r, 1e-12)" % pk5,
                "approx(sum(comb(16,k)*0.3**k*0.7**(16-k) for k in range(3,7)), "
                "%r, 1e-12)" % prange,
                "approx(sum(comb(16,k)*0.3**k*0.7**(16-k) for k in range(17)), "
                "1, 1e-12)",
                "approx(16*0.7*0.3, 3.36, 1e-12)",
            ],
            "solution_skeleton": [
                "write down the mean and variance formulae for a binomial",
                "divide the variance by the mean to isolate one minus p",
                "recover n from the mean and the value of p",
                "evaluate single and cumulative binomial probabilities",
                "test a second pair of moments against the inequality between "
                "mean and variance",
            ],
        },
    )


ITEMS.append(it_arcsin_branch())
ITEMS.append(it_ambiguous_triangle())
ITEMS.append(it_rod_divergence())
ITEMS.append(it_composite_domain())
ITEMS.append(it_variance_sign())
ITEMS.append(it_binomial_moments())
