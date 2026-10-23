#!/usr/bin/env python3
"""Build Chapter 64 once, run everything it claims, and write the chapter.

Nothing in `64-recursion-memoisation-and-dynamic-programming.md` is transcribed by
hand. Every `text` fence is the output a run actually produced, and every listing
is spliced from the real file beside this script.

    python3 tools/gen/64/gen.py

Re-run it after touching anything under `naive/`, `memo/`, `bottomup/`, `edit/`,
`knapsack/`, `coins/`, `pitfall/` or `solo/`.

Everything measured here is a count -- calls, table cells, slots, allocations,
comparisons, transitions -- because a count is reproducible and a duration is not.
The two pitfall blocks are asserted here as well as in the harness: a `bad` block
that starts compiling, or a `run-san-catch` block that stops being caught, is a
chapter that now teaches the opposite of what it says.
"""
from __future__ import annotations

import os
import re
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAIVE = HERE / "naive"
MEMO = HERE / "memo"
BOTTOMUP = HERE / "bottomup"
EDIT = HERE / "edit"
KNAPSACK = HERE / "knapsack"
COINS = HERE / "coins"
PITFALL = HERE / "pitfall"
SOLO = HERE / "solo"
BOOK = HERE.parents[2]
CHAPTER = BOOK / "chapters" / "64-recursion-memoisation-and-dynamic-programming.md"
TEMPLATE = HERE / "chapter.md"
DUMP = HERE / "out"

CXX = "clang++"
STD = "-std=c++17"
WARN = ["-Wall", "-Wextra", "-Werror"]
SAN = ["-fsanitize=address,undefined", "-fno-omit-frame-pointer", "-g"]

BUILD_TIMEOUT = 600
RUN_TIMEOUT = 300

# The exact phrases the chapter quotes. They are checked against the real
# diagnostic, so a toolchain that changes its wording fails the build here rather
# than quietly printing a chapter that no longer matches its own output.
STACK_PHRASE = "ERROR: AddressSanitizer: stack-overflow"
HASH_PHRASE = ("error: call to implicitly-deleted default constructor of "
               "'std::hash<std::pair<int, int>>'")


def _run(cmd, cwd, timeout):
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True,
                          timeout=timeout)


def build_run(work: Path, source: Path) -> str:
    work.mkdir(parents=True, exist_ok=True)
    exe = work / "prog"
    proc = _run([CXX, STD] + WARN + ["-o", str(exe), str(source)], work,
                BUILD_TIMEOUT)
    if proc.returncode != 0:
        raise SystemExit(f"{source.name} did not build:\n" + proc.stdout + proc.stderr)
    run = _run([str(exe)], work, RUN_TIMEOUT)
    if run.returncode != 0:
        raise SystemExit(f"{source.name} failed:\n" + run.stdout + run.stderr)
    return run.stdout


def sanitizer_env() -> dict:
    env = dict(os.environ)
    env["ASAN_OPTIONS"] = "abort_on_error=0"
    env["UBSAN_OPTIONS"] = "print_stacktrace=0"
    return env


def assert_caught(work: Path, source: Path, phrase: str) -> None:
    """A run-san-catch block must die, and its stderr must contain the phrase."""
    work.mkdir(parents=True, exist_ok=True)
    exe = work / "prog"
    proc = _run([CXX, STD] + WARN + SAN + ["-o", str(exe), str(source)], work,
                BUILD_TIMEOUT)
    if proc.returncode != 0:
        raise SystemExit(f"{source.name} did not build under the sanitizer:\n"
                         + proc.stdout + proc.stderr)
    run = subprocess.run([str(exe)], cwd=str(work), capture_output=True, text=True,
                         timeout=RUN_TIMEOUT, env=sanitizer_env())
    if run.returncode == 0 and "ERROR: " not in run.stderr:
        raise SystemExit(f"{source.name} was expected to be caught and ran clean")
    squashed = re.sub(r"\s+", " ", run.stderr)
    if phrase not in squashed:
        raise SystemExit(f"{source.name}: stderr does not contain {phrase!r}")
    print(f"  caught as documented: {source.name} (exit {run.returncode})")


def assert_rejected(work: Path, source: Path, phrase: str) -> None:
    """A `bad` block must fail to compile, and the phrase must be in the error."""
    work.mkdir(parents=True, exist_ok=True)
    proc = _run([CXX, STD] + WARN + ["-fsyntax-only", str(source)], work,
                BUILD_TIMEOUT)
    if proc.returncode == 0:
        raise SystemExit(f"{source.name} was expected NOT to compile and it did")
    squashed = re.sub(r"\s+", " ", proc.stderr)
    if phrase not in squashed:
        raise SystemExit(f"{source.name}: diagnostic does not contain {phrase!r}")
    print(f"  rejected as documented: {source.name}")


def source(path: Path) -> str:
    return path.read_text(encoding="utf-8").rstrip("\n")


def main() -> int:
    jobs = [
        ("NAIVE", NAIVE / "naive.cpp"),
        ("MEMO", MEMO / "memo.cpp"),
        ("BOTTOMUP", BOTTOMUP / "bottomup.cpp"),
        ("EDIT", EDIT / "edit.cpp"),
        ("KNAPSACK", KNAPSACK / "knapsack.cpp"),
        ("COINS", COINS / "coins.cpp"),
        ("LCS", SOLO / "lcs.cpp"),
        ("LIS", SOLO / "lis.cpp"),
        ("GRIDPATHS", SOLO / "gridpaths.cpp"),
        ("SUBSET", SOLO / "subset.cpp"),
    ]
    outputs: dict[str, str] = {}
    with tempfile.TemporaryDirectory(prefix="ch64-", ignore_cleanup_errors=True) as td:
        root = Path(td)
        for name, path in jobs:
            outputs[name] = build_run(root / name.lower(), path)

        assert_caught(root / "depth", PITFALL / "depth.cpp", STACK_PHRASE)
        assert_rejected(root / "hash", PITFALL / "hash.cpp", HASH_PHRASE)

        if not DUMP.exists():
            DUMP.mkdir(parents=True)
        for name, value in outputs.items():
            (DUMP / f"{name.lower()}.txt").write_text(value, encoding="utf-8")

    text = TEMPLATE.read_text(encoding="utf-8")
    replacements: dict[str, str] = {}
    for name, path in jobs:
        replacements[f"@@{name}@@"] = source(path)
        replacements[f"@@{name}_OUT@@"] = outputs[name].rstrip("\n")
    replacements["@@DEPTH@@"] = source(PITFALL / "depth.cpp")
    replacements["@@HASH@@"] = source(PITFALL / "hash.cpp")

    for token, value in replacements.items():
        if token not in text:
            raise SystemExit(f"template is missing {token}")
        text = text.replace(token, value)

    leftover = re.findall(r"@@[A-Z0-9_]+@@", text)
    if leftover:
        raise SystemExit("placeholders survived substitution: "
                         + ", ".join(sorted(set(leftover))))

    CHAPTER.write_text(text, encoding="utf-8")
    print(f"wrote {CHAPTER.relative_to(BOOK)} ({len(text.split())} words)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
