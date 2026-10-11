#!/usr/bin/env python3
"""Build Chapter 67 once, run everything it claims, and write the chapter.

Nothing in `67-memory-safety-and-undefined-behaviour-as-a-security-problem.md` is
transcribed by hand. Every `text` fence is the output a run actually produced,
and every listing is spliced from the real file beside this script.

    python3 tools/gen/67/gen.py

Re-run it after touching anything under `memory/`, `pitfall/`, `solo/`,
`project/` or `sh/`.

This chapter's blocks are of four kinds, and the generator has to treat them
differently:

  run             a program that must compile clean, run, and print what the
                  fence says.
  warn            a program whose *compiler diagnostic* is the claim. It must
                  compile (a warning is not an error), and the fence is a
                  substring of stderr.
  run-san-catch   a program with a memory defect that the sanitizer must catch.
                  The run must fail, and the fence is a substring of the
                  sanitizer's report.
  compile-files   a multi-file listing that must compile and is not run. It also
                  registers as the seed for the `sh run-project` block below it.

Every number the chapter prints is a count: bytes, items, fields, candidates,
overflow lengths. There is no clock anywhere in this chapter, which is the point
-- a timing side channel is measured as a number of bytes compared, and a
duration would make the fence wrong on the next machine.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MEMORY = HERE / "memory"
PITFALL = HERE / "pitfall"
SOLO = HERE / "solo"
PROJECT = HERE / "project"
SH = HERE / "sh"
BOOK = HERE.parents[2]
CHAPTER = BOOK / "chapters" / "67-memory-safety-and-undefined-behaviour-as-a-security-problem.md"
TEMPLATE = HERE / "chapter.md"
DUMP = HERE / "out"

CXX = "clang++"
STD = "-std=c++17"
WARN = ["-Wall", "-Wextra", "-Werror"]

BUILD_TIMEOUT = 600
RUN_TIMEOUT = 300
SHELL_TIMEOUT = 600

# The order the three-file listing is written and built in. `token.h` is a
# header, so it is seeded but not passed to the compiler as a translation unit.
PROJECT_ORDER = ["token.h", "token.cpp", "main.cpp"]


def _run(cmd, cwd, timeout, env=None):
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True,
                          timeout=timeout, env=env)


def build_run(work: Path, source: Path) -> str:
    """Compile clean, run, and return stdout. The program must exit 0."""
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


def build_warn(work: Path, source: Path) -> str:
    """Compile WITHOUT -Werror and return the diagnostic line.

    The claim is the warning, so the fence is that line and not the program's
    output. Only the first `warning:`/`error:` line is kept: the harness compares
    a substring, and the source path in the line is normalised away on both sides
    (`desrc`), so the line is stable across machines even though it names a file.
    """
    work.mkdir(parents=True, exist_ok=True)
    proc = _run([CXX, STD, "-Wall", "-Wextra", "-o", str(work / "prog"),
                 str(source)], work, BUILD_TIMEOUT)
    blob = (proc.stderr or "") + (proc.stdout or "")
    line = next((l for l in blob.splitlines()
                 if "warning:" in l or "error:" in l), "")
    if not line:
        raise SystemExit(f"{source.name} produced no diagnostic:\n" + blob)
    # Drop everything before the diagnostic itself. The prefix is an absolute
    # path on whatever machine generated the chapter, and a published chapter
    # must not carry the author's home directory in it.
    for marker in ("warning:", "error:"):
        at = line.find(marker)
        if at >= 0:
            return line[at:].strip()
    return line.strip()


def run_san_catch(work: Path, source: Path) -> str:
    """Compile with the sanitizer, run, and return the report. The run must fail."""
    work.mkdir(parents=True, exist_ok=True)
    exe = work / "prog"
    proc = _run([CXX, STD] + WARN + ["-fsanitize=address,undefined", "-g",
                                     "-o", str(exe), str(source)], work,
                BUILD_TIMEOUT)
    if proc.returncode != 0:
        raise SystemExit(f"{source.name} did not build:\n" + proc.stdout + proc.stderr)
    env = dict(os.environ)
    env["ASAN_OPTIONS"] = "abort_on_error=0"
    env["UBSAN_OPTIONS"] = "print_stacktrace=0"
    run = _run([str(exe)], work, RUN_TIMEOUT, env=env)
    blob = (run.stderr or "") + (run.stdout or "")
    if run.returncode == 0 and "ERROR: " not in blob:
        raise SystemExit(f"{source.name} ran clean; the sanitizer caught nothing")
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


def main() -> int:
    run_jobs = [
        ("ADJACENT", MEMORY / "adjacent.cpp"),
        ("BOUNDS", MEMORY / "bounds.cpp"),
        ("SIZEMUL", MEMORY / "sizemul.cpp"),
        ("CONSTANTTIME", MEMORY / "constanttime.cpp"),
        ("TRUNCATE", PITFALL / "truncate.cpp"),
        ("CANARY", SOLO / "canary.cpp"),
        ("FRAMING", SOLO / "framing.cpp"),
        ("SAFEALLOC", SOLO / "safealloc.cpp"),
        ("VERIFY", SOLO / "verify.cpp"),
    ]
    outputs: dict[str, str] = {}
    with tempfile.TemporaryDirectory(prefix="ch67-", ignore_cleanup_errors=True) as td:
        root = Path(td)
        for name, path in run_jobs:
            outputs[name] = build_run(root / name.lower(), path)

        # The `warn` block: the diagnostic is the claim.
        outputs["FORMAT"] = build_warn(root / "format", PITFALL / "format.cpp")

        # The `run-san-catch` block: the sanitizer's report is the claim. The
        # report carries a pid and an address, so the fence cannot be the
        # transcript -- it is the stable headline, and this asserts that the
        # headline is what the run actually printed.
        outputs["UAF"] = run_san_catch(root / "uaf", PITFALL / "uaf.cpp")
        if "ERROR: AddressSanitizer: heap-use-after-free on address" not in outputs["UAF"]:
            raise SystemExit("the uaf report does not carry the documented headline:\n"
                             + outputs["UAF"][:600])

        # The shell companion seeds from the three-file listing above it.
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
    replacements["@@FORMAT@@"] = source(PITFALL / "format.cpp")
    replacements["@@FORMAT_OUT@@"] = outputs["FORMAT"].rstrip("\n")
    replacements["@@UAF@@"] = source(PITFALL / "uaf.cpp")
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
