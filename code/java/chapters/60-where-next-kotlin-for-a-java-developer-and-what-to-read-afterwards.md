---
chapter: 60
part: 12
title: Where Next — Kotlin for a Java Developer, and What to Read Afterwards
summary: The book's last chapter closes two questions -- whether Kotlin is worth a Java developer's next month (it is, selectively: the features map one-to-one onto things you now own, and this chapter maps them, with the honesty that nothing Kotlin here was compiled, because kotlinc is not on this machine and this book claims nothing it did not run), and what to read after sixty chapters of measured Java -- a reading list with reasons, three build briefs that reuse the book's own systems, and one verified program showing the contract Kotlin code sees when it calls into the Java you have learned to write.
minutes: 60
tags: [kotlin, interop, reading-list, next-steps, careers, closing]
---

Sixty chapters ago the deal was: no example taught that has not been compiled
and run, and no idea taught that does not connect to the projects. Quill, the
command-line vault, taught the language as a tool. Bulletin, the web service,
taught it as engineering. Ironhold, the game, taught it as craft. The JVM
chapters taught what happens under all three. This chapter is the send-off,
and it has two jobs: to point at the next language fairly, and to point at the
next shelf honestly.

One disclosure before either. **Everything Kotlin-shaped in this chapter is
unverified** -- `kotlinc` is not installed on the machine this book was built
on, and the harness's rule has been the same since Chapter 1: nothing is
claimed as run that was not run. The Kotlin fragments below are shown as
*shapes to recognise*, not as tested code; the one program in this chapter
that the harness verified is a Java program. That is not a knock on Kotlin.
It is the book keeping its only promise.

## What Kotlin is, and when it earns a look

Kotlin is a JVM language -- it compiles to the same class files Chapter 49
read, runs on the same JVM Chapters 50 and 51 measured, and interoperates
with Java in both directions without a translation layer. It is JetBrains'
language, the default for Android, and a serious server-side option, most
famously behind Spring's second decade.

"When it earns a look" is the more useful sentence, because the answer is
*not* "always". Kotlin earns a look when you are starting something new in an
organisation that already runs Java -- the interop means the decision is
per-module, not per-company. It earns a look when null-safety-in-the-type-
system matches your failure history: if Chapter 13's `NullPointerException`s
were most of your incidents, Kotlin moves that class of bug to compile time.
It does *not* earn a look as an escape from Java-the-language if what you
actually want is escape from the JVM's memory model, GC pauses or
performance profile -- those are the runtime's, and Kotlin inherits every one
of them, which is exactly why Chapters 49–51 will still apply the day after
you switch.

## The features, mapped to what you already own

Every headline Kotlin feature has a Java counterpart you have already used.
The mapping is the fastest way to learn Kotlin: recognise, don't re-derive.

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

Two of those deserve more than a table row.

**Nullability in the type.** Kotlin's `String` and `String?` are different
types, and the compiler refuses to dereference the second without a check.
The Java equivalents have always been *conventions*: `Optional` (a wrapper
the caller can ignore at its own peril), annotations the compiler may not
check. This is the one Kotlin feature with no exact Java twin, and it is a
genuine improvement -- paid for in the syntax of every API that crosses the
boundary, where a `String?` from Kotlin becomes a `@Nullable String` Java
can freely violate. The boundary leaks in both directions; Chapter 53's
port discipline is the same skill applied to languages.

The shape to recognise, written as decoration rather than doctrine:

```kotlin
fun Badge?.titleOrDefault(fallback: String): String =
    this?.title ?: fallback        // the receiver itself is nullable
```

**Coroutines versus virtual threads.** Kotlin's coroutines solve the same
problem as Chapter 55's virtual threads -- millions of concurrent waiters on
a few carriers -- by moving the *syntax* into the language (`suspend`,
`await`) where Java moved the *runtime* into the JVM. The trade is honest
both ways: coroutines give the compiler visibility (and structured
concurrency as a first-class shape), virtual threads give plain Java code
the scaling for free. What does not change, and this is the sentence to
carry over: whichever you use, the semaphore still gates the database, the
queue still needs a bound, and the invisible queue of Chapter 55's pitfall
is still invisible.

```kotlin
suspend fun fetchAll(urls: List<Url>): List<Body> =
    coroutineScope { urls.map { async { fetch(it) } }.awaitAll() }
```

Everything else in the table is a *contraction*: Kotlin makes the shapes
shorter, not different. A `data class` generates what a record generates --
and if you want to see the machinery, `javap` on any of this book's records
shows the accessors, `equals`, `hashCode` and `toString` that Kotlin's
compiler writes in the same bytecode dialect. You are not learning a second
runtime. You are learning a second spelling.

