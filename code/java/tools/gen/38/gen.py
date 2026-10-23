#!/usr/bin/env python3
"""Generate chapters/38-packaging-and-deployment.md.

    python3 tools/gen/38/gen.py

Chapter 37 ended with a jar. A jar is not a deployment: it is an archive that assumes a
compatible JVM already exists on the machine that opens it. This chapter removes that
assumption. `jdeps` asks what the program needs, `jlink` builds a runtime containing
exactly that, `jpackage` wraps it in something a user can double-click, and a container
wraps it in something a cluster can schedule. Everything except the container section is
captured from a real run; Docker is not on this machine, so that section is read, not run.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from javagen import Gen  # noqa: E402

CHAPTERS = HERE.parent.parent.parent / "chapters"
gen = Gen(HERE, CHAPTERS, "38-packaging-and-deployment.md")

BLOCKS = {
    "core": gen.run_files(["App.java", "Version.java"]),
    "needs": gen.sh("needs.sh", "run-project"),
    "image": gen.sh("image.sh", "run-project"),
    "appimage": gen.sh("appimage.sh", "run-project"),
    "mods": gen.sh("mods.sh", "run-project"),
    "removal": gen.warn("Boxing.java", "marked for removal"),
    "scenario": gen.sh("scenario.sh", "run-project"),
    "sol1": gen.sh("sol1.sh", "run-project"),
    "sol2": gen.sh("sol2.sh", "run-project"),
    "sol3": gen.sh("sol3.sh", "run-project"),
    "sol4": gen.sh("sol4.sh", "run-project"),
}

TEMPLATE = r"""---
chapter: 38
part: 6
title: Packaging and Deployment — jlink, jpackage, Containers
summary: A jar assumes a JVM already exists; a deployment cannot. jdeps asks what the program actually needs, jlink builds a runtime containing only that, jpackage wraps it in something a user can open, and a container wraps it in something a cluster can schedule. Plus the failure that only appears in production: an image trimmed from a guess.
minutes: 70
tags: [packaging, deployment, jlink, jpackage, jdeps, containers, modules]
---

Chapter 37 ended with `app.jar`, and `app.jar` is not a deployment. It is an archive that makes one
large assumption: that the machine opening it already has a compatible JVM, and that whoever installed
that JVM chose a version you would be happy with. On your laptop that assumption holds, because you put
it there. On someone else's laptop, or in a container built from an image you did not control, it does
not.

This chapter removes the assumption. There are four ways to ship Java, and they differ in exactly one
dimension — **how much of the runtime you take with you**:

| What you ship | What the target machine needs | Roughly how big |
|---|---|---|
| a jar | a JVM, of a version you did not choose | kilobytes |
| a fat jar (your code + every dependency) | a JVM, of a version you did not choose | megabytes |
| a **runtime image** (`jlink`) | nothing | tens of megabytes |
| an installer or container (`jpackage`, Docker) | nothing | tens of megabytes plus a wrapper |

The first two are the same trade: small artifact, unstated dependency. The last two are the other
trade: you ship the JVM, so the version question disappears, and you pay for it in size.

The program below is the one we will ship. It parses a small XML document, which is deliberate — it
means the program needs a part of the JDK that a lot of programs do not, and that is exactly the kind
of thing a hand-written module list gets wrong.

@@core@@

Note the `disallow-doctype-decl` feature. It is not decoration: the default configuration of a Java XML
parser will happily resolve an external entity, which is how a config file becomes a file-read
primitive. Chapter 34's rule about secrets applies here too — a parser you did not configure is a
parser someone else configured.

## Ask, don't guess: `jdeps`

@@needs@@

`jdeps` reads the bytecode and lists which JDK modules the jar references. Two things about that are
worth pausing on.

First, it reads **bytecode, not source**. It finds the classes you actually call, not the ones you
imported and commented out, and not the ones a `grep` in your source tree would have found. A dependency
analysis based on your imports is a guess about your intentions; `jdeps` is a measurement of your
artifact.

Second, `--print-module-deps` emits the string `jlink` wants, with no translation step in between. That
is not a convenience, it is the whole design: **the answer to "what modules do I need" should never be
typed by a human**, because a human types it once, when the program had two dependencies, and does not
revise it when the program gains a third.

## `jlink`: a runtime containing only what you need

@@image@@

