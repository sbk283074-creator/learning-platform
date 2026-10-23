#!/usr/bin/env python3
"""Generate chapters/37-build-tools-javac-jar-maven-and-gradle.md.

    python3 tools/gen/37/gen.py

Chapters 00-36 built Java by hand, one `javac` line at a time, and that was deliberate:
you cannot tell what a build tool is *for* until you have done its job badly. This chapter
is the reckoning. Every javac/jar fact below is captured from a real run. Maven and Gradle
are read, not run -- neither is installed on the build machine and this book takes no
network, so their sections are prose about files you can read, labelled as such.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from javagen import Gen  # noqa: E402

CHAPTERS = HERE.parent.parent.parent / "chapters"
gen = Gen(HERE, CHAPTERS, "37-build-tools-javac-jar-maven-and-gradle.md")

BLOCKS = {
    "core": gen.run_files(["Main.java", "Banner.java", "Version.java"]),
    "out": gen.sh("out.sh", "run-project"),
    "order": gen.sh("order.sh", "run-project"),
    "jar": gen.sh("jar.sh", "run-project"),
    "stale": gen.sh("stale.sh", "run-project"),
    "flags": gen.sh("flags.sh", "run-project"),
    "missing": gen.bad("Missing.java", "cannot find symbol"),
    "deprecated": gen.warn("Old.java", "has been deprecated"),
    "scenario": gen.sh("scenario.sh", "run-project"),
    "sol1": gen.sh("sol1.sh", "run-project"),
    "sol2": gen.sh("sol2.sh", "run-project"),
    "sol3": gen.sh("sol3.sh", "run-project"),
    "sol4": gen.sh("sol4.sh", "run-project"),
}

TEMPLATE = r"""---
chapter: 37
part: 6
title: Build Tools — javac, jar, Maven and Gradle
summary: What a build tool is actually for, stated as five jobs you have been doing by hand. javac's flags that matter, the classpath and why its order is a bug waiting to happen, jar and the manifest, --release as a promise about the runtime, -Werror as a policy, Maven's pom and Gradle's DSL read as declarations of the same five jobs, and an honest account of why this book uses neither.
minutes: 70
tags: [build, javac, jar, classpath, maven, gradle, release, lint]
---

Every chapter so far has been built the same way: type `javac`, type `java`, look at the output. That
was not laziness. A build tool is a machine for doing five jobs, and until you have done those five
jobs yourself — and watched them go wrong — the tool is a box that emits green ticks. This chapter
names the five jobs, shows each of them failing by hand, and only then reads Maven and Gradle as what
they are: **a declaration of those five jobs plus a dependency resolver.**

Here is the whole list, and nothing in any build tool does anything outside it:

1. **Compile** — find the sources, put the output somewhere that is not the source tree.
2. **Resolve** — find the libraries the sources need, at the versions you asked for.
3. **Test** — run the tests, and fail the build when they fail.
4. **Package** — turn class files into the artifact you actually ship: a jar, a native image, a
   container.
5. **Publish** — put that artifact somewhere a deployment can find it, with a version that was never
   used before.

The first four are the ones that break. The fifth is the one that breaks in production, because it is
the only one nobody checks locally.

The running example is the three-file program below. It is small enough to read in one screen and it
has the one property that matters: `Main` depends on `Banner`, and `Banner` depends on `Version`, so a
build that forgets a file forgets it *non-obviously*.

@@core@@

Three sources, one dependency chain, and one command. Keep it in mind, because every failure in this
chapter is a variation on "one of those three did not make it into the artifact."

## `javac -d`, and why the default is wrong

@@out@@

The default behaviour of `javac` is to write `Foo.class` next to `Foo.java`. That is fine for one file
in a temporary directory and it is wrong for a project, for three reasons that get worse in that order:

- **It pollutes the source tree.** `git status` now shows class files, `.gitignore` grows a `*.class`
  line, and one day someone commits a stale one.
- **You cannot tell what is current.** A class file that sits beside its source looks like it belongs
  there. One that lives in `out/` can be deleted and rebuilt, and "delete it and rebuild" is the only
  reliable answer to a build that has gone strange.
- **You cannot package selectively.** `jar -C out .` takes exactly the build output. There is no
  equivalent way to say "all the class files except the ones I forgot I had."

`-d` is not an optimisation. It is the difference between a build that has an output and a build that
has debris.

:::pitfall The build that only works because the directory is dirty
An incremental build compiles only what changed. `javac` decides "what changed" by comparing the
timestamp of a source with the timestamp of its class file, and that comparison is the whole of its
model of the world. It has no idea that you renamed a method in `Lib` and that `Caller` still calls the
old one, because `Caller.java` did not change. Here is that bug, in full:

@@stale@@

