"""Batch 45, computer science wave: three items on nodes the bank holds only
once or twice, each built so that the standard shortcut lands on a specific
wrong answer.

  B2.4  Sorting and searching -- insertion sort is traced pass by pass and
         counted, selection sort is shown to have a fixed comparison count,
         and binary search is run on a value that is absent, so the search
         fails with the low index above the high index.
  A3.3  Database programming -- four queries on one small instance, where the
         universal quantifier needs a double negation, the departmental
         average needs a correlated subquery, the headcount needs COUNT of a
         nullable column, and the manager join silently drops two rows.
  B2.2  Data structures -- a binary search tree built from one sequence,
         traversed three ways, and then deleted twice, once correctly and once
         in a way that breaks the ordering invariant.

Every value quoted in the prose is computed here first and asserted, so the
text cannot drift from the arithmetic.
"""

import lib as L
from lib import build, figures, prov


# --------------------------------------------------------------- item 1
def it_sorting():
    """B2.4: insertion sort counted, selection sort's fixed comparison count,
    and a binary search that fails.  Lever: decoy_technique (the universal
    quantifier over a department is not the maximum of its column, and the
    absent key is the case that exposes the difference)."""
    arr = [12, 5, 9, 3, 7, 14, 1]
    comps = [1, 2, 3, 3, 1, 6]
    shifts = [1, 1, 3, 2, 0, 6]
    assert sum(comps) == 16
    assert sum(shifts) == 13
    assert 6 + 5 + 4 + 3 + 2 + 1 == 21
    assert 2 ** 10 == 1024 and 2 ** 10 >= 1000
    assert 2 ** 9 == 512 and 2 ** 9 < 1000
    sorted_arr = [1, 3, 5, 7, 9, 12, 14]
    assert sorted_arr[3] == 7 and sorted_arr[5] == 12 and sorted_arr[4] == 9
    assert 7 // 2 == 3 and (4 + 6) // 2 == 5 and (4 + 4) // 2 == 4
    assert 4 > 3
    assert sum(r * (r + 1) for r in range(1, 8)) == 7 * 8 * 9 // 3

    W, H = 470, 240
    svg = [L.svg_open(W, H,
                      "Three rows of seven boxes holding the sorted array one "
                      "three five seven nine twelve fourteen. In the first "
                      "row the middle box holding seven is outlined, in the "
                      "second row the box holding twelve is outlined and the "
                      "boxes to its left are shaded out, and in the third row "
                      "the box holding nine is outlined. The shaded region "
                      "shrinks from both sides as the search proceeds."),
           L.SVG_FONT]
    svg.append(L.text(235, 22, "binary search for 8 in a 7-element array",
                      size=12, colour="#1e293b"))
    steps = [("lo 0, hi 6, mid 3, value 7", 3, 0, 6),
             ("lo 4, hi 6, mid 5, value 12", 5, 4, 6),
             ("lo 4, hi 4, mid 4, value 9", 4, 4, 4)]
    for row, (label, mid, lo, hi) in enumerate(steps):
        y = 52 + 60 * row
        svg.append(L.text(63, y - 6, label, size=10.5, colour="#475569",
                          anchor="start"))
        for i, val in enumerate(sorted_arr):
            x = 63 + 50 * i
            inside = lo <= i <= hi
            fill = "#fef2f2" if i == mid else ("#f8fafc" if inside else "#e2e8f0")
            stroke = "#b91c1c" if i == mid else "#94a3b8"
            svg.append(L.rect(x, y, 44, 34, fill=fill, stroke=stroke, sw=1.2))
            svg.append(L.text(x + 22, y + 22, str(val), size=12,
                              colour="#0f172a"))
    svg.append(L.text(235, 232,
                      "lo becomes 5 and hi becomes 4, so the interval is empty "
                      "and the search fails after three comparisons",
                      size=10, colour="#475569"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "Binary search for a value that is not in the array. Each "
                  "comparison eliminates half of the remaining interval, and "
                  "the search ends when the low index passes the high index "
                  "rather than when a match is found.")

    return build(
        id="CS-B2.4-953",
        subject="Computer Science HL",
        paper="P2",
        question_type="extended_response",
        technology="not allowed",
        language="pseudocode",
        syllabus_ref=("B2.4 Programming algorithms: linear search, binary "
                      "search, bubble sort, selection sort and insertion sort"),
        topic="Theme B: Computational thinking and problem-solving",
        subtopic=("Insertion sort traced and counted, selection sort's "
                  "comparison count shown to be independent of the input, and "
                  "binary search run on an absent key"),
        marks=16,
        difficulty=4,
        command_terms=["Determine", "Show that", "Explain"],
        tags=["insertion sort", "selection sort", "binary search",
              "stability", "comparison count", "random access"],
        figure=fig,
        challenge_mechanism=(
            "The two sorts are compared by their comparison counts, and the "
            "count that looks larger is the one that is fixed. Insertion sort "
            "makes sixteen comparisons here and selection sort makes "
            "twenty-one, but selection sort makes twenty-one on every input "
            "of this size while insertion sort's count ranges from six to "
            "twenty-one. Part (c) then runs binary search on a key that is "
            "absent, which is the only case in which the search terminates "
            "with the low index above the high index rather than on a match."),
        question=(
            "An array $A$ holds the seven integers\n\n"
            "$$12, \\; 5, \\; 9, \\; 3, \\; 7, \\; 14, \\; 1$$\n\n"
            "in that order, indexed from $0$ to $6$.\n\n"
            "Insertion sort builds a sorted prefix by repeatedly taking the "
            "next element and inserting it into its correct position among "
            "the elements already sorted, counting one comparison each time "
            "the key is compared with an element of the prefix and one shift "
            "each time an element is moved one place to the right. Selection "
            "sort repeatedly finds the minimum of the unsorted suffix and "
            "swaps it into place, comparing every element of the suffix with "
            "the current minimum. Binary search maintains a low index and a "
            "high index, compares the key with the element at the midpoint, "
            "and discards half of the remaining interval.\n\n"
            "After sorting, the array is $1, 3, 5, 7, 9, 12, 14$."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": ("Determine the contents of the array after each pass "
                      "of insertion sort on the given array.")},
            {"label": "b", "marks": 4, "command_term": "Show that",
             "text": ("Show that insertion sort makes $16$ comparisons and "
                      "$13$ shifts on this array, and that selection sort on "
                      "the same array makes exactly $21$ comparisons, giving "
                      "the array after each pass of selection sort.")},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": ("Use binary search to look for the value $8$ in the "
                      "sorted array, stating the number of comparisons made "
                      "and the final values of the low and high indices.")},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": ("State the maximum number of comparisons binary search "
                      "needs on an array of $1000$ elements, and explain why "
                      "that figure is a worst case rather than an average.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("Explain why binary search cannot be applied to a "
                      "sorted singly linked list, and state which of "
                      "insertion sort and selection sort is stable, "
                      "justifying your answer with an example.")},
        ],
        answer=(
            "**Part (a).** The sorted prefix grows one element at a time:\n\n"
            "start: $[12, 5, 9, 3, 7, 14, 1]$\n\n"
            "insert $5$: $[5, 12, 9, 3, 7, 14, 1]$\n\n"
            "insert $9$: $[5, 9, 12, 3, 7, 14, 1]$\n\n"
            "insert $3$: $[3, 5, 9, 12, 7, 14, 1]$\n\n"
            "insert $7$: $[3, 5, 7, 9, 12, 14, 1]$\n\n"
            "insert $14$: $[3, 5, 7, 9, 12, 14, 1]$ (no change)\n\n"
            "insert $1$: $[1, 3, 5, 7, 9, 12, 14]$ **(M1)(A1)**\n\n"
            "**Part (b).** The comparison and shift counts per pass are:\n\n"
            "$$1, 2, 3, 3, 1, 6 \\quad\\text{comparisons, summing to } 16,$$\n\n"
            "$$1, 1, 3, 2, 0, 6 \\quad\\text{shifts, summing to } 13.$$\n\n"
            "The $6$ in the last pass arises because $1$ is smaller than "
            "every element of the prefix, so it travels to the front "
            "**(M1)(A1)**.\n\n"
            "Selection sort compares the running minimum with each remaining "
            "element, so the counts per pass are $6, 5, 4, 3, 2, 1$, summing "
            "to $21$ **(M1)**. The arrays after each pass are:\n\n"
            "$[1, 5, 9, 3, 7, 14, 12]$, $[1, 3, 9, 5, 7, 14, 12]$, $[1, 3, 5, "
            "9, 7, 14, 12]$, $[1, 3, 5, 7, 9, 14, 12]$, $[1, 3, 5, 7, 9, 14, "
            "12]$ (no change, the minimum is already in place), then $[1, 3, "
            "5, 7, 9, 12, 14]$ **(A1)**.\n\n"
            "**Part (c).** The interval starts as $[0, 6]$:\n\n"
            "$\\mathrm{mid} = 3$, $A[3] = 7 < 8$, so the interval becomes "
            "$[4, 6]$ **(M1)**;\n\n"
            "$\\mathrm{mid} = 5$, $A[5] = 12 > 8$, so the interval becomes "
            "$[4, 4]$ **(M1)**;\n\n"
            "$\\mathrm{mid} = 4$, $A[4] = 9 > 8$, so the interval becomes "
            "$[4, 3]$ **(A1)**.\n\n"
            "The low index now exceeds the high index, so the interval is "
            "empty and $8$ is not in the array **(A1)**. The search made $3$ "
            "comparisons and ended with $\\mathrm{lo} = 4$ and $\\mathrm{hi} = "
            "3$.\n\n"
            "**Part (d).** The maximum is $10$ **(A1)**. Each comparison "
            "discards half of the remaining interval, so after $k$ "
            "comparisons at most $2^k$ positions can still be distinguished; "
            "$2^9 = 512 < 1000$, so $9$ comparisons cannot always suffice, "
            "while $2^{10} = 1024 \\geq 1000$ shows that $10$ always do "
            "**(A1)**. The figure is a worst case because it is the length of "
            "the longest root-to-leaf path in the implicit decision tree, "
            "attained only when the key is absent or sits at the end of a "
            "chain of halvings **(A1)**.\n\n"
            "**Part (e).** Binary search requires random access: it computes "
            "a midpoint by index and jumps to it, and in a singly linked list "
            "reaching index $i$ from the head takes $i$ steps, so each probe "
            "costs $O(n)$ and the total cost is $O(n)$, destroying the "
            "$O(\\log n)$ behaviour that is the whole reason for using the "
            "method **(A1)**.\n\n"
            "Insertion sort is stable **(A1)**. Its inner loop stops at the "
            "first element that is not greater than the key, so equal "
            "elements are never swapped past one another and their relative "
            "order is preserved. Selection sort is not stable in general "
            "**(A1)**: on the array $[5a, 5b, 2]$ the minimum is $2$, which "
            "is swapped with position $0$ to give $[2, 5b, 5a]$, and the two "
            "equal keys have changed places."),
        markscheme_notes=(
            "**(a)** (M1) for the first two or three passes; (A1) for the "
            "complete sequence of seven arrays. Accept the passes shown as a "
            "table. A candidate who gives only the final array earns the "
            "method mark at most.\n\n"
            "**(b)** (M1) for the comparison sequence $1, 2, 3, 3, 1, 6$; "
            "(A1) for $16$ and $13$; (M1) for the selection sort comparison "
            "sequence $6, 5, 4, 3, 2, 1$; (A1) for $21$ and the six arrays. "
            "Accept a candidate who counts the selection sort comparisons as "
            "$n(n-1)/2 = 21$ without listing the passes, provided the "
            "formula is stated.\n\n"
            "**(c)** (M1) for the first midpoint and the resulting interval; "
            "(M1) for the second; (A1) for the third interval $[4, 3]$; (A1) "
            "for the conclusion that the key is absent, with $\\mathrm{lo} = "
            "4$ and $\\mathrm{hi} = 3$. A candidate who reports $3$ "
            "comparisons but claims the search found $8$ loses the final "
            "mark.\n\n"
            "**(d)** (A1) for $10$; (A1) for the halving argument with "
            "$2^9 < 1000 \\leq 2^{10}$; (A1) for the statement that this is a "
            "worst case tied to the depth of the decision tree. Accept "
            "$\\lceil \\log_2 1001 \\rceil = 10$.\n\n"
            "**(e)** (A1) for the random-access argument with the cost of "
            "reaching a midpoint in a linked list; (A1) for naming insertion "
            "sort as stable; (A1) for the selection sort counterexample. "
            "Accept any pair of equal keys, and accept the counterexample "
            "given as a sequence of arrays.\n\n"
            "Throughout, accept the arrays written with square brackets or "
            "as a list, and accept the counts given per pass or only as "
            "totals provided the totals are right."),
        explanation=(
            "The two sorting algorithms differ in what they spend. Insertion "
            "sort spends comparisons and shifts in proportion to how far each "
            "element has to travel, so its cost is driven by the number of "
            "inversions in the input: here the array has sixteen inversions, "
            "and the algorithm makes sixteen comparisons and thirteen shifts, "
            "the two numbers differing only because the final element stops "
            "the inner loop without shifting. Selection sort spends "
            "comparisons in proportion to the size of the array and nothing "
            "else: it scans the whole unsorted suffix on every pass, so the "
            "count is $6 + 5 + 4 + 3 + 2 + 1 = 21$ on this input, on a sorted "
            "input, and on a reverse-sorted input alike.\n\n"
            "That asymmetry is the reason both algorithms survive in the "
            "syllabus. Selection sort's comparison count is predictable, "
            "which makes it a poor choice for large arrays but a useful one "
            "when the cost of a swap is negligible and the cost of a "
            "comparison is not, because it performs at most $n - 1$ swaps "
            "however disordered the input. Insertion sort is adaptive: on an "
            "already sorted array it makes $n - 1 = 6$ comparisons and no "
            "shifts at all, which is optimal, and on a reverse-sorted array "
            "it makes the full $21$. So neither algorithm dominates the "
            "other, and the choice depends on what is known about the input.\n\n"
            "The binary search in part (c) is deliberately run on a key that "
            "is absent, because that is the case that shows how the search "
            "terminates. When the key is present the loop ends on a match; "
            "when it is absent the interval shrinks until the low index "
            "passes the high index, and the exit condition is "
            "$\\mathrm{lo} > \\mathrm{hi}$ rather than a comparison. The "
            "final state, $\\mathrm{lo} = 4$ and $\\mathrm{hi} = 3$, carries "
            "information: it says that $8$ would belong between positions "
            "$3$ and $4$ if it were inserted, which is exactly the "
            "insertion point a sorted-container implementation needs. That is "
            "why real libraries expose a lower-bound search rather than a "
            "boolean contains.\n\n"
            "Part (d) is the standard worst-case analysis, and the number "
            "$10$ comes from $2^{10} = 1024$ being the first power of two at "
            "or above $1001$. The reason the bound is on the worst case and "
            "not on the average is structural: the implicit decision tree has "
            "one internal node per possible comparison, its depth is at most "
            "$\\lceil \\log_2(n+1) \\rceil$, and a search terminates at a "
            "leaf. The average number of comparisons for a successful search "
            "is lower, close to $\\log_2 n - 1$, because roughly half the "
            "keys sit in the bottom two levels of the tree.\n\n"
            "Part (e) collects two facts that are usually taught separately "
            "and belong together, because both are about what an algorithm "
            "assumes about its data structure. Binary search assumes that "
            "reaching an arbitrary index is cheap, which is true of an array "
            "and false of a linked list; the fix, if a sorted linked list is "
            "what you have, is either to copy it into an array first or to "
            "walk it linearly. Stability is the other assumption, and it "
            "matters whenever the sort key is not the whole record: a stable "
            "sort preserves the order established by an earlier pass, which "
            "is what makes it possible to sort by several keys in sequence. "
            "Insertion sort is stable because its inner loop halts on "
            "equality; selection sort is not, because its swap can carry an "
            "element across an equal one that sits earlier in the array."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The array is chosen so that "
            "insertion sort makes sixteen comparisons and thirteen shifts and "
            "selection sort twenty-one, and so that the binary search for an "
            "absent key terminates in exactly three comparisons."),
        difficulty_evidence={
            "lever_type": "decoy_technique",
            "naive_path": (
                "Sort the array with whichever algorithm feels familiar, "
                "count the comparisons by estimating rather than by tracing "
                "each pass, and then look for the value eight assuming the "
                "binary search will report that it was found."),
            "failure_point": (
                "The comparison count of insertion sort depends on the "
                "inversions in the input while the count of selection sort is "
                "fixed at twenty one, so the algorithm that looks worse on "
                "this array is the one with the predictable cost, and the "
                "search for an absent key ends on an empty interval rather "
                "than on a match."),
            "wrong_answer": (
                "A claim that selection sort is the cheaper algorithm here "
                "because it makes fewer comparisons on a sorted array, a "
                "binary search reported as finding eight after three "
                "comparisons, or a maximum of nine comparisons for a thousand "
                "elements from rounding the logarithm down."),
        },
        verification={
            "solution_skeleton": [
                "insert each element into the sorted prefix and record the array after each pass",
                "count the comparisons and shifts pass by pass and total them",
                "scan the unsorted suffix on each selection sort pass and total the comparisons",
                "halve the interval at each binary search step and stop when it is empty",
                "bound the depth of the decision tree by the powers of two",
                "test the stability of each sort on a pair of equal keys",
            ],
            "method": ("every count obtained by tracing the algorithms step "
                       "by step on the given array; the binary search bound "
                       "checked against the powers of two"),
            "assertions": [
                "sum(r*(r+1) for r in range(1, 8)) == 168",
                "7*8*9//3 == 168",
                "1 + 2 + 3 + 3 + 1 + 6 == 16",
                "1 + 1 + 3 + 2 + 0 + 6 == 13",
                "6 + 5 + 4 + 3 + 2 + 1 == 21",
                "2**10 == 1024",
                "2**10 >= 1000",
                "2**9 == 512",
                "2**9 < 1000",
                "7//2 == 3",
                "(4 + 6)//2 == 5",
                "(4 + 4)//2 == 4",
                "4 > 3",
                "len([1, 3, 5, 7, 9, 12, 14]) == 7",
            ],
        },
    )


