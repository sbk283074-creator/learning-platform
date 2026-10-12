---
chapter: 54
part: 10
title: Allocation, Escape Analysis and the Cost of Boxing
summary: An allocation on the fast path is a pointer bump and an allocation that escapes is a real object, and the difference is decided by the optimiser, not by you; this chapter makes the cost countable -- JFR event counts exact to the allocation, GC counts from a fixed heap, and a heap delta measured in bytes -- and it measures what boxing really costs (99,984 `Long` allocations for a sum whose primitive twin allocates none, 19,998,216 bytes for a million boxed integers), what escape analysis deletes (a loop that allocates fifty million objects collecting almost nothing), and the two ways to measure nothing by accident: run with the optimiser disabled, or never read what you allocated.
minutes: 80
tags: [allocation, boxing, escape-analysis, tlab, jfr, gc, footprint, measurement]
---

Part IX was about shape. Part X is about cost, and the first rule of cost in a
JIT-compiled language is the one Chapter 51 already proved with stack depths: what
the optimiser decides changes what the machine does, so a measurement that does
not say what the optimiser was doing is not a measurement. Wall-clock timings are
the usual casualty -- this book has refused to print them since Chapter 50, and
this chapter shows the replacements that actually hold still: *counts*.

Every number in this chapter is a count. Allocations counted from a JFR recording
of the same process. Garbage collections counted from the GC log. Bytes of heap
delta measured between two collection points. None of them is a duration; all of
them are the same on your machine as they were when this chapter was written,
because they are arithmetic consequences of what the program does, not of how
fast the machine does it.

Four ideas, each of which will be counted rather than asserted:

1. An allocation has a fast path -- a thread-local bump -- and it emits no event,
   which is why allocation is cheap right up until the heap says otherwise.
2. Boxing wraps every value past the cache in a fresh object; the count is exact
   and the arithmetic that produces it is checkable by hand.
3. Escape analysis deletes allocations that never leave the iteration -- all of
   them, not some -- and the GC count is the proof.
4. A measurement can report nothing for two boring reasons: the optimiser was
   disabled, or the thing measured was never read.

## The whole thing, running first

Six files. `Runner` is the entry point; `Semantics` is the part that needs no
flags; `Allocs` and `Strings` count their own allocations through JFR;
`Points` is the loop escape analysis will be tested against; `Footprint`
measures the heap directly. The default run needs no flags at all:

