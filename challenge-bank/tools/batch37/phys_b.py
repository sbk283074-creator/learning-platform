"""Batch 37, physics 2: A.1 pursuit, A.3 constant power, B.3 spring-loaded piston."""

import math

import lib as L

ITEMS = []


# ----------------------------------------------------------------- A.1 pursuit
def it_pursuit():
    d = 150.0
    uA = 30.0
    uB = 10.0
    aB = 2.0
    disc = (uB - uA) ** 2 - 2 * aB * d
    tmin = (uA - uB) / aB
    dmin = d + (uB - uA) * tmin + 0.5 * aB * tmin ** 2
    vB_min = uB + aB * tmin
    t_again = 2 * (uA - uB) / aB
    xA_10 = uA * tmin
    xB_10 = uB * tmin + 0.5 * aB * tmin ** 2

    def fig():
        g = [L.svg_open(660, 170, "Two cars on a straight road, the leader accelerating")]
        g.append(L.SVG_FONT)
        g.append(L.line(40, 100, 620, 100, colour="#1e293b", w=1.4))
        g.append(L.rect(90, 78, 46, 20, fill="#dbeafe", stroke="#2563eb", sw=1.1))
        g.append(L.text(113, 70, "A", size=11, colour="#2563eb"))
        g.append(L.text(113, 120, "30 m per s, constant", size=9.5, colour="#2563eb"))
        g.append(L.rect(340, 78, 46, 20, fill="#fee2e2", stroke="#dc2626", sw=1.1))
        g.append(L.text(363, 70, "B", size=11, colour="#dc2626"))
        g.append(L.text(400, 120, "10 m per s, accelerating at 2.0 m per s squared",
                        size=9.5, colour="#dc2626"))
        g.append(L.line(136, 128, 340, 128, colour="#475569", w=1.0, dash="5 3"))
        g.append(L.text(238, 144, "150 m", size=10))
        g.append(L.line(620, 92, 600, 86, colour="#1e293b", w=1.2))
        g.append(L.line(620, 92, 600, 98, colour="#1e293b", w=1.2))
        g.append(L.close())
        return "".join(g)

    return L.build(
        id="PHYS-A.1-802",
        subject="Physics HL",
        syllabus_ref="A.1 (Kinematics: displacement, velocity and acceleration, the equations "
                     "of motion for constant acceleration, and relative velocity)",
        topic=L.PHYS_TOPIC["A"],
        subtopic="A.1 Kinematics",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=14,
        difficulty=5,
        challenge_mechanism="The equation for interception is a quadratic with no real roots, "
                            "and a negative discriminant is a dead end for most students: the "
                            "question they can actually answer is how close the cars get, and "
                            "that is found by setting the relative velocity to zero rather than "
                            "the separation to zero.",
        difficulty_evidence={
            "lever_type": "non_obvious_tool",
            "naive_path": "Write down the interception condition, obtain a quadratic, find that "
                          "its discriminant is negative, and conclude that no more can be said.",
            "failure_point": "The separation $\\\\Delta(t)$ is a quadratic with a positive "
                             "leading coefficient, so it has a minimum whether or not it has a "
                             "zero. The minimum is where its derivative vanishes, and the "
                             "derivative of the separation is the relative velocity - so the "
                             "condition to impose is $v_A = v_B$, not $\\\\Delta = 0$.",
            "wrong_answer": "Reporting that the cars never meet and stopping, or minimising the "
                            "separation by differentiating the individual position expressions "
                            "rather than their difference and obtaining a time of 0 s.",
        },
        command_terms=["Show that", "Determine", "Explain"],
        tags=["kinematics", "relative velocity", "quadratic", "minimum separation"],
        figure={"type": "svg", "content": fig(),
                "caption": "Car A and car B at the instant the observation starts, travelling "
                           "in the same direction along a straight road."},
        question="Two cars travel in the same direction along a straight road. At the instant "
                 "the observation begins, car A passes a marker post and car B is 150 m ahead "
                 "of it. Car A travels at a constant speed of 30 m per s. Car B has an initial "
                 "speed of 10 m per s and accelerates uniformly at 2.0 m per s squared. Both "
                 "cars continue in this way for the whole of the motion considered. Take the "
                 "marker post as the origin and take the direction of travel as positive.",
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "Show that the condition for car A to draw level with car B leads to a "
                     "quadratic equation with a negative discriminant, and state what this "
                     "means."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the time at which the two cars are closest together and the "
                     "value of that minimum separation."},
            {"label": "c", "marks": 3, "command_term": "Show that",
             "text": "Show that at the instant found in part (b) the two cars have the same "
                     "velocity, and calculate that velocity."},
            {"label": "d", "marks": 4, "command_term": "Determine",
             "text": "Determine the time at which car B is once again 150 m ahead of car A, "
                     "and describe how the separation changes after that instant."},
        ],
        answer=(
            "(a) With the marker post as origin and $t$ in seconds, car A moves with constant "
            "velocity so $x_A = u_A t = 30t$, and car B has constant acceleration so "
            "$x_B = 150 + u_B t + \\\\tfrac{1}{2}a_B t^2 = 150 + 10t + t^2$, both in metres "
            "(M1). Drawing level requires the two positions to be equal, so $30t = 150 + 10t + "
            "t^2$, that is $t^2 - 20t + 150 = 0$ (M1). For a quadratic $at^2 + bt + c = 0$ the "
            "discriminant is $b^2 - 4ac$, and here that is $(-20)^2 - 4(1)(150) = 400 - 600 = "
            "-200$, which is negative, so the equation has no real root (A1): car A never "
            "draws level with car B at any time. The situation is not that the answer is "
            "awkward; it is that the event itself never happens.\\n\\n"
            "(b) The separation is the difference of the two positions, "
            "$\\\\Delta(t) = x_B - x_A = 150 - 20t + t^2$ (M1). This is a quadratic with a "
            "positive coefficient of $t^2$, so its graph opens upward and it has a minimum "
            "whether or not it ever reaches zero - which is precisely the situation established "
            "in part (a). Differentiating, $d\\\\Delta/dt = -20 + 2t$, and setting this to zero "
            "gives $t = 10$ s (M1)(A1). Substituting back, "
            "$\\\\Delta(10) = 150 - 200 + 100 = 50$ m (A1). The closest approach is 50 m, and "
            "it occurs 10 s after the start. As a cross-check, completing the square gives "
            "$\\\\Delta = (t - 10)^2 + 50$, which displays the same minimum directly and "
            "confirms that the separation can never fall below 50 m.\\n\\n"
            "(c) Car A travels at a constant 30 m per s throughout. Car B has "
            "$v_B = u_B + a_B t = 10 + 2.0 \\\\times 10 = 30$ m per s at $t = 10$ s (M1), which "
            "is equal to $v_A$ (A1). This is not a coincidence: the rate of change of the "
            "separation is $v_B - v_A$, so the separation is stationary exactly when the two "
            "velocities match, and because $\\\\Delta$ is a quadratic opening upward that "
            "stationary point is the minimum (A1).\\n\\n"
            "(d) Setting $\\\\Delta(t) = 150$ gives $150 - 20t + t^2 = 150$, so $t^2 - 20t = 0$ "
            "and $t = 0$ or $t = 20$ s (M1)(A1). Discarding the start, car B is 150 m ahead "
            "again at $t = 20$ s (A1). After that instant the term in $t^2$ dominates: car B "
            "is now travelling faster than 30 m per s and continues to accelerate, so the "
            "separation increases without limit and car A falls steadily further behind (A1)."
        ),
        markscheme_notes=(
            "In (a) award (M1) for each correct position expression; a candidate who omits the "
            "150 m head start loses one of them. The conclusion must be stated as \\u201cnever "
            "draws level\\u201d or equivalent for (A1) - a negative discriminant left "
            "uninterpreted earns (M1) but not (A1). In (b) the key step is forming the "
            "separation as a difference rather than working with the two positions separately; "
            "a candidate who minimises $x_B$ alone obtains $t = -5$ s, which is before the "
            "observation started, and earns nothing here. Accept completing the square, "
            "$\\\\Delta = (t - 10)^2 + 50$, as an alternative to differentiation, and credit it "
            "fully: it exhibits both the minimum separation and its time at once. In (c) the "
            "explanatory mark is for connecting the stationary separation to equal velocities, "
            "not merely for the arithmetic. In (d) accept 20 s by symmetry of the quadratic "
            "about $t = 10$ s as well as by solving; the description afterwards must say the "
            "separation grows without bound. Candidates who quote a second meeting time from "
            "the negative discriminant should be steered back to (a), where it was already "
            "established that no meeting occurs. Common errors worth anticipating: using "
            "$x_B = 10t + t^2$ without the 150 m head start, which produces a discriminant of "
            "$+400$ and a spurious meeting at $t = 20$ s; differentiating $x_B$ instead of "
            "$\\\\Delta$ and reporting the minimum of the leader's position, which is not what "
            "was asked; and halving the coefficient of $t^2$ twice, giving "
            "$\\\\Delta = 150 - 20t + 0.5t^2$ and a minimum at $t = 20$ s. Each of those "
            "retains the structure of the solution while corrupting one ingredient, so the "
            "marker should check the separation expression itself before awarding anything in "
            "parts (b) to (d)."
        ),
        explanation=(
            "A negative discriminant is usually read as \\u201cthere is no answer\\u201d, and "
            "here that reading is half right and half wrong. It is right that car A never "
            "catches car B. It is wrong that nothing can be said: the separation is a perfectly "
            "well-behaved function of time, and the question the situation actually poses is "
            "how close the two cars get.\\n\\n"
            "The reason car A loses is visible in the structure of the separation, "
            "$\\\\Delta = 150 - 20t + t^2$. The linear term is negative because A starts 20 m "
            "per s faster, so at first the gap closes. The quadratic term is positive because "
            "B is the one accelerating, so eventually the gap reopens. Every pursuit in which "
            "the leader accelerates has this shape, and the closing phase ends at the instant "
            "the leader's speed has grown to match the pursuer's - which is exactly the "
            "condition $d\\\\Delta/dt = 0$. Setting the relative velocity to zero is therefore "
            "the same calculation as differentiating the separation, and it is usually the "
            "quicker way to do it: $10 + 2t = 30$ gives $t = 10$ s directly.\\n\\n"
            "The general lesson generalises well beyond cars. Whenever one quantity is "
            "approaching another and then receding, the turning point is where their rates "
            "match, not where their values match. The same reasoning gives the closest approach "
            "of two aircraft on converging tracks, the moment a charging capacitor's current "
            "first falls below a threshold, and the point of minimum separation between two "
            "moving parts in a machine. And the symmetry in part (d) is worth noticing: because "
            "$\\\\Delta$ is a quadratic, it is symmetric about its minimum, so whatever the "
            "separation was at $t = 0$ it returns to at $t = 20$ s. That is a free check on the "
            "arithmetic in part (b), and it is the kind of check a student should learn to run "
            "without being asked.\\n\\n"
            "Finally, note what the negative discriminant really rules out. It says the "
            "separation never reaches zero; it says nothing at all about the separation having "
            "no interesting features. The student who stops at the discriminant has answered a "
            "question about one event, the meeting, and missed the question the situation is "
            "actually asking, which is about the closest approach. Learning to ask what else "
            "the function does once its zeros have been ruled out is a habit that transfers "
            "far beyond kinematics."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the A.1 bullets on the constant-"
                                  "acceleration equations and relative velocity, with the "
                                  "numbers chosen so the interception quadratic has a negative "
                                  "discriminant while the minimum separation is a round 50 m.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Position expressions integrated from the given velocities; the "
                      "discriminant evaluated directly; the minimum found twice, by "
                      "differentiating the separation and by setting the two velocities equal; "
                      "and the return time checked against the symmetry of the quadratic about "
                      "its vertex.",
            "assertions": [
                "approx((%r) ** 2 - 2 * 2.0 * 150.0, %r, 1e-9)" % (uB - uA, disc),
                "approx((%r - %r) / %r, %r, 1e-12)" % (uA, uB, aB, tmin),
                "approx(150.0 - 20.0 * %r + %r ** 2, %r, 1e-9)" % (tmin, tmin, dmin),
                "approx(150.0 + (%r - %r) * %r + 0.5 * %r * %r ** 2, %r, 1e-9)"
                % (uB, uA, tmin, aB, tmin, dmin),
                "approx(%r + %r * %r, %r, 1e-12)" % (uB, aB, tmin, vB_min),
                "approx(%r, %r, 1e-12)" % (vB_min, uA),
                "approx(150.0 - 20.0 * 20.0 + 20.0 ** 2, 150.0, 1e-9)",
                "approx(2 * %r, %r, 1e-12)" % (tmin, t_again),
                "approx(%r * %r, %r, 1e-9)" % (uA, tmin, xA_10),
                "approx(%r * %r + 0.5 * %r * %r ** 2, %r, 1e-9)"
                % (uB, tmin, aB, tmin, xB_10),
                "approx(150.0 + %r - %r, %r, 1e-9)" % (xB_10, xA_10, dmin),
                "approx(150.0 - 20.0 * 30.0 + 900.0, 450.0, 1e-9)",
            ],
            "solution_skeleton": [
                "x_A = 30t and x_B = 150 + 10t + t^2",
                "equate and evaluate the discriminant: negative, so no interception",
                "Delta(t) = 150 - 20t + t^2; minimise by differentiation or completing the square",
                "confirm v_A = v_B at that instant",
                "solve Delta = 150 for the return time",
            ],
        },
    )