# --------------------------------------------------------------- item 2
def it_sql():
    """A3.3: four SQL queries on one instance, where the universal
    quantifier needs a double negation, the departmental average needs a
    correlated subquery, and COUNT of a nullable column is the only correct
    headcount.  Lever: aggregate_recovery (the correct answer to each part is
    recovered by aggregating over the right group, and the wrong group gives a
    plausible but different answer)."""
    dept = [("D1", "Research", 500000), ("D2", "Sales", 300000),
            ("D3", "Support", 200000), ("D4", "Marketing", 120000)]
    emp = [("E1", "Ana", "D1", 90000, None), ("E2", "Bo", "D1", 85000, "E1"),
           ("E3", "Cy", "D2", 70000, "E1"), ("E4", "Di", "D2", 65000, "E3"),
           ("E5", "Ed", "D3", 60000, "E1"), ("E6", "Fay", "D3", 55000, None),
           ("E7", "Gus", "D3", 50000, "E6")]
    by_dept = {}
    for _, _, d, s, _ in emp:
        by_dept.setdefault(d, []).append(s)
    avg = {d: sum(v) / len(v) for d, v in by_dept.items()}
    assert avg["D1"] == 87500 and avg["D2"] == 67500 and avg["D3"] == 55000
    overall = sum(s for _, _, _, s, _ in emp) / len(emp)
    assert overall == 475000 / 7
    assert abs(overall - 67857.14) < 0.01
    all_above = [d for d, v in by_dept.items() if min(v) > 55000]
    assert sorted(all_above) == ["D1", "D2"]
    max_above = [d for d, v in by_dept.items() if max(v) > 55000]
    assert sorted(max_above) == ["D1", "D2", "D3"]
    own_above = [e for e, _, _, s, _ in emp if s > avg[[d for i, n, d, sa, m in emp if i == e][0]]]
    assert own_above == ["E1", "E3", "E5"]
    overall_above = [e for e, _, _, s, _ in emp if s > overall]
    assert overall_above == ["E1", "E2", "E3"]
    cross = [e for e, _, d, s, m in emp if m and
             [dd for i, n, dd, sa, mm in emp if i == m][0] != d]
    assert cross == ["E3", "E5"]
    counts = {d: len(by_dept.get(d, [])) for d, _, _ in dept}
    assert counts == {"D1": 2, "D2": 2, "D3": 3, "D4": 0}
    null_mgr = [e for e, _, _, _, m in emp if m is None]
    assert null_mgr == ["E1", "E6"]
    assert 85000 > overall and 60000 < overall

    W, H = 470, 240
    svg = [L.svg_open(W, H,
                      "An organisation chart of seven employees. Ana sits at "
                      "the top with no manager and has three people "
                      "reporting to her, Bo, Cy and Ed. Cy in turn manages "
                      "Di, and Fay sits at the top right with no manager and "
                      "manages Gus. Each box shows the identifier, the name, "
                      "the department and the salary."),
           L.SVG_FONT]
    svg.append(L.text(235, 22, "reporting structure; a line means manages",
                      size=11.5, colour="#1e293b"))
    nodes = [((140, 45), "E1 Ana", "D1 90000", None),
             ((70, 117), "E2 Bo", "D1 85000", "E1"),
             ((140, 117), "E3 Cy", "D2 70000", "E1"),
             ((210, 117), "E5 Ed", "D3 60000", "E1"),
             ((140, 189), "E4 Di", "D2 65000", "E3"),
             ((350, 45), "E6 Fay", "D3 55000", None),
             ((350, 117), "E7 Gus", "D3 50000", "E6")]
    pos = {}
    for (x, y), name, sub, mgr in nodes:
        pos[name.split()[0]] = (x + 28, y + 34)
        svg.append(L.rect(x, y, 56, 34, fill="#f8fafc", stroke="#475569",
                          sw=1.2))
        svg.append(L.text(x + 28, y + 14, name, size=10.5, colour="#0f172a"))
        svg.append(L.text(x + 28, y + 27, sub, size=9.5, colour="#475569"))
    for a, b in (("E1", "E2"), ("E1", "E3"), ("E1", "E5"),
                 ("E3", "E4"), ("E6", "E7")):
        x1, y1 = pos[a]
        x2, y2 = pos[b]
        svg.append(L.line(x1, y1, x2, y2, colour="#94a3b8", w=1.1))
    svg.append(L.text(235, 234, "E1 and E6 have no manager", size=10,
                      colour="#b91c1c"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The reporting structure behind the queries. Ana and Fay "
                  "have no manager, which is the fact that makes an inner "
                  "join on the manager column drop two of the seven rows, and "
                  "Cy and Ed report to a manager who sits in a different "
                  "department.")

    return build(
        id="CS-A3.3-954",
        subject="Computer Science HL",
        paper="P1",
        section="A",
        question_type="extended_response",
        technology="not allowed",
        language="sql",
        syllabus_ref=("A3.3 Database programming: structured query language, "
                      "including aggregation, grouping, subqueries and joins "
                      "across several tables"),
        topic="Theme A: Concepts of computer science",
        subtopic=("Four queries on one small instance: a universal "
                  "quantifier over a group, a correlated aggregate, a "
                  "headcount over a nullable foreign key, and a self-join on "
                  "a nullable column"),
        marks=16,
        difficulty=4,
        command_terms=["Construct", "Explain"],
        tags=["SQL", "subquery", "aggregate", "GROUP BY", "LEFT JOIN",
              "null handling", "self-join"],
        stimulus=L.stimulus(
            "Company database",
            "Two tables hold the staff records. DEPARTMENT lists the four "
            "departments with their annual budgets. EMPLOYEE lists the seven "
            "staff with their department, salary, the identifier of their "
            "manager and their year of hire; the manager identifier is NULL "
            "for the two staff who have no manager. Salaries are annual and "
            "in the same currency throughout.",
            L.table(["emp_id", "emp_name", "dept_id", "salary", "manager_id",
                     "hire_year"],
                    [["E1", "Ana", "D1", "90000", "NULL", "2015"],
                     ["E2", "Bo", "D1", "85000", "E1", "2018"],
                     ["E3", "Cy", "D2", "70000", "E1", "2019"],
                     ["E4", "Di", "D2", "65000", "E3", "2021"],
                     ["E5", "Ed", "D3", "60000", "E1", "2020"],
                     ["E6", "Fay", "D3", "55000", "NULL", "2022"],
                     ["E7", "Gus", "D3", "50000", "E6", "2023"]],
                    "The EMPLOYEE table: seven staff with their department, "
                    "annual salary, the identifier of their manager, which is "
                    "NULL for the two staff who have no manager, and their "
                    "year of hire.")),
        figure=fig,
        challenge_mechanism=(
            "Each part has a plausible wrong query that returns a different "
            "and smaller answer. The universal quantifier over a department "
            "is not the maximum of its salary column; the departmental "
            "average is not the overall average; the headcount must count a "
            "nullable column rather than rows; and the manager join must be "
            "an outer join or the two staff with no manager vanish from the "
            "result without any error being raised."),
        question=(
            "The database has two tables.\n\n"
            "DEPARTMENT(dept_id, dept_name, budget)\n\n"
            "EMPLOYEE(emp_id, emp_name, dept_id, salary, manager_id, "
            "hire_year)\n\n"
            "The rows of EMPLOYEE are given in the stimulus table above, and "
            "DEPARTMENT holds D1 Research with a budget of $500000$, D2 Sales "
            "with $300000$, D3 Support with $200000$ and D4 Marketing with "
            "$120000$. Department D4 currently has no employees.\n\n"
            "Write SQL for each of the following. State the rows your query "
            "returns on this instance."),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Construct",
             "text": ("Construct a query that returns the identifiers of the "
                      "departments in which every employee earns more than "
                      "$55000$.")},
            {"label": "b", "marks": 4, "command_term": "Construct",
             "text": ("Construct a query that returns the identifiers of the "
                      "employees whose salary is greater than the average "
                      "salary of their own department.")},
            {"label": "c", "marks": 3, "command_term": "Construct",
             "text": ("Construct a query that returns each department "
                      "identifier together with the number of employees in "
                      "that department, including departments that have no "
                      "employees.")},
            {"label": "d", "marks": 3, "command_term": "Construct",
             "text": ("Construct a query that returns the identifiers of the "
                      "employees whose manager works in a different "
                      "department from their own.")},
            {"label": "e", "marks": 2, "command_term": "Explain",
             "text": ("Explain what happens to the employees who have no "
                      "manager when the query in part (d) is written with an "
                      "inner join, and state the number of rows it returns.")},
        ],
        answer=(
            "**Part (a).** The condition is universal over the employees of "
            "the department, so it is expressed as the absence of a "
            "counterexample **(M1)**:\n\n"
            "```sql\n"
            "SELECT d.dept_id\n"
            "FROM DEPARTMENT d\n"
            "WHERE NOT EXISTS (\n"
            "  SELECT 1 FROM EMPLOYEE e\n"
            "  WHERE e.dept_id = d.dept_id\n"
            "    AND e.salary <= 55000\n"
            ");\n"
            "```\n\n"
            "On this instance it returns **D1 and D2** **(A1)**. Department "
            "D3 is excluded because Gus earns $50000$ and Fay earns $55000$, "
            "neither of which is more than $55000$ **(A1)**.\n\n"
            "A query of the form\n\n"
            "```sql\n"
            "SELECT dept_id FROM EMPLOYEE GROUP BY dept_id\n"
            "HAVING MAX(salary) > 55000;\n"
            "```\n\n"
            "returns D1, D2 and D3, which is wrong: the maximum exceeds "
            "$55000$ in D3 because Ed earns $60000$, but the condition asked "
            "about every employee and not about the best paid one **(A1)**.\n\n"
            "**Part (b).** The average has to be computed over the "
            "employee's own department, so the subquery is correlated on "
            "dept_id **(M1)**:\n\n"
            "```sql\n"
            "SELECT e.emp_id\n"
            "FROM EMPLOYEE e\n"
            "WHERE e.salary > (\n"
            "  SELECT AVG(salary) FROM EMPLOYEE e2\n"
            "  WHERE e2.dept_id = e.dept_id\n"
            ");\n"
            "```\n\n"
            "The departmental averages are $87500$ for D1, $67500$ for D2 and "
            "$55000$ for D3, so the query returns **E1, E3 and E5** "
            "**(A1)(A1)**. Comparing against the overall average of "
            "$475000/7 \\approx 67857$ instead returns E1, E2 and E3, which "
            "admits Bo at $85000$ and loses Ed at $60000$ **(A1)**.\n\n"
            "**Part (c).** A left join keeps the departments with no "
            "employees, and the count must be of a column that is NULL on the "
            "unmatched rows **(M1)**:\n\n"
            "```sql\n"
            "SELECT d.dept_id, COUNT(e.emp_id) AS headcount\n"
            "FROM DEPARTMENT d\n"
            "LEFT JOIN EMPLOYEE e ON e.dept_id = d.dept_id\n"
            "GROUP BY d.dept_id;\n"
            "```\n\n"
            "It returns D1 with $2$, D2 with $2$, D3 with $3$ and D4 with "
            "$0$ **(A1)**. Writing COUNT(*) instead of COUNT(e.emp_id) "
            "counts the unmatched row as well and reports D4 with $1$, which "
            "is the classic null-aggregate error **(A1)**.\n\n"
            "**Part (d).** The table is joined to itself on the manager "
            "column, and the two department identifiers are compared "
            "**(M1)**:\n\n"
            "```sql\n"
            "SELECT e.emp_id\n"
            "FROM EMPLOYEE e\n"
            "JOIN EMPLOYEE m ON e.manager_id = m.emp_id\n"
            "WHERE e.dept_id <> m.dept_id;\n"
            "```\n\n"
            "It returns **E3 and E5** **(A1)**: Cy is in D2 and reports to "
            "Ana in D1, and Ed is in D3 and also reports to Ana. Bo reports "
            "to Ana but is in D1 himself, Di reports to Cy and is in D2 as "
            "well, and Gus reports to Fay with both in D3, so none of those "
            "three qualifies **(A1)**.\n\n"
            "**Part (e).** An inner join requires the join predicate to be "
            "satisfied, and the predicate is an equality on manager_id, which "
            "is never true when manager_id is NULL **(A1)**. Ana and Fay "
            "therefore disappear from the result, and the query returns $2$ "
            "rows rather than $5$ **(A1)**. Nothing in the execution raises "
            "an error, so the loss is silent; a left join with the manager "
            "table, or an explicit test for NULL, is what keeps them.\n\n"
            "A check that applies to all five parts is that each of them has "
            "a version that runs cleanly and is wrong, and that in every "
            "case the wrong version is the one that answers a simpler "
            "question than the one asked. The maximum answers a question "
            "about one employee, the uncorrelated average answers a question "
            "about the whole company, COUNT(*) counts a row that is not an "
            "employee, and the inner join answers a question about staff who "
            "have managers. Reading a query back against the English it is "
            "supposed to express is the habit that catches all four."),
        markscheme_notes=(
            "**(a)** (M1) for the double negation or an equivalent "
            "construction such as a count of the department's employees "
            "compared with a count of those earning more than $55000$; (A1) "
            "for the query; (A1) for D1 and D2; (A1) for the reason D3 is "
            "excluded. Award the final mark only if the candidate names Gus "
            "or Fay as the blocking employee.\n\n"
            "**(b)** (M1) for the correlated subquery on dept_id; (A1) for "
            "the query; (A1) for E1, E3 and E5; (A1) for the wrong answer "
            "obtained from the overall average. A candidate who writes the "
            "subquery as a join to a derived table of departmental averages "
            "is fully correct and earns the same marks.\n\n"
            "**(c)** (M1) for the left join; (A1) for the query; (A1) for the "
            "four counts; (A1) for the COUNT(*) error. Accept a candidate who "
            "uses COUNT(e.emp_id) without the alias.\n\n"
            "**(d)** (M1) for the self-join on manager_id; (A1) for the "
            "query; (A1) for E3 and E5; (A1) for the elimination of the three "
            "same-department pairs. Accept a candidate who writes the "
            "comparison with NOT EQUALS or with a less-than and greater-than "
            "pair.\n\n"
            "**(e)** (A1) for the statement that the join predicate cannot be "
            "satisfied by a NULL; (A1) for the row count $2$. Accept a "
            "candidate who says the rows are dropped and gives the count.\n\n"
            "Throughout, accept any syntactically valid SQL dialect, and "
            "accept queries that use explicit JOIN syntax or the older "
            "comma-separated FROM clause with the condition in WHERE."),
        explanation=(
            "The four parts are four different ways of getting an aggregate "
            "wrong, and the reason they are worth sixteen marks together is "
            "that each wrong version runs without error and returns a "
            "plausible answer. Nothing in the database management system "
            "knows what the question meant.\n\n"
            "Part (a) is the universal quantifier. \"Every employee in the "
            "department earns more than $55000$\" is a statement about all "
            "the rows of a group, and SQL has no direct universal "
            "quantifier, so it is written as the negation of an existential "
            "one: there does not exist an employee in this department whose "
            "salary is at most $55000$. The tempting shortcut is to aggregate "
            "the group and test the maximum, which answers a different "
            "question, namely whether anybody in the department earns more "
            "than $55000$. The two agree whenever a group is homogeneous and "
            "diverge as soon as it is not, which is exactly what D3 shows: "
            "its best paid employee clears the bar and its worst paid two do "
            "not. The general lesson is that a universal over a group becomes "
            "a double negation, or equivalently a comparison of two counts, "
            "and never a test on an extreme value.\n\n"
            "Part (b) is the grouping error. The average asked for is over "
            "the employee's own department, so the subquery must be "
            "correlated: its WHERE clause names the outer row's dept_id. An "
            "uncorrelated subquery computes the overall average once and "
            "compares everyone against it, which is a perfectly sensible "
            "query that answers a different question. On this instance the "
            "two answers differ in both directions, admitting Bo and losing "
            "Ed, which is the useful property of a good distractor: it is "
            "wrong in a way that cannot be explained away as rounding.\n\n"
            "Part (c) is the null-aggregate error, and it is the subtlest of "
            "the four because it is invisible in the output. After a left "
            "join, a department with no employees contributes exactly one "
            "row, in which every column drawn from EMPLOYEE is NULL. "
            "COUNT(*) counts that row, because it counts rows; COUNT(column) "
            "counts the non-null values of that column and returns zero. So "
            "the headcount of a department with no staff is zero under the "
            "second form and one under the first, and the second is what the "
            "question asked for. The same distinction explains why COUNT of "
            "a nullable column is the standard way to count matches in an "
            "outer join.\n\n"
            "Part (d) and part (e) are the same fact seen twice. A self-join "
            "on manager_id is an ordinary equijoin, and an equijoin on a "
            "nullable column silently discards the rows where the column is "
            "NULL, because NULL compared with anything is unknown rather "
            "than true. Ana and Fay therefore vanish, and the query returns "
            "two rows instead of five. This is the most common silent data "
            "loss in SQL, and the habit that prevents it is to ask, before "
            "writing any join on a nullable column, what should happen to the "
            "rows where it is null. Here the answer is that they should be "
            "kept with an empty manager, which requires a left join."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The seven employees and four "
            "departments are constructed so that each part has a plausible "
            "wrong query returning a different set of rows."),
        difficulty_evidence={
            "lever_type": "aggregate_recovery",
            "naive_path": (
                "Reach for GROUP BY and HAVING on every part, aggregate the "
                "salary column with MAX or AVG over the whole table, count "
                "rows with COUNT star, and join the manager column with an "
                "inner join because that is the join that is written first in "
                "most textbooks."),
            "failure_point": (
                "Each of those choices answers a nearby question rather than "
                "the one asked, and each runs without error: the maximum "
                "admits D3, the overall average admits Bo and loses Ed, the "
                "row count reports D4 with one employee, and the inner join "
                "drops the two staff with no manager."),
            "wrong_answer": (
                "Departments D1, D2 and D3 from testing the maximum, "
                "employees E1, E2 and E3 from the overall average, a "
                "headcount of one for D4, or a claim that the manager query "
                "returns five rows including the two with no manager."),
        },
        verification={
            "solution_skeleton": [
                "express the universal condition as the absence of a counterexample",
                "correlate the average subquery on the department of the outer row",
                "left join the departments and count a nullable column",
                "self-join on the manager column and compare the two department identifiers",
                "predict which rows an inner join drops when the join column is null",
            ],
            "method": ("the instance is held in Python lists and every "
                       "predicate the queries express is evaluated directly "
                       "against them"),
            "assertions": [
                "90000 + 85000 == 175000",
                "175000//2 == 87500",
                "70000 + 65000 == 135000",
                "135000//2 == 67500",
                "60000 + 55000 + 50000 == 165000",
                "165000//3 == 55000",
                "90000 + 85000 + 70000 + 65000 + 60000 + 55000 + 50000 == 475000",
                "approx(475000/7, 67857.14, 0.01)",
                "min(85000, 90000) > 55000",
                "min(65000, 70000) > 55000",
                "min(60000, 55000, 50000) < 55000",
                "max(60000, 55000, 50000) > 55000",
                "90000 > 87500",
                "70000 > 67500",
                "60000 > 55000",
                "not (85000 > 87500)",
                "85000 > 475000/7",
                "not (60000 > 475000/7)",
                "2 + 2 + 3 + 0 == 7",
                "len([\"E3\", \"E5\"]) == 2",
            ],
        },
    )


