#!/usr/bin/env python3
"""Build chapters/08-arrays.md from the real programs in this directory.

    python3 tools/gen/08/gen.py
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from genlib import Gen, assemble, fence  # noqa: E402

OUT = HERE.parent.parent.parent / "chapters" / "08-arrays.md"

JS_RUN = ["mutate", "iterate", "sortcmp", "find", "flatten", "holes",
          "pipeline", "pipeline_fix",
          "sol1", "sol2", "sol3", "sol4", "sol5"]


def main() -> None:
    g = Gen(HERE)
    blocks = {name: fence("js", "run", g.read(f"{name}.js"), g.run(f"{name}.js"))
              for name in JS_RUN}

    # A readonly parameter is the checker's immutability guarantee: the method
    # is rejected because it does not exist on the type, not because the call
    # is disallowed.
    blocks["typed_readonly"] = fence("ts", "bad", g.read("readonly.ts"),
                                     g.bad("readonly.ts")
                                     .replace("readonly.ts(", "Main.ts(").strip())
    blocks["typed_run"] = fence("ts", "run", g.read("typed.ts"),
                                g.run("typed.ts"))

    assemble(HERE / "_chapter.template.md", OUT, blocks)


if __name__ == "__main__":
    main()
