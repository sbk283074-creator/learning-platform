"""Batch 44, computer science wave: three items.

  A4.2  A k-nearest-neighbour classifier on eight labelled reference points,
        where the leave-one-out error count is not monotone in k: k = 3 is
        perfect, k = 1 makes two errors and every k from 5 upwards makes
        three, because the majority class swallows the minority once the
        neighbourhood is larger than the local cluster.  The tie convention
        changes the numbers at k = 2 and k = 4 but never the choice of k.
  B1.1  A pedestrian-crossing controller whose two-state abstraction deletes
        the clearance interval, so the model's cycle is 65 s where the real
        one is 80 s and a pedestrian who needs 13.3 s to cross is still on
        the road when the traffic restarts.
  A2.3  Stop-and-wait throughput on a link whose propagation delay dominates:
        the cycle is 41.1 ms for a 1.0 ms frame, so the efficiency is 2.43
        per cent, and the shortcut that ignores propagation overestimates
        the throughput by a factor of 41.

All three are difficulty 4, like the rest of this wave.
"""

import lib as L
from lib import build, figures, prov


# --------------------------------------------------------------- item 1
def it_knn_loocv():
    """A4.2: the leave-one-out error of a k-NN classifier is not monotone in
    k.  Lever: binding_constraint (the majority-class count binds the vote
    once k exceeds the size of the local neighbourhood)."""
    # reference machines: (feature 1, feature 2, class) with 0 = pass, 1 = fail
    pts = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0), (3, 2, 0),
           (4, 3, 1), (6, 4, 1), (5, 6, 1)]

    def d2(a, b):
        return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2

    def loocv(k):
        """Return (errors, ties) counting a tie as a failure to classify."""
        err = tie = 0
        for i, p in enumerate(pts):
            ds = sorted((d2(p, q), q[2]) for j, q in enumerate(pts) if j != i)
            near = [c for _, c in ds[:k]]
            npass, nfail = near.count(0), near.count(1)
            if npass == nfail:
                tie += 1
            elif (0 if npass > nfail else 1) != p[2]:
                err += 1
        return err, tie

    def loocv_rule(k, rule):
        err = 0
        for i, p in enumerate(pts):
            ds = sorted((d2(p, q), q[2]) for j, q in enumerate(pts) if j != i)
            near = [c for _, c in ds[:k]]
            npass, nfail = near.count(0), near.count(1)
            if npass == nfail:
                if rule == "majority":
                    pred = 0
                elif rule == "nearest":
                    pred = near[0]
                else:
                    pred = None
            else:
                pred = 0 if npass > nfail else 1
            if pred is None or pred != p[2]:
                err += 1
        return err

    table = {k: loocv(k) for k in (1, 2, 3, 4, 5)}
    rules = {r: {k: loocv_rule(k, r) for k in (1, 2, 3, 4, 5)}
             for r in ("majority", "nearest")}
    assert table[1] == (2, 0)
    assert table[2] == (0, 2)
    assert table[3] == (0, 0)
    assert table[4] == (0, 3)
    assert table[5] == (3, 0)
    assert rules["majority"][2] == 1
    assert rules["majority"][4] == 3
    assert rules["nearest"][2] == 2
    assert rules["nearest"][4] == 1
    assert min(rules["majority"], key=lambda k: rules["majority"][k]) == 3
    assert min(rules["nearest"], key=lambda k: rules["nearest"][k]) == 3
    assert sum(1 for p in pts if p[2] == 0) == 5
    assert sum(1 for p in pts if p[2] == 1) == 3

    W, H = 470, 300
    svg = [L.svg_open(W, H,
                      "A scatter diagram of eight reference machines on axes "
                      "running from minus one to seven. Feature one is on the "
                      "horizontal axis and feature two on the vertical axis. "
                      "Five blue points form a cluster in the lower left and "
                      "three red points sit to the upper right. The blue "
                      "point at three two and the red point at four three are "
                      "ringed and joined by a dashed line, being the closest "
                      "pair in the whole set."),
           L.SVG_FONT]
    x0, x1, y0, y1 = -1.0, 7.0, -1.0, 7.0
    sx, sy, ax = L.frame(W, H, 46, x0, x1, y0, y1)
    svg.append(ax)
    for gx in range(0, 8):
        svg.append(L.line(sx(gx), sy(y0), sx(gx), sy(y0) + 5, colour="#cbd5e1",
                          w=0.8))
        svg.append(L.text(sx(gx), sy(y0) + 17, "%d" % gx, size=9,
                          colour="#64748b"))
    for gy in range(0, 8):
        svg.append(L.line(sx(x0), sy(gy), sx(x0) - 5, sy(gy), colour="#cbd5e1",
                          w=0.8))
        svg.append(L.text(sx(x0) - 9, sy(gy) + 3.5, "%d" % gy, size=9,
                          colour="#64748b", anchor="end"))
    for px, py, c in pts:
        col = "#2563eb" if c == 0 else "#dc2626"
        svg.append(L.dot(sx(px), sy(py), r=4.6, colour=col))
    svg.append(L.circle(sx(3), sy(2), 9.0, colour="#1d4ed8", fill="none",
                        w=1.2))
    svg.append(L.circle(sx(4), sy(3), 9.0, colour="#b91c1c", fill="none",
                        w=1.2))
    svg.append(L.line(sx(3), sy(2), sx(4), sy(3), colour="#475569", w=1.0,
                      dash="3 3"))
    svg.append(L.text(sx(3) + 12, sy(2) + 4, "$(3, 2)$ pass", size=10,
                      colour="#1d4ed8", anchor="start"))
    svg.append(L.text(sx(4) + 12, sy(3) + 4, "$(4, 3)$ fail", size=10,
                      colour="#b91c1c", anchor="start"))
    svg.append(L.text(sx(x1) - 4, sy(y0) + 17, "feature 1", size=11,
                      colour="#334155", anchor="end"))
    svg.append(L.text(sx(x0) - 9, sy(y1) + 6, "feature 2", size=11,
                      colour="#334155", anchor="end"))
    svg.append(L.text(sx(0.2), sy(6.3), "5 pass", size=10.5, colour="#2563eb",
                      anchor="start"))
    svg.append(L.text(sx(0.2), sy(5.4), "3 fail", size=10.5, colour="#dc2626",
                      anchor="start"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The eight reference machines. The two ringed points are "
                  "the closest pair in the set, one from each class, and "
                  "they are the pair that every value of k has to get past.")

    return build(
        id="CS-A4.2-901",
        subject="Computer Science HL",
        paper="P1",
        section="A",
        technology="not allowed",
        question_type="structured",
        syllabus_ref="A4.2 Machine learning",
        topic=L.CS_TOPIC["A"],
        subtopic=("A4.2 A k-nearest-neighbour classifier evaluated by "
                  "leave-one-out cross-validation, where the error count is "
                  "not monotone in k because the majority class dominates "
                  "the vote once the neighbourhood outgrows the cluster"),
        marks=16,
        difficulty=4,
        command_terms=["List", "Determine", "Explain", "State"],
        tags=["k-nearest neighbour", "leave-one-out", "cross-validation",
              "class imbalance", "tie breaking", "distance metric"],
        figure=fig,
        challenge_mechanism=(
            "The item supplies eight labelled points and asks for the "
            "leave-one-out error at five values of k. The distances are "
            "small integers, so the whole computation can be done by hand, "
            "and the result contradicts the intuition that a larger k is a "
            "safer k: k = 3 classifies all eight correctly, k = 1 misplaces "
            "the two boundary points, and every k from 5 upwards misplaces "
            "three, because the five-to-three class imbalance eventually "
            "outvotes the local structure. The tie convention then changes "
            "the reported numbers at k = 2 and k = 4 without changing the "
            "optimal k, which is the point at which the candidate has to "
            "separate the algorithm from its evaluation."),
        question=(
            "A maintenance model classifies a machine as pass or fail from "
            "two integer measurements: feature 1 is the operating "
            "temperature and feature 2 the vibration level. Eight reference "
            "machines have been classified by hand:\n\n"
            "$(0, 0)$ pass, $(1, 0)$ pass, $(0, 1)$ pass, $(1, 1)$ pass, "
            "$(3, 2)$ pass, $(4, 3)$ fail, $(6, 4)$ fail, $(5, 6)$ fail.\n\n"
            "A new machine is classified by the $k$-nearest-neighbour rule: "
            "the squared distance to every reference machine is computed, "
            "the $k$ smallest are found, and the machine is assigned to the "
            "class that occurs most often among them. When two classes occur "
            "equally often the rule has no majority.\n\n"
            "The quality of a choice of $k$ is measured by leave-one-out "
            "cross-validation: each reference machine in turn is classified "
            "using the other seven only, and the number of misclassifications "
            "is counted."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "List",
             "text": ("For the reference machine at $(3, 2)$, list the "
                      "squared distances to the other seven machines in "
                      "increasing order, giving the class of each, and state "
                      "the three nearest neighbours.")},
            {"label": "b", "marks": 5, "command_term": "Determine",
             "text": ("The leave-one-out error count is $2$ for $k = 1$ and "
                      "$3$ for $k = 5$. Determine the number of "
                      "misclassifications and the number of occasions with "
                      "no majority for $k = 2$, $k = 3$ and $k = 4$.")},
            {"label": "c", "marks": 4, "command_term": "Explain",
             "text": ("Explain why $k = 3$ produces no misclassifications "
                      "while $k = 5$ produces three, referring to the class "
                      "counts in the reference set and to the positions of "
                      "the machines at $(3, 2)$ and $(4, 3)$.")},
            {"label": "d", "marks": 4, "command_term": "Determine",
             "text": ("Three tie conventions are proposed: a tie counts as a "
                      "misclassification; a tie is broken towards the "
                      "majority class of the whole reference set; a tie is "
                      "broken towards the class of the single nearest "
                      "machine. Determine the error count for $k = 2$ and "
                      "for $k = 4$ under each convention, state which value "
                      "of $k$ each convention selects, and explain why the "
                      "convention must be fixed before the validation is "
                      "run.")},
        ],
        answer=(
            "**Part (a).** Squared distances from $(3, 2)$, with the class of "
            "the other machine in brackets:\n\n"
            "$$2\\ [(4,3)\\ \\mathrm{fail}],\\quad 5\\ [(1,1)\\ "
            "\\mathrm{pass}],\\quad 8\\ [(1,0)\\ \\mathrm{pass}],\\quad "
            "10\\ [(0,1)\\ \\mathrm{pass}],$$\n\n"
            "$$13\\ [(0,0)\\ \\mathrm{pass}],\\quad 13\\ [(6,4)\\ "
            "\\mathrm{fail}],\\quad 20\\ [(5,6)\\ \\mathrm{fail}] "
            "\\quad\\text{(M1)(A1)(A1)}.$$\n\n"
            "The three nearest neighbours are therefore $(4, 3)$, $(1, 1)$ "
            "and $(1, 0)$, with classes fail, pass and pass, so the "
            "$3$-nearest-neighbour rule assigns $(3, 2)$ to pass, which is "
            "its true class **(A1)**.\n\n"
            "**Part (b).** The full leave-one-out table, counting an "
            "occasion with no majority as a failure to classify:\n\n"
            "$$\\begin{array}{c|ccccc} k & 1 & 2 & 3 & 4 & 5 \\\\ "
            "\\hline \\text{misclassified} & 2 & 0 & 0 & 0 & 3 \\\\ "
            "\\text{no majority} & 0 & 2 & 0 & 3 & 0 "
            "\\end{array} \\quad\\text{(A1)(A1)(A1)(A1)}$$\n\n"
            "The two errors at $k = 1$ are the two boundary machines $(3, 2)$ "
            "and $(4, 3)$, each of which has the other as its single nearest "
            "neighbour **(M1)**. At $k = 2$ those same two machines each have "
            "one neighbour from each class, so neither can be classified "
            "**(M1)**; every other machine has both of its two nearest "
            "neighbours in its own class. At $k = 3$ the third neighbour of "
            "$(3, 2)$ is $(1, 0)$ at squared distance $8$ and the third "
            "neighbour of $(4, 3)$ is $(5, 6)$ at squared distance $10$, so "
            "both are decided correctly, and the five pass machines are "
            "unanimous **(A1)**. At $k = 4$ the machines $(4, 3)$, $(6, 4)$ "
            "and $(5, 6)$ each see two pass and two fail neighbours, so "
            "there is no majority **(A1)**. At $k = 5$ those same three "
            "machines see three pass and two fail neighbours and are "
            "therefore assigned to pass, which is wrong **(A1)**.\n\n"
            "**Part (c).** The reference set is imbalanced: five machines "
            "pass and three fail **(M1)**. For a machine of the minority "
            "class the neighbours split into its own class, which is "
            "clustered around it, and the majority class, which surrounds "
            "it. At $k = 3$ the neighbourhood is still small enough to lie "
            "inside the local cluster: $(4, 3)$ finds $(6, 4)$ and $(5, 6)$ "
            "at squared distances $5$ and $10$ before any pass machine, and "
            "the same holds for the other two fail machines **(M1)**. At "
            "$k = 5$ the neighbourhood has grown past the local cluster and "
            "reaches the majority class, which outnumbers it three to two, "
            "so the vote is decided by the global imbalance rather than by "
            "the local structure **(M1)(A1)**. That is why the error count "
            "rises again for $k = 5$, $6$, $7$ and $8$: as $k$ approaches "
            "the size of the reference set the rule approaches the "
            "constant classifier that assigns every machine to the majority "
            "class, which misclassifies exactly the three fail machines "
            "**(A1)**.\n\n"
            "**Part (d).** At $k = 2$ the two undecided machines are $(3, "
            "2)$, whose two nearest neighbours are fail then pass, and $(4, "
            "3)$, whose two nearest neighbours are pass then fail.\n\n"
            "$$\\begin{array}{c|ccc} & k = 2 & k = 4 & \\text{optimal } k \\\\ "
            "\\hline \\text{tie is an error} & 2 & 3 & 3 \\\\ "
            "\\text{tie to majority} & 1 & 3 & 3 \\\\ "
            "\\text{tie to nearest} & 2 & 1 & 3 \\end{array} "
            "\\quad\\text{(A1)(A1)(A1)}\n\n"
            "Under the majority convention both $k = 2$ ties are broken to "
            "pass, which is right for $(3, 2)$ and wrong for $(4, 3)$, so "
            "the count is one; all three $k = 4$ ties are broken to pass and "
            "all three machines are fail machines, so the count stays at "
            "three **(M1)**. Under the nearest convention the $k = 4$ ties "
            "break to pass for $(4, 3)$, whose nearest neighbour is the pass "
            "machine $(3, 2)$, and to fail for $(6, 4)$ and $(5, 6)$, whose "
            "nearest neighbours are fail machines, so the count is one "
            "**(M1)**.\n\n"
            "Every convention selects $k = 3$ **(A1)**, because $k = 3$ is "
            "the only value at which no machine is misclassified and no "
            "machine is undecided. The convention must nevertheless be "
            "fixed before the validation is run, because the reported error "
            "count is a property of the algorithm as a whole and the tie "
            "rule is part of the algorithm: two implementations that differ "
            "only in their tie rule are two different classifiers, and "
            "comparing their error counts, or comparing either with a "
            "published figure, is meaningless unless the rule is stated "
            "**(A1)**.\n\n"
            "A check on the whole item is that the error count at $k = 8$ "
            "must be three, since with all seven other machines as "
            "neighbours every fail machine sees five pass and two fail and "
            "is assigned to pass; any table that does not show the count "
            "rising to three for large $k$ has an arithmetic error in it."),
        markscheme_notes=(
            "**(a)** (M1) for computing squared distances rather than "
            "distances; (A1) for the ordered list; (A1) for the three "
            "nearest neighbours with their classes; (A1) for the "
            "classification of $(3, 2)$ as pass. Accept the two equal "
            "squared distances of $13$ in either order.\n\n"
            "**(b)** (A1)(A1) for the misclassification row $2, 0, 0, 0, "
            "3$; (A1)(A1) for the no-majority row $0, 2, 0, 3, 0$; (M1) for "
            "identifying the two boundary machines as the $k = 1$ errors; "
            "(M1) for identifying them as the $k = 2$ ties; (A1) for the "
            "$k = 3$ explanation; (A1) for the $k = 4$ ties; (A1) for the "
            "$k = 5$ errors. A candidate who gives the combined count $2, "
            "2, 0, 3, 3$ with ties counted as errors has answered the part "
            "and should receive full credit for that reading.\n\n"
            "**(c)** (M1) for the five-to-three imbalance; (M1) for the "
            "local cluster argument at $k = 3$; (M1)(A1) for the "
            "neighbourhood outgrowing the cluster at $k = 5$; (A1) for the "
            "constant-classifier limit. Do not award the last mark to a "
            "candidate who says only that larger k is smoother.\n\n"
            "**(d)** (A1)(A1)(A1) for the three rows; (M1) for the majority "
            "row; (M1) for the nearest row; (A1) for the conclusion that "
            "every convention selects $k = 3$; (A1) for the argument that "
            "the tie rule is part of the algorithm.\n\n"
            "Throughout, accept squared distances and accept a candidate "
            "who tabulates the work machine by machine rather than value by "
            "value of k."),
        explanation=(
            "Nearest-neighbour classification is often introduced with the "
            "remark that larger values of $k$ give smoother, more stable "
            "decision boundaries, and the remark is true. What the remark "
            "does not say is that smoothness is bought with bias, and that "
            "the bias is towards the majority class. This item makes the "
            "trade-off visible in eight numbers.\n\n"
            "The geometry of the reference set is a cluster of five pass "
            "machines with a single pass machine pushed out to $(3, 2)$, and "
            "a cluster of three fail machines with one of them, $(4, 3)$, "
            "pulled back to within squared distance $2$ of that outlier. The "
            "pair $(3, 2)$ and $(4, 3)$ is the closest pair in the whole "
            "set and it straddles the class boundary, so every value of $k$ "
            "is decided by what happens around that pair. At $k = 1$ each is "
            "classified by the other and both are wrong. At $k = 2$ each "
            "sees one of each class and neither can be classified. At $k = "
            "3$ the neighbourhood reaches the next machine along, which for "
            "$(3, 2)$ is a pass machine at squared distance $8$ and for "
            "$(4, 3)$ is a fail machine at squared distance $10$, so both "
            "are right. At $k = 4$ both see a balanced two and two. At $k = "
            "5$ the neighbourhood has grown past the fail cluster and the "
            "five-to-three imbalance decides the vote against the minority "
            "class.\n\n"
            "That last step is the general phenomenon. As $k$ grows towards "
            "the size of the reference set, the vote is determined less and "
            "less by where the point is and more and more by how many "
            "machines of each class exist. In the limit the rule becomes the "
            "constant classifier, whose error rate on this reference set is "
            "exactly the minority fraction, three in eight. Any $k$ large "
            "enough to reach that limit will therefore misclassify at least "
            "those three machines, which is why the error curve turns "
            "upwards and stays up.\n\n"
            "The tie question is a separate lesson about evaluation. A tie "
            "is not an error in the geometry; it is a gap in the "
            "specification. Counting it as an error, breaking it towards the "
            "majority class, and breaking it towards the nearest neighbour "
            "are three different classifiers, and they give three different "
            "error counts at $k = 2$ and $k = 4$: two, one and two at $k = "
            "2$, and three, three and one at $k = 4$. The choice of $k$ "
            "survives all three conventions here, but that is a property of "
            "this data set and not a general reassurance. The habit to "
            "acquire is to fix the tie rule, record it, and only then "
            "measure, because a published error count without a stated tie "
            "rule is not reproducible.\n\n"
            "Leave-one-out cross-validation itself deserves a word. With "
            "eight reference machines it uses seven for training and one "
            "for testing, eight times over, which is the most data-efficient "
            "split available and the only one that can be computed by hand "
            "at this size. Its cost is variance: each fold is decided by a "
            "single machine, so one awkward point moves the count by one, "
            "and the difference between an error count of zero and an error "
            "count of one is within that noise. Reporting the count without "
            "the size of the reference set would be reporting a number that "
            "cannot be interpreted."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The reference set is constructed "
            "so that the leave-one-out error is non-monotone in k and so "
            "that every distance is a small integer."),
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": (
                "Assume that a larger k is always at least as safe as a "
                "smaller one, compute the error count for k = 1 and k = 3, "
                "and extrapolate the trend to larger k without computing "
                "the votes, on the grounds that more neighbours means more "
                "evidence."),
            "failure_point": (
                "The reference set holds five pass machines and three fail "
                "machines, so once k reaches five the vote for a minority "
                "machine is carried by the majority class that surrounds "
                "it; the error count rises from zero at k = 3 to three at "
                "k = 5 and stays at three for every larger k, which is the "
                "error rate of the constant majority classifier."),
            "wrong_answer": (
                "A claim that k = 5 is the best choice because it is the "
                "largest value tested, or that the error count decreases "
                "monotonically with k; or a tie convention chosen after the "
                "counts have been computed, which changes the k = 2 and "
                "k = 4 entries and invalidates the comparison."),
        },
        verification={
            "solution_skeleton": [
                "compute the squared distance from the held-out machine to each of the other seven",
                "sort those distances and read off the classes of the k nearest",
                "count the votes for each class and compare with the held-out machine's class",
                "repeat for every machine and tally errors and ties separately",
                "repeat for each value of k and read the minimum of the tally",
                "apply each tie convention and check whether the selected k changes",
            ],
            "method": ("the leave-one-out tallies are computed in the item "
                       "module for every k and every tie convention and "
                       "asserted; the individual vote counts used in the "
                       "answer are asserted as well"),
            "assertions": [
                "5 + 3 == 8",
                "sum([1 for d,c in [(2,1),(5,0),(8,0)] if c==1]) == 1",
                "sum([1 for d,c in [(2,0),(5,1),(10,1)] if c==1]) == 2",
                "sum([1 for d,c in [(5,1),(5,1),(13,0)] if c==1]) == 2",
                "sum([1 for d,c in [(5,1),(10,1),(20,0)] if c==1]) == 2",
                "sum([1 for d,c in [(1,0),(1,0),(2,0)] if c==1]) == 0",
                "sum([1 for d,c in [(2,0),(5,1),(10,1),(13,0),(18,0)] if c==1]) == 2",
                "sum([1 for d,c in [(5,1),(5,1),(13,0),(34,0),(41,0)] if c==1]) == 2",
                "sum([1 for d,c in [(5,1),(10,1),(20,0),(41,0),(50,0)] if c==1]) == 2",
                "sum([1 for d,c in [(2,1),(5,0)] if c==1]) == 1 and sum([1 for d,c in [(2,0),(5,1)] if c==1]) == 1",
                "abs(sqrt(2) - sqrt(1+1)) < 1e-12",
                "sqrt(2) < sqrt(5) and sqrt(5) < sqrt(8)",
                "sum([1 for d,c in [(2,1),(5,0),(8,0),(10,0)] if c==1]) == 1",
                "sum([1 for d,c in [(2,0),(5,1),(10,1),(13,0)] if c==1]) == 2 and sum([1 for d,c in [(5,1),(5,1),(13,0),(34,0)] if c==1]) == 2 and sum([1 for d,c in [(5,1),(10,1),(20,0),(41,0)] if c==1]) == 2",
                "5 > 3",
                "sum([1 for d,c in [(2,1),(5,0),(8,0),(10,0),(13,0)] if c==1]) == 1",
                "sum([1 for d,c in [(2,1),(5,0),(8,0),(10,0),(13,0),(13,1)] if c==1]) == 2",
                "2 + 1 == 3",
            ],
        },
    )