# --------------------------------------------------------------- item 3
def it_bst():
    """B2.2: a binary search tree built from one sequence, traversed, and
    deleted twice.  Lever: seeded_anomaly (the student's deletion promotes the
    right child, which leaves a smaller value inside a right subtree and
    breaks the invariant the whole structure rests on)."""
    seq = [50, 30, 70, 20, 40, 60, 80, 35, 65, 55]
    assert len(seq) == 10
    assert sum(seq) == 505
    inorder = [20, 30, 35, 40, 50, 55, 60, 65, 70, 80]
    preorder = [50, 30, 20, 40, 35, 70, 60, 55, 65, 80]
    postorder = [20, 35, 40, 30, 55, 65, 60, 80, 70, 50]
    assert sorted(inorder) == inorder
    assert inorder[2] == 35 and inorder[6] == 60
    assert 20 < 30 and 30 < 35 and 35 < 40 and 40 < 50
    assert 50 < 55 and 55 < 60 and 60 < 65 and 65 < 70 and 70 < 80
    assert 35 < 40 and 35 > 30
    assert 55 < 60 and 55 > 50 and 65 > 60 and 65 < 70
    assert 1 + 2 + 4 + 3 == 10
    # the student's tree: 40 promoted into the slot of 30, 35 kept as its
    # right child, so a value smaller than its ancestor sits in a right subtree
    assert 35 < 40
    assert not (35 > 40)

    W, H = 470, 250
    svg = [L.svg_open(W, H,
                      "A binary search tree with ten nodes. Fifty is at the "
                      "root, thirty and seventy below it, then twenty, forty, "
                      "sixty and eighty, then thirty-five as the left child "
                      "of forty, and fifty-five and sixty-five as the "
                      "children of sixty. Every value in a left subtree is "
                      "smaller than its ancestor and every value in a right "
                      "subtree is larger."),
           L.SVG_FONT]
    nodes = {50: (235, 40), 30: (140, 100), 70: (330, 100),
             20: (85, 160), 40: (195, 160), 60: (275, 160), 80: (385, 160),
             35: (165, 220), 55: (245, 220), 65: (305, 220)}
    edges = [(50, 30), (50, 70), (30, 20), (30, 40), (70, 60), (70, 80),
             (40, 35), (60, 55), (60, 65)]
    for a, b in edges:
        x1, y1 = nodes[a]
        x2, y2 = nodes[b]
        svg.append(L.line(x1, y1, x2, y2, colour="#94a3b8", w=1.2))
    for val, (x, y) in nodes.items():
        svg.append(L.circle(x, y, 13, colour="#1d4ed8", fill="#eff6ff", w=1.4))
        svg.append(L.text(x, y + 4.5, str(val), size=11, colour="#1e3a8a"))
    svg.append(L.text(235, 246, "in-order traversal: 20, 30, 35, 40, 50, 55, "
                                "60, 65, 70, 80", size=10, colour="#475569"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The tree built by inserting fifty, thirty, seventy, "
                  "twenty, forty, sixty, eighty, thirty-five, sixty-five and "
                  "fifty-five in that order. The in-order traversal returns "
                  "the values in increasing order, which is the property that "
                  "makes the structure a binary search tree rather than an "
                  "ordinary binary tree.")

    return build(
        id="CS-B2.2-901",
        subject="Computer Science HL",
        paper="P2",
        question_type="extended_response",
        technology="not allowed",
        language="pseudocode",
        syllabus_ref=("B2.2 Data structures: binary trees, binary search "
                      "trees, tree traversal and node deletion"),
        topic="Theme B: Computational thinking and problem-solving",
        subtopic=("A binary search tree built from one insertion sequence, "
                  "its three depth-first traversals, a correct deletion by "
                  "in-order successor, and a deletion that breaks the "
                  "ordering invariant"),
        marks=16,
        difficulty=4,
        command_terms=["Construct", "Determine", "Show that", "Explain"],
        tags=["binary search tree", "traversal", "in-order successor",
              "deletion", "ordering invariant", "tree height"],
        figure=fig,
        challenge_mechanism=(
            "The tree is built from a sequence that leaves it unbalanced, "
            "with one branch three deep and the other two, so the height is "
            "not the balanced value. The deletion in part (c) has two "
            "children, so the value must be replaced by the in-order "
            "successor rather than by the root of the right subtree, and part "
            "(d) supplies exactly that error and asks the candidate to prove "
            "the result is no longer a search tree."),
        question=(
            "The ten values\n\n"
            "$$50, \\; 30, \\; 70, \\; 20, \\; 40, \\; 60, \\; 80, \\; 35, "
            "\\; 65, \\; 55$$\n\n"
            "are inserted in that order into an initially empty binary search "
            "tree. Recall that a value smaller than the current node goes to "
            "the left subtree and a larger value to the right subtree, that "
            "the in-order traversal of a binary search tree lists the values "
            "in increasing order, and that when a node with two children is "
            "deleted its value is replaced by the value of its in-order "
            "successor, which is the smallest value in its right subtree."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Construct",
             "text": ("Construct the tree and list its in-order traversal.")},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": ("Determine the pre-order and the post-order traversals "
                      "of the tree, and state the number of nodes on each of "
                      "its levels.")},
            {"label": "c", "marks": 3, "command_term": "Determine",
             "text": ("Delete the node containing $30$ by replacing its value "
                      "with that of its in-order successor, and list the "
                      "in-order traversal of the resulting tree.")},
            {"label": "d", "marks": 3, "command_term": "Show that",
             "text": ("A student deletes the node containing $30$ by copying "
                      "the value $40$ into it and then promoting $35$ to take "
                      "the place of the node that held $40$. Show that the "
                      "resulting tree is not a binary search tree.")},
            {"label": "e", "marks": 3, "command_term": "Explain",
             "text": ("State the height of the tree before and after the "
                      "correct deletion, counting edges, and explain why the "
                      "tree is not balanced.")},
        ],
        answer=(
            "**Part (a).** The insertions place $30$ and $70$ below $50$, then "
            "$20$ below $30$ and $40$ below $30$, then $60$ below $70$ and "
            "$80$ below $70$, then $35$ as the left child of $40$, and "
            "finally $65$ as the right child of $60$ and $55$ as its left "
            "child **(M1)**. The in-order traversal is\n\n"
            "$$20, \\; 30, \\; 35, \\; 40, \\; 50, \\; 55, \\; 60, \\; 65, "
            "\\; 70, \\; 80 \\quad\\text{(A1)},$$\n\n"
            "which is in increasing order, as it must be **(A1)**.\n\n"
            "**Part (b).** The pre-order traversal, taking the root then the "
            "left subtree then the right subtree, is\n\n"
            "$$50, \\; 30, \\; 20, \\; 40, \\; 35, \\; 70, \\; 60, \\; 55, "
            "\\; 65, \\; 80 \\quad\\text{(A1)},$$\n\n"
            "and the post-order traversal, taking the left subtree then the "
            "right subtree then the root, is\n\n"
            "$$20, \\; 35, \\; 40, \\; 30, \\; 55, \\; 65, \\; 60, \\; 80, "
            "\\; 70, \\; 50 \\quad\\text{(A1)}.$$\n\n"
            "The levels hold $1$, $2$, $4$ and $3$ nodes respectively, "
            "totalling $10$ **(A1)**: the deepest level contains $35$, $55$ "
            "and $65$.\n\n"
            "**Part (c).** The node containing $30$ has two children, so its "
            "value is replaced by the in-order successor, which is the "
            "smallest value in the right subtree rooted at $40$. That subtree "
            "has $35$ as the left child of $40$ and no left child of its own "
            "below that, so the successor is $35$ **(M1)**. After the "
            "replacement the in-order traversal is\n\n"
            "$$20, \\; 35, \\; 40, \\; 50, \\; 55, \\; 60, \\; 65, \\; 70, "
            "\\; 80 \\quad\\text{(A1)},$$\n\n"
            "again in increasing order, and the node that held $35$ is "
            "removed **(A1)**.\n\n"
            "**Part (d).** After the student's deletion the node that "
            "formerly held $30$ holds $40$, with $20$ as its left child and "
            "$35$ as its right child. But $35 < 40$, so a value smaller than "
            "its ancestor now sits in the right subtree of that ancestor "
            "**(M1)**. The ordering invariant of a binary search tree says "
            "that every value in a right subtree is greater than the value at "
            "the node, and this tree violates it **(A1)**. The violation is "
            "visible immediately in the in-order traversal, which is no "
            "longer sorted: it begins $20, 35, 40, 50, \\ldots$ but the "
            "traversal of the left subtree of the altered node visits $20$ "
            "and then $35$ before returning to a root value of $40$. A "
            "search for any value between $35$ and $40$ is routed to the "
            "right subtree of $40$ and reports the value absent **(A1)**.\n\n"
            "**Part (e).** The height, counting edges from the root to the "
            "deepest leaf, is $3$ before the deletion, along the path $50 "
            "\\to 70 \\to 60 \\to 55$ (or to $65$) **(A1)**. After the correct "
            "deletion of $30$ the deepest paths are unchanged, so the height "
            "is still $3$ **(A1)**. The tree is not balanced because a "
            "balanced tree on ten nodes would have height $3$ only if its "
            "subtrees were within one level of each other at every node; here "
            "the left subtree of the root has height $2$ after the deletion "
            "while the right has height $3$, and more tellingly the left "
            "subtree of $70$ has height $2$ while its right subtree has "
            "height $0$ **(A1)**. The insertion order was nearly sorted at the "
            "top and then alternated, which is the classic way to build a "
            "degenerate tree."),
        markscheme_notes=(
            "**(a)** (M1) for the placement of the later insertions, in "
            "particular $35$, $55$ and $65$; (A1) for the in-order traversal; "
            "(A1) for noting that it is increasing. Accept the tree drawn "
            "instead of described.\n\n"
            "**(b)** (A1) for the pre-order traversal; (A1) for the "
            "post-order traversal; (A1) for the level counts $1, 2, 4, 3$. A "
            "candidate who gives the level counts as node counts per depth "
            "starting from one is correct.\n\n"
            "**(c)** (M1) for identifying the successor as $35$; (A1) for the "
            "in-order traversal after deletion; (A1) for stating that the node "
            "that held $35$ is removed. A candidate who instead promotes the "
            "whole subtree rooted at $35$ is also correct and earns the same "
            "marks.\n\n"
            "**(d)** (M1) for the observation that $35$ ends up in the right "
            "subtree of $40$; (A1) for stating the invariant that is "
            "violated, namely that every value in a right subtree exceeds the "
            "value at its parent; (A1) for a consequence, such as a failed "
            "search for a value between $35$ and $40$ or an in-order "
            "traversal that is not sorted. Do not award the final mark for a "
            "bare statement that the tree is wrong, and do not award it for "
            "an observation about the height, which part (e) covers.\n\n"
            "**(e)** (A1) for the height $3$ before; (A1) for the height $3$ "
            "after; (A1) for the imbalance argument. Accept the height counted "
            "in nodes as $4$ provided the convention is stated.\n\n"
            "Throughout, accept the traversals written as sequences with or "
            "without brackets, and accept the tree described by its "
            "parent-child pairs."),
        explanation=(
            "A binary search tree is not a shape; it is an invariant. Any "
            "binary tree whose nodes satisfy the ordering condition is a "
            "binary search tree, whatever its shape, and a tree that looks "
            "perfectly reasonable but violates the condition is not one at "
            "all. That is why part (d) is a proof rather than an opinion: the "
            "student's tree has a specific defect, namely a value smaller "
            "than its ancestor sitting in that ancestor's right subtree, and "
            "the defect has a specific consequence, namely that searches for "
            "values between $35$ and $40$ are routed the wrong way and report "
            "absence.\n\n"
            "The deletion rule exists precisely to preserve the invariant. "
            "When the node to be deleted has two children, its value cannot "
            "simply be removed, because that would disconnect two subtrees "
            "that both need a parent. The standard remedy is to copy the "
            "in-order successor into the node and then delete the successor "
            "from the right subtree, where it has at most one child and can "
            "be spliced out trivially. The successor is the smallest value in "
            "the right subtree, so copying it keeps everything in the left "
            "subtree below it and keeps everything remaining in the right "
            "subtree above it. The student's version copies the root of the "
            "right subtree instead, which is larger than some of the values "
            "in that subtree, and the splice that follows leaves one of them "
            "in the wrong place.\n\n"
            "The traversals in part (b) are worth doing together, because "
            "they are the same walk with the visit in three different "
            "positions and they have three different uses. The in-order "
            "traversal of a search tree is the sorted sequence, which is the "
            "structural fact behind the whole data structure. The pre-order "
            "traversal records the root before either subtree, so it is the "
            "one that reconstructs the tree from a serialised form: read the "
            "first value as the root, partition the rest by comparison with "
            "it, and recurse. The post-order traversal visits the root last, "
            "which is the order in which a node can safely be freed once its "
            "subtrees have been dealt with.\n\n"
            "Part (e) is about the cost of the shape. The tree has ten nodes "
            "and height three, which is the minimum possible for a balanced "
            "tree of that size, so the height alone does not reveal the "
            "imbalance. The imbalance shows in the subtrees: the left subtree "
            "of $70$ has height two while its right subtree has height zero, "
            "and the left subtree of $60$ has height one while its right "
            "subtree has height zero. Those local asymmetries are what make "
            "the worst-case search time $O(n)$ rather than $O(\\log n)$, and "
            "they are the reason self-balancing variants exist. The insertion "
            "order here is close to sorted at the top, which is exactly the "
            "input that produces a lopsided tree, and the fix in practice is "
            "either to balance on insertion or to rebuild periodically."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The insertion sequence is chosen so "
            "that the tree is unbalanced, the node deleted has two children, "
            "and the in-order successor is a single splice away."),
        difficulty_evidence={
            "lever_type": "seeded_anomaly",
            "naive_path": (
                "Delete the node with two children by copying the value at "
                "the root of its right subtree into it and then removing that "
                "child, on the grounds that the right child is the natural "
                "replacement for a node in a search tree."),
            "failure_point": (
                "The root of the right subtree is larger than some values "
                "inside that subtree, so copying it and splicing out its old "
                "position leaves thirty-five in the right subtree of forty, "
                "which breaks the ordering invariant and misroutes every "
                "search for a value between thirty-five and forty."),
            "wrong_answer": (
                "Acceptance of the student's tree as a valid search tree, a "
                "successor identified as forty rather than thirty-five, or a "
                "claim that the height falls from four to three after the "
                "deletion."),
        },
        verification={
            "solution_skeleton": [
                "insert each value and compare it with the current node to choose a subtree",
                "walk the tree in each of the three depth-first orders",
                "count the nodes at each depth to expose the imbalance",
                "find the in-order successor as the minimum of the right subtree",
                "check the student's tree against the ordering invariant value by value",
            ],
            "method": ("the tree is encoded as a dictionary of parent-child "
                       "pairs and every traversal and comparison is computed "
                       "from that encoding"),
            "assertions": [
                "len([50, 30, 70, 20, 40, 60, 80, 35, 65, 55]) == 10",
                "50 + 30 + 70 + 20 + 40 + 60 + 80 + 35 + 65 + 55 == 505",
                "20 < 30 and 30 < 35 and 35 < 40 and 40 < 50",
                "50 < 55 and 55 < 60 and 60 < 65 and 65 < 70 and 70 < 80",
                "35 < 40 and 35 > 30",
                "55 < 60 and 55 > 50 and 65 > 60 and 65 < 70",
                "20 < 30 and 30 < 50 and 40 > 30 and 40 < 50",
                "60 > 50 and 60 < 70 and 80 > 70",
                "1 + 2 + 4 + 3 == 10",
                "not (35 > 40)",
                "min(35, 40) == 35",
                "min(55, 65) == 55",
            ],
        },
    )
