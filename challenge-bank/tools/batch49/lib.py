"""Shared builder for Batch 49.

Copied from tools/batch48/lib.py, which was copied from batch47/lib.py, which is
the shared core: every numeric value that appears in a question is computed in
the item module (or in figures.py, which draws from the same verified model) and
then formatted, so the prose cannot disagree with the arithmetic -- the same
float that is printed is the float the assertions check.

Batch 49 is entirely Physics HL and entirely figure-bearing, so three things
differ from batch48:

  * `build()` knows the Physics subject and the Theme A-E topic vocabulary.
  * `technology` may not be None. Every Physics item in the bank carries a
    value, and the measured convention is "permitted" on both Paper 1 and
    Paper 2 -- even though the arithmetic in most of these items is clean in
    exact fractions, none of them forbids a calculator, and stamping one
    "not allowed" would contradict TECHNOLOGY_RULES.
  * SOFT carries Physics HL's own medians rather than BM's.

The soft targets below were carried from batch48/lib.py, which derived them as
ceil(median * MEDIAN_FRACTION) from validate.py --stats on the 510-item bank
measured 2026-10-25 (after batch 47). They are targets, not round numbers, and
a batch written to them drags the median toward itself, so RE-MEASURE the
Physics medians before the next Physics wave rather than copying this dict.

DATE is 2026-11-05.
"""

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import validate as V  # noqa: E402

DATE = "2026-11-05"

PHYS_TOPIC = {
    "A": "Theme A: Space, time and motion",
    "B": "Theme B: The particulate nature of matter",
    "C": "Theme C: Wave behaviour",
    "D": "Theme D: Fields",
    "E": "Theme E: Nuclear and quantum physics",
}

# Carried from batch48/lib.py, derived from the measured Physics HL medians.
# answer median ~444, markscheme_notes ~262, explanation ~369.
SOFT = {
    "Physics HL": {"answer": 355, "markscheme_notes": 210, "explanation": 295},
}
HARD = V.MIN_WORDS


def figures(content, caption):
    return {"type": "svg", "content": content, "caption": caption}


def prov(adaptation):
    return {
        "inspired_by": "original",
        "adaptation": adaptation,
        "resource_origin": None,
        "source_url": None,
        "rights": "original",
        "source_family": "original",
    }


def build(**kw):
    subject = kw["subject"]
    assert subject == "Physics HL", subject
    q = {
        "id": kw["id"],
        "title": kw["title"],
        "subject": subject,
        "level": "HL",
        "syllabus_ref": kw["syllabus_ref"],
        "topic": PHYS_TOPIC[kw["theme"]],
        "subtopic": kw["subtopic"],
        "paper": kw["paper"],
        "section": kw.get("section"),
        "question_type": kw["question_type"],
        "technology": kw["technology"],
        "language": kw.get("language"),
        "marks": kw["marks"],
        "difficulty": kw["difficulty"],
        "challenge_mechanism": kw["challenge_mechanism"],
        "difficulty_evidence": kw["difficulty_evidence"],
        "command_terms": kw["command_terms"],
        "tags": kw.get("tags", []),
        "stimulus": kw.get("stimulus"),
        "figure": kw.get("figure"),
        "question": kw["question"],
        "parts": kw["parts"],
        "answer": kw["answer"],
        "markscheme_notes": kw["markscheme_notes"],
        "explanation": kw["explanation"],
        "provenance": kw["provenance"],
        "originality": {
            "max_similarity": None,
            "nearest_bank_id": None,
            "max_internal_similarity": None,
            "max_approach_similarity": None,
            "nearest_approach_id": None,
            "checked_at": None,
        },
        "verification": kw["verification"],
        "status": "published",
        "authored_by": "ai",
        "created_at": DATE,
        "updated_at": DATE,
    }
    _check(q)
    return q


