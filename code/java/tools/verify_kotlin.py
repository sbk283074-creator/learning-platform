#!/usr/bin/env python3
"""Compile and run every Kotlin example in the book's Kotlin module.

This is the second half of the Java track's gate. The track's promise -- *no
example is taught that has not been built and run* -- was, until this file
existed, kept only for the Java half. Chapter 60 said so out loud: `kotlinc` was
not installed, so every Kotlin fragment in the book was a shape to recognise
rather than code that ran. That disclosure was honest and it was still a hole:
a shape can be wrong, and a wrong shape teaches a syntax that does not exist.

The fix is not to soften the promise. It is to hold the Kotlin half to it too.

Two harnesses, one chapter
--------------------------
The Kotlin module lives in the Java track, so its chapters carry both languages.
The division of labour is exact:

    ```java run     read by tools/verify_examples.py   (never by this file)
    ```kotlin run   read by this file                  (never by that one)

Neither harness looks at the other's fences, and each one *refuses* a directive
in a language it does not own, so a `kotlin` fence that accidentally acquires a
Java directive is a failure in both -- which is the loud outcome we want. The
practical consequence for an author: a bare ```` ```kotlin ```` fence is invisible
to the Java harness, and a bare ```` ```java ```` fence is invisible to this one.

Directives
----------
    ```kotlin run           compile with -Werror, run it, and stdout must equal
                            the `text` fence that follows
    ```kotlin compile       must build; is never run
    ```kotlin bad           kotlinc MUST reject it, with a real `error:` line; a
                            following `text` fence is verified against the real
                            diagnostic, so a quoted error cannot be paraphrased
    ```kotlin warn          compiles WITHOUT -Werror and the `text` fence must
                            appear in the diagnostic
    ```kotlin               a fragment; deliberately not compiled

A directive may carry either of two suffixes, in any order:

    -files      the block is a multi-file listing, each file introduced by a
                `// ===== Foo.kt =====` banner (a valid Kotlin comment)
    -java       the block is compiled against the most recent `java ...-files`
                listing in the same chapter. That listing is compiled by `javac`
                into `jout/`, and `jout/` plus the Kotlin stdlib go on the
                Kotlin classpath. This is the *interop* directive: it is how a
                chapter proves that Kotlin can read the Java this book teaches.

Why `-java` needs the stdlib on the javac side too
--------------------------------------------------
Kotlin stamps every class it emits with a `@kotlin.Metadata` annotation. Compile
Java against those classes and `javac` cannot resolve the annotation, so it
warns (`Cannot find annotation method 'mv()' in type 'Metadata'`), and under
`-Werror` that warning is fatal. The fix is one classpath entry, and it is a real
fact about the boundary rather than a quirk of this harness -- so the harness
does it and STYLE.md says why.

What is measured, not assumed
-----------------------------
Everything in this docstring was observed on the machine this book is built on,
with kotlinc 2.4.21 and Temurin JDK 21.0.12.1. Two of those observations changed
the design:

  * `kotlinc` is a JVM program and will **not start** without `JAVA_HOME`. It
    prints "Unable to locate a Java Runtime" and exits. A toolchain that exists
    but cannot compile is worse than none, so `find_kotlinc` accepts a candidate
    only after running `kotlinc -version` for real -- the same rule the Java
    harness applies to `javac`.
  * `kotlinc`'s default `-jvm-target` is **1.8** (class-file major 52), not 21.
    The harness passes `-jvm-target 21` so that Kotlin output is major 65,
    byte-identical in version to `javac --release 21`. That is what makes
    "Kotlin compiles to the same class files" a measurement instead of a claim.

Usage:
    python3 tools/verify_kotlin.py                  # every chapter
    python3 tools/verify_kotlin.py 61-null-safety   # one chapter (slug or NN-slug)
    python3 tools/verify_kotlin.py --self-test      # prove the gate still works
    python3 tools/verify_kotlin.py --census         # count fences, compile nothing

Exit code is non-zero if anything failed.
"""

