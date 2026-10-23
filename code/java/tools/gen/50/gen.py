"""Chapter 50 -- Garbage Collection and Memory in Practice.

Every claim in this chapter is a captured transcript. The demos are driven by
allocation churn rather than `System.gc()`, because a churn is something a program can
do and a full collection is something a program can only ask for -- and the one number
that is not reproducible (how many collections ran) is never printed.

The `text` fences are produced by `javagen.fence()` from captured stdout; the template
contains bare `@@name@@` markers and no hand-written transcripts, so every number a
reader sees came out of a run.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from javagen import Gen  # noqa: E402

CHAPTERS = HERE.parent.parent.parent / "chapters"
gen = Gen(HERE, CHAPTERS, "50-garbage-collection-and-memory-in-practice.md")

BLOCKS = {
    "core": gen.run_files(["Runner.java", "Churn.java", "Heap.java", "Reach.java",
                           "Queued.java", "Caches.java", "Pinned.java", "Exhaust.java"]),
    "heap": gen.sh("heap.sh", "run-project"),
    "flags": gen.sh("flags.sh"),
    "region": gen.sh("region.sh"),
    "scenario": gen.sh("scenario.sh", "run-project"),
    "stack": gen.sh("stack.sh"),
    "deep": gen.throw("Deep.java", "java.lang.StackOverflowError", 3),
    "weakint": gen.bad("WeakInt.java", "unexpected type", 5),
    "boxed": gen.run("Boxed.java"),
    "finalizer": gen.warn("Finalizer.java", "finalize() in Object has been deprecated", 3),
    "exhaust": gen.sh("exhaust.sh", "run-project"),
    "sol1": gen.run("Held.java"),
    "sol2": gen.run("Shared.java"),
    "sol3": gen.run("Phantom.java"),
    "sol4": gen.run("SelfKey.java"),
}

TEMPLATE = r"""---
chapter: 50
part: 8
title: Garbage Collection and Memory in Practice
summary: The heap ceiling is a number you choose or one you inherit; reachability is a graph whose roots include the static fields of classes you did not write; a weak reference reports the last collection rather than the present; a `WeakHashMap` holds keys weakly and values strongly; a mebibyte allocation is humongous, so a young collection never clears a weak reference to one; the stack is a second memory with its own limit; and an `OutOfMemoryError` handler has to release memory before it allocates any.
minutes: 80
tags: [memory, garbage-collection, weak-references, reference-queue, heap, stack, oom, g1]
---

Chapter 49 read the class file and found a contract where the source had been a
description. This chapter reads the other half of the runtime, and its subject is the one
thing no source file in this book has mentioned yet: **when memory comes back**.

Every earlier chapter treated an object as something that exists. Chapter 02 said a
reference is a name for an object. Chapter 11 said a type argument is erased and the
object is what is left. Chapter 34 said a `close` is a promise the runtime can check.
None of them said when an object stops existing, and the answer is not the one most people
carry around. Java has no destructor and no scope-based lifetime for objects: a local
variable going out of scope frees nothing. The rule is *reachability* -- an object is
collected when nothing that is itself alive can reach it -- and that is a statement about
a graph, whose roots are not all in your source.

The imprecision is expensive. "The variable went out of scope" leads to a leak you cannot
see. "I dropped the reference" leads to a cache that never shrinks. "I called
`System.gc()`" leads to a test that passes on your machine. And "the weak reference will
clear it" leads to a `WeakHashMap` whose values are its own keys, holding every entry
alive forever.

This chapter measures five things and then draws the line around them:

1. The heap ceiling is a number you choose -- and the default is one you inherited from
   the machine rather than from the program.
2. The collector is configured by flags whose values are derived from that ceiling, and
   one of them decides whether a large object is ever in the young generation at all.
3. Reachability is about paths from roots, and some of the roots belong to classes you did
   not write.
4. A reference has four strengths; the weak one is what a cache is built on, and the
   reason a weak cache still leaks.
5. There is a second kind of memory -- the stack -- with its own limit, its own error, and
   its own flag.

