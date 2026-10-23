"""Batch 42, computer science wave, part two: mutating a collection while
iterating it, and the deadlock resource bound.

Continues tools/batch42/cs_e.py.
"""

import lib as L
from lib import build, figures, prov

D = "2026-10-06"


# --------------------------------------------------------------- item 3
def it_iterate_mutate():
    """Forward iteration with deletion: the index shift skips elements.
    Lever: seeded_anomaly -- the defect is invisible on the data the
    developer tests with and appears only on adjacent matches."""
    data = [5, 5, 3, 5, 5, 7, 5, 5, 9, 11]
    target = 5
    # forward, incrementing after a deletion -- the defect
    fwd = list(data)
    i = 0
    removed = 0
    while i < len(fwd):
        if fwd[i] == target:
            del fwd[i]
            removed += 1
        i += 1
    # backward, decrementing after a deletion -- correct
    bwd = list(data)
    j = len(bwd) - 1
    removed_b = 0
    while j >= 0:
        if bwd[j] == target:
            del bwd[j]
            removed_b += 1
        j -= 1
    assert fwd == [5, 3, 5, 7, 5, 9, 11]
    assert removed == 3
    assert bwd == [3, 7, 9, 11]
    assert removed_b == 6
    assert sum(data) == 60
    assert sum(bwd) == 30
    assert sum(fwd) == 45

    W, H = 470, 250
    svg = [L.svg_open(W, H,
                      "Two rows of ten boxes holding the values 5, 5, 3, 5, "
                      "5, 7, 5, 5, 9, 11. In the lower row three boxes have "
                      "been marked as skipped, with an arrow showing the "
                      "index moving past them."),
           L.SVG_FONT]
    svg.append(L.text(20, 24, "original, indices 0 to 9", size=10.5,
                      colour="#334155", anchor="start"))
    for n, v in enumerate(data):
        x = 20 + n * 44
        svg.append(L.rect(x, 34, 40, 34, fill="#f8fafc", stroke="#64748b"))
        svg.append(L.text(x + 20, 56, str(v), size=12, colour="#334155"))
        svg.append(L.text(x + 20, 80, str(n), size=9, colour="#94a3b8"))
    svg.append(L.text(20, 112, "after the forward loop, three 5s remain",
                      size=10.5, colour="#b91c1c", anchor="start"))
    for n, v in enumerate(fwd):
        x = 20 + n * 44
        fill = "#fef2f2" if v == target else "#f0fdf4"
        stroke = "#dc2626" if v == target else "#16a34a"
        svg.append(L.rect(x, 122, 40, 34, fill=fill, stroke=stroke))
        svg.append(L.text(x + 20, 144, str(v), size=12,
                          colour="#b91c1c" if v == target else "#166534"))
        if v == target:
            svg.append(L.text(x + 20, 166, "survivor", size=8.5,
                              colour="#b91c1c"))
    svg.append(L.line(20, 186, 240, 186, colour="#cbd5e1", w=1.0))
    svg.append(L.text(20, 208, "the index advances past the element that "
                      "shifted into the vacated slot", size=10, colour="#475569",
                      anchor="start"))
    svg.append('<polygon points="86,196 78,190 78,202" fill="#dc2626"/>')
    svg.append(L.text(132, 212, "index jumps 0 to 1 while the second 5 "
                      "moves into slot 0", size=10, colour="#b91c1c",
                      anchor="start"))
    svg.append(L.text(20, 236, "the backward loop leaves 3, 7, 9, 11",
                      size=10, colour="#166534", anchor="start"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The same list before and after the defective forward "
                  "loop. The elements that survive are exactly the ones that "
                  "shifted into a position the loop had already passed.")

    return build(
        id="CS-B2.3-901",
        subject="Computer Science HL",
        paper="P1",
        section="B",
        technology="permitted",
        question_type="structured",
        syllabus_ref=("B2.3 Programming constructs (iteration over a "
                      "collection, and the effect of modifying the "
                      "collection being iterated over)"),
        topic="Theme B: Computational thinking and problem-solving",
        subtopic=("A forward iteration that deletes matching elements skips "
                  "the element that shifts into the vacated position, so "
                  "adjacent matches survive"),
        marks=14,
        difficulty=4,
        command_terms=["Describe", "Determine", "Construct", "Explain"],
        tags=["iteration", "mutation", "index shift", "off-by-one",
              "collection", "defect"],
        figure=fig,
        challenge_mechanism=(
            "The loop is correct on any list with no two matching elements "
            "adjacent, which is what the developer's test data looked like. "
            "The defect appears only when two targets are neighbours, and "
            "then it removes exactly one of each run rather than all of it. "
            "The candidate has to trace the index rather than the values, "
            "and the item supplies the list precisely so that the trace is "
            "short enough to do by hand and long enough that guessing the "
            "answer is unreliable."),
        question=(
            "A program stores the list\n\n"
            "$$[5, 5, 3, 5, 5, 7, 5, 5, 9, 11]$$\n\n"
            "and is required to remove every element equal to $5$, leaving "
            "the other elements in their original order.\n\n"
            "A developer writes the following loop, where `delete` removes "
            "the element at the given index and shifts every later element "
            "one place to the left, and `length` is evaluated afresh each "
            "time it is called:\n\n"
            "```\ni = 0\nwhile i is less than length(list) do\n"
            "    if list[i] equals 5 then\n"
            "        delete(list, i)\n"
            "    end if\n"
            "    i = i + 1\nend while\n"
            "```\n\n"
            "The figure shows the list before the loop and the list after it."),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Describe",
             "text": ("Describe the execution of the loop on the given "
                      "list. State the contents of the list when the loop "
                      "terminates, the number of elements deleted, and the "
                      "number of elements equal to $5$ that remain.")},
            {"label": "b", "marks": 3, "command_term": "Determine",
             "text": ("Determine the sum of the elements of the list after "
                      "the loop, and compare it with the sum the "
                      "specification requires.")},
            {"label": "c", "marks": 4, "command_term": "Construct",
             "text": ("Construct a corrected version of the loop that "
                      "iterates from the last index down to the first, and "
                      "trace it on the same list to show that it meets the "
                      "specification.")},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": ("Explain why the defect does not appear on a list in "
                      "which no two elements equal to $5$ are adjacent, and "
                      "state the property of the test data that allowed the "
                      "defect to pass unnoticed.")},
        ],
        answer=(
            "**Part (a).** The index advances after every iteration, "
            "including the iterations that delete. Tracing:\n\n"
            "| i | list before | action | list after |\n"
            "|---|---|---|---|\n"
            "| 0 | 5 5 3 5 5 7 5 5 9 11 | delete at 0 | 5 3 5 5 7 5 5 9 11 |\n"
            "| 1 | 5 3 5 5 7 5 5 9 11 | no match | unchanged |\n"
            "| 2 | 5 3 5 5 7 5 5 9 11 | delete at 2 | 5 3 5 7 5 5 9 11 |\n"
            "| 3 | 5 3 5 7 5 5 9 11 | no match | unchanged |\n"
            "| 4 | 5 3 5 7 5 5 9 11 | delete at 4 | 5 3 5 7 5 9 11 |\n"
            "| 5, 6 | 5 3 5 7 5 9 11 | no match | unchanged |\n\n"
            "The loop terminates with the list $[5, 3, 5, 7, 5, 9, 11]$ "
            "**(M1)**, three elements deleted **(A1)** and three elements "
            "equal to $5$ remaining **(A1)**. The specification requires "
            "six deletions and none remaining, so the loop fails **(A1)**.\n\n"
            "**Part (b).** The sum after the loop is $5 + 3 + 5 + 7 + 5 + 9 "
            "+ 11 = 45$ **(M1)**. The specification requires the sum of the "
            "elements that are not $5$, which is $3 + 7 + 9 + 11 = 30$ "
            "**(A1)**, so the result is too large by $15$ **(A1)**.\n\n"
            "**Part (c).** Iterating downwards removes the dependency on the "
            "shift:\n\n"
            "```\ni = length(list) - 1\n"
            "while i is greater than or equal to 0 do\n"
            "    if list[i] equals 5 then\n"
            "        delete(list, i)\n"
            "    end if\n"
            "    i = i - 1\nend while\n"
            "```\n\n"
            "Deleting at index $i$ shifts only elements after $i$, and those "
            "have already been visited **(M1)**. Tracing on the same list: "
            "indices 9 and 8 do not match, index 7 deletes leaving "
            "$[5, 5, 3, 5, 5, 7, 5, 9, 11]$, index 6 deletes leaving "
            "$[5, 5, 3, 5, 5, 7, 9, 11]$, index 5 does not match, index 4 "
            "deletes leaving $[5, 5, 3, 5, 7, 9, 11]$, index 3 deletes "
            "leaving $[5, 5, 3, 7, 9, 11]$, index 2 does not match, index 1 "
            "deletes leaving $[5, 3, 7, 9, 11]$ and index 0 deletes leaving "
            "$[3, 7, 9, 11]$ **(A1)**. Six deletions, no $5$ remaining, sum "
            "$30$ **(A1)**.\n\n"
            "**Part (d).** When no two matching elements are adjacent, the "
            "element that shifts into the vacated position never matches, so "
            "skipping it costs nothing **(M1)**. The property of the test "
            "data is that it contained no run of two or more matching "
            "elements, which is precisely the input class that exercises the "
            "defect **(A1)**. The test data was not wrong, it was "
            "unrepresentative: it covered the case the developer thought "
            "about and not the case the code depends on **(A1)**.\n\n"
            "A second observation is worth making about the shape of the "
            "defect. The loop deletes exactly one element from each run of "
            "matching elements, so the number that survives is the number of "
            "runs rather than the number of matches. In this list there are "
            "three runs of two, and three elements survive; had the list "
            "contained a run of four, one element would have survived from "
            "that run as well. That regularity is a useful diagnostic, "
            "because it means a candidate who suspects the defect can "
            "predict the output from the run structure of the input without "
            "tracing the loop at all, and can then use the trace to confirm "
            "the prediction."),
        markscheme_notes=(
            "**(a)** (M1) for the final list; (A1) for three deletions; (A1) "
            "for three remaining; (A1) for stating that the specification "
            "requires six and none. Award the trace marks on the basis of "
            "the final state and the counts, not on the completeness of the "
            "table. A candidate who produces $[3, 5, 7, 5, 9, 11]$ has "
            "made a different indexing error and should be marked on their "
            "own trace.\n\n"
            "**(b)** (M1) for $45$; (A1) for $30$; (A1) for the difference "
            "of $15$. Accept an answer that gives the two sums without the "
            "difference.\n\n"
            "**(c)** (M1) for the corrected loop structure, including "
            "starting at the last index and decrementing; (A1) for the trace "
            "ending at $[3, 7, 9, 11]$; (A1) for the counts and the sum. "
            "Accept an alternative correct construction, such as building a "
            "new list of the elements to keep, provided it is traced "
            "correctly. Do not accept a loop that deletes and then does not "
            "change the index, without the downward iteration, unless the "
            "candidate explains why that also works.\n\n"
            "**(d)** (M1) for the adjacency observation; (A1) for naming the "
            "absence of runs in the test data; (A1) for the comment on "
            "representativeness. A candidate who says only that the test "
            "data was too small earns the first mark.\n\n"
            "Accept a corrected loop written in any of the three "
            "standard idioms: iterating downwards by index, building a "
            "new list of the elements to keep, or deleting and not "
            "advancing the index. The third is correct only if the "
            "candidate states that the index is deliberately left "
            "unchanged after a deletion, and a candidate who writes it "
            "without that explanation should be asked what happens to "
            "the element that shifts into the vacated position."),
        explanation=(
            "The defect is a single line: `i = i + 1` executes on every "
            "iteration, including the ones that delete. Deleting at index "
            "$i$ moves the element that was at $i+1$ into position $i$, and "
            "then the increment moves the loop's attention to $i+1$, which "
            "now holds what used to be at $i+2$. The element that moved into "
            "the vacated slot is never examined.\n\n"
            "That is invisible unless two matching elements are adjacent. "
            "With the list $[5, 3, 5, 7, 5, 9]$ the loop deletes at index 0, "
            "moves to index 1 which now holds $3$, and never revisits the "
            "$5$ that shifted into index 0. The result happens to be correct "
            "anyway, because the shifted element did not match. The defect "
            "only produces a wrong answer when the shifted element does "
            "match, and in this list that happens three times, at the three "
            "runs of two $5$s, which is why three survive.\n\n"
            "Iterating downwards fixes it because deletion shifts elements "
            "to the left, and everything to the left of the deletion point "
            "keeps its index. When the loop is at index $i$ and deletes, the "
            "elements it has yet to visit are all at indices below $i$, and "
            "none of them has moved. The decrement then moves to $i-1$, "
            "which still holds the same value it held before the deletion. "
            "This is why the backwards loop is the standard idiom for "
            "removal by index, and it is worth noticing that it works for "
            "exactly the same reason the forward loop fails.\n\n"
            "The broader lesson is about test data rather than about loops. "
            "The developer's tests passed because the test data had no "
            "adjacent matches, and the code was correct on all of it. The "
            "input class that exposes the defect is precisely the class the "
            "tests did not contain, and no amount of re-running the same "
            "tests would have found it. The property that matters is not the "
            "size of the test set but whether it contains the boundary "
            "structure the algorithm depends on, which here is runs of "
            "matching elements.\n\n"
            "It is worth adding that the same reasoning applies to the "
            "corrected loop. Iterating downwards is correct on every input, "
            "not only on the inputs with adjacent matches, and the reason "
            "is structural rather than statistical: the decrement moves "
            "the cursor away from the elements that a deletion shifts, so "
            "no element can move across the cursor. That is the property a "
            "candidate should look for when judging whether a loop that "
            "mutates a collection is safe, and it is checkable by reading "
            "the code rather than by testing it.\n\n"
            "The same defect appears under other names: removing items "
            "from a list while a for-each loop walks it, filtering a "
            "dictionary in place while iterating its keys, and compacting "
            "an array while a cursor advances. In each case the structure "
            "is identical, a cursor and a mutating operation acting on "
            "the same collection, and the fix is either to move the "
            "cursor against the direction of the shift or to separate "
            "the walk from the mutation.\n\n"
            "A second correct construction is worth mentioning "
            "because it is the one most languages encourage. "
            "Building a new list that contains only the elements to "
            "keep avoids the index arithmetic entirely, at the cost "
            "of an allocation, and it is the idiom a candidate is "
            "most likely to produce. A candidate who offers it should "
            "be required to state what happens to the original list, "
            "since the specification requires the original to be "
            "modified in place."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The mutation-during-iteration "
            "defect is a standard example; the list, the trace and the "
            "comparison with the backward loop are written for this item."),
        difficulty_evidence={
            "lever_type": "seeded_anomaly",
            "naive_path": (
                "Recognise the loop as a filter, assume it removes every "
                "matching element, and report the result as $[3, 7, 9, 11]$ "
                "with six deletions, without tracing the index."),
            "failure_point": (
                "The increment runs after a deletion, so the element that "
                "shifted into the vacated index is skipped. A candidate who "
                "traces the values rather than the index will delete each "
                "run of matches once instead of emptying it, and will report "
                "three deletions and three survivors."),
            "wrong_answer": (
                "A result of $[3, 7, 9, 11]$ from assuming the loop works; "
                "or a result of $[5, 5, 3, 5, 5, 7, 5, 5, 9, 11]$ from "
                "assuming nothing is deleted because the index moves off the "
                "end; or a result with one deletion per position rather than "
                "one per run."),
        },
        verification={
            "solution_skeleton": [
                "trace the index and the list together through the forward loop",
                "count the deletions and the surviving matches when the loop terminates",
                "sum the resulting list and compare it with the sum the specification requires",
                "write the downward loop and trace it on the same list",
                "explain why adjacency is the input class that exposes the defect",
            ],
            "method": ("the two loops are executed in the item module and "
                       "their results asserted"),
            "assertions": [
                "approx(sum([5, 5, 3, 5, 5, 7, 5, 5, 9, 11]), 60, 1e-9)",
                "approx(len([5, 5, 3, 5, 5, 7, 5, 5, 9, 11]), 10, 1e-9)",
                "approx([5, 5, 3, 5, 5, 7, 5, 5, 9, 11].count(5), 6, 1e-9)",
                "approx(sum([5, 3, 5, 7, 5, 9, 11]), 45, 1e-9)",
                "approx(len([5, 3, 5, 7, 5, 9, 11]), 7, 1e-9)",
                "approx([5, 3, 5, 7, 5, 9, 11].count(5), 3, 1e-9)",
                "approx(sum([3, 7, 9, 11]), 30, 1e-9)",
                "approx(len([3, 7, 9, 11]), 4, 1e-9)",
                "approx(60 - 45, 15, 1e-9)",
                "approx(60 - 30, 30, 1e-9)",
                "approx(10 - 3, 7, 1e-9)",
                "approx(6 - 3, 3, 1e-9)",
            ],
        },
    )


