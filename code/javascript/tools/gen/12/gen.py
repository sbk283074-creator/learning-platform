#!/usr/bin/env python3
"""Build chapters/12-closures.md from the real programs here.

    python3 tools/gen/12/gen.py
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from genlib import Gen, assemble, fence  # noqa: E402

OUT = HERE.parent.parent.parent / "chapters" / "12-closures.md"

JS_RUN = ["counter", "binding", "partial", "memo", "weakkey",
          "once_bug", "once_fix", "sol1", "sol2", "sol3", "sol4", "sol5"]


def main() -> None:
    g = Gen(HERE)
    blocks = {name: fence("js", "run", g.read(f"{name}.js"), g.run(f"{name}.js"))
              for name in JS_RUN}

    # The closure body is where the checker enforces the type of the captured
    # variable.  Single-file blocks are staged as Main.ts by the harness, so
    # the captured location is normalised to match.
    blocks["nominal"] = fence("ts", "bad", g.read("nominal.ts"),
                              g.bad("nominal.ts")
                              .replace("nominal.ts(", "Main.ts(").strip())
    blocks["typed"] = fence("ts", "run", g.read("typed.ts"), g.run("typed.ts"))

    assemble(HERE / "_chapter.template.md", OUT, blocks)


if __name__ == "__main__":
    main()
