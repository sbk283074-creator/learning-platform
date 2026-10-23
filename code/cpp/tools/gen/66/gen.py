#!/usr/bin/env python3
"""Build Chapter 66 once, run everything it claims, and write the chapter.

Nothing in `66-measuring-and-scaling-a-real-service.md` is transcribed by hand.
Every `text` fence is the output a run actually produced, and every listing is
spliced from the real file beside this script.

    python3 tools/gen/66/gen.py

Re-run it after touching anything under `queue/`, `load/`, `threads/`, `net/`,
`profile/`, `pitfall/`, `solo/` or `sh/`.

Every number this chapter prints is a count: requests, ticks waited, queue
depths, connections per listener, threads created, calls made. The durations a
service really has -- latency, throughput per second, the frame budget -- are not
printed at all, because a duration in a fence makes the fence wrong on the next
machine. What the chapter prints instead is the model that produces a latency,
and a model's ticks are a unit the program chose.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
QUEUE = HERE / "queue"
LOAD = HERE / "load"
THREADS = HERE / "threads"
NET = HERE / "net"
PROFILE = HERE / "profile"
PITFALL = HERE / "pitfall"
SOLO = HERE / "solo"
SH = HERE / "sh"
BOOK = HERE.parents[2]
CHAPTER = BOOK / "chapters" / "66-measuring-and-scaling-a-real-service.md"
TEMPLATE = HERE / "chapter.md"
DUMP = HERE / "out"

CXX = "clang++"
STD = "-std=c++17"
WARN = ["-Wall", "-Wextra", "-Werror"]

BUILD_TIMEOUT = 600
RUN_TIMEOUT = 300
SHELL_TIMEOUT = 600


def _run(cmd, cwd, timeout):
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True,
                          timeout=timeout)


def build_run(work: Path, source: Path) -> str:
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


def source(path: Path) -> str:
    return path.read_text(encoding="utf-8").rstrip("\n")


def main() -> int:
    jobs = [
        ("BOUNDED", QUEUE / "bounded.cpp"),
        ("LITTLE", LOAD / "little.cpp"),
        ("CLOSED", LOAD / "closed.cpp"),
        ("THREADS", SOLO / "threads.cpp"),
        ("MAKESPAN", THREADS / "makespan.cpp"),
        ("POOL", THREADS / "pool.cpp"),
        ("REUSEPORT", NET / "reuseport.cpp"),
        ("BACKLOG", NET / "backlog.cpp"),
        ("MIX", PROFILE / "mix.cpp"),
        ("GENERATOR", PITFALL / "generator.cpp"),
        ("RATELIMIT", SOLO / "ratelimit.cpp"),
        ("KNEE", SOLO / "knee.cpp"),
        ("KEEPALIVE", SOLO / "keepalive.cpp"),
    ]
    outputs: dict[str, str] = {}
    with tempfile.TemporaryDirectory(prefix="ch66-", ignore_cleanup_errors=True) as td:
        root = Path(td)
        for name, path in jobs:
            outputs[name] = build_run(root / name.lower(), path)

        # The queue listing is a single-file `run-files` listing, which registers
        # it as the seed for the shell companion later in the chapter.
        outputs["QUEUE"] = build_run(root / "queue", QUEUE / "queue.cpp")
        outputs["REPEAT"] = run_shell_project(
            root / "repeat", QUEUE, ["queue.cpp"], SH / "repeat.sh")

        if not DUMP.exists():
            DUMP.mkdir(parents=True)
        for name, value in outputs.items():
            (DUMP / f"{name.lower()}.txt").write_text(value, encoding="utf-8")

    text = TEMPLATE.read_text(encoding="utf-8")
    replacements: dict[str, str] = {}
    for name, path in jobs:
        replacements[f"@@{name}@@"] = source(path)
        replacements[f"@@{name}_OUT@@"] = outputs[name].rstrip("\n")
    replacements["@@QUEUE@@"] = source(QUEUE / "queue.cpp")
    replacements["@@QUEUE_OUT@@"] = outputs["QUEUE"].rstrip("\n")
    replacements["@@SH_REPEAT@@"] = source(SH / "repeat.sh")
    replacements["@@REPEAT_OUT@@"] = outputs["REPEAT"].rstrip("\n")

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
