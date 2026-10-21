# IB Challenge Bank

A small, hard, **original** question bank for four IB subjects, pinned to the guides a **May 2028**
candidate actually sits. It is the deliberate opposite of the 17,439-question retrieval bank: instead of
covering everything shallowly, it covers the highest-value nodes with items that are difficult by
design and provably not copied.

**Line-up:** Mathematics AA HL · Physics HL · Computer Science HL · Business Management SL.

- Full design rationale and cohort pinning: [`PLAN.md`](PLAN.md)
- The authoring contract every item must satisfy: [`STANDARD.md`](STANDARD.md)

---

## Current state

| Subject | Guide in force | Questions | Nodes covered |
|---|---|---:|---:|
| Math AA HL | 2021 (runs to Nov 2028) | 195 | 83 / 83 (100%) |
| Physics HL | 2025 | 169 | 24 / 24 (100%) |
| Computer Science HL | 2027 (new Theme A/B) | 107 | 25 / 25 (100%) |
| Business Management SL | 2024 | 39 | 34 / 34 (100%) |
| **Total** | | **510** | **166 / 166 (100%)** |

**Every priority-1 ("must-cover") and priority-2 ("should-cover") node is done** — Maths 32/32 + 51/51,
Physics 24/24, CS 25/25, BM 26/26 + 8/8 Toolkit. The bank covers **all 166 syllabus nodes** across the
four subjects; the only remaining work is the optional priority-3 ("stretch") tail.

All 510 items are difficulty 3–5 (**5 at difficulty 3, 282 at difficulty 4, 223 at
difficulty 5**) and pass `validate.py`
with **0 failures**. The originality gate is clean: **0 items above threshold**, highest external score
0.132, highest internal score 0.126 and highest approach score 0.414 (limits 0.35 / 0.25 / 0.50). The
external maximum is `MATH-AHL4.12-951`, a Batch 46 normal-distribution item whose nearest neighbour in
the 20,266-question corpus is another two-tailed normal question — the same topic, a different
distribution, a different ratio and a different answer. The internal maximum is `MATH-AHL3.15-801` and
the approach maximum `PHYS-E.4-001`; both sit far enough inside the limit that the gate does not need
to adjudicate them. **The external half of the scan ran clean on 2026-10-21** across all 510 items: the
20,266-question corpus DB opened read-only in this workspace, every item carries a real
`nearest_bank_id` and `nearest_bank_label` from it, and no item is recorded `external_corpus: skipped`.

Every item carries a `verification.assertions` list — **6302 machine-checked assertions** in total — so
the arithmetic in every answer is re-derived by the validator on each run, not merely asserted by the
author. **266 items are figure-bearing (52.2%)**, with the figure inlined into `question.figure` so a page
renders identically on `file://` and over HTTP.

