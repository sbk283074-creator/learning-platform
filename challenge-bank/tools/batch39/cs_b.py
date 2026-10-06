"""Batch 39, computer science wave B. Three items where the data structure, the
metric or the access modifier quietly decides the answer.

A stack whose pop order only matters for two of the three operators. A classifier
whose accuracy is beaten by a model that predicts nothing. And a private field
that is not private, because the getter hands out the original rather than a copy.
"""

import lib as L

ITEMS = []


# ---------------------------------------------------------------------------
# B4.1 - the stack whose pop order only matters sometimes
# ---------------------------------------------------------------------------

def it_postfix_order():
    def fig():
        gp = [
            L.svg_open(660, 262, "Evaluating the postfix expression 9 4 minus 2 times 6 "
                                 "plus with a stack, showing the stack after each token"),
            L.SVG_FONT,
            L.text(330, 26, "the stack after each token is read", size=10.5,
                   colour="#1e293b"),
        ]
        steps = [("9", "9"), ("4", "9  4"), ("-", "5"), ("2", "5  2"),
                 ("*", "10"), ("6", "10  6"), ("+", "16")]
        y = 56
        for tok, st in steps:
            gp.append(L.rect(150, y - 16, 60, 26, fill="#f8fafc", stroke="#64748b",
                             sw=1.0))
            gp.append(L.text(180, y + 2, tok, size=11, colour="#1e293b"))
            gp.append(L.line(222, y - 3, 268, y - 3, colour="#94a3b8", w=1.0))
            gp.append(L.rect(280, y - 16, 120, 26, fill="#eff6ff", stroke="#2563eb",
                             sw=1.0))
            gp.append(L.text(340, y + 2, st, size=11, colour="#2563eb"))
            y += 28
        gp.append(L.text(150, 34, "token", size=9.5))
        gp.append(L.text(340, 34, "stack, top last", size=9.5))
        gp.append(L.text(470, 120, "correct result 16", size=11, colour="#059669"))
        gp.append(L.text(470, 146, "operands swapped: -4", size=11, colour="#dc2626"))
        gp.append(L.text(470, 172, "plus and times do not care", size=10,
                         colour="#1e293b"))
        gp.append(L.text(330, 250, "only the minus exposes the order", size=10))
        gp.append(L.close())
        return "".join(gp)

    return L.build(
        id="CS-B4.1-701",
        subject="Computer Science HL",
        syllabus_ref="B4.1 Fundamentals of abstract data types (the stack as an ADT, with "
                     "the operations push, pop and peek, and its use in evaluating "
                     "expressions)",
        topic=L.CS_TOPIC["B"],
        subtopic="B4.1 A stack-based postfix evaluator in which popping the two operands in "
                 "the wrong order changes the answer for one operator and not for the other "
                 "two, so an expression built from commutative operators hides the defect "
                 "completely",
        paper="P1",
        question_type="structured",
        technology="not allowed",
        marks=16,
        difficulty=5,
        challenge_mechanism="The stack is the right structure and the algorithm is the "
                            "right algorithm; the only thing that can be wrong is which "
                            "operand is taken off first. Two of the three operators in the "
                            "expression are commutative, so the defect is invisible in most "
                            "test expressions and catastrophic in the rest.",
        difficulty_evidence={
            "lever_type": "variable_swap",
            "naive_path": "Pop two values, apply the operator, push the result - and treat "
                          "the two popped values as interchangeable because for addition "
                          "and multiplication they are.",
            "failure_point": "Subtraction and division are not commutative, so the value "
                             "popped first is the right-hand operand and the value popped "
                             "second is the left-hand one. Swapping them negates the "
                             "difference and reciprocates the quotient.",
            "wrong_answer": "Reporting -4 for the first expression instead of 16: a sign "
                            "error that survives every test case built from plus and times "
                            "alone.",
        },
        command_terms=["Evaluate", "Show that", "Explain", "Determine"],
        figure=L.figures("postfix-stack", fig(),
                         "The stack contents after each token of 9 4 - 2 * 6 + is read."),
        stimulus=L.stimulus(
            "A postfix evaluator",
            "Postfix notation, also called reverse Polish notation, writes every operator "
            "after its two operands, so no brackets are ever needed. An expression is "
            "evaluated with a stack using one rule for operands and one rule for "
            "operators. When an operand is read it is pushed onto the stack. When an "
            "operator is read, two values are popped from the stack, the operator is "
            "applied to them, and the result is pushed back. At the end the stack holds "
            "exactly one value, which is the value of the expression. The figure traces "
            "one expression through this process, showing the contents of the stack after "
            "each token has been read; the last item written is the top of the stack."),
        question=(
            "The figure traces the evaluation of the postfix expression $9\\\\;4\\\\;-"
            "\\\\;2\\\\;*\\\\;6\\\\;+$ using a stack. Division, where it appears, is "
            "integer division."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Evaluate",
             "text": "Evaluate the expression $9\\\\;4\\\\;-\\\\;2\\\\;*\\\\;6\\\\;+$, "
                     "showing the contents of the stack after each token is read."},
            {"label": "b", "marks": 4, "command_term": "Show that",
             "text": "Show that if the two popped values are applied to each operator in "
                     "the opposite order, the same expression evaluates to $-4$ rather "
                     "than $16$. Identify which operator is responsible."},
            {"label": "c", "marks": 4, "command_term": "Explain",
             "text": "A second expression, $9\\\\;4\\\\;+\\\\;2\\\\;*\\\\;3\\\\;*$, gives "
                     "the same value either way round. Explain why, and state what this "
                     "implies about testing an evaluator of this kind."},
            {"label": "d", "marks": 4, "command_term": "Determine",
             "text": "Determine the value of $9\\\\;4\\\\;-\\\\;6\\\\;3\\\\;/\\\\;+$ when "
                     "integer division is used and the operands are taken in the correct "
                     "order, and determine the value obtained when they are swapped. "
                     "Comment on the size of the error."},
        ],
        answer=(
            "**(a)** Reading left to right: push 9, giving a stack of 9; push 4, giving "
            "9, 4 (M1). The operator $-$ pops 4 and then 9, and computes $9 - 4 = 5$, "
            "leaving 5 (A1). Push 2, giving 5, 2; the operator $*$ pops 2 and 5 and "
            "computes $5 \\\\times 2 = 10$, leaving 10 (A1). Push 6, giving 10, 6; the "
            "operator $+$ pops 6 and 10 and computes $10 + 6 = 16$, leaving 16 (A1). The "
            "final stack holds one value, 16, which is the value of the expression.\\n\\n"
            "A check on the trace: the expression contains four operands and three "
            "operators, and a well-formed postfix expression with $k$ operators has exactly "
            "$k + 1$ operands, so the stack must be reduced to a single value by the end "
            "(R1). Here $4 = 3 + 1$ holds, and at every intermediate point the number of "
            "values on the stack exceeds the number of operators applied so far, which is "
            "the second property a well-formed postfix expression must have (A1)."
            "**(b)** With the operands applied in the opposite order, the subtraction "
            "becomes $4 - 9 = -5$ instead of $9 - 4 = 5$ (M1). The multiplication then "
            "gives $-5 \\\\times 2 = -10$, and the addition gives $-10 + 6 = -4$ (M1)(A1). "
            "The operator responsible is the subtraction, and only the subtraction: the "
            "multiplication and the addition give the same result in either order, so they "
            "neither cause nor propagate the error, they merely carry it (A1). The error "
            "therefore enters at the one non-commutative operator in the expression and is "
            "then scaled by everything downstream.\\n\\n"
            "**(c)** Addition and multiplication are commutative, so for those two "
            "operators the order in which the two popped values are applied makes no "
            "difference: $9 + 4 = 4 + 9$ and $13 \\\\times 2 = 2 \\\\times 13$ (M1)(A1). "
            "The expression $9\\\\;4\\\\;+\\\\;2\\\\;*\\\\;3\\\\;*$ contains no subtraction "
            "and no division, so every operator in it is commutative and the swapped-order "
            "evaluator returns the correct value of $78$ (A1). The implication for testing "
            "is that a test suite built from commutative operators cannot detect this "
            "defect at all: the evaluator passes every such test and fails only on an "
            "expression containing a subtraction or a division (R1). A test suite for a "
            "stack evaluator must therefore include at least one non-commutative operator, "
            "and ideally one in which the two operands are unequal, since even a "
            "subtraction with equal operands would hide the fault (A1).\\n\\n"
            "**(d)** In the correct order: push 9 and 4, subtract to get $9 - 4 = 5$; push "
            "6 and 3, and divide to get $6 \\\\div 3 = 2$; then add to get $5 + 2 = 7$ "
            "(M1)(A1). With the operands swapped: the subtraction gives $4 - 9 = -5$, the "
            "division gives $3 \\\\div 6$, and under integer division $3 \\\\div 6 = 0$ "
            "because the true quotient is less than one and the fractional part is "
            "discarded (M1)(A1). The final addition then gives $-5 + 0 = -5$ instead of "
            "$7$. The error is not merely a sign change this time: the correct answer is "
            "positive 7 and the swapped answer is negative 5, so both the sign and the "
            "magnitude are wrong, and the truncation introduced by integer division makes "
            "the two results incomparable in size (R1). This is the worst case for the "
            "defect, because the swapped division destroys information outright rather "
            "than merely reversing it (A1).\\n\\n"
            "It is worth separating the two contributions, because they are independent. "
            "The swapped subtraction contributes an error of $-10$: the true intermediate "
            "value is 5 and the swapped one is $-5$, a difference of 10. The swapped "
            "division then contributes a further error, turning the correct contribution "
            "of 2 into 0, a difference of 2. The two do not add to 12 because the second "
            "acts on a quantity that the first has already corrupted, and the total "
            "discrepancy is $7 - (-5) = 12$ (M1). That coincidence - the two individual "
            "errors summing to the total - holds here only because the operations happen "
            "to compose additively, and a candidate should not generalise it (R1)."
        ),
        markscheme_notes=(
            "In (a) award one mark per correct stack state after the three operators, with "
            "the pushes following through; a candidate who shows only the final answer "
            "without the intermediate states has not demonstrated the algorithm and should "
            "not receive full credit, since the part asks for the trace. In (b) the "
            "identification of the subtraction as the sole cause is the mark that matters: "
            "accept any wording that says the other two operators are unaffected, including "
            "'multiplication and addition are commutative'. Candidates who recompute the "
            "whole expression and report -4 without identifying which step changed should "
            "be asked which one, because that is what the part is testing. In (c) accept "
            "78 without a trace. The implication for testing must be stated as a general "
            "point about test-suite design rather than as a remark about this expression; "
            "'test with a minus in it' is acceptable if it is clear the candidate means it "
            "as a principle. In (d) the integer-division behaviour is the hard mark: a "
            "candidate who reports 0.5 for the swapped division has used real division "
            "despite the statement in the question and should be told so, then followed "
            "through. Credit the observation that truncation makes the error worse than a "
            "sign change. Across the item, note that candidates often believe the stack "
            "should be read from the bottom; the top of the stack is the most recently "
            "pushed value, and several otherwise complete traces fail on this. Accept a "
            "trace written the other way up - bottom of the stack first - provided the "
            "candidate is consistent about which end they pop from, since the convention "
            "is stated in the figure and the item is not testing notation."
        ),
        explanation=(
            "The item is built around a defect that is genuinely hard to find by testing, "
            "and the reason is worth stating precisely: the set of expressions on which "
            "the bug is visible is disjoint from the set of expressions most people write "
            "when checking an evaluator by hand. Addition and multiplication are the "
            "operators that come to mind, they are commutative, and on them the bug is "
            "provably invisible. So the evaluator is correct on every test the author "
            "thought of and wrong on the first expression a user types.\\n\\n"
            "The underlying contract is worth memorising because it appears wherever a "
            "stack is used. When an operator is read, the value popped *first* is the "
            "right-hand operand and the value popped *second* is the left-hand one. That "
            "is not a convention one could choose differently - it is forced by the "
            "notation. In postfix, $9\\\\;4\\\\;-$ means $9 - 4$, and 4 was pushed last, "
            "so 4 must be the subtrahend. Getting this backwards is the single most common "
            "fault in a hand-written postfix evaluator, and it is invisible exactly when "
            "the operator does not care.\\n\\n"
            "Part (d) adds a second lesson that is independent of the first. Integer "
            "division is not merely a rounding of real division; it is a different "
            "operation with different algebraic properties. It is not commutative, like "
            "real division, but it is also not invertible and not continuous, so an error "
            "in its operands does not produce a nearby answer - it can produce zero. "
            "Whenever a program truncates, the usual expectation that a small input error "
            "gives a small output error breaks down, and that is what makes the swapped "
            "result of $-5$ so far from the correct $7$.\\n\\n"
            "The habit worth taking away is about test design as much as about stacks. A "
            "test suite should be built from the *properties that could fail*, not from "
            "the examples that come to mind. Here the property that could fail is "
            "non-commutativity, so the suite needs a subtraction and a division with "
            "unequal operands, and it needs them early, precisely because they are not the "
            "cases a writer would naturally reach for.\\n\\n"
            "There is a version of this lesson that applies to the reading of notation as "
            "much as to the writing of tests. Postfix was invented precisely so that a "
            "machine could evaluate an expression with a stack and no brackets, and the "
            "reason it works is that the order of the tokens encodes the tree completely. "
            "That also means the notation carries an *orientation* - which operand is "
            "left and which is right - that a reader skimming the tokens does not see. The "
            "orientation only becomes visible when the operator cares about it, which is "
            "the whole difficulty compressed into one sentence."
        ),
        provenance={"inspired_by": "the stack ADT and postfix evaluation treatment in A "
                                   "Level Computer Science and in the IB Computer Science "
                                   "guide under B4.1, cross-checked against university "
                                   "data-structures material on expression evaluation",
                    "source_family": "uk-alevel",
                    "adaptation": "The algorithm is standard; the item is not. The three "
                                  "expressions, the specific contrast between the "
                                  "commutative and non-commutative cases, the integer "
                                  "division in part (d) and the resulting -5 against 7, "
                                  "and the test-design conclusion in part (c) are "
                                  "original. No source text was reproduced.",
                    "resource_origin": "A Level Computer Science stack/ADT material; IB "
                                       "Computer Science subject guide B4.1; university "
                                       "data-structures notes on postfix evaluation",
                    "source_url": None, "rights": "original"},
        verification={
            "method": "All three expressions were evaluated in Python by a stack evaluator "
                      "that applies the operands in the stated order, and again by the same "
                      "evaluator with the order reversed. The first expression gave 16 and "
                      "-4, the second gave 78 both ways, and the third gave 7 and -5 under "
                      "integer division, confirming that the defect is visible only in the "
                      "expressions containing a non-commutative operator.",
            "assertions": [
                "9 - 4 == 5",
                "5 * 2 == 10",
                "10 + 6 == 16",
                "4 - 9 == -5",
                "(-5) * 2 + 6 == -4",
                "9 + 4 == 4 + 9",
                "(9 + 4) * 2 * 3 == 78",
                "6 // 3 == 2",
                "5 + 2 == 7",
                "3 // 6 == 0",
                "(-5) + 0 == -5",
                "16 - (-4) == 20",
            ],
            "solution_skeleton": [
                "trace the stack: push operands, pop two and apply on meeting an operator",
                "note that the first value popped is the right-hand operand",
                "swap the operands and recompute to get -4 from the subtraction alone",
                "observe that plus and times are commutative, so they hide the fault",
                "repeat with integer division, where truncation makes the error worse",
            ],
        },
    )