Two modules out of the sixty-nine in the JDK, one launcher binary, and a program that runs. The flags
are worth naming because they are the difference between "a small image" and "a small image that is
still carrying debug information":

- `--strip-debug` removes the debug attributes javac puts in class files. Line numbers in a stack trace
  come from the `LineNumberTable`, which `--strip-debug` *keeps*; what it drops are local variable
  tables and source file attributes. You lose parameter names in stack traces, not line numbers.
- `--no-header-files` and `--no-man-pages` drop the C headers and man pages. Nobody has ever needed
  `jni.h` inside a production container.
- `--compress=2` (not used above) zips the image. It makes startup slower. Whether that is a good trade
  depends on whether your process starts once a week or once a request.

:::pitfall The module list you wrote by hand
The most common `jlink` mistake is not a flag, it is `--add-modules java.base` — a sensible-sounding
guess that is correct for a hello world and wrong for anything that touches XML, logging, SQL, or
scripting. Here is what that mistake looks like:

@@scenario@@

The failure mode is specific and worth memorising: **a missing module is not a startup error, it is a
runtime error on the first code path that touches it.** The image starts. Health checks pass, because
health checks do not parse XML. The process sits there looking healthy until a request arrives that
needs the module you did not include, and then it throws `NoClassDefFoundError` — a name that suggests
a classpath problem, in a program that has no classpath.

The fix is the one line at the end of the transcript, and it belongs in CI rather than in a person's
memory: ask `jdeps` what is required, ask the image what it contains, and compare the two strings.
:::

### Modules are not packages

@@mods@@

Three facts about modules, all of which matter when you start linking:

- **A module name is not a package name.** `java.xml` is a module containing many packages;
  `com.example.nope` is a name that resolves to nothing, and `jlink` says so immediately rather than
  producing an image that fails later.
- **`--add-modules` is transitive.** Asking for `java.xml` gives you `java.xml` *and* `java.base`,
  because `java.xml` requires it. You list the leaves and get the roots for free.
- **`jlink` links named modules only.** A dependency jar with no `module-info.class` becomes an
  *automatic module*, named after the file, and `jlink` will not link one. This is the real constraint
  on the technique: if your dependency tree is not modular, you cannot link it, and you are back to
  shipping a fat jar — usually inside a container.

## `jpackage`: something a user can open

A runtime image is a directory with `bin/java` in it. That is fine for a server and useless for a
person. `jpackage` takes the image and produces the thing the operating system expects:

@@appimage@@

Read the layout. `Contents/MacOS/Bulletin` is the launcher binary; `Contents/runtime` is the `jlink`
image, embedded; `Contents/app/app.jar` is your jar, **copied in rather than referenced** — which is why
the bundle keeps working when the directory it was built from is deleted. And `Contents/app/Bulletin.cfg`
is a text file telling the launcher what to run, which means the most common `jpackage` bug is
diagnosable by reading one small file.

On Windows the same command produces an `.exe` and needs WiX on the machine; on Linux it produces a
`.deb` or `.rpm` and needs `fpm` or the distro's packaging tools. The `--type app-image` form used here
is the portable one, and it is also the one you want in CI: it is the input to every other type, so
building it first and converting it second is how you produce installers for three platforms from one
pipeline.

## Containers: the part you have to read rather than run

Docker is not installed on the machine this book was built on, so the `Dockerfile` below is **read, not
run** — nothing in this section was executed. The concepts are the same ones as above, and the mistakes
are the same mistakes.

```dockerfile
FROM eclipse-temurin:21-jre AS runtime
WORKDIR /app
COPY target/bulletin.jar app.jar
ENTRYPOINT ["java", "-jar", "app.jar"]
```

That works and it is not what you should ship, for three reasons.

**The base image is a whole JDK or a whole JRE, and you already know how to do better.** Build the
runtime image in one stage and copy it into a minimal base in the second:

```dockerfile
FROM eclipse-temurin:21-jdk AS build
WORKDIR /work
COPY . .
RUN javac -d out $(find . -name '*.java') \
 && jar --create --file app.jar --main-class App -C out . \
 && jlink --add-modules "$(jdeps --print-module-deps app.jar)" \
          --strip-debug --no-man-pages --output /runtime

FROM debian:bookworm-slim
COPY --from=build /runtime /opt/java
COPY --from=build /work/app.jar /app/app.jar
ENTRYPOINT ["/opt/java/bin/java", "-jar", "/app/app.jar"]
```

