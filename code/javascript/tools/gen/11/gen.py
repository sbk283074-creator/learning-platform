#!/usr/bin/env python3
"""Build chapters/11-scope-and-hoisting.md from the real programs here.

    python3 tools/gen/11/gen.py
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from genlib import Gen, assemble, fence  # noqa: E402

OUT = HERE.parent.parent.parent / "chapters" / "11-scope-and-hoisting.md"

JS_RUN = ["scope", "hoist", "tdz", "shadow", "loops", "switch_tdz",
          "hoist_bug", "hoist_fix", "sol1", "sol2", "sol3", "sol4", "sol5"]


def main() -> None:
    g = Gen(HERE)
    blocks = {name: fence("js", "run", g.read(f"{name}.js"), g.run(f"{name}.js"))
              for name in JS_RUN}

    # An undeclared name is a *compile* error here, so the checker refuses the
    # program rather than letting it run and produce a wrong answer.  The
    # harness stages a single-file block as Main.ts, so the captured location
    # is normalised to match.
    blocks["nominal"] = fence("ts", "bad", g.read("nominal.ts"),
                              g.bad("nominal.ts")
                              .replace("nominal.ts(", "Main.ts(").strip())
    blocks["typed"] = fence("ts", "run", g.read("typed.ts"), g.run("typed.ts"))

    assemble(HERE / "_chapter.template.md", OUT, blocks)


if __name__ == "__main__":
    main()
