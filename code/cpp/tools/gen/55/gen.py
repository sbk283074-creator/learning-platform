#!/usr/bin/env python3
"""Build Chapter 55 once, run everything it claims, and write the chapter.

Nothing in `55-the-object-model-the-abi-and-the-linker.md` is transcribed by
hand. Every `text` fence is the output a run actually produced, and every
multi-file listing is spliced from the real files beside this script.

    python3 tools/gen/55/gen.py

Re-run it after touching anything under `layout/`, `vtable/`, `ctor/`,
`mangle/`, `externc/`, `abi/`, `bad/`, `solo/` or `sh/`.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAYOUT = HERE / "layout"
VTABLE = HERE / "vtable"
CTOR = HERE / "ctor"
MANGLE = HERE / "mangle"
EXTERNC = HERE / "externc"
ABI = HERE / "abi"
BAD = HERE / "bad"
SOLO = HERE / "solo"
SH = HERE / "sh"
BOOK = HERE.parents[2]
CHAPTER = BOOK / "chapters" / "55-the-object-model-the-abi-and-the-linker.md"
TEMPLATE = HERE / "chapter.md"
DUMP = HERE / "out"

CXX = "clang++"
STD = "-std=c++17"
WARN = ["-Wall", "-Wextra", "-Werror"]

# Generous on purpose: this tree is shared, and a loaded machine must not be
# able to turn a working chapter into a reported failure.
BUILD_TIMEOUT = 600
RUN_TIMEOUT = 120

# The order each listing is spliced in, which is the order a reader reads it.
MANGLE_ORDER = ["shapes.hpp", "shapes.cpp", "main.cpp"]
EXTERNC_ORDER = ["square.h", "square.c", "main.cpp", "Makefile"]
ABI_ORDER = ["v1/config.hpp", "v2/config.hpp", "writer.cpp", "reader.cpp",
             "main.cpp", "Makefile"]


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
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(base / name, target)
    return root


def build_run(work: Path, sources: list[str]) -> str:
    """Compile with the harness's own flags and return the program's stdout."""
    work.mkdir(parents=True, exist_ok=True)
    exe = work / "prog"
    cmd = [CXX, STD] + WARN + ["-I", str(work), "-o", str(exe)] + sources
    proc = subprocess.run(cmd, cwd=work, capture_output=True, text=True,
                          timeout=BUILD_TIMEOUT)
    if proc.returncode != 0:
        raise SystemExit("did not build:\n" + proc.stdout + proc.stderr)
    run = subprocess.run([str(exe)], cwd=work, capture_output=True, text=True,
                         timeout=RUN_TIMEOUT)
    return run.stdout


def build_bad(work: Path, sources: list[str], want: str) -> str:
    """Compile without -Werror (as `bad` does) and confirm the quoted diagnostic."""
    work.mkdir(parents=True, exist_ok=True)
    cmd = [CXX, STD, "-Wall", "-Wextra", "-I", str(work), "-o", str(work / "prog")] + sources
    proc = subprocess.run(cmd, cwd=work, capture_output=True, text=True,
                          timeout=BUILD_TIMEOUT)
    if proc.returncode == 0:
        raise SystemExit("expected a failure, but it built cleanly")
    if want not in proc.stderr:
        raise SystemExit(f"diagnostic does not contain {want!r}:\n{proc.stderr}")
    return want


def build_make_run(work: Path) -> str:
    """Let the listing's own Makefile build it, then run the program."""
    make = subprocess.run(["make"], cwd=work, capture_output=True, text=True,
                          timeout=BUILD_TIMEOUT)
    if make.returncode != 0:
        raise SystemExit("make failed:\n" + make.stdout + make.stderr)
    run = subprocess.run([str(work / "prog")], cwd=work, capture_output=True,
                         text=True, timeout=RUN_TIMEOUT)
    if run.returncode != 0:
        raise SystemExit(f"prog exited {run.returncode}:\n{run.stdout}\n{run.stderr}")
    return run.stdout


