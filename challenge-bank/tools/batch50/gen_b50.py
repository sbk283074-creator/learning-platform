"""Driver for Batch 50 -- one data file.

  data/business-management-sl/batch50.json     5 items  (BM SL Paper 2, Section A)

Refuses to write unless every check passes:

  * no id collides with an id already in the bank (its own output file excluded)
  * every figure's viewBox bounds hold, no script, no entity, no fixed root size
  * every figure label is at or above the 9px readability floor
  * no figure label contains a literal dollar sign
  * no figure's aria-label prints a number the candidate has to derive -- the
    between-tags scan cannot see an attribute, which is how this class of leak
    survived in Batch 48 (see the note on ANSWER_TELLS below)
  * every one of the batch's assertions evaluates true
  * the batch's own totals reconcile

WHY THIS WAVE EXISTS, measured on the 514-item bank rather than recalled:

  Paper 2 Section A of Business Management SL held 13 items and NONE of them
  carried a figure, against Paper 2 Section B's 8 of 15 -- the largest figure
  gap in the subject and the one PLAN.md named as the next wave.  This batch put
  the first five figures on Paper 2 Section A.  None of the five units (3.7,
  6.4, 6.6, 6.2, 5.4) had a Paper 2 Section A item before it, so the wave also
  widens Section A's unit coverage rather than deepening one unit's.

  Ledger rule (STANDARD.md 4.6): a new item in a row must differ from what is
  already there in *what the student has to decide*, not in the context it is
  dressed in.  Each of the five therefore carries a core idea no BM item in the
  bank already uses -- a peak deficit that only exists if receipts and payments
  are chained month by month; a portfolio whose funding is decided by cash
  rather than by quadrant label; a decision tree valued for its abandonment
  branch; contributions that must be restated per unit of time before they can
  be compared; and a crossover output checked against a capacity ceiling.

  Measured after this wave, on the 525-item bank (2026-11-12): BM Paper 2
  Section A carries 18 items and 5 figures, against Paper 2 Section B's 15 and 8.

THE RECONSTRUCTION -- read before editing this driver.  The original authoring
module (figs.py, which built the five SVGs in code and carried a hand-written
ANSWER_TELLS list of each item's derived values) lived in /tmp/b50 and was
cleared by the temporary-file cleaner before it was ever committed.  bm_j.py was
regenerated mechanically from the generated data file, so the content is the
exact bytes that were gated on 2026-11-12; the driver below re-emits those bytes
and is checked for byte identity against them.  The hand-written ANSWER_TELLS
could not be recovered, so the aria-label gate derives the same protection from
the data itself: it takes the numbers the figure's accessible description
carries, keeps those that also appear in the item's answer but nowhere the
candidate is told them (the rule tools/figure_answer_scan.py uses for visible
text), and drops bare integers of two digits or fewer, which are axis ticks and
index labels far more often than answers.  tools/figure_answer_scan.py remains
the bank-wide primary screen for the visible-text channel; this gate exists
because no scanner looks inside an attribute.

Ids use the -951/-956 series: the bank's highest suffixes are -955 and -956.
"""

import collections
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))

import validate as V  # noqa: E402
import bm_j           # noqa: E402

OUT = ROOT / "data" / "business-management-sl" / "batch50.json"

# ---------------------------------------------------------------- figure gate
# Constants shared with batch48's driver: a value is only allowed to appear in
# a figure if it is a given the case states, a coordinate, or a label.
COORD = re.compile(r'\b(x|y|x1|y1|x2|y2|cx|cy)="(-?[0-9.]+)"')
LEN = re.compile(r'\b(width|height|r|font-size|stroke-width)="(-?[0-9.]+)"')
TEXT_NODE = re.compile(r"<text[^>]*>(.*?)</text>", re.S)
TAG = re.compile(r"<[^>]+>")
NUM_TOKEN = re.compile(r"\d+(?:[.,]\d+)?")

# Two-digit bare integers are dropped from the derived-value hunt: they are
# index labels, axis ticks and question numbering far more often than answers.
# The same cut figure_answer_scan.py applies to the visible-text channel.
SMALL_INT = re.compile(r"^\d{1,2}$")

# Values each figure carries without printing them as labels, because the
# plotted geometry carries them: BM-6.4-951's bubbles sit at a growth and a
# share that appear nowhere as text.  A candidate who can see the chart reads
# them off the axes, so the accessible description may state them; that is
# equivalent access, not an answer.  A value in this list is still forbidden
# from the description if the item's answer does not also contain it.
FIGURE_STATES = {
    "BM-6.4-951": ["14", "18", "2", "3", "1.3", "0.8", "1.6", "0.4"],
}

# Words that name what the candidate is asked to produce.  The list is short
# and hand-authored from each part's markscheme, because the only honest source
# for "what earns a mark here" is the markscheme itself:

#   BM-6.4-951 (a)  one mark for the four quadrant names, and the scheme says
#                   "zero for a description of the axes with no quadrant names"
#   BM-6.2-951 (a)  one mark for the four classifications, in any order

# The visible text is allowed to carry the matrix's own captions -- a Boston
# matrix has to name its quadrants somewhere -- so each phrase is given the
# number of times it may appear, and the count is what the gate checks.  The
# description channel gets no allowance at all: it describes, it does not
# classify.
VISIBLE_TELLS = {
    "BM-6.4-951": ([("star", 1), ("question mark", 1), ("cash cow", 1),
                    ("dog", 1)], "quadrant captions, one each, and nothing "
                                  "attached to a product"),
    "BM-6.2-951": ([("penetration", 0), ("market development", 0),
                    ("product development", 0), ("diversification", 0)],
                   "the four classifications must be read off the matrix, "
                   "never printed beside an option"),
}
ARIA_TELLS = {
    "BM-6.4-951": ["star", "question mark", "cash cow", "dog"],
    "BM-6.2-951": ["penetration", "market development", "product development",
                   "diversification"],
}


def _numbers(value):
    """Every numeric token in a field, tolerating dicts (stimulus is a dict)."""
    if not isinstance(value, str):
        value = json.dumps(value, ensure_ascii=False) if value is not None else ""
    return {m.group(0).replace(",", "") for m in NUM_TOKEN.finditer(value)}


def _given_numbers(q):
    """Everything the candidate is told: stem, stimulus and the parts."""
    out = _numbers(q.get("question")) | _numbers(q.get("context"))
    out |= _numbers(q.get("stimulus"))
    for p in q.get("parts") or []:
        out |= _numbers(p.get("prompt")) | _numbers(p.get("text"))
    return out


def _answer_numbers(q):
    """Everything the candidate is asked to produce."""
    out = _numbers(q.get("answer"))
    for p in q.get("parts") or []:
        out |= _numbers(p.get("answer"))
    return out


def _visible_numbers(svg):
    """The figure's own labels -- a value printed on the chart is a given."""
    text = " ".join(TAG.sub(" ", m) for m in TEXT_NODE.findall(svg))
    return _numbers(text)


def figure_bounds(q, problems):
    svg = (q.get("figure") or {}).get("content") or ""
    if not svg:
        return
    vb = re.search(r'viewBox="([^"]+)"', svg)
    if not vb:
        problems.append("%s: figure has no viewBox" % q["id"])
        return
    try:
        _fx, _fy, fw, fh = [float(x) for x in vb.group(1).split()]
    except ValueError:
        problems.append("%s: viewBox is not four numbers" % q["id"])
        return
    for name, value in COORD.findall(svg):
        if name in ("x", "x1", "x2", "cx") and not (-1 <= float(value) <= fw + 1):
            problems.append("%s: %s=%s outside the viewBox width %s"
                            % (q["id"], name, value, fw))
        if name in ("y", "y1", "y2", "cy") and not (-1 <= float(value) <= fh + 1):
            problems.append("%s: %s=%s outside the viewBox height %s"
                            % (q["id"], name, value, fh))
    for name, value in LEN.findall(svg):
        if name == "font-size" and 0 < float(value) < 9.0:
            problems.append("%s: font-size %s below the readability floor"
                            % (q["id"], value))
    # A fixed size on the root only: an inner <rect width> is the geometry.
    root = re.search(r"<svg[^>]*>", svg)
    if root and re.search(r'\b(width|height)="(-?[0-9.]+)"', root.group(0)):
        problems.append("%s: root <svg> sets a fixed width or height"
                        % q["id"])
    if re.search(r"<script|data:image|<image", svg):
        problems.append("%s: figure contains script or a pasted raster"
                        % q["id"])
    if "&" in TAG.sub("", svg).replace("&amp;", "").replace("&lt;", "") \
            .replace("&gt;", "").replace("&quot;", "").replace("&#", ""):
        problems.append("%s: figure contains an HTML entity" % q["id"])
    if "$" in svg:
        problems.append("%s: figure label contains a literal dollar sign"
                        % q["id"])


def figure_aria_leak(q, problems):
    """The attribute channel: a derived value printed where no text scan looks.

    Batch 48's figures printed the answer twice through aria-label -- the peak
    of BM-3.2-956's funding curve and both of BM-5.4-956's site totals -- after
    the visible-text check had been written and passed.  The description an
    assistive technology reads is in front of the candidate too.
    """
    svg = (q.get("figure") or {}).get("content") or ""
    if not svg:
        return
    aria = " ".join(re.findall(r'aria-label="([^"]*)"', svg))
    if not aria:
        return
    # A number the description prints is only a leak if the candidate is told
    # it nowhere else: not in the prose that states the case, and not in a
    # label they can already read off the chart.  Batch 48's two leaks both
    # failed that test -- the peak of BM-3.2-956's funding curve and BM-5.4-956's
    # two site totals appeared in the aria, in the answer, and in neither the
    # prose nor any visible label.
    shown = _numbers(aria)
    derived = (shown & _answer_numbers(q)) - _given_numbers(q) \
        - _visible_numbers(svg)
    derived -= set(FIGURE_STATES.get(q["id"], []))
    derived = {d for d in derived if not SMALL_INT.match(d)}
    for d in sorted(derived):
        problems.append("%s: figure's accessible description prints a derived "
                        "value %r" % (q["id"], d))


