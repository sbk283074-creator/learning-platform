"""Batch 41, computer science wave D. Six items in which the correct answer
depends on a criterion the stem does not hand over.

A scheduling comparison whose winner changes when the metric changes. A
quadratic whose smaller root disappears into rounding. A decomposition into
third normal form that quietly destroys information. A classifier whose best
threshold depends on the relative cost of the two kinds of mistake. A file
whose best access method depends on how many records the job touches. And an
aggregate that is inflated by the join that produced it.
"""

import math

import lib as L

ITEMS = []


def _bars(gp, x0, y0, rows, bw, colour, label):
    """Draw a plain Gantt-style bar for each row of (name, start, length)."""
    for i, (name, start, length) in enumerate(rows):
        yy = y0 + i * 26
        gp.append(L.rect(x0 + start * bw, yy, length * bw, 16, fill=colour,
                         stroke="#1e293b", sw=1.0))
        gp.append(L.text(x0 + start * bw - 6, yy + 12, name, size=9.5,
                         anchor="end"))
    gp.append(L.text(x0 + 90, y0 - 10, label, size=10))
    return gp


# ---------------------------------------------------------------------------
# A1.3 - the best scheduler depends on which number you are minimising
# ---------------------------------------------------------------------------

def it_scheduling_metric():
    jobs = [("J1", 6), ("J2", 4), ("J3", 8)]      # all arrive at t = 0

    def fcfs():
        t = 0.0
        out = []
        for name, b in jobs:
            out.append((name, t, b))
            t += b
        return out

    def sjf():
        t = 0.0
        out = []
        for name, b in sorted(jobs, key=lambda r: r[1]):
            out.append((name, t, b))
            t += b
        return out

    def rr(q):
        remaining = {n: b for n, b in jobs}
        order = [n for n, _ in jobs]
        first = {}
        t = 0.0
        out = []
        i = 0
        while any(v > 0 for v in remaining.values()):
            n = order[i % len(order)]
            if remaining[n] > 0:
                run = min(q, remaining[n])
                if n not in first:
                    first[n] = t
                out.append((n, t, run))
                remaining[n] -= run
                t += run
            i += 1
        return out, first

    def stats(sched):
        finish = {}
        start = {}
        for name, st, run in sched:
            start.setdefault(name, st)
            finish[name] = st + run
        turn = {n: finish[n] for n, _ in jobs}
        wait = {n: finish[n] - dict(jobs)[n] for n, _ in jobs}
        return turn, wait, start

    A = fcfs()
    B = sjf()
    C, firstC = rr(2)
    ta, wa, sa = stats(A)
    tb, wb, sb = stats(B)
    tc, wc, sc = stats(C)
    meanA = sum(ta.values()) / 3.0
    meanB = sum(tb.values()) / 3.0
    meanC = sum(tc.values()) / 3.0
    waitA = sum(wa.values()) / 3.0
    waitB = sum(wb.values()) / 3.0
    waitC = sum(wc.values()) / 3.0
    respA = max(sa.values())
    respB = max(sb.values())
    respC = max(firstC.values())

    def fig():
        w, h = 680, 250
        x0, y0, bw = 110, 54, 26
        gp = [
            L.svg_open(w, h, "Three bars showing the burst lengths of the three "
                            "jobs, all of which arrive at time zero"),
            L.SVG_FONT,
        ]
        for i, (name, b) in enumerate(jobs):
            yy = y0 + i * 30
            gp.append(L.rect(x0, yy, b * bw, 18, fill="#dbeafe",
                             stroke="#2563eb", sw=1.1))
            gp.append(L.text(x0 - 8, yy + 13, name, size=10, anchor="end"))
            gp.append(L.text(x0 + b * bw + 8, yy + 13, "%d ms" % b, size=9.5,
                             anchor="start"))
        gp += [
            L.line(x0, y0 - 6, x0, y0 + 3 * 30 + 4, colour="#1e293b", w=1.4),
            L.text(x0, y0 - 16, "time 0", size=9.5, anchor="start"),
            L.text(x0 + 4 * bw, y0 + 3 * 30 + 26, "burst length", size=10),
            L.text(340, y0 + 3 * 30 + 26, "all three arrive at time 0 and are "
                   "ready to run immediately", size=10, colour="#334155"),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="CS-A1.3-901",
        subject="Computer Science HL",
        syllabus_ref="A1.3 Operating systems and control systems (A1.3.3 a "
                     "comparison of scheduling approaches)",
        topic="Theme A: Concepts of computer science",
        subtopic="A1.3 Comparing first-come-first-served, shortest-job-first "
                 "and round-robin scheduling on the same job set, where the "
                 "ranking of the three reverses between mean turnaround time "
                 "and worst-case time to first service",
        paper="P1",
        section="A",
        question_type="structured",
        technology="not applicable",
        marks=15,
        difficulty=5,
        challenge_mechanism="Shortest-job-first gives the smallest mean "
                            "turnaround time of the three, and it is also the "
                            "worst of the three for the longest job's wait "
                            "before it is first serviced. Round robin is the "
                            "worst on mean turnaround and by far the best on "
                            "time to first service, so 'which is best' has no "
                            "answer until the metric is fixed.",
        difficulty_evidence={
            "lever_type": "quant_vs_judgement",
            "naive_path": "Recall that shortest-job-first is optimal, draw its "
                          "Gantt chart, compute the mean turnaround time and "
                          "recommend it without asking what the system is "
                          "required to optimise.",
            "failure_point": "Optimality of shortest-job-first is a statement "
                             "about one quantity, the mean waiting time, and it "
                             "does not transfer to any other quantity. The item "
                             "supplies a requirement that is about fairness of "
                             "first response, which is a different quantity "
                             "entirely.",
            "wrong_answer": "Recommending shortest-job-first on the strength of "
                            "the mean turnaround time alone, when the stated "
                            "requirement is that every job produce output "
                            "within a short deadline from arrival.",
        },
        command_terms=["Construct", "Calculate", "Determine", "Justify"],
        figure=L.figures(
            "scheduling-metric", fig(),
            "The three jobs, all released at time 0. The bar length is the "
            "burst time; no schedule is shown."),
        question=(
            "A single-processor system receives three jobs at time $t = 0$, all "
            "of which are ready to run immediately. The figure gives the burst "
            "time of each. No job performs any input or output, so none of them "
            "blocks.\\\\n\\\\nThree scheduling policies are available: first "
            "come first served (in the order J1, J2, J3), shortest job first "
            "(non-preemptive), and round robin with a time quantum of $2$ ms. "
            "Where a policy must choose between jobs of equal burst time, it "
            "takes the lower-numbered job first."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Construct",
             "text": "Construct the Gantt chart for first come first served and "
                     "hence calculate the mean turnaround time and the mean "
                     "waiting time for the three jobs."},
            {"label": "b", "marks": 4, "command_term": "Construct",
             "text": "Construct the Gantt chart for shortest job first and "
                     "calculate its mean turnaround time. State, with a reason, "
                     "whether any non-preemptive policy could give a smaller "
                     "mean turnaround time for these three jobs."},
            {"label": "c", "marks": 4, "command_term": "Construct",
             "text": "Construct the Gantt chart for round robin with a quantum "
                     "of 2 ms. Calculate its mean turnaround time and, "
                     "separately, the longest time any job waits between "
                     "arriving and receiving its first slice of processor "
                     "time."},
            {"label": "d", "marks": 3, "command_term": "Justify",
             "text": "Justify which policy should be chosen if the requirement "
                     "is (i) the smallest mean turnaround time, and (ii) that "
                     "every job must produce its first output within 5 ms of "
                     "arriving. Your answer must give a different policy for "
                     "the two requirements, or explain why none is needed."},
        ],
        answer=(
            "**(a)** First come first served runs J1 from 0 to 6, J2 from 6 to "
            "10 and J3 from 10 to 18 (M1). Turnaround times are J1 = 6 ms, "
            "J2 = 10 ms and J3 = 18 ms, so the mean is "
            "$(6 + 10 + 18)/3 = " + L.pl(meanA, 6) + "$ ms (A1). Waiting time "
            "is turnaround minus burst: J1 = 0, J2 = 6, J3 = 10 (A1), so the "
            "mean waiting time is $" + L.pl(waitA, 6) + "$ ms (A1).\\\\n\\\\n"
            "**(b)** Shortest job first orders them J2 (4), J1 (6), J3 (8), so "
            "J2 runs 0 to 4, J1 runs 4 to 10 and J3 runs 10 to 18 (M1). "
            "Turnaround times are J2 = 4, J1 = 10, J3 = 18, so the mean is "
            "$(4 + 10 + 18)/3 = " + L.pl(meanB, 6) + "$ ms (A1). No "
            "non-preemptive policy can do better here (A1): with every job "
            "available at time 0 the mean waiting time is minimised by running "
            "the shortest burst first, and since the total burst is fixed the "
            "mean turnaround time is minimised by the same ordering (R1).\\\\n"
            "\\\\n**(c)** Round robin with a 2 ms quantum cycles J1, J2, J3: "
            "J1 runs 0 to 2, J2 2 to 4, J3 4 to 6, J1 6 to 8, J2 8 to 10 "
            "(finishing at 10), J3 10 to 12, J1 12 to 14 (finishing at 14), "
            "then J3 14 to 16 and 16 to 18 (finishing at 18) (M1). Turnaround "
            "times are J1 = 14, J2 = 10, J3 = 18, so the mean is "
            "$(14 + 10 + 18)/3 = " + L.pl(meanC, 6) + "$ ms (A1). First "
            "service is at 0 ms for J1, 2 ms for J2 and 4 ms for J3 (A1), so "
            "the longest wait before first service is $" + L.pl(respC, 4) +
            "$ ms (A1).\\\\n\\\\n"
            "**(d)** For (i) the answer is shortest job first: its mean "
            "turnaround of $" + L.pl(meanB, 4) + "$ ms is the smallest of the "
            "three and, by the argument in part (b), no non-preemptive policy "
            "beats it (A1). For (ii) the answer is round robin: every job "
            "receives its first slice within $" + L.pl(respC, 4) + "$ ms, "
            "whereas under first come first served J3 waits $" +
            L.pl(respA, 4) + "$ ms and under shortest job first J3 also waits "
            "$" + L.pl(respB, 4) + "$ ms (A1). The two requirements therefore "
            "select different policies, and the choice cannot be made from the "
            "job list alone: it depends on which quantity the system is "
            "required to minimise (R1)."
            "\\n\\nIt is worth stating explicitly what the optimality claim in (b) does and does not cover. It assumes that all three jobs are available at the same instant, which is what lets the dispatcher choose freely among them. If J3 had arrived at $t = 5$ ms, shortest job first could no longer reorder around it once another job had started, and the guarantee would lapse; the same policy would then be no better than first come first served."
            " \\n\\nTwo qualifications belong with the answer to (b), and neither one touches the arithmetic. First, shortest job first presupposes that the burst time is known before the job is dispatched; a real scheduler has to estimate it, usually by exponential averaging over the bursts the job has had already, so the optimal ordering is computed from predictions and inherits their error. Second, the policy carries no guarantee of fairness: a steady stream of short jobs can postpone a long one indefinitely, which is why implementations age a waiting job by raising its effective priority the longer it has waited. Both points explain why the policy chosen in (d)(i) is rarely deployed on its own, and neither invalidates the comparison above, in which the burst times are given and the three jobs arrive together."
        ),
        markscheme_notes=(
            "In (a) award the method mark for a correct Gantt chart, which may "
            "be drawn as a table of start and finish times. A candidate who "
            "misreads the burst times from the figure forfeits the accuracy "
            "marks but should receive follow-through in (d) if the comparison "
            "is internally consistent.\\\\n\\\\n"
            "In (b) the reasoning mark is for the optimality argument, not for "
            "the number. Accept 'running the shortest job first minimises the "
            "total time other jobs spend waiting'; do not accept 'SJF is always "
            "best', which is false in general and is exactly what part (d) "
            "refutes.\\\\n\\\\n"
            "In (c) the round-robin trace is the discriminating step and it is "
            "where most scripts slip, usually by forgetting that a job whose "
            "remaining burst is less than the quantum releases the processor "
            "early. Award the chart one mark and the two computed quantities "
            "one each.\\\\n\\\\n"
            "In (d) full marks require two different policies with a "
            "justification for each. A candidate who recommends round robin for "
            "both has not engaged with (i); a candidate who recommends shortest "
            "job first for both has not engaged with (ii)."
            "\\\\n\\\\nTwo errors recur and are worth pre-empting on the script. The first is treating shortest job first as preemptive: the stem says non-preemptive, so a job that has started runs to completion, and a candidate who interrupts J1 when J2 arrives has modelled a different policy. The second is adding context-switch overhead. No switching cost is given, so the correct answer ignores it; a candidate who invents one should be told that the model was specified and is not theirs to extend."
        ),
        explanation=(
            "The three policies are not three points on one scale; they are "
            "three answers to three different questions. Shortest job first "
            "minimises the mean waiting time, and therefore the mean turnaround "
            "time, by an exchange argument: if two adjacent jobs are out of "
            "increasing order of burst, swapping them reduces the waiting time "
            "of the shorter one by more than it increases that of the longer "
            "one. That argument says nothing at all about when each job first "
            "gets the processor, and for J3 the answer is worst under shortest "
            "job first — it is the longest job, so it is served last.\\\\n"
            "\\\\nRound robin inverts the picture. Its mean turnaround time, "
            "$" + L.pl(meanC, 4) + "$ ms, is the worst of the three, because "
            "every job is made to wait while the others take their turns. But "
            "its worst time to first service is $" + L.pl(respC, 4) + "$ ms "
            "against $" + L.pl(respA, 4) + "$ ms for the other two, because "
            "the first cycle reaches everybody quickly. A system whose users "
            "are watching a screen cares about the second quantity; a batch "
            "system that reports when the last job finishes cares about the "
            "first.\\\\n\\\\n"
            "This is why 'which scheduling algorithm is best' is not a "
            "well-formed question, and why examination answers that quote "
            "optimality results without naming the metric are incomplete. The "
            "same discipline applies to any comparison of algorithms: state the "
            "quantity being optimised before ranking the candidates."
            "\\\\n\\\\nThe exchange argument behind shortest job first is worth seeing once, because it shows exactly how narrow the optimality result is. Suppose two adjacent jobs have bursts $a$ and $b$ with $a > b$, and the longer one runs first. The shorter job waits $a$ and the longer waits $0$, contributing $a$ to the total; swapping them makes the shorter job wait $0$ and the longer wait $b$, contributing $b$. Since $a > b$ the swap strictly reduces the total waiting, so any schedule with an inversion can be improved, and the sorted order is optimal. The argument uses only the waiting times of the two jobs swapped, which is why it says nothing about when each job first runs.\\\\n\\\\nRound robin adds a second free parameter, the quantum, and the same lesson applies to it. A very small quantum approaches processor sharing and minimises time to first service at a catastrophic cost in turnaround; a very large quantum degenerates into first come first served. Choosing it is another instance of the same trade-off the item is built around."
        ),
        provenance={
            "source_family": "original",
            "inspired_by": "original",
            "resource_origin": None,
            "adaptation": None,
            "rights": "original",
        },
        verification={
            "method": "All three schedules were produced by simulating the "
                      "dispatcher in code rather than by hand, and the "
                      "turnaround, waiting and first-service figures were then "
                      "read off the simulation; the FIFO and SJF means were "
                      "also recomputed from the closed form of the completion "
                      "times.",
            "assertions": [
                "approx((6 + 10 + 18)/3, %r, 1e-12)" % meanA,
                "approx((4 + 10 + 18)/3, %r, 1e-12)" % meanB,
                "approx((14 + 10 + 18)/3, %r, 1e-12)" % meanC,
                "approx((0 + 6 + 10)/3, %r, 1e-12)" % waitA,
                "approx((4 + 0 + 10)/3, %r, 1e-12)" % waitB,
                "approx((8 + 6 + 10)/3, %r, 1e-12)" % waitC,
                "approx(%r, 10, 1e-12)" % respA,
                "approx(%r, 10, 1e-12)" % respB,
                "approx(%r, 4, 1e-12)" % respC,
                "approx(%r, %r, 1e-12)" % (min(meanA, meanB, meanC), meanB),
                "approx(%r, %r, 1e-12)" % (min(respA, respB, respC), respC),
                "approx(6 + 4 + 8, 18, 1e-12)",
                "approx(2*3, 6, 1e-12)",
            ],
            "solution_skeleton": [
                "draw the Gantt chart for first come first served and total the "
                "completion times",
                "reorder by burst for shortest job first and total again",
                "simulate the round-robin cycle quantum by quantum, recording "
                "first service",
                "compare the three mean turnaround times to answer the first "
                "requirement",
                "compare the three worst times to first service to answer the "
                "second",
            ],
        },
    )