ITEMS.append(it_pursuit())


# ------------------------------------------------------------ A.3 constant power
def it_power():
    m = 1200.0
    P = 45000.0
    vf = 25.0
    tf = m * vf * vf / (2 * P)
    kk = math.sqrt(2 * P / m)
    s_true = (2.0 / 3.0) * vf * tf
    s_naive = 0.5 * vf * tf
    gap = s_true - s_naive
    ke = 0.5 * m * vf * vf
    F25 = P / vf
    a25 = F25 / m
    F5 = P / 5.0
    a5 = F5 / m
    t5 = m * 25.0 / (2 * P)
    vbar = s_true / tf

    def fig():
        g = [L.svg_open(660, 200, "Speed against time for constant power and for constant acceleration")]
        g.append(L.SVG_FONT)
        g.append(L.axes(70, 168, 600, 40))
        g.append(L.text(600, 186, "time / s", size=10))
        g.append(L.text(46, 40, "speed", size=10))
        pts = [(i * tf / 40.0, kk * math.sqrt(i * tf / 40.0)) for i in range(41)]
        g.append(L.series(pts, 70, 168, 530 / tf, 128 / 30.0, colour="#2563eb"))
        g.append(L.series([(0, 0), (tf, vf)], 70, 168, 530 / tf, 128 / 30.0,
                          colour="#dc2626", dash="6 3"))
        g.append(L.text(330, 60, "constant power: v proportional to sqrt(t)", size=10,
                        colour="#2563eb"))
        g.append(L.text(400, 110, "constant acceleration (the wrong model)", size=10,
                        colour="#dc2626"))
        g.append(L.line(70, 168 - 128 * vf / 30.0, 600, 168 - 128 * vf / 30.0,
                        colour="#94a3b8", w=1.0, dash="4 3"))
        g.append(L.text(90, 168 - 128 * vf / 30.0 - 6, "25 m per s", size=9.5))
        g.append(L.close())
        return "".join(g)

    return L.build(
        id="PHYS-A.3-802",
        subject="Physics HL",
        syllabus_ref="A.3 (Work, energy and power: power as the rate of doing work, power as "
                     "the product of a force and the velocity of the body on which it acts, "
                     "and kinetic energy)",
        topic=L.PHYS_TOPIC["A"],
        subtopic="A.3 Work, energy and power",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=13,
        difficulty=4,
        challenge_mechanism="Constant power is not constant force, so the acceleration falls "
                            "throughout and the speed grows as the square root of time. Every "
                            "constant-acceleration formula a student has is therefore the wrong "
                            "model, and using it costs 25 percent of the distance.",
        difficulty_evidence={
            "lever_type": "wrong_design_cost",
            "naive_path": "Treat the motion as uniformly accelerated from rest, so the average "
                          "speed over the interval is half the final speed and the distance is "
                          "half the final speed multiplied by the time.",
            "failure_point": "With $P$ constant the driving force is $P/v$, so it falls as the "
                             "speed rises and the acceleration is not uniform. Integrating "
                             "$P = d(\\\\tfrac{1}{2}mv^2)/dt$ gives $v = \\\\sqrt{2Pt/m}$, and "
                             "the distance is the integral of that, $\\\\tfrac{2}{3}v_f t$ "
                             "rather than $\\\\tfrac{1}{2}v_f t$.",
            "wrong_answer": "A distance of 104 m from the constant-acceleration model, "
                            "understating the true 139 m by 35 m, or 25 percent.",
        },
        command_terms=["Show that", "Determine", "Explain"],
        tags=["power", "kinetic energy", "non-uniform acceleration", "integration"],
        figure={"type": "svg", "content": fig(),
                "caption": "Speed against time for the car under constant power (solid), "
                           "compared with the straight line the constant-acceleration model "
                           "would predict (dashed)."},
        question="A car of mass 1200 kg starts from rest on a level road. Its engine delivers "
                 "a constant output power of 45 kW to the road wheels, and all resistive "
                 "forces are neglected. The car is driven in this way until it reaches a speed "
                 "of 25 m per s.",
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show that",
             "text": "Show that the speed of the car after time $t$ is given by "
                     "$v = \\\\sqrt{2Pt/m}$, and hence determine the time taken to reach "
                     "25 m per s."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the distance the car travels in reaching 25 m per s. Compare "
                     "your answer with the distance that the constant-acceleration model would "
                     "predict, and state the difference."},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": "Determine the driving force exerted by the engine at speeds of 5.0 m per "
                     "s and 25 m per s, and hence explain why the acceleration cannot be "
                     "uniform."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "Determine the mean speed of the car over this interval and show that it "
                     "is two thirds of the final speed, not one half of it."},
        ],
        answer=(
            "(a) Power is the rate at which energy is transferred. With no resistive forces and "
            "no change in height, everything the engine delivers becomes kinetic energy, so "
            "$Pt = \\\\tfrac{1}{2}mv^2$ for motion starting from rest (M1). Rearranging, "
            "$v^2 = 2Pt/m$ and $v = \\\\sqrt{2Pt/m}$ (A1). This already shows the shape of the "
            "motion: the speed grows as the square root of time, not in proportion to it, so "
            "the acceleration is not constant. Reaching 25 m per s therefore takes "
            "$t = mv^2/(2P) = 1200 \\\\times 25^2/(2 \\\\times 45000) = 750000/90000 = 8.33$ s "
            "(A1). As a check, the kinetic energy at 25 m per s is "
            "$\\\\tfrac{1}{2} \\\\times 1200 \\\\times 625 = 3.75 \\\\times 10^5$ J, and "
            "$45$ kW supplies that in $3.75 \\\\times 10^5/45000 = 8.33$ s, which agrees.\\n\\n"
            "(b) The distance is the integral of the speed, "
            "$s = \\\\int_0^{t} \\\\sqrt{2P/m}\\\\,t^{1/2}\\\\,dt = \\\\sqrt{2P/m} "
            "\\\\times \\\\tfrac{2}{3}t^{3/2}$ (M1). With $\\\\sqrt{2P/m} = \\\\sqrt{75} = "
            "8.66$ in SI units and $t = 8.33$ s, $s = 8.66 \\\\times \\\\tfrac{2}{3} \\\\times "
            "8.33^{3/2} = 139$ m (A1). Equivalently, since $v \\\\propto t^{1/2}$, the mean "
            "speed over the interval is $\\\\tfrac{2}{3}v_f$ and $s = \\\\tfrac{2}{3} \\\\times "
            "25 \\\\times 8.33 = 139$ m. The constant-acceleration model would take the mean "
            "speed to be $\\\\tfrac{1}{2}v_f$ and give $s = \\\\tfrac{1}{2} \\\\times 25 "
            "\\\\times 8.33 = 104$ m (M1), which is 35 m short - an underestimate of 25 percent "
            "(A1).\\n\\n"
            "(c) Power is also the product of the driving force and the velocity, $P = Fv$, so "
            "the force is $F = P/v$ (M1). At 5.0 m per s, $F = 45000/5.0 = 9000$ N, giving "
            "$a = F/m = 9000/1200 = 7.5$ m per s squared; at 25 m per s, $F = 45000/25 = "
            "1800$ N, giving $a = 1800/1200 = 1.5$ m per s squared (A1). The acceleration "
            "therefore falls by a factor of five over the interval, so it is emphatically not "
            "uniform and the constant-acceleration equations - including "
            "$s = \\\\tfrac{1}{2}(u+v)t$ - do not apply (A1). Notice that the speed at which "
            "the force is quoted matters enormously: quoting a single \\u201cengine force\\u201d "
            "for this car is meaningless without saying what speed it is moving at.\\n\\n"
            "(d) The mean speed is $s/t = 139/8.33 = 16.7$ m per s (M1). As a fraction of the "
            "final speed this is $16.7/25 = 0.667 = 2/3$ (A1). The reason is the shape of the "
            "speed-time graph: with constant power the speed rises steeply at first and then "
            "flattens, so the car spends the early part of the interval already moving fast, "
            "and the area under the curve is two thirds of the enclosing rectangle rather than "
            "one half of it (A1)."
        ),
        markscheme_notes=(
            "In (a) award (M1) for $P = dE_k/dt$ or for the equivalent statement that the work "
            "done equals the gain in kinetic energy, $Pt = \\\\tfrac{1}{2}mv^2$. A candidate "
            "who starts from $F = P/v$ and $F = ma$ and then integrates earns full credit but "
            "usually takes longer. In (b) the integration is (M1) and the value 139 m is (A1); "
            "accept 138 to 139 m. The comparison mark is for computing the constant-"
            "acceleration value explicitly and stating the difference, not merely for asserting "
            "that the two differ. Do not award (A1) for the difference if the candidate has "
            "compared against $\\\\tfrac{1}{2}v_f t$ without evaluating it. In (c) allow the "
            "forces to 2 s.f.; the explanatory mark requires the link from the changing force "
            "to the changing acceleration. In (d) accept a derivation from "
            "$\\\\bar{v} = \\\\tfrac{1}{t}\\\\int_0^t \\\\sqrt{2Pt/m}\\\\,dt$ as well as from "
            "$s/t$; the factor 2/3 must be shown, not asserted. Watch for candidates who "
            "compute the mean speed as the mean of the initial and final speeds, which is the "
            "constant-acceleration result and earns nothing here. A candidate who obtains "
            "139 m in (b) but then reports a mean speed of 12.5 m per s in (d) has contradicted "
            "themselves and should lose the (A1) in (d), since $s/t$ and the stated mean speed "
            "must agree. Allow 16.6 to 16.7 m per s. Finally, credit any candidate who notes "
            "that the distance can be found without finding the time at all, by writing "
            "$s = \\\\tfrac{2}{3}v_f \\\\times mv_f^2/(2P) = mv_f^3/(3P)$, which evaluates to "
            "the same 139 m and is a neat check on the two separate steps."
        ),
        explanation=(
            "The single sentence that untangles this item is that constant power is not "
            "constant force. Because $P = Fv$, a source delivering fixed power must push five "
            "times harder at 5 m per s than it does at 25 m per s, and since the mass does not "
            "change the acceleration must fall by the same factor. Any model that assumes a "
            "fixed acceleration is assuming a fixed force, which is assuming a power that grows "
            "linearly with speed - a different car entirely.\\n\\n"
            "Once $v = \\\\sqrt{2Pt/m}$ is established, everything else follows from the shape "
            "of that curve. The speed rises quickly at first and then bends over, so the "
            "average speed over the run is well above the midpoint value of 12.5 m per s: it is "
            "16.7 m per s, two thirds of the top speed. The factor is not arbitrary. For any "
            "motion with $v \\\\propto t^{n}$, the mean speed over $[0, t]$ is $v_f/(n+1)$; "
            "here $n = 1/2$, giving $2/3$. Constant acceleration is the case $n = 1$ and gives "
            "$1/2$. That single formula explains both numbers and tells you which to use.\\n\\n"
            "The 25 percent error is the point of the item, and it is the sort of error that "
            "matters in practice. Estimating overtaking distances, runway performance or the "
            "gap needed to merge onto a motorway from a constant-acceleration model will "
            "understate the distance by a quarter when the engine is power-limited, which is "
            "exactly the regime a real car occupies at speed. The same trap appears in "
            "electrical work: a source delivering constant power into a capacitor charges it "
            "with $V \\\\propto \\\\sqrt{t}$, not linearly, and the energy accounting has to "
            "follow the same square-root law. Recognising which quantity is held constant - "
            "force, power or something else - is the habit worth carrying away, because it "
            "determines the shape of the whole solution before any arithmetic starts.\\n\\n"
            "There is one more thing the numbers make visible. The car reaches 5.0 m per s in "
            "0.333 s but needs another 8 s to reach 25 m per s, even though the second interval "
            "is only five times the speed. Kinetic energy grows as the square of speed, so the "
            "last 5 m per s of the run costs nearly as much energy as everything that went "
            "before it, and at constant power that means it costs nearly as much time. This is "
            "why the quoted acceleration figures for real cars fall away so sharply as the "
            "speed rises, and why the \\u201czero to sixty\\u201d time is dominated by the top "
            "end of the range rather than the bottom."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the A.3 bullets on power as a rate of "
                                  "energy transfer and $P = Fv$, with the mass and power chosen "
                                  "so that the time to 25 m per s is the exact fraction 25/3 s.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Time from energy conservation Pt = (1/2)mv^2; distance by integrating "
                      "v = sqrt(2Pt/m) and cross-checked against (2/3) v_f t; forces from "
                      "P/v; and the mean speed checked against the general result "
                      "v_f/(n+1) for v proportional to t^n with n = 1/2.",
            "assertions": [
                "approx(1200.0 * 25.0 ** 2 / (2 * 45000.0), %r, 1e-9)" % tf,
                "approx(sqrt(2 * 45000.0 / 1200.0) * sqrt(%r), 25.0, 1e-9)" % tf,
                "approx(sqrt(75) * 2 / 3 * %r ** 1.5, %r, 1e-6)" % (tf, s_true),
                "approx(2 / 3 * 25.0 * %r, %r, 1e-9)" % (tf, s_true),
                "approx(0.5 * 25.0 * %r, %r, 1e-9)" % (tf, s_naive),
                "approx(%r - %r, %r, 1e-6)" % (s_true, s_naive, gap),
                "approx(%r / %r, %r, 1e-9)" % (s_naive, s_true, 0.75),
                "approx(45000.0 * %r, 0.5 * 1200.0 * 25.0 ** 2, 1e-6)" % tf,
                "approx(45000.0 / 25.0, %r, 1e-9)" % F25,
                "approx(45000.0 / 5.0, %r, 1e-9)" % F5,
                "approx(%r / 1200.0, %r, 1e-12)" % (F25, a25),
                "approx(%r / 1200.0, %r, 1e-12)" % (F5, a5),
                "approx(%r / %r, %r, 1e-9)" % (s_true, tf, vbar),
                "approx(%r / 25.0, 2 / 3, 1e-9)" % vbar,
            ],
            "solution_skeleton": [
                "Pt = (1/2) m v^2, so v = sqrt(2Pt/m) and t = m v^2 / (2P)",
                "integrate the speed to get s = (2/3) v_f t",
                "compare with (1/2) v_f t from the constant-acceleration model",
                "F = P/v at each speed shows the acceleration is falling",
                "mean speed = s/t = (2/3) v_f",
            ],
        },
    )


