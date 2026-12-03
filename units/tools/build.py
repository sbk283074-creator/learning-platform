#!/usr/bin/env python3
"""Build the Unit Practice Papers space from units/data/.

    python3 units/tools/build.py            # build every live unit + the index

Input : units/data/manifest.json  (which units exist, which are live, where the
                                   source document lives)
        units/data/unit-N.json    (written by tools/extract_unit.py)
Output: units/index.html
        units/unit-N.html

Adding a unit is three steps and no code: drop the .docx in units/files/, run
extract_unit.py, add a manifest entry with status "live", rebuild.

The builder is a gate as well as a generator.  It refuses to write if the JSON's
own counts disagree with the questions it holds, if a live unit's source document
is missing from disk (the download link is a promise), or if a page would be
written for a unit the manifest calls "planned".
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # units/
DATA = ROOT / "data"
CSS = ROOT / "assets" / "units.css"
JS = ROOT / "assets" / "units.js"
HUB = "../index.html"
WIDGET = "https://sbk283074-creator.github.io/learning-platform/assets/ai-widget.js?v=14"
WIDGET_SRC = ROOT.parent / "assets" / "ai-widget.js"

MATH = re.compile(r"\$[^$]*\$")
BARE_FUNC = re.compile(r"(?<![\\A-Za-z])(lim|log|ln|max|min|exp|gcd)(?![A-Za-z])")


def esc(s):
    return html.escape(s or "", quote=False)


def texify(s):
    """Escape for HTML, then turn bare function names inside $...$ into commands.

    The paper writes \\lim and \\log as plain words inside its equations, which
    MathJax renders as three italic variables.  This is a rendering fix, not a
    content edit -- the JSON keeps what the document said.
    """
    def fix(m):
        return "$" + BARE_FUNC.sub(lambda k: "\\" + k.group(1), m.group(0)[1:-1]) + "$"
    return MATH.sub(fix, esc(s))


# ------------------------------------------------------- class-consistency gate
#
# Why this exists: on 2026-10-06 the unit page rendered 107 elements matching
# `.q` for 100 questions.  The shared assets/ai-widget.js injects its own DOM
# into every page and uses a few BARE class names -- `q` for its quota chip,
# plus `chip`, `meta`, `on` -- beside its own dp-ai-*.  Our `.q` styled the
# widget's chip and querySelectorAll(".q") counted it, so the progress counter
# and both filters were wrong.  No other gate could see it: the HTML was valid,
# the JSON was right, the marks added up.
#
# Every class this space owns is now prefixed `u-`.  These three checks keep it
# that way, and each one catches a failure that is otherwise invisible:
#   1. the script drives a class no element carries  -> the feature silently dies
#   2. a page emits a class the stylesheet never styles -> a rename missed a file
#   3. we share a class name with the shared widget  -> the collision returns
#
# The third is the only one that needs the widget; it is skipped if the file is
# not on disk (e.g. a partial checkout) rather than pretending to have checked.
CSS_CLASS = re.compile(r"\.([a-zA-Z][\w-]*)")
HTML_CLASS = re.compile(r"""class=["']([^"']*)["']""")   # build.py emits both quote styles
COMMENT = re.compile(r"<!--.*?-->", re.S)
JS_QUERY = re.compile(r'(?:querySelectorAll|querySelector|closest)\(\s*"([^"]*)"')
JS_TOGGLE = re.compile(r'classList\.(?:add|toggle|remove)\(\s*"([^"]*)"')

# Bare class names the widget emits that a scan of `class="..."` alone misses
# (it builds `class="dp-ai-urow' + (pick ? " on" : "")` by concatenation).
WIDGET_BARE = {"q", "chip", "meta", "on"}

# Classes the script adds at runtime.  They are deliberately absent from the
# built HTML, so "the script drives it but nothing carries it" must not fire.
RUNTIME_ONLY = {"udone", "uhide"}

# Classes a page emits on purpose with no rule of their own -- each needs a
# stated reason, because an unstyled class is normally a rename that did not
# reach every file.
UNSTYLED_OK = {
    "uaskai": "takes .umini's look; the class is only a click hook",
    "ucount": "the counter inherits .uprogress's type and colour",
    "uprint-btn": "takes .ubtn's look; the class is only a click hook",
    "ureset-btn": "takes .ubtn's look; the class is only a click hook",
}


def widget_bare_classes():
    """Unprefixed class names the shared widget puts into the page."""
    if not WIDGET_SRC.exists():
        return None                      # cannot check -- say so, do not pass
    src = WIDGET_SRC.read_text(encoding="utf-8")
    seen = set()
    for m in re.finditer(r'class="([^"\'+]*)"', src):
        seen.update(m.group(1).split())
    for m in re.finditer(r"class=\"([^\"']*?)['\"]\s*\+", src):
        seen.update(m.group(1).split())
    for m in re.finditer(r"classList\.(?:add|toggle|remove)\(([^)]*)\)", src):
        seen.update(re.findall(r'["\']([a-zA-Z][\w-]*)["\']', m.group(1)))
    return {c for c in seen if not c.startswith("dp-ai")} | WIDGET_BARE


def bare_html(html_text):
    """The page with its comments removed.

    Both gates below scan for tags and class attributes.  A comment that talks
    *about* a tag -- the note above the body open tag mentions `<body>` -- is
    otherwise read as markup, which is how a correct page gets reported broken.
    """
    return COMMENT.sub("", html_text)


def class_gate(html_text, css_text, js_text, where, check_driven=True):
    problems = []
    html_text = bare_html(html_text)
    styled = set(CSS_CLASS.findall(css_text))
    emitted = set()
    for m in HTML_CLASS.finditer(html_text):
        emitted.update(m.group(1).split())

    driven = set()
    for m in JS_QUERY.finditer(js_text):
        driven.update(re.findall(r"\.([a-zA-Z][\w-]*)", m.group(1)))
    driven.update(JS_TOGGLE.findall(js_text))

    if check_driven:
        for c in sorted(driven - emitted - RUNTIME_ONLY):
            problems.append("%s: units.js drives .%s but no element carries it" % (where, c))
    for c in sorted(emitted - styled - set(UNSTYLED_OK)):
        problems.append("%s: the page emits .%s but units.css never styles it" % (where, c))

    bare = widget_bare_classes()
    if bare is None:
        print("  note: %s not on disk -- widget class-collision check skipped" % WIDGET_SRC.name)
    else:
        for c in sorted((emitted | driven) & bare):
            problems.append("%s: .%s is also a bare class of the shared ai-widget.js" % (where, c))
    return problems


def page(title, body, *, desc=""):
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<script>
/* Read the hub's theme before first paint, or a dark-mode reader gets a white
   flash on every navigation.  The hub stores it JSON-encoded under "dp.theme"
   (see assets/js/app.js), so it must be parsed, not compared raw.  This has to
   sit ABOVE the stylesheet: a classic script blocks on a pending <link>, so
   putting it below would apply the theme only after the first paint. */
(function(){try{var t=JSON.parse(localStorage.getItem("dp.theme")||'"light"');
if(t==="dark")document.documentElement.setAttribute("data-theme","dark");}catch(e){}})();
</script>
<link rel="stylesheet" href="assets/units.css">
<script>
window.MathJax={tex:{inlineMath:[['$','$']],displayMath:[['$$','$$']]},
  svg:{fontCache:'global'},options:{enableMenu:false}};
</script>
<script>
(function(){function f(){var s=document.createElement('script');
s.src='https://unpkg.com/mathjax@3/es5/tex-mml-chtml.js';s.async=true;document.head.appendChild(s);}
window.mjFallback=f;})();
</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js" onerror="mjFallback()"></script>
</head>
<!-- the caller supplies the whole body open tag: `body` on its own for the
     index, `body data-unit="unit-N"` for a paper.  units.js reads data-unit to
     pick the localStorage bucket, so a paper whose <body> does not carry it
     silently files every unit's progress under one key. -->
<%s>
%s
<script src="assets/units.js"></script>
<script src="%s" defer></script>
</body>
</html>
""" % (esc(title), esc(desc), body[0], body[1], WIDGET)