Read the two failures next to each other, because they are the same bug reported at two different
times. The incremental build produced a `Caller.class` whose call site no longer exists, and the JVM
found out at runtime, as `NoSuchMethodError`, on the first request, in production. The clean build
refused to produce the artifact at all, at compile time, on a laptop, for free.

This is why CI should build from scratch and why "works on my machine" is not a defence: a machine
that has been compiling the same tree for three weeks is the *least* likely place to reproduce a stale
artifact, and the *most* likely place to have one. `rm -rf out && javac` is not paranoia, it is the
only way to ask the question you actually want answered.
:::

## The classpath, and why its order is a bug

The classpath is a **list of places to look**, and the JVM stops at the first place that has what it
asked for. That sentence is the whole of it, and it has a consequence that surprises people for years:
if two entries both contain `Lib`, there is no version resolution, no "newest wins", no warning. There
is only whichever came first on the command line.

@@order@@

Same program, same class, two answers, decided by the order of two words. Now put that in a real
project, where the classpath is assembled by a build tool from a dependency graph, and where two
libraries you have never heard of both depend on `Lib` at different versions. Whichever one the
resolver happened to list first is the one you ship — and when the other one's behaviour changes, the
symptom appears in a library you did not write, at a call site you have never read.

The term for this is **dependency hell**, and the interesting thing about the name is that it is not
about dependencies. It is about a *flat namespace* with *positional precedence*. Java 9's module system
was, among other things, an attempt to make two versions of the same thing coexist; it mostly made
people add `--add-opens` to their scripts and move on. The practical defences are the boring ones:

- **Let exactly one tool build the classpath.** Hand-written `-cp` in a script and a build file that
  also builds one will drift, and the drift is invisible.
- **Look at it when something is strange.** `mvn dependency:tree` and `gradle dependencies` print the
  resolved graph including duplicates. That output is not documentation, it is the answer.
- **Do not put the same class in two places.** The transcript above is not a pathological case someone
  constructed; it is what a build directory and a stale jar on the same classpath do to you.

### The other half of "resolve": a missing dependency

@@missing@@

`cannot find symbol` from `javac` is the good case: the build stops. The bad case is the same mistake
made in the other direction — the class was on the classpath when you compiled and not when you ran —
which produces no compile error at all and a `NoClassDefFoundError` at whatever line first touches the
missing type. Compiling and running must see the *same* classpath. A build tool's main service is that
it makes that statement true by construction, because it computes the classpath once and hands the same
one to `javac` and to `java`.

## `jar`: one file, one manifest, one entry point

A jar is a zip with a `META-INF/MANIFEST.MF` in it and, usually, nothing else unusual. The manifest is
the interesting part, because it is where "how do I start this" is written down.

@@jar@@

Three things in that transcript are worth separating:

- **`-C out .` means "change to `out`, then take everything".** It is why the entries are `Main.class`
  and not `out/Main.class`. Getting this wrong produces a jar that Java can never find anything in,
  and whose `--list` looks plausible at a glance.
- **`--main-class` writes `Main-Class` into the manifest**, and that line is the only reason `java -jar`
  knows what to run. Without it the jar is perfectly valid, perfectly loadable, and unstartable — and
  the error message says exactly that.
- **A jar is not sealed and not self-contained.** `java -jar plain.jar` fails while
  `java -cp plain.jar Main` succeeds on the identical file. The manifest entry is a convenience for the
  launcher, nothing more; dependencies still have to be on the classpath, which is why a real
  application jar either carries its dependencies inside it (a "fat jar") or ships with a classpath of
  its own.

:::danger `--release` is a promise about the runtime, not about the compiler
`javac` has a `-source` and a `-target`, and for years people used them and shipped code that broke.
`--release` replaced both, and the difference is that `--release N` compiles against the **documented
API of JDK N**, not against whatever JDK happens to be running.

The second half of that callout is `-Werror`, and it needs a warning to work on. Here is a real one,
from the JDK itself — `new URL(String)`, deprecated in favour of `URI.create(...).toURL()`, which is
the form Chapter 36 used throughout:

@@deprecated@@

On its own that is a line of noise you will scroll past. Under `-Werror` it is the reason your build
stops:

@@flags@@

That last section is the one to internalise. `javac -Xlint:all` produced `1 warning` and a class file;
`javac -Xlint:all -Werror` produced `1 error` and no class file. Same source, same compiler, same
machine — the only thing that changed is whether you had *decided* that a warning is a failure.

`-Werror` is a policy, not a flag, and adopting it late in a project is a large piece of work because
you inherit every warning the codebase has accumulated. Adopt it on day one, when the count is zero.
The `@argfile` above is the same story from the other side: once a build has more than four flags, the
flags need a home, and a file is a home that can be reviewed.
:::

## Maven: the five jobs, declared

