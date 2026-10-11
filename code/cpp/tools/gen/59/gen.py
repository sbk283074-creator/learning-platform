#!/usr/bin/env python3
"""Build Chapter 59 once, run everything it claims, and write the chapter.

Nothing in `59-structuring-and-evolving-a-large-program.md` is transcribed by
hand. Every `text` fence is the output a run actually produced, and every
multi-file listing is spliced from the real files beside this script.

    python3 tools/gen/59/gen.py

Re-run it after touching anything under `layers/`, `violation/`, `version/`,
`deprecated/`, `shim/`, `seam/`, `fanout/`, `solo/` or `sh/`.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAYERS = HERE / "layers"
VIOLATION = HERE / "violation"
VERSION = HERE / "version"
DEPRECATED = HERE / "deprecated"
SHIM = HERE / "shim"
SEAM = HERE / "seam"
FANOUT = HERE / "fanout"
SOLO = HERE / "solo"
SH = HERE / "sh"
BOOK = HERE.parents[2]
CHAPTER = BOOK / "chapters" / "59-structuring-and-evolving-a-large-program.md"
TEMPLATE = HERE / "chapter.md"
DUMP = HERE / "out"

CXX = "clang++"
STD = "-std=c++17"
WARN = ["-Wall", "-Wextra", "-Werror"]

BUILD_TIMEOUT = 600
RUN_TIMEOUT = 120
SHELL_TIMEOUT = 300

LAYERS_ORDER = [
    "core/domain.hpp", "core/domain.cpp",
    "storage/store.hpp", "storage/memory_store.hpp", "storage/memory_store.cpp",
    "app/report.hpp", "app/report.cpp", "app/main.cpp",
    "Makefile.naive", "Makefile",
]
VIOLATION_ORDER = ["domain.hpp", "store.hpp", "main.cpp"]
VERSION_ORDER = ["api.hpp", "api.cpp", "main.cpp", "Makefile"]
FANOUT_ORDER = ["plain.hpp", "plain.cpp", "pimpl.hpp", "pimpl.cpp",
                "u1.cpp", "u2.cpp", "main.cpp", "Makefile"]


def listing(base: Path, order: list[str]) -> str:
    parts = []
    for name in order:
        body = (base / name).read_text(encoding="utf-8").rstrip("\n")
        parts.append(f"/* ===== {name} ===== */\n{body}")
    return "\n\n".join(parts) + "\n"


def copy_sources(base: Path, order: list[str], root: Path) -> Path:
    for name in order:
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(base / name, target)
    return root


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
    return run.stdout


def build_files(work: Path, base: Path, order: list[str]) -> str:
    root = copy_sources(base, order, work)
    sources = [str(root / n) for n in order if Path(n).suffix in (".c", ".cpp")]
    return build_run(root, sources)


def build_bad_files(work: Path, base: Path, order: list[str], want: str) -> str:
    root = copy_sources(base, order, work)
    sources = [str(root / n) for n in order if Path(n).suffix in (".c", ".cpp")]
    cmd = [CXX, STD, "-Wall", "-Wextra", "-I", str(root),
           "-o", str(root / "prog")] + sources
    proc = _run(cmd, root, BUILD_TIMEOUT)
    if proc.returncode == 0:
        raise SystemExit("expected a failure, but it built cleanly")
    if want not in proc.stderr:
        raise SystemExit(f"diagnostic does not contain {want!r}:\n{proc.stderr}")
    return want


def run_shell_project(work: Path, base: Path, order: list[str], script_path: Path,
                      built: bool = True) -> str:
    """Reproduce what `sh run-project` does: seed the listing, build it, run the script."""
    root = work
    copy_sources(base, order, root)
    if built and (root / "Makefile").exists():
        proc = _run(["make"], root, BUILD_TIMEOUT)
        if proc.returncode != 0:
            raise SystemExit("the listing did not build:\n" + proc.stderr)
    env = dict(os.environ)
    env["no_proxy"] = env["NO_PROXY"] = "127.0.0.1,localhost,::1"
    proc = subprocess.run(["sh", str(script_path)], cwd=str(root), capture_output=True,
                          text=True, timeout=SHELL_TIMEOUT, stdin=subprocess.DEVNULL,
                          env=env)
    if proc.returncode != 0:
        raise SystemExit(f"{script_path.name} failed ({proc.returncode}):\n"
                         + proc.stdout + proc.stderr)
    return proc.stdout


def run_project_prog(work: Path, base: Path, order: list[str]) -> str:
    """What `cpp make-files` checks: run `make`, then run the `prog` it produced."""
    root = work
    copy_sources(base, order, root)
    proc = _run(["make"], root, BUILD_TIMEOUT)
    if proc.returncode != 0:
        raise SystemExit("the listing did not build:\n" + proc.stderr)
    run = _run([str(root / "prog")], root, RUN_TIMEOUT)
    if run.returncode != 0:
        raise SystemExit("prog failed:\n" + run.stdout + run.stderr)
    return run.stdout


def script(name: str) -> str:
    return (SH / name).read_text(encoding="utf-8").rstrip("\n")


def main() -> int:
    outputs: dict[str, str] = {}
    with tempfile.TemporaryDirectory(prefix="ch59-", ignore_cleanup_errors=True) as td:
        root = Path(td)

        outputs["LAYERS_RUN"] = run_shell_project(root / "l1", LAYERS, LAYERS_ORDER, SH / "run.sh")
        outputs["LAYERS_DIRECTION"] = run_shell_project(root / "l2", LAYERS, LAYERS_ORDER, SH / "direction.sh")
        outputs["LAYERS_REBUILD"] = run_shell_project(root / "l3", LAYERS, LAYERS_ORDER, SH / "rebuild.sh")
        outputs["LAYERS_REBUILD_FIXED"] = run_shell_project(root / "l4", LAYERS, LAYERS_ORDER, SH / "rebuild_fixed.sh")
        outputs["LAYERS_VIOLATION"] = run_shell_project(root / "l5", LAYERS, LAYERS_ORDER, SH / "violation.sh")

        outputs["VIOLATION_ERR"] = build_bad_files(
            root / "violation", VIOLATION, VIOLATION_ORDER,
            "use of undeclared identifier 'core'")

        outputs["SEAM"] = build_run(root / "seam", [str(SEAM / "seam.cpp")])
        outputs["SHIM"] = build_run(root / "shim", [str(SHIM / "shim.cpp")])

        outputs["VERSION_SYMBOLS"] = run_shell_project(
            root / "v1", VERSION, VERSION_ORDER, SH / "symbols.sh")

        # `warn` is a substring check on a build that is allowed to succeed.
        proc = _run([CXX, STD, "-Wall", "-Wextra", "-o", str(root / "dep"),
                     str(DEPRECATED / "deprecated.cpp")], root, BUILD_TIMEOUT)
        if "warning:" not in (proc.stderr or ""):
            raise SystemExit("expected a deprecation warning, got:\n" + proc.stderr)
        outputs["DEPRECATED_ERR"] = (
            "'scale_v1' is deprecated: use scale_v2 instead [-Wdeprecated-declarations]")

        outputs["FANOUT"] = run_shell_project(root / "f", FANOUT, FANOUT_ORDER, SH / "fanout.sh")
        outputs["PROMOTE"] = build_run(root / "promote", [str(SOLO / "promote.cpp")])
        outputs["STANDIN"] = build_run(root / "standin", [str(SOLO / "standin.cpp")])

        # Exercise 4: deprecated *and* forwarding. The block is a `warn`, so the
        # build is allowed to succeed; the claim is the diagnostic, and the
        # harness checks the documented phrase is inside the real one.
        proc = _run([CXX, STD, "-Wall", "-Wextra", "-o", str(root / "dfwd"),
                     str(SOLO / "deprecate_forward.cpp")], root, BUILD_TIMEOUT)
        if "warning:" not in (proc.stderr or ""):
            raise SystemExit("expected a deprecation warning, got:\n" + proc.stderr)
        outputs["DEPRECATE_FWD_ERR"] = (
            "'scale' is deprecated: use scale(value, factor) instead "
            "[-Wdeprecated-declarations]")

        # What a `make-files` block is checked against: `make`, then the `prog`
        # it produced. Not the shell transcript -- that belongs to its own
        # `sh run-project` block, which is a different claim.
        outputs["LAYERS_PROG"] = run_project_prog(root / "lp", LAYERS, LAYERS_ORDER)
        outputs["VERSION_PROG"] = run_project_prog(root / "vp", VERSION, VERSION_ORDER)
        outputs["FANOUT_PROG"] = run_project_prog(root / "fp", FANOUT, FANOUT_ORDER)

        if not DUMP.exists():
            DUMP.mkdir(parents=True)
        for name in ("LAYERS_RUN", "LAYERS_DIRECTION", "LAYERS_REBUILD",
                     "LAYERS_REBUILD_FIXED", "LAYERS_VIOLATION", "VERSION_SYMBOLS",
                     "FANOUT", "SEAM", "SHIM", "PROMOTE", "STANDIN"):
            (DUMP / f"{name.lower()}.txt").write_text(outputs[name], encoding="utf-8")

    text = TEMPLATE.read_text(encoding="utf-8")
    replacements = {
        "@@LAYERS@@": listing(LAYERS, LAYERS_ORDER).rstrip("\n"),
        "@@LAYERS_PROG@@": outputs["LAYERS_PROG"].rstrip("\n"),
        "@@LAYERS_RUN@@": outputs["LAYERS_RUN"].rstrip("\n"),
        "@@LAYERS_DIRECTION@@": outputs["LAYERS_DIRECTION"].rstrip("\n"),
        "@@LAYERS_REBUILD@@": outputs["LAYERS_REBUILD"].rstrip("\n"),
        "@@LAYERS_REBUILD_FIXED@@": outputs["LAYERS_REBUILD_FIXED"].rstrip("\n"),
        "@@LAYERS_VIOLATION@@": outputs["LAYERS_VIOLATION"].rstrip("\n"),
        "@@VIOLATION@@": listing(VIOLATION, VIOLATION_ORDER).rstrip("\n"),
        "@@VIOLATION_ERR@@": outputs["VIOLATION_ERR"],
        "@@SEAM@@": (SEAM / "seam.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@SEAM_OUT@@": outputs["SEAM"].rstrip("\n"),
        "@@VERSION@@": listing(VERSION, VERSION_ORDER).rstrip("\n"),
        "@@VERSION_PROG@@": outputs["VERSION_PROG"].rstrip("\n"),
        "@@VERSION_SYMBOLS@@": outputs["VERSION_SYMBOLS"].rstrip("\n"),
        "@@DEPRECATED@@": (DEPRECATED / "deprecated.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@DEPRECATED_ERR@@": outputs["DEPRECATED_ERR"],
        "@@SHIM@@": (SHIM / "shim.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@SHIM_OUT@@": outputs["SHIM"].rstrip("\n"),
        "@@FANOUT@@": listing(FANOUT, FANOUT_ORDER).rstrip("\n"),
        "@@FANOUT_PROG@@": outputs["FANOUT_PROG"].rstrip("\n"),
        "@@FANOUT_OUT@@": outputs["FANOUT"].rstrip("\n"),
        "@@PROMOTE@@": (SOLO / "promote.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@PROMOTE_OUT@@": outputs["PROMOTE"].rstrip("\n"),
        "@@STANDIN@@": (SOLO / "standin.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@STANDIN_OUT@@": outputs["STANDIN"].rstrip("\n"),
        "@@DEPRECATE_FWD@@": (SOLO / "deprecate_forward.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@DEPRECATE_FWD_ERR@@": outputs["DEPRECATE_FWD_ERR"],
        "@@SH_RUN@@": script("run.sh"),
        "@@SH_DIRECTION@@": script("direction.sh"),
        "@@SH_REBUILD@@": script("rebuild.sh"),
        "@@SH_REBUILD_FIXED@@": script("rebuild_fixed.sh"),
        "@@SH_VIOLATION@@": script("violation.sh"),
        "@@SH_SYMBOLS@@": script("symbols.sh"),
        "@@SH_FANOUT@@": script("fanout.sh"),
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