Nothing here is a diagram of the collector. The collector is allowed to change, and the
JDK's own documentation says so. What does not change is the observable rule: reachability
decides, collections happen when the runtime needs memory, and the only way to know what
happened is to measure it.

## The whole thing, running first

Eight files. `Runner` is the entry point and the only one with a `main`; the others exist
so that each section of this chapter can be run on its own, at its own heap size.

@@core@@

That is three experiments in one run, and the whole chapter is these three plus the things
that break them. The first banner compares a strongly held object with a dropped one
across the same churn, and reports `true`, `true` and `true`. The second asks a
`ReferenceQueue` whether it was told, and reports `true` and `true`. The third puts a
thousand entries into each of two maps and reports `1000` and `0`.

Every one of those lines is a fact about a graph. The rest of this chapter is about where
the edges come from -- and about the five places where the obvious reading of that graph
is wrong.

`Churn.churn` is the only thing in the file set that causes a collection, and it is worth
noticing what it does not do. It allocates 200,000 arrays of 16 KiB, dropping each as the
next is made -- about 3.1 GiB of allocation, which is more than any young generation can
hold, so the runtime has to collect. It never calls `System.gc()`. A churn is something a
program can do; a full collection is something a program can only ask for, and the
distinction matters twice in this chapter.

## The ceiling is a number you choose, or one you inherit

`-Xmx` names the maximum heap. Run one one-line program at three settings and the runtime
answers with three different ceilings.

@@heap@@

`-Xmx1g` gives `1073741824`, and that is 1024 mebibytes exactly. `g` means 2^30 here, not
10^9 -- worth saying out loud, because a "one gigabyte" heap that is 7.4% smaller than you
expected is a real bug in a capacity plan. `-Xmx256m` gives `268435456`. Both are
arithmetic on the number you typed, and both are the same on any machine.

The third group is the one to read twice. With no `-Xmx` at all the runtime reports
`4294967296` -- four gibibytes -- and that is a quarter of the physical memory of the
machine this was written on, which has 16 GiB. On a machine with 8 GiB it would report
two, and inside a container with a 512 MB limit it would be something else again. **The
default ceiling is a property of the machine, not of the program.** That is why a
performance test which does not pin `-Xmx` is not a test of your code, and why Chapter 38
spent a section on a `-Xmx4g` inside a 512 MB container: the flag is a promise the runtime
makes, and the container's limit is enforced from outside by a signal.

`Runtime` will tell you three things about the heap, and only one of them is stable:

| Method | What it means | Safe to assert on? |
| --- | --- | --- |
| `maxMemory()` | The ceiling `-Xmx` set, or the default | Yes -- it changes only when the ceiling does |
| `totalMemory()` | How much the runtime has committed from the OS | No -- it grows as the heap is used |
| `freeMemory()` | What is left inside that committed space | No -- every allocation moves it |

`Heap.report()` prints `maxMemory` and nothing else, deliberately. `freeMemory()` is the
one people reach for when they want to test "did this leak", and it is the one that cannot
answer: it moves when a collection happens, and a collection happens when the runtime
decides it should. A test that asserts on `freeMemory()` is a test of the collector's
mood.

## The collector is a flag, and the flags have defaults

The runtime will describe itself -- every flag it knows, with its final value, and in
braces where that value came from.

@@flags@@

The command is worth taking apart, because it is the one you will use again. `-version` is
there so the JVM prints its flags and exits: we are not starting a program, we are asking
the runtime to describe the one it would start. `2>/dev/null` drops the version line,
which goes to standard error. And the `awk` is not cosmetic -- `PrintFlagsFinal` pads the
name and the `=` out to a fixed column and then appends two `{...}` groups, so the raw
lines run past the width of a page. Keeping the first four fields keeps the type, the
name, the `=`, and the value, which is everything that is a fact.

Four of these numbers matter for the rest of the chapter.

`UseG1GC = true` is the collector this JDK picked. G1 is the default for a server-class
machine in JDK 21, which is a decision the runtime makes by looking at the machine -- one
more thing that is not a property of your program.

`MaxTenuringThreshold = 15` is how many young collections an object may survive before it
is promoted out of the young generation. Hold on to that number, because *which generation
an object is in* decides whether a given collection can even consider it -- and that is the
whole of the scenario below.

