#!/usr/bin/env python3
"""Build chapters/05-equality.md from the real programs in this directory.

    python3 tools/gen/05/gen.py
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from genlib import Gen, assemble, fence  # noqa: E402

OUT = HERE.parent.parent.parent / "chapters" / "05-equality.md"

JS_RUN = ["falsy", "truthy", "coerce", "strict", "nullish", "collections",
          "switchy", "memo", "indexof", "convert",
          "env", "parse", "guard", "guard_fix",
          "sol1", "sol2", "sol3", "sol4", "sol5"]


def ts_diag(g: Gen, name: str) -> str:
    """A `tsc` diagnostic quoted from a real run, with the staged filename
    normalised to `Main.ts`.

    `genlib.bad()` stages the source under its *disk* name, so a block kept in
    `overlap.ts` would quote `overlap.ts(6,13):` while the reader's file is
    `Main.ts`. The harness strips the location before matching, so both compare
    equal -- but the fence displays what we put in it, and the reader's file is
    `Main.ts`.
    """
    return g.bad(name).replace(f"{name}(", "Main.ts(").strip()


def main() -> None:
    g = Gen(HERE)
    blocks = {name: fence("js", "run", g.read(f"{name}.js"), g.run(f"{name}.js"))
              for name in JS_RUN}

    # The checker's rule is type *overlap*, not `===`: it rejects `===` and `==`
    # across unrelated types with the same TS2367 -- and it accepts the
    # truthiness bug in `silent.ts` outright, which is the chapter's thesis.
    blocks["typed_overlap"] = fence("ts", "bad", g.read("overlap.ts"),
                                    ts_diag(g, "overlap.ts"))
    blocks["typed_silent"] = fence("ts", "run", g.read("silent.ts"),
                                   g.run("silent.ts"))

    assemble(HERE / "_chapter.template.md", OUT, blocks)


if __name__ == "__main__":
    main()
