#!/usr/bin/env python3
"""Build Chapter 62 once, run everything it claims, and write the chapter.

Nothing in `62-sorting-and-searching.md` is transcribed by hand. Every `text`
fence is the output a run actually produced, and every listing is spliced from
the real files beside this script.

    python3 tools/gen/62/gen.py

Re-run it after touching anything under `sortcount/`, `adversarial/`,
`stability/`, `nth/`, `bounds/`, `pitfall/`, `solo/` or `sh/`.

Almost everything here is a *count* -- comparisons -- because a count is
reproducible and a duration is not. The one shell companion recompiles the same
source at -O2 and proves the counts do not move.

The two pitfall blocks are asserted here as well as in the harness: a `bad` block
that starts compiling, or a `run-san-catch` block that stops being caught, is a
chapter that now teaches the opposite of what it says.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SORTCOUNT = HERE / "sortcount"
ADVERSARIAL = HERE / "adversarial"
STABILITY = HERE / "stability"
NTH = HERE / "nth"
BOUNDS = HERE / "bounds"
PITFALL = HERE / "pitfall"
SOLO = HERE / "solo"
SH = HERE / "sh"
BOOK = HERE.parents[2]
CHAPTER = BOOK / "chapters" / "62-sorting-and-searching.md"
TEMPLATE = HERE / "chapter.md"
DUMP = HERE / "out"

CXX = "clang++"
STD = "-std=c++17"
WARN = ["-Wall", "-Wextra", "-Werror"]
SAN = ["-fsanitize=address,undefined", "-fno-omit-frame-pointer", "-g"]

BUILD_TIMEOUT = 600
RUN_TIMEOUT = 300
SHELL_TIMEOUT = 300

SORTCOUNT_ORDER = ["sortcount.cpp"]

# The exact phrases the chapter quotes. They are checked against the real
# diagnostic, so a toolchain that changes its wording fails the build here rather
# than quietly printing a chapter that no longer matches its own output.
WEAKORDER_PHRASE = "ERROR: AddressSanitizer: heap-buffer-overflow"
LIST_SORT_PHRASE = ("error: invalid operands to binary expression "
                    "('std::__list_iterator<int, void *>' and "
                    "'std::__list_iterator<int, void *>')")


def _run(cmd, cwd, timeout):
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True,
                          timeout=timeout)


def build_run(work: Path, sources: list[str]) -> str:
    work.mkdir(parents=True, exist_ok=True)
    exe = work / "prog"
    cmd = [CXX, STD] + WARN + ["-I", str(work), "-o", str(exe)] + sources
    proc = _run(cmd, work, BUILD_TIMEOUT)
    if proc.returncode != 0:
        raise SystemExit("did not build:\n" + proc.stdout + proc.stderr)
    run = _run([str(exe)], work, RUN_TIMEOUT)
    if run.returncode != 0:
        raise SystemExit("prog failed:\n" + run.stdout + run.stderr)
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


def listing(base: Path, order: list[str]) -> str:
    parts = []
    for name in order:
        body = (base / name).read_text(encoding="utf-8").rstrip("\n")
        parts.append(f"/* ===== {name} ===== */\n{body}")
    return "\n\n".join(parts) + "\n"


def script(name: str) -> str:
    return (SH / name).read_text(encoding="utf-8").rstrip("\n")


def source(path: Path) -> str:
    return path.read_text(encoding="utf-8").rstrip("\n")


def main() -> int:
    outputs: dict[str, str] = {}
    with tempfile.TemporaryDirectory(prefix="ch62-", ignore_cleanup_errors=True) as td:
        root = Path(td)

        outputs["SORTCOUNT"] = build_run(
            root / "sortcount", [str(SORTCOUNT / "sortcount.cpp")])
        outputs["ADVERSARIAL"] = build_run(
            root / "adversarial", [str(ADVERSARIAL / "adversarial.cpp")])
        outputs["STABILITY"] = build_run(
            root / "stability", [str(STABILITY / "stability.cpp")])
        outputs["NTH"] = build_run(root / "nth", [str(NTH / "nth.cpp")])
        outputs["BOUNDS"] = build_run(root / "bounds", [str(BOUNDS / "bounds.cpp")])
        outputs["ADAPTIVE"] = build_run(root / "adaptive", [str(SOLO / "adaptive.cpp")])
        outputs["PARTIAL"] = build_run(root / "partial", [str(SOLO / "partial.cpp")])
        outputs["SEARCH"] = build_run(root / "search", [str(SOLO / "search.cpp")])
        outputs["MULTIKEY"] = build_run(root / "multikey", [str(SOLO / "multikey.cpp")])

        outputs["OPTIMISED"] = run_shell_project(
            root / "opt", SORTCOUNT, SORTCOUNT_ORDER, SH / "optimised.sh")

        assert_caught(root / "weakorder", PITFALL / "weakorder.cpp",
                      WEAKORDER_PHRASE)
        assert_rejected(root / "listsort", PITFALL / "list_sort.cpp",
                        LIST_SORT_PHRASE)

        if not DUMP.exists():
            DUMP.mkdir(parents=True)
        for name, value in outputs.items():
            (DUMP / f"{name.lower()}.txt").write_text(value, encoding="utf-8")

    text = TEMPLATE.read_text(encoding="utf-8")
    replacements = {
        "@@SORTCOUNT@@": listing(SORTCOUNT, SORTCOUNT_ORDER).rstrip("\n"),
        "@@SORTCOUNT_OUT@@": outputs["SORTCOUNT"].rstrip("\n"),
        "@@ADVERSARIAL@@": source(ADVERSARIAL / "adversarial.cpp"),
        "@@ADVERSARIAL_OUT@@": outputs["ADVERSARIAL"].rstrip("\n"),
        "@@STABILITY@@": source(STABILITY / "stability.cpp"),
        "@@STABILITY_OUT@@": outputs["STABILITY"].rstrip("\n"),
        "@@NTH@@": source(NTH / "nth.cpp"),
        "@@NTH_OUT@@": outputs["NTH"].rstrip("\n"),
        "@@BOUNDS@@": source(BOUNDS / "bounds.cpp"),
        "@@BOUNDS_OUT@@": outputs["BOUNDS"].rstrip("\n"),
        "@@WEAKORDER@@": source(PITFALL / "weakorder.cpp"),
        "@@LIST_SORT@@": source(PITFALL / "list_sort.cpp"),
        "@@SH_OPTIMISED@@": script("optimised.sh"),
        "@@OPTIMISED_OUT@@": outputs["OPTIMISED"].rstrip("\n"),
        "@@ADAPTIVE@@": source(SOLO / "adaptive.cpp"),
        "@@ADAPTIVE_OUT@@": outputs["ADAPTIVE"].rstrip("\n"),
        "@@PARTIAL@@": source(SOLO / "partial.cpp"),
        "@@PARTIAL_OUT@@": outputs["PARTIAL"].rstrip("\n"),
        "@@SEARCH@@": source(SOLO / "search.cpp"),
        "@@SEARCH_OUT@@": outputs["SEARCH"].rstrip("\n"),
        "@@MULTIKEY@@": source(SOLO / "multikey.cpp"),
        "@@MULTIKEY_OUT@@": outputs["MULTIKEY"].rstrip("\n"),
    }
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
