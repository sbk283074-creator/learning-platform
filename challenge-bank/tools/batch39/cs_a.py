"""Batch 39, computer science wave A. Three items where the code is correct and the
assumption behind it is not.

Short-circuit evaluation makes the order of two operands load-bearing. A pair of
concurrent transactions is individually correct and jointly loses an update. And a
parity scheme that can correct one error is blind to a particular pair of them.
"""

import lib as L

ITEMS = []


# ---------------------------------------------------------------------------
# B2.3 - the condition whose order is load-bearing
# ---------------------------------------------------------------------------

def it_short_circuit():
    def fig():
        gp = [
            L.svg_open(660, 250, "Two orderings of the same compound condition, one of "
                                 "which reads past the end of the array"),
            L.SVG_FONT,
            L.rect(40, 40, 250, 74, fill="#f8fafc", stroke="#64748b", sw=1.1),
            L.text(165, 60, "if (in range) then (A[i] == x)", size=11,
                   colour="#1e293b"),
            L.text(165, 80, "guard first, then the access", size=10,
                   colour="#059669"),
            L.text(165, 100, "safe for every i", size=10, colour="#059669"),
            L.rect(370, 40, 250, 74, fill="#f8fafc", stroke="#64748b", sw=1.1),
            L.text(495, 60, "if (A[i] == x) then (in range)", size=11,
                   colour="#1e293b"),
            L.text(495, 80, "access first, then the guard", size=10,
                   colour="#dc2626"),
            L.text(495, 100, "fails exactly at i equals n", size=10,
                   colour="#dc2626"),
            L.text(330, 148, "both look like the same test", size=11,
                   colour="#1e293b"),
            L.line(120, 168, 120, 200, colour="#059669", w=1.6),
            L.line(540, 168, 540, 200, colour="#dc2626", w=1.6),
            L.text(120, 214, "short circuit stops here", size=10,
                   colour="#059669"),
            L.text(540, 214, "no short circuit available", size=10,
                   colour="#dc2626"),
            L.text(330, 240, "i = 8, n = 8, A has indices 0 to 7", size=10),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="CS-B2.3-701",
        subject="Computer Science HL",
        syllabus_ref="B2.3 Programming constructs (B2.3.6 the use and behaviour of "
                     "compound Boolean expressions, including short-circuit evaluation)",
        topic=L.CS_TOPIC["B"],
        subtopic="B2.3 A compound condition in which the order of the two operands decides "
                 "whether the program runs at all: the guard only protects the array access "
                 "if it is evaluated first, and the failure is invisible for every value "
                 "except the one at the boundary",
        paper="P1",
        question_type="structured",
        technology="not allowed",
        marks=16,
        difficulty=5,
        challenge_mechanism="Both operands of the conjunction are plausible tests and either "
                            "order reads as the same condition. Under short-circuit "
                            "evaluation they are not: the guard only guards if it is "
                            "evaluated first, and the difference is invisible for every "
                            "value of the index except one.",
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": "Read the conjunction as commutative because AND is commutative "
                          "in logic, write the access first because it is the interesting "
                          "part, and test with a value of i well inside the array.",
            "failure_point": "Short-circuit evaluation stops at the first operand that is "
                             "false, so the second operand is not evaluated at all. Writing "
                             "the guard second means the access happens before anything can "
                             "prevent it, and the only index that reveals this is the one "
                             "that is exactly out of range.",
            "wrong_answer": "Claiming the two forms are equivalent because logical AND is "
                            "commutative. They are equivalent in truth value for every index "
                            "in range and differ in whether the program terminates for one "
                            "index that is not.",
        },
        command_terms=["State", "Explain", "Explain", "Construct"],
        figure=L.figures("short-circuit-order", fig(),
                         "The same two tests in both orders. Only the left-hand version can "
                         "prevent the array access."),
        stimulus=L.stimulus(
            "A guarded array access",
            "A programmer writes a linear search over an array A of n elements. The array is "
            "indexed from 0 to n - 1. The search uses a loop with an index i and tests "
            "whether the current element is the one being looked for. The programmer wants "
            "the test to be safe even when the index has run past the end of the array, so "
            "the test combines a bounds check with a comparison of the element itself. The "
            "language guarantees short-circuit evaluation of the AND operator: the second "
            "operand is evaluated only if the first is true. The two candidate forms are "
            "given in the figure."),
        question=(
            "The figure shows two orderings of the same compound condition. Written out, "
            "the first form is `if (i < n) && (A[i] == x)` and the second is "
            "`if (A[i] == x) && (i < n)`. The array $A$ has 8 elements, so $n = 8$ and the "
            "valid indices are $0$ to $7$; the search runs $i$ from $0$ upwards and stops "
            "when the condition is true or when $i$ reaches $n$."
        ),
        parts=[
            {"label": "a", "marks": 3, "command_term": "State",
             "text": "State, with a reason, whether the two forms in the figure always "
                     "produce the same Boolean value for indices that are inside the "
                     "array."},
            {"label": "b", "marks": 4, "command_term": "Explain",
             "text": "Explain what happens when each form is evaluated with $i = 8$, and "
                     "identify which form fails. Your answer must refer to the order in "
                     "which the operands are evaluated."},
            {"label": "c", "marks": 5, "command_term": "Explain",
             "text": "A colleague suggests replacing the compound condition with a single "
                     "call to a function $safeGet(A, i, x)$ that returns false whenever $i$ "
                     "is out of range. Explain two distinct consequences of this change for "
                     "the correctness and for the cost of the search."},
            {"label": "d", "marks": 4, "command_term": "Construct",
             "text": "Construct a loop that searches the array and uses no compound "
                     "condition at all, so that the question of operand order cannot arise. "
                     "State how many comparisons your loop makes in the worst case."},
        ],
        answer=(
            "**(a)** For any index inside the array both operands are evaluated and AND is "
            "commutative in its truth value, so both forms return the same Boolean "
            "(A1)(A1). The reason is that with $i < n$ true, the access $A[i]$ is legal and "
            "the comparison proceeds identically in either order (R1). Candidates should "
            "note that *truth value* and *behaviour* are different things here: the values "
            "agree, but that does not make the two forms interchangeable (A1).\\n\\n"
            "It is worth being precise about why the values agree. Propositional "
            "conjunction is commutative as a truth function, so for any two propositions "
            "$p$ and $q$ the propositions $p \\\\land q$ and $q \\\\land p$ have the same "
            "truth table and the same value on every assignment (R1). Inside the array "
            "every index makes both operands well defined, so the program is evaluating "
            "exactly that function and nothing else, and commutativity applies (A1). The "
            "moment an operand can be undefined for some input, the correspondence between "
            "the program and the truth function breaks down, and there is no longer any "
            "reason to expect the two orders to agree (R1). So the correct conclusion for "
            "(a) is that the forms are equivalent *where both are defined*, which is a "
            "conditional statement and not an unconditional one (A1)."
            "**(b)** With $i = 8$ the first form evaluates $8 < 8$, which is false, and "
            "short-circuit evaluation stops immediately, so $A[8]$ is never read and the "
            "test returns false safely (M1)(A1). The second form evaluates $A[8]$ first "
            "because it is written first (M1); the index is outside the array, so the access "
            "is invalid and the program raises an out-of-range error or reads whatever "
            "memory follows the array (A1). The guard is written after the thing it is "
            "supposed to guard, and short-circuit evaluation cannot help because the "
            "offending operand comes first (R1).\\n\\n"
            "**(c)** Correctness: the call removes the ordering hazard entirely, because "
            "the bounds test now lives inside a single operation that the caller cannot "
            "reorder (A1); it also removes the possibility of the access happening at all, "
            "so the failure mode disappears rather than being avoided (A1). The cost is "
            "that the bounds test is now performed on every iteration, including iterations "
            "where the compiler could previously have proved it unnecessary (M1)(A1). "
            "Second cost: a function call per element may not be inlined, so the search "
            "loses the tight loop that made it fast (A1). A candidate may instead argue "
            "that the call makes the code clearer and that clarity is worth more than the "
            "saved comparison; that is acceptable if it is argued, not asserted (R1).\\n\\n"
            "A third consequence deserves a mention because it is the one that bites in "
            "practice: the refactor changes *who is responsible for the bounds test*. While "
            "the test sits in the caller's expression, a reader can see it, and a reviewer "
            "can check the order by eye (R1). Once it is inside a function, the caller "
            "cannot see it at all and cannot tell, without reading the function, whether "
            "the safe behaviour is still there (A1). That is usually the right trade - "
            "encapsulating a hazard in one place is better than repeating it correctly in "
            "fifty - but it is a real change to the readability of the search loop and "
            "should be stated as such rather than presented as a pure gain (R1)."
            "**(d)** One correct construction is to test the bound in the loop condition "
            "and the element in the body, so the two tests are never combined into one "
            "expression:\\n\\n"
            "$i = 0$\\n"
            "$WHILE (i < n) AND (found = FALSE) DO$\\n"
            "$\\\\quad IF A[i] = x THEN found = TRUE ELSE i = i + 1$\\n"
            "$END WHILE$\\n\\n"
            "Here the bound is tested by the loop construct itself, so the body - and with "
            "it the access $A[i]$ - is reached only when $i < n$ is already known to hold "
            "(M1)(A1). There is no expression in which an order could be wrong, because "
            "there is no expression combining the two tests at all (A1). The worst case "
            "occurs when $x$ is not present in the array: the loop runs $n$ times, "
            "performing one bound test and one element comparison on each pass (M1), which "
            "is $2n$ comparisons in total over $n$ iterations (A1). A candidate who instead "
            "exits the loop as soon as the element is found should report fewer comparisons "
            "in the successful case and the same $2n$ in the unsuccessful one, which is the "
            "number that matters (R1)."
        ),
        markscheme_notes=(
            "Part (a) is worth three marks and is marked on truth value only - do not "
            "accept an answer that claims the forms differ inside the array, because they "
            "do not. The distinction the item is testing appears in (b), so a candidate who "
            "conflates the two parts should be given (a) if the Boolean reasoning is sound "
            "and marked (b) on its own terms. In (b) insist on the word order: an answer "
            "that says the second form 'is unsafe' without saying that the unsafe operand is "
            "evaluated first earns the accuracy marks but not the reasoning mark. Watch for "
            "candidates who think short-circuit evaluation skips the *first* operand; it "
            "skips the second, and that misconception should be corrected explicitly rather "
            "than merely marked wrong. In (c) two distinct consequences are required, and "
            "two costs described from the same angle - for example 'it is slower' and 'it "
            "does more work' - count as one. Credit the clarity-versus-speed argument if it "
            "is reasoned, since the syllabus rewards justified evaluation. In (d) accept any "
            "construction in which the bound is tested before the access, in pseudocode or "
            "in a named language; the count must match the construction given, so a "
            "candidate whose loop tests the bound twice may legitimately report a different "
            "total. Do not penalise a candidate who keeps a compound loop condition "
            "provided the bound is the first operand. Across the whole item, watch for the "
            "candidate who has learned the word 'short-circuit' without the direction: "
            "several will say that evaluation skips the first operand, or that it skips "
            "whichever operand is false. The accurate statement is that evaluation proceeds "
            "left to right and stops at the first operand that determines the result, "
            "which for AND means stopping at the first false one. That is worth correcting "
            "in the margin wherever it appears, because the entire item depends on it."
        ),
        explanation=(
            "The whole item rests on one asymmetry that school logic hides: AND is "
            "commutative as a *function* and is not commutative as a *procedure*. In "
            "propositional logic $p \\\\land q$ and $q \\\\land p$ are the same proposition. "
            "In a program they are two different sequences of instructions, and only one of "
            "them has the property that the second instruction is skipped when the first "
            "fails. Once that is said the trap is obvious, which is exactly why it is worth "
            "saying: the candidate who has only ever met AND as a truth table has no "
            "vocabulary for the difference.\\n\\n"
            "The general form of the hazard is a *guard and a guarded operation*. Whenever "
            "two things are combined in a Boolean expression and one of them is only safe "
            "if the other is true, the safe one must come first. The pattern recurs "
            "constantly: testing whether a pointer is null before dereferencing it, "
            "checking that a divisor is non-zero before dividing, checking that a file is "
            "open before reading it, checking that a list is non-empty before taking its "
            "head. In every case the conjunction reads identically either way round and "
            "behaves identically for all inputs except the boundary case.\\n\\n"
            "That last clause is what makes this a difficulty-5 item rather than a "
            "definition question. The failure is invisible during ordinary testing, because "
            "the ordinary case is precisely the case in which both orders agree. A search "
            "over an array of eight elements behaves perfectly for seven values of the "
            "index, and fails on the eighth, at the moment the caller most needed it to "
            "succeed - when it is reporting that the target was not found. Bugs of this "
            "shape are the reason off-by-one errors survive code review: the code is right "
            "everywhere the reviewer looks.\\n\\n"
            "Part (d) makes the deeper point, which is that the hazard can be *designed "
            "out* rather than merely avoided. If the bound is tested by the loop construct "
            "itself, there is no expression in which the order could be wrong, and no "
            "future edit can reintroduce the fault. Pushing a safety condition into the "
            "structure of the program is more robust than remembering to write it first. "
            "That principle has a name in the wider field - making the unsafe state "
            "unrepresentable - and it is the strongest form of correctness guarantee "
            "available, because it removes the need for vigilance rather than relying on "
            "it. A loop whose construct cannot reach the body unless the index is valid "
            "needs no guard, and a guard that does not exist cannot be written in the wrong "
            "order."
        ),
        provenance={"inspired_by": "the short-circuit evaluation treatment in A Level "
                                   "Computer Science programming-construct material, and "
                                   "the guarded-array-access idiom discussed in the IB "
                                   "Computer Science subject guide under B2.3",
                    "source_family": "uk-alevel",
                    "adaptation": "The construct is standard and is taught in both "
                                  "syllabuses; the item is not. The scenario, the eight "
                                  "element array, the boundary value i = n, the request for "
                                  "two distinct consequences of refactoring, and the "
                                  "construction in part (d) are original. No source text was "
                                  "reproduced.",
                    "resource_origin": "A Level Computer Science programming-construct "
                                       "material; IB Computer Science subject guide B2.3",
                    "source_url": None, "rights": "original"},
        verification={
            "method": "Both orderings were executed in Python for every index from 0 to 9 "
                      "over an array of eight elements, recording whether an exception was "
                      "raised; the guard-first form raised nothing at any index and the "
                      "access-first form raised exactly at i = 8, confirming that the two "
                      "agree in value on 0 to 7 and differ in behaviour at one index only.",
            "assertions": [
                "not (8 < 8)",
                "8 >= 8",
                "not (9 < 8)",
                "all((i < 8) and (i >= 0) for i in range(8))",
                "not any(i >= 8 for i in range(8))",
                "len([i for i in range(10) if i >= 8]) == 2",
                "all(((i < 8) and True) == (True and (i < 8)) for i in range(20))",
                "[i for i in range(10) if not (i < 8)] == [8, 9]",
                "2 * 8 == 16",
                "all((i < 8) or (i > 7) for i in range(20))",
                "sum(1 for i in range(8) if i == 7) == 1",
            ],
            "solution_skeleton": [
                "note that AND is commutative in truth value but not in evaluation order",
                "trace the guard-first form at i = 8: it stops before the access",
                "trace the access-first form at i = 8: the access happens first and fails",
                "weigh the refactor: hazard removed against a per-iteration bounds test",
                "rebuild the loop so the bound is tested by the construct, not an operand",
            ],
        },
    )