`SurvivorRatio = 8` describes the shape of the young generation: eden is eight times one
survivor space, so a young generation of ten parts is eight parts eden and one part in each
survivor. It is the ratio between where objects are born and where they wait to find out
whether they will be promoted.

`SoftRefLRUPolicyMSPerMB = 1000` is the interesting one, because it is a *time* rather
than a size: a soft reference is kept for roughly a thousand milliseconds for every free
mebibyte. Soft references are the fourth strength, and this flag is why they are not a
cache -- the policy is a guess about memory pressure, expressed in milliseconds, and no
cache wants a lifetime that depends on how much memory happens to be free.

And then there is the one flag above that is not a constant at all. Print it twice, at two
different heap sizes, and it answers with two different numbers.

@@region@@

The first line was run with `-Xmx256m` and the second with `-Xmx4g`, and the region size
changed because the heap did. G1 does not collect the heap as one space: it divides it into
a few thousand regions of a fixed size and collects a subset of them, and that size is
*derived* from the ceiling rather than chosen -- a mebibyte at 256m, two mebibytes at 4g.
This is not a tuning knob you are expected to set. It is a consequence of the number you
set in the previous section, and it is what the scenario later in this chapter turns on.

One caution while reading a flag table: it is a single table shared by every collector, and
a collector is free to ignore flags that do not describe it. A flag being printed is not
evidence that it is in effect. The flags above are the ones whose values you can watch
change when you change something else.

## Reachability is a graph, and the roots are not in your source

Back to the first banner of the opening transcript. `Reach.report()` builds one object and
keeps it in a local variable, builds a second and sets its variable to `null` before the
churn, and takes a `WeakReference` to each. Then it churns, and asks both references what
they now hold.

The first two lines are the whole idea in two booleans: the object a live local variable
points at is still there, and the object nothing points at has been cleared. The
difference is not in the references -- both are `WeakReference`. The difference is in who
else is holding the object.

The third line, `and the strong variable still is : true`, looks redundant, and it is the
most important line in the file. `held` is read again *after* the churn. Delete that line
and the program still compiles and still prints the first two lines -- and the first line
can become `false`, because a local variable that is never read again is not a root. The
runtime is entitled to consider `held` dead from the moment of its last use, and an object
that nothing reaches is collectable. The third line is not a check on the object; it is
what keeps the object alive long enough to be checked.

That is the precise statement, and it is worth writing down:

> An object is reachable if some path of references leads to it from a **root**. The roots
> are the stack frames of live threads -- including the locals those threads may still
> read -- the static fields of loaded classes, and a small set of things the runtime owns:
> the interned string table, the class objects themselves, JNI handles.

Notice what is not in that list: your local variable names, the block a variable was
declared in, the method that returned. Java has no "scope" for objects. It has a graph, and
the graph is walked from the roots.

There is a second thing to take from the second line, and it is the one that trips people
up in code review. `toDropped.get() == null` does not mean the object was freed at the
instant of the call. It means the object was found unreachable during some collection that
has already happened, and the reference was cleared then. `WeakReference.get()` is a report
about the *last* collection, not a measurement of the present. An object can be unreachable
and still present, and the reference will happily hand it back until a collection decides
otherwise.

And the order matters. `Reach` drops the object *before* the churn. An object that is still
reachable when a collection runs survives it, and an object that survives enough
collections is promoted to the old generation, where a young collection will not look at it
again. Reversing two lines in that file changes the answer -- and that is not a curiosity,
it is the mechanism behind the scenario later in this chapter.

:::pitfall The local variable that is not a root

A local variable keeps an object alive only while the thread might still read it. The
compiler and the runtime are both allowed to treat the last *use* of a local as the end of
its life, not the closing brace of the block it was declared in.

That means this:

```java
Object held = new Object();
WeakReference<Object> ref = new WeakReference<>(held);
churn();
System.out.println(ref.get() != null);
```

is a program whose last line is not guaranteed to print `true`. `held` is never read
again, so nothing requires the object to be alive, so a collection during `churn()` may
clear it. Add one more line -- `System.out.println(held != null);` -- and the object is
reachable again, because a line that reads the variable is a reason for it to exist.