from __future__ import annotations

import argparse
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CHAPTERS_DIR = ROOT / "chapters"

# Import the Java gate rather than re-implementing any of it. Its JDK probe runs
# at import time, and the Kotlin compiler needs exactly the JDK it finds: a
# Kotlin module checked under one JDK and captured under another is a chapter
# that can pass here and fail on the reader's machine. `parse_blocks`, `norm`
# and `diff_report` are the same functions the Java harness uses, so a `text`
# fence means the same thing on both sides of the boundary.
sys.path.insert(0, str(HERE))
import verify_examples as jgate  # noqa: E402

JDK_HOME = jgate.JDK_HOME
JAVA = jgate.JAVA
JAVAC = jgate.JAVAC

RUN_TIMEOUT = 20          # seconds; a block that hangs is a failure
COMPILE_TIMEOUT = 300     # kotlinc starts a JVM; ~2s for a small file, but be kind

JVM_TARGET = "21"         # see the docstring: the default is 1.8

# --------------------------------------------------------------------------
# finding the Kotlin compiler
# --------------------------------------------------------------------------


def _env() -> dict[str, str]:
    """The environment every kotlinc invocation needs.

    `JAVA_HOME` is not optional. Without it the launcher prints
    "The operation couldn't be completed. Unable to locate a Java Runtime." and
    exits non-zero -- which, if this were not set, would look like every Kotlin
    block in the book failing for a reason that has nothing to do with Kotlin.
    """
    env = dict(os.environ)
    if JDK_HOME:
        env["JAVA_HOME"] = str(JDK_HOME)
        env["PATH"] = f"{JDK_HOME}/bin:{env.get('PATH', '')}"
    return env


def find_kotlinc() -> Path | None:
    """Return a path to a `kotlinc` that actually compiles, or None.

    A candidate is accepted only if `kotlinc -version` runs and names itself.
    An executable that is present but cannot start is worse than no executable:
    every block would fail for a reason unrelated to the chapter, and the gate
    would look strict while proving nothing. That is the same argument the Java
    harness makes about `/usr/bin/javac`, and it is why the toolchain lives in
    `~/.workbuddy/binaries/` rather than being assumed to be on `PATH`.
    """
    home = Path.home()
    candidates: list[Path] = []
    env_home = os.environ.get("KOTLINC_HOME")
    if env_home:
        candidates.append(Path(env_home) / "bin" / "kotlinc")
    candidates += [Path(p) for p in sorted(glob.glob(str(
        home / ".workbuddy/binaries/kotlin/kotlinc*/bin/kotlinc")))]
    candidates += [Path("/opt/homebrew/opt/kotlin/bin/kotlinc"),
                   Path("/usr/local/bin/kotlinc"),
                   Path("/opt/kotlin/bin/kotlinc")]
    which = shutil.which("kotlinc")
    if which:
        candidates.append(Path(which))
    for c in candidates:
        if not c.exists():
            continue
        try:
            r = subprocess.run([str(c), "-version"], capture_output=True,
                               text=True, timeout=180, env=_env())
        except (OSError, subprocess.TimeoutExpired):
            continue
        if "kotlinc" in (r.stdout + r.stderr):
            return c
    return None


KOTLINC = find_kotlinc()
KOTLIN_HOME = KOTLINC.parent.parent if KOTLINC else None
KOTLIN_LIB = KOTLIN_HOME / "lib" if KOTLIN_HOME else None


def _lib(name: str) -> Path | None:
    """A jar from the compiler's own `lib/`, or None if this distribution lacks it."""
    if KOTLIN_LIB is None:
        return None
    p = KOTLIN_LIB / name
    return p if p.exists() else None


STDLIB = _lib("kotlin-stdlib.jar")
# Coroutines are NOT part of the Kotlin language, but they *are* shipped inside
# the compiler distribution -- so the module can teach them with no third-party
# download, which is the same position the Java track takes on its own JDK-only
# rule. Verified present in kotlin-compiler-2.4.21.
COROUTINES = _lib("kotlinx-coroutines-core-jvm.jar")

