"""Rewrite LaTeX in figure labels as plain text.

build.py inlines MathJax with inlineMath empty and "$...$" registered as
*display* math. MathJax used to reach inside an <svg> and replace the "$...$"
with an <mjx-container>, an HTML element that cannot render inside SVG, so the
mathematics was deleted from the figure. "svg" is now in skipHtmlTags, which
stops the deletion -- but the label then shows a literal "$\\Pi_1$", which is
not readable either.

A figure label is drawn by the SVG renderer, not by MathJax, so it can only
carry plain text. This tool converts the constructs actually used in these
figures -- Greek letters, operators, subscripts and superscripts -- into the
nearest Unicode, and strips the delimiters. Anything it does not recognise it
leaves alone and reports, so an unknown command shows up in the review rather
than being silently dropped.

    python3 tools/plain_figure_labels.py --check    # show the rewrites
    python3 tools/plain_figure_labels.py --apply    # write them

Only <text> content inside a figure is touched. Question prose keeps its "$"
delimiters, which MathJax does typeset.
"""

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import validate as V  # noqa: E402

TEXT = re.compile(r"(<text\b[^>]*>)(.*?)(</text>)", re.S)
CMD = re.compile(r"\\([a-zA-Z]+)")
WRAP = re.compile(r"\\(?:mathbf|mathrm|mathit|text|operatorname)\{([^{}]*)\}")

GREEK = {
    "Pi": "Π", "pi": "π", "theta": "θ", "vartheta": "ϑ", "phi": "φ",
    "varphi": "φ", "Delta": "Δ", "delta": "δ", "mu": "μ", "lambda": "λ",
    "alpha": "α", "beta": "β", "gamma": "γ", "sigma": "σ", "Sigma": "Σ",
    "omega": "ω", "Omega": "Ω", "tau": "τ", "rho": "ρ", "eta": "η",
    "epsilon": "ε", "zeta": "ζ", "nu": "ν", "xi": "ξ", "psi": "ψ",
}
OPS = {
    "times": "×", "cap": "∩", "cup": "∪", "cdot": "·", "approx": "≈",
    "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥", "ne": "≠", "neq": "≠",
    "pm": "±", "to": "→", "rightarrow": "→", "leftarrow": "←",
    "infty": "∞", "propto": "∝", "sqrt": "√", "circ": "°", "degree": "°",
    "sum": "Σ", "int": "∫", "partial": "∂", "nabla": "∇", "ell": "ℓ",
    "hbar": "ħ", "angstrom": "Å",
}
# Sub/superscripts are converted for digits only. A letter subscript stays a
# visible underscore ("T_eff", "V_s"): Unicode has no subscript b or f, so a
# partial map would render "T_eff" as the confusing "Tₑff".
SUB = dict(zip("0123456789", "₀₁₂₃₄₅₆₇₈₉"))
SUP = dict(zip("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹"))
SUP.update({"+": "⁺", "-": "⁻"})


def _run(s, table):
    """Map a whole run to sub/superscripts, or leave it if any char is missing."""
    if s and all(c in table for c in s):
        return "".join(table[c] for c in s)
    return None


def plain(s):
    """Plain-text form of one label, plus a list of things left alone."""
    unknown = []
    out = WRAP.sub(lambda m: m.group(1), s)
    out = out.replace("\\%", "%").replace("\\&", "&").replace("\\_", "_")
    out = out.replace("\\,", " ").replace("\\;", " ").replace("\\ ", " ")

    def sub_braced(m):
        r = _run(m.group(1), SUB)
        return r if r else "_" + m.group(1)

    def sup_braced(m):
        r = _run(m.group(1), SUP)
        return r if r else "^" + m.group(1)

    out = re.sub(r"_\{([^{}]*)\}", sub_braced, out)
    out = re.sub(r"\^\{([^{}]*)\}", sup_braced, out)
    out = re.sub(r"_([0-9a-zA-Z])", lambda m: SUB.get(m.group(1),
                                                     "_" + m.group(1)), out)
    out = re.sub(r"\^([0-9+\-])", lambda m: SUP.get(m.group(1),
                                                    "^" + m.group(1)), out)

    def cmd(m):
        name = m.group(1)
        if name in GREEK:
            return GREEK[name]
        if name in OPS:
            return OPS[name]
        unknown.append("\\" + name)
        return "\\" + name

    out = CMD.sub(cmd, out)
    out = out.replace("$", "")
    out = re.sub(r"\s{2,}", " ", out).strip()
    return out, unknown


def rewrite_figure(content):
    """Return (new content, [(old, new)] label rewrites, [unknown commands])."""
    edits, unknown = [], []

    def one(m):
        old = m.group(2)
        if "$" not in old and "\\" not in old:
            return m.group(0)
        new, unk = plain(old)
        unknown.extend(unk)
        if new != old:
            edits.append((old, new))
        return m.group(1) + new + m.group(3)

    return TEXT.sub(one, content), edits, unknown


def documents():
    """Every data file, as a parsed document, keyed by path."""
    out = {}
    for path in sorted(V.DATA.glob("*/*.json")):
        if path.name.startswith("_"):
            continue
        out[path] = json.loads(path.read_text(encoding="utf-8"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--apply", action="store_true")
    args = ap.parse_args(argv)

    docs = documents()
    total_items = total_labels = 0
    all_unknown = []
    changed_files = 0
    for path, doc in docs.items():
        touched = 0
        for q in doc.get("questions", []):
            fig = q.get("figure") or {}
            if fig.get("type") != "svg":
                continue
            content = fig.get("content") or ""
            new, edits, unknown = rewrite_figure(content)
            if not edits and not unknown:
                continue
            total_items += 1
            total_labels += len(edits)
            all_unknown.extend((q["id"], u) for u in unknown)
            print("\n%s  (%s)" % (q["id"], path.name))
            for old_label, new_label in edits:
                print("   %-52r -> %r" % (old_label, new_label))
            if unknown:
                print("   UNKNOWN: %s" % ", ".join(sorted(set(unknown))))
            if args.apply:
                # The rewrite may only ever touch <text> content. Assert it
                # here rather than trusting the regex: a loop variable named
                # `new` once shadowed the rewritten figure and wrote a single
                # label as the whole figure, silently deleting the drawing.
                if not new.lstrip().startswith("<svg") or len(new) < len(content) // 2:
                    raise SystemExit(
                        "REFUSING: rewrite of %s does not look like an SVG "
                        "(%d -> %d bytes)" % (q["id"], len(content), len(new)))
                fig["content"] = new
                touched += 1
        if args.apply and touched:
            path.write_text(json.dumps(doc, indent=2, ensure_ascii=False)
                            + "\n", encoding="utf-8")
            changed_files += 1

    print("\n" + "-" * 74)
    print("figures rewritten : %d" % total_items)
    print("labels rewritten  : %d" % total_labels)
    print("unrecognised cmds : %d" % len(all_unknown))
    if args.apply:
        print("files written     : %d" % changed_files)
    else:
        print("(dry run -- pass --apply to write)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
