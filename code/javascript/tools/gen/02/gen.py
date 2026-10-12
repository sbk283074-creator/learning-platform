#!/usr/bin/env python3
"""Build chapters/02-values-and-types.md from the real programs in this directory.

    python3 tools/gen/02/gen.py
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from genlib import Gen, assemble, fence  # noqa: E402

OUT = HERE.parent.parent.parent / "chapters" / "02-values-and-types.md"

JS_RUN = ["primitives", "nullundefined", "copy", "constobj", "freeze", "share", "shallow",
          "sol1", "sol2", "sol3", "sol4"]


def main() -> None:
    g = Gen(HERE)
    blocks = {name: fence("js", "run", g.read(f"{name}.js"), g.run(f"{name}.js"))
              for name in JS_RUN}
    blocks["reassign"] = fence("js", "bad", g.read("reassign.js"),
                               g.quote(g.bad("reassign.js"), only=r"^TypeError:"))
    assemble(HERE / "_chapter.template.md", OUT, blocks)


if __name__ == "__main__":
    main()