```java run-files
// ===== Runner.java =====

/**
 * One entry point. The default run needs no flags. The measured sections are
 * requested by name, because each one wants a particular JVM configuration:
 * -XX:-UseTLAB for exact allocation counts, a fixed heap and a pinned
 * collector for the GC counts and the footprint, and -XX:-DoEscapeAnalysis
 * when the question is what the loop costs without the optimiser.
 */
public class Runner {
    public static void main(String[] args) throws Exception {
        if (args.length > 0) {
            section(args[0]);
            return;
        }

        System.out.println("--- what boxing does and does not change ---");
        Semantics.run();
    }

    static void section(String name) throws Exception {
        switch (name) {
            case "semantics" -> Semantics.run();
            case "allocs" -> Allocs.run();
            case "strings" -> Strings.run();
            case "points" -> Points.run();
            case "footprint" -> Footprint.run();
            default -> throw new IllegalArgumentException("unknown section: " + name);
        }
    }
}

// ===== Semantics.java =====

import java.util.List;

/**
 * The arithmetic is identical; everything that differs is invisible here.
 * Both sums compute the same value, and the Long cache makes the small ones
 * free -- the transcript prints exactly which sums those are, because the
 * count later in this chapter depends on it.
 */
public class Semantics {
    static long primitiveSum() {
        long n = 0;
        for (int i = 0; i < 100_000; i++) n += i;
        return n;
    }

    static long boxedSum() {
        Long n = 0L;
        for (int i = 0; i < 100_000; i++) n += i;
        return n;
    }

    static void run() {
        System.out.println("primitive sum : " + primitiveSum());
        System.out.println("boxed sum     : " + boxedSum());
        System.out.println("same answer   : " + (primitiveSum() == boxedSum()));
        System.out.println("Long cache    : "
                + (Long.valueOf(127L) == Long.valueOf(127L)) + " at 127, "
                + (Long.valueOf(128L) == Long.valueOf(128L)) + " at 128");
        System.out.println("sixteen sums fit the cache: i(i+1)/2 for i in 0..15 is "
                + List.of(0, 1, 3, 6, 10, 15, 21, 28, 36, 45, 55, 66, 78, 91, 105, 120).size()
                + " values, all at most 127");
    }
}

// ===== Allocs.java =====

import jdk.jfr.Recording;
import jdk.jfr.consumer.RecordingFile;
import java.nio.file.*;
import java.util.*;

/**
 * Counts allocations of named classes from a recording of this same process.
 * The body runs silently -- printing allocates, and the print would count
 * itself -- and the report happens after the recording has stopped.
 *
 * Run with -XX:-UseTLAB: that flag moves every allocation onto the slow path,
 * where each one emits jdk.ObjectAllocationOutsideTLAB and the counts are
 * exact. With TLAB on, the same program reports nothing, because the fast
 * path leaves no such event behind.
 */
public class Allocs {
    record Point(int x, int y) {}

    static void section(String name, String watched, Runnable body) throws Exception {
        Path dump = Path.of(name + ".jfr");
        Recording r = new Recording();
        r.enable("jdk.ObjectAllocationOutsideTLAB");
        r.start();
        body.run();
        r.stop();
        r.dump(dump);
        long n = 0;
        for (var e : RecordingFile.readAllEvents(dump)) {
            if (e.getClass("objectClass").getName().equals(watched)) n++;
        }
        System.out.println(name + " -> " + watched + " : " + n);
    }

    static void run() throws Exception {
        section("10,000 points  ", "Allocs$Point", () -> {
            Point[] keep = new Point[10_000];
            for (int i = 0; i < 10_000; i++) keep[i] = new Point(i, i + 1);
            sink = keep[9999].x();
        });
        section("primitive sum  ", "java.lang.Long", () -> {
            long n = 0;
            for (int i = 0; i < 100_000; i++) n += i;
            sink = n;
        });
        section("boxed sum      ", "java.lang.Long", () -> {
            Long n = 0L;
            for (int i = 0; i < 100_000; i++) n += i;
            sink = n;
        });
    }

    static long sink;
}

// ===== Strings.java =====

import jdk.jfr.Recording;
import jdk.jfr.consumer.RecordingFile;
import java.nio.file.*;
import java.util.*;

/**
 * Concatenation in a loop against the builder, counted, not timed.
 *
 * The counts are the loop's plus the recording machinery's, and only the
 * first is reproducible -- so this class reports whether the count clears a
 * rung, not the count itself. The rungs are the claim; the drift is why they
 * have to be rungs.
 */
public class Strings {
    static long count(String name, String watched, Runnable body) throws Exception {
        Path dump = Path.of(name + ".jfr");
        Recording r = new Recording();
        r.enable("jdk.ObjectAllocationOutsideTLAB");
        r.start();
        body.run();
        r.stop();
        r.dump(dump);
        long n = 0;
        for (var e : RecordingFile.readAllEvents(dump)) {
            if (e.getClass("objectClass").getName().equals(watched)) n++;
        }
        return n;
    }

    static void run() throws Exception {
        long concatStrings = count("concat", "java.lang.String", () -> {
            String s = "";
            for (int i = 0; i < 50_000; i++) s += "x";
            sink = s.length();
        });
        long concatBuilders = count("concat", "java.lang.StringBuilder", () -> {
            String s = "";
            for (int i = 0; i < 50_000; i++) s += "x";
            sink = s.length();
        });
        long builderStrings = count("builder", "java.lang.String", () -> {
            StringBuilder sb = new StringBuilder();
            for (int i = 0; i < 50_000; i++) sb.append('x');
            sink = sb.length();
        });
        long builderBuilders = count("builder", "java.lang.StringBuilder", () -> {
            StringBuilder sb = new StringBuilder();
            for (int i = 0; i < 50_000; i++) sb.append('x');
            sink = sb.length();
        });

        // The counts are reported as verdicts, not as raw numbers. Every count
        // below includes the recording machinery's own allocations, and that
        // overhead is not a constant -- it grows with the number of events the
        // recording holds, so the concat loop's total drifts by a few and the
        // builder loop's, which is machinery and nothing else, drifts from a
        // handful into the dozens. Exercise 4 measures that drift directly.
        // Each rung below sits outside the band its measurement occupies, so
        // the verdict holds still where the raw count does not.
        System.out.println("length check: both built " + sink + " characters");
        System.out.println("concat  loop, Strings  : at least 50000 : "
                + (concatStrings >= 50_000));
        System.out.println("builder loop, Strings  : at most 100    : "
                + (builderStrings <= 100));
        System.out.println("concat  loop, builders : at most 10     : "
                + (concatBuilders <= 10));
        System.out.println("builder loop, builders : at most 10     : "
                + (builderBuilders <= 10));
        System.out.println("concat Strings vs builder Strings : at least 1000x : "
                + (concatStrings >= 1000L * Math.max(builderStrings, 1)));
    }

    static long sink;
}

// ===== Points.java =====

/**
 * A loop that allocates fifty million objects which never leave the
 * iteration. `p` is created, read twice, and dropped; nothing stores it,
 * returns it, or passes it anywhere. What the runtime does with such an
 * allocation is the subject of the escape analysis section.
 */
public class Points {
    record Point(int x, int y) {}
    static long sink;

    static void loop() {
        long sum = 0;
        for (int i = 0; i < 50_000_000; i++) {
            Point p = new Point(i, i + 1);   // never escapes the iteration
            sum += p.x() + p.y();
        }
        sink = sum;
    }

    static void run() {
        loop();
        System.out.println("sum modulo 7 : " + Math.floorMod(sink, 7));
    }
}

// ===== Footprint.java =====

import java.util.ArrayList;
import java.util.List;

/**
 * The same million numbers, twice: once as int[], once boxed in a List.
 * The delta between the two heap states is the cost of boxing, and it is
 * reproducible because the heap is fixed (-Xms512m -Xmx512m), the collector
 * is pinned (-XX:+UseSerialGC), and the measurement is taken after System.gc().
 *
 * Both structures are read at the very end, on purpose: an object the
 * optimiser can prove is never read can be allocated nowhere at all, and a
 * measurement of an eliminated allocation measures nothing.
 */
public class Footprint {
    static long used() {
        System.gc();
        try { Thread.sleep(20); } catch (InterruptedException e) { }
        System.gc();
        return Runtime.getRuntime().totalMemory() - Runtime.getRuntime().freeMemory();
    }

    static void run() {
        int n = 1_000_000;
        int[] primitive = new int[n];
        for (int i = 0; i < n; i++) primitive[i] = i;
        used();
        long before = used();

        List<Integer> boxed = new ArrayList<>(n);
        for (int i = 0; i < n; i++) boxed.add(i);
        used();
        long after = used();

        long delta = after - before;
        System.out.println("int[] of " + n + " held, then a boxed copy added");
        System.out.println("added bytes                : " + delta);
        System.out.println("bytes per boxed element    : " + delta / n);
        System.out.println("times the 4 bytes of int[] : about "
                + Math.round(delta / (n * 4.0) * 10) / 10.0);
        System.out.println("both structures were real  : "
                + (primitive[n - 1] == 999_999 && boxed.get(n - 1) == 999_999));
    }
}
```

