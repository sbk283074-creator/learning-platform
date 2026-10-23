#!/usr/bin/env python3
"""Generate Chapter 62 -- Extension Functions, the Interop Boundary, and Coroutines.

The interop blocks are the point of this chapter and they are generated as a
pair: `Contract.java` is compiled first by `javac`, and `Reads.kt` is then
compiled against those class files by `kotlinc`. A mistake in either half is a
build failure rather than a plausible-looking page. The `bad-java` block is the
same machinery with a package-private type, so the visibility error the chapter
quotes is produced by a real compile, not typed from memory.
"""
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ktgen import KtGen  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent.parent / "chapters"

gen = KtGen(HERE, OUT,
            "62-extension-functions-the-interop-boundary-and-coroutines.md")

BLOCKS = {
    # Order matters: each `kotlin ...-java` block is compiled against the most
    # recent Java block above it, exactly as the harness walks the chapter.
    "extensions": gen.run("Extensions.kt"),
    "contract": gen.java_run("Contract.java"),
    "reads": gen.run_java("Reads.kt"),
    "hidden": gen.java_run("Hidden.java"),
    "expose": gen.bad_java("Expose.kt",
                           "'public' function exposes its 'public/*package*/' "
                           "parameter type 'Shape'"),
    "coroutines": gen.run("Coroutines.kt"),
    "maybeName": gen.java_run("MaybeName.java"),
    "platform": gen.run_java("Platform.kt"),
    "shadowed": gen.warn("Shadowed.kt", "this extension is shadowed by a member"),
}

