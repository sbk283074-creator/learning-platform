#!/usr/bin/env python3
"""Redistribute the MCQ answer key so that it stops being always A.

Fourteen of the bank's twenty-one Paper 1A clusters keyed every one of their
five questions at A, and 79 of the 105 multiple-choice questions bank-wide
answered to A.  A candidate who shaded A throughout therefore scored full
marks on two thirds of the Physics multiple choice, and no gate looked at it:
`KEY_SPREAD_CEILING` sat at 0.80 and `KEY_MONO_CLUSTERS_MAX` at 14, which is
exactly the count that existed, so the audit printed the number and then
passed.

The key is stored twice -- as the `correct` flag on one option and as a letter
in the printed answer -- and `validate.py` fails when the two disagree
("the answer states X but the keyed option is Y").  STANDARD.md 4.3 makes that
assertion the precondition for this migration: no letter may be moved until a
gate can tell whether the prose still agrees.  It can, so this can.

What is rotated, and what is not
--------------------------------
For each part whose key is not already the target, the option carrying
`correct` is swapped with the option that should carry it -- a transposition
of two options, not a reordering -- and every option reference in that part's
prose is transposed the same way.

Letters inside `$...$` are never touched.  The bank writes the ampere as
`$\\mathrm{A}$`, the magnetic field as `$\\mathbf{B}$`, a cold reservoir as
`$T_{C}$` and an amplitude as `$3A+A=4A$`; a blind letter swap would corrupt
all four.  A bare `A` that begins a sentence is also left alone, because in
this bank every out-of-math sentence-initial `A` is the indefinite article
("A clamped end is a fixed boundary") and every real reference to option A is
either the stated key or written "option A".

`markscheme_notes` and `explanation` are deliberately NOT rotated.  Both mix
option letters with physics symbols in the same sentence -- the markscheme of
PHYS-D.4-101 says "do not credit B L v applied with the tip speed", where B is
the field and not an option -- and no rule separates the two reliably.  The
clusters whose markscheme or explanation names an option are listed by
`--check` for a hand edit.

Usage
-----
    python3 tools/redistribute_mcq_keys.py --check    # report only
    python3 tools/redistribute_mcq_keys.py --apply    # rotate and write

`--apply` is idempotent: each part is set TO its target, so a second run finds
every key already correct and writes nothing.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate as V  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
LABELS = "ABCD"


def target_pattern(i: int) -> list[str]:
    """The five target keys for the i-th mono cluster.

    A five-slot pattern over four letters must repeat one letter, so the
    repeat is placed at slot (i+1) and the whole thing is rotated by i.  Over
    the fourteen mono clusters this yields A 17, B 18, C 18, D 17 -- and the
    seven already-spread clusters add A 9, B 9, C 10, D 7, giving a bank-wide
    A share of 26/105 instead of 79/105.
    """
    return [LABELS[(i + k) % 4] for k in (0, 1, 2, 3, 1)]


MATH = re.compile(r"\$\$.*?\$\$|\$[^$]*\$", re.S)
BARE = re.compile(r"(?<![A-Za-z0-9$(])([A-D])(?![0-9A-Za-z])")
PART_MARK = re.compile(r"\*\*\(([a-e])\)")
SENT_END = (".", "!", "?", ":", "**")
ANN = re.compile(r"\((?:M|A|R|C)\d+\)|\(AG\)")


def _swap_plain(seg: str, k: str, t: str) -> str:
    def repl(m: re.Match) -> str:
        ch = m.group(1)
        if ch == "A":
            # A letter standing alone on its line is the compact key line
            # `**(a)** A` and is always an option. Anything else that begins a
            # sentence is the article.
            if not re.match(r"[ \t]*(\n|$)", seg[m.end():]):
                before = seg[: m.start()].rstrip()
                if not before or before.endswith(SENT_END):
                    return "A"
        return t if ch == k else (k if ch == t else ch)

    return BARE.sub(repl, seg)


def remap(text: str, k: str, t: str) -> str:
    """Transpose the option letters k and t in `text`, leaving math alone."""
    if not text or k == t:
        return text
    out, i = [], 0
    for m in MATH.finditer(text):
        out.append(_swap_plain(text[i:m.start()], k, t))
        out.append(m.group(0))
        i = m.end()
    out.append(_swap_plain(text[i:], k, t))
    return "".join(out)


def remap_parts(text: str, key_of: dict[str, str]) -> str:
    """Transpose per part: each `**(x)` segment gets its own pair of letters."""
    if not text:
        return text
    ms = list(PART_MARK.finditer(text))
    if not ms:
        return text
    out, cursor = [], 0
    if ms[0].start() > 0:
        out.append(text[: ms[0].start()])
    for j, m in enumerate(ms):
        end = ms[j + 1].start() if j + 1 < len(ms) else len(text)
        chunk = text[m.start():end]
        lab = m.group(1)
        out.append(remap(chunk, "A", key_of[lab]) if lab in key_of else chunk)
    return "".join(out)


def cluster_keys(q) -> list[str]:
    got = []
    for p in q.get("parts") or []:
        k = next((str(o.get("label")) for o in (p.get("options") or [])
                  if o.get("correct")), None)
        if k:
            got.append(k)
    return got


def rotate_item(q, keys: dict[str, str]) -> list[tuple[str, str, str]]:
    """Rotate one cluster. Returns (part, old_key, new_key) for what moved."""
    moved = []
    for p in q.get("parts") or []:
        lab = str(p.get("label") or "")
        opts = p.get("options") or []
        if lab not in keys or len(opts) != 4:
            continue
        cur = next((o for o in opts if o.get("correct")), None)
        if cur is None:
            continue
        old, new = str(cur.get("label")), keys[lab]
        if old == new:
            continue
        ia = next(i for i, o in enumerate(opts) if str(o.get("label")) == old)
        ib = next(i for i, o in enumerate(opts) if str(o.get("label")) == new)
        opts[ia], opts[ib] = opts[ib], opts[ia]
        for i, o in enumerate(opts):
            o["label"] = LABELS[i]
        moved.append((lab, old, new))
    if moved:
        q["answer"] = remap_parts(q.get("answer") or "", keys)
    return moved


def named_fields(q) -> list[str]:
    """Fields outside `answer` whose prose names an option by letter."""
    out = []
    for name in ("markscheme_notes", "explanation", "question"):
        s = q.get(name)
        if not isinstance(s, str):
            continue
        body = ANN.sub(" ", MATH.sub(" ", s))
        toks = []
        for m in BARE.finditer(body):
            ch = m.group(1)
            before = body[: m.start()].rstrip()
            if ch == "A" and (not before or before.endswith(SENT_END)):
                continue
            toks.append(ch)
        if toks:
            out.append("%s:%s" % (name, "".join(toks)))
    return out


def load_documents() -> list[tuple[Path, dict]]:
    """Every data file, parsed, in the same order and with the same skip rule
    as validate.load() -- but keeping the whole document so it can be dumped."""
    docs = []
    for p in sorted(DATA.glob("*/*.json")):
        if p.name.startswith("_"):
            continue
        docs.append((p, json.loads(p.read_text(encoding="utf-8"))))
    return docs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    if not (args.check or args.apply):
        ap.error("choose --check or --apply")

    docs = load_documents()
    items = [q for _p, d in docs for q in (d.get("questions") or [])]
    n_validate = sum(1 for _f, _q in V.load())
    print("bank: %d items (validate.load sees %d)" % (len(items), n_validate))
    if len(items) != n_validate:
        print("!! the two loaders disagree; refusing to continue")
        return 2

    mcq = [q for q in items if q.get("question_type") == "mcq"]
    keys = {q["id"]: cluster_keys(q) for q in mcq}
    flat = [k for ks in keys.values() for k in ks]
    c = Counter(flat)
    worst, wn = c.most_common(1)[0]
    print("\nBEFORE")
    print("   %d MCQ questions across %d clusters; keyed %s"
          % (len(flat), len(mcq), ", ".join("%s %d" % (k, c[k]) for k in sorted(c))))
    print("   largest single letter: %s at %d/%d = %.0f%%"
          % (worst, wn, len(flat), 100 * wn / len(flat)))
    mono = sorted(i for i, ks in keys.items() if len(set(ks)) == 1 and len(ks) > 1)
    print("   clusters keying every part at one letter: %d of %d" % (len(mono), len(mcq)))
    for i in mono:
        print("     %s (%s)" % (i, keys[i][0]))

    order = sorted(mono)
    plan = {cid: target_pattern(i) for i, cid in enumerate(order)}
    print("\nplanned keys (cluster -> a b c d e):")
    for cid in order:
        print("   %-16s %s" % (cid, " ".join(plan[cid])))

    byid = {q["id"]: q for q in items}
    print("\nfields outside `answer` that name an option (hand edit after --apply):")
    for cid in order:
        nf = named_fields(byid[cid])
        if nf:
            print("   %-16s %s" % (cid, " | ".join(nf)))

    if not args.apply:
        print("\n(check only; nothing written)")
        return 0

    print("\nrotating:")
    total = 0
    for cid in order:
        moved = rotate_item(byid[cid], dict(zip("abcde", plan[cid])))
        total += len(moved)
        if moved:
            print("   %-16s %s" % (cid, ", ".join("%s:%s->%s" % m for m in moved)))

    written = 0
    for p, d in docs:
        qs = d.get("questions") or []
        if not any(q.get("id") in plan for q in qs):
            continue
        new = json.dumps(d, indent=2, ensure_ascii=False) + "\n"
        if new != p.read_text(encoding="utf-8"):
            p.write_text(new, encoding="utf-8")
            written += 1
            print("   wrote %s" % p.relative_to(ROOT))
    print("\nparts rotated: %d   files written: %d" % (total, written))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
