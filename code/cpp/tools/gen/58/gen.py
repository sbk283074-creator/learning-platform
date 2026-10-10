#!/usr/bin/env python3
"""Build Chapter 58 once, run everything it claims, and write the chapter.

Nothing in `58-design-patterns-and-architecture-in-cpp.md` is transcribed by
hand. Every `text` fence is the output a run actually produced, and every
multi-file listing is spliced from the real files beside this script.

    python3 tools/gen/58/gen.py

Re-run it after touching anything under `pimpl/`, `pimpl2/`, `broken/`,
`strategy/`, `observer/`, `slicing/`, `di/` or `solo/`.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIMPL = HERE / "pimpl"
PIMPL2 = HERE / "pimpl2"
BROKEN = HERE / "broken"
STRATEGY = HERE / "strategy"
OBSERVER = HERE / "observer"
SLICING = HERE / "slicing"
DI = HERE / "di"
SOLO = HERE / "solo"
BOOK = HERE.parents[2]
CHAPTER = BOOK / "chapters" / "58-design-patterns-and-architecture-in-cpp.md"
TEMPLATE = HERE / "chapter.md"
DUMP = HERE / "out"

CXX = "clang++"
STD = "-std=c++17"
WARN = ["-Wall", "-Wextra", "-Werror"]

BUILD_TIMEOUT = 600
RUN_TIMEOUT = 120

PIMPL_ORDER = ["widget.hpp", "widget.cpp", "main.cpp"]
BROKEN_ORDER = ["broken.hpp", "broken.cpp", "main.cpp"]
PIMPL_COPY_ORDER = ["counter.hpp", "counter.cpp", "main.cpp"]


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


def build_run(work: Path, sources: list[str]) -> str:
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


def build_files(work: Path, base: Path, order: list[str]) -> str:
    """Compile a multi-file listing the way `run-files` does."""
    root = copy_sources(base, order, work)
    sources = [str(root / n) for n in order if Path(n).suffix in (".c", ".cpp")]
    return build_run(root, sources)


def build_bad_files(work: Path, base: Path, order: list[str], want: str) -> str:
    root = copy_sources(base, order, work)
    sources = [str(root / n) for n in order if Path(n).suffix in (".c", ".cpp")]
    cmd = [CXX, STD, "-Wall", "-Wextra", "-I", str(root), "-o", str(root / "prog")] + sources
    proc = subprocess.run(cmd, cwd=root, capture_output=True, text=True,
                          timeout=BUILD_TIMEOUT)
    if proc.returncode == 0:
        raise SystemExit("expected a failure, but it built cleanly")
    if want not in proc.stderr:
        raise SystemExit(f"diagnostic does not contain {want!r}:\n{proc.stderr}")
    return want


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="ch58-", ignore_cleanup_errors=True) as td:
        root = Path(td)

        pimpl_out = build_files(root / "pimpl", PIMPL, PIMPL_ORDER)
        broken_err = build_bad_files(
            root / "broken", BROKEN, BROKEN_ORDER,
            "invalid application of 'sizeof' to an incomplete type 'Widget::Impl'")

        slicing_out = build_run(root / "slicing", [str(SLICING / "slicing.cpp")])
        strategy_out = build_run(root / "strategy", [str(STRATEGY / "strategy.cpp")])
        observer_out = build_run(root / "observer", [str(OBSERVER / "observer.cpp")])
        di_out = build_run(root / "di", [str(DI / "di.cpp")])

        # --- the four solutions, each captured from a real run ---
        factory_out = build_run(root / "factory", [str(SOLO / "factory.cpp")])
        pimpl_copy_out = build_files(root / "pimpl2", PIMPL2, PIMPL_COPY_ORDER)
        function_policy_out = build_run(root / "functionpolicy",
                                       [str(SOLO / "function_policy.cpp")])
        owned_out = build_run(root / "owned", [str(SOLO / "owned.cpp")])

        if not DUMP.exists():
            DUMP.mkdir(parents=True)
        for name, value in {"pimpl": pimpl_out, "slicing": slicing_out,
                            "strategy": strategy_out, "observer": observer_out,
                            "di": di_out}.items():
            (DUMP / f"{name}.txt").write_text(value, encoding="utf-8")

    text = TEMPLATE.read_text(encoding="utf-8")
    replacements = {
        "@@PIMPL@@": listing(PIMPL, PIMPL_ORDER).rstrip("\n"),
        "@@PIMPL_OUT@@": pimpl_out.rstrip("\n"),
        "@@BROKEN@@": listing(BROKEN, BROKEN_ORDER).rstrip("\n"),
        "@@BROKEN_ERR@@": broken_err,
        "@@SLICING@@": (SLICING / "slicing.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@SLICING_OUT@@": slicing_out.rstrip("\n"),
        "@@STRATEGY@@": (STRATEGY / "strategy.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@STRATEGY_OUT@@": strategy_out.rstrip("\n"),
        "@@OBSERVER@@": (OBSERVER / "observer.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@OBSERVER_OUT@@": observer_out.rstrip("\n"),
        "@@DI@@": (DI / "di.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@DI_OUT@@": di_out.rstrip("\n"),
        "@@FACTORY@@": (SOLO / "factory.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@FACTORY_OUT@@": factory_out.rstrip("\n"),
        "@@PIMPL_COPY@@": listing(PIMPL2, PIMPL_COPY_ORDER).rstrip("\n"),
        "@@PIMPL_COPY_OUT@@": pimpl_copy_out.rstrip("\n"),
        "@@FUNCTION_POLICY@@": (SOLO / "function_policy.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@FUNCTION_POLICY_OUT@@": function_policy_out.rstrip("\n"),
        "@@OWNED@@": (SOLO / "owned.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@OWNED_OUT@@": owned_out.rstrip("\n"),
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