def topbar(right=""):
    return """<div class="utopbar">
  <span class="brand"><a href="%s">DP Learning</a> / Unit Practice Papers</span>
  <span class="spacer"></span>
  <span class="uchip">Math AA HL</span>
  %s
  <button class="uchip utheme-btn" type="button" aria-label="Toggle theme" title="Toggle theme">&#9789;</button>
</div>""" % (HUB, right)


# ------------------------------------------------------------------ unit page
def unit_page(unit, data):
    meta, sections, questions = data["meta"], data["sections"], data["questions"]
    counts = data["counts"]
    src = unit["source"]

    body = [topbar('<a class="uchip" href="index.html">All units</a>')]
    b = body.append

    b('<div class="uwrap">')
    b('<div class="uhero">')
    b('<div class="ueyebrow">Unit %d &middot; Mathematics: analysis and approaches HL</div>' % unit["number"])
    b("<h1>Unit %d &mdash; %s</h1>" % (unit["number"], esc(unit["title"])))
    b('<p class="ulede">%s</p>' % esc(unit.get("lede") or meta.get("subtitle") or ""))
    b('<div class="ustats">')
    for v, k in [(counts["questions"], "questions"), (counts["parts"], "parts"),
                 (counts["marks"], "marks"), (len(sections), "sections"),
                 (counts["gdc_required"], "need a GDC")]:
        b('<div class="ustat"><div class="v">%s</div><div class="k">%s</div></div>' % (v, k))
    b("</div>")
    b('<div class="actions">')
    b('<a class="ubtn primary" href="%s" download>&darr;&nbsp; Download the paper (.docx)</a>'
      % esc(src["path"]))
    b('<button class="ubtn uprint-btn" type="button">Print / save as PDF</button>')
    b('<button class="ubtn ureset-btn" type="button">Reset progress</button>')
    b("</div></div>")

    if meta.get("scope") or meta.get("instructions"):
        b('<details class="unote" open><summary>Scope and instructions</summary><div class="unote-body">')
        for para in meta.get("scope", []):
            b("<p>%s</p>" % texify(para))
        if meta.get("instructions"):
            b("<ul>")
            for para in meta["instructions"]:
                b("<li>%s</li>" % texify(para))
            b("</ul>")
        b("</div></details>")

    b('<div class="utoolbar">')
    b('<div class="useg">'
      '<button type="button" data-filter="all" class="uon">All questions</button>'
      '<button type="button" data-filter="todo">Still to do</button>'
      '<button type="button" data-filter="gdc">GDC required</button>'
      "</div>")
    b('<div class="uprogress"><span class="utrack"><i></i></span>'
      '<span class="ucount">0 / %d done</span></div>' % len(questions))
    b('<span class="spacer" style="flex:1"></span>')
    b('<span class="uchip">Source: %s</span>' % esc(src["label"]))
    b("</div>")

    by_n = {q["n"]: q for q in questions}
    for s in sections:
        lo, hi = [int(x) for x in re.split(r"[\u2013\-]", s["range"])]
        b('<section class="usection" id="section-%s">' % s["letter"].lower())
        b("<header><span class='uletter'>%s</span><h2>%s</h2>"
          "<span class='urange'>Questions %s &middot; %d marks</span></header>"
          % (s["letter"], esc(s["title"]), s["range"],
             sum(by_n[n]["marks"] for n in range(lo, hi + 1) if n in by_n)))
        if s["blurb"]:
            b('<p class="ublurb">%s</p>' % texify(s["blurb"]))
        for n in range(lo, hi + 1):
            q = by_n.get(n)
            if not q:
                continue
            b('<article class="uq" id="q%d" data-q="%d" data-gdc="%s">'
              % (n, n, esc(q["gdc"] or "")))
            b('<div class="uq-head">')
            b('<span class="unum">Question %d</span>' % n)
            b('<span class="umarks">%d marks</span>' % q["marks"])
            if q["gdc"]:
                b('<span class="%s">%s</span>'
                  % ("ugdc ugdc-req" if q["gdc"] == "GDC REQUIRED" else "ugdc",
                     esc(q["gdc"])))
            b('<span class="ugrow"></span>')
            b('<button class="umini uaskai" type="button">Ask AI</button>')
            b('<button class="umini udone-btn" type="button" aria-pressed="false">Mark done</button>')
            b("</div>")
            if q["stem"]:
                b('<p class="ustem">%s</p>' % texify(q["stem"]))
            b('<ul class="uparts">')
            for p in q["parts"]:
                b("<li><span class='ulab'>(%s)</span><span class='utxt'>%s</span>"
                  "<span class='um'>[%d]</span></li>" % (esc(p["label"]), texify(p["text"]), p["marks"]))
            b("</ul></article>")
        b("</section>")

    b('<footer class="ufoot">')
    b("<p><b>Total: %d marks over %d questions.</b> The original document is always "
      "available: <a href=\"%s\" download>%s</a>.</p>"
      % (counts["marks"], counts["questions"], esc(src["path"]), esc(src["label"])))
    b("<p>This paper draws only on Unit %d content. Progress is stored in this browser "
      "only.</p>" % unit["number"])
    b("</footer></div>")

    return page("Unit %d — %s · Math AA HL" % (unit["number"], unit["title"]),
                ("body data-unit=\"%s\"" % unit["id"], "\n".join(body)),
                desc="%d-question Unit %d practice paper for IB Mathematics AA HL: %s."
                     % (counts["questions"], unit["number"], unit["title"]))


