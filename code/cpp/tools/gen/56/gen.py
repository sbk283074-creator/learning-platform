#!/usr/bin/env python3
"""Build Chapter 56 once, run everything it claims, and write the chapter.

Nothing in `56-compile-time-programming-and-metaprogramming.md` is transcribed
by hand. Every `text` fence is the output a run actually produced.

    python3 tools/gen/56/gen.py

Re-run it after touching anything under `const/`, `ifconstexpr/`, `variadic/`,
`concepts/`, `sfinae/`, `bad/`, `solo/` or `sh/`.
"""
from __future__ import annotations

import re
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONST = HERE / "const"
IFCONSTEXPR = HERE / "ifconstexpr"
VARIADIC = HERE / "variadic"
CONCEPTS = HERE / "concepts"
SFINAE = HERE / "sfinae"
BAD = HERE / "bad"
SOLO = HERE / "solo"
SH = HERE / "sh"
BOOK = HERE.parents[2]
CHAPTER = BOOK / "chapters" / "56-compile-time-programming-and-metaprogramming.md"
TEMPLATE = HERE / "chapter.md"
DUMP = HERE / "out"

CXX = "clang++"
STD = "-std=c++20"
WARN = ["-Wall", "-Wextra", "-Werror"]

BUILD_TIMEOUT = 600
RUN_TIMEOUT = 120


def script(name: str) -> str:
    return (SH / name).read_text(encoding="utf-8")


def sh(script_text: str, work: Path, label: str) -> str:
    """Run one of the chapter's shell scripts the way `sh run` would."""
    work.mkdir(parents=True, exist_ok=True)
    (work / "run.sh").write_text(script_text, encoding="utf-8")
    proc = subprocess.run(["sh", "run.sh"], cwd=work, capture_output=True,
                          text=True, timeout=BUILD_TIMEOUT, stdin=subprocess.DEVNULL)
    if proc.returncode != 0:
        raise SystemExit(f"{label} exited {proc.returncode}:\n{proc.stdout}\n{proc.stderr}")
    return proc.stdout


def build_run(work: Path, source: Path) -> str:
    """Compile with the harness's own flags and return the program's stdout."""
    work.mkdir(parents=True, exist_ok=True)
    exe = work / "prog"
    cmd = [CXX, STD] + WARN + ["-o", str(exe), str(source)]
    proc = subprocess.run(cmd, cwd=work, capture_output=True, text=True,
                          timeout=BUILD_TIMEOUT)
    if proc.returncode != 0:
        raise SystemExit("did not build:\n" + proc.stdout + proc.stderr)
    run = subprocess.run([str(exe)], cwd=work, capture_output=True, text=True,
                         timeout=RUN_TIMEOUT)
    return run.stdout


def build_bad(work: Path, source: Path, want: str) -> str:
    """Compile without -Werror (as `bad` does) and confirm the quoted diagnostic."""
    work.mkdir(parents=True, exist_ok=True)
    cmd = [CXX, STD, "-Wall", "-Wextra", "-o", str(work / "prog"), str(source)]
    proc = subprocess.run(cmd, cwd=work, capture_output=True, text=True,
                          timeout=BUILD_TIMEOUT)
    if proc.returncode == 0:
        raise SystemExit("expected a failure, but it built cleanly")
    if want not in proc.stderr:
        raise SystemExit(f"diagnostic does not contain {want!r}:\n{proc.stderr}")
    return want