def sh_project(base: Path, order: list[str], script_text: str, label: str,
               use_make: bool) -> str:
    """Mirror `sh run-project`: seed the directory, build it, then run the script."""
    root = Path(tempfile.mkdtemp(prefix="ch55-seed-"))
    copy_sources(base, order, root)
    if use_make:
        make = subprocess.run(["make"], cwd=root, capture_output=True, text=True,
                              timeout=BUILD_TIMEOUT)
        if make.returncode != 0:
            raise SystemExit(f"{label}: the seeded make failed:\n"
                             + make.stdout + make.stderr)
    else:
        sources = [str(root / n) for n in order if Path(n).suffix in (".c", ".cpp")]
        cmd = [CXX, STD] + WARN + ["-I", str(root), "-o", str(root / "prog")] + sources
        proc = subprocess.run(cmd, cwd=root, capture_output=True, text=True,
                              timeout=BUILD_TIMEOUT)
        if proc.returncode != 0:
            raise SystemExit(f"{label}: the seeded listing did not build:\n"
                             + proc.stdout + proc.stderr)
    return sh(script_text, root, label)


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="ch55-", ignore_cleanup_errors=True) as td:
        root = Path(td)

        layout_out = build_run(root / "layout", [str(LAYOUT / "layout.cpp")])
        vtable_out = build_run(root / "vtable", [str(VTABLE / "vtable.cpp")])
        ctor_out = build_run(root / "ctor", [str(CTOR / "virt_ctor.cpp")])
        c_linkage_err = build_bad(root / "clinkage", [str(BAD / "c_linkage.cpp")],
                                  "conflicting types for 'measure'")

        vtable_nm_out = sh(script("vtable.sh"), root / "vtablesyms", "vtable.sh")

        mangle_dir = copy_sources(MANGLE, MANGLE_ORDER, root / "mangle")
        mangle_out = build_run(mangle_dir,
                               [str(mangle_dir / n) for n in ("main.cpp", "shapes.cpp")])
        mangle_nm_out = sh_project(MANGLE, MANGLE_ORDER, script("mangle.sh"),
                                   "mangle.sh", use_make=False)

        externc_dir = copy_sources(EXTERNC, EXTERNC_ORDER, root / "externc")
        externc_out = build_make_run(externc_dir)
        externc_nm_out = sh_project(EXTERNC, EXTERNC_ORDER, script("externc.sh"),
                                    "externc.sh", use_make=True)

        abi_dir = copy_sources(ABI, ABI_ORDER, root / "abi")
        abi_out = build_make_run(abi_dir)
        abi_nm_out = sh_project(ABI, ABI_ORDER, script("abi.sh"), "abi.sh", use_make=True)

        # --- the four solutions, each captured from a real run ---
        packet_out = build_run(root / "packet", [str(SOLO / "packet.cpp")])
        dtor_out = build_run(root / "dtor", [str(SOLO / "dtor.cpp")])
        extern_c_sym_out = sh(script("extern_c_sym.sh"), root / "externcsym",
                              "extern_c_sym.sh")
        mangle_hand_out = sh(script("mangle_by_hand.sh"), root / "manglehand",
                             "mangle_by_hand.sh")

        if not DUMP.exists():
            DUMP.mkdir(parents=True)
        for name, value in {"layout": layout_out, "vtable": vtable_out,
                            "ctor": ctor_out, "mangle": mangle_out,
                            "externc": externc_out, "abi": abi_out}.items():
            (DUMP / f"{name}.txt").write_text(value, encoding="utf-8")

    text = TEMPLATE.read_text(encoding="utf-8")
    replacements = {
        "@@LAYOUT@@": (LAYOUT / "layout.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@LAYOUT_OUT@@": layout_out.rstrip("\n"),
        "@@VTABLE@@": (VTABLE / "vtable.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@VTABLE_OUT@@": vtable_out.rstrip("\n"),
        "@@VTABLE_NM@@": script("vtable.sh").rstrip("\n"),
        "@@VTABLE_NM_OUT@@": vtable_nm_out.rstrip("\n"),
        "@@CTOR@@": (CTOR / "virt_ctor.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@CTOR_OUT@@": ctor_out.rstrip("\n"),
        "@@CLINKAGE@@": (BAD / "c_linkage.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@CLINKAGE_ERR@@": c_linkage_err,
        "@@MANGLE@@": listing(MANGLE, MANGLE_ORDER).rstrip("\n"),
        "@@MANGLE_OUT@@": mangle_out.rstrip("\n"),
        "@@MANGLE_NM@@": script("mangle.sh").rstrip("\n"),
        "@@MANGLE_NM_OUT@@": mangle_nm_out.rstrip("\n"),
        "@@EXTERNC@@": listing(EXTERNC, EXTERNC_ORDER).rstrip("\n"),
        "@@EXTERNC_OUT@@": externc_out.rstrip("\n"),
        "@@EXTERNC_NM@@": script("externc.sh").rstrip("\n"),
        "@@EXTERNC_NM_OUT@@": externc_nm_out.rstrip("\n"),
        "@@ABI@@": listing(ABI, ABI_ORDER).rstrip("\n"),
        "@@ABI_OUT@@": abi_out.rstrip("\n"),
        "@@ABI_NM@@": script("abi.sh").rstrip("\n"),
        "@@ABI_NM_OUT@@": abi_nm_out.rstrip("\n"),
        "@@PACKET@@": (SOLO / "packet.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@PACKET_OUT@@": packet_out.rstrip("\n"),
        "@@DTOR@@": (SOLO / "dtor.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@DTOR_OUT@@": dtor_out.rstrip("\n"),
        "@@EXTERNC_SYM@@": script("extern_c_sym.sh").rstrip("\n"),
        "@@EXTERNC_SYM_OUT@@": extern_c_sym_out.rstrip("\n"),
        "@@MANGLE_HAND@@": script("mangle_by_hand.sh").rstrip("\n"),
        "@@MANGLE_HAND_OUT@@": mangle_hand_out.rstrip("\n"),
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