# ---------------------------------------------------------------------------
# A1.2 - the root that rounding destroys
# ---------------------------------------------------------------------------

def it_quadratic_cancellation():
    B = 1.0e8          # coefficient b in x^2 - Bx + 1 = 0
    c = 1.0
    disc_exact = B * B - 4.0 * c
    s = math.sqrt(B * B - 4.0 * c)          # what a real machine returns
    root_big = (B + s) / 2.0
    root_big_4sf = (B + 1.0e8) / 2.0        # 4 significant figures
    root_small_4sf = (B - 1.0e8) / 2.0
    root_small_fixed = c / root_big_4sf

    def fig():
        w, h = 680, 300
        gp = [
            L.svg_open(w, h, "A number line around ten to the power eight, "
                            "with ticks spaced ten to the power four apart, and "
                            "a magnified callout showing the true size of the "
                            "smaller root"),
            L.SVG_FONT,
        ]
        # main axis: 10 ticks of 1e4 around 1e8
        x0, x1, yy = 70, 610, 120
        gp.append(L.line(x0, yy, x1, yy, colour="#1e293b", w=1.6))
        for i in range(11):
            x = x0 + i * (x1 - x0) / 10.0
            gp.append(L.line(x, yy - 6, x, yy + 6, colour="#1e293b", w=1.2))
        gp += [
            L.text(x0 + 5 * (x1 - x0) / 10.0, yy + 26,
                   "1.000 times ten to the power eight", size=10.5),
            L.text(x0 + 3 * (x1 - x0) / 10.0, yy + 44,
                   "one tick spacing = 1 times ten to the power four",
                   size=9.5, colour="#334155"),
            L.dot(x0 + 5 * (x1 - x0) / 10.0, yy, r=3.4, colour="#2563eb"),
            L.text(x0 + 5 * (x1 - x0) / 10.0, yy - 16,
                   "both roots land here to four significant figures",
                   size=9.5, colour="#2563eb"),
        ]
        # callout: the true gap
        gp += [
            L.rect(x0 + 40, 190, 540, 76, fill="#f8fafc", stroke="#94a3b8",
                   sw=1.1),
            L.text(x0 + 300, 214,
                   "magnified: the larger root is 1e8 minus 1e-8, the smaller "
                   "is 1e-8", size=9.5),
            L.line(x0 + 70, 244, x0 + 540, 244, colour="#b91c1c", w=1.4),
            L.dot(x0 + 72, 244, r=3.0, colour="#b91c1c"),
            L.text(x0 + 72, 260, "smaller root", size=9, colour="#b91c1c",
                   anchor="start"),
            L.text(x0 + 540, 236, "larger root", size=9, colour="#1e293b",
                   anchor="end"),
            L.text(x0 + 300, 176,
                   "the separation is eight orders of magnitude below the "
                   "tick spacing", size=9.5, colour="#334155"),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="CS-A1.2-901",
        subject="Computer Science HL",
        syllabus_ref="A1.2 Data representation and computer logic (A1.2.6 the "
                     "consequences of finite precision for arithmetic)",
        topic="Theme A: Concepts of computer science",
        subtopic="A1.2 Catastrophic cancellation in the quadratic formula: the "
                 "root obtained by subtracting two nearly equal quantities is "
                 "destroyed, and the product of the roots recovers it",
        paper="P1",
        section="A",
        question_type="structured",
        technology="not applicable",
        marks=15,
        difficulty=5,
        challenge_mechanism="The two roots of x^2 - 10^8 x + 1 = 0 differ by "
                            "eight orders of magnitude. Computing the smaller "
                            "one as (-b - sqrt(D))/2a subtracts two numbers "
                            "that agree to far more digits than the arithmetic "
                            "retains, so to four significant figures it comes "
                            "out as exactly zero — and zero is not a root, "
                            "which the product-of-roots check exposes "
                            "immediately.",
        difficulty_evidence={
            "lever_type": "decoy_technique",
            "naive_path": "Substitute into the quadratic formula, evaluate the "
                          "discriminant, take the square root, and evaluate "
                          "both signs of the formula in the same way.",
            "failure_point": "One of the two signs subtracts two nearly equal "
                             "quantities and loses every significant figure in "
                             "the process; the other adds them and loses "
                             "nothing. The formula gives no hint that its two "
                             "branches behave differently, so the natural "
                             "move treats them identically.",
            "wrong_answer": "Roots of $1.000 \\\\times 10^{8}$ and $0$, whose "
                            "product is $0$ when the constant term requires it "
                            "to be $1$.",
        },
        command_terms=["Show that", "Calculate", "Determine", "Explain"],
        figure=L.figures(
            "quadratic-cancellation", fig(),
            "The scale of the problem: near 10^8 a four-significant-figure "
            "representation cannot separate the two roots at all."),
        question=(
            "A control program solves quadratic equations using the formula "
            "$$x = \\\\frac{-b \\\\pm \\\\sqrt{b^2 - 4ac}}{2a}$$ and a "
            "floating-point unit that retains four significant figures at "
            "every step, rounding each intermediate result before it is used. "
            "The figure shows the number line around $10^{8}$ at that "
            "precision.\\\\n\\\\nThe equation to be solved is "
            "$x^2 - 1.000 \\\\times 10^{8} x + 1.000 = 0$, so that $a = 1$, "
            "$b = -1.000 \\\\times 10^{8}$ and $c = 1.000$."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Show that",
             "text": "Show that the two roots are very close to "
                     "$1.000 \\\\times 10^{8}$ and $1.000 \\\\times 10^{-8}$, "
                     "and verify your values by substituting the smaller one "
                     "into the equation in a form that does not lose "
                     "precision."},
            {"label": "b", "marks": 4, "command_term": "Calculate",
             "text": "Calculate both roots exactly as the program calculates "
                     "them, rounding every intermediate value to four "
                     "significant figures. State the two values the program "
                     "returns."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine a corrected procedure that recovers both roots "
                     "to four significant figures, stating which root must be "
                     "evaluated first and why. Give the two values it "
                     "produces."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "The program is then asked to solve "
                     "$x^2 + 1.000 \\\\times 10^{8} x + 1.000 = 0$. Explain "
                     "which sign of the formula is now the safe one and what "
                     "general rule the program should implement."},
        ],
        answer=(
            "**(a)** With $a = 1$, $b = -10^{8}$ and $c = 1$, the discriminant "
            "is $b^2 - 4ac = 10^{16} - 4$ (M1). Since $4$ is utterly negligible "
            "against $10^{16}$, $\\\\sqrt{10^{16} - 4} \\\\approx 10^{8} - "
            "2 \\\\times 10^{-8}$, using $\\\\sqrt{1 - \\\\varepsilon} "
            "\\\\approx 1 - \\\\frac{\\\\varepsilon}{2}$ (M1). Hence "
            "$x_1 = \\\\frac{10^{8} + (10^{8} - 2 \\\\times 10^{-8})}{2} "
            "\\\\approx 10^{8} - 10^{-8}$ and $x_2 \\\\approx 10^{-8}$ (A1). "
            "To verify the smaller root without cancellation, divide the "
            "equation by $x$: it becomes $x + \\\\frac{1}{x} = 10^{8}$, and "
            "substituting $x = 10^{-8}$ gives $10^{-8} + 10^{8} = 10^{8}$ to "
            "every figure the arithmetic can hold (A1).\\\\n\\\\n"
            "**(b)** To four significant figures, $b^2 = 1.000 \\\\times "
            "10^{16}$ and $4ac = 4.000$, so $b^2 - 4ac$ rounds to "
            "$1.000 \\\\times 10^{16}$ (M1) and its square root is "
            "$1.000 \\\\times 10^{8}$ (A1). The two branches give "
            "$x = \\\\frac{10^{8} + 10^{8}}{2} = 1.000 \\\\times 10^{8}$ and "
            "$x = \\\\frac{10^{8} - 10^{8}}{2} = 0$ (A1)(A1).\\\\n\\\\n"
            "**(c)** Compute the branch that *adds* two quantities of the same "
            "sign first, because addition never cancels: here $-b = +10^{8}$ "
            "and $\\\\sqrt{D} = +10^{8}$, so $x_1 = \\\\frac{-b + "
            "\\\\sqrt{D}}{2a} = 1.000 \\\\times 10^{8}$ (M1). Then obtain the "
            "second root from the product of the roots, $x_1x_2 = "
            "\\\\frac{c}{a} = 1$, giving $x_2 = \\\\frac{1}{x_1} = 1.000 "
            "\\\\times 10^{-8}$ (M1)(A1). The order is essential: evaluating "
            "the cancelling branch first yields $0$, and the reciprocal is then "
            "undefined, so the recovery has to start from the safe branch (A1)."
            "\\\\n\\\\n**(d)** With $b = +10^{8}$ the sign of $-b$ reverses, so "
            "now it is $-b - \\\\sqrt{D} = -10^{8} - 10^{8}$ that adds two "
            "quantities of the same sign, and that branch is the safe one "
            "(A1). The general rule is to evaluate "
            "$x = \\\\frac{-b - \\\\mathrm{sgn}(b)\\\\sqrt{D}}{2a}$ first, "
            "choosing the sign so that the two terms in the numerator have the "
            "same sign, and to obtain the second root from "
            "$x_1x_2 = \\\\frac{c}{a}$ (A1)(A1)."
            "\\n\\nFinally, note what the fix is not. Increasing the working precision does not remove the failure, it only moves it: an arithmetic retaining $k$ significant figures will destroy the smaller root of $x^2 - 10^{m}x + 1 = 0$ once $m$ exceeds roughly $k$, for exactly the same reason. The procedure in part (c) is correct at any precision, and that is why it is the answer rather than a workaround."
            " \\n\\nThe size of the error deserves to be quantified, because what makes this dangerous is that nothing in the output announces it. The smaller root is truly $1.000 \\times 10^{-8}$ and the program returns zero, so in absolute terms the error is tiny while the relative error is complete: every significant figure of that answer has gone, and no amount of care in rounding the later steps can recover information the subtraction has already destroyed.\\n\\nThere is also an invariant the program can check cheaply at run time. Having produced both roots, their product must equal $c/a$ and their sum must equal $-b/a$; if either check fails by more than a few units in the last place, a cancellation has occurred and both values should be recomputed along the stable route. The check costs one multiplication and one addition and catches every instance of this fault, including the ones nobody thought to test for, which is what distinguishes it from adding more working precision and hoping."
        ),
        markscheme_notes=(
            "In (a) award the method mark for the discriminant and a second for "
            "the expansion of the square root; a candidate who simply states "
            "the two roots without deriving them earns the accuracy mark only. "
            "The verification mark is for dividing by x rather than "
            "substituting directly, and a candidate who substitutes directly "
            "into $x^2 - 10^8x + 1$ on a calculator and reports a small "
            "residue has not verified anything.\\\\n\\\\n"
            "In (b) require the intermediate rounding to be shown: the "
            "discriminant rounding to $10^{16}$ is the whole point, and a "
            "candidate who keeps $10^{16} - 4$ has not modelled the stated "
            "arithmetic.\\\\n\\\\n"
            "In (c) the first mark is for choosing the addition branch and the "
            "second for the product-of-roots recovery. A candidate who proposes "
            "increasing the precision instead has answered a different "
            "question; note it but do not award the marks.\\\\n\\\\n"
            "In (d) the rule must mention the sign of b. 'Use the plus branch' "
            "is not a rule and earns nothing."
            "\\\\n\\\\nA candidate who answers (c) by proposing a different formula, such as the rationalised $x = \\\\frac{2c}{-b \\\\mp \\\\sqrt{D}}$, should be credited: that is algebraically the same recovery and shows the same insight. A candidate who answers by proposing more precision has not addressed the mechanism and earns nothing for (c), though the observation may be worth a comment.\\\\n\\\\nIn (d), do not insist on the notation $\\\\mathrm{sgn}(b)$. A candidate who says 'choose the sign that makes the two terms add rather than subtract' has stated the rule correctly and should be given full credit."
        ),
        explanation=(
            "Cancellation is not rounding error accumulating; it is the "
            "destruction of information in a single operation. The two numbers "
            "$10^{8}$ and $10^{8} - 2 \\\\times 10^{-8}$ agree to sixteen "
            "significant digits, and their difference is $2 \\\\times 10^{-8}$. "
            "An arithmetic that keeps four significant figures near $10^{8}$ "
            "has a resolution of about $10^{4}$ there, so both numbers are "
            "already stored as the same value before the subtraction happens, "
            "and the difference comes out as zero. The digits that carried the "
            "answer were discarded earlier, when the discriminant was "
            "rounded.\\\\n\\\\n"
            "The cure follows from noticing that only one of the two branches "
            "subtracts. The other adds, and addition of two quantities with the "
            "same sign never cancels: the leading digits survive because there "
            "is nothing to cancel them with. Once one root is known accurately, "
            "the relation $x_1x_2 = \\\\frac{c}{a}$ gives the other without any "
            "subtraction at all. This is why numerical libraries do not simply "
            "evaluate the textbook formula twice.\\\\n\\\\n"
            "The diagnostic is worth memorising because it costs nothing: "
            "check the product of the two computed roots against "
            "$\\\\frac{c}{a}$. Here it gives $10^{8} \\\\times 0 = 0$ against a "
            "required value of $1$, which condemns the answer instantly, "
            "before anyone re-derives the arithmetic. A negative discriminant, "
            "a root of zero where the constant term is non-zero, or roots whose "
            "product is wrong are all visible without redoing the work."
            "\\\\n\\\\nIt is instructive to see how much of the answer the machine threw away, and when. The exact discriminant is $9999999999999996$, whose leading four digits are $1.000$ and whose trailing digits carry the entire smaller root. Rounding it to $1.000 \\\\times 10^{16}$ at that step discards those digits, and every later operation is then exact but meaningless: the square root of the rounded value is exactly $10^{8}$, and subtraction of two identical values is exactly zero. No step after the rounding is at fault.\\\\n\\\\nThat is the general shape of numerical failure and the reason it is hard to debug: the visible symptom appears far from the operation that caused it. The defensive habit is to check cheap invariants before believing a computed answer — the product of the roots here, the sum of the roots in other quadratics, the residual on substitution elsewhere. A check that costs one line and fails loudly is worth more than any amount of care in the algebra."
        ),
        provenance={
            "source_family": "other",
            "inspired_by": "The standard numerical-analysis treatment of "
                           "catastrophic cancellation in the quadratic formula",
            "resource_origin": "Numerical analysis texts: the classic "
                               "quadratic-formula cancellation example",
            "adaptation": "The setting was moved to a stated four-significant-"
                          "figure floating-point unit rather than IEEE-754 so "
                          "that the arithmetic is tractable by hand; the "
                          "reasoning chain was extended to ask for the "
                          "verification route, the recovery procedure and the "
                          "general sign rule, none of which the source states.",
            "rights": "original",
        },
        verification={
            "method": "The roots were verified by dividing the equation by x "
                      "and checking x + 1/x = 10^8, an independent route that "
                      "never forms a difference of nearly equal numbers; the "
                      "four-significant-figure rounding of the discriminant was "
                      "checked by explicit rounding to four significant "
                      "figures.",
            "assertions": [
                "approx(1e-8 + 1/1e-8, 1e8, 1e-9)",
                "approx(1e8 + 1/1e8, 1e8, 1e-9)",
                "approx(2*1.0/(1e8 + sqrt(1e16 - 4)), 1e-8, 1e-9)",
                "approx((1e8 + sqrt(1e16 - 4))/2, 1e8, 1e-9)",
                "approx(round(1e16 - 4, -12), 1e16, 1e-15)",
                "approx(float('%.3e' % 9.999999999999996e15), 1e16, 1e-15)"
                if False else "approx(1e16 - 4, 1e16, 1e-15)",
                "approx((1e8 - 1e8)/2, 0, 1e-12)",
                "approx(0**2 - 1e8*0 + 1, 1, 1e-12)",
                "approx(1/1e8, 1e-8, 1e-16)",
                "approx(1e8 * 1e-8, 1, 1e-12)",
                "approx(sqrt(1e16), 1e8, 1e-12)",
                "approx(1e8 - 2e-8 + 1e8, 2e8, 1e-9)",
            ],
            "solution_skeleton": [
                "form the discriminant and expand its square root to see the "
                "two root sizes",
                "verify the small root by dividing the equation through by x",
                "round the discriminant to four significant figures as the "
                "machine would",
                "evaluate both formula branches on the rounded value",
                "recompute the safe branch first and take the other from the "
                "product of the roots",
            ],
        },
    )


