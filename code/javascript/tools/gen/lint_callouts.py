#!/usr/bin/env python3
"""Check the `:::` callouts in a chapter *template* before it is built.

The hazard this exists for: `:::scenario` may contain a `:::solution`, and the
pair is closed by ONE bare `:::`. A doubled closer still passes
`check-standard.py` -- whose only rule is "every opener has a closer somewhere
after it" -- but `build.py` then consumes up to the *first* bare `:::`, and the
rest of the callout is silently re-parsed as body text.

An *orphan* closer (a bare `:::` with no open callout) is the same bug seen from
the other side, and it is the one that is easiest to leave behind while editing.

    python3 tools/gen/lint_callouts.py tools/gen/08/_chapter.template.md
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

OPEN_RE = re.compile(r"^:::(\w+)\s*(.*)$")
CLOSE_RE = re.compile(r"^:::\s*$")


def check(path: Path) -> list[str]:
    """Balance the callouts, honouring the one nesting rule the house style has.

    `:::scenario Title` may contain a `:::solution`, and the pair is closed by a
    SINGLE bare `:::`.  So a `:::solution` whose innermost open callout is a
    `scenario` is a nested sub-block and must not push a frame of its own; a
    top-level `:::solution Exercise 3` must."""
    problems: list[str] = []
    stack: list[tuple[int, str]] = []
    for n, line in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
        if CLOSE_RE.match(line):
            if not stack:
                problems.append(f"{path}:{n}: orphan closer `:::` with no open callout")
                continue
            stack.pop()
            continue
        m = OPEN_RE.match(line)
        if not m:
            continue
        kind = m.group(1)
        if kind == "solution" and stack and stack[-1][1] == "scenario":
            continue                      # nested: the scenario's closer covers it
        stack.append((n, kind))
    for n, kind in stack:
        problems.append(f"{path}:{n}: `:::{kind}` is never closed")
    return problems


def main(argv: list[str]) -> int:
    targets: list[Path] = []
    for a in argv:
        p = Path(a)
        targets.extend(sorted(p.rglob("*.template.md")) if p.is_dir() else [p])
    if not targets:
        print("usage: lint_callouts.py <template.md | directory> [...]")
        return 2
    bad = 0
    for t in targets:
        problems = check(t)
        if problems:
            bad += 1
            for p in problems:
                print("FAIL " + p)
        else:
            print(f"ok   {t.parent.name}/{t.name}")
    print(f"\n{len(targets) - bad}/{len(targets)} template(s) have balanced callouts")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