KOTLIN_DIRECTIVES = {"run", "compile", "bad", "warn"}
KOTLIN_SUFFIXES = {"files", "java"}

# --------------------------------------------------------------------------
# parsing Kotlin entry points
# --------------------------------------------------------------------------

FILE_JVMNAME_RE = re.compile(r'^\s*@file:\s*JvmName\s*\(\s*"([\w.$]+)"\s*\)', re.M)
TOP_MAIN_RE = re.compile(r"^fun\s+main\s*\(", re.M)
ANY_MAIN_RE = re.compile(r"\bfun\s+main\s*\(")
KT_TYPE_RE = re.compile(
    r"^(?P<indent>[ \t]*)"
    r"(?:public\s+|private\s+|internal\s+|open\s+|abstract\s+|sealed\s+|"
    r"data\s+|enum\s+|annotation\s+|value\s+)*"
    r"(?:class|object|interface)\s+(?P<name>\w+)", re.M)


def entry_class(source: str, filename: str) -> str | None:
    """The class the JVM must launch for a Kotlin file.

    Kotlin has no `public static void main`; it has a top-level `fun main`, which
    the compiler parks in a synthetic class named after the *file* (`Vault.kt` ->
    `VaultKt`). So the entry point depends on where `main` sits, and the three
    cases are all real:

      * a top-level `fun main` -> `<FileName>Kt`, unless `@file:JvmName` renames it
      * a `fun main` inside an `object`/`class` -> that type's name
      * no `main` at all -> still return the first type, so a program with a
        deliberately wrong entry point fails at *launch*, which is the lesson,
        rather than being reported as "no main found" before it ever ran
    """
    renamed = FILE_JVMNAME_RE.search(source)
    if TOP_MAIN_RE.search(source):
        if renamed:
            return renamed.group(1)
        return filename.rsplit(".", 1)[0] + "Kt"

    names = [(m.start(), m.group("name"), len(m.group("indent")))
             for m in KT_TYPE_RE.finditer(source)]
    main_at = None
    m = ANY_MAIN_RE.search(source)
    if m:
        main_at = m.start()
    if main_at is not None:
        line_start = source.rfind("\n", 0, main_at) + 1
        prefix = source[line_start:main_at]
        main_indent = len(prefix) - len(prefix.lstrip(" \t"))
        before = [n for n in names if n[0] < main_at]
        if before:
            # The last type less indented than `main` is the one `main` is inside.
            enclosing = [n for n in before if n[2] < main_indent]
            return (enclosing or before)[-1][1]
    if names:
        return names[0][1]
    return None


def parse_directive(directive: str) -> tuple[str, set[str]] | None:
    """Split `run-java` / `run-files-java` into (base, {flags}).

    The base is always the first token; everything after it is a flag. Kotlin
    bases are single words, so this is unambiguous, and it lets the two suffixes
    be written in whichever order reads better.
    """
    tokens = directive.split("-")
    base, flags = tokens[0], set(tokens[1:])
    if base not in KOTLIN_DIRECTIVES:
        return None
    if flags - KOTLIN_SUFFIXES:
        return None
    return base, flags


# --------------------------------------------------------------------------
# running
# --------------------------------------------------------------------------