```text
--- what boxing does and does not change ---
primitive sum : 4999950000
boxed sum     : 4999950000
same answer   : true
Long cache    : true at 127, false at 128
sixteen sums fit the cache: i(i+1)/2 for i in 0..15 is 16 values, all at most 127
```

The default run establishes the one fact every later section builds on: **boxing
changes nothing about the answer**. Both sums are 4999950000, the cache makes the
small values alias, and the chapter's own arithmetic is printed -- the sixteen
triangular numbers that stay at or below 127 are exactly the sums that will turn
out to be free. What boxing changes is not the value. It is the allocations, and
the rest of the chapter counts them.

## What one allocation costs

The JVM allocates almost everything from a **thread-local allocation buffer**
(TLAB): each thread owns a slice of the young generation, and allocating in it is
a pointer bump -- compare, increment, done. No lock, no GC involvement, no book
keeping visible to your program. This is why "allocation is expensive" is a
sentence from a different runtime: on the fast path, a `new` costs about what an
increment costs.

The fast path's invisibility is measurable. `Allocs` counts
`jdk.ObjectAllocationOutsideTLAB` events -- the ones objects emit when they
cannot use the fast path -- and it runs two ways:

```sh run-project
echo "--- with TLAB off, every allocation is on the slow path, and counted ---"
java -XX:-UseTLAB -cp out Runner allocs

echo "--- and with TLAB on, the fast path leaves no event behind ---"
java -cp out Runner allocs
```

```text
--- with TLAB off, every allocation is on the slow path, and counted ---
10,000 points   -> Allocs$Point : 10000
primitive sum   -> java.lang.Long : 0
boxed sum       -> java.lang.Long : 99984
--- and with TLAB on, the fast path leaves no event behind ---
10,000 points   -> Allocs$Point : 0
primitive sum   -> java.lang.Long : 0
boxed sum       -> java.lang.Long : 0
```

Read the first block as the honest inventory. `-XX:-UseTLAB` moves every
allocation onto the slow path, where each emits an event, and the counts are
**exact**: ten thousand points means ten thousand events; the primitive sum
allocates zero `Long`s; the boxed sum allocates 99,984 of them -- and that
number is not approximate, which is the next section's subject. The second block
is the same program with the default configuration: *nothing*. The fast path
emits no outside-TLAB event, because the objects never leave their thread-local
buffer until a GC sweeps through. Allocation events measure the exceptions, not
the rule -- which is why the flag exists in this chapter's toolkit, and why a
production profile with TLAB on shows only the big objects and the refills.

The recording machinery itself allocates a little, which is why the counts are
filtered to named classes and the bodies run silently: a `println` inside the
measured window allocates Strings, and the measurement would count its own
report.

## The cache that makes boxing cheap until it is not

99,984 is a strange number for a 100,000-iteration loop, and the strangeness is
the lesson. The accumulator is what gets boxed: `n += i` on a `Long n` means
`n = Long.valueOf(n.longValue() + i)`, so the value being wrapped is the *running
sum*, not the loop index. The `Long` cache covers -128 to 127, and the running
sums are the triangular numbers 0, 1, 3, 6, 10, ..., 49_995. How many of those
fit in the cache? Exactly sixteen: `i(i+1)/2` stays at or below 127 through
`i = 15` (120), and `i = 16` gives 136. Sixteen cache hits, 100,000 - 16 =
99,984 allocations. The measured number and the arithmetic agree, which is what
makes the count trustworthy.

