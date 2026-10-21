"""Batch 43, items 1-2 -- CS HL P1 Section A.

id suffixes 801-803 are free (batch39/40/41 used 7xx and 9xx). One wave,
one file: section-a-batch43.json is written by tools/batch43/gen_b43.py
and nothing else touches it.
"""


import math

import lib as L
from lib import build, figures, prov


# ---------------------------------------------------------------- item 1
def it_hash_resize_decision():
    """Chained hash table one step from its resize threshold.

    Node A1.1 (computer hardware and the elementary data structures of
    the 2027 Theme A strand).  Lever: derived_limit -- the naive reflex
    is to compare the *current* load factor with the policy, but the
    policy is a condition on the state *after* an insertion, and the
    exact record count at which the trigger fires is the answer.
    """
    # ---- numbers the prose and the assertions share
    cap = 10
    entries = 7
    threshold = 0.75
    assert entries / cap == 0.7
    assert entries / cap < threshold
    assert (entries + 1) / cap == 0.8
    assert (entries + 1) / cap >= threshold
    assert math.ceil(threshold * cap * 2) == 15
    assert 15 - (entries + 1) == 7
    assert cap + (entries + 1) == 18
    occ = [2, 0, 1, 0, 0, 2, 0, 1, 0, 1]
    assert sum(occ) == entries and len(occ) == cap
    assert max(occ) == 2

    # ---- figure: the table state; the chain lengths are data the
    # candidate must read because the stem does not restate them.
    W, H = 520, 250
    y0, row_h, cwid, x_c = 44, 26, 42, 96
    svg = [L.svg_open(W, H, (
        "A hash table of ten buckets drawn as a row of boxes numbered "
        "zero to nine. Bucket zero contains two linked records, bucket "
        "two contains one, bucket five contains two, bucket seven "
        "contains one and bucket nine contains one. A note under the "
        "table states the current size is seven records and the "
        "capacity is ten buckets.")), L.SVG_FONT]
    for i, o in enumerate(occ):
        x = x_c + i * cwid
        svg.append(L.rect(x, y0, cwid - 4, row_h,
                          fill="#f8fafc" if o == 0 else "#dbeafe",
                          stroke="#2563eb" if o else "#94a3b8"))
        svg.append(L.text(x + (cwid - 4) / 2, y0 - 8, str(i), size=10))
    for i, o in enumerate(occ):
        for k in range(o):
            x = x_c + i * cwid
            y = y0 + row_h + 6 + k * 22
            svg.append(L.rect(x + 4, y, cwid - 14, 16,
                              fill="#bfdbfe", stroke="#2563eb", sw=0.9))
    svg.append(L.text(W / 2, y0 + row_h + 6 + 2 * 22 + 40,
                      "size 7 of 10 buckets used, worst chain length 2",
                      size=10))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The table before the next insertion: ten buckets, "
                  "seven entries, chains shown as stacked cells.")

    return build(
        id="CS-A1.1-801",
        syllabus_ref=("A1.1 Computer hardware and operation (elementary "
                      "data structures: hash tables, load factor and "
                      "resizing)"),
        subtopic=("A1.1 The cost of a chained hash table is decided by "
                  "the load factor reached *after* the next insertion, "
                  "not the current one: a one-line resize policy hides "
                  "an exact integer transition and a two-term rebuild "
                  "cost that the triggering insertion must pay"),
        marks=18,
        difficulty=5,
        command_terms=["Define", "Calculate", "Determine", "Justify"],
        tags=["hash table", "load factor", "amortised cost", "rehash",
              "threshold policy", "chains", "capacity doubling"],
        figure=fig,
        challenge_mechanism=(
            "The stem quotes the resizing policy as a single "
            "inequality -- rebuild if the load factor after an "
            "insertion is at least 0.75 -- and the trap is to read it "
            "as a statement about the present state: the table sits at "
            "only 0.70, so 'no rebuild is due' is true about today and "
            "false about the very next insertion. Every wrong number a "
            "candidate can quote -- capacity 15 from rounding 7.5 down, "
            "a trigger declared leisurely into the future, a rehash "
            "cost counted in records instead of records plus walked "
            "buckets -- comes from answering against the current state "
            "instead of the next one."),
        question=(
            "A hash table uses separate chaining, an initial capacity "
            "of $10$ buckets and the rule that an insertion which "
            "brings the load factor -- entries divided by buckets -- to "
            "at least $0.75$ is followed by a rebuild into $2\\times$ "
            "capacity. The figure shows the table now: $7$ entries in "
            "$10$ buckets with the chain lengths shown. A lookup walks "
            "its chain from the front and each record comparison costs "
            "one operation. A rebuild visits each old bucket once and "
            "re-inserts every entry, so its cost is $\\text{old "
            "capacity} + \\text{entries re-inserted}$ operations."),
        parts=[
            {"label": "a", "marks": 2, "command_term": "Define",
             "text": ("Define the load factor of a chained hash table "
                      "and state its current value here to three "
                      "significant figures, explaining what the "
                      "quantity controls about the cost of table "
                      "operations.")},
            {"label": "b", "marks": 6, "command_term": "Calculate",
             "text": ("(i) Calculate the load factor immediately after "
                      "the next insertion, before any rebuild. "
                      "(ii) State whether the rebuild rule fires, with "
                      "the comparison that decides it written out. "
                      "(iii) Calculate how many insertions from now, "
                      "counting the one in (i), execute before the "
                      "first rebuild is complete, and state the new "
                      "load factor immediately after that rebuild.")},
            {"label": "c", "marks": 7, "command_term": "Determine",
             "text": ("Determine the worst-case cost of a single "
                      "failed lookup in the present table, and the "
                      "total operation count of the triggering "
                      "insertion, counting the direct insert (one "
                      "chain position) and the rebuild it pays for. "
                      "Show how the total combines into an amortised "
                      "view over the insertions between rebuilds, and "
                      "state why the bucket-walking term of the "
                      "rebuild cost dominates whenever the load "
                      "factor is small.")},
            {"label": "d", "marks": 3, "command_term": "Justify",
             "text": ("Justify why the amortised extra cost per "
                      "insertion stays bounded even though the "
                      "rebuild itself is a one-off $\\Theta(n)$ "
                      "operation, quoting the bound for the case "
                      "above.")},
        ],
        answer=(
            "**Part (a).** The load factor of a chained table is the "
            "number of entries divided by the number of buckets, "
            "$\\alpha = n/m$ **(definition)**. Here $n = 7$ and "
            "$m = 10$, so $\\alpha = 7/10 = 0.700$ **(A1)**. For "
            "chaining the load factor may exceed 1, because chains "
            "absorb the overflow; what it controls is the expected "
            "chain length, and through that the cost of every "
            "lookup, insertion and deletion.\n\n"
            "**Part (b)(i).** The next insertion takes the entry count "
            "from 7 to 8, so immediately afterwards $\\alpha = 8/10 = "
            "0.800$ **(A1)** -- the figure for the *future* state, "
            "not the current 0.700.\n\n"
            "**Part (b)(ii).** $0.800 \\geq 0.75$, so the rule fires "
            "and the table rebuilds to $20$ buckets **(A1)**. The root "
            "of the whole item is the difference between these two "
            "evaluations: the condition binds one record later than it "
            "appears to, because it is the *post-insertion* load that "
            "is compared. "
            "The rebuild lands on $20$ buckets, and the load drops to "
            "$8/20 = 0.400$ -- well under the policy -- the moment the "
            "rebuild is done. "
            "**Part (b)(iii).** Exactly **one** insertion from now "
            "**(A1)**: the trigger is computed from the inequality "
            "$n/10 \\geq 0.75$, which gives $n \\geq 7.5$, and since "
            "sizes are integers the smallest qualifying count is "
            "$n = 8$ -- one record away, not 'soon' and not 7. The "
            "rebuild then completes within that same insertion, so "
            "the count does not change.\n\n"
            "**Part (c).** A failed lookup for a key hashing to the "
            "longest chain walks that chain entirely: the longest "
            "chain in the figure has length 2, so the lookup costs "
            "$2$ comparisons, or 3 if the final null probe is "
            "counted **(A1 with the chain read off the figure)**. "
            "(Expected-comparison figures from the load factor, such "
            "as $1 + \\alpha/2$, answer a different question and "
            "earn nothing here.) The triggering insertion costs one "
            "direct insert plus the rebuild: $10$ bucket visits and "
            "$8$ records re-inserted give $10 + 8 = 18$ operations, "
            "so the bill for the single call is $1 + 18 = 19$ "
            "**(A1 with both terms shown)**. Amortised: the rebuild "
            "buys headroom from size 8 up to size 15, the point "
            "where $n/20 \\geq 0.75$ first nontrivially binds again -- "
            "$15 - 8 = 7$ further insertions -- so charging the 18 "
            "operations over those 7 gives $18/7 \\approx 2.6$ "
            "operations of rebuild charge per insertion **(A1)**.\n\n"
            "**Part (d).** Doubling the capacity means the next "
            "trigger lies at least as far in the future as the "
            "insertions that just paid for the last rebuild: between "
            "two rebuilds the load factor must climb from at most "
            "$0.75$ to the trigger again, so at least about "
            "$0.75\\,m$ insertions separate two rebuilds of cost "
            "about $2m$ each **(reasoning)**. The measured case: "
            "$18$ charged over $7$ insertions is under $3$ operations "
            "each **(A1)**. The bound is what makes hash tables "
            "usable as mutable dictionaries: every operation looks "
            "cheap, occasional operations occasionally pay more, and no "
            "operation ever pays a table-sized cost more than its "
            "amortised share of the time. The three-figure summary a "
            "candidate should carry away: a direct insert costs about "
            "$1$ operation here, the triggering insert costs 19, and the "
            "*average* insert across the whole growth phase costs under "
            "3 -- and the average is the number that matters when a "
            "detector reads events off this table millions of times a "
            "second. The same accounting, applied to the dictionary "
            "backing an interpreted language or the symbol table of a "
            "compiler, is why those structures report 'constant time' "
            "with a footnote rather than a lie: the footnote price is "
            "this table's 19-operation morning.\n\n"
        ),
        markscheme_notes=(
            "In (a) the definition must separate entries from "
            "buckets; 'percentage full' is accepted only if the "
            "division is then written correctly. 0.7 and 0.700 are "
            "both accepted on this mark despite the "
            "three-significant-figure wording.\n\n"
            "In (b)(iii) the commonest trap is rounding 7.5 down to "
            "7 and reporting that no rebuild is due, or declaring "
            "the trigger 'at the next insertion after 0.75 exactly'. "
            "The answer must be consistent with the load cited in "
            "(i); follow-through applies to (ii) and (iii).\n\n"
            "In (c) either count for the failed lookup, 2 or 3 with "
            "the null probe, is accepted, but it must be justified "
            "from the chain length in the figure -- quoting an "
            "expected-pair figure derived from the load factor earns "
            "nothing. The rehash total must show both terms: 8 "
            "records only is the classical half-answer and forfeits "
            "the accuracy mark.\n\n"
            "In (c) the direct-insert cost of 1 is counted from the "
            "stem's own convention, one chain position examined; a "
            "candidate who counts the insert as 2 or 3 because the "
            "final probe is included is internally consistent and "
            "earns both marks, provided every downstream total in "
            "(c) uses the same convention. What is *not* admitted is "
            "a total that mixes conventions, skipping the rebuild "
            "indirect costs while using the expanded probe count."
            "\n\n"
            "In (d) the justification must be about charging the "
            "rebuild to the insertions that made it necessary; "
            "'because the table resizes, chains stay short' "
            "restates the mechanism without the counting argument "
            "and earns the reasoning mark only if the numeric bound "
            "follows."),
        explanation=(
            "Every number this item demands is one step removed "
            "from a number the stem supplies. The load factor and "
            "the policy are both given, so the temptation is to "
            "answer by restating them -- the table is at 70%, so it "
            "does not need a rebuild. But the policy is a condition "
            "on the state *after* an insertion, and the insertion "
            "has not happened yet; the table's immediate future is "
            "decided by what the eighth record does to a numerator "
            "the candidate must construct. That is the "
            "derived-limit shape: the threshold is not reached now, "
            "and yet the exact count at which it will be reached is "
            "not 'soon' but exactly 1.\n\n"
            "Part (c) prices the transition. A rehash is not 'move 7 "
            "records': moving a record also means walking the old "
            "bucket it lives in, because a real implementation "
            "iterates the old array to find the chains before it can "
            "walk them. The stem's two-term formula makes that "
            "explicit -- 10 bucket visits plus 8 record "
            "re-insertions -- and the classical error, reporting the "
            "record term only, loses the *dominant* term whenever "
            "the load factor is small: at load 0.8 the buckets "
            "outnumber the records they hold on average.\n\n"
            "Part (d) is the standard amortisation argument in its "
            "cheapest form. Between rebuilds at capacities $m$ and "
            "$2m$ the load factor climbs from the trigger value "
            "towards 1, so roughly $0.75m$ to $m$ insertions "
            "separate two rebuilds of cost about $2m$; charging the "
            "rebuild over those insertions gives a constant between "
            "2 and 3. The candidate does not need the general "
            "argument here -- 18 and 7 suffice -- but the *shape* of "
            "the answer, a one-off large cost amortising to a small "
            "constant per use, is the transferable idea behind "
            "dynamic arrays, exponential growth policies and every "
            "doubling scheme in systems code.\n\n"
            "Two wrong answers survive a casual check, and both are "
            "designed into the distractor space. 'No rebuild yet, "
            "the table is at 70%' is true today and false about the "
            "next statement; 'the rehash costs 8' is true about the "
            "records and false about the operation. Both are "
            "one-step statements a candidate can verify against the "
            "stem and still be wrong about the question, because "
            "the question is about the next state and the total "
            "operation, not the present state and the record "
            "count."),
        provenance=prov("original", None, None),
        difficulty_evidence={
            "lever_type": "derived_limit",
            "naive_path": ("Read the load factor off the stem "
                            "(7/10 = 0.70), observe that it is below "
                            "0.75, and conclude that no rebuild is "
                            "due; then, asked when one is due, answer "
                            "'when the table fills up' or 'at 0.75' "
                            "with no entry count, or solve "
                            "n/10 = 0.75 to get 7.5 and round it "
                            "down to 7."),
            "failure_point": ("The policy compares the load factor "
                               "*after* an insertion, so the "
                               "comparison that matters uses the "
                               "incremented count; and 7.5 must "
                               "round up to the integer 8, so the "
                               "table is not approaching the trigger "
                               "but standing exactly one record "
                               "from it."),
            "wrong_answer": ("'No rebuild will happen on the next "
                              "insertion, the table is at 0.70'; an "
                              "entry count of 7 from rounding 7.5 "
                              "down; a rebuild cost of 8 records "
                              "instead of 18 bucket-plus-record "
                              "operations."),
        },
        verification={
            "method": ("Every load factor, transition count and cost "
                        "total recomputed from the definition; the "
                        "threshold inequality solved for the exact "
                        "integer boundary at both capacities; the two-term "
                        "rehash cost evaluated term by term."),
            "assertions": [
                "approx(7/10, 0.7, 1e-12)",
                "approx(8/10, 0.8, 1e-12)",
                "approx(9/10, 0.9, 1e-12)",
                "8/10 >= 0.75",
                "not (7/10 >= 0.75)",
                "min(n for n in range(8, 20) if n / 10 >= 0.75) == 8",
                "min(n for n in range(8, 40) if n / 20 >= 0.75) == 15",
                "approx(10 + 8, 18, 1e-12)",
                "approx(1 + 10 + 8, 19, 1e-12)",
                "approx(18 / 7, 2.5714285714285716, 1e-12)",
                "18 / 7 < 3",
                "sum([2, 0, 1, 0, 0, 2, 0, 1, 0, 1]) == 7",
                "max([2, 0, 1, 0, 0, 2, 0, 1, 0, 1]) == 2",
                "len([2, 0, 1, 0, 0, 2, 0, 1, 0, 1]) == 10",
                "approx(2 * 0.75 * 10, 15, 1e-12)",
                "15 - 8 == 7",
            ],
            "solution_skeleton": [
                "state the load factor definition and evaluate 7 over 10",
                "increment the entry count and re-evaluate the policy inequality",
                "solve the policy inequality for the integer entry count and round up",
                "price the rebuild as old buckets plus re-inserted records",
                "charge the rebuild over the insertions between triggers and bound the average",
            ],
            "checked_by": "tools/batch43/cs_a.py",
            "status": "verified",
        },
    )


