#!/usr/bin/env python3
"""Build chapters/01-your-first-program.md from the real programs in this directory.

    python3 tools/gen/01/gen.py

Two of the blocks are `sh run` rather than `js run`, and that is deliberate: a
program whose whole point is its *exit code* cannot be a `run` block, because the
harness requires a `run` block to exit 0.  The shell block runs the program and
prints `$?`, which is the only honest way to show the contract.
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from genlib import Gen, assemble, fence  # noqa: E402

OUT = HERE.parent.parent.parent / "chapters" / "01-your-first-program.md"


def main() -> None:
    g = Gen(HERE)
    blocks = {
        "hello": fence("js", "run", g.read("hello.js"), g.run("hello.js")),
        "types": fence("js", "run", g.read("types.js"), g.run("types.js")),
        "argv": fence("sh", "run", g.read("argv.sh"), g.sh(g.read("argv.sh"))),
        "exit_code": fence("sh", "run", g.read("exit_code.sh"),
                           g.sh(g.read("exit_code.sh"))),
        # A Node stack trace is mostly absolute paths and a version number, so only
        # the stable error line is quoted -- and `only=` refuses to return nothing,
        # because an empty transcript would check nothing and pass.
        "missing": fence("js", "bad", g.read("missing_arg.js"),
                         g.quote(g.bad("missing_arg.js"), only=r"^TypeError:")),
        "nullcheck": fence("js", "run", g.read("nullcheck.js"), g.run("nullcheck.js")),
        "deploy": fence("sh", "run", g.read("deploy.sh"), g.sh(g.read("deploy.sh"))),
        # The exercise solutions are verified too.  A snippet inside a `:::solution`
        # callout is not compiled by the harness unless it carries a directive, so
        # leaving them as fragments would mean the chapter's most-copied code is its
        # least-checked code.
        "sol1": fence("js", "run", g.read("sol1.js"), g.run("sol1.js")),
        "sol2": fence("js", "run", g.read("sol2.js"), g.run("sol2.js")),
        # Exercise 3's answer needs arguments, and Exercise 4's prints to stderr and
        # exits non-zero -- neither can be a `run` block, because a `run` block must
        # exit 0 with empty stderr.  Both are driven from a shell block instead.
        "sol3": fence("sh", "run", g.read("sol3.sh"), g.sh(g.read("sol3.sh"))),
        "sol4": fence("sh", "run", g.read("sol4.sh"), g.sh(g.read("sol4.sh"))),
        "sol5": fence("js", "run", g.read("sol5.js"), g.run("sol5.js")),
    }
    assemble(HERE / "_chapter.template.md", OUT, blocks)


if __name__ == "__main__":
    main()
