#!/usr/bin/env python3
"""Build chapters/03-numbers.md from the real programs in this directory.

    python3 tools/gen/03/gen.py
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from genlib import Gen, assemble, fence  # noqa: E402

OUT = HERE.parent.parent.parent / "chapters" / "03-numbers.md"

JS_RUN = ["onetype", "binary", "epsilon", "safe", "bigint", "nan", "zeros",
          "parsing", "radix", "drift", "money", "rounding",
          "sol1", "sol2", "sol3", "sol4", "sol5"]


def main() -> None:
    g = Gen(HERE)
    blocks = {name: fence("js", "run", g.read(f"{name}.js"), g.run(f"{name}.js"))
              for name in JS_RUN}

    # The TypeScript half of the track: the same two facts, seen from the
    # checker. `float.ts` compiles and runs, because TypeScript has nothing
    # to say about representation; `Main.ts` is refused, because mixing
    # bigint and number is a *kind* error and that is the checker's job.
    blocks["typed"] = fence("ts", "run", g.read("float.ts"), g.run("float.ts"))
    blocks["mixing"] = fence("js", "bad", g.read("mixing.js"),
                             g.quote(g.bad("mixing.js"), only=r"^TypeError:"))
    blocks["typed_bad"] = fence("ts", "bad", g.read("Main.ts"), g.bad("Main.ts"))

    assemble(HERE / "_chapter.template.md", OUT, blocks)


if __name__ == "__main__":
    main()