ITEMS.append(it_power())


# ------------------------------------------------------------ B.3 spring piston
def it_piston():
    Ac = 0.020
    L0 = 0.25
    kk = 1200.0
    P0 = 1.00e5
    n = 0.200
    R = 8.31

    def pres(LL):
        return P0 + (kk / Ac) * (LL - L0)

    L1, L2 = 0.25, 0.45
    V1, V2 = Ac * L1, Ac * L2
    P1, P2 = pres(L1), pres(L2)
    T1 = P1 * V1 / (n * R)
    T2 = P2 * V2 / (n * R)
    W = Ac * P0 * (L2 - L1) + 0.5 * kk * (L2 - L1) ** 2
    W_atm = P0 * (V2 - V1)
    W_spring = 0.5 * kk * (L2 - L1) ** 2
    dU = 1.5 * n * R * (T2 - T1)
    Q = dU + W
    dL = L2 - L1

    def fig():
        g = [L.svg_open(660, 210, "Gas cylinder with a piston held by a spring")]
        g.append(L.SVG_FONT)
        g.append(L.rect(120, 60, 300, 90, fill="#f1f5f9", stroke="#1e293b", sw=1.3))
        g.append(L.text(270, 52, "cylinder, cross-section 0.020 m squared", size=10))
        g.append(L.rect(400, 60, 14, 90, fill="#cbd5e1", stroke="#1e293b", sw=1.1))
        g.append(L.text(430, 100, "piston", size=10))
        # spring: zig-zag from piston to right wall
        pts = []
        for i in range(13):
            pts.append("%.1f,%.1f" % (414 + i * 9, 105 + (14 if i % 2 else -14)))
        g.append('<polyline points="%s" fill="none" stroke="#475569" stroke-width="1.4"/>'
                 % " ".join(pts))
        g.append(L.line(540, 60, 540, 150, colour="#1e293b", w=1.4))
        g.append(L.text(500, 45, "spring k = 1200 N per m", size=10))
        g.append(L.line(120, 175, 414, 175, colour="#2563eb", w=1.4))
        g.append(L.text(267, 192, "L", size=11, colour="#2563eb"))
        g.append(L.text(200, 105, "gas", size=11))
        g.append(L.close())
        return "".join(g)

    return L.build(
        id="PHYS-B.3-802",
        subject="Physics HL",
        syllabus_ref="B.3 (Gas laws: the equation of state for an ideal gas pV = nRT, and the "
                     "pressure-volume relationship for a fixed mass of gas) and B.4 "
                     "(Thermodynamics AHL: the first law, work done by a gas, internal energy)",
        topic=L.PHYS_TOPIC["B"],
        subtopic="B.3 Gas laws",
        paper="P2",
        question_type="structured",
        technology="permitted",
        marks=15,
        difficulty=5,
        challenge_mechanism="The process is not one of the three named ones. Because the "
                            "piston is spring-loaded the pressure rises linearly as the gas "
                            "expands, so no constant-pressure, constant-volume or constant-"
                            "temperature shortcut applies and the work has to be built from "
                            "the pressure-volume relation before it can be integrated.",
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": "Pick the nearest named process - usually isobaric - and write "
                          "$W = p\\\\Delta V$ with the initial or the final pressure, or take "
                          "the mean of the two pressures without establishing that the "
                          "pressure varies linearly with volume.",
            "failure_point": "The piston is held by a spring, so equilibrium requires "
                             "$pA = p_0 A + k(L - L_0)$ and the pressure is a linear function "
                             "of the piston position, hence of the volume. That relation has "
                             "to be constructed first; only then can $W = \\\\int p\\\\,dV$ be "
                             "evaluated, and it splits into the work against the atmosphere "
                             "plus the energy stored in the spring.",
            "wrong_answer": "$W = p_1\\\\Delta V = 400$ J, or $W = p_2\\\\Delta V = 448$ J, "
                            "instead of the correct 424 J, and a thermal energy input "
                            "correspondingly off by tens of joules.",
        },
        command_terms=["Show that", "Determine", "Explain"],
        tags=["ideal gas", "first law", "work of expansion", "spring", "integration"],
        figure={"type": "svg", "content": fig(),
                "caption": "The cylinder and piston. The spring is unstretched when the piston "
                           "is 0.25 m from the closed end and pulls the piston back as it "
                           "moves to the right."},
        question="A horizontal cylinder of cross-sectional area 0.020 m squared contains 0.200 "
                 "mol of an ideal monatomic gas. The cylinder is closed by a frictionless "
                 "piston, and the piston is attached to a spring of spring constant 1200 N per "
                 "m. The spring is unstretched when the piston is 0.25 m from the closed end, "
                 "and it pulls the piston towards the closed end when stretched. The outside of "
                 "the piston is exposed to an atmosphere at a constant pressure of "
                 "1.00 x 10^5 Pa. Initially the piston is 0.25 m from the closed end and the "
                 "gas is in equilibrium. The gas is then heated slowly until the piston is "
                 "0.45 m from the closed end, at which point it is again in equilibrium. Take "
                 "R = 8.31 J per mol per K.",
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that the pressure of the gas is related to the distance $L$ of the "
                     "piston from the closed end by $p = p_0 + \\\\frac{k}{A}(L - L_0)$, and "
                     "determine the initial pressure, volume and temperature of the gas."},
            {"label": "b", "marks": 3, "command_term": "Determine",
             "text": "Determine the final pressure, volume and temperature of the gas."},
            {"label": "c", "marks": 5, "command_term": "Determine",
             "text": "Determine the work done by the gas during this expansion. Explain why it "
                     "is not equal to $p\\\\Delta V$ evaluated at either the initial or the "
                     "final pressure."},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": "Determine the thermal energy transferred to the gas during the "
                     "expansion."},
        ],
        answer=(
            "(a) The piston is in equilibrium, so the forces on it balance. The gas pushes "
            "outwards with $pA$, the atmosphere pushes inwards with $p_0 A$, and the stretched "
            "spring pulls inwards with $k(L - L_0)$ (M1). Hence $pA = p_0 A + k(L - L_0)$ and "
            "dividing by $A$ gives $p = p_0 + \\\\frac{k}{A}(L - L_0)$ (A1). At the initial "
            "position $L = L_0 = 0.25$ m the spring is unstretched, so "
            "$p_1 = p_0 = 1.00 \\\\times 10^5$ Pa (A1). The initial volume is "
            "$V_1 = AL_1 = 0.020 \\\\times 0.25 = 5.00 \\\\times 10^{-3}$ m cubed, and the "
            "ideal gas equation gives $T_1 = p_1 V_1/(nR) = (1.00 \\\\times 10^5 \\\\times "
            "5.00 \\\\times 10^{-3})/(0.200 \\\\times 8.31) = 500/1.662 = 301$ K (A1).\\n\\n"
            "(b) At $L_2 = 0.45$ m the spring extension is $0.45 - 0.25 = 0.20$ m, so "
            "$p_2 = 1.00 \\\\times 10^5 + (1200/0.020)(0.20) = 1.00 \\\\times 10^5 + 1.20 "
            "\\\\times 10^4 = 1.12 \\\\times 10^5$ Pa (A1). The volume is "
            "$V_2 = 0.020 \\\\times 0.45 = 9.00 \\\\times 10^{-3}$ m cubed (A1), and "
            "$T_2 = p_2V_2/(nR) = (1.12 \\\\times 10^5 \\\\times 9.00 \\\\times 10^{-3})/1.662 "
            "= 1008/1.662 = 606$ K (A1).\\n\\n"
            "(c) Since $p$ is a linear function of $L$, and $V = AL$ so $dV = A\\\\,dL$, the "
            "work is $W = \\\\int p\\\\,dV = A\\\\int_{L_1}^{L_2}[p_0 + \\\\frac{k}{A}(L - "
            "L_0)]\\\\,dL$ (M1). Evaluating with $L_1 = L_0$: "
            "$W = Ap_0(L_2 - L_1) + \\\\tfrac{1}{2}k(L_2 - L_1)^2$ (M1). The first term is "
            "$0.020 \\\\times 1.00 \\\\times 10^5 \\\\times 0.20 = 400$ J, the work done "
            "pushing back the atmosphere; the second is $\\\\tfrac{1}{2} \\\\times 1200 "
            "\\\\times 0.20^2 = 24$ J, the energy stored in the spring (M1). Hence "
            "$W = 424$ J (A1). It is not $p\\\\Delta V$ at a single pressure because the "
            "pressure is not constant during the expansion: it climbs linearly from "
            "1.00 x 10^5 to 1.12 x 10^5 Pa, and the correct single-pressure equivalent is the "
            "mean, $\\\\tfrac{1}{2}(1.00 + 1.12) \\\\times 10^5 \\\\times 4.00 \\\\times "
            "10^{-3} = 424$ J, which agrees only because the variation happens to be linear "
            "(A1).\\n\\n"
            "(d) For a monatomic ideal gas the internal energy is "
            "$U = \\\\tfrac{3}{2}nRT$, so $\\\\Delta U = \\\\tfrac{3}{2}nR(T_2 - T_1) = "
            "\\\\tfrac{3}{2} \\\\times 0.200 \\\\times 8.31 \\\\times (606 - 301) = 762$ J "
            "(M1)(A1). The first law, $Q = \\\\Delta U + W$ with $W$ the work done by the gas, "
            "then gives $Q = 762 + 424 = 1190$ J (M1)(A1). So about 36 percent of the thermal "
            "energy supplied leaves as mechanical work and the rest stays in the gas."
        ),
        markscheme_notes=(
            "In (a) award (M1) for a correct force balance on the piston with all three forces "
            "identified; a candidate who omits the atmospheric term loses it and will get "
            "$p_1 = 0$, which is the marker for having missed it. The relation must be "
            "expressed in terms of $L$ (or equivalently $V$) for (A1). Accept $T_1$ in the "
            "range 300 to 301 K. In (b) allow 1.12 x 10^5 Pa, 9.00 x 10^-3 m cubed and 605 to "
            "607 K. In (c) the integral is (M1), its evaluation is (M1), and the split into "
            "atmospheric work plus spring energy is a further (M1) which may be earned "
            "independently by a candidate who computes the two contributions directly without "
            "integrating. The value 424 J is (A1). The final explanatory mark requires more "
            "than \\u201cthe pressure changes\\u201d: the candidate should note that the mean "
            "pressure is legitimate here only because $p$ is linear in $V$, which is a "
            "consequence of the spring being linear. In (d) award (M1) for "
            "$\\\\Delta U = \\\\tfrac{3}{2}nR\\\\Delta T$, (A1) for 762 J, (M1) for the first "
            "law with the correct sign convention and (A1) for 1190 J. A candidate who uses "
            "$Q = \\\\Delta U - W$ has the sign wrong and forfeits the final mark only if the "
            "arithmetic is otherwise consistent; if the answer is 338 J, withhold it."
        ),
        explanation=(
            "Nearly every gas calculation a student has met is one of three special cases: "
            "isobaric, isochoric or isothermal, each with its own ready-made formula for the "
            "work. This process is none of them, and that is the whole difficulty. The moment "
            "a spring is attached to the piston, the pressure the gas must develop to hold the "
            "piston still depends on where the piston is, so the state path is fixed by the "
            "apparatus rather than by a named constraint.\\n\\n"
            "The discipline is to construct $p(V)$ first and integrate second. Equilibrium of "
            "the piston gives $p = p_0 + (k/A)(L - L_0)$, and since $V = AL$ this is a straight "
            "line in $p$ against $V$. Once that is known the work is the area under that line, "
            "and it decomposes beautifully: 400 J goes into shoving the atmosphere out of the "
            "way, 24 J goes into stretching the spring, and the sum is 424 J. Those two numbers "
            "are individually meaningful in a way that the total is not - if the cylinder were "
            "in vacuum the first term would vanish, and if the spring were stiffer the second "
            "would grow as the square of the travel.\\n\\n"
            "There is a trap worth naming explicitly, because it catches careful students. The "
            "mean-pressure shortcut $W = \\\\tfrac{1}{2}(p_1 + p_2)\\\\Delta V$ gives the right "
            "answer here - but only because the pressure happens to vary linearly with volume. "
            "Attach a non-linear spring, or let the gas expand into a chamber whose "
            "cross-section changes, and the mean-pressure answer drifts away from the true one "
            "while looking just as plausible. The safe habit is to compute the integral and use "
            "the mean only as a check. The same caution applies to the first law: with "
            "$\\\\Delta U = 762$ J and $W = 424$ J the thermal input is 1190 J, and the sign "
            "convention has to be stated before the numbers are combined, because $W$ is work "
            "done *by* the gas and $\\\\Delta U$ counts energy *in* the gas. Getting that the "
            "wrong way round produces 338 J, which is not obviously absurd and is therefore the "
            "more dangerous error."
        ),
        provenance={"inspired_by": "original", "source_family": "original",
                    "adaptation": "Original. Built from the B.3 ideal gas equation and the B.4 "
                                  "first law, with a spring-loaded piston so that the pressure "
                                  "varies linearly with volume and no named process applies.",
                    "resource_origin": None, "source_url": None, "rights": "original"},
        verification={
            "method": "Pressure relation derived from the piston force balance; temperatures "
                      "from pV = nRT; work by integrating p dV and cross-checked as the sum of "
                      "atmospheric work and spring energy, and again as mean pressure times "
                      "volume change; internal energy from (3/2)nR(delta T) and the first law "
                      "applied with a stated sign convention.",
            "assertions": [
                "approx(1.00e5 + (1200.0 / 0.020) * (0.25 - 0.25), %r, 1e-9)" % P1,
                "approx(1.00e5 + (1200.0 / 0.020) * (0.45 - 0.25), %r, 1e-9)" % P2,
                "approx(0.020 * 0.25, %r, 1e-12)" % V1,
                "approx(0.020 * 0.45, %r, 1e-12)" % V2,
                "approx(%r * %r / (0.200 * 8.31), %r, 1e-6)" % (P1, V1, T1),
                "approx(%r * %r / (0.200 * 8.31), %r, 1e-6)" % (P2, V2, T2),
                "approx(0.020 * 1.00e5 * %r, %r, 1e-9)" % (dL, W_atm),
                "approx(0.5 * 1200.0 * %r ** 2, %r, 1e-9)" % (dL, W_spring),
                "approx(%r + %r, %r, 1e-9)" % (W_atm, W_spring, W),
                "approx(0.5 * (%r + %r) * (%r - %r), %r, 1e-6)" % (P1, P2, V2, V1, W),
                "approx(1.5 * 0.200 * 8.31 * (%r - %r), %r, 1e-6)" % (T2, T1, dU),
                "approx(%r + %r, %r, 1e-6)" % (dU, W, Q),
                "approx(%r / %r, %r, 1e-9)" % (W, Q, W / Q),
            ],
            "solution_skeleton": [
                "force balance on the piston: pA = p0 A + k(L - L0)",
                "pV = nRT at both states for the two temperatures",
                "W = integral of p dV = A p0 dL + (1/2) k dL^2",
                "cross-check with mean pressure times delta V",
                "delta U = (3/2) nR delta T, then Q = delta U + W",
            ],
        },
    )


ITEMS.append(it_piston())
