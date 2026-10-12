---
chapter: 60
part: 12
title: Kotlin on the JVM — the Same Bytecode, a Second Spelling
summary: Read the JVM's second language as a Java developer, with the claim that matters settled first -- Kotlin compiles to the same class files, so everything Parts VIII to XI measured about the runtime still holds -- and the first thing the Kotlin compiler refuses that javac allows.
minutes: 50
tags: [kotlin, jvm, bytecode, val, var, default-arguments, interop]
---

Sixty chapters of Java bought you a runtime, not a syntax. You know what a class
file is, what the loader does with it, what the JIT decides, and where the heap
goes -- and none of that is Java's, it is the JVM's. So the useful question about
Kotlin is not "is it nicer" but "does it change anything underneath". This
chapter answers that with a measurement rather than an opinion, then teaches the
first differences that matter.

The measurement is one number. Kotlin compiles to class files whose major
version is identical to what `javac --release 21` produces, so the JVM that
loads Kotlin cannot tell which compiler wrote it. That is the foundation the rest
of this module stands on: everything in Parts VIII to XI still applies, and the
Kotlin you are about to read is a second *spelling* of the Java you own, not a
second runtime.

## What Kotlin is, and when it earns a look

Kotlin is a JVM language -- it compiles to the class files Chapter 49 read, runs
on the JVM Chapters 50 and 51 measured, and interoperates with Java in both
directions without a translation layer. It is JetBrains' language, the default
for Android, and a serious server-side option, most famously behind Spring's
second decade.

"When it earns a look" is the more useful sentence, because the answer is *not*
"always". Kotlin earns a look when you are starting something new in an
organisation that already runs Java -- the interop means the decision is
per-module, not per-company. It earns a look when null-safety-in-the-type-system
matches your failure history: if Chapter 13's `NullPointerException`s were most
of your incidents, Kotlin moves that class of bug to compile time. It does *not*
earn a look as an escape from Java-the-language if what you actually want is
escape from the JVM's memory model, GC pauses or performance profile -- those are
the runtime's, and Kotlin inherits every one of them, which is exactly why
Chapters 49-51 will still apply the day after you switch.

## The same class file

Start with the claim, because everything else in this module is downstream of it.
This program reads its own class file and prints the version bytes:

```kotlin run
@file:JvmName("SameBytecodeKt")

/**
 * The claim this chapter opens with, measured rather than asserted: Kotlin does
 * not compile to something new. It compiles to a class file with the same major
 * version javac produces for `--release 21`, and the JVM that loads it cannot
 * tell which compiler wrote it.
 *
 * The program reads its own class file -- bytes 6 and 7 are the major version,
 * big-endian -- so the number in the transcript below is this file's, not a
 * constant somebody typed.
 *
 * `@file:JvmName` is here for a reason worth knowing: Kotlin does **not** require
 * a file to be named after the class it produces. A top-level `fun main` lands in
 * a class named after the *file*, which makes the class name depend on something
 * the source cannot see. The annotation pins it, so the name in `Class.forName`
 * below is true no matter what the file is called.
 */
fun main() {
    val bytes = Class.forName("SameBytecodeKt")
        .getResourceAsStream("/SameBytecodeKt.class")!!
        .use { it.readBytes() }
    val major = ((bytes[6].toInt() and 0xFF) shl 8) or (bytes[7].toInt() and 0xFF)
    println("class-file major : $major")
    // The class-file major version for Java N has been N + 44 since Java 1.1:
    // Java 8 is 52, Java 17 is 61, Java 21 is 65. Deriving the number instead of
    // printing System.getProperty("java.version") keeps this fence true on any
    // machine, which is the house rule for version-dependent output.
    println("which is Java    : " + (major - 44))
    println("superclass       : " + Class.forName("SameBytecodeKt").superclass.name)
}
```

```text
class-file major : 65
which is Java    : 21
superclass       : java.lang.Object
```

