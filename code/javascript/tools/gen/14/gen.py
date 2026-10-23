#!/usr/bin/env python3
"""Build chapters/14-modules.md from the real programs here.

    python3 tools/gen/14/gen.py

This chapter is the first with *directory* listings: a block is a set of
files rather than one file, so the harness can build a real module graph.
Each listing includes a `package.json` with `{"type": "module"}` when it is
ESM, and omits it when the point is CommonJS.
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from genlib import Gen, assemble, fence, listing  # noqa: E402

OUT = HERE.parent.parent.parent / "chapters" / "14-modules.md"


def main() -> None:
    g = Gen(HERE)

    def files(*names: str) -> dict[str, str]:
        """A listing, read from disk, in the order given."""
        out = {}
        for name in names:
            out[name.split("/")[-1]] = g.read(name)
        return out

    def run_listing(fd: dict[str, str], entry: str = "Main.js") -> str:
        return fence("js", "run-files", listing(fd), g.run_files(fd, entry))

    def bad_listing(fd: dict[str, str], only: str, entry: str = "Main.js") -> str:
        # A Node stack trace is mostly absolute temp paths and a version
        # number, so only the diagnostic line is quoted.
        return fence("js", "bad-files", listing(fd),
                     g.quote(g.bad_files(fd, entry), only=only))

    blocks = {}

    blocks["named"] = run_listing(files("named/Main.js", "named/math.js", "named/package.json"))
    blocks["live"] = run_listing(files("live/Main.js", "live/counter.js", "live/package.json"))
    # No package.json: this listing is deliberately CommonJS.
    blocks["cjscompare"] = run_listing(files("cjscompare/Main.js", "cjscompare/counter.js"))
    blocks["cycle"] = run_listing(files("cycle/Main.js", "cycle/a.js", "cycle/b.js",
                                        "cycle/package.json"))
    blocks["cyclebad"] = bad_listing(files("cyclebad/Main.js", "cyclebad/a.js", "cyclebad/b.js",
                                           "cyclebad/package.json"),
                                     only=r"^ReferenceError:")
    blocks["bad"] = bad_listing(files("bad/Main.js", "bad/lib.js", "bad/package.json"),
                                only=r"^SyntaxError:")
    blocks["dynamic"] = run_listing(files("dynamic/Main.js", "dynamic/lazy.js",
                                          "dynamic/package.json"))
    blocks["cjs"] = fence("js", "run", g.read("cjs.js"), g.run("cjs.js"))

    # TypeScript listings: the entry must still be Main.ts.
    blocks["tstyped"] = fence("ts", "run-files",
                              listing(files("tstyped/Main.ts", "tstyped/money.ts")),
                              g.run_files(files("tstyped/Main.ts", "tstyped/money.ts"), "Main.ts"))
    blocks["tsnominal"] = fence("ts", "bad-files",
                                listing(files("tsnominal/Main.ts", "tsnominal/math.ts")),
                                g.bad_files(files("tsnominal/Main.ts", "tsnominal/math.ts"),
                                            "Main.ts").strip())

    blocks["sol1"] = run_listing(files("sol1/Main.js", "sol1/mod.js", "sol1/barrel.js",
                                       "sol1/package.json"))
    blocks["sol2"] = run_listing(files("sol2/Main.js", "sol2/state.js", "sol2/package.json"))
    blocks["sol3"] = run_listing(files("sol3/Main.js", "sol3/store.js"))
    blocks["sol4"] = run_listing(files("sol4/Main.js", "sol4/package.json"))
    blocks["sol5"] = run_listing(files("sol5/Main.js", "sol5/mod.js", "sol5/package.json"))

    assemble(HERE / "_chapter.template.md", OUT, blocks)


if __name__ == "__main__":
    main()