TEMPLATE = """---
chapter: 62
part: 12
title: Extension Functions, the Interop Boundary, and Coroutines
summary: How Kotlin attaches to Java it did not write -- extension functions as static methods, a real two-compiler interop pair, the one visibility error that sends you back to edit the Java, and coroutines measured against Chapter 55's virtual threads.
minutes: 60
tags: [kotlin, interop, extension-functions, coroutines, visibility, structured-concurrency]
---

Chapter 60 settled that Kotlin compiles to the same class files, and Chapter 61
settled what the type system refuses. This chapter is about the seam between the
two languages, which is where a real codebase actually lives: nobody rewrites a
service, so the useful skill is not writing Kotlin but *joining* it. That means
knowing what an extension function really is, what a Java class file looks like
from the other side, and what Kotlin does when the Java it was handed is not
shaped the way it expects.

The last section is coroutines, which is the one Kotlin feature that is not a
respelling of something you own. Chapter 55 built virtual threads; coroutines
solve the same problem from the opposite end, and the honest comparison is worth
a section rather than a sentence.

## Extension functions are static methods

The feature reads like magic the first time. You write `fun String.shout()`, and
suddenly every `String` in the file has a `shout`. It is not magic, and the block
below proves it by asking the JVM what was actually emitted:

@@extensions@@

The last two lines are the whole explanation. `label`, `labelOr` and `shout` are
ordinary `static` methods on a synthetic class named after the file -- the same
`ExtensionsKt` shape Chapter 60's top-level function produced. `"quiet".shout()`
compiles to `ExtensionsKt.shout("quiet")`, and a Java caller can write exactly
that call whenever it likes.

Three consequences follow, and all three bite in practice:

- **An extension cannot see private members.** It is not inside the class; it is
  a static method that happens to take the receiver as its first argument. If you
  find yourself wanting access to a private field from an extension, the
  extension is in the wrong place.
- **A member always wins.** If the class later grows a real `shout`, every
  extension call silently resolves to the member instead. That is a breaking
  change with no compile error, which is why extension functions are best on
  types you do not own.
- **`this` inside an extension is not polymorphic.** There is no virtual
  dispatch, because there is no inheritance relationship -- just a static call.

The upside is the third line of the transcript. `"quiet".shout()` works on
`java.lang.String`, a class nobody can edit. Extensions are how Kotlin retrofits
an API: you add behaviour to a type from the outside, and the JVM sees nothing
but static methods, so Java can use it too.

## The boundary, read from the Kotlin side

Here is a Java class shaped the way a real service is -- a sealed hierarchy,
records, a static factory, and an `Optional` -- followed by Kotlin reading it
with no adapter at all:

@@contract@@

@@reads@@

Read the two transcripts against each other, because every line corresponds.
`of("circle")` is the same static call in both. The Java `toString` is
`Square[side=2.0]` and the Kotlin one is `Circle[radius=1.0]` -- different
records, same generated shape, and Kotlin did not reformat anything.

The three lines that matter are the middle ones. Kotlin's `when` is exhaustive
over a **Java** sealed interface: the compiler read the permitted subtypes out of
the Java class file and knows there are exactly two, so there is no `else`
branch and no `MatchException` waiting at runtime. `shape.radius` calls the
record's `radius()` accessor -- a record's accessor is not JavaBean-shaped, and
Kotlin's property syntax lines up with it, which is why Kotlin reads a record
more naturally than it reads a bean. And `Contract.of(...)` is a Java `static`
method called as if it were a top-level Kotlin function, because from the JVM's
point of view those are the same thing.

The `Optional` line is the honest one. Kotlin does **not** convert it to `String?`
-- `find` returns an `Optional`, `orElse` is a method call, and the only reason
the result can be checked for null is that Kotlin marks types coming from Java as
*platform types*, which are nullable-or-not and therefore unchecked. That is the
boundary leaking: Kotlin's null safety stops at the Java edge, and the `?.let`
you see is the toll you pay for crossing.

## When the Java type is not public

Now the mistake. Take the class above and remove one word -- `public` from the
sealed interface:

@@hidden@@

Java is perfectly happy. A package-private type passed around inside its own
package is a normal shape in older code, and the program above compiles and runs
under `-Xlint:all -Werror` without a murmur. Now write a Kotlin function that
takes it:

@@expose@@

`'public' function exposes its 'public/*package*/' parameter type 'Shape'.`

Read that message carefully, because it is the most useful error in this module.
Kotlin has no default-visibility concept matching Java's package-private; Kotlin's
own default is `public`, and it calls the Java modifier `public/*package*/` --
public to the compiler, package-scoped in effect. A `public` Kotlin function is
visible to callers that cannot name its parameter type, and Kotlin refuses to
create a function nobody can call.

The fix is not in the Kotlin file. It is to add `public` to the Java type, which
is a one-word change in a different language -- and that is the lesson. **The
boundary is a contract with two ends, and the Java end is usually the one that
has to move.** When you scope a Kotlin module against an existing service, the
first task is not writing Kotlin; it is deciding which Java types the module will
touch and making sure they are public, final where appropriate, and documented.
Chapter 53's port discipline is the same work with a different vocabulary.

## Coroutines and virtual threads

Chapter 55 built a server on virtual threads: millions of tasks that wait, a small
pool of carrier threads underneath, and backpressure as the thing that keeps the
queue bounded. Kotlin's coroutines solve the same problem, and the block below is
the smallest version of it:

@@coroutines@@

Four lines, and each one is worth a sentence. `async` starts a task and hands
back a handle; `awaitAll` waits for all of them and returns the results *in the
order they were started*, not the order they finished -- which is why the squares
come back as `1, 4, 9, 16` no matter how the scheduler behaves. A hundred children
is a hundred handles, and the sum is 5050 because the arithmetic is not the
interesting part; the fact that a hundred concurrent tasks is unremarkable is.

Then `coroutineScope`. One child fails, and the scope cancels its siblings,
waits for them to finish unwinding, and rethrows the failure to the parent. The
parent cannot continue with half a result, because the scope would not return. In
Java the equivalent guarantee is `StructuredTaskScope` (preview in 21); with a
plain `ExecutorService` you get the threads and none of the structure, which is
the trap Chapter 55's invisible-queue pitfall described.

The comparison, stated fairly:

| | Kotlin coroutines | Java virtual threads |
| --- | --- | --- |
| Where the concurrency lives | in the language (`suspend`, `await`) | in the runtime (`Thread.ofVirtual()`) |
| Compiler sees the suspension points | yes, they are typed | no, they are invisible |
| Structured concurrency | the default shape (`coroutineScope`) | `StructuredTaskScope`, preview in 21 |
| Cancellation | cooperative, via the scope | `Thread.interrupt()` |
| Carrier | a dispatcher, usually a thread pool | the JVM's scheduler |
| Backpressure | still yours to implement | still yours to implement |

The last row is the one to carry out of the chapter. Whichever you pick, the
semaphore still gates the database, the queue still needs a bound, and the
invisible queue is still invisible. Coroutines move the *syntax* into the
language where virtual threads moved the *runtime* into the JVM; neither moves
the responsibility.

:::scenario The module that could not compile

You are adding a Kotlin ingestion module to Bulletin, the Java service from
Part IV. The plan is small: one file that parses the partner's payload and calls
into the existing `Notes` port. You write the Kotlin, run the build, and get:

    error: 'public' function exposes its 'public/*package*/' parameter type 'Note'.

The `Note` type is a Java record that has been in the codebase for two years and
is used by forty classes. Nobody wants to touch it. What do you do?

:::solution

Answer: you make `Note` public, and you do it in a separate commit.

The reasoning is that Kotlin's rule is not arbitrary. A `public` Kotlin function
is part of the module's API, and an API whose parameter type callers cannot name
is not an API -- it is a function nobody outside the package can call. So the
compiler is reporting a real design fact: the ingestion module cannot have a
public surface that mentions a package-private type.

Three ways forward, in order of preference:

- **Make the type public.** One word, one commit, a sentence in the message
  explaining that a Kotlin module now depends on it. If `Note` is genuinely part
  of the service's vocabulary, this is a correction rather than a change.
- **Keep the Kotlin surface `internal`.** Kotlin's `internal` is module-scoped, so
  an `internal fun` may take a package-private Java type. This works when the
  module really is private to its own build -- and it stops working the day
  another module needs to call it, which is the trade to write down.
- **Introduce a public wrapper.** A `public` Kotlin `data class` that mirrors the
  fields you need, converted at the edge. This is the most work and the most
  isolation: the module no longer depends on the Java type's shape at all. Choose
  it when `Note` is likely to change, because the wrapper is where the change
  lands.

What you should not do is reach for `@JvmName`, a cast, or a `@Suppress` to make
the message go away. The compiler is not confused; it is describing a boundary
that does not exist yet.

:::

:::pitfall "Kotlin's null safety protects the whole program"

It protects the Kotlin half. Every type that comes across from Java arrives as a
*platform type* -- written `String!` in Kotlin's own diagnostics -- which means
"nullable or not, we cannot tell, and we will not check". You can call a method on
it, assign it to a non-null variable, and pass it to a function that promises
non-nullness, and the compiler will let all three through. Then it throws.

The habit that prevents it: **treat every Java return value as nullable until
proven otherwise**, at the edge, once. Convert platform types to real Kotlin
types as soon as they cross -- `val name: String? = javaThing.name` -- and the
compiler starts checking from that line onward. Annotate the Java side with
`@Nullable`/`@NonNull` where you can, because Kotlin honours them and they turn
a platform type into a real one.

The same applies to collections. A `List<String>` from Java is a platform type
whose elements are also platform types, so `list.first().length` can throw on an
empty list *or* on a null element. Two checks, one line, no warning.

:::

## Key takeaways

- An extension function is a static method whose first parameter is the
  receiver. It cannot see private members, a member function with the same name
  always wins, and `this` is not polymorphic.
- Extensions are how Kotlin adds behaviour to a type it cannot edit -- including
  `java.lang.String` -- and Java can call them as ordinary static methods.
- Kotlin reads a Java sealed interface exhaustively, a record's accessor as a
  property, and a static method as a top-level function. No adapter is involved.
- `Optional` stays an `Optional` at the boundary. Kotlin does not convert it to
  nullability, and Chapter 13's wrapper discipline still applies.
- Java types arrive as *platform types*: nullable-or-not and unchecked. Kotlin's
  null safety stops at the boundary, and converting to a real Kotlin type at the
  edge is what restarts it.
- A `public` Kotlin function may not expose a Java type that is not public. The
  message is `'public' function exposes its 'public/*package*/' parameter type`,
  and the fix is usually a one-word change in the Java.
- Coroutines put the concurrency in the language where virtual threads put it in
  the runtime; `coroutineScope` gives structured concurrency by default, which
  `ExecutorService` does not.
- Neither coroutines nor virtual threads remove backpressure. The bound is still
  yours to choose and to test.

## Practice

- [ ] Write an extension function on `List<Int>` and one on `String`. Compile
      both and list the static methods the JVM sees. Predict the class name
      before you look.
- [ ] Add a member function to a class that already has an extension function of
      the same signature, and prove which one the call resolves to. Explain why
      no warning is produced.
- [ ] Take the `Contract`/`Reads` pair from this chapter and add a `Triangle` to
      the Java sealed hierarchy. Note every Kotlin file that now fails to compile
      and why that is a feature.
- [ ] Write a Java method that can return `null`, call it from Kotlin, and
      demonstrate the platform-type hole by letting it throw. Then fix it by
      converting at the edge, and show that the compiler now refuses the same
      call.
- [ ] Port the `coroutineScope` failure block to Java using
      `StructuredTaskScope` if your JDK supports it, or describe in three
      sentences what `ExecutorService` would do instead when one task fails.

## Solutions

:::solution Exercise 1

```kotlin compile
fun List<Int>.total(): Int = sum()

fun String.initials(): String =
    split(" ").filter { it.isNotBlank() }.map { it.first().uppercaseChar() }.joinToString("")
```

Both compile to static methods on the file's class -- `total(List)` and
`initials(String)`. The class is named after the file, which is why the
`@file:JvmName` annotation exists: it pins a name the source cannot otherwise
know. The parameter list is the giveaway that this is not a method: the receiver
is simply the first argument.

:::

:::solution Exercise 2

@@shadowed@@

Prints `member: Scout`. Members win, always -- and unlike what you might expect,
kotlinc **does** tell you: the warning above is real, quoted from the compile.
What makes it dangerous is that a warning is not an error. The build succeeds,
the extension is still there, and it has quietly stopped being reachable through
normal call syntax; the only way to call it is as a static method on the file's
class, naming that class explicitly.

The reverse case is worse and has no warning at all: a *library* adding a member
that shadows your extension, in a version bump, changes your program's behaviour
with nothing in your own source to see. This is the argument for keeping
extensions on types you do not own, where the shadowing direction runs the other
way.

:::

:::solution Exercise 3

Adding `Triangle` to the `permits` clause breaks `Reads.kt` immediately:
`describe`'s `when` is no longer exhaustive, and kotlinc reports
`'when' expression must be exhaustive`. That is the feature, not the cost. In
Java the same change compiles and the new case falls through to a default or
throws at runtime; in Kotlin the compiler walks every `when` over the hierarchy
and refuses to build until each one is handled. The cost is that a change to a
widely-used sealed hierarchy can touch many files at once -- which is exactly the
information you want before shipping, rather than after.

:::

:::solution Exercise 4

@@maybeName@@

@@platform@@

The first line of the Kotlin transcript is the hole. `.length` on a value that
is null compiled without complaint, because the return type arrived as a platform
type and nothing is checked; the failure is a `NullPointerException`, which is
Chapter 13's oldest bug arriving through a door Kotlin does not guard.

The second line is the fix, and it is one line: `val name: String? =
MaybeName.maybeName("nothing")`. That assignment converts the platform type to a
real Kotlin type, and from that line onward the compiler checks every use --
`name.length` without a guard stops compiling. Platform types are a *seam*, and a
seam is somewhere you convert, not somewhere you live. Where you control the Java,
`@Nullable` and `@NonNull` turn a platform type into a real one at the source and
remove the need for the conversion entirely.

:::

:::solution Exercise 5

With an `ExecutorService`, one task failing tells nobody. The others keep
running, the `Future` reports the failure only when somebody calls `get()`, and
the sibling tasks are still consuming threads and mutating shared state until
somebody cancels them -- which is code you have to write, and test, and get right
at 3 a.m.

`coroutineScope` gives the opposite default: a child failure cancels the scope,
the scope waits for its children to finish unwinding, and then rethrows. The
parent cannot proceed with a partial result, because the scope does not return.
`StructuredTaskScope` is Java's version of the same guarantee, still a preview API
in 21 -- and the honest comparison is that Java's version is younger and closer
to the metal, while Kotlin's is older, more ergonomic, and already load-bearing
in production. Either way the guarantee is the point: the failure of one task is
a fact about the *scope*, not a value somebody has to remember to check.

:::
"""

gen.write(TEMPLATE, BLOCKS)