The same trap appears in a `try` block whose `catch` is the only thing that uses a
variable, and in a loop whose last iteration's value is never read. It is invisible in the
source, and it is the reason a test that "usually passes" can be a test that depends on
the collector.

:::

## A queue is what makes cleanup possible

The second banner does what `Reach` did, with two changes: the reference is built with the
two-argument constructor `new WeakReference<>(payload, queue)`, and after the churn the
program asks the queue rather than the reference. It reports `cleared : true` and
`enqueued : true`.

```java
arrived = queue.remove(1000) == ref;
```

`remove` blocks until a reference arrives or the timeout expires, and it returns the
reference itself -- which is why the comparison is `== ref` rather than `!= null`. A `null`
return means the timeout expired. A non-`null` return that is not `ref` would mean some
*other* reference was enqueued. Comparing to `ref` collapses both of those into `false`,
which is exactly what the second line of the transcript is reporting.

Why a queue at all, when `get()` already answers the question? Because `get()` can only
tell you *whether* the object is gone, and only if you think to ask. A queue is an event:
it tells you *when*, and it hands you the reference so that you know *which* object went
away and what you had attached to it. That is the difference between polling and being
notified, and it is the foundation of every cleanup mechanism in the JDK that is not a
`finalize` method -- a `Cleaner` is a phantom reference, a queue, and a thread that drains
it.

One detail worth copying: `remove` throws `InterruptedException`, and the handler calls
`Thread.currentThread().interrupt()` rather than swallowing it. Restoring the interrupt
flag is the convention because it is the only way the information survives the catch.

## A cache is a leak with a nicer name

The third banner fills a `HashMap` and a `WeakHashMap` with a thousand entries each --
each map given its **own** key objects -- and then churns. The strong map still has `1000`
and the weak map has `0`.

The strong map's answer is not a bug; it is what a `HashMap` is. It holds its keys
strongly, so an entry can only leave by an explicit `remove`, and a cache that is never
pruned is a leak with a nicer name. The `WeakHashMap` holds its keys *weakly*, so when a
key becomes unreachable the entry becomes eligible for removal and is expunged -- lazily,
during a later map operation, not by the collector.

Two traps live in that paragraph, and both are exercises below.

The first is that the weak map is only as weak as the keys that reach it. Give both maps
the *same* key objects and the weak map reports `1000` too -- and the weak map is innocent,
because the strong map is holding the keys alive. This is not subtle once you have seen it,
and it is nearly invisible in a codebase where a cache is populated from a shared list.

The second is that the map holds its **values** strongly, whatever it does with its keys.
An entry whose value is its own key -- or whose value holds a reference to its own key --
can never be expunged, because the map reaches the key through the value.

:::pitfall The cache that holds its own keys

A `WeakHashMap` has one weak half and one strong half. The key is held through a weak
reference; the value is held strongly. So an entry whose value leads back to its key is
immortal, and the map grows forever while every line of it looks correct.

The usual form is not `map.put(key, key)`, which is obvious. It is:

```java
record Entry(String id, Object payload) {}
Map<Object, Entry> cache = new WeakHashMap<>();
```

where `Entry` does not mention the key at all -- and then someone adds a field, or the
payload holds a reference back to the entity the key came from, and the value now reaches
the key through a path nobody wrote down. The test to apply is not "does the value equal
the key" but "can the value *reach* the key". Those are different questions, and only the
second one is the one the collector asks.

:::

:::scenario The mebibyte a young collection never sees

Here is a weak reference that will not clear, and the reason is neither the reference nor
reachability. `Pinned` builds two payloads, drops both before the churn, and takes a weak
reference to each: one is 64 KiB, the other is a mebibyte. Then it churns 300,000 blocks --
about 4.6 GiB of allocation, several times any heap it will be run on. Then it does the
whole thing again on a heap sixty-four times larger.

Work out, before reading the transcript, whether the *size* of the payload can possibly
matter, and what the third line is for.

@@scenario@@

:::solution

