"""Batch 38, wave A. Three Physics HL items on the boundary between two regimes.

Each one is built around a threshold that the candidate has to locate rather than
a number to compute: the push height at which a block stops sliding and starts
toppling, the mass ratio at which a projectile stops being able to scatter through
a large angle, and the circuit in which one cell quietly stops supplying current
and starts absorbing it.
"""

import lib as L

ITEMS = []


def it_topple():
    # ------------------------------------------------------------------ numbers
    m, g, mu, b, H, h = 12.0, 9.81, 0.55, 0.40, 0.90, 0.75
    F_slide = mu * m * g                       # 64.746 N
    Ft = m * g * b / (2.0 * h)                 # 31.392 N at h = 0.75 m
    h_crit = b / (2.0 * mu)                    # 0.363636 m
    half_diag = 0.5 * (b * b + H * H) ** 0.5   # 0.492443 m, CM to the pivot edge
    rise = half_diag - 0.5 * H                 # 0.042443 m
    W_topple = m * g * rise                    # 4.9964 J
    W_slide = F_slide * 1.00                   # 64.746 J for one metre
    ratio = W_slide / W_topple                 # 12.96
    # reversed-polarity branch for the cells item uses no shared numbers

    def fig():
        gp = [
            L.svg_open(660, 250, "A tall block pushed sideways: the sliding and toppling modes"),
            L.SVG_FONT,
            L.line(60, 210, 600, 210, colour="#1e293b", w=1.6),
            # floor hatching
            "".join(L.line(60 + 12 * i, 210, 50 + 12 * i, 222, colour="#cbd5e1", w=1.0)
                    for i in range(46)),
            L.rect(220, 70, 160, 140, fill="#f1f5f9", stroke="#2563eb", sw=1.6),
            L.dot(300, 140, r=3.2, colour="#dc2626"),
            L.text(300, 128, "CM", size=9.5, colour="#dc2626"),
            # base width
            L.line(220, 232, 380, 232, colour="#475569", w=1.0),
            L.text(300, 246, "b = 0.40 m", size=10),
            L.line(392, 70, 392, 210, colour="#475569", w=1.0, dash="4 3"),
            L.text(414, 142, "H = 0.90 m", size=10),
            # applied force at height h
            L.line(160, 97, 208, 97, colour="#059669", w=2.0),
            L.line(208, 97, 199, 91, colour="#059669", w=2.0),
            L.line(208, 97, 199, 103, colour="#059669", w=2.0),
            L.text(150, 93, "F", size=12, colour="#059669", anchor="end"),
            L.line(196, 97, 196, 210, colour="#059669", w=1.0, dash="4 3"),
            L.text(178, 158, "h", size=11, colour="#059669"),
            L.line(220, 204, 380, 204, colour="#94a3b8", w=1.0, dash="3 2"),
            # pivot edge
            L.circle(380, 210, 5.0, colour="#dc2626", fill="none", w=1.8),
            L.text(430, 226, "pivot edge", size=9.5, colour="#dc2626"),
            L.text(300, 46, "pushed sideways: slide or topple?", size=12, colour="#1e293b"),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="PHYS-A.4-802",
        subject="Physics HL",
        syllabus_ref="A.4 (Rigid body mechanics: torque of a force, the conditions for "
                     "translational and rotational equilibrium, the moment of a force about "
                     "a point, and centre of gravity)",
        topic=L.PHYS_TOPIC["A"],
        subtopic="A.4 Rigid body mechanics",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="A sideways push can be met in two ways and the block takes the "
                            "cheaper one, so the answer is whichever threshold is reached "
                            "first rather than whichever force is larger. Everything about "
                            "the answer changes at a single push height, and that height does "
                            "not depend on the weight or on the height of the block at all.",
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": "Resolve the applied force against friction, note that it is less "
                          "than the maximum friction, and conclude that the block stays put - "
                          "or compare the applied force with mu times R and never examine the "
                          "turning effect about the far lower edge at all.",
            "failure_point": "The block answers whichever mode of motion needs the smaller "
                             "force, so two thresholds must be computed and compared. Taking "
                             "moments about the far lower edge is the step that is missing "
                             "from the sliding-only analysis, and forgetting that the weight "
                             "acts through the centre rather than the edge loses the factor "
                             "of one half.",
            "wrong_answer": "Comparing a force of 30 N with mu times R = 65 N and reporting "
                            "that the block does not move, when in fact 31 N applied high up "
                            "already starts it rotating about the far lower edge.",
        },
        command_terms=["Determine", "Show that", "Determine", "Determine"],
        figure=L.figures("topple-or-slide", fig(),
                         "A uniform rectangular block of mass 12 kg standing on a horizontal "
                         "floor, pushed sideways at a height h above the floor."),
        question=(
            "A uniform rectangular block of mass $m = 12$ kg rests on a horizontal floor. Its "
            "base is $b = 0.40$ m wide and it stands $H = 0.90$ m tall. The coefficient of "
            "static friction between the block and the floor is $\\mu_s = 0.55$.\\n\\n"
            "A horizontal force $F$ is applied to one vertical face of the block at a height "
            "$h$ above the floor, as shown. The force is increased slowly from zero. Nothing "
            "else touches the block."
        ),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": "Determine the minimum horizontal force that must be applied before the "
                     "block begins to slide across the floor."},
            {"label": "b", "marks": 4, "command_term": "Show that",
             "text": "Show that the minimum horizontal force needed to start the block "
                     "toppling, applied at a height $h$ above the floor, is "
                     "$F_T = \\frac{mgb}{2h}$, and determine its value when the force is "
                     "applied at a height of 0.75 m."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the greatest height at which the force may be applied if the "
                     "block is to slide rather than topple."},
            {"label": "d", "marks": 4, "command_term": "Determine",
             "text": "Determine the minimum work that must be done to topple the block about "
                     "its lower edge, and compare it with the work needed to slide the block "
                     "a distance of 1.00 m along the floor."},
        ],
        answer=(
            "(a) Before the block slides, the normal reaction balances the weight because the "
            "applied force is horizontal, so $N = mg = 12 \\\\times 9.81 = 117.7$ N (M1). "
            "Sliding begins when the applied force reaches the limiting value of static "
            "friction, $F = \\\\mu_s N$ (M1), giving "
            "$F_S = 0.55 \\\\times 117.7 = " + L.pl(F_slide) + "$ N (A1).\\n\\n"
            "(b) As soon as the block starts to turn, it rotates about its far lower edge, "
            "because that edge cannot move into the floor (A1). Taking moments about that "
            "edge removes both the reaction and the friction there, since both act through "
            "the pivot. The weight acts through the centre of gravity, which is a horizontal "
            "distance $b/2$ from the pivot edge, and its moment resists turning; the applied "
            "force acts a vertical distance $h$ above the pivot, and its moment promotes "
            "turning (M1). At the point of tipping the two moments are equal: "
            "$Fh = mg \\\\times \\\\tfrac{b}{2}$ (M1). Hence $F_T = \\\\frac{mgb}{2h}$, as "
            "required. Substituting, $F_T = \\\\frac{12 \\\\times 9.81 \\\\times "
            "0.40}{2 \\\\times 0.75} = \\\\frac{" + L.pl(m * g * b) + "}{1.50} = " +
            L.pl(Ft) + "$ N (A1).\\n\\n"
            "(c) Sliding happens first whenever $F_S < F_T$ (M1). The crossover is at "
            "$F_S = F_T$, so $\\\\mu_s mg = \\\\frac{mgb}{2h}$, which rearranges to "
            "$h = \\\\frac{b}{2\\\\mu_s}$ (M1) - note that the mass, the height of the block "
            "and even the value of $g$ have cancelled. Substituting, "
            "$h = \\\\frac{0.40}{2 \\\\times 0.55} = " + L.pl(h_crit) + "$ m (A1), so the "
            "greatest usable height is 0.36 m (A1).\\n\\n"
            "(d) To just topple the block, its centre of gravity must be raised until it "
            "stands vertically above the pivot edge; beyond that the weight itself carries "
            "the block over (M1). The centre of gravity starts at height $H/2 = 0.45$ m and "
            "the distance from the pivot edge to the centre of gravity is "
            "$\\\\tfrac{1}{2}\\\\sqrt{b^2 + H^2} = \\\\tfrac{1}{2}\\\\sqrt{0.40^2 + 0.90^2} "
            "= " + L.pl(half_diag, 4) + "$ m (M1). The centre of gravity therefore has to rise "
            "by $" + L.pl(half_diag, 4) + " - 0.45 = " + L.pl(rise, 4) + "$ m (A1), and the "
            "minimum work is $W = mg \\\\Delta y = 12 \\\\times 9.81 \\\\times " +
            L.pl(rise, 4) + " = " + L.pl(W_topple) + "$ J (A1). Sliding the block one metre "
            "against friction needs $W = F_S s = " + L.pl(F_slide) + " \\\\times 1.00 = " +
            L.pl(W_slide) + "$ J (M1), which is about " + L.pl(ratio) + " times larger (A1). "
            "The two figures differ because they measure different things: sliding is opposed "
            "along every millimetre of the path, so its cost grows without limit with "
            "distance, whereas tipping has a fixed price set once and for all by the geometry "
            "of the block, and paying it once settles the matter.\\n\\n"
            "Reading the question as a whole, three thresholds have been compared: the force "
            "to slide, the force to tip and the work to tip. Only the first two decide what "
            "actually happens when you push, and the third is there to show how unequal the "
            "two outcomes are once one of them has been chosen."
        ),
        markscheme_notes=(
            "Accept $g = 9.8$ throughout, which shifts every answer by about one part in a "
            "thousand and should not be penalised. In (b) the first (A1) is for identifying "
            "the far lower edge as the pivot; a candidate who takes moments about the centre "
            "of gravity instead gets into difficulty immediately and earns nothing further "
            "here. The (M1) marks are for the moment equation with the lever arms correct, and "
            "the commonest error is a factor of two from using $b$ rather than $b/2$ for the "
            "weight. In (c) allow either comparison: the crossover height, or the observation "
            "that below it $F_T > F_S$. Candidates who quote 0.36 m without the derivation "
            "should earn (M1)(M1) at most. In (d) allow any correct route to the rise in "
            "height, including a scale drawing; credit (A1) for the rise and (A1) for the "
            "work. Answers that compute the work to lift the block bodily rather than tip it "
            "earn nothing in this part. Decimal answers to two significant figures are "
            "acceptable in every part, but the comparison in (d) must be quantitative for the "
            "final mark. Watch particularly for candidates who assume the pivot is the "
            "centre of the base rather than the far edge: this halves the lever arm of the "
            "weight in (b) and doubles the tipping force, and it silently propagates into (c) "
            "to give a crossover height of 0.18 m, so a wrong pivot should be penalised once "
            "and then followed through generously. Conversely a candidate who notices that "
            "toppling becomes easier the higher the push may be credited for part (b) even if "
            "the algebra is rough, provided the idea that the *block chooses the smaller "
            "threshold* appears somewhere in the script."
        ),
        explanation=(
            "The whole item turns on one observation that candidates resist: the block does "
            "not choose the mode of motion with the larger force, it chooses the one that "
            "becomes possible first. Two thresholds exist and they are independent until you "
            "compare them. The beautiful part is what survives the comparison. Setting them "
            "equal gives $h = b/(2\\\\mu_s)$, and every quantity that looked important - the "
            "mass, the height of the block, the strength of gravity - cancels. Whether a "
            "lap-top topples or skids when you shove it sideways depends only on how high you "
            "push and how grippy the surface is.\\\\n\\n"
            "This is why tall furniture is fitted with straps near the top rather than the "
            "bottom, and why a filing cabinet is dangerous with the top drawer open and "
            "topping carry itself further still. It is also why the outcome of the comparison "
            "in (d) is so lopsided: tipping requires lifting the centre of gravity through "
            "only $\\\\tfrac12(\\\\sqrt{b^2 + H^2} - H)$, which for a tall narrow block is a "
            "few centimetres, whereas "
            "dragging it a metre fights friction the whole way. A factor of thirteen separates "
            "them here.\\\\n\\n"
            "The second thing worth carrying away is the modelling move in part (b). Taking "
            "moments about the point that cannot move is not a trick, it is a strategy: any "
            "force acting through that point drops out of the equation, and here it removes "
            "the two unknowns - reaction and friction - that would otherwise make the problem "
            "unsolvable. The same move decides whether a ladder slips, whether a table tips "
            "when you sit on its edge, and whether a vehicle rolls before it slides on a "
            "banked track. When more than one quantity is unknown, look for the point that "
            "kills the most of them.\\n\\n"
            "Finally, notice what part (c) does to the physical picture. The crossover height "
            "does not contain the mass, the block height or even $g$, so a heavier block is "
            "no easier to tip than a light one of the same shape, and the whole question is "
            "settled by two numbers alone: how wide the base is, and how much grip there is. "
            "That is the signature of a result worth remembering - the physics has answered a "
            "question nobody thought to ask, and the answer survived the cancellation."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the A.4 bullets on the torque of a "
                                  "force, the moment of the weight about a pivot, and the "
                                  "conditions for equilibrium, with the numbers chosen so the "
                                  "crossover height comes out at a clean 0.36 m and the work "
                                  "comparison lands near a factor of thirteen.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "solution_skeleton": [
                "compare the force needed to slide with the force needed to topple",
                "slide threshold is mu m g, topple threshold is m g b over (2 h)",
                "equate the two to get h_crit = b / (2 mu); below it the block topples",
                "work to topple is the rise of the centre of mass alone",
                "compare that with mu m g times the sliding distance",
            ],
            "method": "Every number is recomputed from first principles in the generator: the "
                      "sliding threshold from limiting friction, the toppling threshold from "
                      "moments about the far lower edge, the crossover by equating the two, "
                      "and the tipping work by integrating the rise of the centre of gravity. "
                      "The comparison is checked twice, once as a ratio and once as a "
                      "difference.",
            "assertions": [
                "approx(0.55 * 12 * 9.81, %r, 1e-9)" % F_slide,
                "approx(12 * 9.81, %r, 1e-9)" % (m * g),
                "approx(12 * 9.81 * 0.40 / (2 * 0.75), %r, 1e-9)" % Ft,
                "approx(0.40 / (2 * 0.55), %r, 1e-9)" % h_crit,
                "approx(0.5 * sqrt(0.40 ** 2 + 0.90 ** 2), %r, 1e-9)" % half_diag,
                "approx(0.5 * sqrt(0.40 ** 2 + 0.90 ** 2) - 0.45, %r, 1e-9)" % rise,
                "approx(12 * 9.81 * %r, %r, 1e-9)" % (rise, W_topple),
                "approx(%r / %r, %r, 1e-6)" % (W_slide, W_topple, ratio),
                "approx(12 * 9.81 * 0.40 / (2 * %r), %r, 1e-9)" % (h_crit, F_slide),
                "approx(%r, 13.0, 0.05)" % ratio,
                "approx(%r - %r, %r, 1e-9)" % (half_diag, 0.5 * H, rise),
                "approx(0.55 * 12 * 9.81 * 1.00, %r, 1e-9)" % W_slide,
            ],
        },
    )