def build_warn(work: Path, source: Path, want: str) -> str:
    """Compile with -Wall -Wextra and no -Werror: a diagnostic, not a refusal."""
    work.mkdir(parents=True, exist_ok=True)
    cmd = [CXX, STD, "-Wall", "-Wextra", "-o", str(work / "prog"), str(source)]
    proc = subprocess.run(cmd, cwd=work, capture_output=True, text=True,
                          timeout=BUILD_TIMEOUT)
    if proc.returncode != 0:
        raise SystemExit("expected a warning, but it was an error:\n" + proc.stderr)
    if "warning:" not in proc.stderr:
        raise SystemExit("expected a diagnostic, but the compiler was silent")
    if want not in proc.stderr:
        raise SystemExit(f"diagnostic does not contain {want!r}:\n{proc.stderr}")
    return want


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="ch56-", ignore_cleanup_errors=True) as td:
        root = Path(td)

        constexpr_out = build_run(root / "constexpr", CONST / "constexpr.cpp")
        consteval_err = build_bad(root / "consteval", CONST / "consteval_bad.cpp",
                                  "call to consteval function 'square' is not a "
                                  "constant expression")
        ifconstexpr_out = build_run(root / "ifconstexpr", IFCONSTEXPR / "ifconstexpr.cpp")
        fold_out = build_run(root / "fold", VARIADIC / "fold.cpp")
        unconstrained_warn = build_warn(root / "unconstrained", BAD / "unconstrained.cpp",
                                       "format specifies type 'int' but the argument "
                                       "has type 'const char *'")
        concepts_out = build_run(root / "concepts", CONCEPTS / "concepts.cpp")
        concept_err = build_bad(root / "conceptbad", CONCEPTS / "concept_bad.cpp",
                                "constraints not satisfied [with T = std::vector<int>]")
        sfinae_out = build_run(root / "sfinae", SFINAE / "sfinae.cpp")

        errorwall_out = sh(script("errorwall.sh"), root / "errorwall", "errorwall.sh")

        # --- the four solutions, each captured from a real run ---
        fib_out = build_run(root / "fib", SOLO / "fib.cpp")
        maxof_out = build_run(root / "maxof", SOLO / "maxof.cpp")
        countable_out = build_run(root / "countable", SOLO / "countable.cpp")
        wall_first_out = sh(script("wall_first.sh"), root / "wallfirst", "wall_first.sh")

        if not DUMP.exists():
            DUMP.mkdir(parents=True)
        for name, value in {"constexpr": constexpr_out, "ifconstexpr": ifconstexpr_out,
                            "fold": fold_out, "concepts": concepts_out,
                            "sfinae": sfinae_out, "errorwall": errorwall_out}.items():
            (DUMP / f"{name}.txt").write_text(value, encoding="utf-8")

    text = TEMPLATE.read_text(encoding="utf-8")
    replacements = {
        "@@CONSTEXPR@@": (CONST / "constexpr.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@CONSTEXPR_OUT@@": constexpr_out.rstrip("\n"),
        "@@CONSTEVAL_BAD@@": (CONST / "consteval_bad.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@CONSTEVAL_BAD_ERR@@": consteval_err,
        "@@IFCONSTEXPR@@": (IFCONSTEXPR / "ifconstexpr.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@IFCONSTEXPR_OUT@@": ifconstexpr_out.rstrip("\n"),
        "@@FOLD@@": (VARIADIC / "fold.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@FOLD_OUT@@": fold_out.rstrip("\n"),
        "@@UNCONSTRAINED@@": (BAD / "unconstrained.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@UNCONSTRAINED_WARN@@": unconstrained_warn,
        "@@CONCEPTS@@": (CONCEPTS / "concepts.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@CONCEPTS_OUT@@": concepts_out.rstrip("\n"),
        "@@CONCEPT_BAD@@": (CONCEPTS / "concept_bad.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@CONCEPT_BAD_ERR@@": concept_err,
        "@@SFINAE@@": (SFINAE / "sfinae.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@SFINAE_OUT@@": sfinae_out.rstrip("\n"),
        "@@ERRORWALL@@": script("errorwall.sh").rstrip("\n"),
        "@@ERRORWALL_OUT@@": errorwall_out.rstrip("\n"),
        "@@FIB@@": (SOLO / "fib.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@FIB_OUT@@": fib_out.rstrip("\n"),
        "@@MAXOF@@": (SOLO / "maxof.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@MAXOF_OUT@@": maxof_out.rstrip("\n"),
        "@@COUNTABLE@@": (SOLO / "countable.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@COUNTABLE_OUT@@": countable_out.rstrip("\n"),
        "@@WALL_FIRST@@": script("wall_first.sh").rstrip("\n"),
        "@@WALL_FIRST_OUT@@": wall_first_out.rstrip("\n"),
    }
    for token, value in replacements.items():
        if token not in text:
            raise SystemExit(f"template is missing {token}")
        text = text.replace(token, value)

    leftover = re.findall(r"@@[A-Z_]+@@", text)
    if leftover:
        raise SystemExit("placeholders survived substitution: " + ", ".join(sorted(set(leftover))))

    CHAPTER.write_text(text, encoding="utf-8")
    print(f"wrote {CHAPTER.relative_to(BOOK)} ({len(text.split())} words)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