Multi-stage builds exist precisely so that the compiler and the linker are not in the artifact. A
`javac` in a production image is a compiler you are paying to store and to patch.

**`java` as PID 1 does not forward signals properly.** When Kubernetes sends `SIGTERM`, it goes to PID
1. A JVM will run its shutdown hooks on `SIGTERM`, so hooks mostly work — but if your entrypoint is a
shell script that starts `java` as a child, the shell is PID 1, the shell does not forward the signal,
and your carefully written graceful shutdown from Chapter 35 never runs. Use the exec form
(`ENTRYPOINT ["java", ...]`, a JSON array) and not the shell form (`ENTRYPOINT java ...`), or put `exec`
in front of the command. This is the single most common reason a Java service takes thirty seconds to
shut down in a cluster.

**The JVM does not see the container's memory limit without help.** Until Java 10, `-Xmx` was the only
knob and the JVM read the *host's* memory, so a container with a 512 MB limit running on a 64 GB host
would size its heap for 64 GB and get OOM-killed. Modern JVMs read the cgroup limit, but only for the
heap — the rest of the process (threads, metaspace, direct buffers, the code cache) still counts
against the limit you set. Set `-XX:MaxRAMPercentage` rather than `-Xmx` when you can, and leave
headroom.

:::scenario The container that dies without a Java exception

A service runs inside a container limited to 512 MB, on a node with 64 GB of RAM. It is deployed with
`-Xmx4g`, a number chosen on a developer's laptop and copied into the deployment script ever since. It
serves traffic for about six hours, then the container restarts. There is no `OutOfMemoryError` in the
log. The last line is an ordinary request, and then the process is simply gone.

Work out what killed it, and what you would change.

:::solution
1. **Nothing threw because the kernel killed it.** An `OutOfMemoryError` is the JVM giving up on the
   heap; this JVM never got that far. The cgroup's memory limit was exceeded and the kernel sent
   `SIGKILL`, so the process died between two instructions with no chance to log. The exit code is the
   evidence: `137` is `128 + 9` — a signal, not an exception, and the reason the log ends mid-sentence.
2. **`-Xmx4g` is a promise the container cannot keep.** Four gigabytes of heap does not fit in a 512 MB
   limit, and the heap is not the process. Thread stacks (a megabyte each on a 64-bit JVM), metaspace,
   the code cache, direct buffers and the collector's own structures all live outside the heap and
   inside the cgroup. Before Java 10 the JVM read the *host's* memory, so the default max heap on this
   node would have been 16 GB — a quarter of 64 GB — which is why the number in the script looked
   reasonable to whoever wrote it.
3. **Size from the limit, not from a number.** `-XX:MaxRAMPercentage=50` reads the cgroup limit and
   computes the heap from it, so one image behaves correctly at 512 MB and at 4 GB. Modern JVMs do
   read the cgroup limit, but only for the heap; everything else still counts against the same number.
4. **Budget the non-heap part explicitly.** A 512 MB container with a 256 MB heap leaves 256 MB for
   everything else. If the service holds hundreds of threads, the stacks alone are hundreds of
   megabytes, and no heap setting will save you.
5. **The six hours are the other half of the bug.** A limit reached after six hours of traffic is a
   *rate*, not a number: something grows, and the fix is to find out what. Watch RSS rather than the
   heap — RSS is what the kernel counts, and the heap is what you have been watching.
:::

## What a deployment has to be able to answer

Packaging produces an artifact. A deployment is what happens to that artifact afterwards, and there are
six questions a deployment has to be able to answer. None of them are Java-specific, and all of them are
answered badly by teams that treated packaging as the finish line.

**Which version is running?** Not "what did we deploy last week" — what is running *now*, on each
machine, observable from outside the process. The answer is a version string baked into the artifact at
build time and printed on startup, which is why `Version.build()` exists in the program above: a build
number that lives in CI is a fact about your pipeline, and a build number inside the artifact is a fact
about what is running.

**What configuration did it start with?** Chapter 35's `--print-config` is the answer, and it matters
here for an unglamorous reason: when a deployment misbehaves, the first question is whether the config
it got is the config you think you sent. A process that can print its own configuration, with secrets
redacted, answers that in one command.