# --------------------------------------------------------------- item 2
def it_abstraction_clearance():
    """B1.1: a two-state abstraction that deletes the clearance interval.
    Lever: implicit_dependence (the cycle length depends on a state the
    abstraction does not contain)."""
    width, speed = 16.0, 1.2
    cross = width / speed
    walk, clearance, green = 20.0, 15.0, 45.0
    cycle = walk + clearance + green
    bad_cycle = walk + green
    lost = cycle - bad_cycle
    pct = lost / bad_cycle
    covered = speed * clearance
    covered_short = speed * 13.0
    min_clear = int(cross) + 1
    assert abs(cross - 13.3333) < 1e-3
    assert speed * 13 < width
    assert speed * 14 > width
    assert abs(covered - 18.0) < 1e-12
    assert abs(covered_short - 15.6) < 1e-12
    assert min_clear == 14
    assert cycle == 80.0
    assert bad_cycle == 65.0
    assert lost == 15.0
    assert abs(pct - 0.230769) < 1e-5
    assert abs(15.0 / 80.0 - 0.1875) < 1e-12
    assert bad_cycle < cycle
    assert walk + clearance == 35.0
    assert green + walk + clearance == 80.0
    assert covered - width == 2.0

    W, H = 470, 250
    svg = [L.svg_open(W, H,
                      "Two state diagrams side by side. The left one, "
                      "labelled the controller, has three states: vehicles "
                      "go, walk, and clearance, arranged in a cycle with "
                      "arrows between them. The right one, labelled the "
                      "student's model, has two states: vehicles go and "
                      "walk, arranged in a cycle. An arrow from the walk "
                      "state of the left diagram points directly to the "
                      "vehicles go state, and a label notes that the "
                      "clearance state has been deleted."),
           L.SVG_FONT]
    svg.append(L.text(120, 30, "the controller", size=11.5, colour="#1e3a8a"))
    svg.append(L.text(350, 30, "the student's model", size=11.5,
                      colour="#7f1d1d"))
    # correct three-state cycle
    svg.append(L.rect(60, 70, 110, 40, fill="#dcfce7", stroke="#16a34a"))
    svg.append(L.text(115, 87, "vehicles go", size=10.5, colour="#166534"))
    svg.append(L.text(115, 103, "45 s", size=9.5, colour="#166534"))
    svg.append(L.rect(60, 150, 110, 40, fill="#dbeafe", stroke="#2563eb"))
    svg.append(L.text(115, 167, "walk", size=10.5, colour="#1e40af"))
    svg.append(L.text(115, 183, "20 s", size=9.5, colour="#1e40af"))
    svg.append(L.rect(185, 110, 110, 40, fill="#fef3c7", stroke="#ca8a04"))
    svg.append(L.text(240, 127, "clearance", size=10.5, colour="#854d0e"))
    svg.append(L.text(240, 143, "15 s", size=9.5, colour="#854d0e"))
    svg.append(L.line(170, 90, 185, 120, colour="#334155", w=1.3))
    svg.append(L.line(240, 150, 170, 190, colour="#334155", w=1.3))
    svg.append(L.line(115, 190, 115, 112, colour="#334155", w=1.3))
    svg.append('<polygon points="110,114 120,114 115,106" fill="#334155"/>')
    svg.append(L.text(196, 96, "cycle 80 s", size=10.5, colour="#0f172a"))
    # student's two-state cycle
    svg.append(L.rect(300, 90, 100, 40, fill="#dcfce7", stroke="#16a34a"))
    svg.append(L.text(350, 107, "vehicles go", size=10.5, colour="#166534"))
    svg.append(L.text(350, 123, "45 s", size=9.5, colour="#166534"))
    svg.append(L.rect(300, 160, 100, 40, fill="#dbeafe", stroke="#2563eb"))
    svg.append(L.text(350, 177, "walk", size=10.5, colour="#1e40af"))
    svg.append(L.text(350, 193, "20 s", size=9.5, colour="#1e40af"))
    svg.append(L.line(400, 110, 400, 160, colour="#334155", w=1.3))
    svg.append(L.line(300, 160, 300, 110, colour="#334155", w=1.3))
    svg.append('<polygon points="295,114 305,114 300,106" fill="#334155"/>')
    svg.append(L.text(430, 135, "cycle 65 s", size=10.5, colour="#7f1d1d",
                      anchor="end"))
    svg.append(L.text(235, 232,
                      "the deleted state is the one that keeps pedestrians "
                      "off the road", size=10.5, colour="#475569"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The controller as three states and as the student's two "
                  "states. Deleting the clearance state does not delete the "
                  "time a pedestrian needs to finish crossing; it only "
                  "deletes the model's knowledge of it, and the cycle comes "
                  "out fifteen seconds short.")

    return build(
        id="CS-B1.1-902",
        subject="Computer Science HL",
        paper="P2",
        technology="not allowed",
        question_type="extended_response",
        syllabus_ref="B1.1 Approaches to computational thinking",
        topic=L.CS_TOPIC["B"],
        subtopic=("B1.1 An abstraction of a pedestrian-crossing controller "
                  "that deletes the clearance state, where the omitted "
                  "state carries a timing constraint the model cannot "
                  "express and the resulting cycle is fifteen seconds "
                  "short"),
        marks=16,
        difficulty=4,
        command_terms=["Calculate", "Determine", "Construct", "Explain"],
        tags=["abstraction", "state machine", "decomposition",
              "timing constraint", "modelling", "specification"],
        figure=fig,
        challenge_mechanism=(
            "The specification reads as an alternation between two states, "
            "vehicles go and people walk, and a two-state model of it "
            "reproduces every number the specification quotes. The state it "
            "deletes is the clearance interval, and the timing constraint "
            "that interval carries is the one number the specification does "
            "not quote: a pedestrian needs 13.3 s to cross, so the "
            "clearance interval must be at least 14 s, and a model without "
            "the state cannot express that requirement at all. The "
            "consequence is a cycle that is fifteen seconds short and a "
            "traffic phase that begins while a pedestrian is still on the "
            "road, which is a defect no test of the two surviving states "
            "can reveal."),
        question=(
            "A pedestrian crossing controls a single carriageway. The road "
            "is $16\\ \\mathrm{m}$ wide and pedestrians walk at "
            "$1.2\\ \\mathrm{m\\,s^{-1}}$. The controller is specified as a "
            "cycle of three intervals: the vehicle phase lasts $45\\ "
            "\\mathrm{s}$, the walk signal is shown for $20\\ \\mathrm{s}$, "
            "and a clearance interval follows the walk signal before the "
            "vehicle phase begins again.\n\n"
            "A student models the controller with two states, "
            "$\\mathit{vehicles\\ go}$ and $\\mathit{walk}$, alternating "
            "indefinitely, and states that the model is a correct "
            "abstraction because it reproduces the two intervals the "
            "specification quotes."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the time a pedestrian needs to cross the "
                      "road, and hence the smallest whole number of seconds "
                      "the clearance interval can be. State whether a "
                      "clearance interval of $13\\ \\mathrm{s}$ is "
                      "sufficient.")},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": ("Determine the state the student's model omits, state "
                      "the constraint that state carries which the two "
                      "remaining states cannot express, and describe the "
                      "failure the omission causes in operation.")},
            {"label": "c", "marks": 4, "command_term": "Construct",
             "text": ("Repair the abstraction by adding the missing state, "
                      "calculate the length of the resulting cycle, and "
                      "quantify the error in the student's cycle length as "
                      "an absolute and a relative amount.")},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": ("A second student models the push button as an input "
                      "that changes the state to walk whenever it is "
                      "pressed. Explain what this abstraction hides, and "
                      "state the longest additional wait a pedestrian can "
                      "suffer as a result.")},
            {"label": "e", "marks": 2, "command_term": "Explain",
             "text": ("Explain the difference between an abstraction that "
                      "hides a detail of the implementation and an "
                      "abstraction that hides a constraint of the "
                      "specification.")},
        ],
        answer=(
            "**Part (a).** The crossing time is\n\n"
            "$$t = \\frac{16}{1.2} = 13.33\\ \\mathrm{s} "
            "\\quad\\text{(M1)(A1)}.$$\n\n"
            "A clearance interval of $13\\ \\mathrm{s}$ covers "
            "$1.2 \\times 13 = 15.6\\ \\mathrm{m}$, which is less than the "
            "$16\\ \\mathrm{m}$ width, so it is not sufficient **(A1)**. The "
            "smallest whole number of seconds that is sufficient is $14$, "
            "which covers $1.2 \\times 14 = 16.8\\ \\mathrm{m}$ **(A1)**.\n\n"
            "**Part (b).** The omitted state is the clearance interval, the "
            "interval between the end of the walk signal and the start of "
            "the vehicle phase **(A1)**. The constraint it carries is that "
            "the interval must be at least as long as the crossing time, "
            "because a pedestrian who stepped off the kerb at the end of the "
            "walk signal is still on the carriageway **(A1)**. Neither of "
            "the two surviving states can express it: the walk state "
            "describes what the signal shows, not where the pedestrians "
            "are, and the vehicle state describes what the traffic does, "
            "not what must be true before it does it **(M1)**.\n\n"
            "In operation the failure is that the vehicle phase begins "
            "immediately after the walk signal ends, so a pedestrian who "
            "started crossing at the last moment is still on the road for "
            "up to $13.3\\ \\mathrm{s}$ while traffic is moving **(A1)**. "
            "The model is not merely inaccurate about the timing: it has no "
            "state in which the requirement could be checked, so no test of "
            "the two surviving states can detect the defect.\n\n"
            "**Part (c).** The repaired model has three states, with the "
            "clearance state inserted between walk and vehicles go:\n\n"
            "$$\\mathit{vehicles\\ go} \\to \\mathit{walk} \\to "
            "\\mathit{clearance} \\to \\mathit{vehicles\\ go} "
            "\\quad\\text{(M1)}.$$\n\n"
            "The cycle is\n\n"
            "$$45 + 20 + 15 = 80\\ \\mathrm{s} \\quad\\text{(A1)},$$\n\n"
            "against the student's\n\n"
            "$$45 + 20 = 65\\ \\mathrm{s} \\quad\\text{(A1)}.$$\n\n"
            "The error is therefore $15\\ \\mathrm{s}$ in absolute terms "
            "**(A1)** and\n\n"
            "$$\\frac{15}{65} \\times 100 = 23.1\\% \\quad\\text{(A1)}$$\n\n"
            "of the student's cycle. The clearance interval is $18.75\\%$ of "
            "the true cycle, so the model omits almost a quarter of the "
            "behaviour it claims to reproduce.\n\n"
            "**Part (d).** The abstraction hides the fact that a request "
            "must be remembered. A pedestrian who presses the button during "
            "the walk interval or the clearance interval, that is during "
            "$35\\ \\mathrm{s}$ of every $80\\ \\mathrm{s}$ cycle, produces "
            "a request that the model discards, because the model only acts "
            "on a press that arrives while the vehicle phase is running "
            "**(M1)**. The consequence is that such a pedestrian is not "
            "served in the current cycle and must wait for the whole of the "
            "following vehicle phase to end **(A1)**: an additional wait of "
            "$45\\ \\mathrm{s}$, taking the total wait from the press to the "
            "walk signal to between $45\\ \\mathrm{s}$ and $80\\ "
            "\\mathrm{s}$ depending on when in the cycle the press arrived "
            "**(A1)**.\n\n"
            "**Part (e).** Hiding a detail of the implementation removes "
            "information the user of the abstraction does not need: whether "
            "the controller is a counter, a timer or a loop over a schedule "
            "is invisible from outside and changes nothing observable "
            "**(A1)**. Hiding a constraint of the specification removes "
            "information the abstraction needs in order to be correct, "
            "because the constraint relates states that the abstraction has "
            "deleted **(A1)**. The first kind of hiding is what abstraction "
            "is for; the second kind produces a model that agrees with every "
            "number it was given and is still wrong.\n\n"
            "A check on the whole item is that the repaired cycle must be "
            "longer than the student's by exactly the clearance interval, "
            "and that the clearance interval must exceed the crossing time "
            "computed in (a); $15\\ \\mathrm{s}$ against $13.33\\ "
            "\\mathrm{s}$ satisfies both, and the $2\\ \\mathrm{m}$ by which "
            "the covered distance exceeds the road width is the margin that "
            "absorbs a slow pedestrian."),
        markscheme_notes=(
            "**(a)** (M1)(A1) for $13.33$ s; (A1) for the conclusion that "
            "$13$ s is insufficient, with the distance comparison; (A1) for "
            "$14$ s. Accept $13.3$ s.\n\n"
            "**(b)** (A1) for naming the clearance state; (A1) for the "
            "constraint that it must cover the crossing time; (M1) for the "
            "argument that neither surviving state can express it; (A1) for "
            "the operational failure, with the $13.3$ s figure.\n\n"
            "**(c)** (M1) for the three-state cycle; (A1) for $80$ s; (A1) "
            "for $65$ s; (A1) for the $15$ s error; (A1) for $23.1$ per "
            "cent. Accept $23$ per cent.\n\n"
            "**(d)** (M1) for the request being discarded; (A1) for the "
            "additional $45$ s; (A1) for the range $45$ s to $80$ s. Accept "
            "an answer that gives only the maximum additional wait. The "
            "discard is not a fault of the controller: it is what a "
            "finite-state machine does with a request it cannot honour "
            "inside the current cycle, and the item is asking whether the "
            "candidate can say so without calling it a bug.\n\n"
            "**(e)** (A1) for the implementation detail, (A1) for the "
            "specification constraint. Do not award the second mark to a "
            "candidate who says only that one abstraction is better than "
            "the other.\n\n"
            "Throughout, accept three significant figures and award "
            "follow-through marks for later parts computed from a "
            "candidate's own crossing time. Part (b) is the discriminating "
            "part of the item: a candidate who names the missing state but "
            "does not connect it to the crossing time has described a "
            "refactoring rather than identified a defect, and earns the "
            "first two marks only."),
        explanation=(
            "Abstraction is usually taught as the art of leaving things "
            "out, and the examples chosen to illustrate it are usually "
            "safe: the colour of a car is left out of a traffic model, the "
            "brand of a processor is left out of a cost model. This item is "
            "about the other kind, where the thing left out is a constraint "
            "that relates two states the abstraction keeps.\n\n"
            "The pedestrian-crossing controller looks like a two-state "
            "alternation because the specification names two intervals and "
            "two signals. What it also contains, implicitly, is a "
            "requirement about the physical world: nobody is still on the "
            "carriageway when the vehicles start. That requirement has to "
            "live somewhere, and the only place it can live is a state "
            "between the end of the walk signal and the start of the vehicle "
            "phase. Delete that state and the requirement has no home: the "
            "model has nothing to check it against, so it is not that the "
            "model gets the timing wrong, it is that the model cannot "
            "represent the timing at all.\n\n"
            "The arithmetic makes the omission measurable. A pedestrian "
            "needs $13.33$ s to cross a $16$ m road at $1.2$ metres per "
            "second, so the clearance interval must be at least $14$ s in "
            "whole seconds; the specified $15$ s covers $18$ m and leaves a "
            "two-metre margin. The student's cycle of $65$ s is $15$ s "
            "short, which is $23.1$ per cent of the model's own cycle, and "
            "the missing interval is exactly the interval whose length is "
            "set by the constraint the model deleted. A model that is wrong "
            "by a quarter is not a rounding error; it is a different "
            "system.\n\n"
            "The second student's button model makes the same mistake in a "
            "different place. Treating a press as an event that changes the "
            "state hides the requirement that a request persists until it is "
            "served. A press during the walk or clearance interval, $35$ s "
            "out of every $80$ s, is discarded, and the pedestrian waits an "
            "extra $45$ s for the next vehicle phase to end. The model is "
            "again consistent with everything it was told and wrong about "
            "something it was not told.\n\n"
            "The transferable test is to ask of any abstraction what would "
            "have to be true for it to be wrong. If the answer names only "
            "implementation choices, the abstraction is safe. If the answer "
            "names a relationship between quantities the abstraction has "
            "kept, the abstraction is unsafe, and the relationship is a "
            "state that has been deleted rather than a detail that has been "
            "hidden."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The crossing geometry and the "
            "cycle arithmetic are standard; the item is built around the "
            "deleted clearance state."),
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": (
                "Read the specification as an alternation between two "
                "signals, model it as two states with the two quoted "
                "intervals, and check the model by confirming that it "
                "reproduces both quoted numbers, which it does."),
            "failure_point": (
                "The clearance interval is the only state that can carry "
                "the requirement that no pedestrian remains on the road "
                "when traffic restarts, so deleting it deletes the "
                "constraint; the cycle comes out at 65 s instead of 80 s, "
                "an error of 23.1 per cent, and the traffic phase starts up "
                "to 13.3 s before the last pedestrian has finished "
                "crossing."),
            "wrong_answer": (
                "A two-state model reported as a correct abstraction "
                "because it reproduces both quoted intervals, or a repaired "
                "model whose clearance interval is set equal to the walk "
                "interval rather than to the crossing time, which still "
                "leaves the last pedestrian on the road."),
        },
        verification={
            "solution_skeleton": [
                "divide the road width by the walking speed to obtain the crossing time",
                "compare the distance covered in the candidate clearance interval with the road width",
                "name the state that carries the crossing constraint and argue that the surviving states cannot",
                "insert the missing state and add its interval to the cycle",
                "express the shortfall as an absolute and a relative amount",
                "trace a request that arrives outside the vehicle phase and quantify the extra wait",
            ],
            "method": ("crossing time, covered distances, both cycle "
                       "lengths and the percentage shortfall computed from "
                       "the stated geometry and asserted"),
            "assertions": [
                "approx(16/1.2, 13.333, 1e-3)",
                "1.2*13 < 16",
                "1.2*14 > 16",
                "approx(1.2*15, 18, 1e-12)",
                "approx(1.2*13, 15.6, 1e-12)",
                "int(16/1.2) + 1 == 14",
                "20 + 15 + 45 == 80",
                "20 + 45 == 65",
                "80 - 65 == 15",
                "approx(15/65, 0.2308, 1e-3)",
                "approx(15/80, 0.1875, 1e-6)",
                "65 < 80",
                "20 + 15 == 35",
                "45 + 35 == 80",
                "18 - 16 == 2",
                "approx(65/80, 0.8125, 1e-12)",
            ],
        },
    )


