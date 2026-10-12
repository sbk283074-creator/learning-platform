#!/usr/bin/env python3
"""Build chapters/00-how-to-use-this-book.md from the real programs in this directory.

    python3 tools/gen/00/gen.py

Nothing in the chapter's `text` fences is typed by hand: each one is the stdout of
the program beside it, captured with the same compiler the harness will later use.
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from genlib import Gen, assemble, fence  # noqa: E402

OUT = HERE.parent.parent.parent / "chapters" / "00-how-to-use-this-book.md"


def main() -> None:
    g = Gen(HERE)
    blocks = {
        "first_js": fence("js", "run", g.read("first.js"), g.run("first.js")),
        "first_ts": fence("ts", "run", g.read("first.ts"), g.run("first.ts")),
        "reject": fence("ts", "bad", g.read("reject.ts"), g.quote(g.bad("reject.ts"))),
    }
    assemble(HERE / "_chapter.template.md", OUT, blocks)


if __name__ == "__main__":
    main()