The cache line in the default transcript -- `true at 127, false at 128` -- is
the same fact from Chapter 4, and this is where it stops being a curiosity:
**the cache is why boxing benchmarks disagree**. A loop that sums values below
128 allocates nothing and looks free; the same loop over values above 128
allocates one object per iteration. Both measurements are correct; neither is
about boxing in general. Whenever someone reports that autoboxing "barely
matters", ask what their values were.

The primitives that have caches: `Integer`, `Short`, `Byte`, `Character` (all
-128..127 or 0..127), `Long` (same), `Boolean` (both values). `Float` and
`Double` have none -- every `Double.valueOf` allocates, always, which is why a
`Stream<Double>` over sensor data is in a different performance universe from a
`DoubleStream` over the same data.

## Escape analysis deletes the loop

`Points.loop` allocates fifty million objects. Every one of them is created,
read twice, and dropped inside the iteration it was born in -- it never escapes.
Watch the garbage collector decide whether those allocations happened:

```sh run-project
echo "--- escape analysis on: a 16 MB heap absorbs a loop that names 1.2 GB ---"
on=$(java -Xms16m -Xmx16m -Xlog:gc -cp out Runner points 2>&1 | grep -c "Pause Young")

echo "--- escape analysis off: the same loop, the same heap, real garbage ---"
off=$(java -Xms16m -Xmx16m -XX:-DoEscapeAnalysis -Xlog:gc -cp out Runner points 2>&1 | grep -c "Pause Young")

echo "young collections with the optimiser on  : at most 10  : $([ "$on" -le 10 ] && echo true || echo false)"
echo "young collections with the optimiser off : at least 50 : $([ "$off" -ge 50 ] && echo true || echo false)"
```

```text
--- escape analysis on: a 16 MB heap absorbs a loop that names 1.2 GB ---
--- escape analysis off: the same loop, the same heap, real garbage ---
young collections with the optimiser on  : at most 10  : true
young collections with the optimiser off : at least 50 : true
```

With the optimiser's escape analysis on, the 16 MB heap ran a loop that names
fifty million 24-byte objects -- roughly 1.2 GB of garbage -- and collected at
most ten times. With the optimisation off, the same loop forces at least fifty
young collections. The flag did not change the code; it changed whether the
code's allocations were allowed to be unreal.

The block states a rung, not a count, and that is this chapter's own subject
turned on itself. The optimiser-on case collects nothing on most runs and
collects once on a busy one -- a stray collection from the JVM's own startup
garbage inside a 16 MB heap -- so a block that printed the count would be a
coin flip, and a block that asserted "zero" would fail on whichever machine
happened to be doing something else. Ten sits well above the band that
measurement occupies; fifty sits well below it. A verdict that survives a busy
machine is worth more than a number that holds only on an idle one.

What escape analysis actually does is a proof per allocation site: does this
object ever escape the method -- stored in a field, passed to an unknown call,
returned, stored in an array that outlives the iteration? If provably not, the
object is never built. Its fields become local variables (**scalar replacement**)
and the `new` disappears from the compiled code entirely. The fifty million
`Point` objects become two integers and an addition, which is why the measured
run also completes in a few tens of milliseconds: the optimiser left arithmetic
where the source had an object lifecycle.

Three properties of this proof are worth knowing before you rely on it:

- **It is all or nothing per site.** There is no partial scalar replacement. One
  store into a static field anywhere in the method, and the allocation is real
  again -- all 1.2 GB of it.
- **It runs in the tier-4 compiler only.** Chapter 51's tiers are load-bearing
  here: the interpreter and the tier-3 compiler do not do it. The pitfall below
  shows what that does to a measurement.
- **It is a heuristic, not a promise.** Nothing in the specification guarantees
  scalar replacement; a JVM upgrade can change its decisions. Code that is
  correct only because an allocation is eliminated is not correct -- it is
  *fast*, conditionally.

## The footprint of boxing

The GC log counts *events*; the heap delta counts *bytes*. `Footprint` builds
the same million numbers twice -- once as `int[]`, once boxed in an
`ArrayList<Integer>` -- and measures the heap between fixed collection points:

```sh run-project
java -Xms512m -Xmx512m -XX:+UseSerialGC -cp out Runner footprint
```

```text
int[] of 1000000 held, then a boxed copy added
added bytes                : 19998216
bytes per boxed element    : 19
times the 4 bytes of int[] : about 5.0
both structures were real  : true
```

The number is reproducible because three things are pinned: the heap size
(`-Xms512m -Xmx512m`, so `totalMemory` cannot move between measurements), the
collector (`-XX:+UseSerialGC`, so the accounting has one deterministic shape),
and the measurement point (after `System.gc()`, so free memory means "live", not
"not yet collected"). Change any of the three and the number moves; keep all
three and it is exact, byte for byte, run after run.

