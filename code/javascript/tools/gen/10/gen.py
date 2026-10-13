#!/usr/bin/env python3
"""Build chapters/10-classes-and-prototypes.md from the real programs here.

    python3 tools/gen/10/gen.py
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from genlib import Gen, assemble, fence  # noqa: E402

OUT = HERE.parent.parent.parent / "chapters" / "10-classes-and-prototypes.md"

JS_RUN = ["proto", "classy", "inherit", "init_bug", "init_fix", "lostthis", "getset",
          "sol1", "sol2", "sol3", "sol4", "sol5"]


def main() -> None:
    g = Gen(HERE)
    blocks = {name: fence("js", "run", g.read(f"{name}.js"), g.run(f"{name}.js"))
              for name in JS_RUN}

    # A getter with a parameter is an *early* error: the file never loads, so
    # no try/catch can reach it.  Only the message line is quoted -- the rest of
    # a Node stack trace is loader internals.
    blocks["getter_bad"] = fence("js", "bad", g.read("getter_bad.js"),
                                 g.quote(g.bad("getter_bad.js"), only=r"SyntaxError"))

    # `implements` is checked at compile time and erased at runtime.
    blocks["typed_nominal"] = fence("ts", "bad", g.read("nominal.ts"),
                                    g.bad("nominal.ts")
                                    .replace("nominal.ts(", "Main.ts(").strip())
    blocks["typed_run"] = fence("ts", "run", g.read("typed.ts"),
                                g.run("typed.ts"))

    assemble(HERE / "_chapter.template.md", OUT, blocks)


if __name__ == "__main__":
    main()
