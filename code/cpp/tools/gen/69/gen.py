#!/usr/bin/env python3
"""Build Chapter 69 once, run what it claims, and write the chapter.

    python3 tools/gen/69/gen.py

Chapter 69 is the closing chapter, and it is an appendix in the platform's
sense: it is not graded on a Practice set, and it carries one measurement
instead of a dozen. That measurement is the whole of Part XI in a single
program, and it is captured here like every other block in the book.
"""
from __future__ import annotations

import re
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CAPSTONE = HERE / "capstone"
BOOK = HERE.parents[2]
CHAPTER = BOOK / "chapters" / "69-where-to-go-next.md"
TEMPLATE = HERE / "chapter.md"
DUMP = HERE / "out"

CXX = "clang++"
STD = "-std=c++17"
WARN = ["-Wall", "-Wextra", "-Werror"]

BUILD_TIMEOUT = 600
RUN_TIMEOUT = 300


def build_run(work: Path, source: Path) -> str:
    """Compile clean, run, and return stdout. The program must exit 0."""
    work.mkdir(parents=True, exist_ok=True)
    exe = work / "prog"
    proc = subprocess.run([CXX, STD] + WARN + ["-o", str(exe), str(source)],
                          cwd=str(work), capture_output=True, text=True,
                          timeout=BUILD_TIMEOUT)
    if proc.returncode != 0:
        raise SystemExit(f"{source.name} did not build:\n" + proc.stdout + proc.stderr)
    run = subprocess.run([str(exe)], cwd=str(work), capture_output=True, text=True,
                         timeout=RUN_TIMEOUT)
    if run.returncode != 0:
        raise SystemExit(f"{source.name} failed:\n" + run.stdout + run.stderr)
    return run.stdout


def source(path: Path) -> str:
    return path.read_text(encoding="utf-8").rstrip("\n")


def main() -> int:
    jobs = [("CAPSTONE", CAPSTONE / "hardened.cpp")]

    outputs: dict[str, str] = {}
    with tempfile.TemporaryDirectory(prefix="ch69-", ignore_cleanup_errors=True) as td:
        root = Path(td)
        for name, path in jobs:
            outputs[name] = build_run(root / name.lower(), path)
        if not DUMP.exists():
            DUMP.mkdir(parents=True)
        for name, value in outputs.items():
            (DUMP / f"{name.lower()}.txt").write_text(value, encoding="utf-8")

    text = TEMPLATE.read_text(encoding="utf-8")
    replacements: dict[str, str] = {}
    for name, path in jobs:
        replacements[f"@@{name}@@"] = source(path)
        replacements[f"@@{name}_OUT@@"] = outputs[name].rstrip("\n")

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