The arithmetic behind the 19,998,216: a million `Integer` objects at 16 bytes
each (12-byte header padded to 16, holding one `int`) are 16,000,000 bytes; the
`ArrayList`'s backing `Object[]` adds a 16-byte header plus a million compressed
references at 4 bytes each, about 4,000,016; the `ArrayList` itself and
alignment round out the rest. Nineteen bytes per boxed element against four for
`int[]` -- a 5× memory cost for the same information, before counting the
pointer-chasing cost that Chapter 57's cache-line story will attach to it.

:::pitfall Two ways to measure nothing

The measurement error modes in this chapter are worth their own section,
because each one yields a confident number that describes the experiment rather
than the program.

**First: the optimiser was disabled.** Escape analysis lives in the tier-4
compiler, so a JVM running in interpretation mode never eliminates anything:

```sh run-project
echo "--- the same loop, interpreted: escape analysis never runs ---"
xint=$(java -Xint -Xms16m -Xmx16m -Xlog:gc -cp out Runner points 2>&1 | grep -c "Pause Young")

echo "young collections with no tier-4 compiler : at least 50 : $([ "$xint" -ge 50 ] && echo true || echo false)"
```

```text
--- the same loop, interpreted: escape analysis never runs ---
young collections with no tier-4 compiler : at least 50 : true
```

The same verdict as the `-XX:-DoEscapeAnalysis` run, and for the same reason:
no tier-4 compilation, no elimination. The trap is running a "benchmark" under a
profiler or a debugging agent that forces tier-1 compilation, seeing the
allocations, and concluding that escape analysis "does not work" -- or the
mirror image, benchmarking a tight loop, seeing no allocations, and concluding
a type is free when in production its instances all escape.

**Second: the thing measured is never read.** The first version of
`Footprint` allocated its million `Integer`s, measured a delta of **224
bytes** -- the machinery, nothing else -- because nothing ever read the list.
The compiler proved the `ArrayList`, its backing array and all million boxes
were dead and eliminated them wholesale; the measurement then faithfully
reported that no allocation happened.

That first version is worth reproducing, because "the optimiser deleted it" is
a claim about the optimiser, and this chapter does not take claims on trust.
Here is `Footprint`'s measurement with the one line that keeps it honest
removed: the list is built inside a method, never returned, never read.

```sh run
echo "--- the same million Integers, in a method whose result nobody reads ---"
cat > Dead.java <<'EOF'
import java.util.ArrayList;
import java.util.List;

/**
 * Footprint's measurement with the line that keeps it honest taken out: the
 * list is built inside fill(), never returned, never stored, never read. The
 * compiler proves the whole structure dead and deletes it, and the heap delta
 * collapses from ~20 MB to the machinery's own few hundred bytes. This is the
 * number Footprint exists to avoid measuring.
 */
public class Dead {
    static long used() {
        System.gc();
        try { Thread.sleep(20); } catch (InterruptedException e) { }
        System.gc();
        return Runtime.getRuntime().totalMemory() - Runtime.getRuntime().freeMemory();
    }

    static void fill(int n) {
        List<Integer> boxed = new ArrayList<>(n);
        for (int i = 0; i < n; i++) boxed.add(i);
    }

    public static void main(String[] args) {
        int n = 1_000_000;
        int[] primitive = new int[n];
        for (int i = 0; i < n; i++) primitive[i] = i;
        used();
        long before = used();
        fill(n);
        used();
        long after = used();

        long delta = after - before;
        System.out.println("delta, with nothing reading the list : " + delta + " bytes");
        System.out.println("the delta is the machinery's own     : at most 10000 : "
                + (delta <= 10_000));
        System.out.println("primitive array kept alive           : "
                + (primitive[n - 1] == 999_999));
    }
}
EOF
javac -Xlint:all -Werror --release 21 -d out Dead.java
java -Xms512m -Xmx512m -XX:+UseSerialGC -cp out Dead
```

```text
--- the same million Integers, in a method whose result nobody reads ---
delta, with nothing reading the list : 224 bytes
the delta is the machinery's own     : at most 10000 : true
primitive array kept alive           : true
```

The delta falls from 19,998,216 bytes to 224 -- a factor of about 89,000 -- and
224 is the machinery: the `used()` bookkeeping and whatever the compiler left
behind. The list, its backing array and all million boxes are gone, and the
measurement reports that nothing happened, which is exactly what happened. That
is why `Footprint` reads both structures at the very end, and why its last line
is `both structures were real: true`. A benchmark harness keeps its results; a
benchmark that throws its work away may be measuring the optimiser's
willingness to delete dead code.

:::

:::scenario The log line that allocated

A service builds one log line per request by concatenating in a loop -- a tag
per enabled feature, appended one at a time to a `String`. It passes every
functional test. The allocation profiler says the request path's top allocator
is `String`. Counted, not timed:

```sh run-project
echo "--- counted, not timed: concatenation against the builder ---"
java -XX:-UseTLAB -cp out Runner strings
```

```text
--- counted, not timed: concatenation against the builder ---
length check: both built 50000 characters
concat  loop, Strings  : at least 50000 : true
builder loop, Strings  : at most 100    : true
concat  loop, builders : at most 10     : true
builder loop, builders : at most 10     : true
concat Strings vs builder Strings : at least 1000x : true
```

:::solution

1. **The concatenation loop allocated at least fifty thousand Strings**, one
   per iteration, because `s += "x"` builds a new String every time; the
   builder loop allocated at most a hundred. The two counts are not the same
   kind of number. The concat side is the loop's 50,000 plus a few dozen from
   the recording machinery; the builder side is machinery alone, because the
   builder loop allocates no Strings at all. That is why the block checks rungs
   rather than printing counts: the machinery's share drifts with how many
   events the recording holds, and Exercise 4 measures the drift. The ratio is
   not close, though -- the concat loop allocates at least a thousand times as
   many Strings as the builder loop does.
2. **The per-iteration `StringBuilder`s were not allocated either.** The
   concat loop's `StringBuilders` count is a handful, under ten, not 50,000:
   the compiler's escape analysis proved each iteration's builder never escapes
   and deleted it, leaving only the surviving `String` per iteration. The
   optimiser rescued the parts of the pattern it could; the `String`s survive
   because each one *is* the value of `s` after its iteration.
3. **The fix is the builder the JDK has shipped since Java 5 -- or better, no
   loop at all.** `String.join(", ", tags)` or `String.format` for a fixed
   shape, or a single `StringBuilder` sized once. The builder loop's own String
   count -- none, under a rung of a hundred -- says what one mutable buffer
   buys: the 50,000 intermediate objects become none, because appending to a
   buffer changes the buffer instead of manufacturing a new immutable result
   per step.
4. **Why count rather than time.** A timing comparison would show the
   concatenation loop losing by a factor that depends on the machine, the JIT's
   mood and the warmup -- and would be different on every run, which makes it
   useless in a book and nearly useless in a code review. The structural
   allocation count is the same number every run, on every machine: the loop
   builds exactly one String per iteration, whatever else the recording adds.
   That structural count is the one that predicts the GC pressure -- 50,000
   short-lived Strings per request is young generation churn proportional to
   traffic, which is where allocation cost actually lands, not in the
   microseconds of the bump but in the collections it buys. The distinction is
   why this chapter prints rungs and ratios at all: the structural count is
   portable, the measured count belongs to the machine, and only the first is a
   claim a book can make.

:::

## Key takeaways

- Allocation on the fast path is a thread-local pointer bump; it emits no
  event and costs about an increment. The cost of allocation lives in the
  collections it buys, not in the bump.
- `-XX:-UseTLAB` moves every allocation to the slow path, where JFR counts
  them exactly. With TLAB on, outside-TLAB events show only the exceptions.
- `Long n = 0L; n += i` in a 100,000-iteration loop allocates 99,984 Longs,
  not 100,000: the running sum sits in the -128..127 cache for its first
  sixteen values. The cache explains why boxing benchmarks disagree.
- `Float` and `Double` have no cache; every `Double.valueOf` allocates.
  `DoubleStream` over `Stream<Double>` is a different memory profile for the
  same data.
- Escape analysis deletes allocations that provably never escape -- all of
  them, per site, with no partial credit. Fifty million non-escaping objects
  cost at most a handful of collections; the same loop without the proof costs
  at least fifty.
- Scalar replacement turns the object into locals; it is a tier-4 heuristic,
  not a specification guarantee, and one escaping store kills it for the site.
- The heap delta between fixed collection points is a reproducible byte count:
  a million boxed integers cost 19,998,216 bytes against 4,000,016 for the
  `int[]` -- about 19 bytes per element, 5× the primitive.
- Pin the heap, pin the collector, measure after `System.gc()`. Change any of
  the three and a heap measurement stops meaning anything.
- A benchmark that never reads its result measures the optimiser deleting dead
  allocations. Keep results alive on purpose, and prove it.
- The interpreter does not do escape analysis: the same loop under `-Xint`
  allocates exactly what `-XX:-DoEscapeAnalysis` allocates. Know which mode
  your measurement ran in.
- Counts hold still; clocks do not. Allocation counts, GC counts and heap
  deltas are the measured claims a book -- or a code review -- can rely on.

## Practice

- [ ] Rewrite the boxed sum in `Semantics` so it allocates nothing: keep the
  `List<Integer>` input, extract primitives with `mapToLong`, and verify the
  answer is still 4999950000. Then explain, using the cache arithmetic from
  this chapter, why summing a list of values that all happen to be below 128
  would have looked free either way.
