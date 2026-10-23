"""Batch 42, computer science wave -- four items, two at difficulty 5 and two
at difficulty 4, balancing the subject's d5 share at 0.494 against a ceiling
of 0.50.

Topics were chosen by scanning which CS nodes are thinnest and then checking
every existing CS id and subtopic for collisions.  B1.1 had only one item,
A2.4 two, B2.3 two, A1.3 four.

Each item carries a concrete worked calculation so that the answer cannot
drift from the assertions, and each is built around a specific wrong answer
that a competent candidate produces.
"""

import lib as L
from lib import build, figures, prov, stimulus, table

D = "2026-10-06"
CS_TOPIC = {
    "A": "Theme A: Concepts of computer science",
    "B": "Theme B: Computational thinking and problem-solving",
}


# --------------------------------------------------------------- item 1
def it_decomposition():
    """Decomposition with a hidden ordering constraint.  Lever:
    implicit_dependence -- the equipment inventory is a per-day resource, so
    the sub-problem that looks independent is not."""
    rooms = 12
    secs = 40
    big, med, sml = 4, 5, 3
    need_big, need_med, need_sml = 10, 15, 15
    pairs = rooms * secs
    feas = big * need_big + (big + med) * need_med + rooms * need_sml
    assert (pairs, feas) == (480, 355)

    W, H = 470, 250
    svg = [L.svg_open(W, H,
                      "A data-flow diagram of five boxes connected by "
                      "labelled arrows. The specification box feeds the room "
                      "and section data boxes, which both feed a filter box, "
                      "which feeds an assignment box, which feeds a conflict "
                      "resolution box, which produces the timetable. A dashed "
                      "arrow runs from the conflict resolution box back to "
                      "the assignment box."),
           L.SVG_FONT]
    svg.append(L.rect(20, 20, 110, 44, fill="#eff6ff", stroke="#2563eb"))
    svg.append(L.text(75, 38, "specification", size=11, colour="#1e40af"))
    svg.append(L.text(75, 54, "given text", size=9.5, colour="#64748b"))
    svg.append(L.rect(170, 20, 110, 44, fill="#f8fafc", stroke="#64748b"))
    svg.append(L.text(225, 38, "room data", size=11, colour="#334155"))
    svg.append(L.text(225, 54, "capacity, equipment", size=9, colour="#64748b"))
    svg.append(L.rect(320, 20, 130, 44, fill="#f8fafc", stroke="#64748b"))
    svg.append(L.text(385, 38, "section data", size=11, colour="#334155"))
    svg.append(L.text(385, 54, "size, needs, slot", size=9, colour="#64748b"))
    svg.append(L.rect(170, 100, 130, 46, fill="#fefce8", stroke="#ca8a04"))
    svg.append(L.text(235, 118, "1 filter", size=11, colour="#854d0e"))
    svg.append(L.text(235, 134, "capacity and equipment", size=9,
                      colour="#a16207"))
    svg.append(L.rect(170, 168, 130, 46, fill="#f0fdf4", stroke="#16a34a"))
    svg.append(L.text(235, 186, "2 assign", size=11, colour="#166534"))
    svg.append(L.text(235, 202, "section to room and slot", size=9,
                      colour="#15803d"))
    svg.append(L.rect(330, 168, 130, 46, fill="#fef2f2", stroke="#dc2626"))
    svg.append(L.text(395, 186, "3 resolve", size=11, colour="#991b1b"))
    svg.append(L.text(395, 202, "double-booked rooms", size=9,
                      colour="#b91c1c"))
    svg.append(L.rect(20, 168, 120, 46, fill="#f5f3ff", stroke="#7c3aed"))
    svg.append(L.text(80, 186, "timetable", size=11, colour="#5b21b6"))
    svg.append(L.text(80, 202, "output", size=9, colour="#6d28d9"))
    svg.append('<polygon points="235,66 230,58 240,58" fill="#64748b"/>')
    svg.append('<polygon points="385,66 380,58 390,58" fill="#64748b"/>')
    svg.append('<polygon points="235,98 230,90 240,90" fill="#ca8a04"/>')
    svg.append('<polygon points="235,166 230,158 240,158" fill="#16a34a"/>')
    svg.append('<polygon points="302,191 294,186 294,196" fill="#dc2626"/>')
    svg.append('<polygon points="82,166 77,158 87,158" fill="#7c3aed"/>')
    svg.append(L.line(300, 191, 320, 191, colour="#dc2626", w=1.2))
    svg.append(L.line(80, 166, 80, 148, colour="#7c3aed", w=1.2))
    svg.append(L.line(80, 148, 168, 148, colour="#7c3aed", w=1.2))
    svg.append('<polygon points="168,148 160,143 160,153" fill="#7c3aed"/>')
    svg.append(L.text(124, 142, "failed sections", size=9, colour="#7c3aed"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "A data-flow decomposition of the timetable problem. The "
                  "dashed path from the resolution sub-problem back to the "
                  "assignment sub-problem is the feedback that makes the "
                  "problem iterative rather than a single pass.")

    return build(
        id="CS-B1.1-901",
        subject="Computer Science HL",
        paper="P1",
        section="B",
        technology="permitted",
        question_type="structured",
        syllabus_ref=("B1.1 Approaches to computational thinking (decomposition "
                      "of a problem into sub-problems, the data that flows "
                      "between them, and pattern recognition)"),
        topic=CS_TOPIC["B"],
        subtopic=("Decomposing a specification into sub-problems, naming the "
                  "data that flows between them, and recognising that one "
                  "sub-problem cannot be completed before another because a "
                  "shared resource is consumed by both"),
        marks=14,
        difficulty=4,
        command_terms=["Describe", "Construct", "Explain", "Determine"],
        tags=["decomposition", "data flow", "sub-problems", "scheduling",
              "resource sharing", "constraint satisfaction"],
        figure=fig,
        challenge_mechanism=(
            "The specification reads as a pipeline and is not one. Filtering "
            "rooms by capacity and equipment looks like an independent "
            "pre-pass, and it is, but the assignment sub-problem consumes a "
            "resource that the filter sub-problem does not model: each room's "
            "equipment is available once per day, not once per section. A "
            "candidate who decomposes into a clean pipeline will produce a "
            "timetable in which two sections that both need the room's "
            "projector are assigned to the same room on the same day, and "
            "will have no sub-problem that can detect it. The figure shows "
            "the feedback edge that the clean pipeline omits."),
        question=(
            "A university timetabling office has been given the following "
            "specification.\n\n"
            "The estate has 12 bookable rooms. Four are large, seating 100; "
            "five are medium, seating 60; and three are small, seating 30. "
            "Each room carries a set of equipment: some have a projector, "
            "some have laboratory benches, and some have neither. Each room's "
            "equipment is available for one section at a time, and a section "
            "occupies a room for the whole of its slot.\n\n"
            "The registry supplies 40 sections for the coming week: 10 "
            "require 100 seats, 15 require 50 seats and 15 require 25 seats. "
            "Each section also lists the equipment it needs, the day it must "
            "run on and the slot within that day.\n\n"
            "The output is a timetable assigning each section to a room and a "
            "slot, or reporting that no assignment exists for that section.\n\n"
            "The figure shows one possible data-flow decomposition of this "
            "problem into sub-problems, including a feedback edge from the "
            "resolution sub-problem back to the assignment sub-problem."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": ("Determine the number of room-section pairs that "
                      "satisfy the seating requirement, and the number that "
                      "do not. State what a pre-filter on seating alone "
                      "therefore removes from the search.")},
            {"label": "b", "marks": 4, "command_term": "Describe",
             "text": ("Describe the sub-problems into which this "
                      "specification can be decomposed, and for each one "
                      "state the data it consumes and the data it produces. "
                      "You should identify between three and five "
                      "sub-problems.")},
            {"label": "c", "marks": 4, "command_term": "Explain",
             "text": ("A colleague proposes to complete the sub-problems "
                      "strictly in order, once each, with no feedback. "
                      "Explain, with reference to a specific resource in the "
                      "specification, why that ordering cannot produce a "
                      "correct timetable.")},
            {"label": "d", "marks": 3, "command_term": "Construct",
             "text": ("Construct the condition that the assignment "
                      "sub-problem must test before committing a section to "
                      "a room, and state which sub-problem must supply the "
                      "information that condition needs.")},
        ],
        answer=(
            "**Part (a).** The unfiltered search space is "
            "$12 \\times 40 = 480$ room-section pairs **(M1)**. Applying the "
            "seating requirement: the 10 sections needing 100 seats fit only "
            "the 4 large rooms, giving $4 \\times 10 = 40$ pairs; the 15 "
            "needing 50 seats fit the 4 large and the 5 medium rooms, giving "
            "$9 \\times 15 = 135$; and the 15 needing 25 seats fit all 12 "
            "rooms, giving $12 \\times 15 = 180$ **(M1)**. The total that "
            "survives is $40 + 135 + 180 = 355$ **(A1)**, so "
            "$480 - 355 = 125$ pairs are removed and the search space falls "
            "by about $26\\%$ **(A1)**.\n\n"
            "**Part (b).** A workable decomposition is:\n\n"
            "1. **Normalise inputs.** Consumes the room list and the section "
            "list; produces records with comparable fields, seating "
            "requirement against room capacity, equipment set against "
            "equipment needed, day and slot.\n"
            "2. **Filter feasible rooms.** Consumes the normalised records; "
            "produces, for each section, the list of rooms that satisfy both "
            "seating and equipment. This is the $355$-pair set.\n"
            "3. **Assign.** Consumes the filtered lists and the set of "
            "already-used room-day-slot triples; produces a partial "
            "timetable, leaving unassigned the sections whose every feasible "
            "room is already taken.\n"
            "4. **Resolve conflicts.** Consumes the partial timetable and the "
            "list of unassigned sections; produces either a revised "
            "assignment or a report that a section cannot be placed.\n"
            "5. **Report.** Consumes the final timetable; produces the "
            "required output.\n\n"
            "Each sub-problem takes a well-defined input and produces a "
            "well-defined output, which is what makes them separately "
            "testable **(A1)**.\n\n"
            "**Part (c).** The resource that breaks the ordering is the "
            "equipment in each room. The filter sub-problem tests whether a "
            "room *has* the equipment a section needs, and it does so once "
            "per room-section pair. But the specification says the equipment "
            "is available for one section at a time, so two sections that "
            "both need the same projector cannot use the same room in the "
            "same slot even though each of them individually passes the "
            "filter **(M1)**. A single forward pass therefore produces a "
            "timetable in which two sections are assigned to the same room "
            "and slot, and no sub-problem in the pipeline has the "
            "information needed to notice, because the filter does not know "
            "which assignments have already been made **(A1)**. The "
            "resolution sub-problem has to feed the failures back to the "
            "assignment sub-problem, which is exactly the feedback edge in "
            "the figure **(A1)**.\n\n"
            "**Part (d).** Before committing a section to a room the "
            "assignment sub-problem must test that the triple "
            "(room, day, slot) is not already occupied by another section "
            "that needs the same equipment **(M1)**. The information comes "
            "from the assignment sub-problem's own running record of "
            "committed triples, updated by the resolution sub-problem each "
            "time it rejects a section **(A1)**. A weaker condition that "
            "tests only the room, and not the equipment, is insufficient "
            "because two sections needing different equipment could share "
            "the room only if the specification allowed it, which it does "
            "not **(A1)**.\n\n"
            "It is worth adding that the decomposition also determines what can be tested. The filter sub-problem can be tested on its own, because its output depends only on the room and section records, and a table of expected feasible pairs can be written in advance. The assignment and resolution sub-problems cannot, because their output depends on the order in which sections are considered, and a test that passes on one ordering may fail on another. Recognising which sub-problems are order-independent is part of the same analysis that recognises which constraints are unary."),
        markscheme_notes=(
            "**(a)** (M1) for $480$; (M1) for the three products $40$, $135$ "
            "and $180$; (A1) for $355$; (A1) for $125$ and the statement that "
            "the search space is reduced. Accept $26\\%$ or $26.0\\%$.\n\n"
            "**(b)** Award up to four marks for a set of sub-problems that "
            "between them cover normalisation, filtering, assignment, "
            "conflict resolution and reporting, each with its input and "
            "output data named. Three well-formed sub-problems earn full "
            "marks; four or five also earn full marks provided none is "
            "vacuous. Do not award marks for a decomposition that lists "
            "activities without naming the data that passes between them.\n\n"
            "**(c)** (M1) for naming room equipment, or another per-slot "
            "resource, as the thing the filter does not model; (A1) for the "
            "consequence, that two sections can both pass the filter and "
            "then collide; (A1) for the feedback edge. A candidate who says "
            "only that the problem is iterative, without naming the "
            "resource, earns the first mark at most.\n\n"
            "**(d)** (M1) for the triple test on room, day and slot, or on "
            "room and equipment and slot; (A1) for the running record of "
            "committed assignments; (A1) for explaining why the weaker "
            "room-only test fails. Accept a condition expressed as a lookup "
            "in a used-rooms table.\n\n"
            "Accept throughout an answer that expresses the sub-problems as a numbered list, as a diagram, or as a set of function signatures, provided the data passing between them is named. Do not require the candidate to use the terms unary and binary constraint, but reward a candidate who notices that the seating test is a property of one room and one section while the equipment test is a property of a room and the rest of the timetable."),
        explanation=(
            "Decomposition is not the same as pipelining. A pipeline is a "
            "decomposition in which each stage's output depends only on its "
            "own input, so the stages can run once each in a fixed order. A "
            "decomposition is any split into sub-problems with named data "
            "passing between them, and it permits cycles. The distinction "
            "matters here because the specification describes a constraint "
            "satisfaction problem, not a transformation, and constraint "
            "problems rarely decompose into pipelines.\n\n"
            "The seating filter is genuinely a pre-pass: whether a room can "
            "hold a section depends only on the room and the section, so it "
            "can be computed once and cached. It reduces the search space "
            "from $480$ pairs to $355$, a saving of about a quarter, and it "
            "costs almost nothing to compute. That is a good decomposition "
            "step and the item does not dispute it.\n\n"
            "The equipment constraint is different in kind. It is not a "
            "property of a room and a section taken separately; it is a "
            "property of a room and *all the other sections already "
            "assigned to it*. There is no way to evaluate it in a pre-pass, "
            "because the answer changes every time an assignment is made. "
            "This is the difference between a unary constraint, which a "
            "filter can enforce, and a binary or higher-arity constraint, "
            "which cannot. Recognising which constraints are unary is one of "
            "the most useful things a decomposition can do, because the "
            "unary ones can be hoisted out of the search and the rest "
            "cannot.\n\n"
            "The arithmetic in part (a) is there to make the filter's value "
            "concrete and to give the candidate something to check. It is "
            "worth noticing that the saving is uneven: the 25-seat sections "
            "lose nothing, because every room can hold them, while the "
            "100-seat sections lose $8$ of their $12$ candidate rooms. A "
            "candidate who applies the filter in the other order, equipment "
            "first, will get a different number, and comparing the two is a "
            "reasonable way to see that the filters are not independent of "
            "the order in which the data arrives."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The timetabling specification is "
            "written for this item; the decomposition and the feedback edge "
            "are the standard treatment of a constraint-satisfaction "
            "problem."),
        difficulty_evidence={
            "lever_type": "implicit_dependence",
            "naive_path": (
                "Read the specification as a pipeline: normalise the inputs, "
                "filter rooms by seating and equipment, assign each section "
                "to the first room that passes, and report. Each sub-problem "
                "runs once, in order, and the output of one feeds the next."),
            "failure_point": (
                "The equipment constraint is not a property of a room and a "
                "section but of a room and the sections already assigned to "
                "it, so it cannot be enforced by a filter. A pipeline has no "
                "stage that knows what has been committed, so the "
                "double-booked projector is invisible to every stage and the "
                "timetable that comes out is wrong in a way no amount of "
                "testing the individual stages will reveal."),
            "wrong_answer": (
                "A decomposition with no feedback edge, in which the "
                "assignment sub-problem tests only that the room is free, "
                "producing a timetable with two sections in the same room "
                "and slot; or a claim that the filter sub-problem should "
                "also remove rooms whose equipment is already used, which is "
                "not knowable at filter time."),
        },
        verification={
            "solution_skeleton": [
                "multiply the room count by the section count to get the unfiltered search space",
                "multiply each section group by the number of rooms that satisfy its seating need",
                "subtract the feasible total from the unfiltered total to get the reduction",
                "name the sub-problems and state the data each consumes and produces",
                "identify the per-slot equipment resource as the constraint the filter cannot enforce",
                "state the triple the assignment sub-problem must test before committing",
            ],
            "method": ("pair counts computed directly from the stated room "
                       "and section tallies"),
            "assertions": [
                "approx(12*40, 480, 1e-9)",
                "approx(4*10, 40, 1e-9)",
                "approx((4+5)*15, 135, 1e-9)",
                "approx(12*15, 180, 1e-9)",
                "approx(4*10 + (4+5)*15 + 12*15, 355, 1e-9)",
                "approx(480 - (4*10 + (4+5)*15 + 12*15), 125, 1e-9)",
                "approx((480 - (4*10 + (4+5)*15 + 12*15))/480, 0.26041666, "
                "1e-8)",
                "approx(4+5+3, 12, 1e-9)",
                "approx(10+15+15, 40, 1e-9)",
                "approx(4*10 + (4+5)*15 + 12*15, 355, 1e-9)",
            ],
        },
    )