class KotlinRunner:
    def __init__(self) -> None:
        self.passed = 0
        self.failed = 0
        self.skipped = 0
        # The Java harness prints no fragment count anywhere, so a chapter can
        # report every block green while a `java` fence three paragraphs up
        # teaches code that was never compiled. This harness reads the same
        # chapters, so it is the one place that can say the number out loud.
        self.kt_verified = 0
        self.kt_fragments = 0
        self.java_fragments = 0

    def ok(self, msg: str = "") -> None:
        self.passed += 1
        print(f"  PASS  {msg}".rstrip())

    def fail(self, msg: str) -> None:
        self.failed += 1
        print(f"  FAIL  {msg}")
        print()

    def skip(self, msg: str) -> None:
        self.skipped += 1
        print(f"  SKIP  {msg}")

    # -- toolchain -------------------------------------------------------
    def _classpath(self, *parts: object) -> str:
        entries = [str(p) for p in parts if p]
        if STDLIB:
            entries.append(str(STDLIB))
        return ":".join(entries)

    def compile_kotlin(self, work: Path, files: list[str], *, werror: bool,
                       extra_cp: Path | None = None,
                       coroutines: bool = False) -> subprocess.CompletedProcess:
        cmd = [str(KOTLINC), f"-jvm-target={JVM_TARGET}", "-d", "out"]
        if werror:
            cmd.append("-Werror")
        cp = self._classpath(extra_cp, COROUTINES if coroutines else None)
        if cp:
            cmd += ["-cp", cp]
        cmd += files
        return subprocess.run(cmd, capture_output=True, text=True, cwd=work,
                              timeout=COMPILE_TIMEOUT, env=_env())

    def run_kt(self, work: Path, cls: str, extra_cp: Path | None = None,
               coroutines: bool = False) -> subprocess.CompletedProcess:
        cp = self._classpath("out", extra_cp, COROUTINES if coroutines else None)
        return subprocess.run([JAVA, "-cp", cp, cls], capture_output=True,
                              text=True, cwd=work, timeout=RUN_TIMEOUT, env=_env())

    def compile_java(self, work: Path, files: list[str], out: str) -> subprocess.CompletedProcess:
        """javac, with the Kotlin stdlib on the classpath.

        Kotlin's output carries `@kotlin.Metadata`. Without the stdlib, javac
        warns that it cannot resolve the annotation, and under `-Werror` that
        warning is an error -- so Java-that-calls-Kotlin would fail to build for
        a reason that looks nothing like the real cause.
        """
        cmd = [JAVAC, "-Xlint:all", f"--release={jgate.RELEASE}", "-Werror",
               "-cp", self._classpath(out), "-d", out, *files]
        return subprocess.run(cmd, capture_output=True, text=True, cwd=work,
                              timeout=COMPILE_TIMEOUT, env=_env())

    # -- the block -------------------------------------------------------
    def kotlin_block(self, block: dict, java_project: dict[str, str] | None) -> None:
        directive = block["directive"]
        parsed = parse_directive(directive)
        where = f"kotlin {directive}"
        if parsed is None:
            self.fail(f"{where}: unknown directive for Kotlin")
            return
        base, flags = parsed

        if "files" in flags:
            files = jgate.split_listing(block["body"])
            if files is None:
                self.fail(f"{where}: multi-file listing has no `// ===== name.kt =====` banners")
                return
        else:
            # A single-file block is always written as `Main.kt` and launched as
            # `MainKt` -- unless the source pins its own class name with
            # `@file:JvmName("X")`, which is the documented way to ask for a
            # specific one. The file name cannot be derived from the source: it is
            # not *in* the source, and Kotlin does not require a file to be named
            # after the class it holds, so any guess here would silently diverge
            # from what the generator compiled -- which is exactly the failure the
            # generator exists to prevent.
            src = block["body"].strip("\n")
            files = {"Main.kt": src}

        wants_java = "java" in flags
        if wants_java and not java_project:
            self.fail(f"{where}: needs a `java ...-files` listing earlier in this chapter")
            return

        with tempfile.TemporaryDirectory() as td:
            work = Path(td)
            for name, src in files.items():
                (work / name).write_text(src + "\n", encoding="utf-8")
            names = list(files)

            jout: Path | None = None
            if wants_java:
                jout = work / "jout"
                jout.mkdir()
                for name, src in java_project.items():
                    (work / name).write_text(src + "\n", encoding="utf-8")
                cj = self.compile_java(work, list(java_project), "jout")
                if cj.returncode != 0:
                    self.fail(f"{where}: the Java listing it builds against does not compile\n"
                              f"{cj.stderr.strip()[:600]}")
                    return

            if base == "compile":
                c = self.compile_kotlin(work, names, werror=True, extra_cp=jout)
                if c.returncode == 0:
                    self.ok(f"{where}: compiles")
                else:
                    self.fail(f"{where}: expected it to compile\n{c.stderr.strip()[:600]}")
                return

            if base == "bad":
                # No -Werror here, on purpose: a `bad` block claims the code is
                # *wrong*, and a deprecation warning promoted to an error would
                # let a merely-untidy block masquerade as a broken one. Requiring
                # a real `error:` line is the tighter test.
                c = self.compile_kotlin(work, names, werror=False, extra_cp=jout)
                if c.returncode == 0:
                    self.fail(f"{where}: compiled, but the chapter says it must not")
                    return
                if "error:" not in c.stderr:
                    self.fail(f"{where}: kotlinc failed without an `error:` line\n"
                              f"{c.stderr.strip()[:600]}")
                    return
                if block["expected"] and jgate.norm(block["expected"]) not in jgate.norm(c.stderr):
                    self.fail(f"{where}: quoted diagnostic not found in the real one\n"
                              f"    quoted: {jgate.norm(block['expected'])[:200]!r}\n"
                              f"    real  : {c.stderr.strip()[:400]!r}")
                    return
                self.ok(f"{where}: rejected by kotlinc as promised")
                return

            if base == "warn":
                c = self.compile_kotlin(work, names, werror=False, extra_cp=jout)
                if c.returncode != 0:
                    self.fail(f"{where}: expected a warning but it did not compile\n"
                              f"{c.stderr.strip()[:600]}")
                    return
                if not c.stderr.strip():
                    self.fail(f"{where}: compiled silently, so there is no warning to quote")
                    return
                if block["expected"] and jgate.norm(block["expected"]) not in jgate.norm(c.stderr):
                    self.fail(f"{where}: quoted warning not found in the real diagnostic\n"
                              f"    quoted: {jgate.norm(block['expected'])[:200]!r}\n"
                              f"    real  : {c.stderr.strip()[:400]!r}")
                    return
                self.ok(f"{where}: warns as promised")
                return

            # run
            coro = "coroutines" in block["body"] or "kotlinx.coroutines" in block["body"]
            c = self.compile_kotlin(work, names, werror=True, extra_cp=jout, coroutines=coro)
            if c.returncode != 0:
                self.fail(f"{where}: does not compile\n{c.stderr.strip()[:600]}")
                return
            cls = None
            for name, src in files.items():
                if ANY_MAIN_RE.search(src):
                    cls = entry_class(src, name)
                    break
            if cls is None:
                for name, src in files.items():
                    cls = entry_class(src, name)
                    if cls:
                        break
            if cls is None:
                self.fail(f"{where}: no `fun main` found and no type to launch")
                return
            r = self.run_kt(work, cls, extra_cp=jout, coroutines=coro)
            if r.returncode != 0:
                self.fail(f"{where}: ran but exited {r.returncode}\n{r.stderr.strip()[:600]}")
                return
            if block["expected"] is None:
                self.ok(f"{where}: ran clean (no output fence to compare)")
                return
            if jgate.norm(block["expected"]) != jgate.norm(r.stdout):
                self.fail(f"{where}: stdout differs from the `text` fence\n"
                          f"{jgate.diff_report(block['expected'], r.stdout)}")
                return
            self.ok(f"{where}: output matches")

    # -- dispatch --------------------------------------------------------
    def chapter(self, path: Path) -> tuple[int, int, int]:
        before = (self.passed, self.failed, self.skipped)
        blocks = jgate.parse_blocks(path.read_text(encoding="utf-8"))
        active = [b for b in blocks if b["directive"]]
        kt_active = [b for b in active if b["lang"] == "kotlin"]
        for b in blocks:
            if b["lang"] == "kotlin" and not b["directive"]:
                self.kt_fragments += 1
            elif b["lang"] == "java" and not b["directive"]:
                self.java_fragments += 1
        if not kt_active:
            return (0, 0, 0)
        print(f"\n{path.name}  ({len(kt_active)} Kotlin block(s))")
        java_project: dict[str, str] | None = None
        for b in active:
            if b["lang"] == "java":
                # Remember the most recent Java listing: a later `kotlin ...-java`
                # block builds against it. This mirrors the way the Java harness
                # remembers a listing for `sh run-project`, and it accepts a
                # single-file block as well as a `-files` listing, because a
                # chapter's interop substrate is often one small public class.
                if b["directive"].endswith("-files"):
                    java_project = jgate.split_listing(b["body"])
                else:
                    src = b["body"].strip("\n")
                    cls = jgate.main_class_of(src) or "Main"
                    java_project = {cls.split(".")[-1] + ".java": src}
                continue
            if b["lang"] != "kotlin":
                continue
            self.kt_verified += 1
            self.kotlin_block(b, java_project)
        return (self.passed - before[0], self.failed - before[1], self.skipped - before[2])