# --------------------------------------------------------------- item 3
def it_stop_and_wait():
    """A2.3: stop-and-wait throughput when propagation dominates.  Lever:
    non_governing_variable (the transmission time is not the governing
    quantity once the propagation delay is larger than the frame)."""
    L_bits, R = 1000.0, 1.00e6
    ack, tp = 100.0, 0.020
    t_frame = L_bits / R
    t_ack = ack / R
    cycle = t_frame + tp + t_ack + tp
    eff = t_frame / cycle
    goodput = R * eff
    naive_cycle = t_frame + t_ack
    naive_eff = t_frame / naive_cycle
    naive_goodput = R * naive_eff
    factor = naive_goodput / goodput
    wmin = (t_frame + 2 * tp + t_ack) / t_frame
    w = int(wmin) + 1
    w_goodput = w * L_bits / cycle
    w25 = 25 * L_bits / cycle
    perr = 0.01
    expected = 1.0 / (1.0 - perr)
    assert t_frame == 0.001
    assert t_ack == 0.0001
    assert abs(cycle - 0.0411) < 1e-12
    assert abs(eff - 0.0243309) < 1e-6
    assert abs(goodput - 24331.0) < 1.0
    assert abs(naive_eff - 0.9090909) < 1e-6
    assert abs(naive_goodput - 909091.0) < 1.0
    assert abs(factor - 37.36) < 0.01
    assert abs(wmin - 41.1) < 1e-9
    assert w == 42
    assert w_goodput > R
    assert abs(w25 - 608272.5) < 1.0
    assert abs(expected - 1.010101) < 1e-5
    assert abs(goodput * (1 - perr) - 24088.0) < 1.0
    assert cycle > naive_cycle

    W, H = 470, 250
    svg = [L.svg_open(W, H,
                      "A stop-and-wait timing diagram. A sender is drawn at "
                      "the left and a receiver at the right, with time "
                      "running to the right. A frame leaves the sender, "
                      "travels for twenty milliseconds, arrives at the "
                      "receiver, and an acknowledgement travels back for "
                      "another twenty milliseconds. The frame occupies only "
                      "one millisecond of the link, so the sender is idle "
                      "for the remaining forty milliseconds of the "
                      "cycle."),
           L.SVG_FONT]
    svg.append(L.text(60, 34, "sender", size=11, colour="#1e3a8a"))
    svg.append(L.text(410, 34, "receiver", size=11, colour="#7f1d1d",
                      anchor="end"))
    svg.append(L.line(60, 60, 60, 200, colour="#334155", w=1.4))
    svg.append(L.line(410, 60, 410, 200, colour="#334155", w=1.4))
    # frame: sender -> receiver, 1 ms of transmission drawn as 9 px
    svg.append(L.rect(60, 80, 9, 16, fill="#2563eb", stroke="#1d4ed8"))
    svg.append(L.text(64, 74, "frame 1000 bits", size=9.5, colour="#1d4ed8",
                      anchor="start"))
    svg.append(L.line(69, 88, 410, 130, colour="#2563eb", w=1.4))
    svg.append('<polygon points="402,124 410,131 400,136" fill="#2563eb"/>')
    svg.append(L.text(240, 104, "propagation 20 ms", size=10, colour="#2563eb"))
    # ack: receiver -> sender
    svg.append(L.rect(401, 150, 9, 12, fill="#dc2626", stroke="#b91c1c"))
    svg.append(L.line(401, 156, 69, 156, colour="#dc2626", w=1.4))
    svg.append('<polygon points="77,150 69,156 77,162" fill="#dc2626"/>')
    svg.append(L.text(240, 178, "acknowledgement, propagation 20 ms", size=10,
                      colour="#b91c1c"))
    # idle marker
    svg.append(L.rect(69, 196, 332, 14, fill="#f1f5f9", stroke="#cbd5e1",
                      sw=0.9))
    svg.append(L.text(235, 207, "sender idle: 40 ms of the 41.1 ms cycle",
                      size=10, colour="#475569"))
    svg.append(L.text(60, 232, "cycle = 1.0 + 20 + 0.1 + 20 = 41.1 ms",
                      size=10.5, colour="#0f172a"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "One stop-and-wait cycle. The frame occupies the link for "
                  "one millisecond out of a cycle of forty-one point one "
                  "milliseconds, so the efficiency of the protocol is the "
                  "ratio of those two numbers and not the transmission rate "
                  "of the link.")

    return build(
        id="CS-A2.3-901",
        subject="Computer Science HL",
        paper="P1",
        section="A",
        technology="not allowed",
        question_type="structured",
        syllabus_ref="A2.3 Data transmissions",
        topic=L.CS_TOPIC["A"],
        subtopic=("A2.3 Stop-and-wait throughput on a link whose "
                  "propagation delay dominates the frame transmission time, "
                  "and the minimum window size a sliding-window protocol "
                  "needs to keep such a link fully utilised"),
        marks=16,
        difficulty=4,
        command_terms=["Calculate", "Determine", "Explain", "Show that"],
        tags=["stop and wait", "propagation delay", "throughput",
              "efficiency", "sliding window", "acknowledgement",
              "bandwidth delay product"],
        figure=fig,
        challenge_mechanism=(
            "The link runs at one megabit per second and the frame is one "
            "thousand bits, so the transmission time is one millisecond "
            "against a forty millisecond round trip. Every number a "
            "candidate can compute from the transmission rate alone is "
            "wrong by a factor of about forty-one, and the item is built so "
            "that the wrong answer is not obviously wrong: one megabit per "
            "second is the number on the contract. The window part then "
            "asks for the number of frames that must be in flight before "
            "the link is saturated, which is the round trip divided by the "
            "frame time, and the same domination decides it."),
        question=(
            "A data link transmits frames of $1000$ bits at a rate of "
            "$R = 1.00 \\times 10^{6}$ bits per second. The one-way "
            "propagation delay is $20\\ \\mathrm{ms}$. Acknowledgements are "
            "$100$ bits long and are transmitted at the same rate, and the "
            "receiver sends an acknowledgement as soon as a frame arrives "
            "intact. The sender uses stop-and-wait: it sends one frame and "
            "sends nothing further until that frame is acknowledged."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the transmission time of a frame, the "
                      "transmission time of an acknowledgement, and the "
                      "total time for one successful stop-and-wait "
                      "cycle.")},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": ("Determine the efficiency of the protocol and the "
                      "throughput actually achieved, and state the "
                      "throughput as a percentage of the transmission "
                      "rate.")},
            {"label": "c", "marks": 4, "command_term": "Explain",
             "text": ("A student calculates the throughput as the frame "
                      "length divided by the sum of the frame and "
                      "acknowledgement transmission times, obtaining "
                      "$9.09 \\times 10^{5}$ bits per second. Explain the "
                      "error, and quantify the overestimate as a "
                      "factor.")},
            {"label": "d", "marks": 3, "command_term": "Determine",
             "text": ("Determine the smallest window size, in frames, for "
                      "which a sliding-window protocol would keep the link "
                      "fully utilised, and calculate the throughput "
                      "obtained with a window of $25$ frames.")},
            {"label": "e", "marks": 2, "command_term": "Calculate",
             "text": ("Frames are corrupted with probability $0.01$, and a "
                      "corrupted frame is retransmitted. Calculate the "
                      "expected number of transmissions per frame and the "
                      "resulting throughput.")},
        ],
        answer=(
            "**Part (a).**\n\n"
            "$$t_{\\mathrm{frame}} = \\frac{1000}{1.00 \\times 10^{6}} = "
            "1.0\\ \\mathrm{ms} \\quad\\text{(M1)(A1)}$$\n\n"
            "$$t_{\\mathrm{ack}} = \\frac{100}{1.00 \\times 10^{6}} = "
            "0.1\\ \\mathrm{ms} \\quad\\text{(A1)}.$$\n\n"
            "One successful cycle is: transmit the frame, wait for the "
            "propagation delay, receive the acknowledgement after its own "
            "transmission time and the return propagation delay, that is\n\n"
            "$$t_{\\mathrm{cycle}} = 1.0 + 20 + 0.1 + 20 = 41.1\\ "
            "\\mathrm{ms} \\quad\\text{(M1)(A1)}.$$\n\n"
            "**Part (b).** The efficiency is the fraction of the cycle "
            "during which the link carries useful data:\n\n"
            "$$\\eta = \\frac{t_{\\mathrm{frame}}}{t_{\\mathrm{cycle}}} = "
            "\\frac{1.0}{41.1} = 0.0243 \\quad\\text{(M1)(A1)},$$\n\n"
            "so the throughput is\n\n"
            "$$\\eta R = 0.0243 \\times 1.00 \\times 10^{6} = 2.43 \\times "
            "10^{4}\\ \\mathrm{bits\\,s^{-1}} \\quad\\text{(A1)},$$\n\n"
            "which is $2.43$ per cent of the transmission rate **(A1)**.\n\n"
            "**Part (c).** The student's denominator is "
            "$1.0 + 0.1 = 1.1\\ \\mathrm{ms}$, which contains both "
            "transmission times and neither propagation delay **(M1)**. "
            "The error is the assumption that the cycle is bounded by how "
            "long the link is busy, when on this link it is bounded by how "
            "long the signal takes to arrive: the propagation delay is "
            "twenty times the frame transmission time **(A1)**. The "
            "student's throughput is\n\n"
            "$$\\frac{1000}{0.0011} = 9.09 \\times 10^{5}\\ "
            "\\mathrm{bits\\,s^{-1}} \\quad\\text{(A1)},$$\n\n"
            "and the overestimate is\n\n"
            "$$\\frac{9.09 \\times 10^{5}}{2.43 \\times 10^{4}} = 37.4 "
            "\\quad\\text{(A1)}.$$\n\n"
            "The link rate is the ceiling on the throughput and, on this "
            "link, it is not close to being the limit: the protocol is.\n\n"
            "**Part (d).** A sliding window keeps the link busy provided "
            "the window holds at least as many frames as the round trip "
            "can carry, that is\n\n"
            "$$W \\geq \\frac{t_{\\mathrm{frame}} + 2t_{\\mathrm{p}} + "
            "t_{\\mathrm{ack}}}{t_{\\mathrm{frame}}} = \\frac{41.1}{1.0} = "
            "41.1 \\quad\\text{(M1)},$$\n\n"
            "so the smallest whole number of frames is $42$ **(A1)**. With "
            "a window of $25$ frames the throughput is limited by the "
            "window rather than by the round trip:\n\n"
            "$$\\frac{25 \\times 1000}{0.0411} = 6.08 \\times 10^{5}\\ "
            "\\mathrm{bits\\,s^{-1}} \\quad\\text{(M1)(A1)},$$\n\n"
            "which is $60.8$ per cent of the transmission rate. With $42$ "
            "frames the figure would be $1.02 \\times 10^{6}$ bits per "
            "second, which the link cannot exceed, so the link is "
            "saturated.\n\n"
            "**Part (e).** The expected number of transmissions per frame "
            "is\n\n"
            "$$\\frac{1}{1 - 0.01} = 1.0101 \\quad\\text{(M1)(A1)},$$\n\n"
            "so the throughput falls by the same factor:\n\n"
            "$$2.43 \\times 10^{4} \\times (1 - 0.01) = 2.41 \\times "
            "10^{4}\\ \\mathrm{bits\\,s^{-1}} \\quad\\text{(A1)}.$$\n\n"
            "The factor $1/(1-p)$ is the mean of a geometric distribution: "
            "each transmission succeeds with probability $0.99$ independently "
            "of the others, so the expected number of attempts is the sum of "
            "the series $1 + p + p^2 + \\dots$. It is worth stating the "
            "independence assumption, because it is what makes the closed "
            "form available; a channel whose errors are bursty rather than "
            "independent has no such simple answer, and the honest response "
            "to it is to measure rather than to compute.\n\n"
            "A check on the whole item is that the three throughputs "
            "computed, $2.43 \\times 10^{4}$, $9.09 \\times 10^{5}$ and "
            "$6.08 \\times 10^{5}$, must stand in the order implied by the "
            "cycle times $41.1\\ \\mathrm{ms}$, $1.1\\ \\mathrm{ms}$ and "
            "$25/41.1$ of a cycle per frame respectively; any answer in "
            "which the stop-and-wait figure exceeds the sliding-window "
            "figure has inverted a ratio somewhere."),
        markscheme_notes=(
            "**(a)** (M1)(A1) for $1.0$ ms; (A1) for $0.1$ ms; (M1)(A1) for "
            "$41.1$ ms. Accept $41$ ms if the acknowledgement transmission "
            "time is omitted, with the method mark only.\n\n"
            "**(b)** (M1)(A1) for $0.0243$; (A1) for $2.43 \\times 10^{4}$ "
            "bits per second; (A1) for $2.43$ per cent. Accept $24.3$ "
            "kilobits per second.\n\n"
            "**(c)** (M1) for identifying the omitted propagation delays; "
            "(A1) for the statement that the propagation delay dominates "
            "the transmission time; (A1) for $9.09 \\times 10^{5}$; (A1) "
            "for the factor $37.4$. Accept $37$ or $41$. The discriminating "
            "answer says that the student has confused the time the link is "
            "busy with the time the protocol takes; a candidate who says "
            "only that the student forgot the propagation delay has named "
            "the omission without explaining why it dominates.\n\n"
            "**(d)** (M1) for the window condition; (A1) for $42$; "
            "(M1)(A1) for $6.08 \\times 10^{5}$ bits per second. Accept a "
            "candidate who writes $41$ frames as the threshold and $42$ as "
            "the smallest sufficient window, and award the last two marks "
            "for any figure consistent with the candidate's own window "
            "size and cycle time.\n\n"
            "**(e)** (M1)(A1) for $1.0101$; (A1) for $2.41 \\times 10^{4}$ "
            "bits per second. Accept $24.1$ kilobits per second. Do not "
            "require the geometric-series derivation; the closed form is "
            "enough, and a candidate who multiplies by $0.99$ rather than "
            "by $1/1.01$ has the right idea and earns the method mark.\n\n"
            "Throughout, accept three significant figures and award "
            "follow-through marks in later parts for arithmetic consistent "
            "with a candidate's own cycle time. The item is deliberately "
            "built so that the largest numbers a candidate can compute "
            "from the transmission rate alone are the wrong ones, so an "
            "answer that never mentions the propagation delay has not "
            "engaged with the question however correct its arithmetic is."),
        explanation=(
            "Three timescales govern a data link: the time to put a frame "
            "on the wire, the time for a bit to reach the other end, and "
            "the time to hear back. On a fast link over a long path the "
            "first is negligible and the second two dominate, and every "
            "protocol whose sender waits for an acknowledgement before "
            "sending again is then bounded by the path rather than by the "
            "link. This item puts all three numbers in front of the "
            "candidate: one millisecond to transmit, twenty milliseconds "
            "each way, and a tenth of a millisecond for the "
            "acknowledgement.\n\n"
            "The stop-and-wait cycle is $41.1$ milliseconds, of which the "
            "link carries useful data for one. The efficiency is therefore "
            "$1/41.1$, about $2.4$ per cent, and a one megabit per second "
            "link delivers twenty-four kilobits per second. The counter "
            "intuitive part is not the arithmetic but the interpretation: "
            "the transmission rate is a ceiling, not a target, and on this "
            "link it is nowhere near binding. Buying a faster link would "
            "not help, because the frame would simply be transmitted in an "
            "even smaller fraction of an unchanged cycle.\n\n"
            "The error the item is built around is the natural one of "
            "dividing the frame length by the time the link is busy. That "
            "gives $1/(1.0 + 0.1)$ and a throughput of $909$ kilobits per "
            "second, an overestimate by a factor of $37$. The error is "
            "invisible in the student's own working, because nothing in the "
            "calculation looks wrong; it becomes visible only when the "
            "cycle is drawn, where forty of the forty-one milliseconds are "
            "empty wire.\n\n"
            "The sliding-window part turns the same arithmetic around. To "
            "keep the link busy the sender must have enough frames in "
            "flight to cover the round trip, which means a window of at "
            "least $41.1$ frames, so $42$ in whole frames. A window of $25$ "
            "gives $60.8$ per cent of the link rate, and the threshold "
            "window is the point at which the protocol stops being the "
            "limit. The quantity $R$ times the round trip, forty-one "
            "thousand bits or forty-one frames, is the amount of data the "
            "path can hold, and it is the reason a window smaller than "
            "that cannot saturate a link however fast the link is.\n\n"
            "The final part adds the retransmission cost, which is small "
            "here: a one per cent frame error rate multiplies the expected "
            "transmissions by $1.0101$ and costs one per cent of the "
            "throughput. That is worth computing precisely because it shows "
            "that on a path-dominated link the error rate is almost "
            "irrelevant compared with the path itself, which is the "
            "opposite of the intuition that reliability is the main cost on "
            "a slow link."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The stop-and-wait cycle, the "
            "efficiency and the window threshold are standard; the item is "
            "built around the propagation-free throughput in part (c)."),
        difficulty_evidence={
            "lever_type": "non_governing_variable",
            "naive_path": (
                "Compute the frame and acknowledgement transmission times "
                "from the stated rate, divide the frame length by their "
                "sum, and report the result as the throughput, on the "
                "grounds that throughput is payload over the time the "
                "sender spends transmitting."),
            "failure_point": (
                "The cycle is bounded by the forty millisecond round trip "
                "rather than by the one point one milliseconds of "
                "transmission, so the correct throughput is 2.43 times ten "
                "to the fourth bits per second and the propagation-free "
                "calculation overestimates it by a factor of 37.4."),
            "wrong_answer": (
                "A throughput of 9.09 times ten to the fifth bits per "
                "second reported as the achieved rate, or a window "
                "threshold of 41 frames stated as sufficient when the "
                "round trip divided by the frame time is 41.1 and the "
                "smallest whole number of frames that covers it is 42."),
        },
        verification={
            "solution_skeleton": [
                "divide the frame and acknowledgement lengths by the transmission rate",
                "add the two transmission times to the two propagation delays to obtain the cycle",
                "form the efficiency as the frame time over the cycle and multiply by the rate",
                "rebuild the cycle without the propagation delays to expose the size of the error",
                "divide the round trip by the frame time to obtain the window threshold",
                "scale the throughput by the expected number of transmissions per frame",
            ],
            "method": ("all six timescales computed from the stated frame "
                       "length, rate, acknowledgement length and "
                       "propagation delay and asserted; the two "
                       "throughputs and their ratio are asserted as well"),
            "assertions": [
                "1000/1.00e6 == 0.001",
                "100/1.00e6 == 0.0001",
                "0.001 + 0.020 + 0.0001 + 0.020 == 0.0411",
                "approx(0.001/0.0411, 0.02433, 1e-4)",
                "approx(1000/0.0411, 24331, 1e-3)",
                "1.00e6/24331 > 41 and 1.00e6/24331 < 42",
                "approx(0.001/(0.001 + 0.0001), 0.9091, 1e-3)",
                "approx(1.00e6*0.001/(0.001 + 0.0001), 909091, 1e-3)",
                "approx(909091/24331, 37.36, 1e-2)",
                "approx((0.001 + 0.020 + 0.0001 + 0.020)/0.001, 41.1, 1e-9)",
                "int(41.1) + 1 == 42",
                "approx(42*1000/0.0411, 1021902, 1e-3)",
                "1021902 > 1.00e6",
                "approx(25*1000/0.0411, 608029, 1e-3)",
                "approx(1/(1-0.01), 1.0101, 1e-3)",
                "approx(24331*(1-0.01), 24088, 1e-3)",
                "0.0411 > 0.041",
            ],
        },
    )
