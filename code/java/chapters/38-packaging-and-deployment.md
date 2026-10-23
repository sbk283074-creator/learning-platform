---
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

```java run-files
// ===== App.java =====

import java.io.ByteArrayInputStream;
import java.nio.charset.StandardCharsets;
import javax.xml.parsers.DocumentBuilderFactory;

public class App {
    public static void main(String[] args) throws Exception {
        String xml = "<bulletin><name>bulletin</name></bulletin>";
        DocumentBuilderFactory factory = DocumentBuilderFactory.newInstance();
        factory.setFeature("http://apache.org/xml/features/disallow-doctype-decl", true);
        var doc = factory.newDocumentBuilder()
                .parse(new ByteArrayInputStream(xml.getBytes(StandardCharsets.UTF_8)));
        System.out.println("service  : "
                + doc.getElementsByTagName("name").item(0).getTextContent());
        System.out.println("build    : " + Version.build());
        System.out.println("args     : " + args.length);
    }
}

// ===== Version.java =====

public final class Version {
    private static final String BUILD = "1.4.0";

    private Version() {
    }

    public static String build() {
        return BUILD;
    }
}
```

```text
service  : bulletin
build    : 1.4.0
args     : 0
```

Note the `disallow-doctype-decl` feature. It is not decoration: the default configuration of a Java XML
parser will happily resolve an external entity, which is how a config file becomes a file-read
primitive. Chapter 34's rule about secrets applies here too — a parser you did not configure is a
parser someone else configured.

## Ask, don't guess: `jdeps`

```sh run-project
mkdir -p lib
javac -Xlint:all -Werror -d out App.java Version.java
jar --create --file lib/app.jar --main-class App -C out .

echo "--- what does this jar need from the JDK? ---"
jdeps -s lib/app.jar
echo "--- and as the exact string jlink wants ---"
jdeps --print-module-deps lib/app.jar
echo "--- the program, running on the JDK that built it ---"
java -jar lib/app.jar
echo "--- what is inside the jar ---"
jar --list --file lib/app.jar | sort
```

```text
--- what does this jar need from the JDK? ---
app.jar -> java.base
app.jar -> java.xml
--- and as the exact string jlink wants ---
java.base,java.xml
--- the program, running on the JDK that built it ---
service  : bulletin
build    : 1.4.0
args     : 0
--- what is inside the jar ---
App.class
META-INF/
META-INF/MANIFEST.MF
Version.class
```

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

```sh run-project
mkdir -p lib
javac -Xlint:all -Werror -d out App.java Version.java
jar --create --file lib/app.jar --main-class App -C out .

MODULES=$(jdeps --print-module-deps lib/app.jar)
echo "modules to include : $MODULES"

jlink --module-path "$JAVA_HOME/jmods" --add-modules "$MODULES" \
      --strip-debug --no-header-files --no-man-pages --output rt

echo "--- the runtime image ---"
ls rt/bin | sort
echo "--- how much of the JDK it carries ---"
echo "modules in the whole JDK : $(java --list-modules | grep -c .)"
echo "modules in this image    : $(rt/bin/java --list-modules | grep -c .)"
echo "--- and it runs the program, with no JDK installed anywhere ---"
rt/bin/java -jar lib/app.jar
```

```text
modules to include : java.base,java.xml
--- the runtime image ---
java
keytool
--- how much of the JDK it carries ---
modules in the whole JDK : 69
modules in this image    : 2
--- and it runs the program, with no JDK installed anywhere ---
service  : bulletin
build    : 1.4.0
args     : 0
```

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

```sh run-project
mkdir -p lib
javac -Xlint:all -Werror -d out App.java Version.java
jar --create --file lib/app.jar --main-class App -C out .

echo "--- an image built from a guess ---"
jlink --module-path "$JAVA_HOME/jmods" --add-modules java.base --output wrong
echo "modules in the image : $(wrong/bin/java --list-modules | grep -c .)"
echo "--- it starts, and dies at the first line that touches XML ---"
wrong/bin/java -jar lib/app.jar 2> err.txt
echo "exit status : $?"
grep -o 'NoClassDefFoundError: .*' err.txt

echo "--- an image built from what jdeps actually asked for ---"
jlink --module-path "$JAVA_HOME/jmods" \
      --add-modules "$(jdeps --print-module-deps lib/app.jar)" --output right
echo "modules in the image : $(right/bin/java --list-modules | grep -c .)"
right/bin/java -jar lib/app.jar

echo "--- and the one-line check that belongs in CI ---"
echo "required : $(jdeps --print-module-deps lib/app.jar)"
echo "in image : $(right/bin/java --list-modules | cut -d@ -f1 | sort | paste -sd, -)"
```

```text
--- an image built from a guess ---
modules in the image : 1
--- it starts, and dies at the first line that touches XML ---
exit status : 1
NoClassDefFoundError: javax/xml/parsers/DocumentBuilderFactory
--- an image built from what jdeps actually asked for ---
modules in the image : 2
service  : bulletin
build    : 1.4.0
args     : 0
--- and the one-line check that belongs in CI ---
required : java.base,java.xml
in image : java.base,java.xml
```

