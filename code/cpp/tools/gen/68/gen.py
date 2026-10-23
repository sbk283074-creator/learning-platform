#!/usr/bin/env python3
"""Build Chapter 68 once, run everything it claims, and write the chapter.

Nothing in `68-hardening-real-programs.md` is transcribed by hand. Every `text`
fence is the output a run actually produced, and every listing is spliced from
the real file beside this script.

    python3 tools/gen/68/gen.py

Re-run it after touching anything under `parse/`, `pitfall/`, `path/`,
`inject/`, `race/`, `crypto/`, `solo/`, `project/` or `sh/`.

This chapter's blocks are of five kinds:

  run             a program that must compile clean, run, and print what the
                  fence says.
  run-abort       a program that must DIE. The fence is a line on stderr, and
                  the non-zero exit is the claim.
  run-san-catch   a program with a memory defect the sanitizer must catch. The
                  run must fail and the fence is a substring of the report.
  compile-files   a multi-file listing that must compile and is not run. It also
                  registers as the seed for the `sh run-project` block below it.
  sh run-project  a script that runs in a directory seeded with that listing.

Every number the chapter prints is a count: tags, frames, names, edits,
interleavings, inputs, bytes. There is no clock anywhere in this chapter. The
one duration a reader might expect -- how long a fuzzer ran -- is deliberately
absent, because a duration would make the fence wrong on the next machine; the
fuzzer reports how many INPUTS it took instead.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARSE = HERE / "parse"
PITFALL = HERE / "pitfall"
PATHS = HERE / "path"
INJECT = HERE / "inject"
RACE = HERE / "race"
CRYPTO = HERE / "crypto"
SOLO = HERE / "solo"
PROJECT = HERE / "project"
SH = HERE / "sh"
BOOK = HERE.parents[2]
CHAPTER = BOOK / "chapters" / "68-hardening-real-programs.md"
TEMPLATE = HERE / "chapter.md"
DUMP = HERE / "out"

CXX = "clang++"
STD = "-std=c++17"
WARN = ["-Wall", "-Wextra", "-Werror"]

BUILD_TIMEOUT = 600
RUN_TIMEOUT = 300
SHELL_TIMEOUT = 600

# The listing the shell companion seeds from. One translation unit.
PROJECT_ORDER = ["field.cpp"]


def _run(cmd, cwd, timeout, env=None):
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True,
                          timeout=timeout, env=env)


def build_run(work: Path, source: Path) -> str:
    """Compile clean, run, and return stdout. The program must exit 0."""
    work.mkdir(parents=True, exist_ok=True)
    exe = work / "prog"
    proc = _run([CXX, STD] + WARN + ["-o", str(exe), str(source)], work, BUILD_TIMEOUT)
    if proc.returncode != 0:
        raise SystemExit(f"{source.name} did not build:\n" + proc.stdout + proc.stderr)
    run = _run([str(exe)], work, RUN_TIMEOUT)
    if run.returncode != 0:
        raise SystemExit(f"{source.name} failed:\n" + run.stdout + run.stderr)
    return run.stdout


def run_abort(work: Path, source: Path) -> str:
    """Compile, run, and require the program to die. Return stderr.

    The claim is the death, and the fence is the last thing the program managed
    to say on its way out. On this platform the stack protector aborts WITHOUT a
    message of its own, so the fence has to be printed by the program.
    """
    work.mkdir(parents=True, exist_ok=True)
    exe = work / "prog"
    proc = _run([CXX, STD] + WARN + ["-o", str(exe), str(source)], work, BUILD_TIMEOUT)
    if proc.returncode != 0:
        raise SystemExit(f"{source.name} did not build:\n" + proc.stdout + proc.stderr)
    run = _run([str(exe)], work, RUN_TIMEOUT)
    if run.returncode == 0:
        raise SystemExit(f"{source.name} exited 0; the block expects it to die")
    if not (run.stderr or "").strip():
        raise SystemExit(f"{source.name} died without saying anything on stderr")
    return run.stderr


def run_san_catch(work: Path, source: Path, headline: str) -> str:
    """Compile with the sanitizer, run, and return the report. The run must fail."""
    work.mkdir(parents=True, exist_ok=True)
    exe = work / "prog"
    proc = _run([CXX, STD] + WARN + ["-fsanitize=address,undefined", "-g",
                                     "-o", str(exe), str(source)], work, BUILD_TIMEOUT)
    if proc.returncode != 0:
        raise SystemExit(f"{source.name} did not build:\n" + proc.stdout + proc.stderr)
    env = dict(os.environ)
    env["ASAN_OPTIONS"] = "abort_on_error=0"
    env["UBSAN_OPTIONS"] = "print_stacktrace=0"
    run = _run([str(exe)], work, RUN_TIMEOUT, env=env)
    blob = (run.stderr or "") + (run.stdout or "")
    if run.returncode == 0 and "ERROR: " not in blob:
        raise SystemExit(f"{source.name} ran clean; the sanitizer caught nothing")
    if headline not in blob:
        raise SystemExit(f"the report does not carry the documented headline:\n"
                         + blob[:600])
    return blob


def run_shell_project(work: Path, base: Path, order: list[str],
                      script_path: Path) -> str:
    """Reproduce what `sh run-project` does: seed the listing, build it, run the script."""
    root = work
    sources = []
    for name in order:
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(base / name, target)
        if Path(name).suffix in (".c", ".cpp"):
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


def listing(names: list[str]) -> str:
    """Assemble the multi-file listing, with the banner the harness splits on."""
    parts = []
    for name in names:
        parts.append(f"/* ===== {name} ===== */")
        parts.append(source(PROJECT / name))
    return "\n".join(parts)


OOB_HEADLINE = "ERROR: AddressSanitizer: heap-buffer-overflow on address"


def main() -> int:
    run_jobs = [
        ("TAG", PARSE / "tag.cpp"),
        ("NESTING", PARSE / "nesting.cpp"),
        ("JOIN", PATHS / "join.cpp"),
        ("ARGV", INJECT / "argv.cpp"),
        ("TOCTOU", RACE / "toctou.cpp"),
        ("TAGWIDTH", CRYPTO / "tag.cpp"),
        ("FUZZ", SOLO / "fuzz.cpp"),
        ("CANONICAL", SOLO / "canonical.cpp"),
        ("QUOTA", SOLO / "quota.cpp"),
        # The two worked exercises. They are blocks rather than snippets so the
        # reader can run the answers, which is what chapter 67's solutions do.
        ("EX_DISPATCH", SOLO / "ex_dispatch.cpp"),
        ("EX_SANITISE", SOLO / "ex_sanitise.cpp"),
    ]
    abort_jobs = [
        ("DEEP", PITFALL / "deep.cpp"),
        ("CANARY", PITFALL / "canary.cpp"),
    ]

    outputs: dict[str, str] = {}
    with tempfile.TemporaryDirectory(prefix="ch68-", ignore_cleanup_errors=True) as td:
        root = Path(td)
        for name, path in run_jobs:
            outputs[name] = build_run(root / name.lower(), path)
        for name, path in abort_jobs:
            outputs[name] = run_abort(root / name.lower(), path)

        # The `run-san-catch` block. The report carries a pid and an address, so
        # the fence is the stable headline, and this asserts it is present.
        outputs["TAGOOB"] = run_san_catch(root / "tagoob", PITFALL / "tag.cpp",
                                          OOB_HEADLINE)

        outputs["SH_HARDENING"] = run_shell_project(
            root / "hardening", PROJECT, PROJECT_ORDER, SH / "hardening.sh")

        if not DUMP.exists():
            DUMP.mkdir(parents=True)
        for name, value in outputs.items():
            (DUMP / f"{name.lower()}.txt").write_text(value, encoding="utf-8")

    text = TEMPLATE.read_text(encoding="utf-8")
    replacements: dict[str, str] = {}
    for name, path in run_jobs:
        replacements[f"@@{name}@@"] = source(path)
        replacements[f"@@{name}_OUT@@"] = outputs[name].rstrip("\n")
    for name, path in abort_jobs:
        replacements[f"@@{name}@@"] = source(path)
        replacements[f"@@{name}_OUT@@"] = outputs[name].rstrip("\n")
    replacements["@@TAGOOB@@"] = source(PITFALL / "tag.cpp")
    replacements["@@PROJECT@@"] = listing(PROJECT_ORDER)
    replacements["@@SH_HARDENING@@"] = source(SH / "hardening.sh")
    replacements["@@SH_HARDENING_OUT@@"] = outputs["SH_HARDENING"].rstrip("\n")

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