**The figures are hand-drawn, and the gate enforces it.** 260 of the 266 are raw SVG, two are
`<table>` blocks and four are `<pre>` code blocks, all of them emitted by a plain-Python string builder — some in
`tools/make_figures.py`, which writes the named set in
`data/_figures.json`, and the rest inline in the batch generator that authored the item — with no
charting library, no plotting package and no image model anywhere in the chain. That is not a style
preference: `validate.py` rejects the fingerprints of all of them
(`<canvas`, `plotly`, `matplotlib`, `chart.js`, `highcharts`, `echarts`, `vega`, `bokeh`, `data:image/`),
so an item cannot smuggle in a generated or rasterised picture. The newest figures go further and sample
their own curve from the same expression the markscheme integrates, so the picture and the answer cannot
drift apart: Batch 23's two unbounded tails are plotted from `1/x**2` and `1/sqrt(x)`, the very
integrands whose antiderivatives the answer evaluates.
Coverage is tracked as a **ratchet**: `difficulty_audit.py` holds a bank-wide floor
(`FIGURE_COVERAGE_FLOOR`, now **0.51**) that may rise but may never fall, so a later batch cannot add
text-only items and let the share sag back. Batch 26 raised it from 0.25 to 0.27; Batch 27 to 0.28;
Batch 28 to 0.29, because all five of its items carry a hand-authored figure, which moved coverage to
94/320 = 29.4%; Batch 29 to **0.30**, because four of its five do, which moved coverage to
98/325 = 30.2%; Batch 30 to **0.31**, because **all six** of its items do, which moved coverage to
104/331 = 31.4%; Batch 31 to **0.32**, because **all six** of its items do again, which moved coverageto 110/337 = 32.6%; and Batch 42 to **0.44**, because four of its eight do, which moved coverage to
192/435 = 44.1%. The 0.32 value then stood while coverage climbed to 43.8% over the next ten waves, which
left the floor so far below the bank that a wave carrying **no** figure at all would still have cleared it
— 188/435 = 43.2% against a floor of 32%. A ratchet that cannot be tripped is not a ratchet, so it was
reset to the measured share: 192/435 = 44.1% passes, and an eight-item wave with no figures at all
(192/443 = 43.34%) now fails. Batch 43 (2026-10-11) moved coverage to **211/454 = 46.5%** with all four
of its items carrying a figure, and the ratchet was re-set deliberately *below* the measured share at
**0.40** — a value below anything the ratchet could enforce: a sixteen-item figure-free wave moves
coverage to 211/470 = 44.9%, still above a 40% floor, so no wave of a realistic size could trip it
(at 0.46 the floor would once more have been untrippable in practice, since a four-item figure-free
wave moves coverage to 211/458 = 46.1%, still above). Batch 47 (2026-10-21) restored the intended
property: coverage **266/510 = 52.2%** with all twelve of its items carrying a figure, and the floor
at **0.51** — just below the measured share, so a sixteen-item figure-free wave (266/526 = 50.6%)
fails while a four-item one (266/514 = 51.8%) still passes.
 Batches 27 and 28 were both aimed by reading the per-subject column