# --------------------------------------------------------------- item 4
def it_deadlock_bound():
    """Deadlock: the wait-for cycle and the resource bound that prevents it.
    Lever: binding_constraint -- the safe supply is fixed by the process
    count and the maximum claim, not by the current allocation."""
    p = 6
    k = 2
    supply = 5
    demand = p * k
    safe = p * (k - 1) + 1
    assert (demand, safe) == (12, 7)
    assert safe - supply == 2
    assert p * (3 - 1) + 1 == 13

    W, H = 470, 250
    svg = [L.svg_open(W, H,
                      "A wait-for graph with six processes arranged in a "
                      "ring. Each process holds one printer and waits for "
                      "another, and the arrows form a single cycle through "
                      "all six."),
           L.SVG_FONT]
    cx, cy, r = 235, 120, 78
    for n in range(6):
        a = -90 + n * 60
        x = cx + r * 1.05 * 0.62 * 1.0 * 1.0
        import math as _m
        x = cx + 100 * _m.cos(_m.radians(a))
        y = cy + 74 * _m.sin(_m.radians(a))
        svg.append(L.circle(x, y, 22, colour="#2563eb", w=1.6, fill="#eff6ff"))
        svg.append(L.text(x, y + 4, "P%d" % (n + 1), size=11, colour="#1e40af"))
    import math as _m
    for n in range(6):
        a1 = -90 + n * 60
        a2 = -90 + (n + 1) * 60
        x1 = cx + 100 * _m.cos(_m.radians(a1))
        y1 = cy + 74 * _m.sin(_m.radians(a1))
        x2 = cx + 100 * _m.cos(_m.radians(a2))
        y2 = cy + 74 * _m.sin(_m.radians(a2))
        mx = cx + 62 * _m.cos(_m.radians((a1 + a2) / 2))
        my = cy + 46 * _m.sin(_m.radians((a1 + a2) / 2))
        svg.append('<path d="M %g %g Q %g %g %g %g" fill="none" '
                   'stroke="#dc2626" stroke-width="1.5" marker-end="url(#a)"/>'
                   % (x1, y1, mx, my, x2, y2))
    svg.append('<defs><marker id="a" markerWidth="8" markerHeight="8" '
               'refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 z" '
               'fill="#dc2626"/></marker></defs>')
    svg.append(L.text(cx, 40, "each process holds one printer and waits for "
                      "another", size=10, colour="#b91c1c"))
    svg.append(L.text(cx, 216, "the wait-for arrows close into one cycle: no "
                      "process can proceed", size=10, colour="#b91c1c"))
    svg.append(L.text(cx, 234, "6 processes, each needing 2 of 5 printers",
                      size=10, colour="#334155"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The wait-for graph of the system in its deadlocked state. "
                  "Every process holds one printer and waits for a second, "
                  "and the waiting relation forms a single cycle, so no "
                  "process can ever be satisfied.")

    return build(
        id="CS-A1.3-902",
        subject="Computer Science HL",
        paper="P2",
        technology="not allowed",
        question_type="extended_response",
        syllabus_ref=("A1.3 Operating systems and control systems (resource "
                      "allocation, the four conditions for deadlock, "
                      "detection through wait-for graphs, and prevention "
                      "through resource ordering)"),
        topic="Theme A: Concepts of computer science",
        subtopic=("A wait-for cycle among six processes competing for five "
                  "printers, and the bound on the number of identical "
                  "resources that makes such a cycle impossible"),
        marks=16,
        difficulty=5,
        command_terms=["Construct", "Explain", "Determine", "Evaluate"],
        tags=["deadlock", "wait-for graph", "resource allocation",
              "resource ordering", "hold and wait", "prevention"],
        figure=fig,
        challenge_mechanism=(
            "Two things have to be held at once. The first is the wait-for "
            "graph and the cycle in it, which is a drawing exercise with a "
            "consequence: a cycle in the wait-for graph is a deadlock, and "
            "the candidate has to say why rather than merely identify it. "
            "The second is the resource bound. The system has five printers "
            "and six processes that each need two, and the candidate has to "
            "compute the smallest supply that makes the cycle impossible "
            "rather than the one that makes the current state safe. Those "
            "are different numbers, and confusing them is the characteristic "
            "error."),
        question=(
            "A print server manages a pool of $5$ identical printers. Six "
            "processes, $P_1$ to $P_6$, each submit a job that requires "
            "$2$ printers at the same time: the process acquires one "
            "printer, holds it, and then requests a second before it will "
            "release the first.\n\n"
            "The scheduler grants requests in whatever order they arrive and "
            "never preempts a printer from a process that already holds one.\n\n"
            "At one moment each process holds exactly one printer and is "
            "waiting for a second. The figure shows the wait-for graph at "
            "that moment.\n\n"
            "A printer, once granted, is released only when the process that "
            "holds it finishes. No process can finish while it is waiting."),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Construct",
             "text": ("Construct the wait-for graph for the state described, "
                      "and state the condition on the graph that shows the "
                      "system is deadlocked rather than merely slow.")},
            {"label": "b", "marks": 4, "command_term": "Explain",
             "text": ("Explain why no process in this state can proceed, and "
                      "identify which of the four necessary conditions for "
                      "deadlock the scheduler's behaviour guarantees.")},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": ("Determine the smallest number of identical printers "
                      "for which deadlock is impossible, given six "
                      "processes each needing at most two. Show the "
                      "reasoning, and state by how much the current pool "
                      "falls short.")},
            {"label": "d", "marks": 4, "command_term": "Evaluate",
             "text": ("A colleague proposes that adding two printers, "
                      "bringing the pool to seven, removes the need for any "
                      "other measure. Evaluate this proposal, and determine "
                      "the smallest pool size that would make deadlock "
                      "impossible if each process needed three printers "
                      "instead of two.")},
        ],
        answer=(
            "**Part (a).** The wait-for graph has one node per process. "
            "$P_i$ waits for the printer held by $P_{i+1}$ for "
            "$i = 1, \\ldots, 5$, and $P_6$ waits for the printer held by "
            "$P_1$ **(M1)**. The edges therefore form a single directed cycle "
            "through all six nodes, which is the graph in the figure "
            "**(A1)**. A cycle in the wait-for graph means every process in "
            "it is waiting for a process that is itself waiting, so none can "
            "proceed **(A1)**. That is the condition that distinguishes "
            "deadlock from a transient queue **(A1)**.\n\n"
            "**Part (b).** No process can proceed because each is waiting "
            "for a printer that is held by another process that is also "
            "waiting, and no process releases what it holds until it "
            "finishes **(M1)**. The scheduler guarantees hold and wait: a "
            "process acquires one printer and then requests a second while "
            "still holding the first **(A1)**. It also guarantees no "
            "preemption, because a granted printer is never taken back "
            "**(A1)**. Mutual exclusion is inherent in the resource itself, "
            "and circular wait is the cycle drawn in part (a), so all four "
            "conditions hold **(A1)**.\n\n"
            "**Part (c).** Let the pool contain $n$ printers. Each process "
            "needs at most $k = 2$, and there are $p = 6$ processes. "
            "Deadlock is impossible when at least one process can always "
            "acquire everything it needs, which requires\n\n"
            "$$n \\ge p(k - 1) + 1 = 6 \\times 1 + 1 = 7 "
            "\\quad\\text{(M1)}.$$\n\n"
            "The reasoning is that the worst case allocates $k - 1$ printers "
            "to every process, using $6 \\times 1 = 6$, and leaves none free; "
            "one further printer lets one process reach its full claim of "
            "$2$, finish, and release both **(M1)**. The current pool of $5$ "
            "falls short by $7 - 5 = 2$ **(A1)**.\n\n"
            "**Part (d).** With seven printers the bound is met, so the "
            "deadlocked state described in part (a) becomes unreachable "
            "**(M1)**: in the worst case six processes hold one printer each "
            "and the seventh is free, so some process can complete its claim "
            "**(A1)**. The proposal is sound as far as it goes, and it is "
            "the cheapest of the available measures because it attacks the "
            "resource bound directly rather than the scheduling discipline "
            "**(A1)**. With $k = 3$ the bound becomes\n\n"
            "$$n \\ge p(k - 1) + 1 = 6 \\times 2 + 1 = 13 "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "The proposal is therefore correct for the stated claim of two, "
            "and its cost grows faster than the claim: moving from two to "
            "three more than doubles the pool the bound requires, from seven "
            "printers to thirteen. A measure that attacks circular wait "
            "directly, such as requiring every process to request printers "
            "in a fixed global order, would make deadlock impossible at any "
            "pool size and would not have this scaling problem.\n\n"
            "The distinction between the two measures is worth "
            "stating explicitly, because they are often presented as "
            "interchangeable. Raising the pool size makes the deadlocked "
            "state unreachable by ensuring that some process can always "
            "complete, and it costs nothing in code but scales with the "
            "maximum claim. Resource ordering breaks circular wait at "
            "source by making the wait-for graph acyclic by construction, "
            "and it costs a convention that every process must follow but "
            "no additional resources. Either measure alone is sufficient, "
            "and the bound computed above is the condition that tells you "
            "when the first of them has done enough."),
        markscheme_notes=(
            "**(a)** (M1) for one node per process; (A1) for the single "
            "directed cycle; (A1) for the statement that a cycle means no "
            "process can proceed; (A1) for distinguishing that from a "
            "transient wait. Accept a graph drawn as a ring or as any "
            "equivalent six-cycle.\n\n"
            "**(b)** (M1) for the mutual-waiting explanation; (A1) for hold "
            "and wait; (A1) for no preemption; (A1) for completing the four "
            "conditions with mutual exclusion and circular wait. A candidate "
            "who names only two of the four earns two of the four marks.\n\n"
            "**(c)** (M1) for the bound $p(k-1) + 1$; (M1) for the worst-case "
            "allocation argument; (A1) for $7$; (A1) for the shortfall of "
            "$2$. Accept a candidate who argues from the specific state "
            "rather than the general bound, provided they reach $7$.\n\n"
            "**(d)** (M1) for stating that the bound is met; (A1) for the "
            "explanation in terms of the free printer; (A1) for evaluating "
            "the proposal as sound; (M1)(A1) for $13$. Do not award the "
            "final marks to a candidate who answers $6 \\times 3 = 18$ "
            "without subtracting the one printer that can be "
            "completed.\n\n"
            "Accept a wait-for graph drawn as a ring, as a chain "
            "with a closing edge, or as a table of who waits for "
            "whom, provided the cycle is visible. Accept the four "
            "conditions named in any order. Do not require the "
            "candidate to distinguish deadlock from starvation, but "
            "reward a candidate who notes that a process could also "
            "wait forever here without any cycle at all, if the "
            "scheduler were unfair, and that the two failures have "
            "different cures. Award follow-through on part (d) for a "
            "candidate who computed the bound in part (c) incorrectly."),
        explanation=(
            "A wait-for graph replaces the resource allocation graph with "
            "something shorter to reason about. Each node is a process, and "
            "an edge from $P_i$ to $P_j$ means $P_i$ is waiting for a "
            "resource that $P_j$ holds. A cycle in that graph is a deadlock: "
            "every process on the cycle is waiting for a process that is "
            "itself waiting, and since no process on the cycle can proceed, "
            "none of them can release anything, so none of them can ever be "
            "satisfied. A path that is not a cycle is not a deadlock, which "
            "is why the drawing is worth doing rather than describing.\n\n"
            "The four conditions are not independent discoveries but a "
            "checklist, and the scheduler's behaviour supplies two of them "
            "outright. A process that acquires one printer and then requests "
            "a second is holding and waiting. A scheduler that never takes a "
            "granted printer back has removed preemption. Mutual exclusion "
            "is a property of the resource: a printer cannot serve two jobs "
            "at once. Circular wait is the cycle in the graph. Deadlock "
            "prevention works by attacking any one of the four, and the "
            "cheapest one to attack depends on the system.\n\n"
            "The resource bound is the other half of the item. The worst "
            "case for a pool of $n$ identical resources, with $p$ processes "
            "each needing at most $k$, is that every process holds $k - 1$ "
            "resources and is waiting for one more. That uses "
            "$p(k-1)$ resources and leaves $n - p(k-1)$ free. If that "
            "difference is at least one, some process can complete its "
            "claim, finish, and release everything it holds, which "
            "unblocks the next process and so on. Hence the condition "
            "$n \\ge p(k-1) + 1$. With $p = 6$ and $k = 2$ that is $7$, and "
            "the pool of $5$ falls short by exactly $2$, which is the size "
            "of the deficit that makes the deadlocked state reachable at "
            "all.\n\n"
            "It is worth being clear what the bound does and does not do. It "
            "makes deadlock impossible, which is stronger than making it "
            "unlikely, and it costs nothing in code. What it does not do is "
            "bound the waiting time: with $n = 7$ a process can still wait a "
            "long time for its second printer, and the system can still be "
            "slow. If resource ordering were used instead, by requiring "
            "every process to request printers in ascending order of some "
            "fixed numbering, circular wait would be broken at source and no "
            "bound on the pool size would be needed. The two measures are "
            "alternatives, and the item's comparison with $k = 3$ shows how "
            "the cost of the bound grows with the maximum claim: from $7$ to "
            "$13$, more than double."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The deadlock conditions and the "
            "resource bound are standard operating-systems material; the "
            "six-process configuration and the comparison at $k = 3$ are "
            "written for this item."),
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": (
                "Recognise the situation as deadlock, describe the four "
                "conditions in general terms, and propose adding printers or "
                "using resource ordering without computing how many "
                "printers are needed or why."),
            "failure_point": (
                "The safe pool size is $p(k-1) + 1$ and not $pk$, because "
                "the bound is about the state in which every process holds "
                "all but one of its claim. A candidate who answers $12$ has "
                "counted the total demand rather than the worst blocking "
                "state, and a candidate who answers $6$ has counted one "
                "printer per process without allowing any process to "
                "complete. Neither reaches the state in which the deadlock "
                "cycle becomes unreachable."),
            "wrong_answer": (
                "A pool of $12$ from multiplying processes by claim; or a "
                "pool of $6$ from one printer per process; or the claim that "
                "seven printers remove all waiting rather than removing "
                "deadlock; or $18$ instead of $13$ when the claim rises to "
                "three."),
        },
        verification={
            "solution_skeleton": [
                "draw one node per process and an edge for each waiting relation",
                "identify the single directed cycle and state why it means no process proceeds",
                "name the four necessary conditions and mark the two the scheduler guarantees",
                "state the resource bound in terms of process count and maximum claim",
                "evaluate the proposal of raising the pool and recompute the bound for a larger claim",
            ],
            "method": ("the bound computed from the process count and the "
                       "maximum claim, and cross-checked against the "
                       "worst-case allocation"),
            "assertions": [
                "approx(6*2, 12, 1e-9)",
                "approx(6*(2-1)+1, 7, 1e-9)",
                "approx(6*(2-1)+1 - 5, 2, 1e-9)",
                "approx(6*(3-1)+1, 13, 1e-9)",
                "approx(6*(3-1)+1 - 6*2, 1, 1e-9)",
                "approx(6*(4-1)+1, 19, 1e-9)",
                "approx(5 - 6*(2-1), -1, 1e-9)",
                "approx(7 - 6*(2-1), 1, 1e-9)",
                "approx(6*(2-1)+1 > 5, True, 1e-9)",
                "approx(5 >= 6*(2-1)+1, False, 1e-9)",
                "approx(6*(3-1)+1 > 12, True, 1e-9)",
            ],
        },
    )
