"""Shared builder for Batch 48.

Copied from tools/batch47/lib.py, which is the shared core: every numeric value
that appears in a question is computed here or in the item module and then
formatted, so the prose cannot disagree with the arithmetic -- the same float
that is printed is the float the assertions check.

Batch 48 is the first wave in this bank that is entirely Business Management SL,
so three things differ from batch47:

  * `build()` knows the BM subject, its SL level, and the BM topic vocabulary.
  * `technology` may be None. The BM guide states no calculator policy, and all
    39 pre-existing BM items carry null, so `_check` accepts it here -- the
    batch47 version of this file rejected it, because every subject it knew had
    a policy.
  * SOFT carries BM's own medians rather than the other three subjects'.

DATE is 2026-10-25.
"""

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import validate as V  # noqa: E402

DATE = "2026-10-25"

PHYS_TOPIC = {
    "A": "Theme A: Space, time and motion",
    "B": "Theme B: The particulate nature of matter",
    "C": "Theme C: Wave behaviour",
    "D": "Theme D: Fields",
    "E": "Theme E: Nuclear and quantum physics",
}
MATH_TOPIC = {
    "1": "Topic 1: Number and algebra",
    "2": "Topic 2: Functions",
    "3": "Topic 3: Geometry and trigonometry",
    "4": "Topic 4: Statistics and probability",
    "5": "Topic 5: Calculus",
}
CS_TOPIC = {
    "A": "Theme A: Concepts of computer science",
    "B": "Theme B: Computational thinking and problem-solving",
}
BM_TOPIC = {
    "1": "Unit 1: Introduction to business management",
    "2": "Unit 2: Human resource management",
    "3": "Unit 3: Finance and accounts",
    "4": "Unit 4: Marketing",
    "5": "Unit 5: Operations management",
    "6": "Unit 6: The SL Toolkit",
}

# ~80% of the running subject medians printed by validate.py --stats on the
# 510-item bank (measured 2026-10-25, after batch 47): BM medians were
# answer 572 / notes 236 / explanation 347. The target column of the authoring
# skill's table is ceil(median * MEDIAN_FRACTION), which is exactly the smallest
# count that survives a --strict run -- so these are targets, not round numbers.
# A batch written to the target drags the median toward itself, so re-measure
# before the next BM wave rather than copying this dict.
SOFT = {
    "Physics HL": {"answer": 355, "markscheme_notes": 210, "explanation": 295},
    "Math AA HL": {"answer": 330, "markscheme_notes": 200, "explanation": 275},
    "Computer Science HL": {"answer": 545, "markscheme_notes": 235,
                            "explanation": 320},
    "Business Management SL": {"answer": 458, "markscheme_notes": 189,
                               "explanation": 278},
}
HARD = V.MIN_WORDS


def figures(tag, content, caption):
    return {"type": "svg", "content": content, "caption": caption}


def prov(family, origin, adaptation):
    """Provenance block. A non-original family must name its source, and the
    validator checks that pair rather than the family alone."""
    return {
        "inspired_by": "original" if family == "original" else "adapted",
        "adaptation": adaptation,
        "resource_origin": origin,
        "source_url": None,
        "rights": "original",
        "source_family": family,
    }


