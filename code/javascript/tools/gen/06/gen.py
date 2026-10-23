#!/usr/bin/env python3
"""Build chapters/06-control-flow.md from the real programs in this directory.

    python3 tools/gen/06/gen.py
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from genlib import Gen, assemble, fence  # noqa: E402

OUT = HERE.parent.parent.parent / "chapters" / "06-control-flow.md"

JS_RUN = ["branch", "shortcircuit", "switcher", "loops", "labels", "forin",
          "dispatch", "dispatch_fix",
          "sol1", "sol2", "sol3", "sol4", "sol5"]


def main() -> None:
    g = Gen(HERE)
    blocks = {name: fence("js", "run", g.read(f"{name}.js"), g.run(f"{name}.js"))
              for name in JS_RUN}

    # The union has three members and the switch handles two.  The checker
    # reports the *consequence* -- no ending return -- rather than naming the
    # missing case, which is the thing worth showing.
    blocks["typed_exhaustive"] = fence("ts", "bad", g.read("exhaustive.ts"),
                                       g.bad("exhaustive.ts")
                                       .replace("exhaustive.ts(", "Main.ts(").strip())
    blocks["typed_narrow"] = fence("ts", "run", g.read("narrow.ts"),
                                   g.run("narrow.ts"))

    assemble(HERE / "_chapter.template.md", OUT, blocks)


if __name__ == "__main__":
    main()