1. **The two halves of the transcript are the same program on two heaps, and the answer
   does not move.** The 64 KiB payload is cleared in both; the mebibyte payload is not
   cleared in either. So this is not a heap-size question, and no amount of `-Xmx` fixes
   it.
2. **G1 does not allocate every object the same way.** It divides the heap into regions of
   a fixed size, and any object at or above **half a region** is *humongous*: it is
   allocated directly in the old generation, bypassing eden and the survivor spaces
   entirely. The previous section measured the region size -- a mebibyte at `-Xmx256m`, two
   mebibytes at `-Xmx4g` -- so half a region is 512 KiB or 1 MiB, and a one-mebibyte array
   is at or above that line in both cases. The 64 KiB array is below it in both cases, so
   it is born in eden like any other young object.
3. **A young collection only looks at the young generation.** The mebibyte payload is in
   the old generation from the moment it is allocated, so the collections the churn causes
   never examine it, and a weak reference to it is not cleared. Nothing about the reference
   changed and nothing about reachability changed; the collection that could answer the
   question simply has not run.
4. **`System.gc()` asks for a full collection, and a full collection does trace the old
   generation.** That is why the third line is `true`. The pair of lines is the distinction
   worth keeping: *the collector cannot reach it* and *the collector has not looked* are
   different states, and a weak reference cannot tell you which one you are in.
5. **The lesson for a cache is about time, not about strength.** A weak reference is a
   statement about reachability; it is not a promise about when memory comes back. An entry
   can sit in a weak map indefinitely because nothing has needed the memory yet, and a
   large entry can sit there longer than a small one -- the opposite of what "it will be
   collected when I stop using it" leads you to expect.
6. **And the general form of the trap is what this whole Part is about.** The source said
   "drop the reference and it goes". The runtime said "drop the reference, then wait for a
   collection that happens to look at the generation it is in". Both are true, and only the
   second one is a program.

:::

## The stack is the other memory

Heap is not the only memory a Java program uses, and `-Xmx` does not bound the other one.
Ask the runtime about the stack, and about how much of a stack trace it is willing to
print.

@@stack@@

`ThreadStackSize = 2048` is two mebibytes, and it is the default size of the stack of every
thread the program starts. It is set with `-Xss`, not `-Xmx`, and the two numbers are
unrelated: the heap is shared by the whole process and a stack belongs to one thread. This
default is also platform-dependent -- 2048 KiB on this platform, 1024 on Linux -- which is
the same lesson as the default heap ceiling in a different costume.

`MaxJavaStackTraceDepth = 1024` is not a memory setting at all. It is how many frames the
runtime will print. Remember it for the next transcript.

Here is what happens when the stack runs out:

@@deep@@

`Deep.depth` calls itself with no base case. It is the same shape of failure as
`OutOfMemoryError` -- a resource exhausted -- with three differences that matter.

The first is the error. `StackOverflowError` is an `Error`, not an `Exception`, and it is
thrown when a thread cannot push another frame. It is not about the heap and it is not
affected by `-Xmx`: a program with a 16 GiB heap and a two-mebibyte stack still dies at the
same depth. Catching it is legal and usually wrong, because by the time it is thrown the
stack is full and the handler needs stack to run.

The second is that the trace is a *cycle*. Every frame in it is `Deep.depth(Deep.java:8)`,
the same line over and over, and that is what unbounded recursion looks like when it is
printed -- a single frame repeated until something stops it.

The third is the one the previous transcript set up. The trace is 1025 lines: one exception
line and 1024 frames. That is not how deep the recursion went. That is
`MaxJavaStackTraceDepth`, which is 1024. The recursion went considerably deeper than the
trace can show, and the true depth is not printed here because it is not a fact a book can
print: the number of frames that fit in a stack depends on frame size, which depends on the
method's locals and on what the JIT decided to do with them. **The trace is capped, so its
length is not a measurement of the recursion.** This is the same trap as `freeMemory()` --
a number that is easy to read and does not mean what it appears to mean.

There is a capacity-planning consequence, and it is why this section is in a chapter about
memory. `-Xss` is *per thread*. A thousand threads at two mebibytes is two gibibytes of
stack, and none of it is counted against `-Xmx`. A thread pool that creates threads without
bound can exhaust a machine while the heap looks healthy and the heap profiler shows
nothing at all.

