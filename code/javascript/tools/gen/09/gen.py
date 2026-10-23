#!/usr/bin/env python3
"""Build chapters/09-objects.md from the real programs in this directory.

    python3 tools/gen/09/gen.py
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from genlib import Gen, assemble, fence  # noqa: E402

OUT = HERE.parent.parent.parent / "chapters" / "09-objects.md"

JS_RUN = ["literal", "access", "destructure", "entries", "freeze",
          "merge", "merge_fix",
          "sol1", "sol2", "sol3", "sol4", "sol5"]


def main() -> None:
    g = Gen(HERE)
    blocks = {name: fence("js", "run", g.read(f"{name}.js"), g.run(f"{name}.js"))
              for name in JS_RUN}

    # A misspelled key: the checker names the property, and the emitted
    # JavaScript still runs and prints `undefined`.
    blocks["typed_records"] = fence("ts", "bad", g.read("records.ts"),
                                    g.bad("records.ts")
                                    .replace("records.ts(", "Main.ts(").strip())
    blocks["typed_run"] = fence("ts", "run", g.read("typed.ts"),
                                g.run("typed.ts"))

    assemble(HERE / "_chapter.template.md", OUT, blocks)


if __name__ == "__main__":
    main()
