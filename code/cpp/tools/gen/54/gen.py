#!/usr/bin/env python3
"""Build Chapter 54 once, run everything it claims, and write the chapter.

Nothing in `54-the-toolchain-build-and-debug-reference.md` is transcribed by hand. Every
`text` fence is the output a run actually produced, and the two multi-file listings are
spliced from the real files beside this script, so the chapter cannot drift from the code
it teaches.

    python3 tools/gen/54/gen.py

Re-run it after touching anything under `srv/`, `dup/`, `split/`, `overload/`, `missing/`,
`dupheader/`, `solo/` or `sh/`.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRV = HERE / "srv"
DUP = HERE / "dup"
SPLIT = HERE / "split"
OVERLOAD = HERE / "overload"
MISSING = HERE / "missing"
DUPHDR = HERE / "dupheader"
PROG = HERE / "solo"
SH = HERE / "sh"
BOOK = HERE.parents[2]
CHAPTER = BOOK / "chapters" / "54-the-toolchain-build-and-debug-reference.md"
TEMPLATE = HERE / "chapter.md"
DUMP = HERE / "out"

CXX = "clang++"
STD = "-std=c++17"
WARN = ["-Wall", "-Wextra", "-Werror"]
SAN = ["-fsanitize=address,undefined", "-fno-omit-frame-pointer", "-g"]

# Generous on purpose. This tree is shared, and a loaded machine must not be
# able to turn a working chapter into a reported failure -- a flaky check is
# worse than no check, because it teaches you to ignore the result.
BUILD_TIMEOUT = 600

# The order each listing is spliced in, which is the order a reader reads it.
SRV_ORDER = ["square.hpp", "square.cpp", "main.cpp"]
DUP_ORDER = ["one.cpp", "two.cpp"]
SPLIT_ORDER = ["greet.hpp", "greet.cpp", "greet_main.cpp"]
OVERLOAD_ORDER = ["square.hpp", "square.cpp", "main.cpp"]
MISSING_ORDER = ["square.hpp", "main.cpp"]
DUPHDR_ORDER = ["util.hpp", "main.cpp", "other.cpp"]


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


def listing(where: Path, order: list[str]) -> str:
    parts = []
    for name in order:
        body = (where / name).read_text(encoding="utf-8").rstrip("\n")
        parts.append(f"/* ===== {name} ===== */\n{body}")
    return "\n\n".join(parts) + "\n"


def copy_sources(where: Path, order: list[str], root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    for name in order:
        shutil.copy(where / name, root / name)
    return root


def build_run(work: Path, sources: list[str]) -> str:
    """Compile with the harness's own flags and return the program's stdout."""
    work.mkdir(parents=True, exist_ok=True)
    exe = work / "prog"
    cmd = [CXX, STD] + WARN + ["-I", str(work), "-o", str(exe)] + sources
    proc = subprocess.run(cmd, cwd=work, capture_output=True, text=True, timeout=BUILD_TIMEOUT)
    if proc.returncode != 0:
        raise SystemExit("did not build:\n" + proc.stdout + proc.stderr)
    run = subprocess.run([str(exe)], cwd=work, capture_output=True, text=True, timeout=120)
    return run.stdout


def build_bad(work: Path, sources: list[str], want: str) -> str:
    """Compile without -Werror (as `bad` does) and confirm the quoted diagnostic."""
    work.mkdir(parents=True, exist_ok=True)
    cmd = [CXX, STD, "-Wall", "-Wextra", "-I", str(work), "-o", str(work / "prog")] + sources
    proc = subprocess.run(cmd, cwd=work, capture_output=True, text=True, timeout=BUILD_TIMEOUT)
    if proc.returncode == 0:
        raise SystemExit("expected a failure, but it built cleanly")
    if want not in proc.stderr:
        raise SystemExit(f"diagnostic does not contain {want!r}:\n{proc.stderr}")
    return want


def run_san_catch(work: Path, source: Path, want: str) -> str:
    """Build with the sanitizer and confirm the report the fence will quote."""
    work.mkdir(parents=True, exist_ok=True)
    exe = work / "prog"
    cmd = [CXX, STD] + WARN + SAN + ["-o", str(exe), str(source)]
    proc = subprocess.run(cmd, cwd=work, capture_output=True, text=True, timeout=BUILD_TIMEOUT)
    if proc.returncode != 0:
        raise SystemExit("did not build:\n" + proc.stdout + proc.stderr)
    run = subprocess.run([str(exe)], cwd=work, capture_output=True, text=True, timeout=120)
    blob = (run.stdout or "") + (run.stderr or "")
    if run.returncode == 0 and "AddressSanitizer" not in blob:
        raise SystemExit("expected a sanitizer report, but the run was clean")
    if want not in blob:
        raise SystemExit(f"report does not contain {want!r}:\n{blob[:2000]}")
    return want


def main() -> int:
    # The system temp directory, and cleanup errors ignored: this sandbox refuses
    # some deletes, and a directory left behind in /tmp is cheaper than a build
    # that reports a failure it did not have.
    with tempfile.TemporaryDirectory(prefix="ch54-", ignore_cleanup_errors=True) as td:
        root = Path(td)

        stages_out = sh(script("stages.sh"), root / "stages", "stages.sh")
        odr_out = sh(script("odr.sh"), root / "odr", "odr.sh")

        srv_dir = copy_sources(SRV, SRV_ORDER, root / "srv")
        srv_out = build_run(srv_dir, [str(srv_dir / n) for n in ("main.cpp", "square.cpp")])

        # `sh run-project` seeds the script's directory with the listing's files,
        # so the captured transcript must come from a directory that holds them.
        symbols_out = sh(script("symbols.sh"), copy_sources(SRV, SRV_ORDER, root / "symbols"),
                         "symbols.sh")

        dup_dir = copy_sources(DUP, DUP_ORDER, root / "dup")
        dup_err = build_bad(dup_dir, [str(dup_dir / n) for n in DUP_ORDER],
                            "duplicate symbol '_main'")

        asserts_out = build_run(root / "asserts", [str(PROG / "asserts.cpp")])
        bad_assert_err = build_bad(root / "badassert", [str(PROG / "bad_assert.cpp")],
                                   "static assertion failed due to requirement 'sizeof(int) == 8'")
        oob_err = run_san_catch(root / "oob", PROG / "oob.cpp",
                                "AddressSanitizer: heap-buffer-overflow")

        # --- the six solutions, each captured from a real run ---
        split_dir = copy_sources(SPLIT, SPLIT_ORDER, root / "split")
        split_out = build_run(split_dir,
                              [str(split_dir / n) for n in ("greet_main.cpp", "greet.cpp")])
        split_nm_out = sh(script("split.sh"), split_dir, "split.sh")

        overload_dir = copy_sources(OVERLOAD, OVERLOAD_ORDER, root / "overload")
        overload_out = build_run(overload_dir,
                                 [str(overload_dir / n) for n in ("main.cpp", "square.cpp")])
        # The `nm` block is `sh run-project`, so its transcript must come from a
        # directory seeded with the listing that precedes it in the chapter.
        overload_nm_out = sh(script("overload.sh"), overload_dir, "overload.sh")

        missing_dir = copy_sources(MISSING, MISSING_ORDER, root / "missing")
        missing_err = build_bad(missing_dir, [str(missing_dir / "main.cpp")],
                                '"square(int)", referenced from:')

        duphdr_dir = copy_sources(DUPHDR, DUPHDR_ORDER, root / "dupheader")
        duphdr_err = build_bad(duphdr_dir,
                               [str(duphdr_dir / n) for n in ("main.cpp", "other.cpp")],
                               "duplicate symbol 'helper(int)'")

        assertnote_err = build_bad(root / "assertnote", [str(PROG / "assert_note.cpp")],
                                   "note: expression evaluates to '40 == 64'")

        if not DUMP.exists():
            DUMP.mkdir(parents=True)
        for name, value in {"stages": stages_out, "odr": odr_out,
                            "symbols": symbols_out, "srv": srv_out}.items():
            (DUMP / f"{name}.txt").write_text(value, encoding="utf-8")

    text = TEMPLATE.read_text(encoding="utf-8")
    replacements = {
        "@@STAGES@@": script("stages.sh").rstrip("\n"),
        "@@STAGES_OUT@@": stages_out.rstrip("\n"),
        "@@SRC@@": listing(SRV, SRV_ORDER).rstrip("\n"),
        "@@SRC_OUT@@": srv_out.rstrip("\n"),
        "@@SYMBOLS@@": script("symbols.sh").rstrip("\n"),
        "@@SYMBOLS_OUT@@": symbols_out.rstrip("\n"),
        "@@DUP@@": listing(DUP, DUP_ORDER).rstrip("\n"),
        "@@DUP_ERR@@": dup_err,
        "@@ODR@@": script("odr.sh").rstrip("\n"),
        "@@ODR_OUT@@": odr_out.rstrip("\n"),
        "@@ASSERTS@@": (PROG / "asserts.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@ASSERTS_OUT@@": asserts_out.rstrip("\n"),
        "@@BADASSERT@@": (PROG / "bad_assert.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@BADASSERT_ERR@@": bad_assert_err,
        "@@OOB@@": (PROG / "oob.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@OOB_ERR@@": oob_err,
        "@@SPLIT@@": listing(SPLIT, SPLIT_ORDER).rstrip("\n"),
        "@@SPLIT_OUT@@": split_out.rstrip("\n"),
        "@@SPLIT_NM@@": script("split.sh").rstrip("\n"),
        "@@SPLIT_NM_OUT@@": split_nm_out.rstrip("\n"),
        "@@OVERLOAD@@": listing(OVERLOAD, OVERLOAD_ORDER).rstrip("\n"),
        "@@OVERLOAD_OUT@@": overload_out.rstrip("\n"),
        "@@OVERLOAD_NM@@": script("overload.sh").rstrip("\n"),
        "@@OVERLOAD_NM_OUT@@": overload_nm_out.rstrip("\n"),
        "@@MISSING@@": listing(MISSING, MISSING_ORDER).rstrip("\n"),
        "@@MISSING_ERR@@": missing_err,
        "@@DUPHDR@@": listing(DUPHDR, DUPHDR_ORDER).rstrip("\n"),
        "@@DUPHDR_ERR@@": duphdr_err,
        "@@ASSERTNOTE@@": (PROG / "assert_note.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@ASSERTNOTE_ERR@@": assertnote_err,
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
