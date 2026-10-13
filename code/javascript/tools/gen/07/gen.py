#!/usr/bin/env python3
"""Build chapters/07-functions.md from the real programs in this directory.

    python3 tools/gen/07/gen.py
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from genlib import Gen, assemble, fence  # noqa: E402

OUT = HERE.parent.parent.parent / "chapters" / "07-functions.md"

JS_RUN = ["forms", "params", "arrows", "thisrules", "bind", "pure", "higher",
          "registry", "registry_fix", "detached",
          "sol1", "sol2", "sol3", "sol4", "sol5"]


def main() -> None:
    g = Gen(HERE)
    blocks = {name: fence("js", "run", g.read(f"{name}.js"), g.run(f"{name}.js"))
              for name in JS_RUN}

    # A missing argument: the checker counts, the runtime returns NaN.
    blocks["typed_overload"] = fence("ts", "bad", g.read("overload.ts"),
                                     g.bad("overload.ts")
                                     .replace("overload.ts(", "Main.ts(").strip())
    blocks["typed_run"] = fence("ts", "run", g.read("typed.ts"),
                                g.run("typed.ts"))

    assemble(HERE / "_chapter.template.md", OUT, blocks)


if __name__ == "__main__":
    main()