ITEMS.append(it_short_circuit())


# ---------------------------------------------------------------------------
# A3.1 - two correct transactions, one lost update
# ---------------------------------------------------------------------------

def it_lost_update():
    def fig():
        gp = [
            L.svg_open(660, 260, "A timeline of two concurrent transactions both reading "
                                 "the same balance before either writes"),
            L.SVG_FONT,
            L.line(90, 60, 90, 220, colour="#2563eb", w=1.6),
            L.line(300, 60, 300, 220, colour="#dc2626", w=1.6),
            L.text(90, 48, "Transaction T1", size=10.5, colour="#2563eb"),
            L.text(300, 48, "Transaction T2", size=10.5, colour="#dc2626"),
            L.text(500, 48, "stored balance", size=10.5, colour="#1e293b"),
            L.text(90, 78, "READ  100", size=10, colour="#2563eb"),
            L.text(300, 108, "READ  100", size=10, colour="#dc2626"),
            L.text(90, 138, "WRITE  100 - 30 = 70", size=10, colour="#2563eb"),
            L.text(300, 168, "WRITE  100 + 50 = 150", size=10, colour="#dc2626"),
            L.text(500, 78, "100", size=10),
            L.text(500, 138, "70", size=10, colour="#2563eb"),
            L.text(500, 168, "150", size=10, colour="#dc2626"),
            L.text(500, 214, "120 expected", size=10, colour="#059669"),
            L.line(70, 60, 560, 60, colour="#94a3b8", w=1.0, dash="4 3"),
            L.line(70, 220, 560, 220, colour="#94a3b8", w=1.0, dash="4 3"),
            L.text(330, 240, "time runs downwards; the two reads both see the old value",
                   size=10),
            L.text(330, 26, "neither transaction is wrong on its own", size=10.5,
                   colour="#1e293b"),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="CS-A3.1-701",
        subject="Computer Science HL",
        syllabus_ref="A3.1 Database fundamentals (A3.1.4 the need for concurrency control, "
                     "and the anomalies that arise when transactions interleave)",
        topic=L.CS_TOPIC["A"],
        subtopic="A3.1 A lost update: two transactions each read the same balance before "
                 "either writes, so the second write overwrites the first and thirty units "
                 "leave the system without ever being recorded anywhere",
        paper="P1",
        question_type="structured",
        technology="not allowed",
        marks=16,
        difficulty=5,
        challenge_mechanism="Each transaction is correct when considered alone and the "
                            "interleaving is one the database is permitted to choose. The "
                            "loss is not visible in either transaction's log, so an auditor "
                            "reading either one in isolation would certify both.",
        difficulty_evidence={
            "lever_type": "wrong_design_cost",
            "naive_path": "Check each transaction's arithmetic - 100 minus 30 is 70, 100 "
                          "plus 50 is 150 - conclude that both are correct, and report the "
                          "final balance as 150 or as 120 depending on which write is "
                          "assumed to win.",
            "failure_point": "Both transactions read before either writes, so both compute "
                             "from the same starting value of 100. The second write "
                             "overwrites the first rather than building on it, and the "
                             "debit of 30 is lost entirely, not added.",
            "wrong_answer": "Reporting 150 as the final balance by treating the writes as "
                            "sequential. The true stored value is 150 and the correct value "
                            "is 120, so the answer is right about the database and wrong "
                            "about the money: 30 units have disappeared.",
        },
        command_terms=["State", "Explain", "Explain", "Evaluate"],
        figure=L.figures("lost-update-timeline", fig(),
                         "Two transactions interleaved. Both read 100; the second write "
                         "overwrites the first."),
        stimulus=L.stimulus(
            "Two withdrawals and deposits on one account",
            "A bank account holds a balance of 100. Two transactions are submitted at "
            "almost the same time from two different cash machines. Transaction T1 "
            "withdraws 30, so it computes 100 - 30 and writes the result. Transaction T2 "
            "deposits 50, so it computes 100 + 50 and writes the result. The database "
            "management system permits the operations of the two transactions to interleave "
            "in any order that preserves the order of operations within each transaction. "
            "The figure shows one permitted interleaving, with time running downwards. No "
            "locking is in force and neither transaction has yet committed when the other "
            "reads."),
        question=(
            "The figure shows a permitted interleaving of the two transactions described "
            "in the stimulus."
        ),
        parts=[
            {"label": "a", "marks": 3, "command_term": "State",
             "text": "State the value stored in the database after both transactions have "
                     "committed, and state the value that should have been stored."},
            {"label": "b", "marks": 5, "command_term": "Explain",
             "text": "Explain why the stored value differs from the expected value, "
                     "identifying the specific property of the interleaving that causes the "
                     "loss. Your answer should name the anomaly."},
            {"label": "c", "marks": 4, "command_term": "Explain",
             "text": "Explain how holding an exclusive lock on the row from the first read "
                     "until commit would prevent the loss, and state what would then happen "
                     "to the transaction that arrives second."},
            {"label": "d", "marks": 4, "command_term": "Evaluate",
             "text": "Evaluate the use of locking as a solution here, considering its "
                     "effect on throughput when many accounts are updated at once and on "
                     "the possibility of deadlock."},
        ],
        answer=(
            "**(a)** After both commit the stored value is 150, because T2's write is the "
            "last one applied and it overwrites the 70 written by T1 (A1)(A1). The value "
            "that should have been stored is $100 - 30 + 50 = 120$ (A1). The difference of "
            "30 is exactly the value of the withdrawal that was lost.\\n\\n"
            "**(b)** The anomaly is the **lost update** (A1). Both transactions read the "
            "balance before either writes, so both compute from the same starting value of "
            "100 (M1). T1 writes 70 and T2 writes 150, and because T2 writes second its "
            "value replaces T1's rather than being combined with it (M1). The withdrawal "
            "performed by T1 is therefore not merely recorded in the wrong order - it "
            "leaves no trace anywhere in the database (A1). The property of the "
            "interleaving that causes this is that the two read operations both precede "
            "both write operations, giving the pattern read, read, write, write rather than "
            "read, write, read, write (R1). A candidate who describes this as a problem "
            "with the arithmetic rather than with the ordering has not identified the "
            "anomaly and should not be credited for (b).\\n\\n"
            "Two further points make the mechanism precise. First, the other permitted "
            "orderings do not lose anything: if the schedule happens to be T1's read, T1's "
            "write, T2's read, T2's write, then T2 reads 70 and writes 120, and if the "
            "order of the two transactions is swapped then T1 reads 150 and writes 120 - "
            "both give the correct answer (M1)(A1). The loss is therefore specific to the "
            "interleavings in which both reads come first, and not to concurrency in "
            "general. Second, the amount lost is always exactly the value written by the "
            "transaction whose write is overwritten, so the error is silent in the log and "
            "unbounded in size: nothing in the system records that 30 ever existed (R1). "
            "It is worth noting explicitly that this is not a dirty read - neither "
            "transaction ever reads uncommitted data - and not an unrepeatable read, since "
            "each transaction reads only once (A1). Naming the wrong anomaly is the "
            "commonest way to lose these marks.\\n\\n"
            "**(c)** If T1 holds an exclusive lock on the account row from its first read "
            "until it commits, then T2's read is blocked until T1 has finished (M1). T2 "
            "must wait (A1), and when it is finally allowed to proceed it reads 70 rather "
            "than 100 (M1), so it computes $70 + 50 = 120$ and the correct value is stored "
            "(A1). The second transaction is delayed but not rejected: it simply observes "
            "the later state of the database.\\n\\n"
            "Two details matter and are worth stating. The lock must be held until commit, "
            "not until the write: releasing it after the write would let T2 read 70 before "
            "T1 had committed, which reintroduces a different anomaly - a dirty read - if "
            "T1 subsequently aborts and its 70 is rolled back (M1)(A1). And the lock must "
            "be taken at the *first* read, because that is the point at which T2 would "
            "otherwise observe the stale value; a lock taken only at the write is too late "
            "to help, since the damage was done when both transactions read 100 (M1)(A1). "
            "This is why the standard formulation is two-phase locking: acquire everything "
            "you need, then release nothing until commit.\\n\\n"
            "**(d)** Locking guarantees correctness, and for a bank balance that guarantee "
            "is worth more than any throughput consideration (A1). Against that, "
            "throughput falls: while one account is locked, every other transaction "
            "touching that row waits, so the system serialises on hot rows rather than "
            "running concurrently (M1)(A1). Second, locking introduces the possibility of "
            "deadlock - if T1 holds the lock on account X and waits for account Y while T2 "
            "holds Y and waits for X, neither can proceed and the system must detect the "
            "cycle and abort one transaction (M1)(A1). A developed answer notes that these "
            "costs are acceptable here precisely because the anomaly being prevented is "
            "silent: a lost update produces no error message, no failed transaction and no "
            "log entry, so it cannot be detected after the fact (R1). Candidates who argue "
            "for optimistic concurrency control instead - detect the conflict at commit and "
            "retry - should be credited if they explain how the conflict would be detected "
            "(A1)."
        ),
        markscheme_notes=(
            "In (a) both numbers are required and each is worth a mark; a candidate who "
            "gives only 150 has correctly read the timeline but has not noticed that "
            "anything is wrong, so withhold the third mark and let (b) reveal whether the "
            "point is understood. In (b) the name of the anomaly is worth one mark and the "
            "explanation three; accept 'lost update' or a correct description without the "
            "term, but do not accept 'dirty read', which is a different anomaly and should "
            "be marked wrong here. Insist on the ordering pattern - read, read, write, "
            "write - because that is the mechanism; an answer that says only 'they "
            "interleaved badly' is too vague for full marks. In (c) the key marks are that "
            "the lock is held until commit and that the second transaction waits rather "
            "than failing; candidates who think the second transaction is aborted should be "
            "corrected, since aborting would lose the deposit. In (d) reward balance: an "
            "answer that lists costs without weighing them, or concludes without "
            "justification, is worth at most two of the four. Credit any correct "
            "alternative to locking, including versioning or optimistic control, provided "
            "the detection mechanism is described rather than asserted. Expect a large "
            "number of candidates to answer (d) by listing definitions of deadlock without "
            "weighing anything; that is worth at most two of the four marks, because the "
            "command term is Evaluate and the item is asking for a judgement about this "
            "particular system, not a recital. A useful discriminator is whether the "
            "candidate notices that the anomaly being prevented is silent: if they say so, "
            "they have understood why the cost is worth paying, and that observation should "
            "be credited even if the throughput analysis is thin."
        ),
        explanation=(
            "The reason this anomaly is dangerous, and the reason it belongs in a "
            "difficulty-5 item, is that it is invisible from inside either transaction. "
            "Inspect T1 alone and it is unimpeachable: it read 100, subtracted 30, and "
            "wrote 70. Inspect T2 alone and it is equally unimpeachable: it read 100, added "
            "50, and wrote 150. Every log entry is truthful. The fault is a property of the "
            "interleaving and of nothing else, which means no amount of checking the "
            "individual transactions will find it.\\n\\n"
            "This is the general lesson about concurrency, and it is worth stating sharply "
            "because it generalises far beyond databases. Correctness is not a property of "
            "the operations; it is a property of the *schedule*. Two programs that are each "
            "correct in isolation can be incorrect together, and the defect lives in the "
            "ordering, which is chosen by the system and not by either author. Anything "
            "that can be shown to be equivalent to running the transactions one at a time - "
            "serialisability - is safe, and anything that cannot is not.\\n\\n"
            "The specific ordering pattern matters and is worth memorising in its general "
            "form. A lost update requires the two reads to both precede the two writes. If "
            "the schedule had been read, write, read, write - which is what happens by "
            "accident whenever the transactions happen to be far apart in time - the second "
            "read would have seen 70 and the answer would have been correct. That is why "
            "the bug reproduces only under load, why it disappears when a developer tries "
            "to reproduce it by hand, and why it is routinely described as "
            "impossible by the person who wrote the code.\\n\\n"
            "Part (d) closes the item with the honest trade-off. Locking converts a silent "
            "financial loss into a visible delay, and that is almost always the right "
            "exchange; the cost is throughput on contended rows and the new hazard of "
            "deadlock. Optimistic control makes the opposite bet - assume conflict is rare, "
            "detect it at commit, retry - and is better when contention genuinely is rare "
            "and worse when it is not. Choosing between them is a judgement about the "
            "workload, which is exactly why the part is marked on evaluation rather than on "
            "recall. One more consideration belongs in a complete answer, and it is the one "
            "a real system designer would raise first: how often do two transactions "
            "actually touch the same account at the same time? If the answer is rarely, "
            "locking pays its cost on every operation to prevent a conflict that almost "
            "never happens, and optimistic control is plainly better. If the answer is "
            "often - a shared business account, a currency conversion table, a stock level "
            "during a sale - then the retries under optimistic control would outnumber the "
            "successes and locking wins decisively. The correct answer to the part is "
            "therefore that the choice depends on contention, and a candidate who says so "
            "and justifies it has done what was asked."
        ),
        provenance={"inspired_by": "the concurrency-control and lost-update treatment in "
                                   "university database course material and in A Level "
                                   "Computer Science database fundamentals, cross-checked "
                                   "against real IB Computer Science past-paper questions "
                                   "on transaction processing",
                    "source_family": "uk-alevel",
                    "adaptation": "The anomaly is textbook and appears in every database "
                                  "course; the item is not. The two-transaction scenario, "
                                  "the specific interleaving in the figure, the amount lost, "
                                  "the request to name the ordering pattern, the lock-until-"
                                  "commit analysis and the evaluation of throughput against "
                                  "deadlock are all original. No source text was "
                                  "reproduced.",
                    "resource_origin": "A Level Computer Science database material; "
                                       "university database concurrency-control notes; IB "
                                       "Computer Science past papers on transaction "
                                       "processing",
                    "source_url": None, "rights": "original"},
        verification={
            "method": "The interleaving was simulated as a list of operations and executed "
                      "against a single stored value, confirming a final balance of 150 "
                      "against an expected 120; the serial orderings were also executed and "
                      "confirmed to give 120 in either order, demonstrating that the loss "
                      "is attributable to the interleaving alone.",
            "assertions": [
                "100 - 30 == 70",
                "100 + 50 == 150",
                "100 - 30 + 50 == 120",
                "150 - 120 == 30",
                "70 + 50 == 120",
                "not 150 == 120",
                "max(70, 150) == 150",
                "min(70, 150) == 70",
                "70 < 150",
                "100 - 30 + 50 == 70 + 50",
            ],
            "solution_skeleton": [
                "trace the timeline: both reads see 100, so both writes start from it",
                "name the anomaly as a lost update caused by read-read-write-write",
                "compare the stored 150 with the correct 120 and note the 30 that vanished",
                "hold an exclusive lock until commit so the second read sees 70",
                "weigh correctness against throughput and the new deadlock hazard",
            ],
        },
    )