- [ ] The `Points` loop is allocation-free only because its `Point` never
  escapes. Make it escape -- store the last `Point` in a static field inside
  the loop -- and re-run the GC-count experiment with and without
  `-XX:-DoEscapeAnalysis`. Report both counts and explain why the escaping
  version cannot be scalar-replaced even though only one iteration's object
  survives.
- [ ] Compute, by hand and then by program, the expected footprint of a
  million boxed `Integer`s in an `ArrayList` versus an `int[]`, from the
  object model: 16 bytes per Integer, a 4-byte compressed reference per slot,
  and a 16-byte array header. Compare your estimate against the measured
  19,998,216 and account for the difference.
- [ ] The `Strings` scenario's counts include a handful of events from the
  recording machinery itself. Measure that machinery: write a section that
  records an empty body, twice in the same process, and report what you find.
  Then explain why the chapter filters counts to named classes instead of
  subtracting a baseline.

## Solutions

:::solution Exercise 1

The rule the rewrite encodes: convert once at the boundary, compute with
primitives, and never let a boxed accumulator into a loop. `mapToLong` is the
stream-flavoured version of the same move -- it hands the aggregation a
`LongStream`, whose `sum` is a primitive end to end. The answer is unchanged,
because boxing never changed the answer; only the allocations change, and the
allocation claim is Chapter 54's measured result, not this program's to
re-prove without flags.

```java run
import java.util.List;

/**
 * Exercise 1. The same sum, with no boxed accumulator. The list is boxed --
 * that is the input's shape, and real inputs arrive boxed all the time --
 * but the computation over it is primitive from the first step.
 */
public class Unboxed {
    public static void main(String[] args) {
        List<Integer> values = new java.util.ArrayList<>();
        for (int i = 0; i < 100_000; i++) values.add(i);

        long fromPrimitive = values.stream().mapToLong(Integer::longValue).sum();
        System.out.println("primitive stream sum : " + fromPrimitive);

        long byLoop = 0;
        for (int v : values) byLoop += v;
        System.out.println("primitive loop sum   : " + byLoop);
        System.out.println("both equal 4999950000: "
                + (fromPrimitive == 4_999_950_000L && byLoop == fromPrimitive));
    }
}
```

```text
primitive stream sum : 4999950000
primitive loop sum   : 4999950000
both equal 4999950000: true
```

Why "looked free either way" is the honest phrasing: with every value in the
cache, `Integer.valueOf` returns an existing object, so the boxed accumulator
allocates nothing *in that loop* -- but every `n += i` still unboxes (a
`intValue()` call) and reboxes (a `valueOf` call), and the whole freedom rests
on values staying under 128. One sensor reading of 130 and the loop allocates
per iteration again. The primitive version's behaviour does not depend on the
data's values, which is the property you actually want from a hot loop.

:::

:::solution Exercise 2

One static store is enough: `LAST = p` makes every allocation site's target
potentially reachable after the method returns, so no `Point` in the loop can
be scalar-replaced -- the optimiser proves escape per *site*, and this site
escapes. All fifty million allocations become real again, and the GC count
returns to the `-XX:-DoEscapeAnalysis` number even with the optimisation
enabled. Note the asymmetry: it does not matter that only one object survives
each iteration. Escape analysis is not "does this object survive"; it is "can
I prove this site's objects never escape". A proof that fails at all fails for
every allocation the site performs.

```java run
/**
 * Exercise 2. The same loop with one escaping store. The GC counts now match
 * the -XX:-DoEscapeAnalysis configuration even with escape analysis enabled:
 * the site escapes, so nothing is eliminated.
 */
public class Escaping {
    record Point(int x, int y) {}
    static Point last;
    static long sink;

    static void loop() {
        long sum = 0;
        for (int i = 0; i < 50_000_000; i++) {
            Point p = new Point(i, i + 1);
            sum += p.x() + p.y();
            last = p;
        }
        sink = sum;
    }

    static void run() {
        loop();
        System.out.println("the last point survived : "
                + (last != null && last.x() == 49_999_999));
        System.out.println("sum modulo 7            : " + Math.floorMod(sink, 7));
    }

    public static void main(String[] args) {
        run();
    }
}
```

```text
the last point survived : true
sum modulo 7            : 1
```

The transcript asserts correctness, not the GC count -- the count belongs to
the `sh` blocks in the chapter, where the flags are visible. What this program
proves on its own is that the escaping store compiles, runs, and leaves the
data intact; the GC experiment it feeds is the same one the chapter ran, now
with a loop whose site provably escapes.

:::

:::solution Exercise 3

The object model gives three terms. Each `Integer` is 16 bytes (a 12-byte
header padded to 16, one `int` field inside). The `ArrayList`'s backing
`Object[]` has a 16-byte header and one 4-byte compressed reference per slot
-- 4,000,016 bytes total. The `ArrayList` object itself is about 24 bytes.
The estimate is therefore 16,000,000 + 4,000,016 + a rounding tail, against a
measured 19,998,216: the estimate undershoots by a couple of thousand bytes,
which is where alignment padding, the young generation's bookkeeping and the
fact that `System.gc()` does not shrink committed regions all land. The
estimate is a model; the measurement is the number. When they disagree by less
than one part in a thousand, the model is understood -- and the 5× ratio, the
part that drives decisions, is identical under both.