Major 65 is Java 21. Compile the same source with Kotlin's *default* settings and
you get major 52 -- Java 8 -- because `kotlinc` targets 1.8 unless you tell it
otherwise, which is the first practical thing to know about the toolchain. The
harness that verifies this book passes `-jvm-target=21`, so the number above is
what you get when you ask for 21, and it matches `javac --release 21` exactly.

That is not a coincidence to admire; it is a fact to use. A class file is a class
file. `jar`, `jlink`, `jpackage`, the loader, the verifier, the JIT, the heap, the
GC, JFR, `javap` -- every tool in this book reads Kotlin's output without being
told it is Kotlin, because there is nothing to tell. When Chapter 49 said the
`.class` format is the JVM's real interface, this is what that sentence was
buying.

## A second spelling

Here is a small program in Kotlin, followed by the Java that does the same job.
Read them as two spellings of one class file:

```kotlin run
@file:JvmName("SpellingKt")

/**
 * The same program in Kotlin's spelling, with one addition: it asks the JVM what
 * the compiler actually emitted. `greet$default` is the interesting name -- a
 * synthetic method Kotlin generates to carry default arguments, because the JVM
 * has no notion of them. That is the whole point of this chapter in one line of
 * output: the convenience is a compiler trick, and the runtime is still the one
 * Chapter 49 taught.
 */
fun greet(name: String, greeting: String = "hello"): String = "$greeting, $name"

fun main() {
    var visits = 1
    visits += 1
    val name = "Scout"
    println(greet(name))
    println(greet(name, greeting = "welcome back"))
    println("visits            : $visits")
    println("class holding greet: ${Class.forName("SpellingKt").simpleName}")

    val generated = Class.forName("SpellingKt").declaredMethods
        .map { it.name }
        .filter { it.startsWith("greet") }
        .sorted()
    println("methods the JVM sees: ${generated.joinToString(", ")}")
}
```

```text
hello, Scout
welcome back, Scout
visits            : 2
class holding greet: SpellingKt
methods the JVM sees: greet, greet$default
```

```java run
/**
 * The Java that does the same job as `Spelling.kt`, for contrast.
 *
 * Two overloads instead of one default argument; `String name` instead of a type
 * that infers; `System.out.println` instead of `println`. The output is
 * identical -- which is the point. Nothing here is a different *program*; it is a
 * different number of keystrokes for the same class file.
 */
public class Spelling {
    static String greet(String name, String greeting) {
        return greeting + ", " + name;
    }

    static String greet(String name) {
        return greet(name, "hello");
    }

    public static void main(String[] args) {
        int visits = 1;
        visits += 1;
        String name = "Scout";
        System.out.println(greet(name));
        System.out.println(greet(name, "welcome back"));
        System.out.println("visits            : " + visits);
        System.out.println("class holding greet: " + Spelling.class.getSimpleName());
    }
}
```

```text
hello, Scout
welcome back, Scout
visits            : 2
class holding greet: Spelling
```

Identical output, and the last line of the Kotlin transcript is the interesting
one. `greet` has a default argument, which Java has no syntax for -- Java's
answer is the second overload you can see in the Java version. Kotlin gets one
function and a *synthetic* method, `greet$default`, which the compiler generates
to carry the defaulted value. The JVM has never heard of a default argument, so
the compiler builds the machinery and names it with a `$` -- the character Java
reserves for exactly this purpose.

That is the pattern to expect all the way through this module. Kotlin's
conveniences are compiler work, not runtime features. When you read about
coroutines, nullability or extension functions, ask the same question you just
asked about `greet$default`: *what did the compiler emit, and what does it cost
at runtime?* A language that hides machinery is fine. A language whose machinery
you cannot see is how you end up unable to explain a production incident.

The rest of the mapping is a table, and it is worth reading as a promise about
what you already know:

| Kotlin | The Java you already own | Where you met it |
| --- | --- | --- |
| `val` / `var` | `final` locals / `var` | Chapters 2, 4 |
| `data class Point(val x: Int, val y: Int)` | `record Point(int x, int y) {}` | Chapter 16 |
| `sealed interface` + exhaustive `when` | `sealed interface` + exhaustive `switch` | Chapter 52 |
| nullability in the type (`String?`) | `Optional<String>`, `@Nullable` | Chapters 13, 15 |
| extension functions | static helpers, `Comparator` chains | Chapters 14, 58 |
| default + named arguments | builders, telescoping arguments | Chapter 52 |
| coroutines | virtual threads, structured executors | Chapter 55 |
| top-level functions | statics on a final class | everywhere |

Every row is a contraction. Kotlin makes the shapes shorter, not different. The
one row that is genuinely new is nullability, and it gets its own chapter next.

## The first thing the compiler refuses

Java lets you write almost anything and settles it at runtime. Kotlin moves some
of that to the compiler, and the cheapest place to feel the difference is a
variable you declared and then changed your mind about:

```kotlin bad
/**
 * The first thing Kotlin refuses that Java allows: reassigning a `val`.
 *
 * This is the chapter's `bad` block, so the point is the diagnostic. Kotlin's
 * message names the keyword and the line, and it arrives before the program ever
 * runs -- which is the trade the language is making everywhere: a class of
 * mistake moves from runtime to compile time, and the compiler's vocabulary is
 * the price.
 */
fun main() {
    val title = "Scout"
    title = "Ranger"
    println(title)
}
```

```text
error: 'val' cannot be reassigned.
```

`'val' cannot be reassigned.` Compare that with Chapter 2, where `final` was a
keyword you could forget and a bug you would find in production. Here the
compiler has the fact and refuses to continue -- no test, no review, no runtime.

That is the trade in miniature, and it is worth being honest about both sides.
You gain a class of mistakes that cannot reach production. You pay with a
compiler that argues with you, and with the occasional moment where a type
annotation is more precise than you wanted to be. Chapter 13's rule still holds
-- the compiler catches what the type system can express, and nothing else -- so
`val` is not a proof of immutability any more than `final` is. An object held by a
`val` reference can still be mutated; only the *reference* is fixed.

## What Kotlin costs, and what Java costs

The costs are symmetric and worth stating plainly. Kotlin costs a second syntax
in your head -- small, but non-zero at 3 a.m. -- and a build configuration that is
Gradle-shaped even when the project is otherwise simple. Java costs the
null-safety gap and a generation of verbosity the records and switches of
Chapters 16 and 52 have already shrunk but not closed. Neither language costs
anything at runtime: same JVM, same GC, same class file contract, same JIT
decisions Chapter 54 measured.

The decision procedure that survives this chapter: **the ecosystem decides, not
the syntax.** Android hands you Kotlin. A legacy Spring monolith hands you Java,
and Kotlin one module at a time. A greenfield service with a Kotlin-fluent team
hands you Kotlin. A team that has just finished this book hands you a Java
developer who can *read* either.

:::scenario A module, not a migration

Your team owns a Java service -- Bulletin, from Part IV, grown to a few hundred
classes. A new feature lands: an ingestion pipeline that parses untrusted JSON
from a partner, normalises it, and stores it. The parsing is where the incidents
have been, and they have all been the same incident: a field that was absent, a
`null` that reached a `String` method, an `NullPointerException` twelve frames
from the cause. A colleague suggests writing the new module in Kotlin.

The lead's question is not "Kotlin or Java" but "how much of the system changes".

:::solution

Answer: the new module only, and the interop direction is the thing to check
first.

Because Kotlin compiles to ordinary class files, the boundary between the two is
an ordinary Java boundary: the Java service calls a `static` method that happens
to have been written in Kotlin, and Kotlin calls your Java classes directly. The
first thing to verify is not syntax, it is *visibility*. Kotlin is stricter than
Java about what a `public` function may expose, and a package-private Java type
-- which Java happily hands around -- cannot be the return type of a public
Kotlin function. You will meet that error in the next chapter; the fix is to make
the shared types genuinely `public`, which is a change to the *Java* side.

So the honest plan is: write the pipeline in Kotlin, keep the Java types it
crosses at `public`, run Chapter 19's test harness against both (it does not care
which compiler produced the classes), and measure one thing before and after --
Chapter 54's allocation profile on the parse path. If the incident rate drops and
the allocation profile does not move, you have the answer you actually wanted,
and you got it per-module instead of per-company.