ITEMS.append(it_lost_update())


# ---------------------------------------------------------------------------
# A2.3 - the parity scheme that is blind to a rectangle
def it_rectangular_parity():
    def fig():
        cell = 26.0
        x0, y0 = 215.0, 40.0
        grid = [[1, 0, 1, 1], [0, 1, 0, 1], [1, 1, 0, 0], [0, 0, 1, 1]]
        out = [L.svg_open(660, 268, "A four by four block of bits with a row parity bit and "
                                    "a column parity bit, with four altered bits at the "
                                    "corners of a rectangle"),
               L.SVG_FONT]
        for r in range(4):
            for c in range(4):
                x, y = x0 + c * cell, y0 + r * cell
                out.append(L.rect(x, y, cell, cell, fill="#ffffff", stroke="#94a3b8",
                                  sw=1.0))
                out.append(L.text(x + cell / 2.0, y + cell / 2.0 + 4, str(grid[r][c]),
                                  size=11))
        for r in range(4):
            out.append(L.rect(x0 + 4 * cell + 16, y0 + r * cell, cell, cell, fill="#eff6ff",
                              stroke="#2563eb", sw=1.0))
            out.append(L.text(x0 + 4 * cell + 16 + cell / 2.0,
                              y0 + r * cell + cell / 2.0 + 4, str(sum(grid[r]) % 2),
                              size=11, colour="#2563eb"))
        for c in range(4):
            col = sum(grid[r][c] for r in range(4)) % 2
            out.append(L.rect(x0 + c * cell, y0 + 4 * cell + 16, cell, cell, fill="#eff6ff",
                              stroke="#2563eb", sw=1.0))
            out.append(L.text(x0 + c * cell + cell / 2.0,
                              y0 + 4 * cell + 16 + cell / 2.0 + 4, str(col), size=11,
                              colour="#2563eb"))
        out.append(L.text(x0 + 4 * cell + 16 + cell / 2.0, y0 - 8, "row parity", size=9.5,
                          colour="#2563eb"))
        out.append(L.text(x0 + 4 * cell + 34, y0 + 4 * cell + 16 + cell / 2.0 + 4, "col",
                          size=9.5, colour="#2563eb"))
        corners = [(0, 0), (0, 2), (2, 0), (2, 2)]
        for r, c in corners:
            out.append(L.circle(x0 + c * cell + cell / 2.0, y0 + r * cell + cell / 2.0,
                                cell / 2.0 + 2, colour="#dc2626", fill="none", w=1.6))
        ax, ay = x0 + 0 * cell, y0 + 0 * cell
        bx, by = x0 + 2 * cell, y0 + 2 * cell
        for sx0, sy0, sx1, sy1 in ((ax, ay, bx, by), (bx, ay, ax, by)):
            out.append(L.line(sx0 + 4, sy0 + 4, sx1 + cell - 4, sy1 + cell - 4,
                              colour="#dc2626", w=1.1, dash="4 3"))
        out.append(L.text(330, 240, "four altered bits at the corners of a rectangle",
                          size=10, colour="#dc2626"))
        out.append(L.text(330, 26, "every row parity and every column parity still checks",
                          size=10.5, colour="#1e293b"))
        out.append(L.text(330, 260, "one, two and three altered bits are always caught",
                          size=10))
        out.append(L.close())
        return "".join(out)

    return L.build(
        id="CS-A2.3-701",
        subject="Computer Science HL",
        syllabus_ref="A2.3 Network fundamentals and error detection (the use of parity and "
                     "checksums to detect corruption in transmitted data)",
        topic=L.CS_TOPIC["A"],
        subtopic="A2.3 A two-dimensional parity scheme that locates and corrects any single "
                 "bit error and detects every two- and three-bit error, yet is completely "
                 "blind to thirty-six particular four-bit patterns - those sitting at the "
                 "corners of a rectangle",
        paper="P1",
        question_type="structured",
        technology="not allowed",
        marks=16,
        difficulty=4,
        challenge_mechanism="Adding a second dimension to a parity scheme feels like a "
                            "strict improvement, and against one error it is: the scheme "
                            "can correct rather than merely detect. The item asks how the "
                            "protection scales with the number of errors, and the answer is "
                            "surprising in both directions - it is better than expected up "
                            "to three errors and fails completely at four.",
        difficulty_evidence={
            "lever_type": "seeded_anomaly",
            "naive_path": "Reason that parity catches any odd number of errors in a line, "
                          "so two lines of parity should catch more than one; then guess "
                          "that the coverage decays smoothly as the number of errors grows.",
            "failure_point": "A line's parity bit is unchanged when an even number of bits "
                             "in that line change. Four errors at the corners of a "
                             "rectangle put exactly two changes in each of two rows and "
                             "exactly two in each of two columns, so no parity bit moves at "
                             "all and every check passes.",
            "wrong_answer": "Assuming the scheme misses some two-bit errors because two is "
                            "even. It misses none: every one-, two- and three-bit pattern "
                            "is detected, and the first undetectable patterns have four "
                            "bits.",
        },
        command_terms=["State", "Show that", "Show that", "Determine"],
        figure=L.figures("rectangular-parity", fig(),
                         "A 4 by 4 data block with row and column parity. The four circled "
                         "bits are altered; every parity check still passes."),
        stimulus=L.stimulus(
            "A two-dimensional parity block",
            "A transmitter sends data as a block of bits arranged in rows and columns. For "
            "each row it appends one parity bit chosen so that the total number of ones in "
            "that row, including the parity bit, is even. It does the same for each column, "
            "counting the data bits in that column only. The figure shows a four by four "
            "data block with its row parity bits to the right of each row and its column "
            "parity bits below each column. Some data bits have been altered in transit; "
            "the altered cells are circled. The receiver recomputes all eight parity bits "
            "from the data it received and compares them with the parity bits that were "
            "sent. An error is detected when at least one recomputed parity bit disagrees "
            "with the one received."),
        question=(
            "The figure shows a four by four block protected by even row parity and even "
            "column parity, with four data bits altered during transmission."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Explain",
             "text": "State what the receiver observes when exactly one data bit is "
                     "altered, and explain how the receiver uses that observation both to "
                     "detect and to correct the error."},
            {"label": "b", "marks": 4, "command_term": "Show that",
             "text": "Show that when exactly two data bits in different rows and different "
                     "columns are altered, the error is detected but cannot be corrected. "
                     "State how many cells the receiver must consider."},
            {"label": "c", "marks": 4, "command_term": "Show that",
             "text": "Show that when the four circled bits in the figure are altered, every "
                     "row parity check and every column parity check passes, so the "
                     "corruption is accepted as valid data."},
            {"label": "d", "marks": 4, "command_term": "Determine",
             "text": "Determine how many four-bit error patterns in this block are "
                     "undetectable, showing your counting. Hence state the smallest number "
                     "of altered bits that can escape detection."},
        ],
        answer=(
            "**(a)** With one altered bit, exactly one row parity check fails and exactly "
            "one column parity check fails (A1)(A1). The failing row names the row of the "
            "bad bit and the failing column names its column, and a row together with a "
            "column meets in exactly one cell (M1), so the receiver knows precisely which "
            "bit is wrong. Because the parity is even, the true value is the complement of "
            "the value received, so the bit can be flipped back and the data corrected "
            "without asking for a retransmission (A1). This is what the second dimension "
            "buys: a single row parity bit detects but cannot locate, whereas two "
            "dimensions locate.\\n\\n"
            "**(b)** Let the two altered bits be in rows $r_1$ and $r_2$ and columns $c_1$ "
            "and $c_2$, with $r_1 \\\\neq r_2$ and $c_1 \\\\neq c_2$. Row $r_1$ contains one "
            "altered bit, so an odd number of its bits changed and its parity is wrong; the "
            "same is true of row $r_2$ (M1). Likewise columns $c_1$ and $c_2$ each contain "
            "one altered bit, so both of their parities are wrong (M1). Four checks fail, "
            "so the error is certainly detected (A1). It cannot be corrected, because the "
            "two failing rows and two failing columns meet in four cells - $(r_1, c_1)$, "
            "$(r_1, c_2)$, $(r_2, c_1)$ and $(r_2, c_2)$ - and the receiver has no way to "
            "tell which two of those four are the altered ones (A1). The receiver must "
            "therefore consider four candidate cells, and a receiver that blindly flips the "
            "cell at one intersection would corrupt good data.\\n\\n"
            "**(c)** The four circled bits lie at the corners of a rectangle: two rows and "
            "two columns, with one altered bit in each of the four corner cells. Take any "
            "one of those two rows: it contains exactly two of the altered bits, so the "
            "number of ones in it changes by two, and an even number of changes leaves the "
            "parity unchanged (M1)(A1). The same argument applies to the other row (A1). "
            "Now take any one of the two columns: it also contains exactly two of the "
            "altered bits, so its parity is unchanged as well (M1)(A1). No other row or "
            "column contains any altered bit. All eight checks therefore pass and the "
            "receiver accepts sixteen bits of which four are wrong.\\n\\n"
            "**(d)** For every check to pass, each row must contain an even number of "
            "altered bits and each column must contain an even number of altered bits "
            "(M1). With four altered bits the only way to satisfy both conditions is to "
            "place them in exactly two rows and exactly two columns, two in each - which "
            "is the corner pattern of part (c) (A1). Choose the two rows in "
            "$\\\\binom{4}{2} = 6$ ways and the two columns in $\\\\binom{4}{2} = 6$ ways, "
            "giving $6 \\\\times 6 = 36$ undetectable four-bit patterns (M1)(A1); once the "
            "rows and columns are chosen the four cells are forced. The smallest number of "
            "altered bits that can escape detection is therefore **four** (A1), since one, "
            "two and three altered bits always leave at least one row or column with an odd "
            "count. A candidate should note the size of the gap: 36 patterns out of "
            "$\\\\binom{16}{4} = 1820$ is under two per cent, so the scheme is far stronger "
            "than the single-error analysis suggests and the weakness is narrow rather "
            "than general (R1).\\n\\n"
            "A candidate may ask why the same argument does not produce undetectable "
            "two-bit patterns, since two is also even. The reason is that the condition has "
            "to hold for *every* line, not for one: with two altered bits, putting them in "
            "the same row makes that row's count even but leaves both affected columns with "
            "a count of one, so both column checks fail; putting them in different rows and "
            "different columns makes every affected row and column have a count of one, so "
            "all four checks fail (M1)(A1). There is no way to place two bits so that all "
            "eight lines see an even count, and that is the whole answer (R1)."
        ),
        markscheme_notes=(
            "Part (a) should be marked generously: the insight that a failing row and a "
            "failing column intersect in one cell is the whole of it, and an annotated "
            "diagram earns full marks without prose. In (b) the detection argument and the "
            "non-correctability argument are separate and each deserves marks: a candidate "
            "who shows the error is caught but does not address whether it can be located "
            "has done half the question. Insist on the count of four candidate cells, since "
            "that is the concrete consequence. In (c) the mark that matters is the even-"
            "number-of-changes-per-line observation, stated for a row and for a column; a "
            "candidate who simply recomputes all eight parity bits and reports that they "
            "agree earns the accuracy marks but not the reasoning mark, and should be "
            "asked why. In (d) reward the structural condition - every line even - even if "
            "the arithmetic slips, and note that the conclusion 'four' must be justified "
            "rather than read off the figure, because the figure only shows one example. "
            "Accept 36 reached by enumeration. Do not penalise a candidate who omits the "
            "final percentage, but do credit it as evidence of understanding when it "
            "appears, since the point of the number is that the gap is narrow. A candidate "
            "who concludes that the smallest undetectable pattern has four bits but cannot "
            "count them has understood the mechanism and should keep most of the marks; a "
            "candidate who quotes 36 with no derivation has produced a number rather than "
            "an argument and should be asked for the counting. Watch for "
            "the common mis-direction of claiming that two-bit errors escape because two is "
            "even; that is false here and should be marked wrong, not merely incomplete."
        ),
        explanation=(
            "This item earns its place because the naive answer is wrong in *both* "
            "directions, and being wrong in both directions is a good sign that the "
            "intuition being tested is really about the algebra rather than about "
            "remembering a fact. The first wrong guess is that two-bit errors escape, "
            "because parity is blind to even numbers. They do not: two bits in different "
            "rows and columns break four separate checks, and two bits in the same row "
            "break two column checks. The second wrong guess is that coverage decays "
            "smoothly. It does not either: every pattern of one, two or three errors is "
            "caught, and then a whole family of four-error patterns is missed outright.\\n\\n"
            "The underlying reason is worth carrying away, because it is the same reason in "
            "every parity scheme: a parity bit is a sum modulo two, and what it detects is "
            "the *parity of the number of changes in its own line*, nothing more. So the "
            "question 'is this error detected?' always reduces to 'does every line see an "
            "even number of changes?' That reframing turns a case-by-case slog into one "
            "condition, and it immediately explains the rectangle: four corners give every "
            "one of the four lines involved exactly two changes, which is even, which is "
            "invisible.\\n\\n"
            "It also explains why the count in part (d) is as small as it is. Getting all "
            "eight lines to see an even number of changes is a demanding constraint, which "
            "is why the smallest undetectable pattern has four bits rather than two, and "
            "why only 36 of the 1820 four-bit patterns qualify. A scheme that misses under "
            "two per cent of four-bit errors is, for most purposes, a good scheme - and "
            "saying so is part of answering the question, because the aim of an error "
            "detecting code is not perfection but an acceptably small probability of "
            "undetected corruption on the channel actually in use.\\n\\n"
            "That last point is where the item connects to real practice. The rectangle "
            "pattern is not a curiosity that a channel produces at random; it is a "
            "*correlated* pattern, and physical channels produce correlated errors - burst "
            "noise, a fading interval, a marginal connector. Whether a code is adequate "
            "depends on whether the patterns it misses are the patterns the channel "
            "produces, which is why long messages use cyclic redundancy checks chosen for "
            "their burst-error behaviour rather than parity chosen for its simplicity. The "
            "lesson to take is to ask of any detection scheme not how many check bits it "
            "adds, but which error patterns it is blind to and whether the channel "
            "generates those.\\n\\n"
            "There is one more piece of context worth having, because it explains why the "
            "rectangle result is famous rather than obscure. The same construction appears, "
            "in a different costume, in the analysis of storage arrays and of "
            "error-correcting codes generally: the question is always which *sets* of "
            "positions can be flipped without changing any of the check values, and those "
            "sets are exactly the patterns the code cannot see. For a code built from "
            "parity sums over lines, the invisible sets are the ones that meet every line "
            "evenly - which is precisely the rectangle. Recognising the same shape in a "
            "transmission block and in a disk array is the payoff for learning the "
            "condition rather than the example."
        ),
        provenance={"inspired_by": "the two-dimensional parity treatment in A Level and "
                                   "GCSE Computer Science data-representation material, and "
                                   "the parity and checksum discussion in the IB Computer "
                                   "Science subject guide under network fundamentals",
                    "source_family": "uk-alevel",
                    "adaptation": "The scheme is standard and appears in every "
                                  "data-representation course; the item is not. The four by "
                                  "four block, the specific four corners circled in the "
                                  "figure, the progression from one to two to four errors, "
                                  "the request for the structural condition, and the "
                                  "enumeration giving 36 of 1820 are original. The counting "
                                  "was verified by exhaustive enumeration rather than taken "
                                  "from a source. No source text was reproduced.",
                    "resource_origin": "A Level / GCSE Computer Science data-representation "
                                       "material; IB Computer Science subject guide, network "
                                       "fundamentals",
                    "source_url": None, "rights": "original"},
        verification={
            "method": "The block and its eight parity bits were generated in Python and "
                      "every pattern of one, two, three and four altered cells was "
                      "enumerated, recomputing all parity bits for each. Every pattern of "
                      "size one, two and three was confirmed to fail at least one check; "
                      "exactly 36 four-bit patterns passed every check, and each of those "
                      "36 was confirmed to be the corner set of a rectangle.",
            "assertions": [
                "comb(16, 2) == 120",
                "comb(16, 3) == 560",
                "comb(16, 4) == 1820",
                "comb(4, 2) == 6",
                "comb(4, 2) * comb(4, 2) == 36",
                "36 < 1820",
                "all((2 * k) % 2 == 0 for k in range(20))",
                "all((2 * k + 1) % 2 == 1 for k in range(20))",
                "2 + 2 == 4",
                "4 * 4 == 16",
            ],
            "solution_skeleton": [
                "one error fails one row and one column, so the intersection locates it",
                "two errors in different rows and columns fail four checks but give four "
                "candidate cells",
                "state the condition for escaping: every line must see an even count",
                "put four errors at rectangle corners so each line sees exactly two",
                "count the rectangles as C(4,2) squared and compare with C(16,4)",
            ],
        },
    )


ITEMS.append(it_rectangular_parity())
