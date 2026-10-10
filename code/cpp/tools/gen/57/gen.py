#!/usr/bin/env python3
"""Build Chapter 57 once, run everything it claims, and write the chapter.

Nothing in `57-c-cpp-interop-libraries-and-the-ecosystem.md` is transcribed by
hand. Every `text` fence is the output a run actually produced, and the
multi-file listing is spliced from the real files beside this script.

    python3 tools/gen/57/gen.py

Re-run it after touching anything under `lib/`, `bad/`, `solo/` or `sh/`.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIB = HERE / "lib"
BAD = HERE / "bad"
SOLO = HERE / "solo"
SH = HERE / "sh"
BOOK = HERE.parents[2]
CHAPTER = BOOK / "chapters" / "57-c-cpp-interop-libraries-and-the-ecosystem.md"
TEMPLATE = HERE / "chapter.md"
DUMP = HERE / "out"

CXX = "clang++"
STD = "-std=c++17"
WARN = ["-Wall", "-Wextra", "-Werror"]

BUILD_TIMEOUT = 600
RUN_TIMEOUT = 120

LIB_ORDER = ["stack.h", "stack.c", "main.cpp", "Makefile"]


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


def listing(base: Path, order: list[str]) -> str:
    parts = []
    for name in order:
        body = (base / name).read_text(encoding="utf-8").rstrip("\n")
        parts.append(f"/* ===== {name} ===== */\n{body}")
    return "\n\n".join(parts) + "\n"


def copy_sources(base: Path, order: list[str], root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    for name in order:
        shutil.copy(base / name, root / name)
    return root


def build_run(work: Path, source: Path) -> str:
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
    work.mkdir(parents=True, exist_ok=True)
    cmd = [CXX, STD, "-Wall", "-Wextra", "-o", str(work / "prog"), str(source)]
    proc = subprocess.run(cmd, cwd=work, capture_output=True, text=True,
                          timeout=BUILD_TIMEOUT)
    if proc.returncode == 0:
        raise SystemExit("expected a failure, but it built cleanly")
    if want not in proc.stderr:
        raise SystemExit(f"diagnostic does not contain {want!r}:\n{proc.stderr}")
    return want


def build_make_run(work: Path) -> str:
    make = subprocess.run(["make"], cwd=work, capture_output=True, text=True,
                          timeout=BUILD_TIMEOUT)
    if make.returncode != 0:
        raise SystemExit("make failed:\n" + make.stdout + make.stderr)
    run = subprocess.run([str(work / "prog")], cwd=work, capture_output=True,
                         text=True, timeout=RUN_TIMEOUT)
    if run.returncode != 0:
        raise SystemExit(f"prog exited {run.returncode}:\n{run.stdout}\n{run.stderr}")
    return run.stdout


def sh_project(script_text: str, label: str) -> str:
    """Mirror `sh run-project`: seed from the chapter's listing, `make`, then run."""
    root = Path(tempfile.mkdtemp(prefix="ch57-seed-"))
    copy_sources(LIB, LIB_ORDER, root)
    make = subprocess.run(["make"], cwd=root, capture_output=True, text=True,
                          timeout=BUILD_TIMEOUT)
    if make.returncode != 0:
        raise SystemExit(f"{label}: the seeded make failed:\n" + make.stdout + make.stderr)
    return sh(script_text, root, label)


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="ch57-", ignore_cleanup_errors=True) as td:
        root = Path(td)

        lib_dir = copy_sources(LIB, LIB_ORDER, root / "lib")
        lib_out = build_make_run(lib_dir)

        symbols_out = sh_project(script("symbols.sh"), "symbols.sh")
        abi_change_out = sh_project(script("abi_change.sh"), "abi_change.sh")

        incomplete_err = build_bad(root / "incomplete", BAD / "incomplete.cpp",
                                   "invalid application of 'sizeof' to an incomplete "
                                   "type 'Stack'")

        no_guard_out = sh(script("no_guard.sh"), root / "noguard", "no_guard.sh")

        # --- the four solutions, each captured from a real run ---
        raii_out = build_run(root / "raii", SOLO / "raii.cpp")
        leak_out = build_run(root / "leak", SOLO / "leak.cpp")
        build_archive_out = sh(script("build_archive.sh"), root / "archive",
                               "build_archive.sh")
        collision_out = sh(script("collision.sh"), root / "collision", "collision.sh")

        if not DUMP.exists():
            DUMP.mkdir(parents=True)
        for name, value in {"lib": lib_out, "symbols": symbols_out,
                            "abi_change": abi_change_out, "no_guard": no_guard_out}.items():
            (DUMP / f"{name}.txt").write_text(value, encoding="utf-8")

    text = TEMPLATE.read_text(encoding="utf-8")
    replacements = {
        "@@LIB@@": listing(LIB, LIB_ORDER).rstrip("\n"),
        "@@LIB_OUT@@": lib_out.rstrip("\n"),
        "@@SYMBOLS@@": script("symbols.sh").rstrip("\n"),
        "@@SYMBOLS_OUT@@": symbols_out.rstrip("\n"),
        "@@ABI_CHANGE@@": script("abi_change.sh").rstrip("\n"),
        "@@ABI_CHANGE_OUT@@": abi_change_out.rstrip("\n"),
        "@@INCOMPLETE@@": (BAD / "incomplete.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@INCOMPLETE_ERR@@": incomplete_err,
        "@@NO_GUARD@@": script("no_guard.sh").rstrip("\n"),
        "@@NO_GUARD_OUT@@": no_guard_out.rstrip("\n"),
        "@@RAII@@": (SOLO / "raii.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@RAII_OUT@@": raii_out.rstrip("\n"),
        "@@LEAK@@": (SOLO / "leak.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@LEAK_OUT@@": leak_out.rstrip("\n"),
        "@@BUILD_ARCHIVE@@": script("build_archive.sh").rstrip("\n"),
        "@@BUILD_ARCHIVE_OUT@@": build_archive_out.rstrip("\n"),
        "@@COLLISION@@": script("collision.sh").rstrip("\n"),
        "@@COLLISION_OUT@@": collision_out.rstrip("\n"),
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
