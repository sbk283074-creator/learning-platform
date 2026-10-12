#!/usr/bin/env python3
"""Verify every taught example in the JavaScript & TypeScript track.

    python3 tools/verify_examples.py                 # every chapter
    python3 tools/verify_examples.py 01- 02-         # chapters whose file name starts with these
    python3 tools/verify_examples.py --self-test     # prove this harness can fail
    python3 tools/verify_examples.py --census        # count fences, verify nothing

This track teaches **two languages**, so one harness drives two toolchains and the
fence's language picks which:

    js   Node alone.  A .js file has no types to check, so `run` is just node.
         `compile` is `node --check` (parses, never executes).
    ts   Node **plus** the TypeScript compiler.  `run` is `tsc` then node on the
         emitted JavaScript; `compile` is `tsc` alone.

That split is the point of the book rather than an implementation detail: a `js`
block genuinely cannot fail a type check, and pretending otherwise would hide the
one thing TypeScript adds.

Measured facts this file depends on (see STYLE.md for the full table):

  * `tsc` writes diagnostics to **stdout**, not stderr, and exits non-zero.
  * On a type error `tsc` still **emits** the .js unless --noEmitOnError is set.
  * `tsc` exits 1 for a type error under --noEmit and 2 when emitting, so the
    harness treats any non-zero exit as "rejected" rather than testing a code.
  * Node's own syntax and runtime errors go to stderr and carry an **absolute
    path**, which is stripped before quoting so a transcript stays portable.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHAPTERS = ROOT / "chapters"
FIXTURES = ROOT / "tools" / "fixtures"

FENCE_RE = re.compile(r"^\s*```(\S+)\s+(\S+)\s*$")
FENCE_OPEN_RE = re.compile(r"^\s*```(\S*)\s*(\S*)\s*$")

JS_DIRECTIVES = {"run", "compile", "bad"}
TS_DIRECTIVES = {"run", "compile", "bad"}
SH_DIRECTIVES = {"run", "run-project"}
LANGS = ("js", "ts", "sh", "text", "bash")

RUN_TIMEOUT = 20
BUILD_TIMEOUT = 300
SHELL_TIMEOUT = 120

# The strictness bar.  Every flag is here because it catches a real defect, and
# each one is documented in STYLE.md -- a flag whose purpose is not written down
# becomes a flag someone deletes.
TSC_FLAGS = [
    "--strict",                  # the headline: null safety, no implicit any
    "--noUncheckedIndexedAccess",  # arr[i] is T | undefined, not T
    "--noUnusedLocals",          # dead code in functions and modules
    "--noUnusedParameters",
    "--target", "es2022",
    "--module", "commonjs",
]

BANNER_RE = re.compile(r"^//\s*=+\s*(\S+)\s*=+\s*$")
# A diagnostic location prefix, e.g. `Main.ts(1,7): ` or `/tmp/x/Main.js:2`.
LOCATION_RE = re.compile(r"^(?:.*[/\\])?\S+\.(?:ts|js)\(\d+,\d+\):\s*|^(?:.*[/\\])?\S+\.(?:ts|js):\d+\s*$")
# An absolute path anywhere in a line.  Node's stack traces embed one, and the
# harness runs every block in a fresh temp directory, so the path in the capture
# and the path at verification time never agree.  Neutralising it on both sides
# keeps a transcript portable without weakening the comparison: the error *text*
# is still matched exactly.
ABS_PATH_RE = re.compile(r"(?:/[\w.@+-]+)+\.(?:ts|js)")


def scrub(s: str) -> str:
    return ABS_PATH_RE.sub("<file>", s)


# --------------------------------------------------------------------------
# toolchain discovery -- probe, never assume
# --------------------------------------------------------------------------
class Toolchain:
    def __init__(self, node: Path, tsc: Path | None, type_root: Path | None):
        self.node, self.tsc, self.type_root = node, tsc, type_root

    @property
    def has_ts(self) -> bool:
        return self.tsc is not None and self.type_root is not None


def _runs(argv: list[str]) -> bool:
    try:
        return subprocess.run(argv, capture_output=True, timeout=60).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def find_node() -> Path | None:
    """The managed Node first, then PATH.  A candidate must actually run."""
    home = Path.home() / ".workbuddy-ai" / "binaries" / "node"
    cands: list[Path] = []
    if os.environ.get("NODE_BIN"):
        cands.append(Path(os.environ["NODE_BIN"]))
    if (home / "versions").is_dir():
        cands += sorted((home / "versions").glob("*/bin/node"), reverse=True)
    cands.append(Path("/usr/local/bin/node"))
    cands.append(Path("/opt/homebrew/bin/node"))
    if shutil.which("node"):
        cands.append(Path(shutil.which("node")))  # type: ignore[arg-type]
    for c in cands:
        if c.is_file() and _runs([str(c), "--version"]):
            return c
    return None


def find_tsc(node: Path) -> tuple[Path | None, Path | None]:
    """tsc and the @types root.  They live in the managed node workspace, outside
    the repository, alongside Node itself -- the toolchain never becomes a tracked
    dependency."""
    home = Path.home() / ".workbuddy-ai" / "binaries" / "node"
    ws = Path(os.environ.get("NODE_WORKSPACE", home / "workspace"))
    tsc = ws / "node_modules" / ".bin" / "tsc"
    types = ws / "node_modules" / "@types"
    if tsc.is_file() and _runs([str(node), str(tsc), "--version"]):
        return tsc, (types if types.is_dir() else None)
    found = shutil.which("tsc")
    if found and _runs([str(node), found, "--version"]):
        return Path(found), (types if types.is_dir() else None)
    return None, None


# --------------------------------------------------------------------------
# parsing
# --------------------------------------------------------------------------
def parse_blocks(text: str) -> list[dict]:
    """Every fence, in order.  A `text` fence becomes the expected output of the
    directive block directly above it -- blank lines are skipped, prose is not."""
    lines = text.split("\n")
    fences: list[dict] = []
    i = 0
    while i < len(lines):
        m = FENCE_OPEN_RE.match(lines[i])
        if not m:
            i += 1
            continue
        lang = m.group(1)
        directive = m.group(2)
        start = i
        body: list[str] = []
        i += 1
        while i < len(lines) and not lines[i].strip().startswith("```"):
            body.append(lines[i])
            i += 1
        i += 1  # consume the closing fence
        fences.append({"lang": lang, "directive": directive, "body": "\n".join(body),
                       "line": start + 1, "expected": None})
    for n, f in enumerate(fences):
        if not f["directive"]:
            continue
        nxt = fences[n + 1] if n + 1 < len(fences) else None
        if nxt and nxt["lang"] == "text":
            f["expected"] = nxt["body"]
    return fences


def split_listing(body: str) -> dict[str, str]:
    """A `-files` listing, split on `// ===== Name.ext =====` banners."""
    files: dict[str, str] = {}
    current: str | None = None
    buf: list[str] = []
    for line in body.split("\n"):
        m = BANNER_RE.match(line)
        if m:
            if current is not None:
                files[current] = "\n".join(buf).strip("\n") + "\n"
            current, buf = m.group(1), []
            continue
        if current is not None:
            buf.append(line)
    if current is not None:
        files[current] = "\n".join(buf).strip("\n") + "\n"
    return files


def norm(s: str) -> str:
    return s.replace("\r\n", "\n").rstrip("\n")


def quote_lines(blob: str) -> list[str]:
    """The lines a transcript claims, with the unstable location prefix removed.

    A diagnostic carries an absolute path and a line number; both change the
    moment the harness uses a different temp directory or the block gains a line.
    The author quotes the message, so the harness strips the prefix before
    matching and the transcript stays portable."""
    out = []
    for line in blob.split("\n"):
        line = line.rstrip()
        if not line:
            continue
        out.append(LOCATION_RE.sub("", line).strip())
    return out


# --------------------------------------------------------------------------
# runner
# --------------------------------------------------------------------------
class Runner:
    def __init__(self, tc: Toolchain, verbose: bool = False):
        self.tc = tc
        self.verbose = verbose
        self.passed = self.failed = self.skipped = 0
        self.fragments = 0
        self.js_blocks = self.ts_blocks = 0
        self.detail: list[str] = []

    # -- helpers ---------------------------------------------------------
    def _ok(self, name: str) -> None:
        self.passed += 1
        if self.verbose:
            print(f"  ok    {name}")

    def _fail(self, name: str, why: str) -> None:
        self.failed += 1
        msg = f"  FAIL  {name}\n        {why}"
        print(msg)
        self.detail.append(name)

    def _env(self) -> dict:
        env = dict(os.environ)
        parts = [str(self.tc.node.parent)]
        if self.tc.tsc:
            parts.append(str(self.tc.tsc.parent))
        env["PATH"] = os.pathsep.join(parts + [env.get("PATH", "")])
        return env

    def _tsc(self, work: Path, sources: list[str], emit: bool) -> subprocess.CompletedProcess:
        argv = [str(self.tc.node), str(self.tc.tsc), *TSC_FLAGS,
                "--typeRoots", str(self.tc.type_root), "--types", "node"]
        argv += ["--outDir", "out"] if emit else ["--noEmit"]
        argv += sources
        return subprocess.run(argv, cwd=work, capture_output=True, text=True,
                              timeout=BUILD_TIMEOUT, env=self._env())

    def _node(self, work: Path, entry: Path, args: list[str] | None = None) -> subprocess.CompletedProcess:
        return subprocess.run([str(self.tc.node), str(entry), *(args or [])],
                              cwd=work, capture_output=True, text=True,
                              timeout=RUN_TIMEOUT, env=self._env())

    # -- the directives --------------------------------------------------
    def run_block(self, name: str, lang: str, directive: str, body: str,
                  expected: str | None, work: Path, listing: dict | None) -> dict | None:
        """Returns the files dict for a `-files` block (so a later
        `sh run-project` can be seeded from it), else None."""
        files_in = split_listing(body) if directive.endswith("-files") else None

        if lang == "sh":
            return self._shell(name, directive, body, expected, work, listing)

        if lang == "js":
            self.js_blocks += 1
            ext = "js"
        elif lang == "ts":
            self.ts_blocks += 1
            ext = "ts"
        else:
            raise AssertionError(lang)

        if files_in is not None:
            if not files_in:
                self._fail(name, f"a `{directive}` listing has no `// ===== Name.{ext} =====` banner")
                return None
            for fname, src in files_in.items():
                (work / fname).write_text(src, encoding="utf-8")
            sources = sorted(files_in)
            entry_name = "Main." + ext
            if entry_name not in files_in:
                self._fail(name, f"a `{directive}` listing must name its entry file Main.{ext} "
                                 f"(found: {', '.join(sources)})")
                return None
        else:
            entry_name = "Main." + ext
            (work / entry_name).write_text(body.rstrip("\n") + "\n", encoding="utf-8")
            sources = [entry_name]

        base = directive.replace("-files", "")

        if base == "compile":
            if lang == "js":
                r = subprocess.run([str(self.tc.node), "--check", entry_name],
                                   cwd=work, capture_output=True, text=True,
                                   timeout=BUILD_TIMEOUT, env=self._env())
            else:
                if not self.tc.has_ts:
                    self.skipped += 1
                    return files_in
                r = self._tsc(work, sources, emit=False)
            if r.returncode != 0:
                self._fail(name, "must compile, but did not:\n        "
                                 + norm(r.stdout + r.stderr).replace("\n", "\n        ")[:400])
            else:
                self._ok(name)
            return files_in

        if base == "bad":
            if lang == "js":
                r = self._node(work, work / entry_name)
                blob = r.stdout + r.stderr
            else:
                if not self.tc.has_ts:
                    self.skipped += 1
                    return files_in
                r = self._tsc(work, sources, emit=False)
                blob = r.stdout + r.stderr
            if r.returncode == 0:
                self._fail(name, "declared `bad` but it was accepted -- the example is not wrong")
                return files_in
            if expected is not None:
                got = scrub(blob)
                missing = [q for q in quote_lines(expected) if scrub(q) not in got]
                if missing:
                    self._fail(name, "the transcript quotes a diagnostic that was not produced.\n"
                                     f"        missing: {missing[0][:90]!r}\n"
                                     "        actual : " + norm(blob).replace("\n", " | ")[:200])
                    return files_in
            self._ok(name)
            return files_in

        # base == "run"
        if lang == "ts":
            if not self.tc.has_ts:
                self.skipped += 1
                return files_in
            r = self._tsc(work, sources, emit=True)
            if r.returncode != 0:
                self._fail(name, "must type-check, but tsc rejected it:\n        "
                                 + norm(r.stdout + r.stderr).replace("\n", "\n        ")[:400])
                return files_in
            entry = work / "out" / entry_name.replace(".ts", ".js")
        else:
            entry = work / entry_name

        r = self._node(work, entry)
        if r.returncode != 0:
            self._fail(name, f"exited {r.returncode}:\n        "
                             + norm(r.stderr or r.stdout).replace("\n", "\n        ")[:400])
            return files_in
        if r.stderr.strip():
            self._fail(name, "wrote to stderr, which a `run` block must not:\n        "
                             + norm(r.stderr).replace("\n", "\n        ")[:300])
            return files_in
        if expected is None:
            if norm(r.stdout):
                self._fail(name, "produced output but has no `text` fence to compare it with")
            else:
                self._ok(name)
            return files_in
        if norm(r.stdout) != norm(expected):
            self._fail(name, "OUTPUT DOES NOT MATCH the text fence\n"
                             "        expected: " + norm(expected).replace("\n", " | ")[:200] + "\n"
                             "        actual  : " + norm(r.stdout).replace("\n", " | ")[:200])
            return files_in
        self._ok(name)
        return files_in

    def _shell(self, name: str, directive: str, body: str, expected: str | None,
               work: Path, listing: dict | None) -> dict | None:
        if directive == "run-project":
            if not listing:
                self._fail(name, "`sh run-project` needs a `run-files` listing earlier in the chapter")
                return None
            for fname, src in listing.items():
                (work / fname).write_text(src, encoding="utf-8")
            if self.tc.has_ts and any(f.endswith(".ts") for f in listing):
                r = self._tsc(work, sorted(listing), emit=True)
                if r.returncode != 0:
                    self._fail(name, "the chapter's listing must compile before the script runs:\n        "
                                     + norm(r.stdout + r.stderr).replace("\n", "\n        ")[:300])
                    return None
        (work / "block.sh").write_text(body.rstrip("\n") + "\n", encoding="utf-8")
        try:
            r = subprocess.run(["sh", "block.sh"], cwd=work, capture_output=True,
                               text=True, timeout=SHELL_TIMEOUT, env=self._env())
        except subprocess.TimeoutExpired:
            self._fail(name, f"the script did not finish within {SHELL_TIMEOUT}s")
            return None
        if r.returncode != 0:
            self._fail(name, f"the script exited {r.returncode}:\n        "
                             + norm(r.stderr or r.stdout).replace("\n", "\n        ")[:400])
            return None
        if expected is None:
            self._ok(name)
            return None
        if norm(r.stdout) != norm(expected):
            self._fail(name, "OUTPUT DOES NOT MATCH the text fence\n"
                             "        expected: " + norm(expected).replace("\n", " | ")[:200] + "\n"
                             "        actual  : " + norm(r.stdout).replace("\n", " | ")[:200])
            return None
        self._ok(name)
        return None


# --------------------------------------------------------------------------
# driving a file
# --------------------------------------------------------------------------
def verify_file(path: Path, tc: Toolchain, runner: Runner, verbose: bool) -> None:
    text = path.read_text(encoding="utf-8")
    blocks = parse_blocks(text)
    project: dict | None = None
    for n, b in enumerate(blocks):
        lang, directive = b["lang"], b["directive"]
        label = f"{path.name}:{b['line']}  [{lang} {directive}]"
        if not directive:
            if lang in ("js", "ts"):
                runner.fragments += 1
            continue
        if lang not in ("js", "ts", "sh"):
            continue
        if lang == "sh" and directive not in SH_DIRECTIVES:
            continue
        if lang in ("js", "ts") and directive.replace("-files", "") not in (
                JS_DIRECTIVES if lang == "js" else TS_DIRECTIVES):
            runner._fail(label, f"unknown directive `{directive}` for `{lang}`")
            continue
        work = Path(tempfile.mkdtemp(prefix="tsverify-"))
        try:
            kept = runner.run_block(label, lang, directive, b["body"], b["expected"], work, project)
            if directive.endswith("-files") and directive.replace("-files", "") == "run":
                project = kept
        except subprocess.TimeoutExpired:
            runner._fail(label, "timed out")
        except Exception as exc:  # a harness crash must not read as a pass
            runner._fail(label, f"harness error: {type(exc).__name__}: {exc}")
        finally:
            shutil.rmtree(work, ignore_errors=True)


def target_files(args: list[str]) -> list[Path]:
    """Chapters only.  The fixtures are deliberately half-broken and are read by
    --self-test alone; folding them into the default run would make a green
    harness report red for a reason that is not a defect."""
    if not args:
        return sorted(CHAPTERS.glob("*.md"))
    files: list[Path] = []
    for pat in args:
        files += sorted(CHAPTERS.glob(f"{pat}*.md"))
    return files


def census() -> int:
    js = ts = fragments = 0
    for f in sorted(CHAPTERS.glob("*.md")):
        for b in parse_blocks(f.read_text(encoding="utf-8")):
            if b["lang"] == "js" and b["directive"]:
                js += 1
            elif b["lang"] == "ts" and b["directive"]:
                ts += 1
            elif b["lang"] in ("js", "ts") and not b["directive"]:
                fragments += 1
    print(f"chapters            : {len(list(CHAPTERS.glob('*.md')))}")
    print(f"js blocks w/directive: {js}")
    print(f"ts blocks w/directive: {ts}")
    print(f"uncompiled fragments : {fragments}")
    return 0


# --------------------------------------------------------------------------
# self-test -- a criterion this harness cannot fail is not a criterion
# --------------------------------------------------------------------------
EXPECTED_BAD_FAILURES = 5


def self_test(tc: Toolchain) -> int:
    print("verify_examples self-test")
    ok = True
    for name, want_failures in (("good.md", 0), ("bad.md", EXPECTED_BAD_FAILURES)):
        path = FIXTURES / name
        if not path.exists():
            print(f"  FAIL: missing fixture {path}")
            return 1
        runner = Runner(tc, verbose=False)
        verify_file(path, tc, runner, verbose=False)
        got = runner.failed
        status = "ok" if got == want_failures else "FAIL"
        print(f"  {status}: {name} -> {runner.passed} passed, {got} failed "
              f"(want {want_failures} failures)")
        if got != want_failures:
            ok = False
    if not tc.has_ts:
        print("  note: tsc not found, so the TypeScript half of the fixtures was skipped")
    print("\nself-test " + ("PASSED -- the harness catches what it claims" if ok else "FAILED"))
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("filters", nargs="*", help="chapter file-name prefixes, e.g. 01-")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--census", action="store_true")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args()

    if args.census:
        return census()

    node = find_node()
    if node is None:
        print("no node found -- probed NODE_BIN, the managed versions dir, and PATH")
        return 2
    tsc, type_root = find_tsc(node)
    tc = Toolchain(node, tsc, type_root)

    if args.self_test:
        return self_test(tc)

    if not tc.has_ts:
        print("note: tsc not found; every `ts` block will be reported SKIPPED, never passed")

    files = target_files(args.filters)
    if not files:
        print("no chapter files matched")
        return 0

    print(f"driver: node {node}")
    if tc.has_ts:
        print(f"        tsc  {tc.tsc}")
    runner = Runner(tc, verbose=args.verbose)
    for f in files:
        verify_file(f, tc, runner, args.verbose)

    print(f"\n{runner.passed} passed, {runner.failed} failed, {runner.skipped} skipped")
    print(f"blocks: {runner.js_blocks} js, {runner.ts_blocks} ts; "
          f"{runner.fragments} uncompiled fragment(s) in the files checked")
    return 1 if runner.failed else 0


if __name__ == "__main__":
    sys.exit(main())