# ----------------------------------------------------------------- index page
def index_page(man):
    units = man["units"]
    live = [u for u in units if u["status"] == "live"]
    body = [topbar('<a class="uchip" href="%s">All spaces</a>' % HUB)]
    b = body.append
    b('<div class="uwrap">')
    b('<div class="uhero">')
    b('<div class="ueyebrow">%s</div>' % esc(man["subject_short"]))
    b("<h1>Unit Practice Papers</h1>")
    b('<p class="ulede">%s</p>' % esc(man["blurb"]))
    live_q = 0
    for u in live:
        d = json.loads((DATA / Path(u["data"]).name).read_text(encoding="utf-8"))
        live_q += d["counts"]["questions"]
    b('<div class="ustats">')
    for v, k in [(len(units), "units on the plan"), (len(live), "published"),
                 (live_q, "questions ready")]:
        b('<div class="ustat"><div class="v">%s</div><div class="k">%s</div></div>' % (v, k))
    b("</div></div>")

    b('<div class="ugrid">')
    for u in units:
        if u["status"] == "live":
            d = json.loads((DATA / Path(u["data"]).name).read_text(encoding="utf-8"))
            c = d["counts"]
            b('<a class="ucard" href="%s">' % esc(u["page"]))
            b('<div class="no">UNIT %d</div>' % u["number"])
            b("<h3>%s</h3>" % esc(u["title"]))
            b('<div class="umeta">%d questions &middot; %d parts &middot; %d marks</div>'
              % (c["questions"], c["parts"], c["marks"]))
            b('<div class="utags">')
            for t in u.get("topics", [])[:5]:
                b('<span class="utag">%s</span>' % esc(t))
            b("</div></a>")
        else:
            b('<div class="ucard uplanned">')
            b('<div class="no">UNIT %d</div>' % u["number"])
            b("<h3>%s</h3>" % esc(u["title"]))
            b('<div class="umeta">%s</div>' % esc(u.get("note") or ""))
            b('<div class="utags"><span class="usoon">Not published yet</span></div>')
            b("</div>")
    b("</div>")

    b('<div class="upanel"><h2>How this space works</h2>'
      "<p>Each unit is one complete practice paper written for that unit's syllabus content "
      "only &mdash; no material borrowed from later units, and no difficulty that comes from "
      "being outside the course. The reasoning is what is hard.</p>"
      "<ul>"
      "<li><b>Every paper is downloadable.</b> The .docx the paper was written in sits beside "
      "the page, so you can print it, annotate it or work on paper.</li>"
      "<li><b>Progress is per question.</b> Mark a question done and it is remembered in this "
      "browser; <i>Still to do</i> hides everything you have finished.</li>"
      "<li><b>Ask AI is per question.</b> It sends that question's own text, so the answer "
      "starts from the question rather than from a description of it.</li>"
      "<li>New units appear here as they arrive, in the order of the course.</li>"
      "</ul></div>")

    b('<footer class="ufoot"><p>Source papers are the property of their author and are '
      "reproduced here for personal study.</p></footer>")
    b("</div>")
    return page("Unit Practice Papers · Math AA HL",
                ("body", "\n".join(body)),
                desc="Unit-by-unit practice papers for IB Mathematics AA HL, with every "
                     "source document available to download.")


