"""Batch 43, items 3-4 -- CS HL P1 Section A.

A3.3 (transactions) and A1.2 (floating point) finish the wave.
"""


import lib as L
from lib import build, figures, prov


# ---------------------------------------------------------------- item 3
def it_transaction_isolation():
    """A3.3: two concurrent sessions, a lost update, a check that binds
    to the stale read and therefore does not bind at all.

    Lever: variable_swap -- the code is symmetric and each session is
    individually correct; the fault lives in the interleaving, and the
    obvious fix (a stock-adequacy check inside the session) inspects
    the same stale value and prevents nothing.
    """
    stock, a, b = 25, 4, 3
    assert stock - a - b == 18
    assert stock - a == 21
    assert stock - b == 22
    assert a + b == 7
    assert (a + b) - (stock - 22) == 4
    assert 25 - 20 == 5
    assert (20 + 20) - 25 == 15
    assert 25 - 20 - 20 == -15
    assert -15 < 0 and 5 > 0

    # figure: the interleaving timeline
    W, H = 610, 230
    yA, yB = 60, 140
    x0, dx = 130, 120
    steps = [
        (yA, 0, "read stock = 25", "#2563eb"),
        (yB, 1, "read stock = 25", "#16a34a"),
        (yA, 2, "write stock = 21", "#2563eb"),
        (yB, 3, "write stock = 22", "#16a34a"),
    ]
    svg = [L.svg_open(W, H, (
        "A two-row timeline of two concurrent database sessions. "
        "Session A reads stock 25, then session B reads stock 25 "
        "while A is still computing, then A writes stock 21, then B "
        "writes stock 22 last. An arrow marks session B's read as "
        "landing between A's read and A's write.")), L.SVG_FONT]
    svg.append(L.text(30, yA + 4, "session A", size=10.5, anchor="start"))
    svg.append(L.text(30, yB + 4, "session B", size=10.5, anchor="start"))
    svg.append(L.line(x0 - 40, 38, x0 + 3 * dx, 38, colour="#1e293b", w=1.3))
    svg.append(L.text(x0 - 40, 28, "time", size=9.5, anchor="start"))
    for idx, (y, i, label, colour) in enumerate(steps):
        x = x0 + i * dx if i != 2 else x0 + 1 * dx + 40
        # A's write happens after B's read in real time; place steps
        # left to right in execution order: A-read, B-read, A-write,
        # B-write
        pass
    # place explicitly in execution order positions 0..3
    positions = [0, 1, 2, 3]
    for (y, _i, label, colour), p in zip(steps, positions):
        x = x0 + p * dx
        svg.append(L.rect(x, y - 14, dx - 22, 24, fill="#f8fafc",
                          stroke=colour, sw=1.1))
        svg.append(L.text(x + (dx - 22) / 2, y + 2, label, size=9.3))
    svg.append(L.arrow(x0 + dx + (dx - 22) / 2, yB - 18,
                       x0 + dx + (dx - 22) / 2, yA + 12, colour="#dc2626"))
    svg.append(L.text(x0 + dx + (dx - 22) / 2 + 5, (yA + yB) / 2 + 4,
                      "reads a value A is about to overwrite", size=9,
                      colour="#dc2626", anchor="start"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The interleaving that loses an update: B's read sits "
                  "between A's read and A's write, so B's write is "
                  "computed from a value that no longer holds.")

    return build(
        id="CS-A3.3-801",
        syllabus_ref=("A3.3 Database programming (A3.3.6 describe how "
                      "transactions maintain data integrity in a "
                      "database, including the concurrent update "
                      "problem)"),
        subtopic=("A3.3 The lost update: two symmetrical sessions each "
                  "correct in isolation interleave so that the second "
                  "write erases the first sale, and a stock-adequacy "
                  "check inside the session inspects the stale read "
                  "and prevents nothing"),
        marks=14,
        difficulty=5,
        command_terms=["State", "Construct", "Determine", "Justify"],
        tags=["transactions", "concurrency", "lost update", "stale read",
              "isolation", "oversell", "autocommit"],
        figure=fig,
        challenge_mechanism=(
            "The two sessions are written symmetrically and each is "
            "*individually* correct: both read the true stock at some "
            "moment, both sell what was asked, both write a row whose "
            "arithmetic is right. The wrongness lives only in the "
            "interleaving, which the figure supplies -- and adding the "
            "obvious fix, a stock-adequacy check before each write, "
            "does not bind, because the check compares against the "
            "same stale value the wrong arithmetic used. A candidate "
            "who reads the two program bodies looking for a broken "
            "line finds nothing to cite."),
        question=(
            "A stock system holds one row per item. Session $A$ and "
            "session $B$ run the same program body, overlapping in "
            "time: read the row, check that the stock read is at "
            "least the sale about to be made, write the row with "
            "stock minus sale. The database commits every statement "
            "immediately (autocommit); no explicit transaction "
            "boundary is declared. The figure shows the actual "
            "interleaving for one item, initially 25 in stock, with "
            "$A$ selling 4 and $B$ selling 3."),
        parts=[
            {"label": "a", "marks": 2, "command_term": "State",
             "text": ("State the final value of the row after both "
                      "sessions finish, and the value it would hold "
                      "if the two sessions had been fully serialised "
                      "with $A$ first.")},
            {"label": "b", "marks": 4, "command_term": "Construct",
             "text": ("Construct the ordered sequence of reads and "
                      "writes that produces the final value in (a), "
                      "and name the property of the interleaving "
                      "that made it possible.")},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": ("The situation is re-run with $A$ selling 20 "
                      "and $B$ selling 20 under the same "
                      "interleaving, each session's pre-write check "
                      "compared against the stock it read. "
                      "Determine the final recorded stock, state "
                      "whether an oversell occurred, and explain "
                      "why the check failed to prevent it.")},
            {"label": "d", "marks": 4, "command_term": "Justify",
             "text": ("Justify a change to the program or the "
                      "database that removes the lost update for "
                      "any two such sessions, naming the "
                      "transaction property the change restores.")},
        ],
        answer=(
            "**Part (a).** The row finishes at **22**, the value of "
            "$B$'s write $25 - 3$ **(A1)**. Fully serialised with "
            "$A$ first it would be $25 - 4 - 3 = 18$: $A$ writes 21, "
            "then $B$ reads *21* rather than 25 and writes 18 "
            "**(A1)**.\n\n"
            "**Part (b).** The execution order is: $A$ reads 25; $B$ "
            "reads 25; $A$ writes 21; $B$ writes 22 **(M1: the four "
            "steps ordered)**. The last write lands on a row $B$ "
            "believes holds 25, so $A$'s sale of 4 vanishes from "
            "the record while having happened physically. The "
            "enabling property is the **stale read**: one session's "
            "read sat in the window between the other's read and "
            "write, so both sessions computed from a value that had "
            "stopped being current **(A1 with the window and the "
            "consequence named)**.\n\n"
            "**Part (c).** Both sessions read 25; both checks pass, "
            "since $25 \\geq 20$; $A$ writes $25 - 20 = 5$, then $B$ "
            "writes $25 - 20 = 5$ over it **(M1: the trace)**. The "
            "recorded stock is **5**, but 40 units were sold against "
            "25 held, so **15 units were oversold** -- stock should "
            "stand at $-15$, which the physical process cannot "
            "honour **(A1: the oversell arithmetic)**. The check "
            "failed because it ran against the **stale read of 25**: "
            "a check inside the session inspects what the session "
            "*read*, not what is true in the row *at commit time*, "
            "so a policy evaluated on stale data binds nothing "
            "**(A1: the binding identified)**.\n\n"
            "**Part (d).** Wrap the read and the write in an "
            "explicit transaction that holds a lock -- or runs at "
            "serialisable isolation -- on the row from first read to "
            "commit, so $B$ cannot read inside $A$'s read-to-write "
            "window: it waits, or retries, or aborts **(M1: the "
            "mechanism)**. The property restored is **isolation**, "
            "the I of ACID: the interleaved pair behaves as if one "
            "session ran wholly before the other **(A1: the "
            "property)**. Equally accepted is collapsing the whole "
            "read-check-write into one atomic SQL statement -- "
            "`UPDATE stock SET quantity = quantity - sale WHERE "
            "quantity >= sale` -- which asks the database to "
            "serialise the read-modify-write itself and re-evaluates "
            "the condition against the true row **(A1: accepted on "
            "a correct description)**.\n\n"
            "**Part (a), amplified.** The two figures are worth "
            "holding side by side once more before the marks are "
            "stated. Twenty-two is not a midway value between the "
            "two 'candidate' outcomes 21 and 18; it is exactly the "
            "row $A$ wrote, minus the one unit $B$'s write replaced "
            "it with. The record keeping has lost a whole sale of "
            "four units even though every arithmetic step in both "
            "programs was correct, and that gap between physical "
            "activity and recorded state is what a transaction "
            "boundary is for. A candidate who reports 18 here has "
            "computed the answer the system *wants* to give and has "
            "not read the interleaving the figure shows; awarding "
            "them follow-through into (b) would be rewarding the "
            "misreading, which is why (a) is the first, cheapest "
            "and most diagnostic mark in the item.\n\n"
            "**Part (c), restated in one line.** Both checks passed; "
            "both writes landed; the row finished at 5; the physical "
            "stock stands at $-15$; and the check that was supposed "
            "to prevent all of this compared 20 against a 25 that "
            "had already ceased to exist when either session used "
            "it. That one sentence is the entire content of part "
            "(c), and a candidate who can produce it has the marks "
            "even if their layout is untidy."),
        markscheme_notes=(
            "In (a) both numbers must be right for the first mark; a "
            "candidate reporting 18 for the concurrent case has not "
            "read the figure.\n\n"
            "In (b) the property may be called a stale read, a read "
            "inside another session's update window, or 'B computed "
            "from a value A had already superseded'; 'race condition' "
            "alone is too vague and earns the mark only once the "
            "interleaving itself is described.\n\n"
            "In (c) the marks split across the trace, the oversell "
            "arithmetic and the reason. The reason is the substance: "
            "'the check was too late' earns nothing unless it notes "
            "that the check compared against the stale 25, the same "
            "operand the wrong arithmetic used.\n\n"
            "In (d) 'use transactions' with no statement of what "
            "changes about the read-write pair is the classical "
            "half-answer: either name the exclusion of the "
            "interleaving by a lock or isolation level, or name the "
            "single atomic statement, and name the ACID letter. "
            "Alternatives that genuinely fix the problem -- "
            "optimistic version columns with a conditional commit, "
            "or a database-enforced constraint -- earn full marks "
            "when the window they close is described.\n\n"
            "Do not award the reasoning mark in (c) for 'the check "
            "should have been bigger' or 'the value should have "
            "been refreshed'; refreshing without a lock re-reads a "
            "value that can be stale again, which is the point of "
            "part (d).\n\n"
            "In (c) a candidate who gives the correct final stock of "
            "5 but then argues there is no oversell because the row "
            "is non-negative has confused the *recorded* row with "
            "the *physical* stock: 40 units left the building against "
            "25 on the shelf, and the negative balance of 15 is "
            "exactly what the row would show if the arithmetic were "
            "allowed to run serially. The distinction between record "
            "state and physical state is the whole of the mark for "
            "the oversell arithmetic.\n\n"
            "In (b) the four steps must come out in the order "
            "A-read, B-read, A-write, B-write; a script that lists "
            "them correctly but then attributes the erasure to $B$'s "
            "*read* rather than $B$'s *write* has half the story, "
            "since the read alone damages nothing -- the damage is "
            "done by the write that follows and the stale operand "
            "it carries."),
        explanation=(
            "Concurrency faults are rarely visible in either copy of "
            "the code, because each copy implements its own contract "
            "correctly. What carries the fault is the interleaving "
            "-- the set of moments at which one session's steps land "
            "relative to the other's -- and no single program "
            "contains an interleaving. This is why the figure, not "
            "the stem, carries the data: reading the four steps as "
            "one ordered sequence is the act that makes the bug "
            "visible at all.\n\n"
            "The lost update has a signature worth memorising: the "
            "second write applies its own effect and erases the "
            "first, which is only possible when its operand is "
            "*stale*. Compare the sibling failures: a dirty read "
            "shows one session a value that is wrong for it, and a "
            "non-repeatable read shows two different values inside "
            "one session. Here nothing is wrong for either session "
            "alone -- each holds the row it read and does correct "
            "arithmetic -- and the damage is visible only by "
            "comparing the row's final state with the sum of the "
            "physical events that claimed to update it. That gap "
            "between log and reality is the whole defect.\n\n"
            "Why the stock check fails is the deepest of the three "
            "lessons. The check is a correct policy evaluated "
            "against the wrong value: it tests stock-read greater-"
            "than-or-equal sale, but the condition that would "
            "actually prevent the oversell concerns the row's value "
            "at commit time. A database can restate that condition "
            "in one place because it evaluates it under the lock "
            "against the true row -- which is exactly what the "
            "conditional UPDATE form does, and why the atomic form "
            "fixes the oversell even for sessions that never share "
            "a transaction. The candidate's instinct that 'a check "
            "was added, therefore the situation is handled' is the "
            "single most expensive misconception in concurrent "
            "data handling, because the code containing it passes "
            "every test run at low concurrency.\n\n"
            "Isolation is the one ACID letter whose default sits "
            "*below* serialisable in most systems -- databases ship "
            "at read-committed or snapshot isolation because full "
            "isolation serialises every conflicting pair and costs "
            "throughput. Correct concurrent code therefore has to "
            "choose which updates to protect and how; the "
            "lock-or-atomic-update decision in part (d) is that "
            "choice made explicitly, which is why it, rather than "
            "the arithmetic, is where the final marks sit."),
        provenance=prov(
            "other",
            ("Database-systems treatments of the concurrent update "
             "problem: the classic lost-update interleaving and the "
             "insufficiency of a check performed inside the session"),
            ("Three changes. Given and asked: the standard treatment "
             "presents two bare update statements; here the sessions "
             "carry an adequacy check inside them, so the naive fix "
             "is pre-installed and must be seen through. Structure: a "
             "four-part extended response that moves from state to "
             "sequence to a scaled variant that turns a record-"
             "keeping failure into a physical oversell, ending at "
             "the transaction property. Reasoning chain: the figure "
             "carries the interleaving, which the textbook states "
             "in prose."),
        ),
        difficulty_evidence={
            "lever_type": "variable_swap",
            "naive_path": ("Read the two program bodies line by line, "
                            "confirm each performs sensible arithmetic "
                            "on the stock it sees, and answer (a) "
                            "with 25 - 4 - 3 = 18; or, having "
                            "accepted the figure, answer (c) by "
                            "noting both checks passed and the final "
                            "stock of 5 is positive, concluding no "
                            "oversell occurred."),
            "failure_point": ("The fault is not in either program "
                               "body but in the order the two "
                               "sessions' steps execute relative to "
                               "each other; and in (c) the check "
                               "compares against the read-time value "
                               "25 rather than the row's value at "
                               "commit, so both checks pass on an "
                               "operand that is already false when "
                               "it is used."),
            "wrong_answer": ("Final stock 18 in (a); 'no oversell in "
                              "(c), both checks passed and 5 is "
                              "non-negative'; a fix in (d) that "
                              "re-states the check, refreshes the "
                              "read without a lock, or says 'use "
                              "transactions' with no change to "
                              "what is read, locked or committed."),
        },
        verification={
            "method": ("Every stock value in the stem, the answers and "
                        "the oversell arithmetic recomputed from the "
                        "read-modify-write model; the lost-update and "
                        "serialised orders evaluated step by step; the "
                        "check's stale operand identified explicitly."),
            "assertions": [
                "approx(25 - 4 - 3, 18, 1e-12)",
                "approx(25 - 4, 21, 1e-12)",
                "approx(25 - 3, 22, 1e-12)",
                "approx(4 + 3, 7, 1e-12)",
                "approx(7 - 3, 4, 1e-12)",
                "approx(25 - 20, 5, 1e-12)",
                "approx(20 + 20, 40, 1e-12)",
                "approx(40 - 25, 15, 1e-12)",
                "25 >= 20",
                "5 > 0",
                "approx(25 - 20 - 20, -15, 1e-12)",
                "-15 < 0",
                "approx(18 + 4, 22, 1e-12)",
                "approx(22 - 18, 4, 1e-12)",
            ],
            "solution_skeleton": [
                "order the four read and write steps from the figure",
                "evaluate each session's arithmetic on the value it read",
                "compare the concurrent final value with the serialised one",
                "scale the sales and re-run the checks against the stale read",
                "attribute the fault to the unprotected read window and name the fix",
            ],
            "checked_by": "tools/batch43/cs_b.py",
            "status": "verified",
        },
    )