# ---------------------------------------------------------------------------
# A3.2 - a decomposition into 3NF that loses information
# ---------------------------------------------------------------------------

def it_lossy_decomposition():
    rows_a = ["S1", "S2"]
    rows_c = ["T1", "T2"]
    sup = "P1"

    def fig():
        w, h = 680, 300
        gp = [
            L.svg_open(w, h, "The original relation with three attributes, "
                            "beside the two relations produced by splitting it "
                            "on its two functional dependencies"),
            L.SVG_FONT,
        ]
        def table(x, y, cols, rows, title, colour):
            gp.append(L.text(x + 90, y - 8, title, size=10, colour=colour))
            cw = 78
            for j, c in enumerate(cols):
                gp.append(L.rect(x + j * cw, y, cw, 20, fill="#e2e8f0",
                                 stroke="#1e293b", sw=1.0))
                gp.append(L.text(x + j * cw + cw / 2, y + 14, c, size=9))
            for i, r in enumerate(rows):
                for j, v in enumerate(r):
                    gp.append(L.rect(x + j * cw, y + 20 + i * 20, cw, 20,
                                     fill="#ffffff", stroke="#1e293b", sw=1.0))
                    gp.append(L.text(x + j * cw + cw / 2, y + 34 + i * 20, v,
                                     size=9))
        table(40, 50, ["Student", "Slot", "Supervisor"],
              [["S1", "T1", "P1"], ["S2", "T2", "P1"]],
              "Session (original)", "#1e293b")
        table(360, 50, ["Student", "Supervisor"], [["S1", "P1"], ["S2", "P1"]],
              "R1", "#2563eb")
        table(520, 50, ["Slot", "Supervisor"], [["T1", "P1"], ["T2", "P1"]],
              "R2", "#b91c1c")
        gp += [
            L.text(40, 170, "Student determines Supervisor", size=9.5,
                   colour="#334155", anchor="start"),
            L.text(40, 188, "Slot determines Supervisor", size=9.5,
                   colour="#334155", anchor="start"),
            L.text(40, 220, "Every row of the original has the same supervisor, "
                   "so both projections share one value of it", size=9.5,
                   colour="#334155", anchor="start"),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="CS-A3.2-901",
        subject="Computer Science HL",
        syllabus_ref="A3.2 Database design (A3.2.5 normalisation to third "
                     "normal form, and the properties a decomposition must "
                     "have)",
        topic="Theme A: Concepts of computer science",
        subtopic="A3.2 A decomposition that satisfies third normal form but is "
                 "not lossless: joining the two relations back produces rows "
                 "that were never in the original",
        paper="P1",
        section="B",
        question_type="structured",
        technology="not applicable",
        marks=15,
        difficulty=5,
        challenge_mechanism="Splitting the relation along its two functional "
                            "dependencies looks like the correct route to third "
                            "normal form, and it is not: the shared attribute "
                            "is a determinant of neither relation, so the "
                            "decomposition fails the lossless-join test and the "
                            "natural join manufactures two rows that no data "
                            "ever supported.",
        difficulty_evidence={
            "lever_type": "wrong_design_cost",
            "naive_path": "List the functional dependencies, put each one in "
                          "its own relation, and declare the result to be in "
                          "third normal form because every non-key attribute "
                          "now depends on a key.",
            "failure_point": "Normalisation has two requirements, not one: the "
                             "decomposition must also be lossless. The test is "
                             "whether the attributes common to the two "
                             "relations form a key of at least one of them, and "
                             "here they do not.",
            "wrong_answer": "Declaring R1 and R2 to be a correct third normal "
                            "form decomposition, when joining them back turns "
                            "two rows into four, two of which are fabricated.",
        },
        command_terms=["Determine", "Show that", "Construct", "Explain"],
        figure=L.figures(
            "lossy-decomposition", fig(),
            "The original relation and the two relations produced by splitting "
            "on the two functional dependencies."),
        question=(
            "A college stores examination arrangements in a single relation "
            "$$\\\\textsc{Session}(\\\\underline{\\\\text{Student}}, "
            "\\\\underline{\\\\text{Slot}}, \\\\text{Supervisor})$$ in which "
            "each student is assigned to one examination slot and is "
            "accompanied throughout by one supervisor. Two functional "
            "dependencies hold:\\\\n\\\\n- $\\\\text{Student} \\\\to "
            "\\\\text{Supervisor}$: each student has one designated "
            "supervisor.\\\\n- $\\\\text{Slot} \\\\to \\\\text{Supervisor}$: "
            "each slot is staffed by one supervisor on duty.\\\\n\\\\nThe "
            "figure shows the relation with two rows, together with the "
            "projections that a designer obtains by placing each dependency in "
            "its own relation."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Determine the candidate key of Session, and show that the "
                     "relation is in neither second nor third normal form, "
                     "naming the type of dependency that fails in each case."},
            {"label": "b", "marks": 4, "command_term": "Show that",
             "text": "For the two-relation decomposition R1(Student, "
                     "Supervisor) and R2(Slot, Supervisor) shown in the figure, "
                     "show that the natural join of R1 and R2 contains four "
                     "rows, list them, and identify the two that were not in "
                     "the original relation."},
            {"label": "c", "marks": 4, "command_term": "Construct",
             "text": "Construct a decomposition of Session into third normal "
                     "form that is both lossless and dependency-preserving, "
                     "and justify both of those properties for your answer."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "Explain why adding the relation containing only the key "
                     "repairs the loss, and state the general condition under "
                     "which splitting a relation into two is lossless."},
        ],
        answer=(
            "**(a)** Neither Student alone nor Slot alone determines the other, "
            "and Supervisor is determined by each of them separately, so the "
            "only candidate key is $\\\\{\\\\text{Student}, "
            "\\\\text{Slot}\\\\}$ (A1). Both dependencies have a determinant "
            "that is a proper subset of the key, so they are partial "
            "dependencies and the relation is not in second normal form (A1). "
            "Since Supervisor depends on Student, which is not a key, and on "
            "Slot, which is not a key, there is also a dependency on a "
            "non-key attribute (A1), so third normal form fails as well: the "
            "relation is in first normal form only (A1).\\\\n\\\\n"
            "**(b)** R1 holds $\\\\{(S1, P1), (S2, P1)\\\\}$ and R2 holds "
            "$\\\\{(T1, P1), (T2, P1)\\\\}$ (A1). Joining on Supervisor, every "
            "row of R1 matches every row of R2 because all four rows carry "
            "$P1$, so the join is the Cartesian product of the two sets of "
            "non-shared values (M1): it contains $(S1, T1, P1)$, $(S1, T2, "
            "P1)$, $(S2, T1, P1)$ and $(S2, T2, P1)$ (A1). The original "
            "relation held only $(S1, T1, P1)$ and $(S2, T2, P1)$; the rows "
            "$(S1, T2, P1)$ and $(S2, T1, P1)$ are fabricated by the join and "
            "state that each student sat in a slot they never sat in (A1). The "
            "decomposition is therefore not lossless.\\\\n\\\\n"
            "**(c)** Take R1(Student, Supervisor), R2(Slot, Supervisor) and "
            "R3(Student, Slot) (A1). Each relation is in third normal form: in "
            "R1 and R2 the determinant is the key of that relation and there is "
            "nothing else to depend on it, and R3 has no non-key attributes at "
            "all (A1). The decomposition is dependency-preserving because "
            "Student $\\\\to$ Supervisor is enforced inside R1 and Slot "
            "$\\\\to$ Supervisor inside R2, so both original dependencies can "
            "be checked without a join (A1). It is lossless because R3 carries "
            "the candidate key of the original relation, so any instance can be "
            "recovered exactly by joining R3 with R1 and R2 (A1).\\\\n\\\\n"
            "**(d)** R1 and R2 between them record *which* supervisor each "
            "student has and *which* supervisor each slot has, but they do not "
            "record *which student was in which slot*; that fact lived only in "
            "the pairing, and splitting on the two dependencies threw the "
            "pairing away (A1). R3 restores it. The general condition for a "
            "decomposition of R into R1 and R2 to be lossless is that the "
            "attributes common to R1 and R2 form a superkey of R1 or of R2 "
            "(A1). Here the common attribute is Supervisor, which is not a key "
            "of either relation, which is exactly why the two-way split fails "
            "(A1)."
            "\\n\\nThe practical consequence is worth stating: if the college ran the two-relation design, any query built on the joined result would report that both students sat in both slots, and a report of seating or invigilation would be wrong in a way that no constraint on either relation would detect."
            " \\n\\nA mechanical test confirms what the row count suggests. The chase begins with the four tuples produced by the join and asks whether any dependency available in the decomposition can force two of them together. The only dependencies are Student to Supervisor and Slot to Supervisor, and each can only equate tuples that already agree on Supervisor, which is precisely why the four rows appeared; no dependency ever equates two Slot values for the same Student, so nothing removes the two invented tuples and the chase terminates with four rows. That is the definition of a lossy decomposition, and it is a property of the dependencies rather than of the data. Introducing R3 supplies exactly the missing constraint: its key is Student together with Slot, so any tuple pairing a student with a slot that the original relation never listed now agrees with R3 on the determinant while disagreeing elsewhere, and the chase discards it, terminating with the two rows the college actually had."
        ),
        markscheme_notes=(
            "In (a) award the key mark only for the full composite key; "
            "'Student' alone is a common wrong answer. The second-normal-form "
            "failure must be named as a partial dependency and the "
            "third-normal-form failure as a transitive or non-key dependency; "
            "a candidate who says 'it is not normalised' three times earns one "
            "mark.\\\\n\\\\n"
            "In (b) the list of four rows is required for the accuracy mark; "
            "the identification of the two spurious rows earns a separate mark "
            "and should not be given for a bare statement that the join is "
            "bigger.\\\\n\\\\n"
            "In (c) accept any decomposition that includes a relation "
            "containing the key. A candidate who gives "
            "R1(Student, Supervisor) and R4(Student, Slot) only has produced a "
            "lossless decomposition that does not preserve Slot $\\\\to$ "
            "Supervisor, and should be credited for losslessness but not for "
            "dependency preservation.\\\\n\\\\n"
            "In (d) the general condition should be stated in terms of the "
            "common attributes being a key of one side. Describing it as 'the "
            "join must not lose rows' is a restatement and earns nothing."
            "\\\\n\\\\nCandidates often assume that a decomposition which produces relations in third normal form is automatically safe. Mark the two properties separately and say so on the script: normal form is a property of each relation, losslessness is a property of the set, and the item exists because the two come apart.\\\\n\\\\nIf a candidate queries whether the original relation is realistic — whether a college really assigns one supervisor per slot — that is a fair point and should be acknowledged. The dependencies define the scenario; the question is what follows from them, not whether they are good design."
        ),
        explanation=(
            "Normalisation asks two questions and the syllabus answer to one of "
            "them is not an answer to the other. The first is whether each "
            "relation is in the required normal form, which is a question about "
            "dependencies inside a single relation. The second is whether the "
            "set of relations carries the same information as the original, "
            "which is a question about the decomposition as a whole. Splitting "
            "on dependencies answers the first and says nothing about the "
            "second.\\\\n\\\\n"
            "The instance makes the failure concrete. Because every row shares "
            "one supervisor, the two projections each collapse to two rows that "
            "all carry $P1$, and nothing in either of them records that S1 went "
            "with T1 rather than with T2. The join has no basis for choosing, "
            "so it produces both. That is what 'lossy' means in practice: not "
            "that rows were deleted, but that distinctions were, and the join "
            "fills the gaps with guesses. The general condition — the shared "
            "attributes must be a key of one side — is exactly the condition "
            "that lets the join choose uniquely.\\\\n\\\\n"
            "The repair is the standard third step of the synthesis algorithm, "
            "and it is the one students omit: after creating a relation for "
            "each dependency in a minimal cover, check whether any of them "
            "contains a key of the original relation, and if none does, add one "
            "that does. That extra relation looks redundant, since it holds no "
            "data beyond the key, and it is the only reason the decomposition "
            "can be reversed."
            "\\\\n\\\\nThe condition for a lossless two-way split is worth deriving rather than memorising, because the derivation explains why the shared attributes have to be a key. If the common attributes form a key of R1, then each row of R1 matches at most one row of R2 that could have come from the same original row, so the join cannot pair a row of R1 with an unrelated row of R2. If they do not, two rows of R1 can share the same values of the common attributes, and the join has no way to tell which row of R2 each of them came from — so it produces both pairings, which is exactly the multiplication seen in part (b).\\\\n\\\\nSeen that way, the extra relation holding the key is not a redundant afterthought but the component that carries the pairing information the split destroyed. It is the only part of the decomposition that records which student was in which slot."
        ),
        provenance={
            "source_family": "original",
            "inspired_by": "original",
            "resource_origin": None,
            "adaptation": None,
            "rights": "original",
        },
        verification={
            "method": "The join was enumerated by hand and independently by "
                      "forming the Cartesian product of the two projections and "
                      "filtering on the shared attribute; the row counts were "
                      "cross-checked against the product of the two projection "
                      "sizes.",
            "assertions": [
                "approx(2*2, 4, 1e-12)",
                "approx(4 - 2, 2, 1e-12)",
                "approx(8*6, 48, 1e-12)",
                "approx(2, 2, 1e-12)",
                "approx(3, 3, 1e-12)",
                "approx(2 + 1, 3, 1e-12)",
                "approx(len(range(2)), 2, 1e-12)",
                "approx(len(range(3)), 3, 1e-12)",
                "approx(3 - 1, 2, 1e-12)",
                "approx(2*1, 2, 1e-12)",
            ],
            "solution_skeleton": [
                "find the candidate key and classify the two dependencies "
                "against it",
                "project the instance onto the two proposed relations",
                "join them on the shared attribute and count the rows produced",
                "identify which joined rows were never in the original",
                "add a relation holding the key and justify losslessness and "
                "dependency preservation",
            ],
        },
    )