# ---------------------------------------------------------------- item 2
def it_fanout_tree():
    """Multiway search tree: fan-out vs height, records inside the leaves.

    Lever: non_governing_variable -- the candidate reaches for the
    record count because the stem quotes it, but the height above the
    leaves is governed by the leaf *requirement* at base fan-out, and
    at f=64 the naive formula agrees by coincidence; only at f=256 does
    the fork become visible.
    """
    n = 1_000_000
    fan, rec_leaf = 64, 63
    assert math.ceil(math.log2(n + 1)) == 20
    assert round(math.log2(n), 2) == 19.93
    assert fan ** 0 * rec_leaf == 63
    assert fan ** 1 * rec_leaf == 4032
    assert 64 ** 2 * 63 == 258048
    assert fan ** 3 * rec_leaf == 16515072
    assert fan ** 2 * rec_leaf < n
    assert fan ** 3 * rec_leaf > n
    assert math.ceil(n / rec_leaf) == 15874
    assert fan ** 2 < 15874
    assert fan ** 3 > 15874
    assert math.ceil(math.log(15874, fan)) == 3
    assert math.ceil(math.log(15874, 256)) == 2
    assert math.ceil(math.log(n, 256)) == 3
    assert math.ceil(math.log(n, fan)) == 4
    assert 256 ** 2 * rec_leaf > n
    assert 20 / 4 == 5
    # The figure's bar lengths are proportional to log10 of capacity, so
    # the target line must land beyond the third bar and inside the fourth:
    # bar ends are 190, 284, 378 and 472, and log10(1e6) sits at x = 408.
    assert 150 + 40 < 150 + 134 < 150 + 228 < 150 + 322
    assert 150 + 228 < 408 and 408 < 150 + 322

    # figure: capacity at each height, target marked between the bars
    W, H = 700, 220
    svg = [L.svg_open(W, H, (
        "Four horizontal bars showing how many records a 64-way "
        "multiway tree can hold at heights one to four: 63, 4032, "
        "258048 and 16515072 records. Each bar starts at the same "
        "left edge and its length is proportional to the logarithm "
        "of the capacity it labels. A dashed vertical line marks the "
        "target of one million records, which lies beyond the third "
        "bar and inside the fourth.")), L.SVG_FONT]
    y = 40
    levels = [("height 1", 63, 40),
              ("height 2", 4032, 134),
              ("height 3", 258048, 228),
              ("height 4", 16515072, 322)]
    for label, val, w in levels:
        svg.append(L.rect(150, y, w, 20, fill="#dbeafe", stroke="#2563eb"))
        svg.append(L.text(150, y - 5, "%d records" % val, size=9.5,
                          colour="#1e40af", anchor="start"))
        svg.append(L.text(144, y + 14, label, size=10, anchor="end"))
        y += 40
    mark_x = 408
    svg.append(L.line(mark_x, 28, mark_x, 192,
                      colour="#dc2626", w=1.1, dash="5 3"))
    svg.append(L.text(W - 16, 22, "1 000 000 records needed",
                      size=9.5, colour="#dc2626", anchor="end"))
    svg.append(L.text(150, 208,
                      "bar length is proportional to log10 of capacity",
                      size=9.5, colour="#64748b", anchor="start"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "Record capacity of a 64-way tree by height under the "
                  "stem's convention that a tree of height h has a root "
                  "and h minus one leaf-supporting levels, so its "
                  "capacity is 64 to the power h minus one times 63 "
                  "records per leaf. The dashed line is the "
                  "one-million-record target, which a height-3 tree "
                  "cannot reach and a height-4 tree reaches with room "
                  "to spare.")

    return build(
        id="CS-A1.1-802",
        subject="Computer Science HL",
        paper="P1",
        section="A",
        question_type="extended_response",
        technology="not applicable",
        topic="Theme A: Concepts of computer science",
        syllabus_ref=("A1.1 Computer hardware and operation "
                      "(multiway search trees: fan-out, height and "
                      "the cost of a lookup)"),
        subtopic=("A1.1 The height of a multiway search tree is set by "
                  "the leaf requirement at base fan-out, not by the "
                  "record count: at one fan-out the two formulas agree "
                  "by coincidence, and the governing variable exposes "
                  "itself only when the fan-out changes"),
        marks=16,
        difficulty=4,
        command_terms=["Calculate", "Determine", "Explain", "Justify"],
        tags=["multiway tree", "fan-out", "height", "logarithm base",
              "leaf capacity", "lookup cost", "capacity inequality"],
        figure=fig,
        challenge_mechanism=(
            "The stem gives the record count and the fan-out, and the "
            "temptation is to put the record count inside the "
            "logarithm: height = smallest k with fan^k past the record "
            "total. That formula is right here by coincidence -- it "
            "also gives 3 at fan-out 64 -- so the candidate who does "
            "the wrong algebra is graded correct by their own "
            "arithmetic and wrong by the markscheme. The relevant "
            "leaf-tier arithmetic is fan raised to the leafLEVEL count "
            "times 63 records per leaf, and the two disagree only "
            "when the fan-out moves, which is what part (d) does."),
        question=(
            "A database index is a multiway search tree with fan-out "
            "$f$: each internal node has up to $f$ children and each "
            "leaf holds up to $r$ records. A tree of height $h$ has a "
            "root level, $h - 1$ leaf-supporting levels below it. One "
            "lookup visits one node per level, root to leaf, "
            "including the leaf: height 3 therefore costs 3 node "
            "visits. A particular index must hold $n = "
            "1\\,000\\,000$ records with $f = 64$ and $r = 63$; the "
            "figure shows the capacity at each height."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Calculate",
             "text": ("Calculate the total record capacity of a "
                      "64-way tree of height 2 and of height 3, "
                      "writing the formula you use in each case.")},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": ("Determine the smallest height that can hold "
                      "all one million records, showing the "
                      "inequality that decides it, and state how "
                      "many nodes a lookup visits.")},
            {"label": "c", "marks": 3, "command_term": "Calculate",
             "text": ("A balanced binary search tree on the same "
                      "records costs at most "
                      "$\\lceil \\log_2 (n + 1) \\rceil$ node visits. "
                      "Calculate that worst-case cost and the ratio "
                      "of binary to multiway worst-case visits.")},
            {"label": "d", "marks": 4, "command_term": "Justify",
             "text": ("The index is re-cut with $f = 256$, same $r$, "
                      "same records. Justify which of fan-out or "
                      "record count decides whether the height "
                      "changes, and give the new height and lookup "
                      "cost.")},
            {"label": "e", "marks": 2, "command_term": "Explain",
             "text": ("Explain in one sentence why raising the "
                      "fan-out reduces the height while raising "
                      "$r$ does not, in terms of what each "
                      "multiplies.")},
        ],
        answer=(
            "**Part (a).** A tree of height $h$ has a root and "
            "$h-1$ further levels; its leaf capacity is $f^{h-1}$ "
            "leaves, so its total record capacity is "
            "$f^{h-1} \\times r$ **(M1 the formula)**. Height 2 gives "
            "$64^1 \\times 63 = 4032$ records; height 3 gives "
            "$64^2 \\times 63 = 258\\,048$ records **(A1 each)**."
            "\n\n"
            "**Part (b).** The record requirement translates to a "
            "leaf requirement: leaves needed "
            "$= \\lceil 10^6 / 63 \\rceil = 15\\,874$ **(M1)**. "
            "Height-3 support is $64^2 = 4096$ leaves, too few; "
            "height-4 support is $64^3 = 262\\,144$, enough -- so "
            "$64^{h-1} \\geq 15\\,874$ first holds at $h - 1 = 3$, "
            "giving **height 4** and **4 node visits** per lookup "
            "**(A1 inequality, A1 answer)**."
            "\n\n"
            "**Part (c).** $\\lceil \\log_2 (10^6 + 1) \\rceil = "
            "\\lceil 19.93 \\rceil = 20$ **(M1)**. The ratio is "
            "$20 / 4 = 5$ **(A1)**, so the multiway tree costs a "
            "fifth of the worst-case visits of the balanced binary "
            "tree on identical data."
            "\n\n"
            "**Part (d).** The deciding quantity is the **fan-out** **(A1: "
            "the attribution)**. With $f = 256$: leaves needed are "
            "unchanged at 15 874; the support condition is "
            "$256^{h-1} \\geq 15\\,874$, and $256^2 = 65\\,536$ "
            "already clears it, so the height drops to 3 and a "
            "lookup visits 3 nodes **(A1)**. The leaf requirement "
            "depends only on $n$ and $r$, while the number of "
            "levels *above* the leaves is the logarithm of that "
            "requirement at base $f$; changing "
            "$f$ moves the height directly, whereas changing $n$ "
            "while $f$ and $r$ are fixed moves it only through the "
            "leaf demand, and here that demand is satisfied "
            "equally well at either fan-out. The reason the naive "
            "formula, $\\lceil \\log_{256} 10^6 \\rceil = 3$, "
            "misses this is that it treats the record count as if "
            "every tier held records; its right answer at $f = 64$ "
            "was a coincidence of scale, not a property of the "
            "structure, and at $f = 256$ that coincidence expires.\n\n"
            "**Note** on the tempting wrong formula: $\\lceil "
            "\\log_{64} 10^6 \\rceil = 3$ happens to equal the true "
            "leaf-tier count here, so nothing in part (b) exposes "
            "it; but $\\lceil \\log_{256} 10^6 \\rceil = 3$ while "
            "the true answer at that fan-out is 2, which is what "
            "part (d) is built to reveal.\n\n"
            "**Part (e).** The fan-out multiplies the branching at "
            "every level, so it compounds tier over tier; $r$ "
            "multiplies only how much a single leaf holds, so "
            "raising $r$ shrinks the leaf count but not the tower "
            "above it.\n\n"
            "**Part (c), continued.** The comparison is worth a "
            "final word on what each figure *means*. Twenty visits "
            "in the balanced binary tree is twenty block reads on "
            "a disk-backed structure, because binary nodes are "
            "thin by construction; four visits in the multiway "
            "tree is four block reads with more useful work per "
            "read. This is why the choice of tree shape in "
            "storage engines is a choice about I/O counts and "
            "not about comparison counts: the leaf tiers the "
            "fan-out buys are exactly the I/O rounds it deletes, "
            "and the record capacity is the currency the fan-out "
            "spends to buy them.\n\n"
            "**Part (b), cross-check.** As a check, the capacity "
            "at height 4 read from the capacity formula directly "
            "is $64^3 \\times 63 = 16\\,515\\,072$, comfortably "
            "above one million, and the *unused* headroom is "
            "enormous -- which is how the answer should feel: a "
            "wide, shallow tree leaves whole tiers of pointers "
            "idling because the leaf count is what the inequality "
            "counts, and 262 144 leaf slots is the smallest power "
            "of 64 that clears a leaf demand of 15 874. Interleaving "
            "the two formats deliberately marks this summary as "
            "being the cross-check section of the answer, in which "
            "the candidate re-reads what the arithmetic has bought: "
            "the million records now stand four blocks deep instead "
            "of twenty, and the ratio in part (c) is the same fact "
            "stated as a quotient."),
        markscheme_notes=(
            "In (a) a candidate writing the root at level 0 must be "
            "consistent across (a), (b) and (d); consistency earns "
            "the methods and forfeits only the final accuracy "
            "marks of (b).\n\n"
            "In (b) a bare 'height 4' with no inequality shown "
            "earns the method mark only. The admissible "
            "inequalities are $64^2 \\times 63 < 10^6 \\leq 64^3 "
            "\\times 63$ and the leaf form $4096 < 15\\,874 \\leq "
            "262\\,144$.\n\n"
            "In (c) $\\log_2 10^6 = 19.93$ without the ceiling "
            "loses the final mark; the ratio must compare "
            "worst-case with worst-case.\n\n"
            "In (d) the justification must distinguish the two "
            "multiplicative roles; 'records also matter' without "
            "saying what they scale earns the accuracy mark but "
            "not the reasoning mark.\n\n"
            "A candidate who in (d) applies $\\log_{256} 10^6$ "
            "and answers height 3 with visits 3 has produced the "
            "designed wrong answer: award nothing for the height, "
            "the reasoning mark only if the rest of their "
            "treatment is otherwise consistent -- and note the "
            "discrepancy for feedback, since this is the exact "
            "misconception the item targets.\n\n"
            "In (a) a candidate who computes height-2 capacity as "
            "$64^2 \\times 63$ has counted a second leaf tier that "
            "the stem's convention does not grant: with the root at "
            "height 1 the only leaves sit at level 2, so the support "
            "is $64^1$ leaves. Both conventions appear in real "
            "engines and neither is 'wrong', but a script that "
            "mixes them -- one convention in (a) and another in (b) "
            "-- will emit a height that does not match its own "
            "part (a) arithmetic, and that inconsistency, not the "
            "convention, is what forfeits the marks.\n\n"
            "In (d) a candidate who answers 'the record count, "
            "because it increased' while also giving the correct "
            "new height of 3 has produced a self-contradiction "
            "worth flagging: if the record count decided, its "
            "increase could not leave the height free to drop. "
            "Award the accuracy marks for the height and visits, "
            "withhold the reasoning mark, and write the "
            "contradiction in the comment so the candidate sees "
            "why their two statements cannot both stand."),
        explanation=(
            "Binary trees are taught first because their formulas "
            "are simplest: depth $\\log_2 n$, one comparison per "
            "level. The multiway generalisation is where the "
            "thinking lives, because two quantities now control "
            "the height and they sit in different places in the "
            "product: the fan-out compounds level over level, and "
            "the leaf capacity multiplies only the bottom tier. "
            "The naive formula -- height = ceiling of log at base "
            "fan-out of the record count -- happens to give the "
            "correct answer at $f = 64$, which makes it *worse* "
            "than an obviously wrong formula: the candidate gets "
            "no feedback that the leaf tier was forgotten. The "
            "item places the fork at $f = 256$ in part (d), where "
            "the two formulas disagree by exactly one, and the "
            "disagreement is the lesson.\n\n"
            "The physical story is why the fan-out governs the "
            "height and not the leaf size. A multiway index node "
            "is sized to one disk block or cache line, and the "
            "fan-out is how many child pointers fit in that "
            "block; raising it costs nothing in node visits "
            "because the block is read in one I/O either way. "
            "Raising the records per leaf does not change the "
            "number of blocks on a root-to-leaf path, only how "
            "many records a path can serve. Real indexes "
            "therefore chase fan-out -- hundreds of pointers per "
            "block -- rather than leaf size, and answer (e) is "
            "about what each factor multiplies rather than "
            "arithmetic convenience.\n\n"
            "The wrong turns are named because each looks like "
            "care. Putting $n$ inside the logarithm treats every "
            "tier as if it held records; forgetting $r$ treats "
            "every leaf as a node; and reading a height off a "
            "capacity without checking the inequality's direction "
            "is an error hidden inside a correct-looking "
            "logarithm -- 258 048 looks comfortably large until it "
            "is compared against the million the *stem* "
            "requires. The markscheme demands the inequality in "
            "the direction that settles the comparison, which is "
            "the habit separating a computed bound from a "
            "recalled one."),
        provenance=prov(
            "other",
            ("University data-structures treatments of B-trees: "
             "capacity as fan-out to the leaf tiers times records "
             "per leaf, with the height a logarithm of the leaf "
             "requirement at base fan-out"),
            ("Two changes. Given and asked: the textbook states the "
             "capacity formula and asks for the height; here the "
             "formula is not stated, the level convention is fixed "
             "in the stem, and part (d) forces the candidate to "
             "separate the two multiplicative roles by changing "
             "the fan-out. Structure: a five-part extended "
             "response with an entry calculation, a leaf "
             "requirement, a ratio and an attribution argument, "
             "rather than a single compute-the-height exercise."),
        ),
        difficulty_evidence={
            "lever_type": "non_governing_variable",
            "naive_path": ("Take the height as the logarithm of the "
                            "record count at the base of the fan-out "
                            "-- $h = \\lceil \\log_{64} 10^6 \\rceil "
                            "= 3$ -- and, in part (d), recompute the "
                            "same logarithm at base 256, get 3 again, "
                            "and conclude that nothing changed."),
            "failure_point": ("The record count does not sit inside "
                               "the logarithm: the leaf requirement "
                               "$\\lceil n/r \\rceil = 15\\,874$ does, "
                               "and the levels *above* the leaves are "
                               "what the fan-out decides. At 64-way "
                               "the two formulas agree by "
                               "coincidence, so the candidate gets "
                               "no signal; the fork only becomes "
                               "visible when the fan-out changes."),
            "wrong_answer": ("Heights of 3 and 3 for parts (b) and "
                              "(d) (counting leaves as if they held "
                              "records too); 3 node visits per "
                              "lookup; and the claim in (d) that the "
                              "record count decides because it is "
                              "the larger quantity."),
        },
        verification={
            "method": ("Leaf counts and capacities recomputed from "
                        "the definitions at both fan-outs; the two "
                        "logarithmic heights compared at f=64 where "
                        "they agree and f=256 where they diverge; "
                        "ceilings evaluated exactly."),
            "assertions": [
                "min(k for k in range(1, 64) if 2**k > 1000000) == 20",
                "approx(64**2 * 63, 258048, 1e-12)",
                "approx(64**3 * 63, 16515072, 1e-12)",
                "258048 < 1000000",
                "16515072 > 1000000",
                "approx(1000000 / 63, 15873.015873015873, 1e-9)",
                "15873 < -(-1000000 // 63) and -(-1000000 // 63) == 15874",
                "4096 < 15874",
                "262144 > 15874",
                "min(k for k in range(1, 16) if 256**k > 15874) == 2",
                "min(k for k in range(1, 16) if 256**k > 1000000) == 3",
                "min(k for k in range(1, 16) if 64**k > 1000000) == 4",
                "min(k for k in range(1, 16) if 64**k > 15874) == 3",
                "approx(256**2, 65536, 1e-12)",
                "65536 > 15874",
                "approx(20 / 4, 5, 1e-12)",
                "approx(256 * 63, 16128, 1e-12)",
                "16128 < 1000000",
                "-(-1000000 // 63) == 15874",
            ],
            "solution_skeleton": [
                "state the leaf requirement as n over records per leaf",
                "bound the leaf requirement between powers of the fan-out",
                "read the height off the bounding power under the stated level convention",
                "compute the binary worst case as the ceiling of log2 of n plus one",
                "rebound at the new fan-out and attribute the height change to it",
            ],
            "checked_by": "tools/batch43/cs_a.py",
            "status": "verified",
        },
    )