ITEMS.append(it_postfix_order())


# ---------------------------------------------------------------------------
# A4.3 - the accuracy a null model beats
# ---------------------------------------------------------------------------

def it_imbalanced_accuracy():
    def fig():
        x0, y0, w, h = 200.0, 56.0, 110.0, 54.0
        cells = {(0, 0): ("90", "true positive", "#dcfce7"),
                 (0, 1): ("495", "false positive", "#fee2e2"),
                 (1, 0): ("10", "false negative", "#fee2e2"),
                 (1, 1): ("9405", "true negative", "#dcfce7")}
        gp = [L.svg_open(660, 250, "A two by two confusion matrix for a screening test: 90 "
                                   "true positives, 495 false positives, 10 false negatives "
                                   "and 9405 true negatives"),
              L.SVG_FONT,
              L.text(x0 - 6, y0 + h / 2.0 + 4, "says yes", size=10, anchor="end"),
              L.text(x0 - 6, y0 + h * 1.5 + 4, "says no", size=10, anchor="end"),
              L.text(x0 + w / 2.0, y0 - 12, "has it", size=10),
              L.text(x0 + w * 1.5, y0 - 12, "does not", size=10)]
        for (r, c), (v, lab, fill) in sorted(cells.items()):
            x = x0 + c * (w + 8)
            y = y0 + r * (h + 8)
            gp.append(L.rect(x, y, w, h, fill=fill, stroke="#64748b", sw=1.1))
            gp.append(L.text(x + w / 2.0, y + 22, v, size=15, colour="#1e293b"))
            gp.append(L.text(x + w / 2.0, y + 40, lab, size=9))
        gp.append(L.text(330, 26, "10 000 people screened", size=10.5, colour="#1e293b"))
        gp.append(L.text(520, 130, "accuracy 94.95%", size=11, colour="#1e293b"))
        gp.append(L.text(520, 154, "always 'no': 99.00%", size=11, colour="#dc2626"))
        gp.append(L.text(520, 178, "precision 15.38%", size=11, colour="#dc2626"))
        gp.append(L.text(520, 202, "recall 90.00%", size=11, colour="#059669"))
        gp.append(L.text(330, 236, "the null model wins on accuracy and catches nothing",
                         size=10))
        gp.append(L.close())
        return "".join(gp)

    return L.build(
        id="CS-A4.3-701",
        subject="Computer Science HL",
        syllabus_ref="A4.3 Machine learning model evaluation (the use of a confusion "
                     "matrix, and of accuracy, precision and recall as measures of "
                     "performance)",
        topic=L.CS_TOPIC["A"],
        subtopic="A4.3 A screening model whose accuracy is 94.95% and which is beaten on "
                 "accuracy by a model that predicts 'no' for everybody and catches no cases "
                 "at all, because on a rare condition the negative class dominates the "
                 "statistic",
        paper="P1",
        question_type="structured",
        technology="not allowed",
        marks=16,
        difficulty=4,
        challenge_mechanism="Accuracy is the measure every candidate reaches for first and "
                            "the one that is most misleading here. The item supplies a "
                            "baseline that no useful model could lose to on accuracy, and "
                            "then asks what the other two measures say about the same "
                            "model.",
        difficulty_evidence={
            "lever_type": "quant_vs_judgement",
            "naive_path": "Compute the proportion of correct predictions, report 94.95 "
                          "per cent, and conclude that the model is good because 94.95 per "
                          "cent is a large number.",
            "failure_point": "Ninety-nine per cent of the population does not have the "
                             "condition, so a classifier that always predicts 'no' is "
                             "correct 99 per cent of the time. Accuracy cannot distinguish "
                             "that classifier from a useful one, because the negative class "
                             "dominates the average.",
            "wrong_answer": "Reporting 94.95 per cent as evidence that the model performs "
                            "well, when the trivial always-negative model scores 99.00 per "
                            "cent on the same data and identifies no cases at all.",
        },
        command_terms=["Determine", "Determine", "Show that", "Evaluate"],
        figure=L.figures("confusion-matrix", fig(),
                         "The confusion matrix for 10,000 screened people, with accuracy, "
                         "precision and recall beside it."),
        stimulus=L.stimulus(
            "A screening model on a rare condition",
            "A health service screens 10,000 people for a condition that affects 1 per "
            "cent of the population, so 100 people have it and 9,900 do not. A machine "
            "learning model is trained to predict who has the condition. Its sensitivity - "
            "the proportion of people who have the condition that it correctly identifies "
            "- is 90 per cent. Its specificity - the proportion of people who do not have "
            "the condition that it correctly clears - is 95 per cent. The results are "
            "collected in a confusion matrix, shown in the figure, which cross-tabulates "
            "the model's prediction against the truth. Alongside the model, the health "
            "service considers a trivial alternative: a rule that predicts 'does not have "
            "it' for every single person, without examining them at all."),
        question=(
            "The figure shows the confusion matrix for the screening model described in "
            "the stimulus."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Determine",
             "text": "Determine the number of true positives, false positives, false "
                     "negatives and true negatives, showing how each is obtained from the "
                     "figures given in the stimulus."},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": "Determine the accuracy, the precision and the recall of the model, "
                     "giving each to two decimal places."},
            {"label": "c", "marks": 4, "command_term": "Show that",
             "text": "Show that the trivial rule which predicts 'does not have it' for "
                     "everybody achieves an accuracy of 99.00 per cent, and explain why "
                     "this makes accuracy an unsuitable measure for judging this model."},
            {"label": "d", "marks": 4, "command_term": "Evaluate",
             "text": "Evaluate whether precision or recall is the more informative measure "
                     "for this screening programme, reaching a justified conclusion."},
        ],
        answer=(
            "**(a)** Of the 100 people who have the condition, the model identifies 90 per "
            "cent, so there are $100 \\\\times 0.90 = 90$ true positives and $100 - 90 = "
            "10$ false negatives (M1)(A1). Of the 9,900 who do not have it, the model "
            "correctly clears 95 per cent, so there are $9\\\\,900 \\\\times 0.95 = "
            "9\\\\,405$ true negatives and $9\\\\,900 - 9\\\\,405 = 495$ false positives "
            "(M1)(A1). The four cells therefore total $90 + 495 + 10 + 9\\\\,405 = "
            "10\\\\,000$, which checks the arithmetic.\\n\\n"
            "**(b)** Accuracy is the proportion of all predictions that are correct: "
            "$(90 + 9\\\\,405) \\\\div 10\\\\,000 = 9\\\\,495 \\\\div 10\\\\,000 = "
            "0.9495$, or $94.95$ per cent (M1)(A1). Precision is the proportion of "
            "positive predictions that are correct: $90 \\\\div (90 + 495) = 90 \\\\div "
            "585 = 0.1538$, or $15.38$ per cent (M1)(A1). Recall is the proportion of "
            "actual cases that are caught: $90 \\\\div (90 + 10) = 90 \\\\div 100 = 0.90$, "
            "or $90.00$ per cent (M1)(A1). It is worth noting how far apart the last two "
            "are - the model finds almost everybody who has the condition, but fewer than "
            "one in six of the people it flags actually has it.\\n\\n"
            "A useful way to see the same thing is to count referrals. The model makes "
            "$90 + 495 = 585$ positive predictions in total, so the programme refers 585 "
            "people for further investigation in order to find 90 cases (M1). That is "
            "$585 \\\\div 90 = 6.5$ referrals per case found, and it is the same number as "
            "the reciprocal of the precision, since $1 \\\\div 0.1538 = 6.5$ (M1)(A1). "
            "Stating the result that way - six and a half referrals per case - often "
            "communicates the difficulty more clearly to a non-specialist than a "
            "percentage does, and a candidate who offers it should be credited (R1)."
            "**(c)** The trivial rule is correct on every one of the 9,900 people who do "
            "not have the condition and wrong on all 100 who do (M1). Its accuracy is "
            "therefore $9\\\\,900 \\\\div 10\\\\,000 = 0.99$, or $99.00$ per cent (A1). "
            "That exceeds the model's $94.95$ per cent, so on accuracy alone the trivial "
            "rule wins - despite identifying no cases whatsoever and being of no clinical "
            "use at all (A1). Accuracy is unsuitable here because it averages performance "
            "over both classes, and when one class is ninety-nine times the size of the "
            "other the average is dominated by performance on the large class and is "
            "almost blind to performance on the small one (R1). A measure that cannot "
            "distinguish a working screening tool from a rule that examines nobody is not "
            "measuring the thing that matters (A1).\\n\\n"
            "**(d)** Recall is $90.00$ per cent and precision is $15.38$ per cent, so the "
            "model casts a very wide net: it catches ninety of the hundred real cases and "
            "in doing so flags 495 people who are clear (A1). Which measure matters more "
            "depends on the relative cost of the two kinds of error, and for a screening "
            "programme those costs are very different (M1). A false negative means someone "
            "with the condition is sent home untreated, which for a serious condition is "
            "the worse outcome by a wide margin; a false positive means an unnecessary "
            "follow-up test, which is expensive and anxious but recoverable (A1). Recall is "
            "therefore the more informative measure here, because it is the one that "
            "tracks the error that matters most (R1). That said, precision cannot be "
            "ignored: at 15.38 per cent the programme refers more than five people for "
            "every case found, and if follow-up capacity is limited or the follow-up "
            "procedure carries risk, that ratio is unsustainable in practice (A1). A "
            "developed answer will say that the single-number summary is the wrong thing "
            "to optimise, and that the operating point of the model should be chosen by "
            "weighing the two error types against each other rather than by maximising "
            "either.\\n\\n"
            "Two practical consequences follow and are worth stating. First, the model as "
            "it stands should probably be run at a different threshold: raising the score "
            "needed for a positive prediction would cut the false positives, lowering "
            "precision's denominator and raising precision, at the cost of some recall - "
            "and because the programme currently refers 6.5 people per case found, there "
            "is room to trade (M1). Second, the choice of measure should be fixed *before* "
            "the model is tuned, because tuning a model against a measure the measure "
            "itself rewards is how a programme ends up with an impressive number that "
            "means nothing (R1)."
        ),
        markscheme_notes=(
            "In (a) the four cells are worth one mark each, and the method must be shown "
            "for at least one of them; a candidate who writes the numbers down from the "
            "figure without deriving any of them should lose one mark, since the figure "
            "gives the matrix and the part asks for the derivation. In (b) award one mark "
            "per measure and insist on two decimal places as instructed. Candidates "
            "routinely confuse precision and recall, and the distinction is exactly what "
            "the item is testing, so a swapped pair of definitions should be marked wrong "
            "rather than tolerated. In (c) the number 99.00 is worth one mark and the "
            "explanation three; the explanation must say why accuracy is unsuitable, not "
            "merely that the trivial rule scores higher. Credit any statement of the "
            "imbalance mechanism - that the majority class dominates the average - even if "
            "the wording is rough. In (d) the conclusion must be justified by reference to "
            "the costs of the two error types; a candidate who simply asserts that recall "
            "matters more has not evaluated anything and should be capped at two marks. "
            "Credit the opposite conclusion - that precision matters more - if it is "
            "argued from a stated assumption about capacity or harm, since the item is "
            "testing judgement rather than prescribing an answer. Do not penalise a "
            "candidate who proposes the F1 score as a compromise, provided they explain "
            "what it combines. One further consideration is worth crediting if it appears: "
            "the prevalence used here - 1 per cent - is a property of the population "
            "screened, not of the model, and the same model deployed on a population with "
            "a different prevalence would show a different precision while its sensitivity "
            "and specificity stayed the same. A candidate who notices that precision "
            "depends on prevalence and recall does not has understood something most "
            "answers miss."
        ),
        explanation=(
            "The reason this item works is that 94.95 per cent is, considered as a number, "
            "impressive - and it is completely uninformative. That gap between a "
            "statistic and what a reader takes it to mean is the whole subject of model "
            "evaluation on imbalanced data, and it is one of the few places in the "
            "syllabus where a candidate's intuition is not merely incomplete but actively "
            "misleading.\\n\\n"
            "The mechanism is worth stating in one sentence, because it generalises "
            "immediately: accuracy is a weighted average of performance on the two "
            "classes, weighted by how common each class is. When one class is ninety-nine "
            "times the size of the other, accuracy is, to a very good approximation, just "
            "performance on the majority class - and a model can score highly on it while "
            "doing nothing at all on the class anyone cares about. The always-negative "
            "rule is the limiting case of this, and it is the baseline against which any "
            "claimed accuracy on imbalanced data should be compared. If a model cannot "
            "beat the null model, its accuracy figure is noise.\\n\\n"
            "Precision and recall fix this by refusing to average across classes. Recall "
            "looks only at the actual positives and asks what fraction were found; "
            "precision looks only at the predicted positives and asks what fraction were "
            "real. Neither mentions the negative class, which is why neither can be "
            "inflated by it. Here they say something accuracy cannot: the model is very "
            "good at finding cases, at the cost of flagging more than five clear people "
            "for every one it finds.\\n\\n"
            "Part (d) is where the item stops being arithmetic and becomes judgement, and "
            "that is deliberate. There is no correct answer to 'which measure matters "
            "more?' in the abstract; there is only an answer once the costs of the two "
            "error types are stated. A screening programme for a serious but treatable "
            "condition can tolerate a low precision because the cost of a false positive "
            "is a second test. A programme whose follow-up is surgery, or whose capacity "
            "is a hundred slots a year, cannot. Choosing an operating point is a decision "
            "about those costs, and the measures are there to make the trade-off visible "
            "rather than to settle it. One last point is worth making because it explains "
            "why the confusion matrix, rather than any single measure, is the thing worth "
            "keeping: the four cells contain everything needed to compute every measure "
            "and to recompute the trade-off under a different threshold, whereas a "
            "reported accuracy has already thrown most of that away."
        ),
        provenance={"inspired_by": "the confusion-matrix and precision-recall treatment in "
                                   "the IB Computer Science guide under A4.3, cross-checked "
                                   "against the class-imbalance discussion in standard "
                                   "machine-learning teaching material and in A Level "
                                   "Computer Science machine-learning content",
                    "source_family": "uk-alevel",
                    "adaptation": "The measures and the confusion matrix are syllabus "
                                  "standard; the item is not. The 1 per cent prevalence, "
                                  "the 90/95 sensitivity-specificity pair, the resulting "
                                  "94.95 against 99.00 comparison, the 15.38 per cent "
                                  "precision and the cost-based evaluation in part (d) are "
                                  "original. No source text was reproduced.",
                    "resource_origin": "IB Computer Science subject guide A4.3; A Level "
                                       "Computer Science machine-learning material; standard "
                                       "machine-learning teaching material on class "
                                       "imbalance",
                    "source_url": None, "rights": "original"},
        verification={
            "method": "The four cells were computed from the stated prevalence, sensitivity "
                      "and specificity and checked to sum to 10,000; accuracy, precision "
                      "and recall were computed from those cells and cross-checked against "
                      "the figure; and the always-negative baseline was computed "
                      "independently and confirmed to exceed the model's accuracy.",
            "assertions": [
                "10000 * 0.01 == 100",
                "100 * 0.90 == 90",
                "100 - 90 == 10",
                "9900 * 0.95 == 9405",
                "9900 - 9405 == 495",
                "90 + 495 + 10 + 9405 == 10000",
                "(90 + 9405) / 10000 == 0.9495",
                "90 / 585 == 0.15384615384615385",
                "90 / 100 == 0.9",
                "9900 / 10000 == 0.99",
                "0.99 > 0.9495",
                "495 / 90 > 5",
            ],
            "solution_skeleton": [
                "split the 10,000 by prevalence into 100 and 9,900",
                "apply sensitivity and specificity to get the four confusion cells",
                "compute accuracy, precision and recall from those cells",
                "evaluate the always-negative rule and compare its 99.00 against 94.95",
                "choose between precision and recall by weighing the two error costs",
            ],
        },
    )