The failure mode is specific and worth memorising: **a missing module is not a startup error, it is a
runtime error on the first code path that touches it.** The image starts. Health checks pass, because
health checks do not parse XML. The process sits there looking healthy until a request arrives that
needs the module you did not include, and then it throws `NoClassDefFoundError` — a name that suggests
a classpath problem, in a program that has no classpath.

The fix is the one line at the end of the transcript, and it belongs in CI rather than in a person's
memory: ask `jdeps` what is required, ask the image what it contains, and compare the two strings.
:::

### Modules are not packages

```sh run-project
mkdir -p lib
javac -Xlint:all -Werror -d out App.java Version.java
jar --create --file lib/app.jar --main-class App -C out .

echo "--- jlink takes module names, and a name it does not know is fatal ---"
jlink --module-path "$JAVA_HOME/jmods" --add-modules java.base,com.example.nope \
      --output bad 2> e.txt
echo "exit status : $?"
head -2 e.txt

echo "--- how many modules there are to choose from ---"
echo "modules in the JDK : $(java --list-modules | grep -c .)"
echo "modules needed     : $(jdeps --print-module-deps lib/app.jar)"

echo "--- java.xml drags in what java.xml needs, not only what you listed ---"
jlink --module-path "$JAVA_HOME/jmods" --add-modules java.xml --output xrt
xrt/bin/java --list-modules | cut -d@ -f1 | sort
```

```text
--- jlink takes module names, and a name it does not know is fatal ---
Error: Module com.example.nope not found
java.lang.module.FindException: Module com.example.nope not found
	at java.base/java.lang.module.Resolver.findFail(Resolver.java:892)
	at java.base/java.lang.module.Resolver.resolve(Resolver.java:129)
	at java.base/java.lang.module.Configuration.resolve(Configuration.java:420)
	at java.base/java.lang.module.Configuration.resolve(Configuration.java:254)
	at jdk.jlink/jdk.tools.jlink.internal.Jlink$JlinkConfiguration.resolve(Jlink.java:217)
	at jdk.jlink/jdk.tools.jlink.internal.JlinkTask.createImageProvider(JlinkTask.java:523)
	at jdk.jlink/jdk.tools.jlink.internal.JlinkTask.createImage(JlinkTask.java:411)
	at jdk.jlink/jdk.tools.jlink.internal.JlinkTask.run(JlinkTask.java:286)
	at jdk.jlink/jdk.tools.jlink.internal.Main.run(Main.java:56)
	at jdk.jlink/jdk.tools.jlink.internal.Main.main(Main.java:34)
exit status : 1
--- how many modules there are to choose from ---
modules in the JDK : 69
modules needed     : java.base,java.xml
--- java.xml drags in what java.xml needs, not only what you listed ---
java.base
java.xml
```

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

```sh run-project
mkdir -p lib
javac -Xlint:all -Werror -d out App.java Version.java
jar --create --file lib/app.jar --main-class App -C out .

jlink --module-path "$JAVA_HOME/jmods" \
      --add-modules "$(jdeps --print-module-deps lib/app.jar)" \
      --strip-debug --no-header-files --no-man-pages --output rt

jpackage --type app-image --name Bulletin --input lib \
         --main-jar app.jar --main-class App --runtime-image rt --dest dist

echo "--- what jpackage produced ---"
find dist -maxdepth 2 | sort
echo "--- the launcher configuration it wrote ---"
grep '^app\.' dist/Bulletin.app/Contents/app/Bulletin.cfg
echo "--- the jar, copied in, not referenced ---"
ls dist/Bulletin.app/Contents/app | sort
echo "--- and the launcher runs ---"
dist/Bulletin.app/Contents/MacOS/Bulletin
```

```text
--- what jpackage produced ---
dist
dist/Bulletin.app
dist/Bulletin.app/Contents
--- the launcher configuration it wrote ---
app.classpath=$APPDIR/app.jar
app.mainclass=App
--- the jar, copied in, not referenced ---
Bulletin.cfg
app.jar
--- and the launcher runs ---
service  : bulletin
build    : 1.4.0
args     : 0
```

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

```java warn
public class Boxing {
    public static void main(String[] args) {
        System.out.println(new Integer(1));
    }
}
```

```text
warning: [removal] Integer(int) in Integer has been deprecated and marked for removal
```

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
```sh run-project
mkdir -p lib
javac -Xlint:all -Werror -d out App.java Version.java
jar --create --file lib/app.jar --main-class App -C out .

echo "--- ask the jar, do not guess ---"
jdeps --print-module-deps lib/app.jar
jlink --module-path "$JAVA_HOME/jmods" \
      --add-modules "$(jdeps --print-module-deps lib/app.jar)" --output ship
echo "--- and run the jar with the image, not with the JDK ---"
ship/bin/java -jar lib/app.jar
echo "--- the image has no javac in it, by design ---"
echo "binaries in the image : $(ls ship/bin | paste -sd' ' -)"
```