## The contract Kotlin code sees

The verified program of this chapter is the Java side of the boundary: the
shapes your Java presents to a Kotlin caller. It is a record, a sealed
hierarchy, a static factory and an `Optional` -- everything in the table's
Java column, exercised in one file:

```java run
/**
 * The contract Kotlin code sees when it calls into your Java: records with
 * component accessors, sealed hierarchies it can match exhaustively, static
 * factories it calls like companion objects, and the Optional an API uses
 * where Kotlin's type system would use nullability.
 */
public class Contract {
    sealed interface Shape permits Circle, Square {}
    record Circle(double radius) implements Shape {}
    record Square(double side) implements Shape {}

    static Shape of(String spec) {
        return switch (spec) {
            case "circle" -> new Circle(1);
            case "square" -> new Square(2);
            default -> throw new IllegalArgumentException("unknown shape: " + spec);
        };
    }

    public static void main(String[] args) {
        Shape shape = of("circle");
        System.out.println("component access  : " + shape.getClass().getSimpleName()
                + " radius " + ((Circle) shape).radius());

        String kind = switch (shape) {
            case Circle c -> "round, r=" + c.radius();
            case Square s -> "square, s=" + s.side();
        };
        System.out.println("exhaustive match  : " + kind);

        System.out.println("permitted subtypes: " + Shape.class.getPermittedSubclasses().length);
        System.out.println("optional return   : " + java.util.Optional.<Shape>empty()
                .map(s -> s.getClass().getSimpleName()).orElse("absent"));
        System.out.println("static factory    : " + of("square").getClass().getSimpleName());
    }
}
```

```text
component access  : Circle radius 1.0
exhaustive match  : round, r=1.0
permitted subtypes: 2
optional return   : absent
static factory    : Square
```

Read that transcript as a Kotlin developer would. The record's
`radius()` is the property access Kotlin syntax expects. The sealed
hierarchy with its two permitted subtypes is what makes a Kotlin `when`
exhaustive -- the same exhaustiveness Chapter 52 sold to the compiler. The
static factory is a companion function from the other side of the fence.
The `Optional.empty()` is the honest flag: *this* API models absence with a
wrapper, and the Kotlin caller wraps or unwraps accordingly. Nothing here is
exotic. The Java you learned in sixty chapters is already the interop
surface.

## What Kotlin costs, and what Java costs

The costs are symmetric and worth stating plainly. Kotlin costs a second
syntax in your head -- small, but non-zero at 3 a.m. -- and a build
configuration that is Gradle-shaped even when the project is otherwise
simple. Java costs the null-safety gap and a generation of verbosity the
records and switches of Chapters 16 and 52 have already shrunk but not
closed. Neither language costs anything at runtime: same JVM, same GC, same
class file contract, same JIT decisions Chapter 54 measured.

The decision procedure that survives this chapter: **the ecosystem decides,
not the syntax.** Android hands you Kotlin. A legacy Spring monolith hands
you Java, and Kotlin one module at a time. A greenfield service with a
Kotlin-fluent team hands you Kotlin. A team that has just finished this book
hands you a Java developer who can *read* either -- which was the point of
the reading list's first entry, twenty chapters before it appeared.

## What to read afterwards

Sixty chapters is a foundation, and the honest next step is a shelf, not
another course. The list below is short on purpose, and every entry earns
its place:

**On the language:**

- *Effective Java*, 3rd edition -- Joshua Bloch. Ninety items of the
  judgement this book could only gesture at. Read it *after* this book,
  because every item lands harder when the mechanism underneath is already
  yours. Item 17 ("minimize mutability") is Chapters 16 and 53; item 82
  ("document thread safety") is Chapter 55's invisible queue, stated as law.
- *The Java Language Specification* and *The Java Virtual Machine
  Specification* -- free, online, and drier than the Sahara. You are ready
  for them now; Chapter 49 already read half of the JVM spec for you, and
  the specification is where every "the Javadoc says" argument ends.

**On concurrency:**

- *Java Concurrency in Practice* -- Goetz, Peierls, Bloch, Bowbeer, Holmes,
  Lea. Two decades old and still the book, because the Java Memory Model it
  explains is the one Chapter 31 introduced. The examples are Java 5; the
  correctness is eternal. Read it before you touch `synchronized` in
  production, and re-read Chapter 55's pinning section afterwards.

**On algorithms:**