:::

:::pitfall "It compiles, so it is the same language"

The trap is assuming that because the bytecode is identical, the *semantics* are.
They are not, and the differences are exactly where a Java developer's instincts
are strongest. Three to know before you write anything real:

- `==` on objects. In Java it is identity and a common bug; in Kotlin it is
  `.equals()` and identity is `===`. The bug you spent Chapter 2 learning to
  avoid is *fixed by default* -- which means old code ported by hand can silently
  change meaning.
- `String` and `String?` are different types. A Java `String` parameter accepts
  `null`; the Kotlin equivalent does not, and the compiler will stop you.
- Integer division, overflow and the `Integer` cache behave identically, because
  they are the JVM's. Kotlin did not fix them and does not pretend to.

The bytecode being the same is the *good* news. It is not a licence to stop
thinking about the language.

:::

## Key takeaways

- Kotlin compiles to class files with the same major version as `javac
  --release 21` (65). The JVM cannot tell which compiler wrote a class, so
  everything in Parts VIII to XI still applies.
- `kotlinc` targets Java 8 by default. Pass `-jvm-target=21` if you want the
  class files to match what this book's Java produces; the difference is real and
  silent.
- Kotlin's conveniences are compiler machinery, not runtime features. A default
  argument becomes a synthetic `greet$default` method, visible with `javap` --
  ask that question of every feature you meet.
- The feature map is one-to-one: records to `data class`, sealed switch to
  `when`, builders to named arguments, virtual threads to coroutines, statics to
  top-level functions.
- `val` is a fixed reference, not an immutable object -- the same distinction
  Chapter 2 drew about `final`. The compiler now enforces the reference half.
- `==` means `.equals()` in Kotlin and `===` means identity, which is the
  opposite of Java's default and the single most dangerous thing to port by hand.
- The language decision belongs to the ecosystem, not the syntax: Android hands
  you Kotlin, a monolith hands you Java, and interop makes the choice per-module.

## Practice

- [ ] Build a Kotlin program that prints its own class-file major version, then
      compile the same source with and without `-jvm-target=21` and record both
      numbers. Explain in one sentence which one you would ship.
- [ ] Write `greet` with two default parameters in Kotlin, then list every method
      the JVM sees for it. Predict the names before you look.
- [ ] Take the `Spelling.java` program from this chapter and rewrite it in Kotlin
      using a `data class` for the visitor. Compile both and compare the output of
      `javap` on each.
- [ ] Write a Kotlin function that takes a `List<String>` and returns the number
      of entries, then call it from a Java `main`. Note the classpath entry Java
      needs and why it needs it.
- [ ] Deliberately write a `val` reassignment, a type mismatch and a call to a
      misspelled function. Record each diagnostic verbatim. This is the vocabulary
      you will read for the next month.

## Solutions

:::solution Exercise 1

```kotlin compile
fun main() {
    val bytes = Class.forName("MajorKt")
        .getResourceAsStream("/MajorKt.class")!!
        .use { it.readBytes() }
    val major = ((bytes[6].toInt() and 0xFF) shl 8) or (bytes[7].toInt() and 0xFF)
    println("major $major")
}
```

Compiled without the flag this prints 52; with `-jvm-target=21` it prints 65.
Ship the one that matches the rest of your build: a module producing Java 8 class
files inside a Java 21 project is a difference nobody notices until a library
refuses to load.

:::

:::solution Exercise 2

