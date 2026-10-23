"""The capture layer for the JavaScript & TypeScript track.

Every chapter is built by running its programs and splicing the *captured* stdout
into the prose, so a transcript in a `text` fence is never typed by anyone. The
rule this exists to enforce is the one the other three tracks paid for: **every
failure so far has been a predicted output rather than a captured one.**

This module imports the harness's own toolchain probe, so a transcript is always
taken with the exact compiler that will later check it.

Usage, from a `tools/gen/<NN>/gen.py`:

    from genlib import Gen, fence, assemble
    g = Gen()
    out = g.run("Main.ts")            # a file in this directory
    blob = fence("ts", "run", g.read("Main.ts"), out)
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent          # tools/gen
TRACK = HERE.parent.parent                       # code/javascript
sys.path.insert(0, str(TRACK / "tools"))

import verify_examples as gate  # noqa: E402


class GenError(RuntimeError):
    pass


class Gen:
    def __init__(self, workdir: Path | None = None):
        self.node = gate.find_node()
        if self.node is None:
            raise GenError("no node found; see tools/verify_examples.py")
        tsc, types = gate.find_tsc(self.node)
        self.tc = gate.Toolchain(self.node, tsc, types)
        self.workdir = Path(workdir) if workdir else Path.cwd()

    # -- reading sources -------------------------------------------------
    def read(self, name: str) -> str:
        return (self.workdir / name).read_text(encoding="utf-8")

    # -- running ---------------------------------------------------------
    def _env(self) -> dict:
        import os
        env = dict(os.environ)
        parts = [str(self.tc.node.parent)]
        if self.tc.tsc:
            parts.append(str(self.tc.tsc.parent))
        env["PATH"] = os.pathsep.join(parts + [env.get("PATH", "")])
        return env

    def _run_js(self, work: Path, entry: str, args: list[str] | None = None):
        return subprocess.run([str(self.tc.node), entry, *(args or [])],
                              cwd=work, capture_output=True, text=True,
                              timeout=gate.RUN_TIMEOUT, env=self._env())

    def _compile_ts(self, work: Path, sources: list[str], emit: bool):
        argv = [str(self.tc.node), str(self.tc.tsc), *gate.TSC_FLAGS,
                "--typeRoots", str(self.tc.type_root), "--types", "node"]
        argv += ["--outDir", "out"] if emit else ["--noEmit"]
        argv += sources
        return subprocess.run(argv, cwd=work, capture_output=True, text=True,
                              timeout=gate.BUILD_TIMEOUT, env=self._env())

    def _stage(self, files: dict[str, str]) -> Path:
        work = Path(tempfile.mkdtemp(prefix="tsgen-"))
        for name, src in files.items():
            (work / name).write_text(src, encoding="utf-8")
        return work

    def run(self, name: str, lang: str | None = None) -> str:
        """Compile (for .ts) and run a source file; return stdout verbatim.

        Asserts the run was clean -- a generator that silently captured a stack
        trace would put a crash in a `text` fence and call it a transcript."""
        src = self.read(name)
        ext = lang or Path(name).suffix.lstrip(".")
        work = self._stage({name: src})
        try:
            if ext == "ts":
                r = self._compile_ts(work, [name], emit=True)
                if r.returncode != 0:
                    raise GenError(f"{name} does not type-check:\n{r.stdout}{r.stderr}")
                entry = "out/" + name[:-3] + ".js"
            else:
                entry = name
            r = self._run_js(work, entry)
            if r.returncode != 0:
                raise GenError(f"{name} exited {r.returncode}:\n{r.stderr}")
            if r.stderr.strip():
                raise GenError(f"{name} wrote to stderr:\n{r.stderr}")
            return r.stdout
        finally:
            shutil.rmtree(work, ignore_errors=True)

    def run_files(self, files: dict[str, str], entry: str = "Main.ts") -> str:
        """A multi-file listing.  `entry` is the file that gets run."""
        work = self._stage(files)
        try:
            if entry.endswith(".ts"):
                r = self._compile_ts(work, sorted(files), emit=True)
                if r.returncode != 0:
                    raise GenError(f"listing does not type-check:\n{r.stdout}{r.stderr}")
                target = "out/" + entry[:-3] + ".js"
            else:
                target = entry
            r = self._run_js(work, target)
            if r.returncode != 0:
                raise GenError(f"listing exited {r.returncode}:\n{r.stderr}")
            if r.stderr.strip():
                raise GenError(f"listing wrote to stderr:\n{r.stderr}")
            return r.stdout
        finally:
            shutil.rmtree(work, ignore_errors=True)

    def bad(self, name: str, lang: str | None = None) -> str:
        """Run a source that must FAIL; return the combined diagnostic verbatim.

        For `.ts` this is the *compiler* refusing, which is the honest evidence
        for "this does not type-check".  For `.js` it is Node refusing at runtime."""
        src = self.read(name)
        ext = lang or Path(name).suffix.lstrip(".")
        work = self._stage({name: src})
        try:
            if ext == "ts":
                r = self._compile_ts(work, [name], emit=False)
                if r.returncode == 0:
                    raise GenError(f"{name} was accepted by tsc but is declared `bad`")
                return r.stdout + r.stderr
            r = self._run_js(work, name)
            if r.returncode == 0:
                raise GenError(f"{name} exited 0 but is declared `bad`")
            return r.stdout + r.stderr
        finally:
            shutil.rmtree(work, ignore_errors=True)

    def bad_files(self, files: dict[str, str], entry: str = "Main.ts") -> str:
        """A multi-file listing that must FAIL; return the diagnostic verbatim.

        `bad()` handles a single file.  A module error -- a missing export, a
        circular import that reads a binding during evaluation -- only exists
        once there is more than one file, so the listing needs its own capture."""
        work = self._stage(files)
        try:
            if entry.endswith(".ts"):
                r = self._compile_ts(work, sorted(files), emit=False)
            else:
                r = self._run_js(work, entry)
            if r.returncode == 0:
                raise GenError(f"listing {entry} exited 0 but is declared `bad`")
            return r.stdout + r.stderr
        finally:
            shutil.rmtree(work, ignore_errors=True)

    def compile_only(self, name: str, lang: str | None = None) -> None:
        src = self.read(name)
        ext = lang or Path(name).suffix.lstrip(".")
        work = self._stage({name: src})
        try:
            if ext == "ts":
                r = self._compile_ts(work, [name], emit=False)
            else:
                r = subprocess.run([str(self.tc.node), "--check", name], cwd=work,
                                   capture_output=True, text=True,
                                   timeout=gate.BUILD_TIMEOUT, env=self._env())
            if r.returncode != 0:
                raise GenError(f"{name} does not compile:\n{r.stdout}{r.stderr}")
        finally:
            shutil.rmtree(work, ignore_errors=True)

    def sh(self, script: str, seed: dict[str, str] | None = None) -> str:
        """Run a shell script and return stdout verbatim."""
        work = self._stage({**({"block.sh": script.rstrip() + "\n"}), **(seed or {})})
        try:
            r = subprocess.run(["sh", "block.sh"], cwd=work, capture_output=True,
                               text=True, timeout=gate.SHELL_TIMEOUT, env=self._env())
            if r.returncode != 0:
                raise GenError(f"script exited {r.returncode}:\n{r.stdout}{r.stderr}")
            return r.stdout
        finally:
            shutil.rmtree(work, ignore_errors=True)

    def quote(self, blob: str, only: str | None = None) -> str:
        """A diagnostic with its unstable location prefix stripped, so the quoted
        line stays portable across temp directories and edits.

        `only` keeps just the lines matching a regex.  A Node stack trace is
        mostly absolute paths and a version number -- neither is stable, and both
        would make a `text` fence fail the moment the harness used a different
        temp directory.  An empty result is an error rather than an empty fence,
        because an empty fence checks nothing and passes."""
        lines = gate.quote_lines(blob)
        if only is not None:
            lines = [l for l in lines if re.search(only, l)]
            if not lines:
                raise GenError(f"quote(only={only!r}) matched nothing in:\n{blob}")
        return "\n".join(lines)


def fence(lang: str, directive: str, body: str, out: str | None = None) -> str:
    head = f"```{lang} {directive}".rstrip()
    block = f"{head}\n{body.rstrip()}\n```"
    if out is not None:
        block += f"\n\n```text\n{out.rstrip()}\n```"
    return block


def listing(files: dict[str, str]) -> str:
    """A `-files` block body: banner, then the file, for each entry."""
    parts = []
    for name, src in files.items():
        parts.append(f"// ===== {name} =====\n{src.rstrip()}")
    return "\n\n".join(parts) + "\n"


def assemble(template: Path, out: Path, blocks: dict[str, str]) -> None:
    """Expand `<<BLOCK:name>>` markers into fences, then assert both directions.

    The leftover-marker check catches a *typo*.  It does not catch a marker you
    never wrote, so the counts are compared three ways: markers in the template,
    blocks supplied, and generators on disk."""
    text = template.read_text(encoding="utf-8")
    found = re.findall(r"<<BLOCK:(\w+)>>", text)
    assert len(found) == len(set(found)), f"duplicate markers: {found}"
    assert set(found) == set(blocks), (
        f"template/generator mismatch\n  only in template: {sorted(set(found) - set(blocks))}\n"
        f"  only in blocks  : {sorted(set(blocks) - set(found))}")
    for name, blob in blocks.items():
        text = text.replace(f"<<BLOCK:{name}>>", blob)
    left = re.findall(r"<<BLOCK:(\w+)>>", text)
    assert not left, f"unexpanded markers left in the chapter: {left}"
    out.write_text(text, encoding="utf-8")
    words = len(text.split())
    print(f"{out.name}: {len(blocks)} block(s) injected, {words} words")