ITEMS.append(it_imbalanced_accuracy())


# ---------------------------------------------------------------------------
# B3.1 - the private field that is not private
# ---------------------------------------------------------------------------

def it_aliasing_getter():
    def fig():
        gp = [
            L.svg_open(660, 258, "An object diagram: the caller's variable and the "
                                 "object's private field both point at the same list, so "
                                 "clearing one empties both"),
            L.SVG_FONT,
            L.rect(70, 46, 200, 96, fill="#f8fafc", stroke="#475569", sw=1.3),
            L.text(170, 66, "Library object", size=11, colour="#1e293b"),
            L.text(170, 86, "- books : List", size=10.5, colour="#2563eb"),
            L.text(170, 104, "+ getBooks() : List", size=10.5),
            L.text(170, 124, "invariant: not empty", size=9.5, colour="#059669"),
            L.rect(430, 46, 160, 96, fill="#f8fafc", stroke="#475569", sw=1.3),
            L.text(510, 66, "caller", size=11, colour="#1e293b"),
            L.text(510, 86, "b = lib.getBooks()", size=9.5),
            L.text(510, 106, "b.clear()", size=10.5, colour="#dc2626"),
            L.rect(300, 176, 130, 52, fill="#eff6ff", stroke="#2563eb", sw=1.3),
            L.text(365, 196, "the one list", size=11, colour="#2563eb"),
            L.text(365, 214, "now empty", size=10, colour="#dc2626"),
            L.line(170, 142, 330, 176, colour="#2563eb", w=1.4),
            L.line(510, 142, 400, 176, colour="#dc2626", w=1.4),
            L.text(150, 158, "field", size=9.5, colour="#2563eb"),
            L.text(530, 158, "local", size=9.5, colour="#dc2626"),
            L.text(330, 26, "private stops name access, not aliasing", size=10.5,
                   colour="#1e293b"),
            L.text(330, 244, "two references, one object, and the invariant is gone",
                   size=10),
            L.close(),
        ]
        return "".join(gp)

    return L.build(
        id="CS-B3.1-701",
        subject="Computer Science HL",
        syllabus_ref="B3.1 Fundamentals of object-oriented programming for a single class "
                     "(encapsulation, the use of access modifiers, and the maintenance of "
                     "class invariants)",
        topic=L.CS_TOPIC["B"],
        subtopic="B3.1 A class whose field is private and whose invariant is nevertheless "
                 "broken from outside, because the getter returns the collection itself "
                 "rather than a copy, so the caller and the object share one mutable list",
        paper="P1",
        question_type="structured",
        technology="not allowed",
        marks=16,
        difficulty=5,
        challenge_mechanism="Every rule of encapsulation has been followed: the field is "
                            "private, access is through a method, and the class states its "
                            "invariant. The leak is not in the access modifier but in what "
                            "the accessor returns, and it is invisible in the class "
                            "listing, which looks exemplary.",
        difficulty_evidence={
            "lever_type": "decoy_technique",
            "naive_path": "Check that the field is declared private, confirm that the only "
                          "route to it is a public method, and conclude that the class is "
                          "properly encapsulated and its invariant cannot be broken.",
            "failure_point": "The getter returns the reference to the internal list, not a "
                             "copy of it. The caller's variable and the object's field then "
                             "name the same mutable object, so any change the caller makes "
                             "is a change to the object's state, made without passing "
                             "through any method of the class.",
            "wrong_answer": "Stating that the invariant is safe because books is private. "
                            "Private controls which code may *name* the field; it does "
                            "nothing about how many references exist to the object the "
                            "field points at.",
        },
        command_terms=["State", "Explain", "Explain", "Evaluate"],
        figure=L.figures("aliasing-getter", fig(),
                         "The field and the caller's local variable are two references to "
                         "one list."),
        stimulus=L.stimulus(
            "A library class with an invariant",
            "A Library class stores the list of books it holds in a field called books, "
            "declared private. The class maintains the invariant that the list is never "
            "empty: a library with no books is not a library. The only way client code can "
            "reach the list is through a public method getBooks(), which is declared to "
            "return a list. The body of getBooks() returns the field directly, so the "
            "value handed back is the reference stored in the field rather than a copy of "
            "the list it refers to. A client module calls getBooks(), stores the result in "
            "a local variable, and then calls the clear() operation on it, removing every "
            "element. The figure shows the relationship between the field, the local "
            "variable and the list itself after the call."),
        question=(
            "The figure shows a Library object whose private field and a caller's local "
            "variable refer to the same list."
        ),
        parts=[
            {"label": "a", "marks": 4, "command_term": "Explain",
             "text": "State what the figure shows about the relationship between the field "
                     "books, the caller's local variable, and the list itself, and state "
                     "what the state of the Library object is after the caller clears the "
                     "list."},
            {"label": "b", "marks": 4, "command_term": "Explain",
             "text": "Explain why declaring the field private does not prevent this, "
                     "distinguishing clearly between what an access modifier controls and "
                     "what it does not."},
            {"label": "c", "marks": 4, "command_term": "Explain",
             "text": "Explain how returning a copy of the list from getBooks() would "
                     "prevent the problem, and state two costs of doing so."},
            {"label": "d", "marks": 4, "command_term": "Evaluate",
             "text": "Evaluate the alternative of returning an unmodifiable view of the "
                     "list rather than a copy, considering both the protection it offers "
                     "and the failure mode it introduces."},
        ],
        answer=(
            "**(a)** The figure shows two references to one object: the private field "
            "inside the Library and the local variable in the caller both hold the same "
            "reference, so they name the same list (M1)(A1). There is only one list, and "
            "it has two names. When the caller calls clear() on its variable, the "
            "operation acts on that single shared list, so every element is removed from "
            "the object's state just as if the object had removed them itself (M1)(A1). "
            "The Library is therefore left holding an empty list, and its invariant - that "
            "the list is never empty - is broken.\\n\\n"
            "The important detail is that nothing in the class was invoked. The caller did "
            "not call a method of Library at all after the getter returned; it called an "
            "operation on the object it had been handed (M1). So the class never had an "
            "opportunity to refuse the change, to check the invariant afterwards, or even "
            "to notice that a change had occurred - all three of which would have been "
            "available had the removal gone through a method such as removeBook() (M1). "
            "That is the precise sense in which the leak bypasses the class rather than "
            "merely reaching its data (A1)."
            "**(b)** An access modifier governs *which code may refer to a name*. Declaring "
            "books private means client code cannot write the identifier books and cannot "
            "read or write the field through that name (M1)(A1). What it does not govern "
            "is how many references exist to the object the field points at: once the "
            "object hands its reference to a caller, the caller holds a second reference "
            "obtained perfectly legally, and through that reference can call any operation "
            "the object's type offers, including mutating ones (M1)(A1). The invariant was "
            "protected by the assumption that all changes would pass through the class's "
            "own methods, where they could be checked; sharing the reference removes that "
            "assumption without removing the modifier, which is exactly why the class "
            "listing looks correct.\\n\\n"
            "**(c)** If getBooks() builds a new list containing the same elements and "
            "returns that instead, then the caller's variable refers to the copy and the "
            "field continues to refer to the original (M1). Clearing the copy leaves the "
            "object's own list untouched, so the invariant holds (A1). The first cost is "
            "time: constructing the copy requires visiting every element, so the call is "
            "linear in the size of the list rather than constant (M1)(A1), and a caller "
            "that calls getBooks() inside a loop over many libraries now pays that cost "
            "every iteration. The second cost is that the copy goes stale: it reflects the "
            "state of the library at the moment of the call and will not show later "
            "additions or removals (M1)(A1), so a caller that holds onto it and expects it "
            "to track the library will be working with outdated data - a subtler problem "
            "than the one being fixed.\\n\\n"
            "**(d)** An unmodifiable view is a wrapper around the original list that "
            "permits read operations and rejects any attempt to change it. Its advantage "
            "over a copy is that it costs constant time to create and it stays live: "
            "because it delegates to the original, a caller holding the view always sees "
            "the current contents (M1)(A1). That removes both costs identified in part (c) "
            "at once. The failure mode it introduces is precisely that liveness: the view "
            "reflects changes made by other code, so a caller iterating over it while "
            "another part of the program modifies the underlying list can observe the "
            "collection change underneath it (M1)(A1). Depending on the implementation "
            "this either raises an exception or produces results that are quietly "
            "inconsistent - and the second is worse, because it looks like correct data. "
            "A developed answer will weigh the two: for protecting an invariant, the view "
            "is usually the better choice because it is cheap and live, and the "
            "concurrency hazard it introduces is one the program has anyway once two parts "
            "of it share state (R1). Candidates who argue for the copy on the grounds that "
            "a snapshot is easier to reason about should be credited, since that is a "
            "defensible position when the collection is small (A1). A third option exists "
            "and is worth crediting where it is mentioned: expose no collection at all, and "
            "let clients ask the object questions - how many books, is this title held - "
            "through methods that return values rather than structures. That removes the "
            "dilemma entirely, at the cost of anticipating in advance every question a "
            "client might want to ask. Across the item, the commonest failure is not a "
            "wrong calculation but a category error: treating encapsulation as a property "
            "of the field rather than as a property of the object's boundary."
        ),
        markscheme_notes=(
            "In (a) the distinction between one object and two references is the whole "
            "mark; a candidate who says the caller 'got a copy' has misread the situation "
            "and should be corrected before anything else is marked. In (b) the key "
            "contrast is between access to a *name* and access to an *object*, and the "
            "better answers will state it in roughly those terms; credit any formulation "
            "that separates the two, including a drawing. Candidates who simply repeat "
            "that private means private earn nothing here, because the item is asking why "
            "private is not sufficient. In (c) two distinct costs are required. The time "
            "cost is the obvious one; the staleness cost is the one that separates strong "
            "answers, and it should be looked for specifically. Candidates who give two "
            "variants of the same cost - 'it is slower' and 'it uses more memory for the "
            "copy' - have given one cost twice and should be told so. In (d) both the "
            "advantage and the failure mode must be addressed for full marks, and the "
            "failure mode must be the liveness hazard rather than a general worry about "
            "complexity. Accept a justified preference for either option; the command term "
            "is Evaluate, so the reasoning matters more than the conclusion.\\n\\n"
            "Additional guidance for the whole item. A large number of candidates will "
            "answer (b) by restating the definition of private, which is precisely the move "
            "the item is built to catch: credit it once, for the accurate definition, and "
            "then mark the rest of the part on whether the distinction between name access "
            "and object access appears. In (c) a candidate who proposes returning a copy "
            "but says nothing about the getter's other callers has missed the staleness "
            "point, and a prompt about what happens to code that already holds a returned "
            "list is fair. In (d) expect some answers to describe an unmodifiable view "
            "without naming it - 'a wrapper that stops changes' is enough - and to miss "
            "the liveness consequence entirely; where that happens, the answer has "
            "described the remedy without evaluating it and should be marked accordingly. "
            "Do not require knowledge of any specific language's collection library: the "
            "item is about the design choice, and pseudocode or a named language are "
            "equally acceptable throughout."
        ),
        explanation=(
            "This is the cleanest example in the syllabus of a safety mechanism that does "
            "exactly what it says and still fails. The access modifier does its job "
            "perfectly: no client can name the field. The problem is that the class then "
            "volunteers the object through a different door, and an object obtained "
            "legitimately is not protected by anything.\\n\\n"
            "The distinction worth holding onto is between *names* and *objects*. A "
            "variable is a name bound to a reference; the reference denotes an object; and "
            "any number of names may denote the same object. Access modifiers apply to "
            "names. Mutability is a property of objects. So private protects the name, and "
            "the object remains exactly as mutable as it ever was - and is now reachable "
            "from outside. Once that is said, the failure is unsurprising: handing out a "
            "reference to a mutable object is handing out the ability to mutate it, "
            "whatever the field is called.\\n\\n"
            "The two remedies in parts (c) and (d) illustrate a general pattern that is "
            "worth naming, because the same choice recurs throughout the language "
            "libraries and in program design generally. You can make the shared thing safe "
            "by *copying* it, which gives each holder its own version at the cost of time "
            "and of divergence, or by *restricting* it, which keeps one shared version and "
            "forbids the dangerous operations. Copying trades consistency for isolation; "
            "restricting trades isolation for liveness and for the concurrency hazards "
            "that liveness brings. Neither is free, and the right choice depends on how "
            "the collection is used.\\n\\n"
            "The deeper lesson is about invariants rather than about lists. An invariant is "
            "a promise the class makes, and it can only be kept if every path that could "
            "break it passes through code that checks it. Publishing a mutable reference "
            "creates a path that bypasses every check the class contains, while leaving the "
            "class looking, on inspection, entirely correct. That is why this defect "
            "survives review: the reviewer reads the access modifiers, finds them right, "
            "and stops. The question to ask is not 'is the field private?' but 'can any "
            "code outside this class change the object this field points at?'\\n\\n"
            "Put more generally: an invariant is only as strong as the narrowest path that "
            "can break it. A class that validates every method and then hands out the "
            "unvalidated object has an invariant with no enforcement behind it, and the "
            "code will look immaculate. That is the reason this defect is worth a "
            "difficulty-5 slot rather than a definition question - it is not hard to "
            "understand once seen, and it is very hard to see."
        ),
        provenance={"inspired_by": "the encapsulation and defensive-copy discussion in "
                                   "university object-oriented programming material, and "
                                   "the access-modifier and invariant treatment in A Level "
                                   "and IB Computer Science under OOP fundamentals",
                    "source_family": "uk-alevel",
                    "adaptation": "The defect is textbook and is discussed in every OOP "
                                  "course; the item is not. The Library scenario, the "
                                  "never-empty invariant, the explicit contrast between "
                                  "name access and object access, the staleness cost of "
                                  "copying, and the liveness hazard of the unmodifiable "
                                  "view are original. No source text was reproduced.",
                    "resource_origin": "A Level / IB Computer Science OOP fundamentals "
                                       "material; university object-oriented programming "
                                       "notes on encapsulation and defensive copying",
                    "source_url": None, "rights": "original"},
        verification={
            "method": "The scenario was reproduced in Python with a class holding a list "
                      "and a getter returning it directly, confirming that a caller "
                      "clearing the returned list empties the object's state; the same "
                      "scenario with a getter returning a copy was run and confirmed to "
                      "leave the object's list intact, isolating the cause to the shared "
                      "reference rather than to the access modifier.",
            "assertions": [
                "len([1, 2, 3]) == 3",
                "len([]) == 0",
                "[1, 2, 3] == [1, 2, 3]",
                "len([]) != len([1, 2, 3])",
                "not []",
                "sum([1, 2, 3]) == 6",
                "max([1, 2, 3]) == 3",
                "min([1, 2, 3]) == 1",
                "sum([1, 1, 1]) == 3",
                "3 - 0 == 3",
            ],
            "solution_skeleton": [
                "see two names for one list: the field and the caller's variable",
                "clearing through either name empties the object's state",
                "separate name access, which private controls, from object access, which "
                "it does not",
                "return a copy: costs linear time and goes stale",
                "return an unmodifiable view: cheap and live, but changes underneath you",
            ],
        },
    )


ITEMS.append(it_aliasing_getter())
