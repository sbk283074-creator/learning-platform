#!/usr/bin/env python3
"""Build chapters/13-iterators-and-generators.md from the real programs here.

    python3 tools/gen/13/gen.py
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from genlib import Gen, assemble, fence  # noqa: E402

OUT = HERE.parent.parent.parent / "chapters" / "13-iterators-and-generators.md"

JS_RUN = ["iterable", "generator", "lazy", "delegate", "close", "foreach_trap",
          "consumed_bug", "consumed_fix", "sol1", "sol2", "sol3", "sol4", "sol5"]


def main() -> None:
    g = Gen(HERE)
    blocks = {name: fence("js", "run", g.read(f"{name}.js"), g.run(f"{name}.js"))
              for name in JS_RUN}

    # A plain object has no Symbol.iterator, and the checker reports the
    # missing protocol by name.  Single-file blocks are staged as Main.ts.
    blocks["nominal"] = fence("ts", "bad", g.read("nominal.ts"),
                              g.bad("nominal.ts")
                              .replace("nominal.ts(", "Main.ts(").strip())
    blocks["typed"] = fence("ts", "run", g.read("typed.ts"), g.run("typed.ts"))

    assemble(HERE / "_chapter.template.md", OUT, blocks)


if __name__ == "__main__":
    main()