- *Algorithms*, 4th edition -- Sedgewick and Wayne. Written in Java, which
  makes it the natural sequel: its union-find, heaps and sorting chapters
  are this book's Parts XI re-derived with the mathematics attached.
- *Introduction to Algorithms* (CLRS) -- the reference, not a reading. Own
  it; open it when a proof needs the full treatment; do not start with it.

**On the runtime:**

- The JDK's own source -- `src.zip` in every JDK install. You have read
  `HashMap`'s table through reflection (Chapter 57); now read the source,
  where the comments are better than most books. Start with
  `java.util.PriorityQueue`, which is Chapter 59's heap with twenty years of
  hardening.
- *Optimizing Java* -- Evans, Gough, Newland, if Part X left you hungry: GC
  mechanics, JIT behaviour and profiling at book length.

**On the web:**

- `dev.java` -- Oracle's learning portal, current and honest.
- The JEP index -- every feature this book taught as "Java 21" arrived as a
  JEP, and the index is how you learn what is coming in 22, 23, and the
  releases after this book is out of date. Virtual threads were JEP 444;
  pinning's removal was JEP 491; the index connects the chapters to the
  pipeline.

## Three briefs to build on

The reading list fills the head; these three briefs fill the portfolio. Each
reuses a system this book built, and each breaks one of this book's rules --
deliberately, because the rules had a purpose and you should feel its loss.

**1. Give Bulletin a real database.** Chapters 32–33 built a storage engine
behind the JDBC interfaces because the JDK ships no driver. Add SQLite (a
single jar), port the `Notes` port's adapter to it, and feel exactly what
the offline rule was protecting you from: a dependency that must resolve,
a driver that must load, and Chapter 53's boundary holding anyway -- because
the port never changed, only the adapter behind it. The diff should be one
file and one build line.

**2. Port one Ironhold system to Kotlin.** Take the collision resolution
from Chapter 43 or the state machine from Chapter 45 and port it honestly
-- not translated, *ported*, using `data class`, `when` and nullability
where they fit. The exercise measures the table above against a codebase
you know by heart: where Kotlin shortens the code, where it lengthens the
thought, and whether the port introduces a null path that the Java version
did not have. Keep the test harness from Chapter 19 running against both.

**3. Measure something you did not build.** Take any running service you can
touch -- school project, work service, an open-source server -- and produce
one page of Chapter 54-grade evidence: allocation counts from JFR, GC
counts from a fixed heap, one heap delta, and one claim about a *case*
named per Chapter 56's rules. The deliverable is not the numbers; it is
the habit -- a claim about cost with its operation, case and n attached.

## Key takeaways

- Kotlin is a JVM language: same class files as Chapter 49, same heap as
  Chapter 50, same loaders as Chapter 51. Switching languages does not
  switch runtimes, and everything in Part VIII still applies.
- The feature map is one-to-one: records to `data class`, sealed switch to
  `when`, builders to named arguments, virtual threads to coroutines.
  Kotlin is a second spelling of what you own, not a second runtime.
- Nullability in the type system is Kotlin's one feature with no exact Java
  twin -- and the boundary leaks in both directions, which is Chapter 53's
  port discipline applied to languages.
- Coroutines and virtual threads solve the same problem from opposite
  ends -- syntax versus runtime -- and neither removes the duty to bound
  the queue and gate the database.
- Nothing in this chapter's Kotlin was compiled, because `kotlinc` is not
  on this machine and this book claims nothing it did not run. The one
  verified program is the Java contract Kotlin callers see -- records,
  sealed hierarchies, static factories, `Optional` -- and it is already
  the interop surface.
- The language decision belongs to the ecosystem: Android hands you Kotlin,
  a Spring monolith hands you Java, interop makes the choice per-module.
- The reading list is short on purpose: Bloch for judgement, JCiP for the
  memory model, Sedgewick for the mathematics, the specifications for the
  ground truth, the JDK source for the examples, the JEP index for what
  comes next.
- The next step is briefs, not courses: a real database behind an old port,
  a port of a system you know by heart, and a measurement of something you
  did not build -- each one breaking a rule of this book on purpose, to
  feel what the rule was buying.
- Sixty chapters bought one habit above all: no example you did not run,
  no claim without its case, no number without its counter. Carry that
  across every language on the shelf.

:::note The last line of the harness

Every chapter of this book ends the same way: a verifier ran, the blocks
behaved as declared, and the book moved on. This chapter is no exception --
one block, five lines, machine-checked. Whatever you build next, that is the
standard to keep: the claim and the check, together, or neither.

:::