def build(**kw):
    subject = kw["subject"]
    q = {
        "id": kw["id"],
        "subject": subject,
        "level": {"Physics HL": "HL", "Math AA HL": "HL",
                  "Computer Science HL": "HL",
                  "Business Management SL": "SL"}[subject],
        "syllabus_ref": kw["syllabus_ref"],
        "topic": kw["topic"],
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
    for k in ("lever_type",):
        if q["difficulty_evidence"][k] not in V.LEVER_TYPES:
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
    if q["technology"] is not None:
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
    if (q["provenance"]["source_family"] != "original"
            and not q["provenance"].get("resource_origin")):
        errors.append("borrowed item with no resource_origin")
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
    ctx = (V.words(q["question"]) + V.words(V.stimulus_text(q))
           + sum(V.words(p["text"]) for p in q["parts"]))
    if q["question_type"] == "mcq":
        need = max(V.TYPE_RULES["mcq"]["min_context"],
                   V.TYPE_RULES["mcq"]["per_part_context"] * len(q["parts"]))
    else:
        need = V.MIN_CONTEXT[q["subject"]]
    if ctx < need:
        errors.append("context %d words < %d" % (ctx, need))
    if errors:
        import os
        if os.environ.get("B35_LEN") == "1" and all(
                ("words" in e) for e in errors):
            print("[len] %-16s " % q["id"] + "; ".join(errors))
            return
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
    print("  items %d · marks %d · figures %d" % (len(questions), marks, nfig))


def svg_open(w, h, label):
    return ('<svg viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" '
            'role="img" aria-label="%s">' % (w, h, label))


SVG_FONT = ("<g font-family=\"ui-sans-serif, -apple-system, 'Segoe UI', Roboto, "
            "Helvetica, Arial, sans-serif\">")


def axes(x0, y0, x1, y1, margin=34):
    """A plain set of axes, drawn before any curve."""
    return ('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#1e293b" '
            'stroke-width="1.4"/><line x1="%g" y1="%g" x2="%g" y2="%g" '
            'stroke="#1e293b" stroke-width="1.4"/>'
            % (x0, y0, x0, y1, x0, y1, x1, y1))


def series(points, x0, y0, sx, sy, colour="#2563eb", dash=""):
    """polyline, taking data-space points through the affine map given."""
    pts = " ".join("%.1f,%.1f" % (x0 + sx * x, y0 + sy * y) for x, y in points)
    extra = ' stroke-dasharray="%s"' % dash if dash else ""
    return ('<polyline points="%s" fill="none" stroke="%s" stroke-width="1.6"%s/>'
            % (pts, colour, extra))


def text(x, y, s, size=10.5, colour="#334155", anchor="middle", style=""):
    # Source-code labels bring &, < and > with them.  Escaping them keeps the
    # SVG well-formed but trips validate.py's ENTITY rule, which forbids HTML
    # entities in a figure and wants literal characters instead - and a literal
    # one breaks the XML.  The two rules together mean these characters simply
    # cannot appear in a figure label, so refuse them here at authoring time
    # rather than emitting a figure that one gate accepts and the next rejects.
    # Rephrase the label (the exact code belongs in the stem, where a bare < is
    # legal) instead of working around this.
    bad = [c for c in "&<>" if c in str(s)]
    if bad:
        raise ValueError("figure label %r contains %s; rephrase it - entities "
                         "are rejected by validate.py and bare ones break XML"
                         % (s, "".join(bad)))
    esc = str(s)
    return ('<text x="%g" y="%g" text-anchor="%s" font-size="%g" fill="%s"%s>%s</text>'
            % (x, y, anchor, size, colour,
               ' font-style="%s"' % style if style else "", esc))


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


def frame(w, h, m, x0, x1, y0, y1):
    """Screen mapper for a data window, with the y axis flipped for SVG.

    Returns (sx, sy, axes_svg).  Any curve drawn with these sits inside the
    box and reads the right way up, which the raw `axes`/`series` pair does
    not manage because SVG measures y downwards.
    """
    def sx(x):
        return m + (x - x0) / (x1 - x0) * (w - 2 * m)

    def sy(y):
        return h - m - (y - y0) / (y1 - y0) * (h - 2 * m)

    axes_svg = (line(sx(x0), sy(y0), sx(x1), sy(y0), colour="#1e293b", w=1.4)
                + line(sx(x0), sy(y0), sx(x0), sy(y1), colour="#1e293b", w=1.4))
    return sx, sy, axes_svg


def path(points, sx, sy, colour="#2563eb", dash="", w=1.6):
    """polyline through data-space points using a mapper from `frame`."""
    pts = " ".join("%.1f,%.1f" % (sx(x), sy(y)) for x, y in points)
    extra = ' stroke-dasharray="%s"' % dash if dash else ""
    return ('<polyline points="%s" fill="none" stroke="%s" stroke-width="%g"%s/>'
            % (pts, colour, w, extra))


def close():
    return "</g></svg>"


def table(columns, rows, caption):
    return {"caption": caption, "columns": columns,
            "rows": [[str(c) for c in r] for r in rows]}


def stimulus(title, body, tbl=None):
    return {"title": title, "body": body, "table": tbl}


MECH_LEN = 10


def tex(value, sig=3):
    """IB display form: mantissa \\times 10^{power}, to `sig` significant figures."""
    if value == 0:
        return "0"
    exp = math.floor(math.log10(abs(value)))
    mant = round(value / 10 ** exp, sig - 1)
    if abs(mant) >= 10:
        mant /= 10
        exp += 1
    ms = ("%.*f" % (sig - 1, mant)).rstrip("0").rstrip(".")
    return "%s \\times 10^{%d}" % (ms, exp)


def pl(value, sig=3):
    return "%.{}g".format(sig) % value


def fmt(x, sig=3):
    """Format to `sig` significant figures the way IB answer books print them."""
    if x == 0:
        return "0"
    from decimal import Decimal
    d = Decimal(repr(float(x)))
    s = "%.{}g".format(sig) % d
    if "e" in s or "E" in s:
        return s
    return s


def sci(x, sig=3):
    return "%.{}g".format(sig) % x


assert abs(math.sqrt(2) - 1.4142135) < 1e-6