```kotlin run
@file:JvmName("DefaultsKt")

/**
 * Exercise 2's solution, as a program rather than a fragment: it declares three
 * defaulted parameters and then asks the JVM what the compiler made of them.
 *
 * The prediction is the exercise. Java needs an overload ladder to express this
 * -- one method per combination of supplied arguments -- and Kotlin emits exactly
 * one extra method, `greet$default`, which carries a bitmask saying which
 * arguments the caller actually passed. One synthetic method covers every
 * combination, which is why the ladder disappears.
 */
fun greet(name: String, greeting: String = "hello", punct: String = "!"): String =
    "$greeting, $name$punct"

fun main() {
    println(greet("Scout"))
    println(greet("Scout", "welcome back"))
    println(greet("Scout", punct = "?"))
    val generated = Class.forName("DefaultsKt").declaredMethods
        .map { it.name }
        .filter { it.startsWith("greet") }
        .sorted()
    println("methods the JVM sees: ${generated.joinToString(", ")}")
}
```

```text
hello, Scout!
welcome back, Scout!
hello, Scout?
methods the JVM sees: greet, greet$default
```

One extra method, and it carries a bitmask saying which arguments the caller
supplied -- so a single synthetic method covers every combination. That is why
Kotlin does not need Java's overload ladder, and it is also why the stack trace
from a defaulted call contains a frame you did not write.

:::

:::solution Exercise 3

The `data class` version generates `equals`, `hashCode`, `toString`, `copy` and
`component1`/`component2`, so `javap` lists roughly three times as many methods as
the Java version -- all of them the ones Chapter 16's record generated too. The
output of the two `main` methods is identical. The lesson is that the *surface*
grew while the behaviour did not; a data class is a record with a different
spelling, and the same warning applies: a generated `equals` compares every
component, which is right until one component is an array.

:::

:::solution Exercise 4

```kotlin run
@file:JvmName("SizesKt")

/**
 * Exercise 4's solution. Java reaches a top-level Kotlin function as a static
 * method on the class the file produces, so the name `SizesKt` below is the name
 * Java must write -- and `@file:JvmName` is what makes it stable.
 *
 * The Java side is three lines and needs one classpath entry:
 *
 *     System.out.println(SizesKt.size(List.of("a", "b", "c")));
 *     // javac -cp kotlin-stdlib.jar ...
 *
 * The stdlib is required on the *javac* classpath not because of `size` but
 * because Kotlin stamps `@kotlin.Metadata` on every class it emits. Without it,
 * javac cannot resolve the annotation, warns, and `-Werror` fails the build with
 * a message about `Metadata` that names neither Kotlin nor the fix.
 */
fun size(names: List<String>): Int = names.size

fun main() {
    println("size of three: " + size(listOf("a", "b", "c")))
    println("class Java calls: " + Class.forName("SizesKt").simpleName)
    println("static method: " + Class.forName("SizesKt")
        .getDeclaredMethod("size", List::class.java).name)
}
```

```text
size of three: 3
class Java calls: SizesKt
static method: size
```

The Java call is `SizesKt.size(list)`, and the classpath needs
`kotlin-stdlib.jar`. The reason is not the function -- it is that Kotlin stamps
`@kotlin.Metadata` on everything it emits. Without the stdlib on the *javac*
classpath, `javac` cannot resolve the annotation and warns; under `-Werror` that
warning fails the build with a message about `Metadata` that names neither Kotlin
nor the fix. This book's own harness hits exactly that, which is how it earned a
paragraph here.

:::

:::solution Exercise 5

The three diagnostics, quoted as `kotlinc` prints them:

- `error: 'val' cannot be reassigned.` -- names the keyword, not the variable.
- `error: initializer type mismatch: expected 'Int', actual 'String'.` -- states
  both types, which is more than javac's `incompatible types` usually gives you.
- `error: unresolved reference 'grete'.` -- and if the name is close to a real
  one, Kotlin adds a suggestion line under the caret.

The pattern to internalise: Kotlin's messages are *about the type*, and they
arrive with the expression quoted underneath. Read the caret line first; the
message is usually the second thing you need.

:::

:::note The last line of this module's promise

Every chapter of this book ends the same way: a verifier ran, the blocks behaved
as declared, and the book moved on. This chapter is no exception -- four blocks,
all machine-checked, two of them Kotlin. The Kotlin half of the gate is
`tools/verify_kotlin.py`, and it exists because the honest thing to do with a
promise is to extend it rather than to qualify it.

:::
