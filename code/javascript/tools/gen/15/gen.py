#!/usr/bin/env python3
"""Build chapters/15-the-event-loop.md from the real programs here.

    python3 tools/gen/15/gen.py

Every ordering example here is *fixed* rather than measured: no sleeps and
no timing values, so a transcript stays true on any machine.
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from genlib import Gen, assemble, fence  # noqa: E402

OUT = HERE.parent.parent.parent / "chapters" / "15-the-event-loop.md"

JS_RUN = ["order", "micro", "starve", "callback", "zalgo_bug", "zalgo_fix", "await",
          "sol1", "sol2", "sol3", "sol4", "sol5"]


def main() -> None:
    g = Gen(HERE)
    blocks = {name: fence("js", "run", g.read(f"{name}.js"), g.run(f"{name}.js"))
              for name in JS_RUN}

    # A throw from a timer has no caller, so the process dies.  The stack
    # trace is absolute temp paths and a version number; only the two lines
    # that are actually the lesson are quoted.
    blocks["async_throw"] = fence("js", "bad", g.read("async_throw.js"),
                                  g.quote(g.bad("async_throw.js"),
                                          only=r"^(this line runs|Error:)"))

    # A missing `await` is a type error, and at runtime it is a promise
    # where a number was expected.  Single-file blocks stage as Main.ts.
    blocks["nominal"] = fence("ts", "bad", g.read("nominal.ts"),
                              g.bad("nominal.ts")
                              .replace("nominal.ts(", "Main.ts(").strip())
    blocks["typed"] = fence("ts", "run", g.read("typed.ts"), g.run("typed.ts"))

    assemble(HERE / "_chapter.template.md", OUT, blocks)


if __name__ == "__main__":
    main()