```text
--- ask the jar, do not guess ---
java.base,java.xml
--- and run the jar with the image, not with the JDK ---
service  : bulletin
build    : 1.4.0
args     : 0
--- the image has no javac in it, by design ---
binaries in the image : java keytool
```

The point is the direction of the arrow. You do not decide the module list and then check the program
runs; you ask the program what it needs and give the image exactly that. And note what is *not* in the
image: no `javac`, because a runtime image is for running.
:::

:::solution Exercise 2
```sh run-project
mkdir -p lib
javac -Xlint:all -Werror -d out App.java Version.java
jar --create --file lib/app.jar --main-class App -C out .

jlink --module-path "$JAVA_HOME/jmods" \
      --add-modules "$(jdeps --print-module-deps lib/app.jar)" --output minimal
echo "modules in the trimmed image : $(minimal/bin/java --list-modules | grep -c .)"

jlink --module-path "$JAVA_HOME/jmods" --add-modules ALL-MODULE-PATH --output maximal
echo "modules in the full image    : $(maximal/bin/java --list-modules | grep -c .)"

echo "--- both run the program; only one of them fits in a container ---"
minimal/bin/java -jar lib/app.jar
echo "--- and the trimmed one is the one you can reason about ---"
minimal/bin/java --list-modules | cut -d@ -f1 | sort
```

```text
modules in the trimmed image : 2
WARNING: Using incubator modules: jdk.incubator.vector
modules in the full image    : 69
--- both run the program; only one of them fits in a container ---
service  : bulletin
build    : 1.4.0
args     : 0
--- and the trimmed one is the one you can reason about ---
java.base
java.xml
```

Both images run the program identically, which is why this bug survives code review — nothing you can
observe at startup distinguishes them. The only observable difference is what happens on the code paths
that need modules the trimmed image lacks, and the module count is the cheap proxy for that.

:::

:::solution Exercise 3
```sh run-project
mkdir -p lib
javac -Xlint:all -Werror -d out App.java Version.java
jar --create --file lib/app.jar --main-class App -C out .
jlink --module-path "$JAVA_HOME/jmods" \
      --add-modules "$(jdeps --print-module-deps lib/app.jar)" --output rt

jpackage --type app-image --name Bulletin --input lib \
         --main-jar app.jar --main-class App --runtime-image rt --dest dist

echo "--- the layout ---"
find dist -maxdepth 3 -name '*.jar' -o -maxdepth 3 -name 'Bulletin' | sort
echo "--- what the launcher was told ---"
grep '^app\.' dist/Bulletin.app/Contents/app/Bulletin.cfg
echo "--- and it runs without java on PATH ---"
env -u JAVA_HOME dist/Bulletin.app/Contents/MacOS/Bulletin
```

```text
--- the layout ---
--- what the launcher was told ---
app.classpath=$APPDIR/app.jar
app.mainclass=App
--- and it runs without java on PATH ---
service  : bulletin
build    : 1.4.0
args     : 0
```

`app.classpath` and `app.mainclass` are the two lines that decide whether the bundle starts. When a
`jpackage` bundle does nothing, or starts and immediately exits, that file is where the answer is — and
it is plain text, so no tooling is required to read it.
:::

:::solution Exercise 4
```sh run-project
mkdir -p lib
javac -Xlint:all -Werror -d out App.java Version.java
jar --create --file lib/app.jar --main-class App -C out .

echo "--- the image that is missing java.xml ---"
jlink --module-path "$JAVA_HOME/jmods" --add-modules java.base --output broken
broken/bin/java -jar lib/app.jar 2> e.txt
echo "exit status : $?"
grep -o 'NoClassDefFoundError: .*' e.txt

echo "--- the fix is one module, and jdeps knew all along ---"
echo "needed  : $(jdeps --print-module-deps lib/app.jar)"
jlink --module-path "$JAVA_HOME/jmods" --add-modules java.base,java.xml --output fixed
fixed/bin/java -jar lib/app.jar
echo "--- and the check that would have caught it before it shipped ---"
echo "in image : $(fixed/bin/java --list-modules | cut -d@ -f1 | sort | paste -sd, -)"
```

```text
--- the image that is missing java.xml ---
exit status : 1
NoClassDefFoundError: javax/xml/parsers/DocumentBuilderFactory
--- the fix is one module, and jdeps knew all along ---
needed  : java.base,java.xml
service  : bulletin
build    : 1.4.0
args     : 0
--- and the check that would have caught it before it shipped ---
in image : java.base,java.xml
```

The failing image and the working one differ by one module. The last two lines are the part worth
keeping: `jdeps` on the left, the image's own module list on the right, compared as strings. That
comparison is one line of shell and it catches every instance of this bug, including the ones nobody
has hit yet.
:::