# --------------------------------------------------------------------------
# self-test
# --------------------------------------------------------------------------

GOOD = """```kotlin run
fun main() {
    println("two plus two = " + (2 + 2))
}
```

```text
two plus two = 4
```

```kotlin bad
fun main() {
    val x: Int = "not an int"
    println(x)
}
```

```text
error: initializer type mismatch: expected 'Int', actual 'String'.
```

```kotlin warn
@Deprecated("use something else")
fun old(): Int = 1

fun main() {
    println(old())
}
```

```text
warning: 'fun old(): Int' is deprecated. use something else.
```
"""

BAD = """```kotlin run
fun main() {
    println("this fence lies about its output")
}
```

```text
something else entirely
```

```kotlin bad
fun main() {
    println("this was supposed to be rejected, and it compiles")
}
```

```kotlin compile
fun main() {
    this is not valid kotlin at all
}
```
"""

EXPECTED_BAD_FAILURES = 3


def self_test() -> int:
    """Prove the gate is still watching, not merely quiet.

    A harness that reports "0 failures" because it found nothing to check is the
    failure mode this whole file exists to prevent. So: a good chapter must pass
    cleanly, and a bad one must fail with *exactly* the expected count -- not
    more (the harness is inventing failures) and not fewer (it has gone blind).
    """
    if KOTLINC is None:
        print("self-test SKIPPED: no working kotlinc found")
        print("  install it under ~/.workbuddy/binaries/kotlin/ or set KOTLINC_HOME")
        return 2

    print(f"kotlinc : {KOTLINC}")
    print(f"stdlib  : {STDLIB}")
    print(f"coroutine: {COROUTINES or '(not in this distribution)'}")
    print(f"jvm-target: {JVM_TARGET}")

    with tempfile.TemporaryDirectory() as td:
        work = Path(td)
        (work / "good.md").write_text(GOOD, encoding="utf-8")
        (work / "bad.md").write_text(BAD, encoding="utf-8")

        r1 = KotlinRunner()
        print("\n--- fixtures/good.md (must all pass) ---")
        r1.chapter(work / "good.md")
        p1, f1 = r1.passed, r1.failed

        r2 = KotlinRunner()
        print("\n--- fixtures/bad.md (must fail exactly "
              f"{EXPECTED_BAD_FAILURES}) ---")
        r2.chapter(work / "bad.md")
        f2 = r2.failed

    ok = f1 == 0 and f2 == EXPECTED_BAD_FAILURES
    print(f"\nfixtures/good.md: {p1} passed, {f1} failed")
    print(f"fixtures/bad.md: {f2} failed (expected {EXPECTED_BAD_FAILURES})")
    print("self-test " + ("PASSED" if ok else "FAILED"))
    return 0 if ok else 1


