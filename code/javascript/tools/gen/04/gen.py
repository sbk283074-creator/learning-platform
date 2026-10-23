#!/usr/bin/env python3
"""Build chapters/04-strings.md from the real programs in this directory.

    python3 tools/gen/04/gen.py
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from genlib import Gen, assemble, fence  # noqa: E402

OUT = HERE.parent.parent.parent / "chapters" / "04-strings.md"

JS_RUN = ["units", "astral", "normalize", "immutable", "indexing", "slice",
          "search", "pad", "split", "template", "compare",
          "truncate", "fix", "reverse",
          "sol1", "sol2", "sol3", "sol4", "sol5"]


def ts_diag(g: Gen, name: str) -> str:
    """A `tsc` diagnostic quoted from a real run, with the staged filename
    normalised to `Main.ts`.

    `genlib.bad()` stages the source under its *disk* name, so a block kept in
    `wrongkind.ts` would quote `wrongkind.ts(4,17):` while the reader's file is
    `Main.ts`. The harness strips the location before matching, so both compare
    equal -- but the fence displays what we put in it, and the reader's file is
    `Main.ts`.
    """
    return g.bad(name).replace(f"{name}(", "Main.ts(").strip()


def main() -> None:
    g = Gen(HERE)
    blocks = {name: fence("js", "run", g.read(f"{name}.js"), g.run(f"{name}.js"))
              for name in JS_RUN}

    blocks["assign"] = fence("js", "bad", g.read("assign.js"),
                             g.quote(g.bad("assign.js"), only=r"^TypeError:"))

    # The two halves of the checker's view: it can require a narrowing, and it
    # can reject a method that belongs to another type -- but it has nothing to
    # say about a `slice` that split a surrogate pair.
    blocks["typed_index"] = fence("ts", "bad", g.read("Main.ts"), ts_diag(g, "Main.ts"))
    blocks["typed_method"] = fence("ts", "bad", g.read("wrongkind.ts"),
                                   ts_diag(g, "wrongkind.ts"))

    assemble(HERE / "_chapter.template.md", OUT, blocks)


if __name__ == "__main__":
    main()