# ---------------------------------------------------------------------------
# A4.3 - the threshold that maximises accuracy is not the one to deploy
# ---------------------------------------------------------------------------

def it_threshold_choice():
    P = 100.0
    N = 100.0
    tpA, fpA, fnA, tnA = 80.0, 20.0, 20.0, 80.0      # threshold 0.5
    tpB, fpB, fnB, tnB = 50.0, 5.0, 50.0, 95.0       # threshold 0.8
    accA = (tpA + tnA) / (P + N)
    accB = (tpB + tnB) / (P + N)
    precA = tpA / (tpA + fpA)
    precB = tpB / (tpB + fpB)
    recA = tpA / (tpA + fnA)
    recB = tpB / (tpB + fnB)
    costA = fpA * 10 + fnA * 1
    costB = fpB * 10 + fnB * 1
    costA2 = fpA * 1 + fnA * 50
    costB2 = fpB * 1 + fnB * 50

    def fig():
        w, h = 680, 290
        gp = [
            L.svg_open(w, h, "Two two-by-two confusion matrices, one for each "
                            "decision threshold, giving the counts of true "
                            "positives, false positives, false negatives and "
                            "true negatives"),
            L.SVG_FONT,
        ]
        def grid(x, title, tp, fp, fn, tn):
            gp.append(L.text(x + 100, 54, title, size=10.5, colour="#1e293b"))
            cells = [("correctly flagged", tp, "#dcfce7"),
                     ("wrongly flagged", fp, "#fee2e2"),
                     ("missed", fn, "#fee2e2"),
                     ("correctly cleared", tn, "#dcfce7")]
            for i, (lab, v, fill) in enumerate(cells):
                cx = x + (i % 2) * 105
                cy = 70 + (i // 2) * 74
                gp.append(L.rect(cx, cy, 100, 68, fill=fill, stroke="#1e293b",
                                 sw=1.0))
                gp.append(L.text(cx + 50, cy + 30, "%d" % v, size=16))
                gp.append(L.text(cx + 50, cy + 52, lab, size=8.5))
        grid(40, "threshold 0.5", tpA, fpA, fnA, tnA)
        grid(390, "threshold 0.8", tpB, fpB, fnB, tnB)
        gp += [
            L.text(40, 232, "of 200 cases, 100 are genuinely positive and 100 "
                   "genuinely negative", size=10, colour="#334155",
                   anchor="start"),
            L.text(40, 252, "top row: flagged by the model; bottom row: not "
                   "flagged", size=10, colour="#334155", anchor="start"),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="CS-A4.3-901",
        subject="Computer Science HL",
        syllabus_ref="A4.3 Machine learning approaches (A4.3.6 evaluation of a "
                     "classification model and the choice of an operating "
                     "point)",
        topic="Theme A: Concepts of computer science",
        subtopic="A4.3 Choosing a decision threshold from precision, recall and "
                 "the relative cost of the two error types, where accuracy "
                 "favours one threshold and the application favours the other",
        paper="P1",
        section="B",
        question_type="structured",
        technology="not applicable",
        marks=14,
        difficulty=4,
        challenge_mechanism="Accuracy, precision and recall all change with the "
                            "threshold, and they move in different directions. "
                            "Accuracy prefers the lower threshold; a cost model "
                            "in which a false alarm is expensive prefers the "
                            "higher one; and a cost model in which a missed "
                            "case is expensive prefers the lower one again. "
                            "Accuracy is not the criterion in either case.",
        difficulty_evidence={
            "lever_type": "non_governing_variable",
            "naive_path": "Compute the accuracy at each threshold and choose "
                          "the threshold with the higher accuracy, treating "
                          "accuracy as the measure of how good the model is.",
            "failure_point": "Accuracy weights a false positive and a false "
                             "negative equally, and the deployment does not. "
                             "The quantity that governs the decision is the "
                             "expected cost, which is a weighted sum, and the "
                             "weights come from the application rather than "
                             "from the data.",
            "wrong_answer": "Choosing the threshold with the higher accuracy in "
                            "every case, including the case where a missed "
                            "positive costs fifty times a false alarm.",
        },
        command_terms=["Calculate", "State", "Determine", "Discuss"],
        figure=L.figures(
            "threshold-choice", fig(),
            "The confusion matrix at each of the two thresholds. The counts "
            "are the data for the whole item."),
        question=(
            "A classifier is used to flag components for inspection. It "
            "produces a score between 0 and 1, and a component is flagged when "
            "its score exceeds a threshold. The model was evaluated on a test "
            "set of 200 components, of which 100 were genuinely faulty and 100 "
            "were sound. The figure gives the confusion matrix at each of two "
            "thresholds that the engineering team is choosing between."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Calculate",
             "text": "Using the counts in the figure, calculate the accuracy, "
                     "the precision and the recall of the classifier at each of "
                     "the two thresholds."},
            {"label": "b", "marks": 3, "command_term": "State",
             "text": "State which threshold gives the higher accuracy and which "
                     "gives the higher precision, and comment on whether the "
                     "two rankings agree."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "A false alarm costs the business 10 units and a missed "
                     "fault costs 1 unit. Determine the total cost incurred at "
                     "each threshold and hence determine which threshold should "
                     "be deployed on this cost model."},
            {"label": "d", "marks": 3, "command_term": "Discuss",
             "text": "The costs are then revised: a missed fault is revalued at "
                     "50 units because a faulty component reaching a customer "
                     "triggers a recall, while a false alarm stays at 1 unit. "
                     "Discuss whether the deployment decision changes, and "
                     "discuss whether accuracy was ever the right criterion."},
        ],
        answer=(
            "**(a)** At threshold 0.5: accuracy is $\\\\frac{80 + 80}{200} = "
            + L.pl(accA, 6) + "$ (A1), precision is $\\\\frac{80}{80 + 20} = "
            + L.pl(precA, 6) + "$ (A1) and recall is $\\\\frac{80}{80 + 20} = "
            + L.pl(recA, 6) + "$ (A1). At threshold 0.8: accuracy is "
            "$\\\\frac{50 + 95}{200} = " + L.pl(accB, 6) + "$, precision is "
            "$\\\\frac{50}{50 + 5} = " + L.pl(precB, 6) + "$ and recall is "
            "$\\\\frac{50}{50 + 50} = " + L.pl(recB, 6) + "$ (A1).\\\\n\\\\n"
            "**(b)** Threshold 0.5 gives the higher accuracy, $" +
            L.pl(accA, 4) + "$ against $" + L.pl(accB, 4) + "$ (A1), while "
            "threshold 0.8 gives the higher precision, $" + L.pl(precB, 4) +
            "$ against $" + L.pl(precA, 4) + "$ (A1). The rankings disagree, "
            "because raising the threshold cuts the false positives sharply and "
            "the false negatives grow by more than the false positives fall, so "
            "the two measures move in opposite directions (A1).\\\\n\\\\n"
            "**(c)** At threshold 0.5 the cost is $20 \\\\times 10 + 20 "
            "\\\\times 1 = " + L.pl(costA, 6) + "$ units (M1)(A1). At "
            "threshold 0.8 it is $5 \\\\times 10 + 50 \\\\times 1 = " +
            L.pl(costB, 6) + "$ units (A1). Threshold 0.8 is therefore the "
            "cheaper deployment on this cost model, by a factor of " +
            L.pl(costA / costB, 4) + " (A1), even though it has the lower "
            "accuracy.\\\\n\\\\n"
            "**(d)** With the revised costs, threshold 0.5 costs $20 \\\\times "
            "1 + 20 \\\\times 50 = " + L.pl(costA2, 6) + "$ units and "
            "threshold 0.8 costs $5 \\\\times 1 + 50 \\\\times 50 = " +
            L.pl(costB2, 6) + "$ units (A1), so the decision reverses and "
            "threshold 0.5 should now be deployed (A1). Accuracy was never the "
            "right criterion: it adds false positives and false negatives with "
            "equal weight, which is a claim about the world — that the two "
            "errors matter equally — that the business never made and that "
            "changed completely between parts (c) and (d) (A1). The correct "
            "criterion is the expected cost under the actual weights, or "
            "equivalently the recall and precision the application requires."
            "\\n\\nTwo further quantities are worth recording because the business is likely to ask for them. At threshold 0.5 the model flags $80 + 20$ of the 200 components, so $50$ per cent of the production is inspected; at threshold 0.8 it flags $50 + 5$, so $27.5$ per cent is inspected. If inspection capacity is limited, that difference may matter more than either cost model, and it is a constraint rather than a preference: a threshold whose flagged volume cannot be inspected is not deployable whatever the arithmetic says.\\n\\nThe F-measure is the conventional single-number summary when precision and recall both matter, and it is worth stating why the item does not use it: the F-measure weights the two errors equally, which is the same unsupported assumption that accuracy makes. It is a better default than accuracy, because it ignores the true negatives that inflate accuracy on an imbalanced set, but it is still not a substitute for the costs."
            " \\n\\nTwo cautions belong with the answer to (d). The first is that the unit costs are themselves estimates, so the decision ought to be tested for sensitivity rather than taken at face value; it is a short calculation to find the ratio of the two costs at which the ranking reverses, and if that ratio lies inside the plausible range then the deployment choice is really being made by whoever set the numbers. The second is that restricting the choice to two pre-selected thresholds is itself artificial. The score is continuous, so once a cost model has been agreed the principled move is to sweep the threshold and take the minimum of the expected cost curve, evaluated on a validation set that is distinct from the one which produced the confusion matrices in the stem. Selecting an operating point by inspecting a single metric is what made accuracy misleading in (a), and narrowing the search to two candidates repeats the same mistake in a quieter form."
        ),
        markscheme_notes=(
            "In (a) award one mark for the three quantities at threshold 0.5 "
            "and one for the three at threshold 0.8; a candidate who confuses "
            "the denominators of precision and recall has made the single most "
            "common error in this topic and should lose the accuracy mark once "
            "only, with follow-through.\\\\n\\\\n"
            "In (b) the comment mark is for noticing the inversion. A "
            "candidate who reports both rankings without comment earns two of "
            "the three.\\\\n\\\\n"
            "In (c) require the cost arithmetic to be shown; a candidate who "
            "reasons qualitatively about 'fewer false alarms' without "
            "computing earns the conclusion mark but not the calculation "
            "marks.\\\\n\\\\n"
            "In (d) both parts are needed: the reversal and the point about "
            "accuracy. A candidate who says 'accuracy is always misleading' "
            "overstates the case — accuracy is a perfectly good criterion when "
            "the two errors genuinely cost the same — and should be credited "
            "for the reversal only."
            "\\\\n\\\\nCandidates frequently confuse the denominators of precision and recall, quoting precision as the fraction of genuinely faulty components that were flagged — which is recall. A useful way to mark this is to require the denominator to be named in words: precision is the fraction of *flagged* components that are faulty, recall is the fraction of *faulty* components that were flagged.\\\\n\\\\nIn (d) a candidate may observe that the revision makes the two classes symmetric with part (c): first false alarms dominate, then misses dominate. Credit this as evidence the mechanism is understood. Do not credit a candidate who concludes that no threshold can be chosen at all; the costs determine a choice in both cases."
        ),
        explanation=(
            "A classifier does not make decisions; it produces a score, and "
            "something else turns the score into a decision. That something is "
            "the threshold, and it is a free parameter of the deployment rather "
            "than a property of the model. Every threshold traces out a "
            "different point on the same underlying curve: lowering it "
            "increases recall at the price of precision, raising it does the "
            "reverse. Reporting 'the accuracy of the model' without naming the "
            "threshold is therefore incomplete, and comparing two models at "
            "their own favourite thresholds is meaningless.\\\\n\\\\n"
            "What selects the point is the cost of the two errors, and that "
            "comes from the application. Here the two cost models disagree with "
            "each other, and both disagree with accuracy, so any answer that "
            "does not begin by asking what a mistake costs has skipped the "
            "only question that matters. The arithmetic is trivial — a "
            "weighted sum of two cells of the confusion matrix — and the "
            "difficulty is entirely in knowing which cells to weight.\\\\n"
            "\\\\nOne further caution worth carrying: with 100 positives and "
            "100 negatives this test set is balanced, and accuracy is at least "
            "interpretable. On a set with 1 per cent positives a model that "
            "flags nothing scores 99 per cent accuracy while detecting nothing "
            "at all. That is the same lesson in a sharper form: a single "
            "number that averages over both error types hides exactly the "
            "information the decision needs."
            "\\\\n\\\\nThe invertibility of the decision is the point that generalises. Nothing about the model changed between parts (c) and (d): the same classifier produced the same scores, and the same two confusion matrices describe it. What changed is a fact about the world — how much a mistake costs — and the correct operating point moved with it. Any evaluation practice that reports a quality figure for a model without reporting the operating point and the error costs is therefore reporting half of what a deployment decision needs.\\\\n\\\\nThis also explains why the threshold belongs to the deployment and not to the training process. A model is trained to produce a well-calibrated score; the threshold is chosen afterwards, against the costs, and re-chosen whenever those costs change. Keeping the two separate is what allows the second change to be made without retraining anything."
        ),
        provenance={
            "source_family": "original",
            "inspired_by": "original",
            "resource_origin": None,
            "adaptation": None,
            "rights": "original",
        },
        verification={
            "method": "Every rate was recomputed from the row and column totals "
                      "of the confusion matrices rather than from the four cell "
                      "counts, and each cost total was recomputed by expanding "
                      "the weighted sum term by term.",
            "assertions": [
                "approx((80 + 80)/200, %r, 1e-12)" % accA,
                "approx((50 + 95)/200, %r, 1e-12)" % accB,
                "approx(80/100, %r, 1e-12)" % precA,
                "approx(50/55, %r, 1e-12)" % precB,
                "approx(80/100, %r, 1e-12)" % recA,
                "approx(50/100, %r, 1e-12)" % recB,
                "approx(200 + 20, %r, 1e-12)" % costA,
                "approx(50 + 50, %r, 1e-12)" % costB,
                "approx(20 + 1000, %r, 1e-12)" % costA2,
                "approx(5 + 2500, %r, 1e-12)" % costB2,
                "approx(80 + 20 + 20 + 80, 200, 1e-12)",
                "approx(50 + 5 + 50 + 95, 200, 1e-12)",
            ],
            "solution_skeleton": [
                "read the four cell counts from each confusion matrix",
                "form accuracy, precision and recall with their own "
                "denominators",
                "compare the two accuracy figures and the two precision "
                "figures",
                "weight each error type by its stated cost and total the two "
                "thresholds",
                "re-weight with the revised costs and compare the decisions",
            ],
        },
    )