## A reference has to refer to something

`WeakReference` is a class, and its type parameter is a reference type. The compiler is not
subtle about it.

@@weakint@@

The message is `unexpected type`, and the two lines under the caret are the real content:
`required: reference`, `found: int`. There is no weaker reference to a primitive, and the
reason is not that it would be useless -- it is that a primitive local is not an object at
all. It lives in a slot in a frame, the collector does not manage it, and there is nothing
for a reference of any strength to point at.

What *is* legal is a reference to an array of primitives, because an array is an object even
when its elements are not. And the obvious workaround has a trap of its own.

@@boxed@@

The first line of that transcript is the trap. `WeakReference<Integer>` compiles, and
`new WeakReference<>(1)` autoboxes the `1` through `Integer.valueOf(1)` -- and
`Integer.valueOf` does not build a new object for every value. It returns a **cached**
instance for every value from -128 to 127 inclusive, and that cache is a static field of
`Integer`. A static field of a loaded class is a root. So the boxed `1` is reachable for as
long as `Integer` is loaded, and the weak reference to it is never cleared: the first line
is `true`, and it would be `true` after any number of collections.

`10_000` is outside the cache, so `Integer.valueOf(10_000)` builds a fresh object that
nothing else holds, and the reference clears. The third line shows the array of primitives
going the same way.

Put that beside the scenario and the two halves make one rule:

> A weak reference is a statement about the **object**, never about the reference. The
> reference can be as weak as you like, and the object can still be immortal, because
> something you did not write is holding it.

The cache inside `Integer` is the cheapest example. The string table, a static registry, a
framework's object pool, and a `ThreadLocal` that was never cleared are all the same shape.

## The finalizer that is being removed

For most of Java's life the answer to "how do I run code when an object is collected" was
`finalize`. Here is what the compiler says about it now.

@@finalizer@@

`[removal]` is a stronger word than `[deprecation]`: it means the method is on a path to
being deleted, not merely discouraged. The message is specific about the reason, too --
`finalize() in Object` -- because this is not a method you wrote badly. It is the mechanism
itself.

Three properties make a finalizer unusable for anything that has to be correct. It runs at
a moment you cannot choose, because it is the collector that decides when to run it. It
runs on a thread you do not own, so it cannot touch anything that is not thread-safe and
must not block. And an exception thrown from a finalizer is **swallowed**: the object is
still collected and the exception is discarded, so a finalizer cannot report that it
failed. A fourth property is only about cost -- an object with a non-trivial finalizer
cannot be collected in one pass. It is collected, then finalised, then collected again,
which is why finalizers were a performance problem long before they were a correctness one.

What replaced it, in order of preference: an explicit `close` in a `try`-with-resources,
which is Chapter 34 and is the only option that is deterministic; and a `Cleaner`, which is
a phantom reference plus a `ReferenceQueue` plus a thread that drains it -- the mechanism
from the queue section above, wrapped in a class. `finalize` is what you delete when you
find it.

## The heap, exhausted, and the handler that survives it

Everything so far has avoided filling the heap. Here is a program that does it on purpose,
on a heap small enough that it takes no time at all.

@@exhaust@@

`Exhaust` allocates one-mebibyte blocks into a list until the heap cannot satisfy one,
which at `-Xmx16m` takes a fraction of a second. The error is
`java.lang.OutOfMemoryError: Java heap space`, and the message is the useful half: `Java
heap space` means the heap, as opposed to the three other things that can run out --
metaspace, the code cache, and the native memory a direct buffer lives in.

`OutOfMemoryError` is an `Error`, and unlike most errors it is worth catching, provided the
handler can give memory back. This one can, and the order of its two statements is the
entire lesson:

```java
held.clear();
caught = e.getClass().getName() + ": " + e.getMessage();
```

The list is released **before** the message is built.

:::danger The handler that allocates while the heap is full

That ordering looks like a stylistic choice and it is not. It is a bug this chapter's own
demo had in its first draft.