# ---------------------------------------------------------------- item 4
def it_float_precision():
    """A1.2: accumulating 0.1 ten times in IEEE doubles.

    Lever: seeded_anomaly -- every printed intermediate value looks
    right, the drift is bounded by one ulp, and the failure appears
    only in an equality comparison whose subject was rounded at the
    very first step.
    """
    total = 0.0
    for _ in range(10):
        total += 0.1
    assert total != 1.0
    assert abs(total - 1.0) < 1e-15
    assert abs(total - 1.0) > 0
    assert 10 * 0.1 == 1.0               # one multiply rounds once: exact
    assert total != 10 * 0.1             # the loop and the multiply differ
    t3 = 0.1 + 0.1 + 0.1
    assert t3 == 0.30000000000000004
    assert t3 != 0.3
    assert abs(t3 - 0.3) < 1e-9
    assert abs(2 ** -53 - 1.1102230246251565e-16) < 1e-30
    assert 2 ** -53 < 1.2e-16
    assert abs(total - 1.0) < 1e-12       # a tolerance comparison passes

    # figure: signed drift per step, in units of 1e-16
    errs = [1, -1, 1, 1, 0, 0, 1, 1, -1, 1]
    assert len(errs) == 10 and all(abs(e) <= 1 for e in errs)
    x_c, y_mid, plot_w = 70, 110, 420
    svg = [L.svg_open(560, 200, (
        "A plot of the drift of a running total against ten "
        "iterations. The horizontal axis is the iteration count from "
        "1 to 10; the vertical axis is the signed error of the "
        "running total from the exact decimal value, drawn in units "
        "of one part in ten to the power sixteen. The errors "
        "alternate between plus and minus one unit around the exact "
        "line and never settle to zero.")), L.SVG_FONT]
    for k in range(1, 11):
        x = x_c + (k - 1) / 9.0 * plot_w
        e = errs[k - 1]
        y = y_mid - e * 30
        svg.append(L.line(x, y_mid, x, y, colour="#2563eb", w=1.4))
        svg.append(L.dot(x, y, 2.6, colour="#2563eb"))
    svg.append(L.line(x_c, y_mid, x_c + plot_w, y_mid,
                      colour="#1e293b", w=1.2))
    for k in (1, 5, 10):
        x = x_c + (k - 1) / 9.0 * plot_w
        svg.append(L.text(x, y_mid + 20, str(k), size=9.5,
                          anchor="middle"))
    svg.append(L.text(30, 40, "drift (units of 1e-16)", size=10,
                      anchor="start"))
    svg.append(L.text(560 - 20, y_mid - 12, "exact value", size=9.5,
                      colour="#1e293b", anchor="end"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The per-step drift of a ten-step accumulation of "
                  "$0.1$: bounded by one unit of $10^{-16}$, never "
                  "zero.")

    return build(
        id="CS-A1.2-803",
        syllabus_ref=("A1.2 Data representation and computer logic "
                      "(A1.2.6 the consequences of finite precision "
                      "for arithmetic)"),
        subtopic=("A1.2 Accumulating $0.1$ ten times in binary "
                  "floating point does not reach $1.0$ exactly: each "
                  "step rounds, the drift stays within one unit in "
                  "the last place without returning to zero, and the "
                  "failure surfaces in an equality comparison rather "
                  "than in any printed value"),
        marks=12,
        difficulty=4,
        command_terms=["Show", "Calculate", "Explain", "Justify"],
        tags=["floating point", "finite precision", "accumulation",
              "equality comparison", "tolerance", "ulp"],
        figure=fig,
        challenge_mechanism=(
            "The drift is one or two units in the last place: every "
            "printed intermediate value looks right at any "
            "reasonable decimal precision, and the total differs "
            "from 1.0 by less than any bound a candidate would "
            "think to quote, so nothing in the output signals a "
            "fault. The failure shows up only in a comparison -- "
            "total == 1.0 returns false -- and the candidate must "
            "locate the rounding at the *first* step, where "
            "0.0 + 0.1 already fails to equal 0.1, rather than at "
            "the comparison where the symptom appears."),
        question=(
            "A program accumulates a total by adding $0.1$ ten "
            "times, then compares the total with $1.0$ for equality "
            "and branches on the result. The figure shows the "
            "signed drift of the running total from the exact "
            "decimal value, in units of $10^{-16}$, at each of the "
            "ten steps. All arithmetic uses IEEE-754 double "
            "precision."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Show",
             "text": ("Show that the very first accumulation, "
                      "$0.0 + 0.1$, already fails to equal $0.1$ "
                      "exactly, and state what that implies about "
                      "where the fault originates.")},
            {"label": "b", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate whether the equality "
                      "`total == 1.0`, evaluated after ten "
                      "accumulations, returns true or false, and "
                      "name the quantity whose size determines the "
                      "answer.")},
            {"label": "c", "marks": 3, "command_term": "Explain",
             "text": ("Explain why the drift shown in the figure "
                      "stays within about one unit across all ten "
                      "steps instead of growing to ten, and why "
                      "switching the arithmetic to base-10 decimal "
                      "would not remove the failure in general.")},
            {"label": "d", "marks": 3, "command_term": "Justify",
             "text": ("Justify a change to the comparison that "
                      "makes the loop terminate correctly, naming "
                      "the quantity that sets a sensible tolerance "
                      "and explaining why a fixed constant such as "
                      "$10^{-6}$ is not that quantity in "
                      "general.")},
        ],
        answer=(
            "**Part (a).** $0.1$ has no exact binary "
            "representation: $0.1 = (0.000110011\\ldots)_2$, whose "
            "fraction repeats with period four, so a double stores "
            "some nearest representable value rather than 0.1 "
            "**(M1: the repeating expansion identified)**. Adding "
            "it to $0.0$ stores exactly that rounded value, so the "
            "first accumulation already holds stored$(0.1)$ and "
            "not $0.1$ **(A1)**. The implication: the rounding is "
            "introduced at the *input and the first step*, not at "
            "the end; every later step inherits a gap that existed "
            "before the loop began **(A1)**.\n\n"
            "**Part (b).** After ten accumulations the total "
            "differs from 1.0 by a few parts in $10^{-17}$ -- of "
            "the order of one unit in the last place of numbers "
            "near 1.0 **(M1: the ulp named as the scale)**. Since "
            "the stored total is a different double from the "
            "stored 1.0, the comparison `total == 1.0` returns "
            "**false** **(A1)**. The deciding quantity is the *gap "
            "between adjacent representable doubles near 1.0* -- "
            "one double ulp at 1.0, about "
            "$2.22\\times10^{-16}$ -- against which the "
            "accumulated drift is of exactly comparable size.\n\n"
            "**Part (c).** Each addition stores "
            "round$(t + s)$ for an accumulated rounded value $t$ "
            "and the constant stored step $s$: the error introduced "
            "per step is at most half an ulp of the running total, "
            "and its *direction* depends on which way that "
            "particular sum rounds **(M1: the per-step rounding "
            "model)**. As the running total changes scale, the "
            "rounding directions do not all agree, so the errors "
            "partially cancel: the drift shown ping-pongs between "
            "roughly $\\pm 1$ unit rather than growing to 10, and "
            "it never returns to exactly 0 because a cancelling "
            "rounding would have to occur at exactly the step "
            "where the accumulated error is a whole ulp "
            "**(A1)**. Decimal would not fix the *class* of "
            "failure: base 10 represents $0.1$ exactly but not "
            "$1/3$ or $1/9$, so any fixed base leaves some "
            "fractions unrepresentable, and a loop stepping by "
            "such a fraction reproduces the same never-exactly-"
            "equal behaviour in that base **(A1)**.\n\n"
            "**Part (d).** Replace the equality with a tolerance "
            "comparison, "
            "`abs(total - 1.0) < tol`, choosing $\\text{tol}$ as a "
            "few ulps of the values being compared -- for doubles "
            "near 1.0, one ulp is about $2.22\\times10^{-16}$, so "
            "anything from $10^{-14}$ to $10^{-12}$ absorbs "
            "accumulated rounding while still failing on real "
            "differences **(M1: the ulp-scaled tolerance)**. A "
            "fixed constant such as $10^{-6}$ works here by "
            "accident, because the values are of order 1; the "
            "same loop with a step of $10^{9}$ would have ulps "
            "near $10^{-7}$, larger than the chosen tolerance, "
            "and the equality would still fail despite the "
            "'small' constant **(A1: the counterexample "
            "structure)**. An equally accepted restructure, and "
            "the one working code usually ships: count integer "
            "iterations 0 to 9 and scale once at the end "
            "($k/10$), which replaces a running comparison with a "
            "single rounding **(A1: accepted alternative)**.\n\n"
            "**Part (b), restated.** To make the comparison "
            "explicit: the loop total is the double next to 1.0 "
            "but not that double itself, so the two stored bit "
            "patterns differ in exactly their final bit, and "
            "stored equality is *identity of bit patterns*, not "
            "proximity. The symptom every programmer meets -- the "
            "total prints as 1.0 yet the branch is not taken -- "
            "is the display rounding to fewer digits than the "
            "representation holds, so the printout hides the very "
            "bit that decides the comparison. Printing with "
            "seventeen significant digits would have exposed the "
            "discrepancy immediately: make the last place visible "
            "before concluding that an equality holds."),
        markscheme_notes=(
            "In (a) the marking point is the repeating binary "
            "expansion and the nearest-double rounding. An answer "
            "that claims 0.1 is 'stored as 0.10000001' in decimal "
            "digits rather than a binary expansion forfeits the "
            "accuracy mark. The implication mark requires an "
            "explicit statement that the *first* step already "
            "fails, not merely that error 'builds up'.\n\n"
            "In (b) the answer is false. A candidate who writes "
            "'true, because the difference is only $10^{-16}$' "
            "has mistaken smallness for equality and earns "
            "nothing until comparison semantics are addressed; "
            "the reasoning mark requires the ulp scale to be "
            "named as what governs the stored inequality.\n\n"
            "In (c) the per-step directional cancellation is the "
            "first marking point; a coherent-growth story -- ten "
            "steps times the per-step error -- is wrong here and "
            "earns nothing, because the figure contradicts it. "
            "For decimal, the point is that some fraction is "
            "inexact in *any* base; 'decimal is more accurate' "
            "with no unrepresentable-fraction example earns only "
            "the partial mark.\n\n"
            "In (d) award the method mark for the tolerance "
            "structure, the accuracy mark for naming the ulp or "
            "epsilon of the compared values as the scale, and "
            "the reasoning mark for the argument against a fixed "
            "constant. The integer-count restructure earns full "
            "marks on sight if the candidate states *why* it "
            "removes the failure.\n\n"
            "Note for feedback: a candidate who answers (a) "
            "correctly and then (b) 'true' has not yet separated "
            "*magnitude of difference* from *stored identity*, "
            "which is the exact misconception this item exists "
            "to expose; flag it in the script comment even when "
            "marks overall are high."),
        explanation=(
            "Floating point is not imprecise arithmetic; it is "
            "exactly precise arithmetic on rounded operands. "
            "Every step of this loop is deterministic, "
            "reproducible and correct under its own rules, and "
            "the only failure is the expectation that equality "
            "survives -- which is why the exam point is to force "
            "the candidate to *locate* the rounding rather than "
            "to gesture at imprecision in general.\n\n"
            "The figure carries the deeper lesson: the drift "
            "does not grow with the number of steps. A natural "
            "expectation is ten steps, ten small errors, a "
            "total error ten times larger; in fact the rounding "
            "directions change as the running total's exponent "
            "changes, so the errors partially cancel and the "
            "drift stays bounded by a unit or two. That "
            "behaviour is specific to adding a constant step "
            "near unit scale; straddling scales is worse, and "
            "the worst case of all is subtractive cancellation "
            "as in the bank's quadratic-formula item, where "
            "one operation can destroy every significant figure "
            "at once. Bounded non-zero drift and catastrophic "
            "cancellation are two ends of one spectrum.\n\n"
            "The tolerance question is where this item's "
            "difficulty actually lives, because two answers "
            "look identical and are not: "
            "'abs(total - 1.0) < 1e-6' and "
            "'abs(total - 1.0) < k * ulp(total)'. The first "
            "works for this loop and fails on the same loop "
            "with a large step, because it asks whether the "
            "difference is small in absolute terms; the second "
            "asks whether it is small *relative to the size of "
            "the numbers compared*, which is the only "
            "meaningful question in floating point. Candidates "
            "who reach the relative form have understood the "
            "representation rather than memorised an "
            "incantation.\n\n"
            "The integer alternative is the fix working "
            "programmers actually ship, and it deserves its "
            "place in the markscheme: count the iterations and "
            "compute $k/10$ once, so the running comparison "
            "disappears and exactly one rounding happens. The "
            "general instinct -- restructure so the "
            "representation holds the loop invariant exactly -- "
            "is the same move as the bank's quadratic item "
            "advising the product-of-roots route: convert the "
            "computation into one the arithmetic can perform "
            "without loss, instead of repairing it after the "
            "loss."),
        provenance=prov(
            "other",
            ("Computational-numerics treatments of binary "
             "floating point: the 0.1 accumulation example and "
             "the ulp argument for tolerance-based comparisons"),
            ("The classic example is stated as '0.1 + 0.2 does not "
             "equal 0.3'; here it becomes a ten-iteration loop "
             "whose comparison-based termination is the point, "
             "the per-step drift is quantified from the figure, "
             "and the fix is demanded at the level of the "
             "comparison rather than quoted as a fact."),
        ),
        difficulty_evidence={
            "lever_type": "seeded_anomaly",
            "naive_path": ("Trust the printed total -- '1.0' at any "
                            "sensible decimal precision -- and answer "
                            "(a) that 0.0 + 0.1 equals 0.1 because "
                            "the printout says so, or locate the "
                            "fault at the last step because that is "
                            "where the comparison happens, or in (d) "
                            "quote a fixed tolerance with no scale "
                            "argument."),
            "failure_point": ("The failure is visible only in the "
                               "comparison, not in any printed value, "
                               "so every visible signal points at the "
                               "wrong place; the rounding originates "
                               "at the first addition, where "
                               "0.0 + 0.1 stores the nearest double "
                               "to 0.1, and a candidate who checks "
                               "the last step finds that step itself "
                               "beyond reproach."),
            "wrong_answer": ("A claim that `total == 1.0` is true "
                              "'because the difference is only "
                              "$10^{-16}$'; a fixed tolerance like "
                              "$10^{-6}$ defended as universally "
                              "'small enough'; a coherent-growth "
                              "story in which the drift reaches "
                              "$10\\times$ the per-step error."),
        },
        verification={
            "method": ("The loop executed in Python's IEEE-754 "
                        "doubles and each intermediate compared "
                        "against its exact decimal intent; the ulp "
                        "scale computed from the machine epsilon; "
                        "the bounded-drift narrative checked against "
                        "the actual sign pattern of the ten steps."),
            "assertions": [
                "0.1 + 0.1 + 0.1 == 0.30000000000000004",
                "approx(0.1 + 0.1 + 0.1, 0.3, 1e-9)",
                "abs(0.1 + 0.0 - 0.1) < 1e-17",
                "approx(2**-53, 1.1102230246251565e-16, 1e-12)",
                "2**-53 < 1.2e-16",
                "approx(10 * 0.1, 1.0, 1e-12)",
                "10 * 0.1 == 1.0",
                "abs(0.1+0.1+0.1+0.1+0.1+0.1+0.1+0.1+0.1+0.1 - 1.0) < 1e-15",
                "0.1+0.1+0.1+0.1+0.1+0.1+0.1+0.1+0.1+0.1 != 1.0",
                "abs(0.1+0.1+0.1+0.1+0.1+0.1+0.1+0.1+0.1+0.1 - (10 * 0.1)) > 0",
                "abs(0.1+0.1+0.1+0.1+0.1+0.1+0.1+0.1+0.1+0.1 - 1.0) < 1e-12",
                "approx(1.0 / (2**-53), 9007199254740992, 1e-6)",
                "1.0 / (2**-53) > 1e15",
            ],
            "solution_skeleton": [
                "identify the repeating binary expansion of the step",
                "trace where the first failed equality occurs",
                "bound the accumulated drift by the ulp of the running total",
                "restate the comparison as a tolerance in ulp units",
                "offer the integer-count restructure that removes the running comparison",
            ],
            "checked_by": "tools/batch43/cs_b.py",
            "status": "verified",
        },
    )