# --------------------------------------------------------------------------
# census
# --------------------------------------------------------------------------


def census() -> int:
    """Count the fences, and compile nothing.

    The Java harness never prints this, so the number below is the only one in
    the repository that says how much of the track's code is unverified. A
    fragment is not automatically a defect -- a signature being discussed cannot
    stand alone -- but the count is the honest denominator for that judgement,
    and a number nobody prints is a number nobody improves.
    """
    kt_frag = java_frag = kt_directive = java_directive = 0
    per_chapter: list[tuple[str, int, int]] = []
    for path in sorted(CHAPTERS_DIR.glob("*.md")):
        blocks = jgate.parse_blocks(path.read_text(encoding="utf-8"))
        kd = jd = kf = jf = 0
        for b in blocks:
            if b["lang"] == "kotlin":
                if b["directive"]:
                    kd += 1
                else:
                    kf += 1
            elif b["lang"] == "java":
                if b["directive"]:
                    jd += 1
                else:
                    jf += 1
        kt_directive += kd
        kt_frag += kf
        java_directive += jd
        java_frag += jf
        if kd or kf:
            per_chapter.append((path.name, kd, kf))

    print(f"chapters            : {len(list(CHAPTERS_DIR.glob('*.md')))}")
    print(f"java  blocks (gate) : {java_directive} verified, {java_frag} uncompiled fragments")
    print(f"kotlin blocks (gate): {kt_directive} verified, {kt_frag} uncompiled fragments")
    if per_chapter:
        print("\nKotlin, per chapter:")
        for name, kd, kf in per_chapter:
            print(f"  {name}: {kd} verified, {kf} fragment(s)")
    return 0