The naive version formats the message first, and formatting a string allocates. On a heap
that has just refused an allocation, the handler's own allocation fails, and the second
`OutOfMemoryError` is thrown *out of the catch block*. The program does not print a caught
error. It dies with `Exception in thread "main" java.lang.OutOfMemoryError: Java heap
space`, which is exactly the output you would have got with no handler at all -- and worse,
the stack trace of the second error is built while the heap is still full.

The rule is: in an `OutOfMemoryError` handler, free first, then format. Nothing else in the
handler may allocate either -- no boxing, no `String.format`, no logging framework that
builds an event object.

:::

The second line of the transcript, `reusable : true`, is the assertion that the recovery
worked: after releasing the list, a fresh mebibyte allocation succeeds. That is the
difference between a handler that reports a failure and a handler that survives one.

And the honest limit. A handler can only recover from an allocation it can undo. If the
memory is held by a static collection the handler cannot reach, there is nothing to release
and the next allocation throws again. Which is why "catch the OOM and continue" is bad
advice in general and good advice in exactly one situation: the allocation that failed is
the one the handler is about to drop.

## Key takeaways

- `maxMemory()` is the ceiling and it is stable; `totalMemory()` and `freeMemory()`
  describe a moment and are not. Never assert on `freeMemory()`.
- `-Xmx1g` is 1073741824 bytes, because `g` is a power of two. A capacity plan written in
  decimal units is 7.4% wrong.
- With no `-Xmx`, the ceiling is a fraction of physical memory, so it is a property of the
  machine and not of the program. A performance test that does not pin it is not a test.
- Reachability is a path from a root, not the presence of a variable. Java has no
  scope-based lifetime for objects.
- The roots are the stack frames of live threads, the static fields of loaded classes, and
  a few things the runtime owns. Your local variable names are not among them.
- A local variable that is never read again is not a root. `Reach`'s third line exists to
  keep an object alive long enough to check it.
- `WeakReference.get()` reports the *last* collection. `null` means "it was cleared at some
  point", not "it is gone now", and a non-`null` answer does not mean it will stay.
- A `ReferenceQueue` turns "it has been collected" into an event you can wait for, and
  hands you the reference so that you know which object went. That is what `Cleaner` is
  built on.
- `WeakHashMap` holds keys weakly and values strongly. A value that reaches its own key
  makes the entry immortal, and the map is not at fault.
- Give a strong cache and a weak cache the same key objects and the weak cache reports the
  strong cache's lifetime. The weak map is innocent.
- An object that survives a collection is promoted, and a young collection will not
  consider it again. The order of "drop the reference" and "cause a collection" changes the
  answer.
- G1 allocates any object at or above half a region as *humongous*, directly in the old
  generation. A young collection never clears a weak reference to one; a full collection
  does.
- The region size is derived from the heap -- a mebibyte at `-Xmx256m`, two at `-Xmx4g` --
  so it is a consequence of your ceiling rather than a knob you set.
- A weak reference is a statement about the object, never about the reference. A boxed
  integer inside `Integer`'s -128..127 cache is immortal however weak the reference is.
- The stack is a separate resource: sized by `-Xss`, not `-Xmx`, and per thread. A thousand
  threads is a thousand stacks, and none of it appears in a heap profile.
- A stack trace is capped by `MaxJavaStackTraceDepth`, so its length is not the depth of
  the recursion. A number that is easy to read is not necessarily a measurement.
- `finalize` is deprecated for removal because it runs when you cannot choose, on a thread
  you do not own, and swallows its own exceptions. Prefer `close`; use `Cleaner` if you
  must.
- An `OutOfMemoryError` handler must release memory **before** it allocates any. Recovery
  is only possible for an allocation the handler can undo.

## Practice

- [ ] Write a program with a weak reference to an object that is still strongly held and a
  weak reference to an object dropped before any allocation, churn the heap, and report
  both. Explain why the first one needs a *read* of the strong variable after the churn to
  stay alive.
- [ ] `Caches` in the opening listing gives each map its own keys. Write the version where
  one key object is put into both maps, run it, and say which map is responsible for the
  entries that survive.
