#!/usr/bin/env python3
"""Build Chapter 61 once, run everything it claims, and write the chapter.

Nothing in `61-core-data-structures.md` is transcribed by hand. Every `text`
fence is the output a run actually produced, and every multi-file listing is
spliced from the real files beside this script.

    python3 tools/gen/61/gen.py

Re-run it after touching anything under `alloc/`, `hash/`, `heap/`, `maps/`,
`trie/`, `walk/`, `pitfall/`, `solo/` or `sh/`.

Almost everything here is a *count* -- allocations, relocations, comparisons,
probes, characters, nodes -- because a count is reproducible and a duration is
not. The one timing-based block prints verdicts, and its shell companion
recompiles the same source at -O2.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALLOC = HERE / "alloc"
HASH = HERE / "hash"
HEAP = HERE / "heap"
MAPS = HERE / "maps"
TRIE = HERE / "trie"
WALK = HERE / "walk"
PITFALL = HERE / "pitfall"
SOLO = HERE / "solo"
SH = HERE / "sh"
BOOK = HERE.parents[2]
CHAPTER = BOOK / "chapters" / "61-core-data-structures.md"
TEMPLATE = HERE / "chapter.md"
DUMP = HERE / "out"

CXX = "clang++"
STD = "-std=c++17"
WARN = ["-Wall", "-Wextra", "-Werror"]

BUILD_TIMEOUT = 600
RUN_TIMEOUT = 180
SHELL_TIMEOUT = 300

WALK_ORDER = ["walk.cpp"]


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
    with tempfile.TemporaryDirectory(prefix="ch61-", ignore_cleanup_errors=True) as td:
        root = Path(td)

        outputs["ALLOC"] = build_run(root / "alloc", [str(ALLOC / "alloc.cpp")])
        outputs["HASH"] = build_run(root / "hash", [str(HASH / "hash.cpp")])
        outputs["HEAP"] = build_run(root / "heap", [str(HEAP / "heap.cpp")])
        outputs["MAPS"] = build_run(root / "maps", [str(MAPS / "maps.cpp")])
        outputs["TRIE"] = build_run(root / "trie", [str(TRIE / "trie.cpp")])
        outputs["WALK"] = build_run(root / "walk", [str(WALK / "walk.cpp")])
        outputs["DEQUE"] = build_run(root / "deque", [str(SOLO / "deque.cpp")])
        outputs["LOOKUP"] = build_run(root / "lookup", [str(SOLO / "lookup.cpp")])
        outputs["HEAPPOP"] = build_run(root / "heappop", [str(SOLO / "heappop.cpp")])
        outputs["OPERATOR_INDEX"] = build_run(
            root / "opidx", [str(PITFALL / "operator_index.cpp")])

        outputs["WALK_OPT"] = run_shell_project(
            root / "wopt", WALK, WALK_ORDER, SH / "walk_opt.sh")

        if not DUMP.exists():
            DUMP.mkdir(parents=True)
        for name in ("ALLOC", "HASH", "HEAP", "MAPS", "TRIE", "WALK", "DEQUE",
                     "LOOKUP", "HEAPPOP", "OPERATOR_INDEX", "WALK_OPT"):
            (DUMP / f"{name.lower()}.txt").write_text(outputs[name], encoding="utf-8")

    text = TEMPLATE.read_text(encoding="utf-8")
    replacements = {
        "@@ALLOC@@": (ALLOC / "alloc.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@ALLOC_OUT@@": outputs["ALLOC"].rstrip("\n"),
        "@@HASH@@": (HASH / "hash.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@HASH_OUT@@": outputs["HASH"].rstrip("\n"),
        "@@HEAP@@": (HEAP / "heap.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@HEAP_OUT@@": outputs["HEAP"].rstrip("\n"),
        "@@MAPS@@": (MAPS / "maps.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@MAPS_OUT@@": outputs["MAPS"].rstrip("\n"),
        "@@TRIE@@": (TRIE / "trie.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@TRIE_OUT@@": outputs["TRIE"].rstrip("\n"),
        "@@WALK@@": listing(WALK, WALK_ORDER).rstrip("\n"),
        "@@WALK_OUT@@": outputs["WALK"].rstrip("\n"),
        "@@SH_WALK_OPT@@": script("walk_opt.sh"),
        "@@WALK_OPT_OUT@@": outputs["WALK_OPT"].rstrip("\n"),
        "@@DEQUE@@": (SOLO / "deque.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@DEQUE_OUT@@": outputs["DEQUE"].rstrip("\n"),
        "@@LOOKUP@@": (SOLO / "lookup.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@LOOKUP_OUT@@": outputs["LOOKUP"].rstrip("\n"),
        "@@HEAPPOP@@": (SOLO / "heappop.cpp").read_text(encoding="utf-8").rstrip("\n"),
        "@@HEAPPOP_OUT@@": outputs["HEAPPOP"].rstrip("\n"),
        "@@OPERATOR_INDEX@@": (PITFALL / "operator_index.cpp").read_text(
            encoding="utf-8").rstrip("\n"),
        "@@OPERATOR_INDEX_OUT@@": outputs["OPERATOR_INDEX"].rstrip("\n"),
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