Maven is not installed on the machine this book was built on, and this book takes no network, so the
`pom.xml` below is **read, not run** — nothing in this section was executed. That is the honest framing,
and it is also the useful one: a `pom.xml` is not a program, it is a declaration, and declarations can
be understood by reading them.

```xml
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>

  <groupId>com.ironhold</groupId>
  <artifactId>bulletin</artifactId>
  <version>1.4.0</version>
  <packaging>jar</packaging>

  <properties>
    <maven.compiler.release>21</maven.compiler.release>
    <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
  </properties>

  <dependencies>
    <dependency>
      <groupId>org.junit.jupiter</groupId>
      <artifactId>junit-jupiter</artifactId>
      <version>5.10.2</version>
      <scope>test</scope>
    </dependency>
  </dependencies>
</project>
```

Read it against the five jobs:

| Element | Job | What it replaces |
|---|---|---|
| `<packaging>jar</packaging>` | package | `jar --create` |
| `maven.compiler.release` | compile | `javac --release 21` |
| `<dependencies>` | resolve | hunting for jars and putting them on `-cp` |
| `<scope>test</scope>` | test | a second, separate classpath for tests |
| `<version>` | publish | the number in the filename |

Three Maven ideas are worth knowing even if you never write a `pom.xml` by hand.

**Coordinates.** `groupId:artifactId:version` is a global, immutable address. `1.4.0` is not "the
current version", it is one specific artifact that will never change contents; if Maven Central let a
version be re-uploaded, builds would not be reproducible and no one would trust them. This is why
`-SNAPSHOT` exists as a separate concept rather than as a version you overwrite.

**Scopes.** `compile` is on the classpath everywhere. `test` is on the classpath for tests only.
`provided` is needed to compile but will be there at runtime — a servlet container's API is the classic
case. `runtime` is needed to run but not to compile — a JDBC driver you only reach through
`DriverManager`. A dependency in the wrong scope is a build that works and a deployment that does not,
which is the same shape of bug as the stale artifact above.

**The lifecycle is fixed.** `validate → compile → test → package → verify → install → deploy`. You do
not script it; you bind plugins to phases. The upside is that every Maven project in the world builds
with the same two commands, `mvn test` and `mvn package`. The downside is that when you want something
the lifecycle does not model, you are writing a plugin.

## Gradle: the same five jobs, as a program

Gradle's answer to "the lifecycle is fixed" is that the build is a program, in Groovy or Kotlin, and
you are allowed to write code:

```groovy
plugins {
    id 'java'
    id 'application'
}

java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(21)
    }
}

repositories {
    mavenCentral()
}

dependencies {
    testImplementation 'org.junit.jupiter:junit-jupiter:5.10.2'
}

application {
    mainClass = 'com.ironhold.bulletin.Main'
}

tasks.test {
    useJUnitPlatform()
}
```

Also **read, not run**. The shape is the same five jobs: `java` plugin is compile and package,
`repositories` plus `dependencies` is resolve, `tasks.test` is test, `application` is the entry point.

The honest comparison is not "which is better" but "what each one trades":

| | Maven | Gradle |
|---|---|---|
| Build file | XML, declarative | Groovy or Kotlin, executable |
| Changing the build | find a plugin, configure it | write code |
| Speed | full rebuilds are slow | incremental and cached, genuinely faster |
| Debugging the build | read the XML | read the stack trace from your own build script |
| Failure mode | a phase you cannot bend | a build script with logic bugs in it |

Gradle's incremental build and its build cache are real advantages and they are also a second copy of
the staleness problem: a cache that decides what to reuse is making the same timestamp-and-graph
guesses that `javac` makes, with a bigger blast radius and a `~/.gradle` directory you cannot see. When
a Gradle build produces something impossible, `./gradlew clean build` is the same question as
`rm -rf out`.

:::scenario The jar that passed every test and died on the first request
Your service is three classes: `Main`, `Banner`, `Version`. CI is green — compilation succeeded, the
unit tests ran, the jar was built and uploaded. You deploy it, and the first request to hit it throws
`NoClassDefFoundError: Version`. Nothing in the build was red at any point.

Walk it through. The packaging step copied class files out of the build directory by an explicit list
that someone wrote when the project had two classes and never revisited when it gained a third.
`javac` was happy because all three were compiled. The tests were happy because they ran against the
build directory, not against the jar. The jar was happy because a jar with two class files in it is a
perfectly valid jar. Every stage did its job; the job was defined wrongly.

@@scenario@@

Two of the three made it in. The failure is not that packaging is hard, it is that **packaging is a
step that can be wrong in a way nothing else checks**, because every other stage of the build looks at
the same wrong artifact and agrees with it.

:::solution
Four fixes, in the order you should apply them.

1. **Package everything, by directory, never by list.** `jar -C out .` cannot forget a class, because
   it does not enumerate them. An explicit list of class files is a list that goes stale the moment
   someone adds a file — which is exactly what happened.