rather than the gap line, which never prints because no subject is below target. Batch 28 went further
and chose its five items by **paper structure**: CS P1 Section A carries 56 of that paper's 80 marks, but
it held only 12 of the bank's 44 CS P1 items, and five Theme A nodes — A1.4, A2.4, A3.3, A3.4 and A4.4 —
had no Section A item at all. Batch 28 fills exactly those five, taking Section A to **17 of 49**, the
number of Theme A nodes represented in Section A from 7 to 12, and CS's figure share from 43% to **48%**.
Batch 29 read the same column one level down and found the **component** rather than the subject: Physics
P1A held 14 MCQ clusters carrying 70 of the bank's 1131 Physics marks — 6% — and only **one** of those 14
carried a figure, so the most graphic component of the real paper was the least graphic in the bank. It
adds five five-mark clusters on the five Physics nodes that had no P1A item at all (A.3, B.3, C.1, C.4,
E.3), taking P1A from 14 clusters to 19 and the MCQ figure share from **1/14 to 5/19**. Batch 30 applied
the same test to Maths and found the sharpest version of it yet: **Section A is about half the marks of
both Paper 1 and Paper 2**, but the bank held only **5% of P1's marks and 6% of P2's** there, so Maths was
a bank of extended-response questions almost end to end. Its six items are short-response Section A
questions on nodes that had no figure, taking P1 Section A from 7 items to 10 (5% → 7% of P1's marks) and
P2 Section A from 2 to 5 (6% → 9%), and Maths's figure share from **18% to 22%**.
Batch 42 went back to the same column a third time and found the gap one level below the section:
**Topic 1 "Number and algebra" held no Section A item at all** — its 32 items sat on P1 Section B (13),
P3 (11), P2 Section B (5) and three unlabelled — and two of its nodes, 1.3 (geometric sequences and
series) and 1.5 (laws of exponents), had no item anywhere in the bank, although `coverage.py` read 100%
because other items mention them in passing. Its eight items are six-mark Section A questions on Topic 1,
four on P1 A and four on P2 A, taking P1 Section A from 10 items / 65 marks to **14 / 89** (6.0% → 8.1%
of P1's marks) and P2 Section A from 5 / 49 to **9 / 73** (6.0% → 8.6%). They are sourced from 高考 (4),
竞赛 (2) and A-Level (2), and they carry eight distinct difficulty levers.
The per-subject companion
(`FIGURE_SUBJECT_TARGET = 0.15`) is *reported* rather than enforced, and no subject prints a gap:
**CS 62%, Physics 55%, Maths 37%, BM 21%** — now **CS 68%, Physics 61%, Maths 42%, BM 21%**.

Batch 43 (2026-10-11) aimed by the headline README brief itself: **CS P1 Section A held only 21 items
while the guide gives that section 56 of the paper's 80 marks.** Its four items are 12–18-mark
extended-response questions on Theme A nodes measured by their Section-A representation — A1.1 (two
items, 2 → 4), A1.2 and A3.3 (1 → 2 each) — with the A3.3 one carrying the post-standard evidence on
the concurrent-update problem, not the case-study variant Section B would demand. All four figures
are load-bearing: the file carries a Hash-Table-before-insertion chain diagram, a multiway-tree
capacity ladder, a two-session interleaving timeline, and a per-step drift plot produced from the
same IEEE-754 loop the answer runs.

**Batch 46 (2026-10-20) aimed by the node table, not the topic list.** The brief was to write at
difficulty 4 on the thinnest and busiest nodes while the difficulty-5 labels are audited rather than
protected, and to keep the figure share above the ratchet. Twelve items, four per subject. **Maths:**
`MATH-AHL1.14-951` (a quartic with real coefficients whose roots are forced onto one conjugate pair by a
single coefficient, P1 §B, `non_obvious_tool`), `MATH-AHL1.16-951` (a system that is linear in the
parameter but quadratic in the unknowns, P2 §B, `exceptional_parameter`), `MATH-AHL3.1-951` (the Apollonius
sphere of a right tetrahedron, P1 §B, `non_obvious_tool`) and `MATH-AHL4.12-951` (a two-tailed normal
question whose answer is the symmetry of the two tails, P2 §B, `decoy_technique`). **Physics:**
`PHYS-E.1-951` (nuclear radius, density and the Coulomb turning point, which lands 34.4 fm outside the
surface so the strong force never enters the calculation), `PHYS-E.5-951` (the solar mass ledger, where the
naive `M/ṁ` lifetime exceeds the age of the universe by 1.07 × 10³), `PHYS-B.1-951` (a composite wall whose
four resistances are in series, where the arithmetic mean of the two conductivities overstates the heat
loss by 4.39) and `PHYS-C.1-951` (a pendulum and a spring carried to the Moon and then released into free
fall, where the two periods move in opposite directions at each step). **CS:** `CS-A2.1-951` (the
bandwidth-delay product against a 64 KiB window), `CS-A4.1-951` (the cost-optimal training-set size, where
the accuracy break-even at n = 240 and the cost optimum at n = 1314.5 are different numbers and the cost
curve is U-shaped with two roots), `CS-B2.5-951` (a UTF-8 byte order mark that silently renames the first
`DictReader` key, so a program that raises nothing prints 0.0 against a true total of 687.50) and
`CS-A3.4-951` (a denormalised warehouse whose 1.5 GB fact table grows to 2.2 GB and whose rewrite cost is
repaid only above 6.4 × 10⁶ rows). All twelve carry a hand-authored figure and all twelve are recorded
`original`; the highest external similarity in the wave is 0.132, against a limit of 0.35.

**Batch 47 (2026-10-22) aimed at the component table, one level below the section.** Physics Paper 2
carried 126 items against 18 on Paper 1 Section B, so seven HL nodes — D.1, D.2, D.4, B.1, B.3, A.5, C.5 —
had four to six items on the component that never asks for data and exactly one on the component that
does; all four of the wave's Physics items are Paper 1 Section B `data_based` questions on four of those
nodes, and the missing one, B.3, was closed by a two-regime gas question whose switch-over temperature
is derived rather than given. Maths Paper 1 Section A held 16 items against 66 on Paper 1 Section B, and
four AHL nodes — 4.8, 5.8, 3.15, 2.13 — had no short-response item at all; the wave writes one 6-mark
Section A item on 4.8 and 5.8, and one 15-mark Section B item on 3.15 and 2.13. CS Paper 1 Section A
held 31 items but four Theme A nodes — A1.4, A2.4, A3.1, A4.3 — carried a single one each; the wave
doubles all four. Twelve items, four per subject, all twelve figure-bearing, all twelve recorded
`original`, and the highest external similarity in the wave is 0.088. The two hardest are `CS-A2.4-955`,
where a credential-store migration left the legacy PBKDF2 verifier live for 38% of a 4.2-million-account
base so the quoted "17,300 years to exhaust" describes only the 62% that were rehashed, and
`CS-A4.3-955`, where the unconstrained bias-variance optimum wants 8,000 labelled examples against a
pool of 4,000, so the achievable optimum is the corner at 87.33 rather than the reported 54.0.

**A figure that cannot be read is not a figure.** The 2026-10-08 pass stopped trusting that the markup
looked fine and rendered every `<svg>` in the bank through headless Chrome instead, measuring each label's
box. `tools/figure_geometry_probe.py` is the measurement: it pins each figure to its own viewBox — the tags
carry no `width`/`height`, so a browser would otherwise fall back to 300×150 and fold that scale into
`getCTM()` — and maps each `<text>`'s four `getBBox()` corners through `getCTM()`, so a `rotate(-90 …)`
axis title is measured where it is drawn rather than lying on its side. `tools/figure_readability_scan.py`
reports six fault classes over that measurement, and all six now read **0 across the 186 svg figures**
(they stood at 94 stroke-throughs, 29 labels off-canvas, 10 on a dark fill, 3 below 9 px and 60 literal
`$…$` labels). Clearing them took a white halo behind every label (`paint-order="stroke"`, 2200 labels in
185 figures, so a gridline no longer cuts a glyph in half), the conversion of the 60 `$…$` labels to plain
text, **22** grown viewBoxes and **28** hand-placed labels. Two of the defects were arithmetic rather than
cosmetic: CS-P2B-003's eleven interleaved x-tick labels were a linear axis under `2^k` data — rebuilt on
log2, which also corrected every bar's height — and MATH-AHL4.13-801's viewBox stopped at y=262 while its
third legend box and red bar both ran to y=268, so six pixels of each were clipped. The screen was wrong
before the figures were: `getBBox()` returns the font's ascent-to-descent box rather than the ink, so two
lines of one stacked caption registered as a collision, and it took `MIN_CROSS = 2.5` plus
`LABEL_SLACK = 3.0` to remove eight false reports without touching a figure.

**Sourcing is recorded, not claimed.** 173 items are drawn from other syllabuses — 高考 30, 强基 6, 竞赛 4,
A-Level 64, Further Maths 20, AP 30, 新加坡 A-Level 4, four from IB itself, and eleven recorded as `other` — and each names
`provenance.resource_origin` and
`provenance.adaptation`.
Adaptation means at least two of context, structure, given-vs-asked and reasoning chain change, so the
difficulty is carried by the rewrite rather than borrowed from a harder syllabus's content.

### The difficulty label is measured, not declared

From 2026-09-13 every item must **earn** its difficulty label with a `difficulty_evidence` block naming
the lever, the first move a prepared student makes, the exact step where that move breaks, and the wrong
answer it yields instead. `tools/difficulty_audit.py` then checks the claims *together* — the thing
`validate.py` structurally cannot see.

What the audit reports today:

| | now | at the 2026-09-13 baseline |
|---|---|---|
| items with evidence for the label | **425 / 510** | 0 / 172 |
| difficulty 5 with no evidence | **0** | 79 |
| labels the evidence does not permit | **0** | — |
| items claiming difficulty 5 | 44% | 46% |
| items claiming difficulty 3 | **1%** | 0% |

The evidence row is now the story, and it is the intended one. What changed on 2026-09-13 is not the
distribution but the fact that the bank now *states its backlog as a number* instead of passing every
per-item rule while telling the student nothing. Evidence was then backfilled subject by subject, by
reading each item — **never mass-generated**, which would reproduce the exact defect. The whole
difficulty-5 backlog has since been cleared: **no item in the bank claims difficulty 5 without
evidence.** 85 items still carry no `difficulty_evidence` at all, but every one of them is a
difficulty-4 claim, so the audit reports them as a backlog rather than as an unbacked
top-tier label.

**Clearing it was not a transcription exercise.** The 79 items were read one at a time, and reading them
produced five label corrections in the direction §4.7 asks for — down, never up:

| item | was | now | why the evidence does not permit 5 |
|---|---:|---:|---|
| `MATH-P3-010` | 5 | 4 | the heaviest part is the first (`5, 4, 4, 3`), so the arc test scores 0 and the item tops out at 7/9 |
| `MATH-AHL5.9-001` | 5 | 4 | a single clean idea — split the journey at the rest times — rather than a complete defeat |
| `MATH-AHL5.10-001` | 5 | 3 | the author's own note gives the trap as a sign slip on the cosine term; a slip is not a lever (§5.2) |
| `MATH-AHL5.11-001` | 5 | 4 | a single clean idea — establish which curve is on top — and a flat four-part arc |
| `PHYS-E.2-101` | 5 | 4 | the mechanism names units rather than an idea: *"a student who knows the physics but loses the unit loses the mark"* |

Five corrections in total, all downwards, out of 79 items read — and the remaining 74 kept their label
because the mechanism named something the candidate has to *notice, reject or invert* rather than merely
get right. `labels the evidence does not permit` stayed at **0** throughout, which is the check that
would have caught a correction that went the wrong way.

**The 3–5 range is now in use.** R2 — *"no item claims difficulty 3 — the 3-5 scale has collapsed to two
points"* — was the last calibration debt, and it is paid: **five** items now claim difficulty 3 — Maths
(`MATH-AHL2.15-201` and, from the backlog pass, `MATH-AHL5.10-001`), CS (`CS-B2.2-201`), BM
(`BM-4.1-201`) and, since Batch 22b, Physics (`PHYS-A.3-201`). The audit prints `calibration OK` and `--check --strict`, which fails on a debt as well
as on a regression, exits 0 for the first time. **Physics's single difficulty-3 item is worth a note**,
because the batch that recorded the gap also argued it should stay open: *"every Physics node whose
natural idea is a single clean lever — orbital energy in D.1, the two-stage Doppler shift in C.5, the end
correction in C.4, the massive-pulley tensions in A.2/A.4, the Carnot comparison in B.4 — already carries
an item that uses it, so a Physics difficulty-3 item needs a new design rather than a slot filled."* The
item that closed it is on **A.3**, a node with no such incumbent, and it is a genuinely single-lever
question rather than a relabelled hard one — which is the distinction the earlier note was protecting.

**The rubric score is a documentation gate, not a difficulty meter, and this is worth knowing before
trying.** Measured across all 425 evidenced items: **405 score 9/9**, 19 score 8/9 and one scores 7/9 —
and 8 of 9 is already enough for the top label, so a score below 9 is not by itself a demotion. What the
score tests is whether the three evidence statements are present, long enough and mutually distinct, and
whether the arc and assertion-density tests hold; it does not measure how many *ideas* an item contains.
So a 9/9 item may honestly declare 3, and the five difficulty-3 items do. The only alternative would be
to hollow out an evidence field to drag the score down to 4–6, which would make the claim *less*
falsifiable, and §2.2 exists precisely to stop that. A difficulty-3 claim therefore rests on §2.3's own
test — "a single clean lever rather than a complete defeat" — and is written so that once the candidate
has seen the lever the rest is routine.

The Physics difficulty-5 share was the other breach, and it has been paid down the intended way — add d4
items rather than relabel earned d5 items. It stood at **62% at the baseline**, rose to **63%** in Batch
13 when two Physics items shipped at difficulty 5, fell to **61%** in Batch 14 when both new Physics
items were written at difficulty 4 with heavier `Show that` scaffolding, fell again to **56%** in Batch
15, and reached **49%** in Batch 17 when all eight new Physics items were designed at difficulty 4 from
the outset. **Physics HL is now inside the 50% cap and the debt is cleared**, and Batch 19's four Physics
items were again all written at difficulty 4, taking it down again to **46%**. The paydown was therefore
worked off rather than relabelled, and with Physics inside the cap the self-imposed rule lapsed: **Batch
20 adds two Physics items at difficulty 5 and two at difficulty 4, taking the share to 47%**, still
inside the cap and still below the 62% baseline. Batches 22 and 22b then added nine Physics items — six at
difficulty 4 and three at difficulty 5 — landing at **44%**; Batch 23 then added four Physics items, all at difficulty 4, for **45%**. The backlog pass then moved one further Physics item — `PHYS-E.2-101`, a photoelectric MCQ cluster whose own mechanism names units rather than an idea — from 5 down to 4, taking the share to **44%**. Batch 26 then added two Physics items — one at difficulty
5 and one at difficulty 4, both on the E.2 strand — leaving the share at
**44%**, unchanged to the nearest point because the batch added d4 and d5 in step. Batches 42 to 46 then
added a further twenty-four Physics items — twenty at difficulty 4 and four at difficulty 5 — and Batch
47's four are all difficulty 4, which leaves the share at **78 / 169 = 46%**, still inside the cap and
still below the 62% baseline. The calibration gate is checked against
the baseline on
every run, so a share that rose past 49% would stop the pipeline rather than pass quietly.

Batch 15 also closed the last gap in the lever taxonomy: **all 13 lever types are in use**, and the
largest single share is **12.2%** of evidenced items (`binding_constraint` and
`non_governing_variable`, 52 of 425 each), so the bank is
no longer one trick in different clothes. That share barely moved while the evidenced set grew from
**38 items to 425** — it was 18% of those 38, measured at the Batch 15 commit — which is the useful
reading: the backfill was spread across the taxonomy rather than concentrated in the levers that were
already busy. Batch 28 used five distinct levers (`derived_limit`, `wrong_design_cost`,
`seeded_anomaly`, `partial_cancellation`, `implicit_dependence`), one per item, so no share moved by
more than a point. Batch 29 used five more, again one per item, and took `variable_swap` — the thinnest
lever in the bank, at 5 items before the wave — to 6; here too no share moved by more than a point either
way. Batches 28 and 29 added no Maths items, and Batch 28 added no Physics items, so the Physics share
above is unchanged at 44%: Batch 29's three difficulty-4 and two difficulty-5 Physics items leave it
where it was. Batch 30 used six more, again one per item (`exceptional_parameter`, `aggregate_recovery`,
`decoy_technique`, `non_obvious_tool`, `non_governing_variable`, `implicit_dependence`), and its six
difficulty-5 Maths items moved the Maths share by three points, from 45% to 48% — still inside the 50%
cap, which the audit checks on every run, but the closest any subject has come to it.

`tools/prove_difficulty_gates.py` guards the gates themselves: it injects one defect at a time — an
invented `lever_type`, a `wrong_answer` that restates `naive_path`, a difficulty 5 with no evidence — and
fails if any of them gets through.

---

## Layout

```
challenge-bank/
  PLAN.md                   design document: scope, cohort pinning, sources, milestones
  STANDARD.md               the authoring contract (quality, length, format, pipeline)
  README.md                 this file — build + contribution notes
  build.py                  the only build script: data/*.json -> site/ and export/
  data/
    _TEMPLATE.json          the JSON skeleton (ignored by the tools: leading underscore)
    math-aa-hl/*.json       one file per batch, plus topic-specific single-item files
    physics-hl/*.json
    computer-science-hl/*.json
    business-management-sl/*.json
  tools/
    validate.py             the quality gate (difficulty, marks, parts, lengths, assertions)
    difficulty_audit.py     the calibration gate: does the label discriminate, and is it earned?
    prove_difficulty_gates.py  regression test for the gates themselves
    similarity_check.py     the originality gate (20,266-item corpus + all internal pairs)
    coverage.py             the gap list that the next batch is drawn from
    fix_json.py             repairs stray backslashes and HTML entities
    ship.py                 runs the whole pipeline in one command
    backfill_source_family.py  one-time migration recording provenance.source_family
    normalise_topics.py     one-time migration collapsing the drifted `topic` labels
    extract_syllabus.py     rebuilds tools/syllabus.json from the guide PDFs
    syllabus.json           166 syllabus nodes, the validator's reference map
  site/                     generated output (committed, so it serves from Pages or file://)
    index.html              home: cohort note, difficulty legend, subject cards
    <subject>/index.html    every question as a card, filterable by topic, paper, difficulty and progress
    q/<id>.html             one page per question, with collapsed answer / markscheme / why-it's-hard
    papers/<subject>-paper.html     printable question paper (no answers printed)
    papers/<subject>-answers.html   matching answer booklet (answers + markscheme notes)
    papers/builder.html     assemble a custom timed paper from any selection of items
    assets/                 local CSS + JS; MathJax is loaded from CDN with a local fallback
  export/<subject>.json     the same questions in the shape backend/src/import.js accepts
```

**MCQ options are printed on every surface.** The four choices of a Paper 1A cluster live in
`parts[].options`, and until 2026-09-23 `build.py` rendered them nowhere — a candidate reading the
printable Physics paper met "Which statement is correct?" with no statements, on 95 of the questions.
`options_html` now renders them in the question page, the custom builder and the paper, and
`options_scheme_html` renders them in the markscheme with the keyed option badged and each
distractor's `rationale` printed under it, because for an MCQ the per-option rationale *is* the
markscheme. The label printed is the stored `label`, never the list position, so the letter a student
reads is the letter `validate.py` checked.

**And the key is spread now.** Every cluster was authored with the correct option first, so all fourteen
pre-existing clusters keyed every question at A, and a student shading A throughout scored full marks on
two thirds of the multiple choice. `tools/redistribute_mcq_keys.py` fixed that on 2026-10-08: for each
question whose key was not already where it should be it transposes two options — a swap, not a reorder —
and transposes the same two letters in that question's prose. 53 questions moved, A fell from 79/105 = 75%
to 26/105, the largest single letter from 79 to 28, and the single-letter clusters from 14 to 0. It is safe
because `validate.py` fails when the stated key and the `correct` flag disagree, so every move was checked
by a gate rather than eyeballed. It is *not* a find-and-replace: the clusters name other options by letter
in prose, letters inside `$...$` are never options, and `markscheme_notes` and `explanation` mix the two in
one sentence — so the tool leaves those fields alone and its six genuine references were edited by hand.
Both ceilings (`KEY_SPREAD_CEILING` 0.80 → 0.27, `KEY_MONO_CLUSTERS_MAX` 14 → 0) were then reset to the
measured state so they bind.

`site/` is committed on purpose so the folder can be served straight from GitHub Pages or opened
from `file://`. Data is loaded as JS globals rather than via `fetch()`, because `fetch()` is blocked
on `file://`.

---

## Build

```bash
cd challenge-bank

python3 tools/ship.py                  # repair -> build -> validate -> originality -> rebuild
python3 tools/ship.py --skip-similarity  # skip the slow 20,266-item scan while drafting
```

`ship.py` stops at the first failing stage and exits non-zero, so it can be run at the end of every
batch without reading the output unless something breaks.

Useful single stages:

```bash
python3 build.py                        # regenerate site/ and export/ from data/
python3 build.py --check                # validate only, write nothing
python3 tools/validate.py               # the quality gate
python3 tools/validate.py --strict      # warnings count as failures (use for new batches)
python3 tools/validate.py --subject "Physics HL"
python3 tools/validate.py --stats       # length distribution + subject medians
python3 tools/difficulty_audit.py       # the difficulty report: distribution, levers, backlog
python3 tools/difficulty_audit.py --check   # exit non-zero only if the bank regressed
python3 tools/difficulty_audit.py --check --strict   # also fail on the outstanding debt
python3 tools/difficulty_audit.py --id MATH-AHL5.11-101   # score one item, to choose its label
python3 tools/prove_difficulty_gates.py # prove the gates still reject what they should
python3 tools/similarity_check.py --write   # originality gate, record scores in data/
python3 tools/coverage.py --next 12     # the brief for the next batch
```

---

## How to author a batch

The order matters — writing the question before knowing its lever produces a reskin.

1. **Brief.** `python3 tools/coverage.py --next 12` returns the gap list. A batch takes its targets
   from the top of that list; it does not start from whatever topic is easiest.
2. **Choose the lever first.** Name the mechanism before writing anything, and pick its `lever_type` from
   the taxonomy in STANDARD.md §2.4 at the same time. A lever is something the student must *notice,
   reject or invert* — not "it has several parts". See STANDARD.md §5.1.
3. **Write the difficulty evidence before the question.** `naive_path` is the first thing a prepared
   student tries; `failure_point` is the exact step where it breaks; `wrong_answer` is what that path
   yields instead. If you cannot state all three, you do not yet have a hard question — you have a long
   one, and the rubric will score it accordingly.
4. **Design the arc.** Parts interlock: the answer to (a) is needed for (b), and (c) is where the lever
   bites. The heaviest part must not be the first.
5. **Write the answer as a markscheme**, annotating every award `(M1)(A1)(R1)(AG)` at the point it is
   earned.
6. **Write `markscheme_notes`** — alternatives, condonations, follow-through, what forfeits a mark.
7. **Write `explanation`** — the insight, why it is hard, and the classic wrong turns.
8. **Add assertions** and a one-line `verification.method`.
9. **Record the sourcing.** `provenance.source_family` is one of the closed list in STANDARD.md §4.5; if
   it is anything other than `original`, `provenance.resource_origin` must name the source. Cross-syllabus
   material (A-Level, AP, 高考, 强基, 竞赛) is encouraged — but the difficulty must survive the adaptation,
   and difficulty is never borrowed from a harder syllabus's *content* that this one does not examine.
10. **Score it before labelling it.** `python3 tools/difficulty_audit.py --id <ID>` prints the rubric
    breakdown; label it no higher than the score permits, and never higher than 4 or 5 unless all three
    evidence fields are substantive and mutually distinct. **Lower the label, not the score.**
11. **Gate it.** New items are `draft` until the gates pass, then `published`.

One file per batch per subject: `data/<subject>/batchN.json`. Nothing ships at difficulty 1–2, nothing
ships below the mark floor, and nothing ships without a passing similarity score.

### The three gates

| Gate | Command | Rejects |
|---|---|---|
| Quality | `tools/validate.py --strict` | difficulty 1–2, below the marks floor, part marks that do not sum to `marks`, thin fields, missing markscheme annotations, failed assertions, an unearned difficulty label, a `lever_type` outside the taxonomy, an unrecorded or unattributable `source_family`, a `question_type` the declared paper does not contain, a `section` the declared paper does not have, a `technology` value the paper's own policy rules out, a `level` that disagrees with the subject, a `language` outside the closed set |
| Calibration | `tools/difficulty_audit.py --check` | a subject with > 50% of items at difficulty 5, a bank that never uses difficulty 3, evidence coverage below the ratchet floor, figure coverage below the ratchet floor, an MCQ key concentrated on one letter above the ratchet ceiling, any single-letter MCQ cluster |
| Originality | `tools/similarity_check.py` | ≥ 0.35 vs the external corpus (same subject), ≥ 0.25 vs any other item in this bank, ≥ 0.50 on the `solution_skeleton` approach gate |

The quality gate checks that a difficulty claim was *made*. The calibration gate checks whether the
bank's claims, taken together, are *credible* — a bank where 46% of items claim difficulty 5 and none
claim 3 passes every per-item rule while telling the student nothing.

The originality gate is measured, not asserted: `tools/similarity_check.py` scores every item against
the **20,266-item external corpus** (past-paper rows, un-imported generated batches and every other
question in this bank), using word-level 5-gram Jaccard over LaTeX-stripped text, and separately runs
an **approach gate** over the declared `solution_skeleton` (reject at 0.50). Forbidden moves are
number-swap, name-swap, unit-swap, sign-flip, part-reordering and notation change — if a source
inspired an item, `provenance.inspired_by` names it and `provenance.adaptation` says what changed.

---

## Notes

- **Cohort pinning is not optional.** Math AA HL sits the 2021 guide, Physics HL the 2025 guide, CS HL
  the 2027 guide (new Theme A/B — legacy CS papers are invalid), and BM SL the 2024 guide (no P3 at SL;
  a strict HL-only exclusion list applies, and only the eight SL Toolkit tools may be used).
- **BM SL difficulty cannot come from harder content.** It comes from messy or conflicting quantitative
  data, stakeholder criteria that genuinely clash, a decision with no clean answer, and cases where the
  obvious Toolkit tool is the wrong one.
- **No HL-only content in BM SL.** The exclusion list is in STANDARD.md §4.1 and is swept for by hand
  and recorded in each item's `verification.method`.
