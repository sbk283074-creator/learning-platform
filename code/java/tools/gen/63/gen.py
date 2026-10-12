#!/usr/bin/env python3
"""Generate Chapter 63 -- Where Next: What to Read Afterwards, and Three Briefs.

This chapter is an appendix in the house taxonomy (its part title says "Where
Next"), so it is held to front matter, key takeaways and one verified block
rather than to the lesson template. The reading list and the three briefs are the
send-off the book always ended on; what is new is that the Kotlin module now sits
in front of them, so the shelf has somewhere to send a reader who has finished
both languages.
"""
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ktgen import KtGen  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent.parent / "chapters"

gen = KtGen(HERE, OUT,
            "63-where-next-what-to-read-afterwards-and-three-briefs-to-build.md")

BLOCKS = {
    "sendoff": gen.run("SendOff.kt"),
}

TEMPLATE = """---
chapter: 63
part: 13
title: Where Next — What to Read Afterwards, and Three Briefs to Build
summary: The book's send-off -- a reading list with a reason for every entry, and three build briefs that reuse the systems this book built while deliberately breaking one of its rules each, so the reader can feel what the rules were buying.
minutes: 45
tags: [reading-list, next-steps, careers, briefs, closing]
---

Sixty-three chapters ago the deal was: no example taught that has not been
compiled and run, and no idea taught that does not connect to the projects.
Quill, the command-line vault, taught the language as a tool. Bulletin, the web
service, taught it as engineering. Ironhold, the game, taught it as craft. The
JVM chapters taught what happens under all three. The Kotlin chapters taught the
second language on the same runtime. This chapter is the send-off, and it has one
job: to point at the next shelf honestly.

One last measurement before the shelf, because the module that just ended is
worth closing on its own terms:

@@sendoff@@

Major 65 is Java 21, and the class holding a top-level Kotlin function is a
subclass of `Object` like everything else. Nothing about the number, the
superclass or the runtime changed when the language did. That is the sentence to
carry out of this book: **you learned a platform, and two ways to speak to it.**

## What to read afterwards

Sixty-three chapters is a foundation, and the honest next step is a shelf, not
another course. The list below is short on purpose, and every entry earns its
place.

**On the language:**

- *Effective Java*, 3rd edition -- Joshua Bloch. Ninety items of the judgement
  this book could only gesture at. Read it *after* this book, because every item
  lands harder when the mechanism underneath is already yours. Item 17 ("minimize
  mutability") is Chapters 16 and 53; item 82 ("document thread safety") is
  Chapter 55's invisible queue, stated as law.
- *The Java Language Specification* and *The Java Virtual Machine Specification*
  -- free, online, and drier than the Sahara. You are ready for them now; Chapter
  49 already read half of the JVM spec for you, and the specification is where
  every "the Javadoc says" argument ends.
- *Kotlin in Action*, second edition -- Jemerov and Isakova. The book the Kotlin
  chapters were a fast pass over. Read it once you have a module to write, not
  before; the chapters on delegation and DSL construction are the ones a Java
  developer finds genuinely new.

**On concurrency:**

- *Java Concurrency in Practice* -- Goetz, Peierls, Bloch, Bowbeer, Holmes, Lea.
  Two decades old and still the book, because the Java Memory Model it explains
  is the one Chapter 31 introduced. The examples are Java 5; the correctness is
  eternal. Read it before you touch `synchronized` in production, and re-read
  Chapter 55's pinning section afterwards.
- The Kotlin coroutines documentation, read *after* Chapter 62. The vocabulary
  there -- scopes, supervisors, cancellation -- is the vocabulary of a structured
  system, and it will read as a restatement rather than a mystery.

**On algorithms:**

- *Algorithms*, 4th edition -- Sedgewick and Wayne. Written in Java, which makes
  it the natural sequel: its union-find, heaps and sorting chapters are this
  book's Part XI re-derived with the mathematics attached.
- *Introduction to Algorithms* (CLRS) -- the reference, not a reading. Own it;
  open it when a proof needs the full treatment; do not start with it.

**On the runtime:**

- The JDK's own source -- `src.zip` in every JDK install. You have read
  `HashMap`'s table through reflection (Chapter 57); now read the source, where
  the comments are better than most books. Start with
  `java.util.PriorityQueue`, which is Chapter 59's heap with twenty years of
  hardening.
- *Optimizing Java* -- Evans, Gough, Newland, if Part X left you hungry: GC
  mechanics, JIT behaviour and profiling at book length.

**On the web:**

- `dev.java` -- Oracle's learning portal, current and honest.
- The JEP index -- every feature this book taught as "Java 21" arrived as a JEP,
  and the index is how you learn what is coming in 22, 23, and the releases after
  this book is out of date. Virtual threads were JEP 444; pinning's removal was
  JEP 491; the index connects the chapters to the pipeline.

## Three briefs to build on

The reading list fills the head; these three briefs fill the portfolio. Each
reuses a system this book built, and each breaks one of this book's rules --
deliberately, because the rules had a purpose and you should feel its loss.

**1. Give Bulletin a real database.** Chapters 32-33 built a storage engine
behind the JDBC interfaces because the JDK ships no driver. Add SQLite (a single
jar), port the `Notes` port's adapter to it, and feel exactly what the offline
rule was protecting you from: a dependency that must resolve, a driver that must
load, and Chapter 53's boundary holding anyway -- because the port never changed,
only the adapter behind it. The diff should be one file and one build line.

**2. Port one Ironhold system to Kotlin, and measure the boundary.** Take the
collision resolution from Chapter 43 or the state machine from Chapter 45 and
port it honestly -- not translated, *ported*, using `data class`, `when` and
nullability where they fit. Chapter 62's rules apply: make the Java types it
crosses genuinely `public`, convert every platform type at the edge, and keep the
test harness from Chapter 19 running against both. The deliverable is a short
written answer to one question -- did the port introduce a null path the Java
version did not have?

**3. Measure something you did not build.** Take any running service you can
touch -- school project, work service, an open-source server -- and produce one
page of Chapter 54-grade evidence: allocation counts from JFR, GC counts from a
fixed heap, one heap delta, and one claim about a *case* named per Chapter 56's
rules. The deliverable is not the numbers; it is the habit -- a claim about cost
with its operation, case and n attached. Chapter 54's own Exercise 4 is the
cautionary tale: the numbers moved every time it ran, which is why its verdicts
are written as bands rather than counts.

## Key takeaways

- Kotlin is a JVM language: same class files as Chapter 49, same heap as Chapter
  50, same loaders as Chapter 51, and the same major version as `javac --release
  21` once the target matches.
- The feature map is one-to-one: records to `data class`, sealed switch to
  `when`, builders to named arguments, virtual threads to coroutines. Kotlin is a
  second spelling of what you own, not a second runtime.
- Nullability in the type system is Kotlin's one feature with no exact Java
  twin -- and it stops at the boundary, where Java's types arrive unchecked.
- The boundary is a contract with two ends, and the Java end is usually the one
  that has to move: a `public` Kotlin function may not expose a package-private
  Java type.
- The reading list is short on purpose: Bloch for judgement, JCiP for the memory
  model, Sedgewick for the mathematics, the specifications for the ground truth,
  the JDK source for the examples, the JEP index for what comes next.
- The next step is briefs, not courses: a real database behind an old port, a
  port of a system you know by heart with its null paths counted, and a
  measurement of something you did not build -- each one breaking a rule of this
  book on purpose, to feel what the rule was buying.
- Sixty-three chapters bought one habit above all: no example you did not run,
  no claim without its case, no number without its counter. Carry that across
  every language on the shelf.
- The rules in this book were not style. Every one of them was paid for by a
  defect that a gate caught, and the ones that mattered most are the ones that
  sounded pedantic.

:::note The last line of the harness

Every chapter of this book ends the same way: a verifier ran, the blocks behaved
as declared, and the book moved on. This chapter is no exception -- one block,
three lines, machine-checked, and checked by the Kotlin half of the gate as well
as the Java half. Whatever you build next, that is the standard to keep: the
claim and the check, together, or neither.

:::
"""

gen.write(TEMPLATE, BLOCKS)