def _check(q):
    """Refuse an item that the gate would turn away, and say why."""
    errors = []
    for k in V.REQUIRED:
        if not q.get(k):
            errors.append("missing %s" % k)
    psum = sum(p["marks"] for p in q["parts"])
    if psum != q["marks"]:
        errors.append("part marks sum %d != marks %d" % (psum, q["marks"]))
    for p in q["parts"]:
        if V.words(p["text"]) < 8:
            errors.append("part (%s) too short" % p.get("label"))
        if V.words(p.get("command_term") or "") == 0:
            errors.append("part (%s) no command term" % p.get("label"))
    if len(q["difficulty_evidence"]) != 4:
        errors.append("difficulty_evidence incomplete")
    for k in ("naive_path", "failure_point", "wrong_answer"):
        if V.words(q["difficulty_evidence"].get(k)) < 8:
            errors.append("difficulty_evidence.%s too short" % k)
    if q["difficulty_evidence"].get("lever_type") not in V.LEVER_TYPES:
        errors.append("lever_type not in taxonomy")
    if V.words(q["challenge_mechanism"]) < 10:
        errors.append("challenge_mechanism too short")
    if q["question_type"] not in V.QUESTION_TYPES:
        errors.append("question_type unknown")
    allowed = V.PAPER_TYPES.get((q["subject"], q["paper"]))
    if allowed and q["question_type"] not in allowed:
        errors.append("%s illegal on %s" % (q["question_type"], q["paper"]))
    if V.SECTION_RULES.get((q["subject"], q["paper"])) is not None:
        legal = V.SECTION_RULES[(q["subject"], q["paper"])]
        if q["section"] and (not legal or q["section"] not in legal):
            errors.append("section %r illegal on %s" % (q["section"], q["paper"]))
    if q["technology"] is None:
        errors.append("technology is None; every Physics item in the bank carries one")
    else:
        if q["technology"] not in V.TECHNOLOGY_VALUES:
            errors.append("technology %r" % q["technology"])
        elif q["technology"] in V.TECHNOLOGY_RULES.get((q["subject"], q["paper"]), set()):
            errors.append("technology %r contradicts %s" % (q["technology"], q["paper"]))
    for a in q["verification"]["assertions"]:
        ok, err = V.evaluate(a)
        if err:
            errors.append("assertion error: %s" % err)
        elif not ok:
            errors.append("assertion false: %s" % a)
    dens = len(q["verification"]["assertions"]) / max(1, q["marks"])
    if dens < 0.5:
        errors.append("assertion density %.2f < 0.5" % dens)
    if q["provenance"]["source_family"] not in V.SOURCE_FAMILIES:
        errors.append("source_family illegal")
    # length floors + the soft median targets --strict enforces
    floors = HARD.get(q["subject"], {})
    soft = SOFT.get(q["subject"], {})
    if q["question_type"] == "mcq":
        tr = V.TYPE_RULES["mcq"]
        n = len(q["parts"])
        floors = {"answer": tr["per_part_answer"] * n,
                  "markscheme_notes": tr["base_notes"] + tr["per_part_notes"] * n,
                  "explanation": tr["base_expl"] + tr["per_part_expl"] * n}
        soft = {}
    for k, f in floors.items():
        n = V.words(q[k])
        target = soft.get(k, f)
        if n < f:
            errors.append("%s %d words < floor %d" % (k, n, f))
        elif n < target:
            errors.append("%s %d words < soft target %d" % (k, n, target))
    # every prose field must open and close its maths the same number of times;
    # a stray $ silently eats the rest of a KaTeX run on the site.
    for k in ("question", "answer", "markscheme_notes", "explanation"):
        if q[k].count("$") % 2:
            errors.append("%s has unbalanced $ (%d)" % (k, q[k].count("$")))
    for p in q["parts"]:
        if p["text"].count("$") % 2:
            errors.append("part (%s) unbalanced $" % p.get("label"))
    if q.get("figure") and q["figure"].get("caption", "").count("$") % 2:
        errors.append("figure caption unbalanced $")
    if q.get("stimulus") and q["stimulus"].count("$") % 2:
        errors.append("stimulus unbalanced $")
    ctx = (V.words(q["question"]) + V.words(V.stimulus_text(q))
           + sum(V.words(p["text"]) for p in q["parts"]))
    if ctx < V.MIN_CONTEXT[q["subject"]]:
        errors.append("context %d words < %d" % (ctx, V.MIN_CONTEXT[q["subject"]]))
    # this wave is figure-bearing by design
    if not q.get("figure"):
        errors.append("no figure")
    if errors:
        raise SystemExit("[%s]\n  " % q["id"] + "\n  ".join(errors))


def write(path, questions):
    out = ROOT / path
    out.write_text(json.dumps({"questions": questions}, ensure_ascii=False, indent=2)
                   + "\n", encoding="utf-8")
    print("%-46s %d items" % (path, len(questions)))
    return len(questions)


def report(questions):
    """Echo the counts the standard asks a batch to record."""
    nfig = sum(1 for q in questions if q.get("figure"))
    marks = sum(q["marks"] for q in questions)
    print("  items %d | marks %d | figures %d" % (len(questions), marks, nfig))
