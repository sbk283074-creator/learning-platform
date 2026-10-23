# AGENTS.md — Challenge Bank: standing rules for generating questions

These six rules are the project's key memory. Re-read them before writing any
batch (`tools/batchN/`), and follow them in order — they are not suggestions.

1. **Figures are for questions that need them, not for show.** Math, Physics and
   CS questions get a graph/diagram only when the situation really calls for one
   (geometry, motion, data, structures, trends). A figure must be *accurate*:
   verify it yourself (see `tools/figure_readability_scan.py`,
   `tools/figure_geometry_probe.py`) and sample plotted curves from the same
   expressions the markscheme uses so picture and answer cannot drift apart.

2. **"Hard" means harder logic, never harder arithmetic.** Difficulty comes from
   unfamiliar situations, multi-step reasoning and new combinations of ideas —
   not from big numbers or tedious calculation. Research widely on the internet
   for genuinely difficult, good questions from other syllabi — Chinese 高考,
   A-Level, AP, olympiads — as long as the knowledge tested stays inside the IB
   DP scope. Source them in `provenance.inspired_by` and turn them into IB style.

3. **IB style: scaffolding that climbs.** Every item is sub-questioned with parts
   that lead difficulty upward (a) → (d). Research the different question types
   across the IB papers (P1 Section A/B, P2, P3, MCQ clusters, case studies) so
   each batch covers the exam structures IB actually tests, not just one format.

4. **Similarity means logic, not words.** The originality gate
   (`tools/similarity_check.py` + its `solution_skeleton` approach comparison)
   checks whether the *solving method* repeats an existing item, regardless of
   wording or numbers. Run it and read the approach scores before shipping; a
   re-skinned twin of an existing question is a duplicate even if no sentence
   matches.

5. **Verify the calculation before anything else.** Every generated question
   must have its arithmetic re-derived by the machine — design each item with
   `verification.assertions` so `validate.py` recomputes the answer chain on
   every run. If you cannot prove a question's maths and design are correct, do
   not ship it; correctness is the floor beneath all the other gates.

6. **Subject focus and difficulty ceiling.** Priorities are Physics HL,
   Computer Science HL and Math AA HL, with a little Business Management SL; the
   first three must be *harder than normal textbook questions* for their level —
   they are challenge-bank items, not practice drills.

Pipeline reminder (STANDARD.md §6): batch generator → `gen_bN.py` →
`tools/ship.py` (repair, build, validate, calibrate, similarity, rebuild) →
`tools/figure_readability_scan.py` → README/PLAN/STANDARD milestone notes.