def _word_tell_hits(text, phrases):
    """Count whole-word, case-insensitive occurrences of each phrase."""
    hits = {}
    for phrase in phrases:
        n = len(re.findall(r"\b%s\b" % re.escape(phrase), text, re.I))
        if n:
            hits[phrase] = n
    return hits


def figure_word_tells(q, problems):
    """Words, not numbers: the channel the number gates cannot see.

    BM-6.2-951 printed each option's Ansoff classification beside it and
    BM-6.4-951's description printed its quadrant; both are scored marks, and
    neither is a number, so the numeric screens passed them.  The number screen
    in this driver was the tripwire that led to reading the descriptions; this
    is the gate that came out of that reading.
    """
    svg = (q.get("figure") or {}).get("content") or ""
    if not svg:
        return
    visible = " ".join(TAG.sub(" ", m) for m in TEXT_NODE.findall(svg))
    aria = " ".join(re.findall(r'aria-label="([^"]*)"', svg))

    allowed, why = VISIBLE_TELLS.get(q["id"], ([], ""))
    for phrase, limit in allowed:
        n = len(re.findall(r"\b%s\b" % re.escape(phrase), visible, re.I))
        if n > limit:
            problems.append("%s: figure prints %r %d times, allowed %d (%s)"
                            % (q["id"], phrase, n, limit, why))
    for phrase in ARIA_TELLS.get(q["id"], []):
        if _word_tell_hits(aria, [phrase]):
            problems.append("%s: figure's accessible description prints %r, "
                            "which the markscheme awards a mark for"
                            % (q["id"], phrase))


def check_assertions(q, problems):
    for a in q["verification"]["assertions"]:
        ok, err = V.evaluate(a)
        if not ok:
            problems.append("%s: assertion failed -- %s" % (q["id"], err or a))


# ------------------------------------------------------------------- the batch
def main():
    items = bm_j.ITEMS
    problems = []

    seen = set()
    for q in items:
        if q["id"] in seen:
            problems.append("duplicate id inside the batch: %s" % q["id"])
        seen.add(q["id"])
        figure_bounds(q, problems)
        figure_aria_leak(q, problems)
        figure_word_tells(q, problems)
        check_assertions(q, problems)

    existing = {q["id"] for f, q in V.load()
                if Path(f).resolve() != OUT.resolve()}
    for q in items:
        if q["id"] in existing:
            problems.append("id already in the bank: %s" % q["id"])

    # The batch's own totals: the same figures the bank's roll-up will report,
    # so a driver that wrote a different batch than it validated cannot pass.
    marks = sum(q["marks"] for q in items)
    if marks != 60:
        problems.append("batch marks %d, expected 60 (5 items x 12)" % marks)
    figures = sum(1 for q in items if q.get("figure"))
    if figures != len(items):
        problems.append("%d figures for %d items -- every one of this wave's "
                        "items carries a figure" % (figures, len(items)))
    assertions = sum(len(q["verification"]["assertions"]) for q in items)
    for q in items:
        if len(q["verification"]["assertions"]) < 0.5 * q["marks"]:
            problems.append("%s: %d assertions for %d marks, below 0.5/mark"
                            % (q["id"], len(q["verification"]["assertions"]),
                               q["marks"]))
        if q["paper"] != "P2" or q["section"] != "A":
            problems.append("%s: %s %s -- this wave is Paper 2 Section A only"
                            % (q["id"], q["paper"], q["section"]))

    if problems:
        print("REFUSING TO WRITE:")
        for p in problems:
            print("  " + p)
        raise SystemExit(1)

    OUT.write_text(json.dumps(
        {"batch": "batch50",
         "generated_from": "gen_b50.py",
         "questions": items}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")

    print("wrote %s" % OUT.relative_to(ROOT))
    print("  items      : %d" % len(items))
    print("  marks      : %d" % marks)
    print("  figures    : %d" % figures)
    print("  assertions : %d" % assertions)
    print("  difficulty : %s" % dict(sorted(collections.Counter(
        q["difficulty"] for q in items).items())))
    print("  papers     : %s" % dict(sorted(collections.Counter(
        (q["paper"], q["section"]) for q in items).items())))
    print("  levers     : %s" % dict(collections.Counter(
        q["difficulty_evidence"]["lever_type"] for q in items)))
    print("  families   : %s" % dict(collections.Counter(
        q["provenance"]["source_family"] for q in items)))
    print("  ids        : %s" % ", ".join(q["id"] for q in items))


if __name__ == "__main__":
    main()
