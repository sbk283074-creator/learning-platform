#!/usr/bin/env python3
"""Shared generator for a machine-verified Kotlin chapter.

`javagen.py` is the Java half of this idea; this is the Kotlin half. The reason
both exist is the same and is worth restating, because it is the rule the whole
book rests on:

    A `text` fence below a block is a *claim the gate checks*, not prose.

A claim typed by hand is a claim that is sometimes wrong, and the failure is
invisible in the source -- the chapter renders exactly as if the transcript had
been verified. So nothing here is typed. Every source block is read off disk and
every transcript is captured from a real `kotlinc`/`java` run, byte-exact, and
the same is true of every quoted diagnostic.

The directives are exactly the ones `tools/verify_kotlin.py` honours:

    run            compiles with -Werror -jvm-target=21; stdout is the fence
    run-files      the same, for a listing split by `// ===== Name.kt =====`
    run-java       the same, compiled against the chapter's Java listing
    compile        must build, is never run
    bad            kotlinc must reject it; the quoted line must appear in the error
    warn           compiles without -Werror; the diagnostic must be quoted

`run-java` is the interop directive, and it is the reason this module can claim
anything at all about the Java/Kotlin boundary: the Kotlin block is compiled with
the chapter's most recent `java ...-files` listing on its classpath, so a
mistake in either half is a build failure rather than a plausible-looking page.

The compiler is located by importing the gate itself rather than by a second
probe. That is deliberate: a capture taken under one `kotlinc` and checked under
another is a chapter that can pass here and fail on the reader's machine.

Usage, from a chapter's own generator
-------------------------------------
    HERE = Path(__file__).resolve().parent
    OUT  = HERE.parent.parent.parent / "chapters"
    gen  = KtGen(HERE, OUT, "61-null-safety.md")

    BLOCKS = {
        "smarten": gen.run("Smarten.kt"),
        "oops":    gen.bad("Force.kt", "only safe (?.) or non-null asserted (!!.)"),
    }
    gen.write(TEMPLATE, BLOCKS)

`write` is `javagen.Gen.write`, unchanged: it refuses a block that was built but
never referenced, and refuses a marker with no block. A typo in a marker name and
a marker you forgot to write are different mistakes, and only checking both
directions catches both.
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import javagen  # noqa: E402
import verify_kotlin as gate  # noqa: E402

if gate.KOTLINC is None:
    raise SystemExit(
        "no working kotlinc found; set KOTLINC_HOME or install Kotlin under\n"
        "~/.workbuddy/binaries/kotlin/. A kotlinc that cannot start is rejected\n"
        "on purpose: it prints 'Unable to locate a Java Runtime' and exits, so\n"
        "every block would fail for a reason unrelated to the chapter."
    )
if gate.JDK_HOME is None:
    raise SystemExit("no working JDK found; kotlinc cannot run without one.")

KOTLINC = str(gate.KOTLINC)
JAVA = gate.JAVA
JAVAC = gate.JAVAC
JDK_HOME = gate.JDK_HOME
RUN_TIMEOUT = gate.RUN_TIMEOUT
COMPILE_TIMEOUT = gate.COMPILE_TIMEOUT
JVM_TARGET = gate.JVM_TARGET
STDLIB = gate.STDLIB
COROUTINES = gate.COROUTINES

BANNER = "// ===== {name} ====="

# kotlinc prints `Main.kt:2:16: error: ...` -- a *relative* name, unlike javac,
# which prints an absolute path into a randomly-named temp directory. So the
# prefix to strip is shorter, but it still has to go: a line number and column
# are not part of the message a reader should have to reproduce.
KT_LOCATION_RE = re.compile(r"^\S+\.kt:\d+:\d+:\s*")


def quote_kt(blob: str, contains: str, lines: int = 1) -> str:
    """The line (or `lines`) the `text` fence quotes, with the location gone.

    The harness checks `norm(quoted) in norm(real)`, so a quote is a substring of
    the real diagnostic rather than a paraphrase of it.
    """
    rows = blob.splitlines()
    for i, row in enumerate(rows):
        if contains in row:
            chunk = [KT_LOCATION_RE.sub("", r) for r in rows[i:i + lines]]
            return "\n".join(r.rstrip() for r in chunk).strip()
    raise SystemExit(f"no {contains!r} anywhere in the diagnostic:\n{blob}")


class KtGen:
    """One chapter: its Kotlin sources, its Java sources, and the chapter it writes.

    The Java side is delegated to `javagen.Gen` rather than reimplemented, so a
    chapter that teaches both languages has one set of bookkeeping -- one audit,
    one set of unused-marker checks, one writer. Two generators writing one file
    would be two chances to lose the other's work.
    """

    def __init__(self, here: Path, chapters_dir: Path, out_name: str) -> None:
        self.here = here
        self.java = javagen.Gen(here, chapters_dir, out_name)
        self._java_project: dict[str, str] | None = None

    # -- sources ---------------------------------------------------------
    def read(self, name: str) -> str:
        return self.java.read(name)

    def listing(self, names: list[str]) -> str:
        out: list[str] = []
        for name in names:
            out.append(BANNER.format(name=name))
            out.append(self.read(name))
        return "\n\n".join(out)

    # -- kotlin compilation ----------------------------------------------
    def _write(self, work: Path, files: dict[str, str]) -> None:
        for name, src in files.items():
            (work / name).write_text(src + "\n", encoding="utf-8")

    def _cp(self, *parts: object) -> str:
        entries = [str(p) for p in parts if p]
        if STDLIB:
            entries.append(str(STDLIB))
        return ":".join(entries)

    def _compile(self, work: Path, names: list[str], *, werror: bool,
                 extra_cp: Path | None = None,
                 coroutines: bool = False) -> subprocess.CompletedProcess:
        cmd = [KOTLINC, f"-jvm-target={JVM_TARGET}", "-d", "out"]
        if werror:
            cmd.append("-Werror")
        cp = self._cp(extra_cp, COROUTINES if coroutines else None)
        if cp:
            cmd += ["-cp", cp]
        cmd += names
        return subprocess.run(cmd, capture_output=True, text=True, cwd=work,
                              timeout=COMPILE_TIMEOUT, env=gate._env())

    def _run(self, work: Path, cls: str, extra_cp: Path | None = None,
             coroutines: bool = False) -> subprocess.CompletedProcess:
        cp = self._cp("out", extra_cp, COROUTINES if coroutines else None)
        return subprocess.run([JAVA, "-cp", cp, cls], capture_output=True,
                              text=True, cwd=work, timeout=RUN_TIMEOUT,
                              env=gate._env())

    @staticmethod
    def _uses_coroutines(body: str) -> bool:
        return "kotlinx.coroutines" in body

    def _files_for(self, name: str) -> dict[str, str]:
        """Mirror the harness exactly: a single-file block is written as `Main.kt`.

        The file name is not derivable from the source, so the harness fixes it
        and the generator must fix it the same way -- a generator that compiled
        `Vault.kt` while the gate compiles `Main.kt` is a chapter that can pass
        here and fail there. A source that needs a stable class name pins one with
        `@file:JvmName("VaultKt")`, which is the supported way to ask.
        """
        src = self.read(name)
        return {"Main.kt": src}

    # -- java side -------------------------------------------------------
    def java_run(self, name: str) -> str:
        block = self.java.run(name)
        # Mirror the harness: *any* Java block becomes the substrate a later
        # `kotlin ...-java` block is compiled against, single-file or listing.
        # A generator that remembered fewer listings than the gate does would
        # produce a chapter that passes here and fails there.
        self._java_project = self.java._files_for(name)
        return block

    def java_run_files(self, names: list[str]) -> str:
        """A multi-file Java listing, remembered for a later `run_java` block."""
        block = self.java.run_files(names)
        self._java_project = {n: self.read(n) for n in names}
        return block

    def java_bad(self, name: str, contains: str, lines: int = 1) -> str:
        block = self.java.bad(name, contains, lines)
        self._java_project = self.java._files_for(name)
        return block

    def java_compile(self, name: str) -> str:
        block = self.java.compile(name)
        self._java_project = self.java._files_for(name)
        return block

    # -- kotlin directives -----------------------------------------------
    def run(self, name: str) -> str:
        files = self._files_for(name)
        body = next(iter(files.values()))
        coro = self._uses_coroutines(body)
        with tempfile.TemporaryDirectory() as td:
            work = Path(td)
            self._write(work, files)
            c = self._compile(work, list(files), werror=True, coroutines=coro)
            if c.returncode != 0:
                raise SystemExit(f"{name} does not compile:\n{c.stderr}")
            cls = gate.entry_class(body, next(iter(files)))
            r = self._run(work, cls, coroutines=coro)
            if r.returncode != 0:
                raise SystemExit(f"{name} exited {r.returncode}:\n{r.stderr}")
        return self.java._note(name, javagen.fence("kotlin", "run", body, r.stdout))

    def run_files(self, names: list[str]) -> str:
        files = {n: self.read(n) for n in names}
        coro = any(self._uses_coroutines(s) for s in files.values())
        with tempfile.TemporaryDirectory() as td:
            work = Path(td)
            self._write(work, files)
            c = self._compile(work, list(files), werror=True, coroutines=coro)
            if c.returncode != 0:
                raise SystemExit(f"{names} do not compile together:\n{c.stderr}")
            cls = None
            for n, src in files.items():
                if gate.ANY_MAIN_RE.search(src):
                    cls = gate.entry_class(src, n)
                    break
            if cls is None:
                raise SystemExit(f"{names}: no `fun main` in the listing")
            r = self._run(work, cls, coroutines=coro)
            if r.returncode != 0:
                raise SystemExit(f"{names} exited {r.returncode}:\n{r.stderr}")
        return self.java._note(names[0],
                               javagen.fence("kotlin", "run-files",
                                             self.listing(names), r.stdout))

    def _build_java(self, work: Path) -> Path | None:
        """Compile this chapter's Java listing into `jout/`, and return it.

        The Kotlin stdlib goes on the *javac* classpath as well: Kotlin stamps
        `@kotlin.Metadata` on everything it emits, and without the stdlib javac
        cannot resolve the annotation, warns, and `-Werror` turns that warning
        into a build failure that names neither Kotlin nor the fix.
        """
        if not self._java_project:
            return None
        jout = work / "jout"
        jout.mkdir(exist_ok=True)
        self._write(work, self._java_project)
        cj = subprocess.run(
            [JAVAC, "-Xlint:all", f"--release={javagen.RELEASE}", "-Werror",
             "-cp", self._cp(jout), "-d", "jout", *self._java_project],
            capture_output=True, text=True, cwd=work,
            timeout=COMPILE_TIMEOUT, env=gate._env())
        if cj.returncode != 0:
            raise SystemExit(f"the Java listing does not compile:\n{cj.stderr}")
        return jout

    def run_java(self, name: str) -> str:
        """Kotlin compiled against this chapter's Java listing. The interop block."""
        if not self._java_project:
            raise SystemExit(f"{name}: `run-java` needs a Java block earlier in the chapter")
        files = self._files_for(name)
        body = next(iter(files.values()))
        coro = self._uses_coroutines(body)
        with tempfile.TemporaryDirectory() as td:
            work = Path(td)
            jout = self._build_java(work)
            self._write(work, files)
            c = self._compile(work, list(files), werror=True, extra_cp=jout,
                              coroutines=coro)
            if c.returncode != 0:
                raise SystemExit(f"{name} does not compile against the Java:\n{c.stderr}")
            cls = gate.entry_class(body, next(iter(files)))
            r = self._run(work, cls, extra_cp=jout, coroutines=coro)
            if r.returncode != 0:
                raise SystemExit(f"{name} exited {r.returncode}:\n{r.stderr}")
        return self.java._note(name, javagen.fence("kotlin", "run-java", body, r.stdout))

    def bad_java(self, name: str, contains: str, lines: int = 1) -> str:
        """`bad`, compiled against this chapter's Java listing.

        This is the block for the interop mistakes -- a Kotlin function exposing a
        Java type the Java side left package-private, say. The error only exists
        when both languages are present, so the listing has to be there too.
        """
        if not self._java_project:
            raise SystemExit(f"{name}: `bad-java` needs a Java block earlier in the chapter")
        files = self._files_for(name)
        with tempfile.TemporaryDirectory() as td:
            work = Path(td)
            jout = self._build_java(work)
            self._write(work, files)
            c = self._compile(work, list(files), werror=False, extra_cp=jout)
        if c.returncode == 0:
            raise SystemExit(f"{name} was supposed to be rejected, but kotlinc accepted it")
        if "error:" not in c.stderr:
            raise SystemExit(f"{name}: kotlinc failed without an `error:` line:\n{c.stderr}")
        return self.java._note(name, javagen.fence("kotlin", "bad-java",
                                                   next(iter(files.values())),
                                                   quote_kt(c.stderr, contains, lines)))

    def compile(self, name: str) -> str:
        files = self._files_for(name)
        with tempfile.TemporaryDirectory() as td:
            work = Path(td)
            self._write(work, files)
            c = self._compile(work, list(files), werror=True)
            if c.returncode != 0:
                raise SystemExit(f"{name} was expected to compile:\n{c.stderr}")
        return self.java._note(name, javagen.fence("kotlin", "compile",
                                                   next(iter(files.values()))))

    def bad(self, name: str, contains: str, lines: int = 1) -> str:
        files = self._files_for(name)
        with tempfile.TemporaryDirectory() as td:
            work = Path(td)
            self._write(work, files)
            # No -Werror, deliberately: a `bad` block claims the code is *wrong*,
            # and a warning promoted to an error would let a merely-untidy block
            # masquerade as a broken one. Requiring a real `error:` is the tighter
            # test, and it is the one the harness applies.
            c = self._compile(work, list(files), werror=False)
        if c.returncode == 0:
            raise SystemExit(f"{name} was supposed to be rejected, but kotlinc accepted it")
        if "error:" not in c.stderr:
            raise SystemExit(f"{name}: kotlinc failed without an `error:` line:\n{c.stderr}")
        return self.java._note(name, javagen.fence("kotlin", "bad",
                                                   next(iter(files.values())),
                                                   quote_kt(c.stderr, contains, lines)))

    def warn(self, name: str, contains: str, lines: int = 1) -> str:
        files = self._files_for(name)
        with tempfile.TemporaryDirectory() as td:
            work = Path(td)
            self._write(work, files)
            c = self._compile(work, list(files), werror=False)
        if c.returncode != 0:
            raise SystemExit(f"{name} was expected to warn, but it did not compile:\n{c.stderr}")
        if not c.stderr.strip():
            raise SystemExit(f"{name} compiled silently, so there is no warning to quote")
        return self.java._note(name, javagen.fence("kotlin", "warn",
                                                   next(iter(files.values())),
                                                   quote_kt(c.stderr, contains, lines)))

    # -- bookkeeping ------------------------------------------------------
    def write(self, template: str, blocks: dict[str, str]) -> None:
        self.java.write(template, blocks)