# --------------------------------------------------------------- item 2
def it_password_storage():
    """Hashing, salting and stretching: the attack cost arithmetic.
    Lever: binding_constraint -- the cost per guess is fixed by the hash
    function and the iteration count, not by the choice between hashing and
    encryption."""
    h = 2 ** 24
    salt = 2 ** 16
    users = 10000
    rate = 1e9
    stretch = 2 ** 14
    pre = h / rate
    salted = users * h / rate
    str_per = stretch / rate
    str_tot = users * h * stretch / rate
    assert pre == 0.016777216
    assert abs(salted - 167.77216) < 1e-9
    assert abs(str_tot - 2748779.06944) < 1e-6
    assert abs(str_tot / 86400 - 31.814572562962965) < 1e-9

    W, H = 470, 250
    svg = [L.svg_open(W, H,
                      "Two stored record layouts side by side. On the left, "
                      "the hashed and salted layout: a username field, a "
                      "16-bit salt field and a 128-bit digest field. On the "
                      "right, the encrypted layout: a username field and a "
                      "ciphertext field, with a key icon beneath it."),
           L.SVG_FONT]
    svg.append(L.text(118, 24, "hashed and salted", size=11.5, colour="#1e40af"))
    svg.append(L.text(352, 24, "encrypted", size=11.5, colour="#991b1b"))
    svg.append(L.rect(30, 40, 70, 30, fill="#eff6ff", stroke="#2563eb"))
    svg.append(L.text(65, 60, "username", size=10, colour="#1e40af"))
    svg.append(L.rect(104, 40, 60, 30, fill="#fefce8", stroke="#ca8a04"))
    svg.append(L.text(134, 60, "salt 16", size=10, colour="#854d0e"))
    svg.append(L.rect(168, 40, 96, 30, fill="#f0fdf4", stroke="#16a34a"))
    svg.append(L.text(216, 60, "digest 128", size=10, colour="#166534"))
    svg.append(L.rect(30, 96, 234, 34, fill="#f8fafc", stroke="#cbd5e1"))
    svg.append(L.text(147, 117, "one-way: no key, cannot be reversed", size=10,
                      colour="#475569"))
    svg.append(L.rect(264, 40, 70, 30, fill="#eff6ff", stroke="#2563eb"))
    svg.append(L.text(299, 60, "username", size=10, colour="#1e40af"))
    svg.append(L.rect(338, 40, 104, 30, fill="#fef2f2", stroke="#dc2626"))
    svg.append(L.text(390, 60, "ciphertext", size=10, colour="#991b1b"))
    svg.append(L.rect(264, 96, 178, 34, fill="#f8fafc", stroke="#cbd5e1"))
    svg.append(L.text(353, 117, "reversible with the key", size=10,
                      colour="#475569"))
    svg.append(L.line(30, 160, 454, 160, colour="#e2e8f0", w=1.0))
    svg.append(L.text(30, 184, "attack cost, one user, dictionary of "
                      "2 to the 24 candidates:", size=10.5, colour="#334155",
                      anchor="start"))
    svg.append(L.text(30, 206, "plain digest 0.017 s", size=10.5,
                      colour="#b91c1c", anchor="start"))
    svg.append(L.text(150, 206, "salted 2 to the 16 times more", size=10.5,
                      colour="#a16207", anchor="start"))
    svg.append(L.text(320, 206, "salted and stretched 275 s", size=10.5,
                      colour="#166534", anchor="start"))
    svg.append(L.text(30, 232, "attack cost, all 10000 users, salted and "
                      "stretched: 31.8 days at 10 to the 9 hashes per "
                      "second", size=10.5, colour="#334155", anchor="start"))
    svg.append(L.close())
    fig = figures("svg", "".join(svg),
                  "The two candidate record layouts and the attack cost of "
                  "each. Salting multiplies the work by the size of the salt "
                  "space and stretching multiplies it again by the iteration "
                  "count; neither has any effect if the stored value is "
                  "reversible.")

    return build(
        id="CS-A2.4-901",
        subject="Computer Science HL",
        paper="P2",
        technology="not allowed",
        question_type="extended_response",
        syllabus_ref=("A2.4 Network security (the need for secure storage of "
                      "credentials, hashing, salting and key stretching, and "
                      "the limits of reversible encryption for passwords)"),
        topic=CS_TOPIC["A"],
        subtopic=("The attack cost of a stolen credential file under hashing, "
                  "salting and key stretching, and why reversible encryption "
                  "of passwords fails a requirement that hashing meets"),
        marks=16,
        difficulty=5,
        command_terms=["Determine", "Explain", "Construct", "Examine"],
        tags=["password storage", "hashing", "salt", "key stretching",
              "dictionary attack", "rainbow table", "encryption"],
        figure=fig,
        challenge_mechanism=(
            "The item looks like a definitions question and is an arithmetic "
            "one. Each defence multiplies the attacker's work by a factor "
            "that is stated in the specification, and the factors compose "
            "multiplicatively, so the candidate has to keep three numbers "
            "straight at once. The final part then removes the arithmetic "
            "and asks a question the numbers cannot answer: encryption is "
            "fast in both directions, so its cost to the defender is the "
            "same as its cost to the attacker, and no choice of key length "
            "changes that asymmetry. A candidate who has done the arithmetic "
            "correctly but has not seen the asymmetry will still get the "
            "last part wrong."),
        question=(
            "A web service stores a credential file for its users. An "
            "attacker has obtained a copy of the file and nothing else. The "
            "file contains 10000 records.\n\n"
            "The service is considering two designs.\n\n"
            "**Design H.** For each user, generate a random 16-bit salt, "
            "compute $H(\\text{salt} \\parallel \\text{password})$ where $H$ "
            "is a hash function producing a 128-bit digest, and store the "
            "username, the salt and the digest.\n\n"
            "**Design E.** Encrypt each password with a symmetric cipher "
            "under a key held by the server, and store the username and the "
            "ciphertext.\n\n"
            "The attacker's dictionary contains $2^{24}$ candidate "
            "passwords, and the attacker can evaluate $H$, or the cipher, "
            "$10^{9}$ times per second. The figure shows the two record "
            "layouts and the resulting attack costs.\n\n"
            "The service is also considering a key-stretching variant of "
            "Design H in which $H$ is applied $2^{14}$ times in a chain "
            "rather than once."),
        parts=[
            {"label": "a", "marks": 3, "command_term": "Determine",
             "text": ("Under Design H with no salt, determine the time the "
                      "attacker needs to test the whole dictionary against "
                      "one user's digest, and the time needed to test it "
                      "against all 10000 users.")},
            {"label": "b", "marks": 4, "command_term": "Determine",
             "text": ("Under Design H with the 16-bit salt, determine the "
                      "total number of evaluations of $H$ the attacker must "
                      "perform to test the dictionary against every user, "
                      "and the time this takes. Explain why the salt "
                      "changes the total by this factor and not by "
                      "$2^{128}$.")},
            {"label": "c", "marks": 4, "command_term": "Determine",
             "text": ("Under the key-stretching variant, determine the time "
                      "to test the dictionary against one user and against "
                      "all users, and express the latter in days.")},
            {"label": "d", "marks": 3, "command_term": "Explain",
             "text": ("Explain why Design E offers the defender no "
                      "equivalent of the salt, and state what the attacker "
                      "gains from a single compromise of the server's key.")},
            {"label": "e", "marks": 2, "command_term": "Examine",
             "text": ("Examine the claim that Design E is secure provided "
                      "the key is long enough, and state the property of "
                      "the stored value that the requirement actually "
                      "depends on.")},
        ],
        answer=(
            "**Part (a).** Testing $2^{24}$ candidates against one digest "
            "needs $2^{24} = 16777216$ evaluations **(M1)**, which at "
            "$10^{9}$ per second takes\n\n"
            "$$t = \\frac{2^{24}}{10^{9}} = 0.0168\\,\\text{s} "
            "\\quad\\text{(A1)}.$$\n\n"
            "With no salt the same table of digests serves every user, so "
            "the whole file costs the same $0.0168$ seconds to test, not "
            "10000 times more **(M1)(A1)**.\n\n"
            "**Part (b).** With a 16-bit salt the attacker cannot reuse a "
            "computed digest across users, so each user requires the full "
            "dictionary to be re-evaluated. The total is\n\n"
            "$$N = 10000 \\times 2^{24} = 1.678 \\times 10^{11} "
            "\\quad\\text{(M1)}$$\n\n"
            "and the time is\n\n"
            "$$t = \\frac{1.678 \\times 10^{11}}{10^{9}} = "
            "167.8\\,\\text{s} \\quad\\text{(M1)(A1)}.$$\n\n"
            "The factor is $2^{16} = 65536$, the size of the salt space, "
            "because the attacker must build one table per distinct salt "
            "value and there are $2^{16}$ of them **(A1)**. The digest width "
            "of 128 bits does not enter, because a dictionary attack does "
            "not search the digest space; it searches the password space "
            "and compares digests **(A1)**.\n\n"
            "**Part (c).** Stretching multiplies the work per candidate by "
            "$2^{14} = 16384$, so one user costs\n\n"
            "$$t = 2^{24} \\times 2^{14} / 10^{9} = "
            "2^{38}/10^{9} = 274.9\\,\\text{s} \\quad\\text{(M1)(A1)}.$$\n\n"
            "All users cost $10000$ times that,\n\n"
            "$$t = 274.9 \\times 10^{4} = 2.749 \\times 10^{6}\\,\\text{s} "
            "= 31.8\\,\\text{days} \\quad\\text{(M1)(A1)}.$$\n\n"
            "**Part (d).** Encryption is reversible, so the stored value "
            "carries no work factor that the defender can raise: the cost of "
            "decrypting one password is the same as the cost of decrypting "
            "all of them, and the defender's own login path pays that cost "
            "on every attempt **(M1)**. A salt does not help because the "
            "attacker who holds the key decrypts each record directly and "
            "never has to guess **(A1)**. A single compromise of the "
            "server's key therefore yields every password in the file at "
            "once, in clear, with no search at all **(A1)**.\n\n"
            "**Part (e).** The claim is false, and key length is not the "
            "quantity that decides it. What matters is that the stored value "
            "be one-way, so that recovering a password requires a search "
            "whose cost the defender can raise independently of the "
            "attacker's hardware **(M1)**. Encryption is two-way, so every "
            "bit of key length raises the defender's cost and the attacker's "
            "cost together, and the attacker who obtains the key bypasses "
            "both **(A1)**.\n\n"
            "The figures also make the asymmetry between the two "
            "designs concrete. Under Design H the defender chooses "
            "the work factor, so the defender can raise the cost to "
            "the attacker by a factor of the defender choosing, "
            "without changing the login path by more than a few "
            "milliseconds. Under Design E no such choice exists, "
            "because the defender must be able to decrypt quickly in "
            "order to authenticate at all. The cost to the attacker "
            "and the cost to the defender are then the same number, "
            "and the defender cannot move either of them.\n\n"
            "A second asymmetry is worth naming. Under Design H the "
            "defender can change the work factor after a breach, by "
            "rehashing the whole file with a larger iteration count, "
            "and the cost of doing so is a one-off batch job. Under "
            "Design E the corresponding response to a breach is to "
            "assume the key is lost, rotate it, and re-encrypt, which "
            "does nothing at all about the passwords that were "
            "already exposed. The ability to raise a cost retroactively "
            "is a consequence of the stored value being one-way, and "
            "it is the property that makes a stolen file a recoverable "
            "incident rather than a total loss."),
        markscheme_notes=(
            "**(a)** (M1) for $2^{24}$; (A1) for $0.0168$ s; (M1)(A1) for the "
            "observation that the unsalted table is shared. The final mark "
            "is the one most often lost: award it only to a candidate who "
            "says the whole file costs the same time, not $168$ seconds.\n\n"
            "**(b)** (M1) for $1.678 \\times 10^{11}$; (M1) for the division; "
            "(A1) for $167.8$ s; (A1) for the factor $2^{16}$; (A1) for the "
            "explanation that the digest width is irrelevant to a dictionary "
            "attack. Accept $2.79$ minutes.\n\n"
            "**(c)** (M1) for $2^{38}$ or for multiplying by $16384$; (A1) "
            "for $274.9$ s; (M1) for multiplying by the user count; (A1) for "
            "$31.8$ days. Accept $2.75 \\times 10^{6}$ s.\n\n"
            "**(d)** (M1) for the absence of a work factor, or for the "
            "symmetric cost of decryption; (A1) for the salt being useless "
            "once the key is known; (A1) for the single compromise yielding "
            "every password.\n\n"
            "**(e)** (M1) for rejecting the claim; (A1) for naming "
            "one-wayness, or an adjustable work factor, as the property the "
            "requirement depends on. Do not award marks for an answer that "
            "merely recommends a longer key.\n\n"
            "Throughout, accept answers in seconds, minutes or days provided the unit is stated and the magnitude is right, and accept $2^{38}$ written as $2.75 \\times 10^{11}$. The commonest slip is to report the per-user time for the whole file, or the whole-file time for one user; award follow-through on the later parts when the two have been confused. Do not require a discussion of memory-hard functions, but reward a candidate who notes that a general-purpose hash is fast by design and that this is precisely what makes it unsuitable here."),
        explanation=(
            "The three defences are multiplicative and they act on different "
            "parts of the attack. A dictionary attack searches the password "
            "space, so its cost is the size of the dictionary times the "
            "number of targets. The digest width does not appear in that "
            "product at all, which is the single most common misunderstanding "
            "in this area: a 128-bit digest does not make a password harder "
            "to guess, it only makes two different passwords less likely to "
            "share a digest.\n\n"
            "Salting attacks the reuse. Without a salt, one table of digests "
            "answers every user in the file, so the marginal cost of the "
            "second user and of the ten-thousandth is zero. That is what "
            "makes rainbow tables economical: the table is built once and "
            "consulted forever. A 16-bit salt forces the attacker to build "
            "one table per salt value, and since the salt is stored alongside "
            "the digest the attacker knows which table to build for which "
            "user. The work multiplies by the size of the salt space, "
            "$2^{16}$, which is why the total is $167.8$ seconds rather than "
            "$0.0168$.\n\n"
            "Stretching attacks the per-guess cost. Applying the hash "
            "$2^{14}$ times in a chain makes each candidate password cost "
            "$16384$ evaluations instead of one, and the attacker pays that "
            "on every guess. The defender pays it once per login, which is a "
            "cost the service can afford and the attacker cannot, and that "
            "asymmetry is the whole point. Combining the two gives "
            "$2^{24} \\times 2^{14} \\times 10^{4} / 10^{9} = 31.8$ days for "
            "the whole file, and the same construction with a modern "
            "memory-hard function and a larger iteration count is what "
            "production systems use.\n\n"
            "The reason encryption fails is not that the cipher is weak but "
            "that it is reversible. A reversible stored value has no work "
            "factor the defender can raise: decryption is as cheap for the "
            "attacker as it is for the server, and the server's own login "
            "path pays that cost on every attempt, which puts a hard ceiling "
            "on how expensive the defender is willing to make it. Worse, "
            "reversibility concentrates the risk. A stolen hashed file "
            "reveals passwords only by search, one at a time, at a cost the "
            "defender chose. A stolen encrypted file reveals all of them "
            "instantly the moment the key leaks, and the key must be "
            "available to the server in usable form at all times. The "
            "requirement is one-wayness, and no key length supplies it."),
        provenance=prov(
            "original",
            "none",
            "Not adapted from any source. The cost model is the standard "
            "treatment of salting and stretching; the figures and the "
            "comparison against reversible encryption are written for this "
            "item."),
        difficulty_evidence={
            "lever_type": "binding_constraint",
            "naive_path": (
                "Recall that salting defeats rainbow tables and stretching "
                "slows down brute force, state both in prose, and multiply "
                "the dictionary size by the number of users to get the "
                "attack cost, without distinguishing the unsalted case from "
                "the salted one."),
            "failure_point": (
                "The cost of a dictionary attack is the dictionary size "
                "times the number of targets times the per-guess cost, and "
                "the salt enters only the first of those. A candidate who "
                "multiplies by $2^{128}$, or who assumes the 128-bit digest "
                "widens the search, will report an attack time that is "
                "wrong by tens of orders of magnitude and will then have no "
                "way to explain why a 128-bit digest is not enough."),
            "wrong_answer": (
                "An attack time of $168$ seconds for the unsalted file, from "
                "multiplying by the user count when the table is shared; or "
                "an attack time involving $2^{128}$, from treating the "
                "digest space as the search space; or a claim that a longer "
                "cipher key makes Design E safe, which leaves the "
                "reversibility untouched."),
        },
        verification={
            "solution_skeleton": [
                "evaluate the dictionary size and divide by the hash rate for one user",
                "state that the unsalted digest table is shared by every user in the file",
                "multiply by the user count and by the salt space size for the salted total",
                "multiply by the iteration count for the stretched variant and convert to days",
                "explain that encryption is reversible so it offers no work factor to raise",
                "evaluate the claim about key length and name the property the requirement needs",
            ],
            "method": ("powers of two evaluated exactly, then divided by the "
                       "stated hash rate"),
            "assertions": [
                "approx(2**24, 16777216, 1e-9)",
                "approx(2**16, 65536, 1e-9)",
                "approx(2**14, 16384, 1e-9)",
                "approx(2**38, 274877906944, 1e-3)",
                "approx(2**24/1e9, 0.016777216, 1e-15)",
                "approx(10000*2**24, 167772160000, 1e-3)",
                "approx(10000*2**24/1e9, 167.77216, 1e-9)",
                "approx(2**24*2**14/1e9, 274.877906944, 1e-9)",
                "approx(10000*2**24*2**14/1e9, 2748779.06944, 1e-6)",
                "approx(10000*2**24*2**14/1e9/86400, 31.814572562962965, "
                "1e-9)",
                "approx(10000*2**24*2**14/1e9/86400/365, 0.08716, 1e-4)",
                "approx(2**128 > 10**30, True, 1e-9)",
            ],
        },
    )