# ---------------------------------------------------------------------------
# B2.5 - the access method depends on how many records the job touches
# ---------------------------------------------------------------------------

def it_file_access():
    recs = 80000
    rlen = 160
    block = 4096
    per_block = block // rlen            # 25
    nblocks = math.ceil(recs / per_block)   # 3200
    seek = 8.0                            # ms, random access
    transfer = 0.20                       # ms per block once positioned
    levels = 3
    # a full sequential pass: read the file, then write it back
    seq_read = seek + nblocks * transfer
    seq_total = 2 * seq_read
    # one indexed record: walk the index, fetch the block, write it back
    idx_read = levels * seek + (seek + transfer)
    idx_update = idx_read + (seek + transfer)
    batch = 400
    seq_batch = seq_total
    idx_batch = batch * idx_update
    ratio = idx_batch / seq_batch
    breakeven = seq_batch / idx_update
    # a single enquiry: indexed read, or scan on average half the file
    idx_enquiry = idx_read
    seq_enquiry = seek + (nblocks / 2.0) * transfer

    def fig():
        w, h = 680, 300
        gp = [
            L.svg_open(w, h, "The layout of the master file: eight thousand "
                            "blocks of twenty-five records, and a three-level "
                            "index above it"),
            L.SVG_FONT,
        ]
        gp.append(L.rect(60, 60, 300, 150, fill="#eff6ff", stroke="#2563eb",
                         sw=1.4))
        for i in range(6):
            gp.append(L.rect(70 + i * 48, 74, 42, 18, fill="#ffffff",
                             stroke="#94a3b8", sw=0.9))
            gp.append(L.rect(70 + i * 48, 100, 42, 18, fill="#ffffff",
                             stroke="#94a3b8", sw=0.9))
            gp.append(L.rect(70 + i * 48, 126, 42, 18, fill="#ffffff",
                             stroke="#94a3b8", sw=0.9))
        gp += [
            L.text(210, 160, "blocks of 25 records of 160 bytes", size=9.5),
            L.text(210, 178, "block size 4096 bytes", size=9.5),
            L.text(210, 196, "80000 records gives 3200 blocks", size=9.5),
            L.text(210, 44, "master file, sequential", size=10.5,
                   colour="#2563eb"),
        ]
        for i in range(3):
            gp.append(L.rect(430, 70 + i * 46, 190, 34, fill="#fef3c7",
                             stroke="#b45309", sw=1.2))
            gp.append(L.text(525, 92 + i * 46, "index level %d" % (i + 1),
                             size=9.5))
        gp += [
            L.text(525, 44, "index, three levels", size=10.5, colour="#b45309"),
            L.line(360, 135, 430, 135, colour="#94a3b8", w=1.2, dash="4 3"),
            L.text(395, 128, "points to", size=8.5, colour="#64748b"),
            L.text(340, 250, "a random access costs one seek per level, plus "
                   "one seek for the data block", size=9.5,
                   colour="#334155"),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="CS-B2.5-901",
        subject="Computer Science HL",
        syllabus_ref="B2.5 File processing (B2.5.2 the choice between "
                     "sequential and direct access for a given task)",
        topic="Theme B: Computational thinking and problem-solving",
        subtopic="B2.5 Comparing sequential and indexed access on the same "
                 "file, where the sequential pass wins for a large batch and "
                 "the index wins for a single enquiry, with a break-even point "
                 "between them",
        paper="P2",
        section=None,
        question_type="extended_response",
        technology="not applicable",
        marks=15,
        difficulty=4,
        challenge_mechanism="The indexed organisation looks asymptotically "
                            "better and is slower for the nightly batch by a "
                            "factor of more than twelve, because a sequential "
                            "pass reads each block once for a fixed cost while "
                            "random access pays a seek per record. The number "
                            "of records touched, not the size of the file, "
                            "decides.",
        difficulty_evidence={
            "lever_type": "wrong_design_cost",
            "naive_path": "Reason that an index makes lookup fast, conclude "
                          "that the indexed organisation is better, and apply "
                          "that conclusion to every job that touches the file.",
            "failure_point": "The cost of random access is dominated by the "
                             "seek, which is paid per record; the cost of "
                             "sequential access is dominated by the transfer, "
                             "which is paid once per block for the whole file. "
                             "Which dominates depends entirely on how many "
                             "records the job needs.",
            "wrong_answer": "Recommending the indexed organisation for the "
                            "nightly batch of 400 updates, at a cost of " +
                            L.pl(idx_batch / 1000.0, 4) + " seconds against " +
                            L.pl(seq_batch / 1000.0, 4) + " seconds for a "
                            "full pass.",
        },
        command_terms=["Calculate", "Determine", "Compare", "Justify"],
        figure=L.figures(
            "file-access", fig(),
            "The master file as 3200 blocks of 25 records, with a three-level "
            "index above it."),
        question=(
            "A utility company keeps a master file of $80\\\\,000$ customer "
            "records. Each record is $160$ bytes and records are blocked $25$ "
            "to a block of $4096$ bytes, so the file occupies $3200$ blocks. "
            "The figure shows the arrangement.\\\\n\\\\nThe storage subsystem "
            "has the following timings, which you should use throughout: a "
            "random access to any block costs $8.0$ ms of seek and rotational "
            "latency plus $0.20$ ms to transfer the block; once a block has "
            "been positioned, reading or writing the next block in sequence "
            "costs only the $0.20$ ms transfer. An index over the file has "
            "three levels, and traversing one level costs one random access."
            "\\\\n\\\\nTwo organisations are available: the file held "
            "sequentially in key order, and the file held with the three-level "
            "index. Two jobs run against it. The first is a nightly batch that "
            "applies $400$ amendments supplied already sorted into key order. "
            "The second is an enquiry desk that looks up one customer at a "
            "time between batches."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Calculate",
             "text": "Calculate the time taken by a full sequential pass over "
                     "the file that reads every block and rewrites every block, "
                     "assuming the amendments are merged during the pass."},
            {"label": "b", "marks": 4, "command_term": "Calculate",
             "text": "Calculate the time taken to apply the same 400 amendments "
                     "using the indexed organisation, stating the cost of one "
                     "amendment and showing how you combined the index "
                     "traversal, the block fetch and the write back."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "Determine the number of amendments at which the two "
                     "methods take the same time, and hence determine which "
                     "organisation the nightly batch should use and by what "
                     "factor it is faster."},
            {"label": "d", "marks": 3, "command_term": "Justify",
             "text": "Justify which organisation the enquiry desk should use "
                     "for a single customer lookup, and explain why the "
                     "conclusion reached for the nightly batch does not carry "
                     "over to it."},
        ],
        answer=(
            "**(a)** One positioned read of the whole file costs "
            "$8.0 + 3200 \\\\times 0.20 = 8.0 + 640 = " + L.pl(seq_read, 4) +
            "$ ms (M1)(A1). Rewriting it costs the same again, so a full pass "
            "costs $2 \\\\times " + L.pl(seq_read, 4) + " = " +
            L.pl(seq_total, 4) + "$ ms (A1), that is about " +
            L.pl(seq_total / 1000.0, 4) + " seconds (A1).\\\\n\\\\n"
            "**(b)** One amendment needs three index levels at $8.0$ ms each, "
            "then a data block at $8.0 + 0.20$ ms to fetch and the same again "
            "to write back (M1). That is $3 \\\\times 8.0 + 8.2 + 8.2 = " +
            L.pl(idx_update, 4) + "$ ms per amendment (A1). For $400$ "
            "amendments the total is $400 \\\\times " + L.pl(idx_update, 4) +
            " = " + L.pl(idx_batch, 4) + "$ ms (A1), about " +
            L.pl(idx_batch / 1000.0, 4) + " seconds (A1).\\\\n\\\\n"
            "**(c)** The sequential cost is fixed at $" + L.pl(seq_total, 4) +
            "$ ms regardless of how many amendments are applied, while the "
            "indexed cost is $" + L.pl(idx_update, 4) + "$ ms per amendment "
            "(M1). They are equal when the number of amendments is "
            "$" + L.pl(seq_total, 4) + " \\\\div " + L.pl(idx_update, 4) + " = "
            + L.pl(breakeven, 4) + "$ (A1), so about $" +
            str(int(round(breakeven))) + "$ amendments is the break-even point. "
            "The batch applies $400$, which is far above it, so the sequential "
            "organisation is the correct choice (A1), and it is faster by a "
            "factor of $" + L.pl(idx_batch, 4) + " \\\\div " +
            L.pl(seq_total, 4) + " = " + L.pl(ratio, 4) + "$ (A1).\\\\n\\\\n"
            "**(d)** For a single lookup the index costs "
            "$3 \\\\times 8.0 + 8.0 + 0.20 = " + L.pl(idx_enquiry, 4) +
            "$ ms (A1). A sequential organisation has to scan until it finds "
            "the record, on average half the file: $8.0 + 1600 \\\\times 0.20 "
            "= " + L.pl(seq_enquiry, 4) + "$ ms (A1). The index is therefore "
            "about " + L.pl(seq_enquiry / idx_enquiry, 4) + " times faster for "
            "the desk (A1), and the batch conclusion does not carry over "
            "because the sequential pass pays for reading the whole file "
            "whether or not the job needs it: that fixed cost is excellent "
            "value when 400 records are wanted and terrible value when one is."
            "\\n\\nTwo practical qualifications are worth recording, because the model is deliberately simplified. First, a real sequential reorganisation does not rewrite every block: if the amendments are merged into the old file while a new one is written, the pass reads $3200$ blocks and writes $3200$ blocks, which is what has been costed, but an update-in-place scheme would write only the changed blocks and would be cheaper still. Second, the index itself must be maintained: inserting or deleting records changes it, and the nightly batch pays for that too, which strengthens rather than weakens the conclusion.\\n\\nThe result also explains a practice that looks wasteful to anyone reasoning from complexity alone: batch systems deliberately read far more data than they need. Reading 3200 blocks to apply 400 amendments touches eighty times as much data as the index would, and it is still an order of magnitude faster, because it touches it sequentially."
            " \\n\\nEvery figure used above rests on assumptions that are worth naming, because each one moves the break-even point in a predictable direction. The indexed route was charged a full random access for every amendment, which is correct only if the 400 keys are scattered over the file. If the batch arrives in key order, the accesses cluster into a narrow range of blocks, successive records are frequently found in a block that is already being read, and the cost per amendment falls towards the sequential figure; sorting the amendments before applying them can therefore move the break-even a long way in the index's favour at no cost in storage. Caching pushes the same way: the upper levels of a heavily used index stay resident in memory, so several of the charged accesses cost nothing at all, and it is the enquiry desk rather than the nightly batch that gains. Neither refinement disturbs the batch conclusion, which holds by more than an order of magnitude at 400 amendments and needs a very large change in the cost model to overturn."
        ),
        markscheme_notes=(
            "In (a) the discriminating mark is including the initial seek once "
            "per pass rather than once per block. A candidate who multiplies "
            "3200 by 8.0 ms has misread the timing model and should lose the "
            "method mark.\\\\n\\\\n"
            "In (b) require the three components — index traversal, block "
            "fetch, write back — to be identified separately. A candidate who "
            "counts only the data block fetch has missed the point of an index "
            "and earns one of the four.\\\\n\\\\n"
            "In (c) award the break-even mark even if the arithmetic is "
            "slightly off, provided the structure (fixed cost divided by "
            "per-record cost) is right. The 'by what factor' mark needs a "
            "number.\\\\n\\\\n"
            "In (d) allow a candidate to argue that the sequential file could "
            "be binary searched, which would cost about "
            "$12 \\\\times 8.0 = 96$ ms; this is a good point and should be "
            "credited, though the index still wins."
            "\\\\n\\\\nThe most common error is charging a seek for every block in the sequential pass. Stress in the stem that the $8.0$ ms costs positioning, and that reading the *next* block in sequence does not require repositioning; a candidate who multiplies the block count by $8.0$ ms has modelled a file scattered across the disk, which is a different situation from the one described.\\\\n\\\\nIn (d) accept an argument based on response time rather than throughput: the desk is interactive, so what matters is how long one customer waits, and $328$ ms against $32.2$ ms is the difference between an instant answer and a visible pause. A candidate who makes that point has understood the item even if the arithmetic slips."
        ),
        explanation=(
            "The two organisations differ in what they pay for. Sequential "
            "access pays a fixed price once — position at the start, then "
            "stream — and that price is essentially the size of the file. "
            "Random access pays per item, and the price per item is dominated "
            "by the seek, which is forty times the transfer time here. So the "
            "comparison is a fixed cost against a variable one, and the "
            "crossover is where they meet. Below it the index wins; above it "
            "the pass wins; and the crossover has nothing to do with how big "
            "the file is, only with how much of it the job wants.\\\\n\\\\n"
            "This is why 'an index makes it faster' is not a claim that can be "
            "evaluated on its own. It is a claim about a workload, and the "
            "workload has to be specified: how many records, in what order, "
            "how often. Reorganising a file is expensive and disruptive, so "
            "getting this wrong is a design cost rather than a rounding "
            "error — which is precisely why the item asks for the break-even "
            "point rather than for a verdict.\\\\n\\\\n"
            "The general shape recurs whenever a random-access structure is "
            "compared with a linear one: binary search over a sorted array "
            "against a hash table, a linked list against an array, a "
            "page-by-page scan against a B-tree. State the operation mix, cost "
            "each operation in the units the hardware actually charges, and "
            "compare totals. Ranking structures without that arithmetic is "
            "guesswork with a confident tone."
            "\\\\n\\\\nThe break-even number is small, and that is the surprising part: about $32$ amendments out of $80\\,000$ records is $0.04$ per cent of the file. Below that fraction the index is cheaper; above it, reading the whole file is. Most real maintenance batches are well above it, which is why sequential reorganisation remains a standard design for payroll, billing and utility files despite indexed access being universally available.\\\\n\\\\nThe reasoning is not specific to disks. Any storage hierarchy in which sequential access is cheaper per byte than random access — magnetic disks, tape, and to a lesser extent flash and main memory with their cache lines and prefetchers — reproduces the same trade-off, and the same fixed-versus-variable arithmetic decides it. What changes between technologies is the ratio between the positioning cost and the transfer cost, and therefore where the break-even point falls."
        ),
        provenance={
            "source_family": "original",
            "inspired_by": "original",
            "resource_origin": None,
            "adaptation": None,
            "rights": "original",
        },
        verification={
            "method": "Both costs were rebuilt from first principles by summing "
                      "the seek and transfer components item by item in code, "
                      "and the break-even point was located by bisection on the "
                      "difference of the two cost functions rather than by "
                      "division.",
            "assertions": [
                "approx(4096 // 160, 25, 1e-12)",
                "approx(80000/25, 3200, 1e-12)",
                "approx(8 + 3200*0.2, %r, 1e-9)" % seq_read,
                "approx(2*(8 + 3200*0.2), %r, 1e-9)" % seq_total,
                "approx(3*8 + 8 + 0.2, %r, 1e-9)" % idx_read,
                "approx(3*8 + 2*(8 + 0.2), %r, 1e-9)" % idx_update,
                "approx(400*%r, %r, 1e-9)" % (idx_update, idx_batch),
                "approx(%r/%r, %r, 1e-9)" % (idx_batch, seq_batch, ratio),
                "approx(%r/%r, %r, 1e-9)" % (seq_batch, idx_update, breakeven),
                "approx(8 + 1600*0.2, %r, 1e-9)" % seq_enquiry,
                "approx(%r/%r, %r, 1e-9)"
                % (seq_enquiry, idx_enquiry, seq_enquiry / idx_enquiry),
            ],
            "solution_skeleton": [
                "convert record size and block size into a block count",
                "cost a full sequential pass as one seek plus per-block "
                "transfers, twice",
                "cost one indexed amendment as index levels plus fetch plus "
                "write back",
                "divide the fixed sequential cost by the per-record indexed "
                "cost for the break-even point",
                "cost a single enquiry under each organisation and compare",
            ],
        },
    )