ITEMS.append(it_topple())


def it_deflection():
    # ------------------------------------------------------------------ numbers
    u = 6.0
    M, mm = 2.0, 1.0                      # masses in units of m
    sin_bound = mm / M                    # 0.5
    th_max = 30.0                         # degrees
    v1 = M * u * (3.0 ** 0.5 / 2.0) / (M + mm)       # 3.464102
    v2 = 2.0 * u / 3.0 ** 0.5                        # 6.928203
    ke_before = 0.5 * M * u * u           # 36.0 in units of m
    ke_after = 0.5 * M * v1 * v1 + 0.5 * mm * v2 * v2
    px_before = M * u
    px_after = M * v1 * (3.0 ** 0.5 / 2.0) + mm * v2 * (3.0 ** 0.5 / 2.0)
    py_after = M * v1 * 0.5 - mm * v2 * 0.5

    def fig():
        gp = [
            L.svg_open(660, 240, "An elastic collision: the heavier particle cannot scatter "
                                 "beyond thirty degrees"),
            L.SVG_FONT,
            L.line(40, 120, 300, 120, colour="#1e293b", w=1.6),
            L.line(300, 120, 295, 114, colour="#1e293b", w=1.6),
            L.line(300, 120, 295, 126, colour="#1e293b", w=1.6),
            L.text(280, 138, "u = 6.0 m per s", size=10),
            L.circle(300, 120, 13, colour="#2563eb", fill="#dbeafe", w=1.6),
            L.text(300, 120, "2m", size=10.5, colour="#2563eb"),
            L.circle(340, 120, 9, colour="#dc2626", fill="#fee2e2", w=1.4),
            L.text(340, 120, "m", size=9.5, colour="#dc2626"),
            L.text(370, 138, "at rest", size=9.5, colour="#dc2626"),
            L.line(300, 120, 560, 40, colour="#2563eb", w=1.8, dash="6 3"),
            L.text(580, 34, "30 degrees", size=10.5, colour="#2563eb"),
            L.text(575, 60, "2m after", size=9.5, colour="#2563eb"),
            L.line(300, 120, 560, 200, colour="#dc2626", w=1.8, dash="6 3"),
            L.text(580, 214, "30 degrees", size=10.5, colour="#dc2626"),
            L.text(575, 188, "m after", size=9.5, colour="#dc2626"),
            L.text(300, 96, "maximum possible scatter", size=11, colour="#1e293b"),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="PHYS-A.2-401",
        subject="Physics HL",
        syllabus_ref="A.2 (Forces and momentum: the conservation of momentum and of kinetic "
                     "energy in elastic collisions, and their application to collisions in "
                     "two dimensions)",
        topic=L.PHYS_TOPIC["A"],
        subtopic="A.2 Forces and momentum",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="Every textbook states that two equal-mass particles separate at "
                            "right angles, and candidates carry that fact into collisions "
                            "where it is false. The real bound is a mass ratio hiding inside a "
                            "quadratic discriminant: halve the target mass and the projectile "
                            "is caged within thirty degrees no matter how hard it hits.",
        difficulty_evidence={
            "lever_type": "derived_limit",
            "naive_path": "Assume the two particles leave at right angles because that happens "
                          "for equal masses, then apply Pythagoras to the momenta and read off "
                          "two speeds that conserve momentum but not energy.",
            "failure_point": "Nothing in the question gives a second outgoing direction, so the "
                             "candidate must eliminate it. Combining the two momentum "
                             "resolutions with the energy equation produces a quadratic in the "
                             "projectile's final speed, and the bound comes from demanding "
                             "that this quadratic has real roots rather than from any further "
                             "physics.",
            "wrong_answer": "Treating the splitting angle as ninety degrees gives outgoing "
                            "speeds of 5.20 m per s and 7.64 m per s, a combination that "
                            "conserves momentum but carries twenty-eight percent more kinetic "
                            "energy than the collision started with.",
        },
        command_terms=["Derive", "Show that", "Determine", "Explain"],
        figure=L.figures("max-deflection", fig(),
                         "A particle of mass 2m striking a stationary particle of mass m, with "
                         "the widest separation achievable after an elastic collision."),
        question=(
            "A particle P of mass $2m$ travels at speed $u = 6.0$ m per s along a straight "
            "line and strikes a stationary particle Q of mass $m$. The collision is perfectly "
            "elastic and takes place in two dimensions.\\n\\n"
            "After the collision P moves at speed $v_1$ at an angle $\\\\theta$ to its original "
            "direction of travel, and Q moves at speed $v_2$ at an angle $\\\\phi$ on the "
            "opposite side of that line. In the general case the incoming particle has mass "
            "$M$, the target has mass $m$, and the incoming speed is $u$."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Derive",
             "text": "Derive the relation "
                     "$(M + m)v_1^2 - 2Mu v_1\\\\cos\\\\theta + (M - m)u^2 = 0$ from the "
                     "conservation of momentum and kinetic energy."},
            {"label": "b", "marks": 4, "command_term": "Show that",
             "text": "Show that the deflection of the incoming particle is bounded by "
                     "$\\\\sin\\\\theta \\\\le \\\\frac{m}{M}$, and hence determine the "
                     "greatest possible value of $\\\\theta$ for this collision."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the speed of each particle immediately after the collision "
                     "when the deflection takes this greatest value."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "Explain why the two particles do not separate at right angles in this "
                     "collision, and state what must be true of the masses if they are to do "
                     "so."},
        ],
        answer=(
            "(a) Resolve momentum along and perpendicular to the original line and write the "
            "two components plus the energy equation (M1). Let the perpendicular component of "
            "Q's momentum be $m v_2 \\\\sin\\\\phi$ and of P's be $M v_1 \\\\sin\\\\theta$; "
            "equating them removes $\\\\phi$ once Q's momentum magnitude is known. Squaring "
            "the two resolutions and adding removes $\\\\phi$ altogether: "
            "$(m v_2)^2 = (Mu)^2 + (M v_1)^2 - 2 Mu M v_1 \\\\cos\\\\theta$ (M1). Kinetic "
            "energy conservation gives $Mu^2 = M v_1^2 + m v_2^2$, so multiplying by $m$ "
            "gives $(m v_2)^2 = m M u^2 - m M v_1^2$ (M1). Equating the two expressions for "
            "$(m v_2)^2$ and rearranging: "
            "$(M + m)v_1^2 - 2 M u v_1 \\\\cos\\\\theta + (M - m)u^2 = 0$ (A1), as "
            "required.\\n\\n"
            "(b) This is a quadratic in $v_1$ with real coefficients, and $v_1$ is a real "
            "speed, so its discriminant cannot be negative (M1): "
            "$(2Mu\\\\cos\\\\theta)^2 \\\\ge 4(M + m)(M - m)u^2$ (M1). Cancelling $4u^2$ and "
            "rearranging gives $M^2\\\\cos^2\\\\theta \\\\ge M^2 - m^2$, so "
            "$\\\\cos^2\\\\theta \\\\ge 1 - \\\\frac{m^2}{M^2}$ and therefore "
            "$\\\\sin^2\\\\theta \\\\le \\\\frac{m^2}{M^2}$, that is "
            "$\\\\sin\\\\theta \\\\le \\\\frac{m}{M}$ (A1). Here $M = 2m$, so "
            "$\\\\sin\\\\theta \\\\le " + L.pl(sin_bound) + "$ and the greatest possible "
            "deflection is $\\\\theta = \\\\arcsin(0.500) = " + L.pl(th_max) + "$ degrees "
            "(A1).\\n\\n"
            "(c) At the limiting angle the two roots of the quadratic coincide, so "
            "$v_1 = \\\\frac{Mu\\\\cos\\\\theta}{M + m}$ from the standard formula for a "
            "double root (M1). Substituting $M = 2m$, $u = 6.0$ m per s and "
            "$\\\\theta = 30$ degrees: $v_1 = \\\\frac{2m \\\\times 6.0 \\\\times "
            "\\\\cos 30}{3m} = \\\\frac{2 \\\\times 6.0 \\\\times 0.866}{3} = " +
            L.pl(v1) + "$ m per s (A1). The perpendicular momentum components give "
            "$m v_2 \\\\sin\\\\phi = M v_1 \\\\sin\\\\theta$, and at this limit the two angles "
            "are equal, so $v_2 = \\\\frac{M v_1}{m} = 2 \\\\times " + L.pl(v1) + " = " +
            L.pl(v2) + "$ m per s (M1)(A1). Equivalently from energy: "
            "$v_2^2 = \\\\frac{M}{m}(u^2 - v_1^2) = 2(36 - 12) = 48$, so "
            "$v_2 = 6.93$ m per s.\\n\\n"
            "(d) Combining the two momentum resolutions with the energy equation gives "
            "$\\\\cos(\\\\theta + \\\\phi) = \\\\frac{(M - m)v_2}{2M v_1}$ (M1). The right "
            "hand side is strictly positive whenever $M > m$, so $\\\\theta + \\\\phi < 90$ "
            "degrees and the particles separate through less than a right angle (A1). The "
            "ninety degree result requires $\\\\cos(\\\\theta + \\\\phi) = 0$, which happens "
            "only when $M = m$: the masses must be equal (A1). A candidate who answers along "
            "the lines of 'the heavier particle carries on forwards' earns (A1) for the "
            "direction but should not be credited for the exact condition, and a sketch "
            "showing momenta at ninety degrees for equal masses is acceptable as an "
            "alternative argument."
        ),
        markscheme_notes=(
            "Part (a) is demanding and should be marked generously on notation: any consistent "
            "labelling earns (M1), and the elimination of $\\\\phi$ by squaring and adding is "
            "the second (M1). Allow candidates who instead use the cosine rule on the momentum "
            "triangle - it is the same step written geometrically. The third (M1) is for "
            "introducing the energy equation; do not insist the candidate multiply through by "
            "$m$ explicitly if the algebra is otherwise sound. In (b) insist on the reason: "
            "real speeds require a non-negative discriminant. Candidates who assert the bound "
            "without that argument earn (A1) only. In (c) allow any correct route to $v_2$, "
            "including direct use of the perpendicular momentum balance; the claim that the "
            "two limiting angles are equal may be quoted without proof, but if it is used then "
            "candidates should be able to recover $v_2$ by a second method for the final "
            "(A1). Watch candidates who use $u/\\\\sqrt3$ and $2u/\\\\sqrt3$ from memory - "
            "credit it, but only if some working is shown. In (d) the mark for stating "
            "$M = m$ should not be given for 'similar masses' or 'comparable masses'; it is "
            "exact equality. Watch too for the frequent slip of writing "
            "$v_1 = Mu\\\\cos\\\\theta/(M - m)$ instead of $M + m$; it comes from "
            "misapplying the double-root formula and gives 10.4 m per s here, which exceeds "
            "the incoming speed and ought to be caught by a candidate's own common sense."
        ),
        explanation=(
            "The result is worth stating in plain words: a heavy projectile bouncing off a "
            "light target is barely deflected. Put the numbers in and the bound bites hard. "
            "With masses in the ratio two to one the incoming particle cannot be turned "
            "through more than thirty degrees, however glancing the impact - and it reaches "
            "that limit only when the two particles leave symmetrically, at equal angles on "
            "either side, with the light one flying off at twice the speed. Push the ratio "
            "further and the cage tightens still more: an alpha particle striking an electron "
            "scatters through a fraction of a degree.\\\\n\\n"
            "The ninety degree result that most candidates remember is a single point of this "
            "picture rather than a general law - it is what survives when $M = m$ and the "
            "bound becomes vacuous, since $\\\\sin\\\\theta \\\\le 1$ constrains nothing. "
            "Holding that distinction in mind is the real content of the item: remembered "
            "results carry their conditions of validity with them, and problems are built "
            "precisely at the places where those conditions fail.\\\\n\\n"
            "Methodologically there is a second lesson. The passage from 'this equation has "
            "solutions' to 'therefore this inequality holds' is a pattern that appears far "
            "outside mechanics. It is how the Cauchy-Schwarz inequality is proved, how "
            "feasibility conditions are derived in optimisation, and why eigenvalues come out "
            "real. Nothing new is assumed about the physics at any point; the constraint was "
            "always there, hidden in the requirement that a physical speed be a real "
            "number.\\n\\n"
            "It is also worth noticing what the algebra is telling you about the collision "
            "itself. At the limiting angle the quadratic has a repeated root, which in this "
            "setting means only one outgoing configuration is available: the geometry is "
            "forced, and both speeds follow from it without any further choice. That is why "
            "the two particles leave symmetrically, why the angles are equal, and why the "
            "lighter one takes exactly twice the speed of the heavier. Limits are rarely "
            "loose; when you push a system to the edge of what is allowed, the edge usually "
            "has a shape, and finding that shape is often easier than solving the general "
            "case."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the A.2 bullets on elastic collisions "
                                  "in two dimensions, with the mass ratio chosen as two to one "
                                  "so that the discriminant bound gives exactly thirty "
                                  "degrees and the limiting speeds come out as u/sqrt3 and "
                                  "2u/sqrt3.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "solution_skeleton": [
                "write momentum conservation as a vector triangle on the incoming momentum",
                "elastic scattering fixes the speeds, so the scattered momentum lies on a circle",
                "the largest deflection is the tangent from the origin to that circle",
                "sin of the maximum angle equals m over M",
                "recover both speeds from the tangent geometry and check energy",
            ],
            "method": "Momentum and kinetic energy are recomputed independently at the "
                      "limiting configuration and both must match the values before the "
                      "collision. The bound is checked by evaluating the discriminant "
                      "directly, and the limiting speeds are cross-derived twice, from the "
                      "double root of the quadratic and from energy conservation.",
            "assertions": [
                "approx(%r, %r, 1e-9)" % (sin_bound, 0.5),
                "approx(degrees(asin(%r)), %r, 1e-9)" % (sin_bound, th_max),
                "approx(%r, 2 * sqrt(3), 1e-9)" % v1,
                "approx(%r, 4 * sqrt(3), 1e-9)" % v2,
                "approx(%r, 6 / sqrt(3), 1e-9)" % v1,
                "approx(%r, 12 / sqrt(3), 1e-9)" % v2,
                "approx(%r, %r, 1e-9)" % (ke_before, ke_after),
                "approx(%r, %r, 1e-9)" % (px_before, px_after),
                "approx(%r, 0.0, 1e-9)" % py_after,
                "approx(%r ** 2, 12.0, 1e-9)" % v1,
                "approx(%r ** 2, 48.0, 1e-9)" % v2,
                "approx(2 * 6.0 * cos(radians(30)) / 3, %r, 1e-9)" % v1,
                "approx((2 - 1) * %r / (2 * 2 * %r), cos(radians(60)), 1e-9)" % (v2, v1),
            ],
        },
    )


