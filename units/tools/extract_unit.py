#!/usr/bin/env python3
"""Read a unit practice-paper .docx into units/data/unit-N.json.

Two jobs, both here because they are useless apart:

1. Read the .docx.  The local editor SDK renders every Word equation as the
   literal text ``[Math]``, and these papers keep *all* their mathematics in OMML
   equations (word/media is empty -- there is not one image in the file), so the
   routed reader returns "The first three terms are [Math], [Math] and [Math]".
   The only faithful read is to walk word/document.xml and convert the OMML
   ourselves.  Only the constructs these papers use are handled: m:r/m:t, m:sSup,
   m:sSub, m:sSubSup, m:f, m:nary, m:rad, m:d.

2. Parse the paper's own structure: sections, question headers with their stated
   maximum marks, the NO GDC / GDC REQUIRED flag, the stem and the lettered parts
   with the mark in brackets at the end of each.

The parser is a gate, not a best effort.  It refuses to write unless the question
numbers run 1..N with no gap, every question's parts sum to the maximum printed in
its own header, and the grand total equals the total the paper states on its front
page.  A silent mis-parse would put a wrong paper in front of a student.

USAGE
    python3 units/tools/extract_unit.py <paper.docx> units/data/unit-1.json
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"

NARY = {"\u2211": r"\sum", "\u222b": r"\int", "\u220f": r"\prod", "\u222e": r"\oint"}

Q_RE = re.compile(r"^Question\s+(\d+)\s*\[Maximum marks:\s*(\d+)\]")
PART_RE = re.compile(r"^\(([a-h])\)\s*(.*?)\s*\[(\d+)\]\s*$")
SECTION_RE = re.compile(r"^Section\s+([A-E])\s*-\s*(.+?)\s*\(Questions?\s+([\d\u2013\-]+)\)")
TOTAL_RE = re.compile(r"^Total marks for the paper:\s*(\d+)")


# ---------------------------------------------------------------- OMML -> LaTeX
def omml(node):
    tag = node.tag
    if tag in (M + "oMath", M + "e", M + "num", M + "den"):
        return "".join(omml(c) for c in node)
    if tag == M + "r":
        return "".join(t.text or "" for t in node.iter(M + "t"))
    if tag == M + "sSup":
        base = "".join(omml(c) for c in node.findall(M + "e"))
        return "%s^{%s}" % (base, "".join(omml(c) for c in node.findall(M + "sup")))
    if tag == M + "sSub":
        base = "".join(omml(c) for c in node.findall(M + "e"))
        return "%s_{%s}" % (base, "".join(omml(c) for c in node.findall(M + "sub")))
    if tag == M + "sSubSup":
        base = "".join(omml(c) for c in node.findall(M + "e"))
        sub = "".join(omml(c) for c in node.findall(M + "sub"))
        sup = "".join(omml(c) for c in node.findall(M + "sup"))
        return "%s_{%s}^{%s}" % (base, sub, sup)
    if tag == M + "f":
        return r"\frac{%s}{%s}" % ("".join(omml(c) for c in node.findall(M + "num")),
                                   "".join(omml(c) for c in node.findall(M + "den")))
    if tag == M + "nary":
        pr = node.find(M + "naryPr")
        chr_ = "\u2211"
        if pr is not None:
            c = pr.find(M + "chr")
            if c is not None:
                chr_ = c.get(M + "val") or chr_
        out = NARY.get(chr_, chr_)
        sub = "".join(omml(c) for c in node.findall(M + "sub"))
        sup = "".join(omml(c) for c in node.findall(M + "sup"))
        if sub:
            out += "_{%s}" % sub
        if sup:
            out += "^{%s}" % sup
        return out + " " + "".join(omml(c) for c in node.findall(M + "e"))
    if tag == M + "rad":
        pr = node.find(M + "radPr")
        hide = pr is not None and pr.find(M + "degHide") is not None
        deg = "".join(omml(c) for c in node.findall(M + "deg"))
        body = "".join(omml(c) for c in node.findall(M + "e"))
        return r"\sqrt[%s]{%s}" % (deg, body) if deg and not hide else r"\sqrt{%s}" % body
    if tag == M + "d":
        pr = node.find(M + "dPr")
        beg, end = "(", ")"
        if pr is not None:
            b, e = pr.find(M + "begChr"), pr.find(M + "endChr")
            if b is not None:
                beg = b.get(M + "val") or ""
            if e is not None:
                end = e.get(M + "val") or ""
        return r"\left%s %s \right%s" % (beg, "".join(omml(c) for c in node.findall(M + "e")), end)
    return "".join(omml(c) for c in node)


def paragraph_text(p):
    """One w:p as plain text, each m:oMath replaced by $...$."""
    out = []
    for child in p.iter():
        if child.tag == M + "oMath":
            out.append("$%s$" % omml(child))
            for sub in child.iter():
                if sub.tag == M + "t":
                    sub.text = ""
        elif child.tag == W + "t":
            out.append(child.text or "")
        elif child.tag in (W + "tab", W + "br"):
            out.append(" ")
    return re.sub(r"[ \t]+", " ", "".join(out)).strip()


def read_docx(path):
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    body = root.find(W + "body")
    return [paragraph_text(p) for p in body.findall(W + "p")]


# ------------------------------------------------------------------- structure
def parse(lines):
    meta = {"title": "", "subtitle": "", "total_marks": None, "scope": [], "instructions": []}
    sections, questions = [], []
    cur = cur_section = None
    mode = None

    for raw in lines:
        line = raw.strip()
        if not line:
            continue

        m = TOTAL_RE.match(line)
        if m:
            meta["total_marks"] = int(m.group(1))
            mode = None
            continue

        m = SECTION_RE.match(line)
        if m:
            cur = None                      # the blurb belongs to the section, not to Q(n-1)
            cur_section = {"letter": m.group(1), "title": m.group(2),
                           "range": m.group(3), "blurb": ""}
            sections.append(cur_section)
            mode = "section_blurb"
            continue

        m = Q_RE.match(line)
        if m:
            cur = {"n": int(m.group(1)), "marks": int(m.group(2)), "gdc": None,
                   "stem": [], "parts": []}
            questions.append(cur)
            mode = "stem"
            continue

        if line in ("NO GDC", "GDC REQUIRED"):
            if cur is not None:
                cur["gdc"] = line
            continue

        m = PART_RE.match(line)
        if m and cur is not None:
            cur["parts"].append({"label": m.group(1), "text": m.group(2), "marks": int(m.group(3))})
            mode = "part"
            continue

        if cur is None:
            if mode == "section_blurb" and cur_section is not None:
                cur_section["blurb"] = (cur_section["blurb"] + " " + line).strip()
            elif not meta["title"]:
                meta["title"] = line
            elif not meta["subtitle"]:
                meta["subtitle"] = line
            elif line == "Scope of this paper":
                mode = "scope"
            elif line == "Instructions to students":
                mode = "instructions"
            elif mode == "scope":
                meta["scope"].append(line)
            elif mode == "instructions":
                meta["instructions"].append(line)
            continue

        if mode == "part" and cur["parts"]:
            cur["parts"][-1]["text"] += " " + line
        else:
            cur["stem"].append(line)

    for q in questions:
        q["stem"] = " ".join(q["stem"]).strip()
        if q["marks"] == 0 and q["parts"]:
            q["marks"] = sum(p["marks"] for p in q["parts"])
    return meta, sections, questions


def main():
    if len(sys.argv) != 3:
        print(__doc__.strip().splitlines()[-1])
        return 2
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    meta, sections, questions = parse(read_docx(src))

    problems, open_at_a = [], []
    if [q["n"] for q in questions] != list(range(1, len(questions) + 1)):
        problems.append("question numbers are not 1..N with no gap")
    total = 0
    for q in questions:
        pm = sum(p["marks"] for p in q["parts"])
        if not q["parts"]:
            problems.append("Q%d: no parts parsed" % q["n"])
        elif pm != q["marks"]:
            problems.append("Q%d: parts sum to %d, header says %d" % (q["n"], pm, q["marks"]))
        if not q["stem"]:
            open_at_a.append(q["n"])        # legitimate: the question opens at part (a)
        total += q["marks"]
    if meta["total_marks"] is not None and total != meta["total_marks"]:
        problems.append("total marks %d != the %d the paper states" % (total, meta["total_marks"]))

    print("source          : %s" % src.name)
    print("questions       : %d" % len(questions))
    print("parts           : %d" % sum(len(q["parts"]) for q in questions))
    print("total marks     : %d" % total)
    print("sections        : %s" % ", ".join("%s %s" % (s["letter"], s["range"]) for s in sections))
    print("GDC flagged     : %d" % sum(1 for q in questions if q["gdc"]))
    print("opens at (a)    : %d" % len(open_at_a))
    if problems:
        print("\nREFUSING TO WRITE -- %d problem(s):" % len(problems))
        for p in problems:
            print("  - %s" % p)
        return 1

    payload = {
        "meta": meta,
        "sections": sections,
        "questions": questions,
        "counts": {
            "questions": len(questions),
            "parts": sum(len(q["parts"]) for q in questions),
            "marks": total,
            "gdc_required": sum(1 for q in questions if q["gdc"] == "GDC REQUIRED"),
            "no_gdc": sum(1 for q in questions if q["gdc"] == "NO GDC"),
        },
    }
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\nwrote %s (%d bytes)" % (dst, dst.stat().st_size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