# --------------------------------------------------------------------------


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("chapters", nargs="*", help="chapter slugs, e.g. 61-null-safety")
    ap.add_argument("--self-test", action="store_true",
                    help="prove the harness catches a broken chapter")
    ap.add_argument("--census", action="store_true",
                    help="count fences and exit; compiles nothing")
    args = ap.parse_args()

    if args.self_test:
        return self_test()

    if args.census:
        return census()

    if KOTLINC is None:
        print("no working kotlinc found.")
        print("  looked for KOTLINC_HOME, ~/.workbuddy/binaries/kotlin/kotlinc*/bin/kotlinc,")
        print("  /opt/homebrew/opt/kotlin, /usr/local/bin, and PATH.")
        print("  a `kotlinc` that cannot start is rejected on purpose.")
        return 2
    if JDK_HOME is None:
        print("no working JDK found, and kotlinc cannot run without one.")
        return 2

    print(f"kotlinc    : {KOTLINC}")
    print(f"jvm-target : {JVM_TARGET} (class-file major 65, same as `javac --release 21`)")
    print(f"stdlib     : {STDLIB}")
    if COROUTINES is None:
        print("coroutines : not in this distribution; `kotlin run` blocks that use them will fail")

    if args.chapters:
        wanted: list[Path] = []
        for slug in args.chapters:
            hits = sorted(CHAPTERS_DIR.glob(f"{slug}*.md"))
            if not hits:
                print(f"no chapter matching {slug!r}")
                return 2
            wanted += hits
    else:
        wanted = sorted(CHAPTERS_DIR.glob("*.md"))

    runner = KotlinRunner()
    for path in wanted:
        runner.chapter(path)

    # Census first, verdict last: a caller that reads only the final line
    # (check-standard.py does) must find the pass/fail count there, the same
    # way the Java harness ends with its own verdict.
    print(f"kotlin: {runner.kt_verified} verified block(s), "
          f"{runner.kt_fragments} uncompiled fragment(s)")
    print(f"java fragments across the whole track: {runner.java_fragments} "
          f"(the Java harness does not report these)")
    print(f"{runner.passed} passed, {runner.failed} failed, {runner.skipped} skipped")
    return 1 if runner.failed else 0


if __name__ == "__main__":
    sys.exit(main())