2. **Assert on the artifact, not on the source.** A CI step that counts the class files in the jar and
   compares it to the number of source files costs one line and catches every variant of this bug,
   including the ones nobody has thought of yet. The transcript above ends with that check.
3. **Test what you ship.** Run at least one test against the packaged jar rather than against the build
   directory. A test that passes on `out/` and fails on `app.jar` is telling you that packaging is
   lossy, and there is no other way to find that out.
4. **Start the artifact in CI.** `java -jar app.jar --selftest` for one second, in the pipeline, before
   anything is uploaded. It is the cheapest possible proof that the thing you built can be started,
   and it is the only one of these four that would have caught a missing `Main-Class` too.

The general form is worth stating: **a build is a pipeline of stages that each validate their own
input, so a mistake introduced at stage *n* is invisible until stage *n*+2.** The defence is a check
that looks at the *end* of the pipeline, not one that looks at each step.
:::

## What this book uses, and why

Nothing in this book runs Maven or Gradle. Every chapter is built by the commands in this chapter:
`javac -Xlint:all -Werror -d out`, then `java -cp out`, then `jar` when there is something to package.
There are two reasons, and only one of them is a constraint.

The constraint is that this book's chapters are **gated**: `tools/verify_examples.py` compiles and runs
every block in every chapter and compares the output to what the chapter claims. A build that needs
Maven Central cannot run in that gate offline, and a chapter that cannot be gated is a chapter whose
transcripts I typed by hand — which is a chapter with errors in it.

The other reason is a preference. A build tool is worth adopting when it saves you more than it costs,
and the cost is real: a `pom.xml` is a second language, a plugin version is a dependency you did not
choose, and a build you did not write is a build you cannot debug. For a three-file program the
honest answer is that `javac` is the right tool. Adopt Maven or Gradle when you have more than a
handful of dependencies, or more than one person, or a CI system that needs to be told what "build"
means — and not before.

## Key takeaways

- A build tool does five jobs: compile, resolve, test, package, publish. Nothing it does is outside that list.
- `javac -d` is not an optimisation; it is the difference between a build with an output and a build with debris.
- Incremental compilation compares timestamps, so it cannot see that a method you renamed broke a caller — that arrives as `NoSuchMethodError` at runtime, and a clean build catches it at compile time for free.
- The classpath is a list of places to look and the JVM stops at the first hit, so two copies of one class is not an error, it is whichever came first.
- `compiling` and `running` must see the same classpath; a class present at compile time and absent at runtime is `NoClassDefFoundError` with no compile error.
- A jar is a zip plus a manifest; `--main-class` is the only reason `java -jar` knows what to start, and its absence is a runtime error, not a build error.
- `--release N` compiles against JDK N's documented API, which is the only form of the flag that means what people think `-source`/`-target` meant.
- `-Werror` is a policy, and it is cheap on day one and expensive to adopt later.
- Maven coordinates are immutable addresses: a version is one artifact forever, which is what makes a build reproducible.
- A dependency in the wrong scope is a build that works and a deployment that does not.

## Practice

- [ ] Compile the three-file project into `build/` with `-d`, run it from there, then package it and run it with `java -jar`.
- [ ] Put two versions of one class on the classpath in both orders and show which one the JVM resolves.
- [ ] Build a jar with no `--main-class`, run `java -jar` on it, and then fix it with a hand-written manifest.
- [ ] Change a method signature in a dependency class, recompile only that class, and show the `NoSuchMethodError` — then show what a clean rebuild does instead.

## Solutions

:::solution Exercise 1
@@sol1@@

The point of the exercise is the two different ways of starting the same artifact. `java -cp build Main`
names the class yourself and works regardless of the manifest; `java -jar app.jar` reads `Main-Class`
from the manifest and works only because `jar --main-class` wrote it. A jar that runs one way and not
the other is the single most common packaging bug there is.
:::

:::solution Exercise 2
@@sol2@@

Four classpaths, two answers, and no warning either time. If your build assembles a classpath from a
graph, the order is decided by the resolver and you inherit it; `mvn dependency:tree` will show you both
copies and tell you which one won.
:::

:::solution Exercise 3
@@sol3@@

`java -cp nomain.jar Main` works on the identical file that `java -jar` refuses, which is the proof
that `Main-Class` is a manifest convenience and not a property of the jar. Writing the manifest by hand
also shows what `--main-class` actually does: it adds one line.
:::

:::solution Exercise 4
@@sol4@@

`NoSuchMethodError` names the exact signature the caller was compiled against, which is why it is one
of the more diagnosable JVM errors — the message contains the answer. And the clean rebuild does not
merely fix it, it refuses to build, which is the version of the failure you want.
:::
"""

gen.write(TEMPLATE, BLOCKS)