**Is it healthy, or merely alive?** "The process exists" is not health. A health endpoint that checks
the things the service cannot work without — the database connection, the disk it writes to — is the
difference between a deployment that self-heals and one that serves errors until a human notices. Note
that this is also the defence against the trimmed-image bug above, and only if the health check
actually touches the modules you might have forgotten.

**Can it be rolled back, and how fast?** Rollback is only possible if the previous artifact is still
addressable and still immutable. This is the practical reason versions are never overwritten: `1.4.0`
must mean one specific artifact forever, so that "go back to 1.4.0" is a request that can be fulfilled
rather than a request that has to be reconstructed.

**How does it stop?** Graceful shutdown, from Chapter 35, is a deployment concern and not a code
concern: the drain period has to be longer than the load balancer's deregistration delay, or you finish
draining after traffic has already stopped arriving and the requests in flight are dropped anyway. Two
timeouts in two systems, and the failure is the gap between them.

**Who notices when it is wrong?** Logs as JSON lines with a request id, an error rate you can graph,
and an alert on the graph. None of that is packaging, and all of it is the reason packaging was worth
doing: an artifact that starts identically everywhere is the precondition for a deployment you can
reason about.

## What upgrading the runtime does to you

Shipping the runtime means you choose when to upgrade it, which is the whole point — and it also means
you inherit the removals. javac tells you about the ones coming:

@@removal@@

`[removal]` is a stronger statement than `[deprecation]`: it means the API is scheduled to be deleted,
not merely discouraged. A program that uses it compiles today and will not compile on the JDK you
adopt in two years, and if you are shipping your own runtime you will not notice until you bump the
base image — at which point the fix is in code nobody has touched in years. The discipline that makes
this cheap is the one from Chapter 37: `-Xlint:all -Werror` from day one, so the list is always empty.

## Key takeaways

- A jar is not a deployment: it assumes a compatible JVM already exists, on a machine you did not configure.
- `jdeps` reads bytecode, so it measures what the artifact actually calls rather than what the source imports.
- `jdeps --print-module-deps` emits exactly the string `jlink --add-modules` wants; that string should never be typed by a human.
- `jlink` builds a runtime containing only the modules you name, transitively, and the result needs no JVM installed.
- A missing module is not a startup error — it is `NoClassDefFoundError` on the first code path that touches it, and health checks do not touch it.
- `--add-modules` is transitive: ask for the leaves, get the roots.
- `jlink` links named modules only; a dependency without `module-info.class` is an automatic module and cannot be linked.
- `jpackage` copies your jar into the bundle and writes a small text config naming the main class, so the common failures are readable.
- In a container, use the exec form of `ENTRYPOINT` or `exec`, or `SIGTERM` never reaches the JVM and graceful shutdown never runs.
- A JVM in a container sizes its heap from the cgroup limit, but the rest of the process still counts against the limit.

## Practice

- [ ] Use `jdeps --print-module-deps` to get the module list, feed it to `jlink`, and run the jar with the resulting image.
- [ ] Build two images, one trimmed and one with `ALL-MODULE-PATH`, and compare how many modules each contains.
- [ ] Package the runtime image with `jpackage` and run the launcher it produces.
- [ ] Build an image missing a module the program needs, show the `NoClassDefFoundError`, then fix it and add the check that would have caught it.

## Solutions

:::solution Exercise 1
@@sol1@@

The point is the direction of the arrow. You do not decide the module list and then check the program
runs; you ask the program what it needs and give the image exactly that. And note what is *not* in the
image: no `javac`, because a runtime image is for running.
:::

:::solution Exercise 2
@@sol2@@

Both images run the program identically, which is why this bug survives code review — nothing you can
observe at startup distinguishes them. The only observable difference is what happens on the code paths
that need modules the trimmed image lacks, and the module count is the cheap proxy for that.

:::

:::solution Exercise 3
@@sol3@@

`app.classpath` and `app.mainclass` are the two lines that decide whether the bundle starts. When a
`jpackage` bundle does nothing, or starts and immediately exits, that file is where the answer is — and
it is plain text, so no tooling is required to read it.
:::

:::solution Exercise 4
@@sol4@@

The failing image and the working one differ by one module. The last two lines are the part worth
keeping: `jdeps` on the left, the image's own module list on the right, compared as strings. That
comparison is one line of shell and it catches every instance of this bug, including the ones nobody
has hit yet.
:::
"""

gen.write(TEMPLATE, BLOCKS)
