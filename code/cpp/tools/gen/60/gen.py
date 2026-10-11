#!/usr/bin/env python3
"""Build Chapter 60 once, run everything it claims, and write the chapter.

Nothing in `60-complexity-and-the-cost-model.md` is transcribed by hand. Every
`text` fence is the output a run actually produced, and every multi-file listing
is spliced from the real files beside this script.

    python3 tools/gen/60/gen.py

Re-run it after touching anything under `count/`, `amortise/`, `cache/`,
`chrono/`, `solo/` or `sh/`.

The two timing-based blocks are the exception worth naming: they print a
*verdict* rather than a duration, because a duration is a property of the
machine and a fence has to match exactly. The verdicts were measured stable
across repeated runs at each optimisation level.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
COUNT = HERE / "count"
AMORTISE = HERE / "amortise"
CACHE = HERE / "cache"
CHRONO = HERE / "chrono"
SOLO = HERE / "solo"
SH = HERE / "sh"
BOOK = HERE.parents[2]
CHAPTER = BOOK / "chapters" / "60-complexity-and-the-cost-model.md"
TEMPLATE = HERE / "chapter.md"
DUMP = HERE / "out"

CXX = "clang++"
STD = "-std=c++17"
WARN = ["-Wall", "-Wextra", "-Werror"]

BUILD_TIMEOUT = 600
RUN_TIMEOUT = 180
SHELL_TIMEOUT = 300

CACHE_ORDER = ["cache.cpp"]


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


def main() -> int:
    outputs: dict[str, str] = {}
    with tempfile.TemporaryDirectory(prefix="ch60-", ignore_cleanup_errors=True) as td:
        root = Path(td)

        outputs["COUNT"] = build_run(root / "count", [str(COUNT / "count.cpp")])
        outputs["CASES"] = build_run(root / "cases", [str(COUNT / "cases.cpp")])
        outputs["AMORTISE"] = build_run(root / "amortise", [str(AMORTISE / "amortise.cpp")])
        outputs["QUADRATIC"] = build_run(root / "quad", [str(AMORTISE / "quadratic.cpp")])
        outputs["CACHE"] = build_run(root / "cache", [str(CACHE / "cache.cpp")])
        outputs["CHRONO"] = build_run(root / "chrono", [str(CHRONO / "chrono.cpp")])
        outputs["QUEUE"] = build_run(root / "queue", [str(SOLO / "queue.cpp")])
        outputs["SEARCH"] = build_run(root / "search", [str(SOLO / "search.cpp")])
        outputs["GROWTH"] = build_run(root / "growth", [str(SOLO / "growth.cpp")])
        outputs["ADAPTIVE"] = build_run(root / "adaptive", [str(SOLO / "adaptive.cpp")])

        outputs["OPTIMISED"] = run_shell_project(
            root / "opt", CACHE, CACHE_ORDER, SH / "optimised.sh")
        outputs["OPTIMISED_O1"] = run_shell_project(
            root / "opt1", CACHE, CACHE_ORDER, SH / "optimised_o1.sh")

        if not DUMP.exists():
            DUMP.mkdir(parents=True)
        for name in ("COUNT", "CASES", "AMORTISE", "QUADRATIC", "CACHE", "CHRONO",
                     "QUEUE", "SEARCH", "GROWTH", "ADAPTIVE", "OPTIMISED",
                     "OPTIMISED_O1"):
            (DUMP / f"{name.lower()}.txt").write_text(outputs[name], encoding="utf-8")

    text = TEMPLATE.read_text(encoding="utf-8")
    replacements = {
        "@@COUNT@@": (COUNT / "count.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@COUNT_OUT@@": outputs["COUNT"].rstrip("\n"),
        "@@CASES@@": (COUNT / "cases.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@CASES_OUT@@": outputs["CASES"].rstrip("\n"),
        "@@AMORTISE@@": (AMORTISE / "amortise.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@AMORTISE_OUT@@": outputs["AMORTISE"].rstrip("\n"),
        "@@QUADRATIC@@": (AMORTISE / "quadratic.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@QUADRATIC_OUT@@": outputs["QUADRATIC"].rstrip("\n"),
        "@@CACHE@@": listing(CACHE, CACHE_ORDER).rstrip("\n"),
        "@@CACHE_OUT@@": outputs["CACHE"].rstrip("\n"),
        "@@SH_OPTIMISED@@": script("optimised.sh"),
        "@@OPTIMISED_OUT@@": outputs["OPTIMISED"].rstrip("\n"),
        "@@SH_OPTIMISED_O1@@": script("optimised_o1.sh"),
        "@@OPTIMISED_O1_OUT@@": outputs["OPTIMISED_O1"].rstrip("\n"),
        "@@CHRONO@@": (CHRONO / "chrono.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@CHRONO_OUT@@": outputs["CHRONO"].rstrip("\n"),
        "@@QUEUE@@": (SOLO / "queue.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@QUEUE_OUT@@": outputs["QUEUE"].rstrip("\n"),
        "@@SEARCH@@": (SOLO / "search.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@SEARCH_OUT@@": outputs["SEARCH"].rstrip("\n"),
        "@@GROWTH@@": (SOLO / "growth.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@GROWTH_OUT@@": outputs["GROWTH"].rstrip("\n"),
        "@@ADAPTIVE@@": (SOLO / "adaptive.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@ADAPTIVE_OUT@@": outputs["ADAPTIVE"].rstrip("\n"),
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