- [ ] `Queued` uses a `WeakReference` and a `ReferenceQueue`. Write the same experiment
  with a `PhantomReference`, and explain why `get()` can never return anything but `null`
  -- and why that is exactly what makes a phantom reference the right base for a `Cleaner`.
- [ ] A `WeakHashMap` whose values are its own keys never shrinks. Write a program with two
  maps, one whose values are unrelated strings and one whose values are the keys
  themselves, report both sizes, and explain why the second is a leak that looks like a
  cache.

## Solutions

:::solution Exercise 1

The object that is still held survives the churn, the object that was dropped before any
allocation is cleared, and two weak references to that one object are cleared together --
which is the point: the references are not cleared one at a time, and neither of them
"owns" the object. What decides is whether any strong path reaches it.

The read after the churn is what makes the first case stable. `live` is a local variable,
and a local is a root only while the thread might still read it. If the last use of `live`
is the line that builds the weak reference, then the object is unreachable from the moment
that line completes and a collection is entitled to clear the reference -- which is why
`Reach` prints the strong variable itself as its third line. Reversing the order of the drop
and the churn in this program changes the answer too: an object that is still reachable
when a collection runs survives it and is promoted, and a young collection will not look at
it again.

@@sol1@@

:::

:::solution Exercise 2

The weak map reports `1000`, and the weak map did nothing wrong. When one key object is put
into both maps, the strong map holds it strongly, so the key is reachable from a root -- a
static field or a live local, depending on where the map lives -- and a reachable key cannot
be expunged from a weak map. The weak map's own reference is still weak; there is simply
nothing for it to clear.

The second half of the program gives each map its own keys and the difference appears:
`1000` in the strong map and `0` in the weak one. So the lesson is not "`WeakHashMap` is
weaker than `HashMap`". It is that a weak cache is only as weak as whatever else is holding
its keys. In a real codebase that "whatever else" is usually a shared list of entities the
cache was populated from, and the symptom is a cache that grows and never shrinks while
every individual line looks correct.

@@sol2@@

:::

:::solution Exercise 3

`PhantomReference.get()` is overridden to return `null` always, and it does so by
construction rather than by timing. A phantom reference is the last of the four strengths:
by the time one is enqueued, the object has already been collected and its memory is about
to be reused. There is nothing left to hand back, so there is nothing to return.

That is exactly why it is the right base for a `Cleaner`. A `WeakReference` is cleared when
the object becomes unreachable, but `get()` can still return the object -- which means
cleanup code could accidentally resurrect it, or could run while the object is still
half-alive. A phantom reference makes resurrection impossible by construction, and the
queue is where the notification arrives. So the design is a phantom reference for the
guarantee, a queue for the event, and a thread that drains the queue to run the cleanup
action.

The transcript shows both halves of that: `get()` is `null` even before the churn, and
`enqueued` is `true` after it. The first is the guarantee and the second is the event.

@@sol3@@

:::

:::solution Exercise 4

The map whose values are unrelated strings empties; the map whose values are its own keys
does not. The reason is in the two halves of `WeakHashMap`'s data structure: the key is held
through a weak reference and the value is held strongly. When the value *is* the key, the
map reaches the key through the value, so the key is strongly reachable, so the weak
reference is never cleared, so the entry is never expunged. The entry is immortal and the
map grows forever.

This is the same shape as Exercise 2 with the roles moved. There, another map was holding
the keys; here, the cache is holding its own. It is harder to spot because it is entirely
inside the cache, and it is common in practice -- a cache of `Map<Key, Entry>` where `Entry`
has a field pointing back at its key is the usual form, and the field does not have to be
called `key` for the reference to exist.

The fix is to make the value not reach the key: store the key's data rather than the key, or
wrap the value so that it holds nothing that leads back. And the way to find it is to ask,
of every value in a weak map, "can this reach its own key?"

Note also that this demo was first written with both maps sharing their key objects, which
reproduced the Exercise 2 mistake and made the first line report `1000` as well. Two
experiments that each depend on what else is holding a key will contaminate each other when
they are run in the same program.

@@sol4@@

:::
"""

gen.write(TEMPLATE, BLOCKS)