def main():
    man = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    problems = []
    css_text = CSS.read_text(encoding="utf-8")
    js_text = JS.read_text(encoding="utf-8")
    pages = []                     # (path, html) -- written only if everything passes

    for u in man["units"]:
        path = DATA / Path(u["data"]).name if u.get("data") else None
        if u["status"] != "live":
            if path and path.exists():
                problems.append("%s is marked planned but %s exists" % (u["id"], path.name))
            continue
        if not path or not path.exists():
            problems.append("%s is live but %s is missing" % (u["id"], u.get("data")))
            continue
        d = json.loads(path.read_text(encoding="utf-8"))
        qs = d["questions"]
        if d["counts"]["questions"] != len(qs):
            problems.append("%s: counts.questions %d != %d items"
                            % (u["id"], d["counts"]["questions"], len(qs)))
        if d["counts"]["marks"] != sum(q["marks"] for q in qs):
            problems.append("%s: counts.marks disagrees with the items" % u["id"])
        if d["meta"].get("total_marks") and d["counts"]["marks"] != d["meta"]["total_marks"]:
            problems.append("%s: counts.marks %d != the paper's stated %d"
                            % (u["id"], d["counts"]["marks"], d["meta"]["total_marks"]))
        src = ROOT / u["source"]["path"]
        if not src.exists():
            problems.append("%s: the download %s is not on disk" % (u["id"], u["source"]["path"]))
        elif src.stat().st_size != u["source"]["bytes"]:
            problems.append("%s: %s is %d bytes, manifest says %d"
                            % (u["id"], src.name, src.stat().st_size, u["source"]["bytes"]))
        html_text = unit_page(u, d)
        # units.js buckets progress by the body's data-unit.  If it is missing
        # the script falls back to "unit-1", so every unit would share one
        # bucket and Unit 2 would appear already half-finished.  The page must
        # say which unit it is.
        m = re.search(r"<body([^>]*)>", bare_html(html_text))
        tags = re.findall(r"<body[^>]*>", bare_html(html_text))
        if len(tags) != 1:
            problems.append("%s: expected exactly one <body> tag, found %d" % (u["page"], len(tags)))
        elif 'data-unit="%s"' % u["id"] not in m.group(1):
            problems.append("%s: <body> does not carry data-unit=%s (found <%s>)"
                            % (u["page"], u["id"], tags[0]))
        problems += class_gate(html_text, css_text, js_text, u["page"])
        pages.append((ROOT / u["page"], html_text))

    index_html = index_page(man)
    # the script is loaded on the index too, but its targets live on a unit page
    problems += class_gate(index_html, css_text, js_text, "index.html", check_driven=False)
    pages.append((ROOT / "index.html", index_html))

    if problems:
        print("REFUSING TO WRITE -- %d problem(s):" % len(problems))
        for p in problems:
            print("  - %s" % p)
        return 1

    for out, html_text in pages:
        out.write_text(html_text, encoding="utf-8")
        print("wrote units/%s (%d bytes)" % (out.name, out.stat().st_size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
