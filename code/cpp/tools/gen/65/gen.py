#!/usr/bin/env python3
"""Build Chapter 65 once, run everything it claims, and write the chapter.

Nothing in `65-performance-and-profiling.md` is transcribed by hand. Every `text`
fence is the output a run actually produced, and every listing is spliced from the
real file beside this script.

    python3 tools/gen/65/gen.py

Re-run it after touching anything under `cache/`, `layout/`, `branch/`, `alloc/`,
`strings/`, `profile/`, `pitfall/`, `solo/` or `sh/`.

Everything measured here is a count -- accesses, misses, transitions, allocations,
copies, moves, operations -- because a count is reproducible and a duration is not.
Where a verdict rests on a duration, its two rungs must sit *outside* the band the
measurement actually occupies -- and the band has to be measured, not assumed. The
maps block is the cautionary case: its rungs were 2x and 8x, but across twelve runs
on an idle machine the array's ratio occupied 1.6x to 3.2x and the table's 2.0x to
6.5x, so the lower rung sat inside the noise and the verdict flipped on a busy
machine. The block now reports the ratio of operations, which no machine can move.
The `pitfall` block is asserted here as well as in the harness: a `run-san-catch`
block that stops being caught is a chapter that now teaches the opposite of what it
says.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = HERE / "cache"
LAYOUT = HERE / "layout"
BRANCH = HERE / "branch"
ALLOC = HERE / "alloc"
STRINGS = HERE / "strings"
PROFILE = HERE / "profile"
PITFALL = HERE / "pitfall"
SOLO = HERE / "solo"
SH = HERE / "sh"
BOOK = HERE.parents[2]
CHAPTER = BOOK / "chapters" / "65-performance-and-profiling.md"
TEMPLATE = HERE / "chapter.md"
DUMP = HERE / "out"

CXX = "clang++"
STD = "-std=c++17"
WARN = ["-Wall", "-Wextra", "-Werror"]
SAN = ["-fsanitize=address,undefined", "-fno-omit-frame-pointer", "-g"]

BUILD_TIMEOUT = 600
RUN_TIMEOUT = 300
SHELL_TIMEOUT = 300

# The exact phrase the chapter quotes. It is checked against the real diagnostic,
# so a toolchain that changes its wording fails the build here rather than quietly
# printing a chapter that no longer matches its own output.
UB_PHRASE = "runtime error: signed integer overflow"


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
    """A run-san-catch block must be caught, and its stderr must contain the phrase."""
    work.mkdir(parents=True, exist_ok=True)
    exe = work / "prog"
    proc = _run([CXX, STD] + WARN + SAN + ["-o", str(exe), str(source)], work,
                BUILD_TIMEOUT)
    if proc.returncode != 0:
        raise SystemExit(f"{source.name} did not build under the sanitizer:\n"
                         + proc.stdout + proc.stderr)
    run = subprocess.run([str(exe)], cwd=str(work), capture_output=True, text=True,
                         timeout=RUN_TIMEOUT, env=sanitizer_env())
    if run.returncode == 0 and "runtime error" not in run.stderr:
        raise SystemExit(f"{source.name} was expected to be caught and ran clean")
    squashed = re.sub(r"\s+", " ", run.stderr)
    if phrase not in squashed:
        raise SystemExit(f"{source.name}: stderr does not contain {phrase!r}")
    print(f"  caught as documented: {source.name} (exit {run.returncode})")


def run_shell_project(work: Path, base: Path, order: list[str],
                      script_path: Path) -> str:
    """Reproduce what `sh run-project` does: seed the listing, build it, run the script."""
    root = work
    sources = []
    for name in order:
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(base / name, target)
        sources.append(str(target))
    proc = _run([CXX, STD] + WARN + ["-I", str(root), "-o", str(root / "prog")]
                + sources, root, BUILD_TIMEOUT)
    if proc.returncode != 0:
        raise SystemExit("the listing did not build:\n" + proc.stdout + proc.stderr)
    env = dict(os.environ)
    env["no_proxy"] = env["NO_PROXY"] = "127.0.0.1,localhost,::1"
    proc = subprocess.run(["sh", str(script_path)], cwd=str(root),
                          capture_output=True, text=True, timeout=SHELL_TIMEOUT,
                          stdin=subprocess.DEVNULL, env=env)
    if proc.returncode != 0:
        raise SystemExit(f"{script_path.name} failed ({proc.returncode}):\n"
                         + proc.stdout + proc.stderr)
    return proc.stdout


def source(path: Path) -> str:
    return path.read_text(encoding="utf-8").rstrip("\n")


def main() -> int:
    jobs = [
        ("LAYOUT", LAYOUT / "layout.cpp"),
        ("BRANCH", BRANCH / "branch.cpp"),
        ("ALLOC", ALLOC / "alloc.cpp"),
        ("STRINGS", STRINGS / "strings.cpp"),
        ("COUNT", PROFILE / "count.cpp"),
        ("BUDGET", SOLO / "budget.cpp"),
        ("MAPS", SOLO / "maps.cpp"),
        ("MATRIX", SOLO / "matrix.cpp"),
        ("COPIES", SOLO / "copies.cpp"),
    ]
    outputs: dict[str, str] = {}
    with tempfile.TemporaryDirectory(prefix="ch65-", ignore_cleanup_errors=True) as td:
        root = Path(td)
        for name, path in jobs:
            outputs[name] = build_run(root / name.lower(), path)

        assert_caught(root / "ub", PITFALL / "ub.cpp", UB_PHRASE)

        # The cache block is a single-file listing, so the shell companion can
        # rebuild it at -O0 and -O2 from the same source the chapter shows.
        outputs["LINES"] = build_run(root / "lines", CACHE / "lines.cpp")
        outputs["OPTIMISED"] = run_shell_project(
            root / "optimised", CACHE, ["lines.cpp"], SH / "optimised.sh")

        if not DUMP.exists():
            DUMP.mkdir(parents=True)
        for name, value in outputs.items():
            (DUMP / f"{name.lower()}.txt").write_text(value, encoding="utf-8")

    text = TEMPLATE.read_text(encoding="utf-8")
    replacements: dict[str, str] = {}
    for name, path in jobs:
        replacements[f"@@{name}@@"] = source(path)
        replacements[f"@@{name}_OUT@@"] = outputs[name].rstrip("\n")
    replacements["@@LINES@@"] = source(CACHE / "lines.cpp")
    replacements["@@LINES_OUT@@"] = outputs["LINES"].rstrip("\n")
    replacements["@@UB@@"] = source(PITFALL / "ub.cpp")
    replacements["@@SH_OPTIMISED@@"] = source(SH / "optimised.sh")
    replacements["@@OPTIMISED_OUT@@"] = outputs["OPTIMISED"].rstrip("\n")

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
