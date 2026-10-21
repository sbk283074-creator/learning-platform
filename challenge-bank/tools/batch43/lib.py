"""Shared builder for Batch 43.

CS HL, Paper 1 Section A (extended-response on Theme A).
Copied from tools/batch42/lib.py, the shared core: every numeric value that
appears in a question is computed here or in the item module and then
formatted, so the prose cannot disagree with the arithmetic -- the same number
that is printed is the number the assertions check.

SOFT targets are the ~85% of the running CS medians printed by validate.py
--stats (CS answers are long: 545 soft / 440 hard floor).
"""

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import validate as V  # noqa: E402

DATE = "2026-10-11"

CS_TOPIC = "Theme A: Concepts of computer science"

SOFT = {"Computer Science HL": {"answer": 545, "markscheme_notes": 235,
                                "explanation": 320}}
HARD = V.MIN_WORDS


def figures(tag, content, caption):
    return {"type": "svg", "content": content, "caption": caption}


def prov(family, origin, adaptation):
    return {
        "inspired_by": "original" if family == "original" else "adapted",
        "adaptation": adaptation,
        "resource_origin": origin,
        "source_url": None,
        "rights": "original",
        "source_family": family,
    }


def build(**kw):
    q = {
        "id": kw["id"],
        "subject": "Computer Science HL",
        "level": "HL",
        "syllabus_ref": kw["syllabus_ref"],
        "topic": CS_TOPIC,
        "subtopic": kw["subtopic"],
        "paper": "P1",
        "section": "A",
        "question_type": kw.get("question_type", "extended_response"),
        "technology": kw.get("technology", "not applicable"),
        "language": None,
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
    if q["difficulty_evidence"]["lever_type"] not in V.LEVER_TYPES:
        errors.append("lever_type not in taxonomy")
    if V.words(q["challenge_mechanism"]) < 10:
        errors.append("challenge_mechanism too short")
    if q["question_type"] not in V.QUESTION_TYPES:
        errors.append("question_type unknown")
    allowed = V.PAPER_TYPES.get((q["subject"], q["paper"]))
    if allowed and q["question_type"] not in allowed:
        errors.append("%s illegal on %s" % (q["question_type"], q["paper"]))
    legal_sec = V.SECTION_RULES.get((q["subject"], q["paper"]))
    if legal_sec is not None and q["section"] and q["section"] not in legal_sec:
        errors.append("section %r illegal on %s" % (q["section"], q["paper"]))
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
    if q["provenance"]["source_family"] != "original" and not q["provenance"].get("resource_origin"):
        errors.append("borrowed item with no resource_origin")
    floors = HARD.get(q["subject"], {})
    soft = SOFT.get(q["subject"], {})
    for k, f in floors.items():
        n = V.words(q[k])
        target = soft.get(k, f)
        if n < f:
            errors.append("%s %d words < floor %d" % (k, n, f))
        elif n < target:
            errors.append("%s %d words < soft target %d" % (k, n, target))
    for k in ("question", "answer", "markscheme_notes", "explanation"):
        if q[k].count("$") % 2:
            errors.append("%s has unbalanced $ (%d)" % (k, q[k].count("$")))
    for p in q["parts"]:
        if p["text"].count("$") % 2:
            errors.append("part (%s) unbalanced $" % p.get("label"))
    if q.get("figure") and q["figure"].get("caption", "").count("$") % 2:
        errors.append("figure caption unbalanced $")
    ctx = (V.words(q["question"]) + V.words(V.stimulus_text(q))
           + sum(V.words(p["text"]) for p in q["parts"]))
    need = V.MIN_CONTEXT[q["subject"]]
    if ctx < need:
        errors.append("context %d words < %d" % (ctx, need))
    if errors:
        raise SystemExit("[%s]\n  " % q["id"] + "\n  ".join(errors))


def write(path, questions):
    out = ROOT / path
    out.write_text(json.dumps({"questions": questions}, ensure_ascii=False, indent=2)
                   + "\n", encoding="utf-8")
    print("%-46s %d items" % (path, len(questions)))
    return len(questions)


def report(questions):
    nfig = sum(1 for q in questions if q.get("figure"))
    marks = sum(q["marks"] for q in questions)
    print("  items %d - marks %d - figures %d" % (len(questions), marks, nfig))


def svg_open(w, h, label):
    return ('<svg viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" '
            'role="img" aria-label="%s">' % (w, h, label))


SVG_FONT = ("<g font-family=\"ui-sans-serif, -apple-system, 'Segoe UI', Roboto, "
            "Helvetica, Arial, sans-serif\">")


def text(x, y, s, size=10.5, colour="#334155", anchor="middle", style=""):
    bad = [c for c in "&<>" if c in str(s)]
    if bad:
        raise ValueError("figure label %r contains %s; rephrase it - entities "
                         "are rejected by validate.py and bare ones break XML"
                         % (s, "".join(bad)))
    return ('<text x="%g" y="%g" text-anchor="%s" font-size="%g" fill="%s"%s>%s</text>'
            % (x, y, anchor, size, colour,
               ' font-style="%s"' % style if style else "", s))


def line(x1, y1, x2, y2, colour="#94a3b8", w=1.0, dash=""):
    extra = ' stroke-dasharray="%s"' % dash if dash else ""
    return ('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="%s" stroke-width="%g"%s/>'
            % (x1, y1, x2, y2, colour, w, extra))


def circle(cx, cy, r, colour="#1e293b", fill="none", w=1.3):
    return ('<circle cx="%g" cy="%g" r="%g" fill="%s" stroke="%s" stroke-width="%g"/>'
            % (cx, cy, r, fill, colour, w))


def dot(cx, cy, r=2.4, colour="#1e293b"):
    return circle(cx, cy, r, fill=colour, colour=colour, w=0)


def rect(x, y, w, h, fill="#f1f5f9", stroke="#64748b", sw=1.1):
    return ('<rect x="%g" y="%g" width="%g" height="%g" fill="%s" stroke="%s" '
            'stroke-width="%g" rx="2"/>' % (x, y, w, h, fill, stroke, sw))


def close():
    return "</g></svg>"


def arrow(x1, y1, x2, y2, colour="#dc2626"):
    ang = math.atan2(y2 - y1, x2 - x1)
    size = 7.0
    bx, by = x2 - size * math.cos(ang), y2 - size * math.sin(ang)
    p2 = (bx - size * 0.45 * math.sin(ang), by + size * 0.45 * math.cos(ang))
    p3 = (bx + size * 0.45 * math.sin(ang), by - size * 0.45 * math.cos(ang))
    return (line(x1, y1, bx, by, colour=colour, w=1.3)
            + '<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="%s"/>'
            % (x2, y2, p2[0], p2[1], p3[0], p3[1], colour))


def fmt(x, sig=3):
    if x == 0:
        return "0"
    from decimal import Decimal
    d = Decimal(repr(float(x)))
    return "%.{}g".format(sig) % d