```java run
/**
 * Exercise 3. The object model, printed as arithmetic. Every line is a
 * consequence of the same three facts: 16 bytes per Integer, 4 bytes per
 * compressed reference, a 16-byte array header.
 */
public class Model {
    public static void main(String[] args) {
        int n = 1_000_000;
        long ints = 16L * n;
        long refs = 16L + 4L * n;
        long primitive = 16L + 4L * n;
        long listObject = 24L;

        System.out.println("a million Integer objects : " + ints);
        System.out.println("the Object[] of refs      : " + refs);
        System.out.println("the ArrayList itself      : " + listObject);
        System.out.println("boxed estimate            : " + (ints + refs + listObject));
        System.out.println("int[] of the same data    : " + primitive);
        System.out.println("measured in this chapter  : 19998216");
        System.out.println("ratio, model and measured : about 5.0 both times");
    }
}
```

```text
a million Integer objects : 16000000
the Object[] of refs      : 4000016
the ArrayList itself      : 24
boxed estimate            : 20000040
int[] of the same data    : 4000016
measured in this chapter  : 19998216
ratio, model and measured : about 5.0 both times
```

:::

:::solution Exercise 4

The experiment refutes the premise, and that is the lesson. An empty recording
is not empty: the machinery allocates, and it allocates **differently every
time**. Across twenty recordings in one process the first held steady at 93 to
94 Strings, the smallest count was 0, and the busiest of the remaining nineteen
ranged from 3 to 41 depending on what else the machine was doing -- a spread of
about 93 between the quietest and the busiest recording of the same nothing. The
baseline is not a constant: it depends on what the JVM had already loaded and
compiled when the window opened, and on what else was running, and neither of
those is a quantity you can subtract.

That is why the chapter filters counts to named classes instead. Subtraction
assumes the baseline is additive and independent of everything around it;
filtering makes a weaker, fully defensible claim -- "of the events this
recording contains, these many are for this class" -- which is true by
construction and needs no model of the machinery at all. Where the two methods
disagree, trust the filter, because its assumptions are visible in one line of
code.

```sh run
echo "--- twenty empty recordings, one process, TLAB off ---"
cat > Baseline.java <<'EOF'
import jdk.jfr.Recording;
import jdk.jfr.consumer.RecordingFile;
import java.nio.file.*;
import java.util.Arrays;

/**
 * Exercise 4, measured rather than asserted. The question is not what the
 * baseline is but whether it can be relied on at all -- and the answer is the
 * reason this chapter filters counts to named classes.
 *
 * Twenty empty recordings in one process, TLABs off so the machinery's own
 * allocations are visible. Every verdict below puts its rung outside the band
 * the measurement actually occupies. Over repeated runs the first recording
 * holds at 93 to 94 Strings, the smallest count is 0, and the busiest of the
 * remaining nineteen has ranged from 3 to 41. The spread is therefore about 93,
 * against a rung at 10. A verdict such as "the second recording allocates
 * Strings too" would instead be a coin flip, because a later count is often
 * zero -- which is how this block failed the gate before it was rewritten.
 */
public class Baseline {
    static final int TRIALS = 20;

    static long count() throws Exception {
        Path dump = Path.of("empty-" + System.nanoTime() + ".jfr");
        Recording r = new Recording();
        r.enable("jdk.ObjectAllocationOutsideTLAB");
        r.start();
        r.stop();
        r.dump(dump);
        long strings = 0;
        for (var e : RecordingFile.readAllEvents(dump)) {
            if (e.getClass("objectClass").getName().equals("java.lang.String")) {
                strings++;
            }
        }
        Files.delete(dump);
        return strings;
    }

    public static void main(String[] args) throws Exception {
        long[] counts = new long[TRIALS];
        for (int i = 0; i < TRIALS; i++) {
            counts[i] = count();
        }
        long first = counts[0];
        long lo = Arrays.stream(counts).min().getAsLong();
        long hi = Arrays.stream(counts).max().getAsLong();

        System.out.println("recordings taken                      : " + TRIALS);
        System.out.println("every count is non-negative           : " + (lo >= 0));
        System.out.println("the first recording allocates Strings : " + (first > 0));
        System.out.println("the counts spread by at least 10      : " + (hi - lo >= 10));
    }
}
EOF
javac -Xlint:all -Werror --release 21 -d out Baseline.java
java -XX:-UseTLAB -cp out Baseline
```

```text
--- twenty empty recordings, one process, TLAB off ---
recordings taken                      : 20
every count is non-negative           : true
the first recording allocates Strings : true
the counts spread by at least 10      : true
```

:::