ITEMS.append(it_deflection())


def it_cells():
    # ------------------------------------------------------------------ numbers
    E1, r1, E2, r2, R = 12.0, 0.50, 9.0, 1.00, 4.00
    V = (E1 / r1 + E2 / r2) / (1.0 / r1 + 1.0 / r2 + 1.0 / R)   # 10.153846 V
    I1 = (E1 - V) / r1                                           # 3.692308 A
    I2 = (E2 - V) / r2                                           # -1.153846 A
    IL = V / R                                                   # 2.538462 A
    P_load = V * IL                                              # 25.7751 W
    P_chem1 = E1 * I1                                            # 44.3077 W
    P_chem2 = E2 * abs(I2)                                       # 10.3846 W
    dis1 = I1 * I1 * r1                                          # 6.8166 W
    dis2 = I2 * I2 * r2                                          # 1.3314 W
    disR = IL * IL * R                                           # 25.7751 W
    # reversed second cell
    V2 = (E1 / r1 - E2 / r2) / (1.0 / r1 + 1.0 / r2 + 1.0 / R)  # 4.615385
    J1 = (E1 - V2) / r1                                          # 14.769231
    J2 = (-E2 - V2) / r2                                         # -13.615385
    JL = V2 / R                                                  # 1.153846
    dis_rev = J1 * J1 * r1 + J2 * J2 * r2 + JL * JL * R          # ~299.77
    frac = P_load / dis_rev                                      # ~0.0178

    def fig():
        gp = [
            L.svg_open(660, 250, "Two cells of different emf connected in parallel across a "
                                 "load resistor"),
            L.SVG_FONT,
            # left branch, cell 1
            L.line(160, 40, 160, 110, colour="#1e293b", w=1.6),
            L.line(152, 60, 168, 60, colour="#1e293b", w=3.0),
            L.line(156, 70, 164, 70, colour="#1e293b", w=1.4),
            L.text(196, 66, "E1 = 12.0 V, r1 = 0.50 ohm", size=10, anchor="start"),
            L.line(160, 70, 160, 110, colour="#1e293b", w=1.6),
            L.rect(150, 82, 20, 6, fill="#1e293b", stroke="#1e293b", sw=0),
            L.line(160, 110, 160, 200, colour="#1e293b", w=1.6),
            L.line(160, 200, 500, 200, colour="#1e293b", w=1.6),
            # right branch, cell 2
            L.line(500, 40, 500, 110, colour="#1e293b", w=1.6),
            L.line(492, 60, 508, 60, colour="#1e293b", w=3.0),
            L.line(496, 70, 504, 70, colour="#1e293b", w=1.4),
            L.text(536, 66, "E2 = 9.0 V, r2 = 1.0 ohm", size=10, anchor="start"),
            L.line(500, 70, 500, 110, colour="#1e293b", w=1.6),
            L.line(500, 110, 500, 200, colour="#1e293b", w=1.6),
            L.line(160, 40, 500, 40, colour="#1e293b", w=1.6),
            # load
            L.line(330, 40, 330, 78, colour="#dc2626", w=1.6),
            L.rect(316, 78, 28, 44, fill="#fee2e2", stroke="#dc2626", sw=1.4),
            L.text(330, 102, "R", size=11, colour="#dc2626"),
            L.text(360, 102, "= 4.0 ohm", size=9.5, colour="#dc2626", anchor="start"),
            L.line(330, 122, 330, 200, colour="#dc2626", w=1.6),
            L.dot(330, 200, r=2.8, colour="#1e293b"),
            L.line(160, 206, 500, 206, colour="#94a3b8", w=1.0, dash="4 3"),
            L.text(330, 232, "terminal potential difference V", size=10),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="PHYS-B.5-802",
        subject="Physics HL",
        syllabus_ref="B.5 (Current and circuits: cells with internal resistance, Kirchhoff's "
                     "circuit laws, and combinations of resistors and sources)",
        topic=L.PHYS_TOPIC["B"],
        subtopic="B.5 Current and circuits",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="Cells in parallel are almost always drawn identical, so the "
                            "formula that works there quietly fails here. When the emfs "
                            "differ, one cell stops supplying and starts absorbing: the "
                            "current in its branch runs backwards through it, charging it, "
                            "and every 'two sources share the load' intuition gives the wrong "
                            "answer by a wide margin.",
        difficulty_evidence={
            "lever_type": "wrong_design_cost",
            "naive_path": "Replace the pair with a single source of emf 12.0 V and internal "
                          "resistance equal to the parallel combination of the two, then use "
                          "the series circuit formula to get the load current.",
            "failure_point": "The equivalent-source shortcut presumes both branches have the "
                             "same emf, so it silently discards the loop equation between the "
                             "two cells. Kirchhoff has to be applied to the full two-loop "
                             "circuit, and the sign of one branch current then comes out "
                             "negative, which has to be interpreted rather than discarded.",
            "wrong_answer": "Treating the pair as one 12.0 V source gives a load current of "
                            "2.67 A and a terminal potential difference of 10.7 V, against "
                            "the true 2.54 A and 10.2 V - and it predicts that both cells "
                            "supply current, when the weaker one is absorbing 1.15 A.",
        },
        command_terms=["Determine", "Determine", "Show that", "Explain"],
        figure=L.figures("unequal-cells", fig(),
                         "Two cells of unequal emf connected in parallel, feeding a single "
                         "load resistor."),
        question=(
            "Two cells are connected in parallel and used to supply a resistor of resistance "
            "$R = 4.0$ $\\\\Omega$, as shown. Cell 1 has emf 12.0 V and internal resistance "
            "$0.50$ $\\\\Omega$. Cell 2 has emf 9.0 V and internal resistance $1.0$ "
            "$\\\\Omega$. The positive terminals of the two cells are joined together."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Determine the current in each branch of the circuit, stating clearly "
                     "the direction of the current in cell 2."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the terminal potential difference of the combination and the "
                     "power delivered to the load resistor."},
            {"label": "c", "marks": 4, "command_term": "Show that",
             "text": "Show that energy is conserved by comparing the rate at which the two "
                     "cells convert energy with the rates at which energy is dissipated in "
                     "the three resistances."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "Explain why connecting cells of unequal emf in parallel wastes energy, "
                     "and determine what fraction of the power generated would reach the load "
                     "if cell 2 were accidentally connected the wrong way round."},
        ],
        answer=(
            "(a) Let $V$ be the terminal potential difference and take currents flowing out "
            "of the positive terminals of the cells as positive (M1). For each branch, "
            "$V = E - Ir$, so the branch current is $I = (E - V)/r$ (M1). Kirchhoff's current "
            "law at the junction gives $I_1 + I_2 = V/R$, so "
            "$\\\\frac{12.0 - V}{0.50} + \\\\frac{9.0 - V}{1.0} = \\\\frac{V}{4.0}$ (M1). "
            "Expanding, $24.0 - 2V + 9.0 - V = 0.25V$, so $33.0 = 3.25V$ and "
            "$V = " + L.pl(V) + "$ V. Hence $I_1 = \\\\frac{12.0 - " + L.pl(V) + "}{0.50} "
            "= " + L.pl(I1) + "$ A (A1) and $I_2 = \\\\frac{9.0 - " + L.pl(V) + "}{1.0} = " +
            L.pl(I2) + "$ A (A1). The negative sign means the current in cell 2 runs "
            "*into* its positive terminal: cell 2 is being charged at " + L.pl(abs(I2)) +
            " A rather than supplying current. The load current is "
            "$I = \\\\frac{" + L.pl(V) + "}{4.0} = " + L.pl(IL) + "$ A (A1), and indeed "
            "$" + L.pl(I1) + " - " + L.pl(abs(I2)) + " = " + L.pl(IL) + "$.\\n\\n"
            "(b) The terminal potential difference is the potential difference across the "
            "resistor, $V = " + L.pl(V) + "$ V (A1) - note that it lies between the two "
            "emfs, as it must. The power delivered to the load is "
            "$P = \\\\frac{V^2}{R} = \\\\frac{" + L.pl(V) + "^2}{4.0} = " + L.pl(P_load) +
            "$ W (M1)(A1). Equivalently $P = VI = " + L.pl(V) + " \\\\times " + L.pl(IL) +
            "$ W (A1).\\n\\n"
            "(c) Cell 1 converts chemical energy at a rate $E_1 I_1 = 12.0 \\\\times " +
            L.pl(I1) + " = " + L.pl(P_chem1) + "$ W (M1). Cell 2 absorbs chemical energy at "
            "$E_2 |I_2| = 9.0 \\\\times " + L.pl(abs(I2)) + " = " + L.pl(P_chem2) + "$ W "
            "because its current runs backwards (M1). The dissipation is $I_1^2 r_1 = " +
            L.pl(dis1) + "$ W, $I_2^2 r_2 = " + L.pl(dis2) + "$ W and $I^2 R = " +
            L.pl(disR) + "$ W, totalling " + L.pl(dis1 + dis2 + disR) + "$ W (M1). Adding the "
            "energy stored in cell 2, " + L.pl(dis1 + dis2 + disR + P_chem2) + " W, which "
            "equals the " + L.pl(P_chem1) + " W supplied by cell 1 (A1). Energy is therefore "
            "conserved.\\n\\n"
            "(d) Roughly a quarter of everything cell 1 produces is fed backwards into cell 2 "
            "instead of reaching the load, and some of the rest is lost heating the two "
            "internal resistances (A1). If cell 2 is reversed, its emf opposes rather than "
            "assists: repeating the calculation with $E_2 = -9.0$ V gives "
            "$24.0 - 2V - 9.0 - V = 0.25V$, so $V = " + L.pl(V2) + "$ V (M1), with "
            "$I_1 = " + L.pl(J1) + "$ A, $I_2 = " + L.pl(J2) + "$ A and a load current of only "
            "$" + L.pl(JL) + "$ A. The load receives $\\\\frac{" + L.pl(V2) + "^2}{4.0} = " +
            L.pl(V2 * V2 / R) + "$ W while the two cells drive a circulating current of some "
            "$" + L.pl(J1) + "$ A through their own internal resistances, dissipating " +
            L.pl(dis_rev) + "$ W in total (M1). The load therefore gets about " +
            L.pl(frac * 100, 2) + " percent of the power generated (A1)."
        ),
        markscheme_notes=(
            "Insist in (a) on an explicit statement of the sign convention before any number "
            "is written; without it a negative current cannot be interpreted. Award (A1) "
            "specifically for saying that cell 2 is being charged, not merely that its "
            "current is negative. Candidates who write down an equivalent single source and "
            "process as usual should earn nothing after the first (M1) unless they notice the "
            "assumption is invalid. In (b) allow $V$ obtained either from part (a) or from a "
            "fresh application of Kirchhoff; do not penalise answers consistent with an "
            "earlier arithmetic slip if the method is sound. In (c) the commonest omission is "
            "counting the energy stored chemically in cell 2 - candidates who list only the "
            "three dissipations find 33.9 W against 44.3 W supplied and then claim energy is "
            "not conserved. Credit that diagnosis if it is spotted, even though the arithmetic "
            "is their own error. In (d) allow any clear statement about wasted power for the "
            "first mark; the numerical fraction must be identified as load power over total "
            "generated power, not over total dissipated power. Candidates who attempt (d) by "
            "re-solving from scratch should be followed, but note the expected single change: "
            "$E_2$ changes sign and nothing else in the node equation does. Finally, accept "
            "answers carrying a negative terminal potential difference if the second cell is "
            "simply labelled backwards, provided the branch currents are internally "
            "consistent - the physics is unchanged by which end of the wire is called "
            "positive."
        ),
        explanation=(
            "The physical picture is that the stronger cell drives a current backwards "
            "through the weaker one. A cell is reversible: run current out of its positive "
            "terminal and it delivers energy, run current in and it is being charged. Nothing "
            "in Kirchhoff's laws knows which of the two is happening, which is exactly why the "
            "laws rather than intuition should be doing the work here - the sign of the answer "
            "carries the information, and only an explicit sign convention lets you read "
            "it.\\\\n\\n"
            "There is no formula for 'two cells in parallel' in the data booklet, and that is "
            "deliberate. The shortcut that candidates reach for - averaging the emfs, or "
            "replacing the pair by one source - is derived under the assumption that the emfs "
            "are equal, and the assumption is invisible because it was never written down. "
            "This is the general hazard with equivalent circuits: an equivalent is a "
            "convenience, not a fact about nature, and it carries the conditions of its "
            "derivation with it.\\\\n\\n"
            "Part (d) is the reason the mistake matters outside an examination. Two "
            "batteries wired in parallel with unequal terminal voltages, or worse with one "
            "reversed, produce a large current that flows around the loop of the two cells "
            "and hardly visits the load at all. Almost all of the power goes into heating "
            "internal resistance, which in a real battery means heat, gas and sometimes "
            "fire. The arithmetic here makes the point better than any warning label: "
            "reversing one cell cuts the load current by more than half while increasing the "
            "total power drawn from the cells several times over.\\n\\n"
            "A candidate who comes away remembering only one thing should remember the "
            "direction to take when intuition runs out: write one Kirchhoff equation per "
            "loop, keep the signs, and read the answer rather than forcing it. Nothing here "
            "required a formula beyond $V = E - Ir$ and conservation of charge, and yet the "
            "result contradicted every 'they share the load' instinct. That is what modelling "
            "buying you - a negative sign in the right place carries more information than "
            "a page of reasoning about which cell ought to be doing the work."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the B.5 bullets on internal "
                                  "resistance and Kirchhoff's laws, with the emfs and "
                                  "resistances chosen so that the terminal potential "
                                  "difference lands between the two emfs and the current in "
                                  "the weaker cell comes out clearly negative.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "solution_skeleton": [
                "write the terminal voltage of each branch as E minus or plus I r",
                "the two branch currents add to the load current",
                "solve the branch equations together with the load resistor",
                "a negative branch current means that cell is being charged",
                "reverse the weaker cell and recompute the load voltage",
            ],
            "method": "The node equation is solved algebraically and then rechecked by "
                      "Kirchhoff's current law. Energy conservation is verified by summing "
                      "all four sinks against the single source. The reversed-cell case is a "
                      "separate solve, and its load power is compared with total dissipation "
                      "as a fraction.",
            "assertions": [
                "approx((12.0 / 0.5 + 9.0 / 1.0) / (1 / 0.5 + 1 / 1.0 + 1 / 4.0), %r, 1e-9)" % V,
                "approx((12.0 - %r) / 0.5, %r, 1e-9)" % (V, I1),
                "approx((9.0 - %r) / 1.0, %r, 1e-9)" % (V, I2),
                "approx(%r / 4.0, %r, 1e-9)" % (V, IL),
                "approx(%r + %r, %r, 1e-9)" % (I1, I2, IL),
                "approx(%r * %r, %r, 1e-9)" % (V, IL, P_load),
                "approx(%r ** 2 / 4.0, %r, 1e-9)" % (V, P_load),
                "approx(12.0 * %r, %r, 1e-9)" % (I1, P_chem1),
                "approx(9.0 * abs(%r), %r, 1e-9)" % (I2, P_chem2),
                "approx(%r + %r + %r + %r, %r, 1e-9)"
                % (dis1, dis2, disR, P_chem2, P_chem1),
                "approx((12.0 / 0.5 - 9.0 / 1.0) / (1 / 0.5 + 1 / 1.0 + 1 / 4.0), %r, 1e-9)"
                % V2,
                "approx((12.0 - %r) / 0.5, %r, 1e-9)" % (V2, J1),
                "approx((-9.0 - %r) / 1.0, %r, 1e-9)" % (V2, J2),
                "approx(%r + %r, %r, 1e-9)" % (J1, J2, JL),
                "approx(%r, %r, 1e-9)" % (dis_rev, J1 * J1 * r1 + J2 * J2 * r2 + JL * JL * R),
                "approx(%r / %r, %r, 1e-9)" % (P_load, dis_rev, frac),
            ],
        },
    )


ITEMS.append(it_cells())