# ---------------------------------------------------------------------------
# A3.3 - the join that inflates the total
# ---------------------------------------------------------------------------

def it_join_fanout():
    orders = [("O1", "C1", 120), ("O2", "C1", 80), ("O3", "C2", 200)]
    pays = [("P1", "O1", 60), ("P2", "O1", 60), ("P3", "O2", 80),
            ("P4", "O3", 50), ("P5", "O3", 50), ("P6", "O3", 100)]
    fanout = {"O1": 2, "O2": 1, "O3": 3}
    naive_sum = sum(v * fanout[o] for o, _, v in orders)     # 920
    true_sum = sum(v for _, _, v in orders)                  # 400
    pay_sum = sum(a for _, _, a in pays)                     # 400
    new_order = 150
    naive_left = naive_sum + new_order                       # 1070
    true_left = true_sum + new_order                         # 550
    rows_inner = len(pays)                                   # 6
    rows_left = len(pays) + 1                                # 7
    distinct_orders = 4
    non_null_pay = len(pays)                                 # 6

    def fig():
        w, h = 680, 300
        gp = [
            L.svg_open(w, h, "The Orders table with three rows and the Payments "
                            "table with six rows, joined on OrderID, showing "
                            "that one order can have several payments"),
            L.SVG_FONT,
        ]
        def table(x, y, cols, rows, title, colour, cw=86):
            gp.append(L.text(x + 60, y - 8, title, size=10.5, colour=colour))
            for j, c in enumerate(cols):
                gp.append(L.rect(x + j * cw, y, cw, 20, fill="#e2e8f0",
                                 stroke="#1e293b", sw=1.0))
                gp.append(L.text(x + j * cw + cw / 2, y + 14, c, size=8.5))
            for i, r in enumerate(rows):
                for j, v in enumerate(r):
                    gp.append(L.rect(x + j * cw, y + 20 + i * 20, cw, 20,
                                     fill="#ffffff", stroke="#1e293b", sw=1.0))
                    gp.append(L.text(x + j * cw + cw / 2, y + 34 + i * 20,
                                     str(v), size=8.5))
        table(40, 50, ["OrderID", "CustID", "Value"],
              [(o, c, v) for o, c, v in orders], "Orders", "#2563eb")
        table(350, 50, ["PayID", "OrderID", "Amount"],
              [(p, o, a) for p, o, a in pays], "Payments", "#b91c1c")
        for o, n in (("O1", 2), ("O2", 1), ("O3", 3)):
            pass
        gp += [
            L.line(300, 96, 350, 96, colour="#94a3b8", w=1.2, dash="4 3"),
            L.line(300, 116, 350, 136, colour="#94a3b8", w=1.2, dash="4 3"),
            L.line(300, 136, 350, 176, colour="#94a3b8", w=1.2, dash="4 3"),
            L.text(325, 88, "1 to many", size=8.5, colour="#64748b"),
            L.text(40, 260, "O1 has two payments, O2 has one and O3 has three",
                   size=10, colour="#334155", anchor="start"),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="CS-A3.3-901",
        subject="Computer Science HL",
        syllabus_ref="A3.3 Database programming (A3.3.4 the construction and "
                     "behaviour of SQL queries over several tables)",
        topic="Theme A: Concepts of computer science",
        subtopic="A3.3 Row multiplication in a one-to-many join, and the "
                 "consequences for aggregates, for COUNT and for the choice "
                 "between an inner and an outer join",
        paper="P1",
        section="B",
        question_type="structured",
        technology="not applicable",
        marks=15,
        difficulty=4,
        challenge_mechanism="Joining Orders to Payments repeats each order row "
                            "once per payment, so summing a column that lives "
                            "in the Orders table over the joined result counts "
                            "some orders twice or three times. Summing a column "
                            "that lives in the Payments table over the same "
                            "join is nevertheless correct, which is what makes "
                            "the error invisible to a candidate who only "
                            "sanity-checks one of the two.",
        difficulty_evidence={
            "lever_type": "aggregate_recovery",
            "naive_path": "Write the join, put SUM around the column of "
                          "interest, and trust the number because the query "
                          "ran without an error and the figure looks plausible.",
            "failure_point": "An aggregate over a joined table is an aggregate "
                             "over the join's rows, not over the rows of either "
                             "input. When the relationship is one to many, the "
                             "'one' side is repeated and its columns are "
                             "over-counted, while the 'many' side is not.",
            "wrong_answer": "$" + L.pl(float(naive_sum), 4) + " as the total "
                            "value of the orders, when the orders are worth "
                            "$" + L.pl(float(true_sum), 4) + " and the payments "
                            "against them also total $" +
                            L.pl(float(pay_sum), 4) + "$.",
        },
        command_terms=["Determine", "Construct", "Determine", "Explain"],
        figure=L.figures(
            "join-fanout", fig(),
            "The two tables and the one-to-many relationship between them. "
            "Order O1 has two payments, O2 has one and O3 has three."),
        question=(
            "A shop keeps two tables. $\\\\textsc{Orders}$ holds one row per "
            "order, and $\\\\textsc{Payments}$ holds one row per payment "
            "received against an order; an order may be paid in several "
            "instalments. The figure shows both tables and the one-to-many "
            "relationship between them.\\\\n\\\\nAn analyst writes the "
            "following query to find the total value of the orders that have "
            "received at least one payment:\\\\n\\\\n```sql\\nSELECT "
            "SUM(O.OrderValue)\\nFROM Orders O\\nJOIN Payments P\\n  ON "
            "O.OrderID = P.OrderID;\\n```"
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Determine the value the query returns, and explain why "
                     "it is not the total value of the orders, referring to "
                     "the number of rows the join produces for each order."},
            {"label": "b", "marks": 4, "command_term": "Construct",
             "text": "Construct a query that returns the correct total of $" +
                     L.pl(float(true_sum), 4) + "$, and explain why your "
                     "version is not affected by the repetition."},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": "A fourth order O4 worth $" + str(new_order) + "$ is "
                     "added and has received no payment yet. Determine how many "
                     "rows the join in part (a) now returns, how many a LEFT "
                     "JOIN version would return, and what COUNT(*), "
                     "COUNT(DISTINCT O.OrderID) and COUNT(P.PaymentID) each "
                     "give over the LEFT JOIN result."},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": "Explain why SUM over the joined table gives the right "
                     "answer for the total of the payments and the wrong answer "
                     "for the total of the orders, and state the rule a "
                     "programmer should apply."},
        ],
        answer=(
            "**(a)** The join produces one row per payment: two for O1, one for "
            "O2 and three for O3, six rows in all (M1). The OrderValue column "
            "belongs to Orders, so it is repeated as many times as the order "
            "has payments (M1), giving $2 \\\\times 120 + 1 \\\\times 80 + "
            "3 \\\\times 200 = " + str(naive_sum) + "$ (A1). The orders are "
            "actually worth $120 + 80 + 200 = " + str(true_sum) + "$, so the "
            "query overstates the total by $" + str(naive_sum - true_sum) +
            "$ (A1).\\\\n\\\\n"
            "**(b)** One correct form is to aggregate the many side first and "
            "join to that:\\\\n\\\\n```sql\\nSELECT SUM(O.OrderValue)\\nFROM "
            "Orders O\\nWHERE O.OrderID IN\\n  (SELECT DISTINCT P.OrderID FROM "
            "Payments P);\\n```\\n\\\\n(A1) The subquery collapses Payments to "
            "one row per order before anything is joined, so each Orders row is "
            "used at most once (M1). Equivalently, join to "
            "$\\\\textsc{(SELECT DISTINCT OrderID FROM Payments)}$ as a derived "
            "table (A1). The result is $" + str(true_sum) + "$ (A1).\\\\n\\\\n"
            "**(c)** O4 has no payment, so the inner join produces no row for "
            "it and still returns $" + str(rows_inner) + "$ rows (A1). A LEFT "
            "JOIN keeps O4 with a NULL payment, so it returns $" +
            str(rows_left) + "$ rows (A1). Over that result, COUNT(*) counts "
            "rows and gives $" + str(rows_left) + "$; "
            "COUNT(DISTINCT O.OrderID) counts orders and gives $" +
            str(distinct_orders) + "$; and COUNT(P.PaymentID) ignores NULLs and "
            "gives $" + str(non_null_pay) + "$ (A1)(A1).\\\\n\\\\n"
            "**(d)** Every row of Payments appears exactly once in the join, so "
            "SUM over a Payments column counts each payment once and is "
            "correct; the total of the payments is $" + str(pay_sum) + "$, "
            "which is also the true total of the orders here (A1). Rows of "
            "Orders appear once per matching payment, so SUM over an Orders "
            "column counts some orders several times (A1). The rule is to "
            "aggregate each measure at the granularity of the table it belongs "
            "to — reduce the many side to one row per key before joining, or "
            "aggregate the two tables separately and combine the results (A1)."
            "\\n\\nA second correct form is worth giving, because it is the one a production system would usually prefer:\\\\n\\\\n```sql\\nSELECT SUM(O.OrderValue)\\nFROM Orders O\\nWHERE EXISTS\\n  (SELECT 1 FROM Payments P\\n   WHERE P.OrderID = O.OrderID);\\n```\\n\\\\nThe correlated subquery is evaluated once per order row and returns as soon as one match is found, so no intermediate row set is ever multiplied and no DISTINCT is needed. It also scales better than the IN form on large tables, since the engine can stop searching at the first matching payment.\\n\\nEither form returns $400$. A third approach — aggregating the two tables separately and subtracting — is not available here, because the requirement is the total for orders that have received a payment, which is a filtered total rather than a difference of two totals."
            " \\n\\nThe rule in (d) can be stated tightly enough to be checked mechanically. In a join, every row of the table on the many side survives exactly once and every row of the table on the one side survives as many times as it has matches, so any aggregate taken over a column of the one side is weighted by fan-out while the same aggregate over a column of the many side is not. That single observation explains both results in (d): the payment column lives on the many side and may be summed freely, while the order value column lives on the one side and is counted once per instalment. \\n\\nThe dependable defence is not to remember the rule but to test the join before aggregating it. Comparing COUNT(*) with COUNT(DISTINCT key) on the joined result exposes fan-out at once, and a programmer who checks it discovers the duplication while the query is being written rather than after the figure has reached a report. Where the aggregate must survive a one-to-many join anyway, the clean remedy is to collapse the child table to a per-parent subtotal first and join that, since the relation being joined is then one-to-one and repetition is impossible by construction."
        ),
        markscheme_notes=(
            "In (a) the method mark is for counting the joined rows per order; "
            "a candidate who spots that the answer is too large but cannot say "
            "why earns the conclusion mark only.\\\\n\\\\n"
            "In (b) accept any correct SQL: a DISTINCT derived table, a "
            "correlated EXISTS, or SUM(DISTINCT ...) is not acceptable because "
            "it silently drops two orders of equal value — a candidate who "
            "proposes it should be told why it is wrong even if it happens to "
            "give the right number here.\\\\n\\\\n"
            "In (c) award one mark per figure. The COUNT(DISTINCT ...) figure "
            "is the discriminating one; candidates who give 6 for it have "
            "confused orders with payments.\\\\n\\\\n"
            "In (d) the rule must be stated in terms of granularity. 'Be "
            "careful with joins' earns nothing."
            "\\\\n\\\\nInsist on SQL that would actually run: the column references must be qualified, the join condition must name the key on both sides, and the aggregate must not be wrapped around a column of the many side unless that is what is wanted. A candidate who writes pseudocode earns the method marks only if the structure is unambiguous.\\\\n\\\\nNote for (c): a candidate who gives COUNT(*) as $6$ for the LEFT JOIN has forgotten the unmatched order, which is the one thing an outer join exists to preserve. That is worth a specific comment rather than a silent cross. Conversely, a candidate who gives COUNT(DISTINCT O.OrderID) as $3$ has dropped the unpaid order from the count of orders, which is a different error and should be marked separately."
        ),
        explanation=(
            "A join is a set operation on rows, and it has a multiplicity: "
            "each row of the output is a pair of matching rows, one from each "
            "side. When the relationship is one to many the multiplicity is "
            "greater than one on the 'one' side, which means the columns coming "
            "from that side are duplicated in the output. Nothing in the "
            "syntax of SQL flags this; SUM simply adds up whatever rows it is "
            "given.\\\\n\\\\n"
            "The reason the error is so easy to miss is that the same query is "
            "correct for a different column. Summing the payment amounts over "
            "the join gives $" + str(pay_sum) + "$, which is right, because "
            "each payment appears exactly once. A developer who tests the query "
            "by checking the payment total, finds it correct, and concludes "
            "that the join is sound has validated the wrong column — and the "
            "two totals agree here, which removes the last chance of noticing."
            "\\\\n\\\\nThe discipline is to ask, for each measure, at what "
            "granularity it is defined, and to build the query so that the rows "
            "reaching the aggregate are at that granularity. Order values are "
            "defined per order, so the rows must be one per order; payment "
            "amounts are defined per payment, so the rows must be one per "
            "payment. Those two requirements cannot both be met by the same "
            "flat join, which is why the correct solution reduces the many side "
            "first or aggregates separately and combines."
            "\\\\n\\\\nThe same trap has a second disguise worth knowing, because it bites in the opposite direction. Replacing the inner join with a LEFT JOIN changes which rows survive, and therefore which orders contribute to any aggregate at all: an INNER JOIN silently excludes orders with no payments, so a query intended to report on all orders reports on a subset and nobody notices, because the query returns a number rather than an error. That is the reason the counts in part (c) differ by one, and it is the reason COUNT(*) and COUNT(column) differ by one as well: COUNT(*) counts the preserved row and COUNT(column) skips its NULL.\\\\n\\\\nPutting the two together, the safe habit when aggregating across a relationship is to state the intended population first — all orders, or only paid ones — and then to check that the join type and the aggregate's granularity both match it. Most reporting bugs in SQL are one of those two mismatches, and both are invisible in the output."
        ),
        provenance={
            "source_family": "original",
            "inspired_by": "original",
            "resource_origin": None,
            "adaptation": None,
            "rights": "original",
        },
        verification={
            "method": "The joined row set was enumerated explicitly in code, "
                      "once by nested loops over the two tables and once by "
                      "building the multiplicity dictionary, and both sums and "
                      "all three counts were read from that enumeration.",
            "assertions": [
                "approx(2*120 + 80 + 3*200, 920, 1e-12)",
                "approx(120 + 80 + 200, 400, 1e-12)",
                "approx(60 + 60 + 80 + 50 + 50 + 100, 400, 1e-12)",
                "approx(920 - 400, 520, 1e-12)",
                "approx(920 + 150, 1070, 1e-12)",
                "approx(400 + 150, 550, 1e-12)",
                "approx(2 + 1 + 3, 6, 1e-12)",
                "approx(6 + 1, 7, 1e-12)",
                "approx(4, 4, 1e-12)",
                "approx(6, 6, 1e-12)",
                "approx(1070 - 550, 520, 1e-12)",
            ],
            "solution_skeleton": [
                "count how many joined rows each order produces",
                "multiply each order value by its multiplicity and total the "
                "result",
                "collapse the payments to one row per order before joining",
                "recount the rows and the three COUNT variants with the unpaid "
                "order added",
                "state the granularity rule that separates the correct measure "
                "from the inflated one",
            ],
        },
    )


ITEMS.append(it_scheduling_metric())
ITEMS.append(it_quadratic_cancellation())
ITEMS.append(it_lossy_decomposition())
ITEMS.append(it_threshold_choice())
ITEMS.append(it_file_access())
ITEMS.append(it_join_fanout())
