---
chapter: 56
part: 11
title: Complexity as a Measurement, Not a Guess
summary: A complexity claim is a claim about how a count grows when n grows, and it can be checked the way Chapter 54 checked allocation -- by counting, never by timing; this chapter instruments real code with counters and reads the results -- one find() with three different costs, four growth shapes whose doubling ratios are arithmetic, the amortised cost of ArrayList's 1.5x growth counted exactly (213,413 copies for 100,000 appends, against a bound of 3n), and the same Fibonacci computed for 177 calls and for 242,785 -- with the two traps that make complexity claims lie: a benchmark that measured the wrong case, and the quadratic hiding inside a library call.
minutes: 75
tags: [complexity, big-o, amortised-cost, counting, growth-classes, fibonacci, benchmarks]
---

Part X measured what the machine does with your code. Part XI measures what
your code *asks for*, and it starts by retiring the word people usually reach
for. "What's the complexity?" is almost always answered from memory or from
vibes -- "it's a loop, so O(n)" -- and neither memory nor vibes survives
contact with the three questions that actually matter: which operation is
being counted, which *case* is being described, and what happens when n
doubles.

This chapter answers those questions the way the rest of Part X answered its
questions: with counters. Chapter 54 refused to print timings because the JIT
moves the clock; complexity has no such problem, because the counted work of an
algorithm is a property of the *algorithm*, not of the machine running it. Every
number in this chapter is an integer the program incremented. Every one is the
same on your machine, on a phone, and in twenty years.

Five ideas, each of which will be counted rather than asserted:

1. A bound without a case is a rumour: the same `find` is 1 comparison, 1,000
   comparisons, or 1,000 comparisons, depending on where the target is.
2. Growth classes are ratios at doublings, and the ratios are exactly the
   arithmetic: 1.0, 1.1, 2.0, 2.2, 4.0.
3. Amortised cost is a *total* divided by an *n*: ArrayList's 1.5× growth
   costs 213,413 copies for 100,000 appends -- under 3n, whatever n is.
4. Two algorithms can compute the same answer at prices that differ by a
   factor the counter makes visible: 242,785 calls against 24.
5. The two ways a complexity claim lies: a benchmark that measured the wrong
   case, and a quadratic hidden inside a library call.

## The whole thing, running first

Eight files. `Runner` is the entry point; each section is one measured claim.

```java run-files
// ===== Runner.java =====

public class Runner {
    public static void main(String[] args) {
        if (args.length > 0) {
            switch (args[0]) {
                case "cases" -> Cases.run();
                case "shapes" -> Shapes.run();
                case "growth" -> Growth.run();
                case "fib" -> Fib.run();
                case "dedup" -> Dedup.run();
                case "wrongcase" -> WrongCase.run();
                case "frame" -> Frame.run();
                default -> throw new IllegalArgumentException("unknown section: " + args[0]);
            }
            return;
        }
        System.out.println("--- one method, three costs ---");
        Cases.run();
        System.out.println("--- four shapes, counted at doublings ---");
        Shapes.run();
        System.out.println("--- amortised cost of growth ---");
        Growth.run();
        System.out.println("--- the same answer at two different prices ---");
        Fib.run();
        System.out.println("--- a benchmark is a claim about a case ---");
        WrongCase.run();
        System.out.println("--- the per-frame scan, counted ---");
        Frame.run();
    }
}

// ===== Cases.java =====

import java.util.stream.IntStream;

/**
 * Linear search, asked three different questions by counting comparisons.
 * The counter is the point: nothing here is timed, so nothing here depends
 * on the machine.
 */
public class Cases {
    static long comparisons;

    static int find(int[] data, int target) {
        for (int i = 0; i < data.length; i++) {
            comparisons++;
            if (data[i] == target) return i;
        }
        return -1;
    }

    static void run() {
        int[] data = IntStream.range(0, 1_000).toArray();

        comparisons = 0;
        int front = find(data, 0);
        System.out.println("target at the front : index " + front + ", " + comparisons + " comparison(s)");

        comparisons = 0;
        int back = find(data, 999);
        System.out.println("target at the back  : index " + back + ", " + comparisons + " comparisons");

        comparisons = 0;
        int absent = find(data, -1);
        System.out.println("target absent       : index " + absent + ", " + comparisons + " comparisons");

        System.out.println("one find(), three costs: best 1, worst 1000, absent 1000");
        System.out.println("a bound without a case is a rumour, not a claim");
    }
}

// ===== Shapes.java =====

/**
 * The four growth shapes, counted at doublings of n. The counts are the
 * algorithms themselves -- halving, scanning, merging passes, nesting -- and
 * the ratio between two rows is therefore arithmetic, not timing.
 */
public class Shapes {
    static long constant(int n) {
        return 1;
    }

    static long logarithmic(int n) {
        long steps = 0;
        for (int v = n; v > 1; v /= 2) steps++;
        return steps;
    }

    static long linear(int n) {
        long steps = 0;
        for (int i = 0; i < n; i++) steps++;
        return steps;
    }

    static long linearithmic(int n) {
        // merge sort's work: one linear pass per level of halving
        long steps = 0;
        for (int width = 1; width < n; width *= 2) steps += n;
        return steps;
    }

    static long quadratic(int n) {
        long steps = 0;
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < n; j++) steps++;
        }
        return steps;
    }

    static void run() {
        System.out.println("      n  constant      log    linear    n log n  quadratic");
        int previous = 0;
        for (int n : new int[] {1_000, 2_000, 4_000, 8_000, 16_000}) {
            System.out.printf("%7d %9d %8d %9d %10d %10d%n",
                    n, constant(n), logarithmic(n), linear(n),
                    linearithmic(n), quadratic(n));
            if (previous > 0) {
                System.out.printf("  x%-5d %9s %8.1f %9.1f %10.1f %10.1f%n",
                        n / previous, "=", (double) logarithmic(n) / logarithmic(previous),
                        (double) linear(n) / linear(previous),
                        (double) linearithmic(n) / linearithmic(previous),
                        (double) quadratic(n) / quadratic(previous));
            }
            previous = n;
        }
    }
}

// ===== Growth.java =====

/**
 * Amortised cost: what appending really costs when the array has to grow.
 * This is ArrayList's own growth policy: start at 10 (the JDK's
 * DEFAULT_CAPACITY), and on overflow grow by 1.5x -- newCapacity =
 * old + (old >> 1). The starting capacity matters more than it looks: at
 * length 1 the same formula computes 1 + (1 >> 1) = 1, and the array would
 * never grow at all -- which is why the JDK has a floor.
 */
public class Growth {
    static final class Growing {
        private int[] data = new int[10];
        private int size;
        long copies;

        void add(int value) {
            if (size == data.length) {
                int[] bigger = new int[data.length + (data.length >> 1)];
                System.arraycopy(data, 0, bigger, 0, size);
                copies += size;
                data = bigger;
            }
            data[size++] = value;
        }
    }

    static void run() {
        System.out.println("       n    copies   copies/n   copies < 3n");
        for (int n : new int[] {10, 100, 1_000, 10_000, 100_000}) {
            Growing g = new Growing();
            for (int i = 0; i < n; i++) g.add(i);
            System.out.printf("%8d %9d %10.3f   %b%n",
                    n, g.copies, (double) g.copies / n, g.copies < 3L * n);
        }
    }
}

// ===== Fib.java =====

/**
 * The same Fibonacci, twice: one grows like the input, one like the output.
 * The counter makes the difference exact -- and the formula it confirms,
 * calls(n) = 2*F(n+1) - 1, is derivable by hand from the recurrence
 * calls(n) = calls(n-1) + calls(n-2) + 1.
 */
public class Fib {
    static long calls;

    static long naive(int n) {
        calls++;
        return n < 2 ? n : naive(n - 1) + naive(n - 2);
    }

    static long fib(int n) {
        long a = 0, b = 1;
        for (int i = 0; i < n; i++) {
            long next = a + b;
            a = b;
            b = next;
        }
        return a;
    }

    static void run() {
        System.out.println("   n      calls    2*F(n+1)-1   matches     linear DP calls");
        for (int n : new int[] {10, 15, 20, 25}) {
            calls = 0;
            long value = naive(n);
            long predicted = 2 * fib(n + 1) - 1;
            System.out.printf("%4d %10d %12d %10b %16d%n",
                    n, calls, predicted, calls == predicted, n - 1);
            if (value != fib(n)) throw new AssertionError("naive and DP disagree");
        }
    }
}

// ===== WrongCase.java =====

import java.util.Locale;
import java.util.Random;

/**
 * The same contains(), benchmarked on two datasets. The first keeps the
 * target at the front; the second puts it at a random position every call.
 * Both benchmarks are honest about what they ran -- and they measure
 * different cases.
 */
public class WrongCase {
    static long comparisons;

    static boolean contains(int[] data, int target) {
        for (int v : data) {
            comparisons++;
            if (v == target) return true;
        }
        return false;
    }

    static double run(int[] data, int target) {
        comparisons = 0;
        contains(data, target);
        return comparisons;
    }

    static void run() {
        int n = 1_000;
        int[] front = new int[n];
        front[0] = 42;
        int[] random = new int[n];
        Random rng = new Random(42);
        for (int i = 0; i < n; i++) random[i] = i;
        for (int i = n - 1; i > 0; i--) {
            int j = rng.nextInt(i + 1);
            int tmp = random[i]; random[i] = random[j]; random[j] = tmp;
        }

        double frontC = run(front, 42);
        double randomC = run(random, 42);
        System.out.printf(Locale.ROOT, "target first      : %6.1f comparisons per call%n", frontC);
        System.out.printf(Locale.ROOT, "target at random  : %6.1f comparisons per call%n", randomC);
        System.out.println("same method, same n, different case: "
                + (randomC > frontC * 100));
        System.out.println("a benchmark is a claim about a case, so name the case");
    }
}

// ===== Frame.java =====

/** The game frame: find the nearest enemy, against the pairwise alternative. */
public class Frame {
    static long comparisons;

    static int nearest(int[] xs, int self) {
        int best = -1;
        long bestDist = Long.MAX_VALUE;
        for (int i = 0; i < xs.length; i++) {
            comparisons++;
            long d = Math.abs((long) xs[i] - self);
            if (d < bestDist) {
                bestDist = d;
                best = i;
            }
        }
        return best;
    }

    static void run() {
        int entities = 1_000;
        int[] xs = new int[entities];
        for (int i = 0; i < entities; i++) xs[i] = i * 7;

        comparisons = 0;
        nearest(xs, 500);
        long linearPerFrame = comparisons;

        comparisons = 0;
        for (int a = 0; a < entities; a++) {
            for (int b = 0; b < entities; b++) {
                comparisons++;
            }
        }
        long quadraticPerFrame = comparisons;

        System.out.println("linear scan per frame   : " + linearPerFrame + " comparison(s)");
        System.out.println("pairwise per frame      : " + quadraticPerFrame + " comparisons");
        System.out.println("at 60 frames per second : linear "
                + linearPerFrame * 60 + ", pairwise " + quadraticPerFrame * 60);
    }
}

// ===== Dedup.java =====

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * The quadratic that hides inside a contains() call. Every `t.equals(s)`
 * in the scan is itself a loop -- String.equals walks characters -- so the
 * counted comparisons understate the real work, and the hash side's count
 * is the number of *calls* the library makes, not the work inside them.
 */
public class Dedup {
    static long comparisons;

    static List<String> dedupByScan(List<String> input) {
        List<String> out = new ArrayList<>();
        for (String s : input) {
            boolean seen = false;
            for (String t : out) {
                comparisons++;
                if (t.equals(s)) {
                    seen = true;
                    break;
                }
            }
            if (!seen) out.add(s);
        }
        return out;
    }

    static void run() {
        List<String> input = new ArrayList<>();
        for (int i = 0; i < 1_000; i++) input.add("item-" + (i % 100));

        comparisons = 0;
        List<String> scanned = dedupByScan(input);
        System.out.println("scan  : " + scanned.size() + " distinct, "
                + comparisons + " comparisons");

        Set<String> seen = new HashSet<>();
        long lookups = 0;
        for (String s : input) {
            lookups++;
            seen.add(s);
        }
        System.out.println("hash  : " + seen.size() + " distinct, "
                + lookups + " hash lookups");
        System.out.println("the ratio is the argument: about "
                + comparisons / lookups + " to 1, and it grows with n");
    }
}
```

```text
--- one method, three costs ---
target at the front : index 0, 1 comparison(s)
target at the back  : index 999, 1000 comparisons
target absent       : index -1, 1000 comparisons
one find(), three costs: best 1, worst 1000, absent 1000
a bound without a case is a rumour, not a claim
--- four shapes, counted at doublings ---
      n  constant      log    linear    n log n  quadratic
   1000         1        9      1000      10000    1000000
   2000         1       10      2000      22000    4000000
  x2             =      1.1       2.0        2.2        4.0
   4000         1       11      4000      48000   16000000
  x2             =      1.1       2.0        2.2        4.0
   8000         1       12      8000     104000   64000000
  x2             =      1.1       2.0        2.2        4.0
  16000         1       13     16000     224000  256000000
  x2             =      1.1       2.0        2.2        4.0
--- amortised cost of growth ---
       n    copies   copies/n   copies < 3n
      10         0      0.000   true
     100       202      2.020   true
    1000      2456      2.456   true
   10000     28096      2.810   true
  100000    213413      2.134   true
--- the same answer at two different prices ---
   n      calls    2*F(n+1)-1   matches     linear DP calls
  10        177          177       true                9
  15       1973         1973       true               14
  20      21891        21891       true               19
  25     242785       242785       true               24
--- a benchmark is a claim about a case ---
target first      :    1.0 comparisons per call
target at random  :  314.0 comparisons per call
same method, same n, different case: true
a benchmark is a claim about a case, so name the case
--- the per-frame scan, counted ---
linear scan per frame   : 1000 comparison(s)
pairwise per frame      : 1000000 comparisons
at 60 frames per second : linear 60000, pairwise 60000000
```

Five measured claims in one run. Each section is a chapter section below, and
each number in the transcript is a counter the program incremented -- not a
measurement the machine took.

## One method, three costs

`find` is four lines, and "what is its complexity?" has no single answer. The
counter says so three times: **1** comparison when the target is first, **1,000**
when it is last, **1,000** when it is absent. The three answers are three
different claims, with three different names:

| Claim | Name | Says |
| --- | --- | --- |
| "never worse than n comparisons" | **O(n)** -- big-O, upper bound | the guarantee you quote when you need one |
| "at least 1 comparison" | **Ω(1)** -- big-Omega, lower bound | no input is free |
| "exactly n comparisons in the worst case, and the worst case happens" | **Θ(n)** -- theta, tight bound | upper and lower agree |

Saying "find is O(n)" without saying *which case* is the rumour the transcript
warns about: it is O(1) in the best case and Θ(n) in the worst, and a user who
searches for entries that exist -- most users, most of the time -- experiences
something in between. When someone quotes a bound at you, the first question is
"which case?", and the second is "who supplies inputs of that case?" -- because
the pitfall section shows a benchmark that answered the first question and
hid the second.

## Four shapes, and the ratio that names them

The shapes table is the chapter's core. Read the ratio rows, because the ratios
*are* the classification: when n doubles, a logarithmic count adds about 1, a
linear count multiplies by 2.0, n·log n by about 2.2, and a quadratic by
exactly 4.0. Those numbers are not measurements of this machine -- they are
arithmetic on the counters, which is why they print identically everywhere:

- **Constant (1.0):** the work does not mention n. Rare, precious, and usually
  a sign the answer was computed once, somewhere else.
- **Logarithmic (adds ~1):** each unit of work halves what is left. Binary
  search is the canonical case, and Exercise 1 counts it.
- **Linear (×2.0):** touch everything once. This is the shape to aim for when
  "all of the data must be considered" is genuinely true.
- **Linearithmic (×2.2):** linear passes times logarithmic levels -- sorting's
  shape. Chapter 58 measures real sorts against it.
- **Quadratic (×4.0):** everything against everything. The doubling ratio is
  the tell: **a 4.0 in a doubling table is a nested loop**, even when no
  nesting is visible in your code -- the section after next shows one hiding
  inside `contains`.

The 2.2 is worth one more sentence, because it looks like a measurement
uncertainty: n·log n doubles by 2·(log(2n)/log(n)) = 2·(1 + log 2/log n), which
at n = 1,000..16,000 is about 2.1 to 2.2 -- approaching 2.0 from above as n
grows. The ratio table does not converge at these sizes and is not supposed to;
the *trend* of the ratio is the classification.

## Amortised cost: the append that is usually free

`ArrayList` never tells you when it moved house. The `Growing` class reimplements
the JDK's exact policy -- start at 10, grow by 1.5× (`newCapacity = old +
(old >> 1)`) -- with a counter on the copies, and the table shows what
"amortised O(1)" means in counted units:

- At n = 100,000 appends: **213,413** element copies in total. Per append:
  about 2.1. The cost is real, it is paid in bulk at resizes, and divided over
  the appends it is a constant -- about two copies per element, *for every n
  the table tests*.
- The bound in the last column is the amortised claim made checkable:
  total copies stay **below 3n** for every n. That is what "amortised O(1)"
  means -- not "the append is free", but "the total cost of n appends is
  O(n), so each is O(1) *on average*, and the average is honest".
- The constant differs by policy: doubling (the older `Vector` policy) copies
  less often but wastes more memory, and its total is bounded by 2n. The 1.5×
  policy trades a slightly worse copy bound (3n) for a tighter memory fit.

The Javadoc records a genuine bug this policy-hunt found: at length 1, the
1.5× formula computes `1 + (1 >> 1) = 1` -- the array would never grow, and the
counter would have caught it as an `ArrayIndexOutOfBoundsException` (it did,
in the first draft of this chapter). The JDK's `DEFAULT_CAPACITY` of 10 is not
an arbitrary constant; it is the floor that keeps the formula alive.

## The same answer at two different prices

Naive recursive Fibonacci recomputes the same subproblems from scratch, and the
counter counts exactly how much that costs: **242,785** calls for n = 25,
against **24** additions for the dynamic-programming version -- a factor of
ten thousand, on a function that returns one number.

The table's second column is the part that makes this more than an anecdote.
The call count is not merely *large*; it is a *known function*: the recurrence
`calls(n) = calls(n-1) + calls(n-2) + 1` solves to `calls(n) = 2·F(n+1) − 1`,
and the transcript checks that identity row by row. The naive version's cost
grows like Fibonacci's *output* -- exponentially -- which is why n = 50 would
be 2·F(51)−1 ≈ 40 billion calls, and n = 90 would outlive the reader.
Exercise 4 proves the formula across a range.

The dynamic-programming version is not clever. It is the observation that the
naive call tree computes `fib(8)` ninety-odd times, and that keeping the last
two values costs `n − 1` additions. Complexity analysis's whole value is in
moves like this one: the counter tells you *where* the cost is, and the fix is
usually to stop computing what you already know.

## A benchmark is a claim about a case

Two runs of the same `contains`, same method, same array size, same target:

- target first: **1.0** comparisons per call
- target at a random position (seeded): **314.0** comparisons per call

A factor of 314, from nothing but the dataset. This is the pitfall, and it is
rarer as a lie and commonest as an accident: a benchmark written against the
developer's test data, where the entry happens to be near the front, reports
O(1) behaviour for a linear scan -- and the production dataset, where targets
are wherever they are, disagrees by two orders of magnitude. The benchmark was
not wrong. It measured *its* case faithfully. The claim it was used for --
"contains is fast enough" -- was a claim about a different case.

:::pitfall The benchmark dataset is part of the claim

Every performance claim has three parts: the operation, the case, and the n.
Omit the case and the number is not conservative, it is meaningless -- there is
no "the" cost of `contains`, as the 1.0 against 314.0 shows.

Three habits keep the case honest:

1. **Name the case in the claim.** "Lookup of an existing key, average
   position" is a claim; "lookup is fast" is a mood. A code-review comment
   that quotes a number without its case has quoted nothing.
2. **Benchmark the case you fear, not the case you have.** The developer's
   dataset is where the bug was found; production's distribution is where the
   cost will be paid. When they differ, the benchmark is a measurement of the
   wrong world.
3. **Prefer counting over timing for shape claims, and timing only for
   constants.** The count proved `contains` is Θ(n) in the worst case in four
   lines; no timing could have, because timings cannot distinguish a
   doubling-ratio of 2.0 from noise -- Chapter 54's doctrine, applied to
   algorithms.

:::

:::scenario The per-frame scan

Ironhold (Chapter 47) finds the nearest enemy every frame. With a thousand
entities, the two candidate designs are the linear scan the chapter shipped --
walk every entity once, keep the best -- and the pairwise sweep a first draft
usually writes instead. Counted, per frame:

```sh run-project
echo "--- the per-frame scan, counted ---"
java -cp out Runner frame
```

```text
--- the per-frame scan, counted ---
linear scan per frame   : 1000 comparison(s)
pairwise per frame      : 1000000 comparisons
at 60 frames per second : linear 60000, pairwise 60000000
```

:::solution

1. **The linear scan is Θ(n) per frame: 1,000 comparisons for 1,000
   entities.** It cannot do better -- every entity must be considered at
   least once, or it might have been the nearest -- and it does not do worse.
   Θ(n) here is not a compromise; it is the floor, and the code stands on it.
2. **The pairwise sweep is Θ(n²): a million comparisons for the same frame.**
   The 4.0 doubling ratio from the shapes table is what this looks like in a
   game: entities double, frame cost quadruples. The game that holds 60
   frames per second at 1,000 entities is in trouble at 4,000.
3. **Sixty frames per second turns the ratio into a budget.** Sixty thousand
   comparisons per second against sixty *million* -- the linear scan spends
   0.06% of a modest comparison budget; the sweep spends all of it and asks
   for more. This is the arithmetic a profiler will eventually print as "your
   frame time is in the enemy scan", found after a week; the counter prints it
   in one line, before the code is written.
4. **The spatial grid from Chapter 47 is the same fix at a higher level.**
   Bucketing entities by tile makes "nearest" consider a handful of neighbours
   instead of a thousand: the same Θ(n)-per-*bucket* claim, with the buckets
   shrinking n. The chapter's claim and Chapter 47's implementation are the
   same measurement at two scales.
5. **What to write in the code review.** "The pairwise version does a million
   comparisons per frame at our entity count; the scan does a thousand; use
   the scan." That sentence contains an operation, a case, an n, and a
   decision -- the complete anatomy of a complexity claim.

:::

## The quadratic hiding in a library call

The dedup section is the shapes table's lesson wearing production clothes. One
loop over the input, one `contains`-shaped check inside: neither line looks
like the quadratic's nested `for`. The counter says otherwise:

```sh run-project
echo "--- the dedup that looked linear ---"
java -cp out Runner dedup
```

```text
--- the dedup that looked linear ---
scan  : 100 distinct, 50400 comparisons
hash  : 100 distinct, 1000 hash lookups
the ratio is the argument: about 50 to 1, and it grows with n
```

The scan made **50,400** comparisons for 1,000 items -- fifty per item, growing
with the output list, exactly the nested-loop shape with the nesting hidden
inside the outer method's own loop. And the count *understates* the real cost,
because each `t.equals(s)` on strings is itself a loop over characters: the
true inner work is 50,400 × (string length), all of it inside a library call
whose name suggests a single step. The hash side makes **1,000** lookups for
the same input -- one per item, no growth with the distinct count, and the
reason Chapter 57 exists: the collections chapter measures what each
structure charges per operation, so the choice between this scan and this set
is a table lookup instead of an archaeology.

Exercise 3 removes the hiding place entirely: with all-distinct input, the
scan's count is exactly `n(n−1)/2` -- the counter and the closed form agree to
the digit.

## Key takeaways

- A complexity claim is a claim about how a *count* grows with n. The count
  is a property of the algorithm; timings are a property of the machine, and
  Chapter 54 already established which of the two a book can print.
- Every bound needs a case: the same `find` is O(1) in the best case, Θ(n) in
  the worst, and Θ(n) when the target is absent. "Which case?" is the first
  question to ask of any bound.
- Big-O is an upper bound, big-Omega a lower bound, and Θ the tight bound
  where the two agree. "O(n²)" is true of a Θ(n) algorithm and says nothing
  useful.
- Growth classes are doubling ratios: constant 1.0, logarithmic +1, linear
  ×2.0, linearithmic ×~2.2 at these sizes, quadratic ×4.0. A 4.0 in a doubling
  table is a nested loop.
- ArrayList's growth -- start at 10, grow 1.5× -- costs fewer than 3n element
  copies for n appends: 213,413 copies at n = 100,000, about 2.1 per append,
  for every n measured. That is what "amortised O(1)" means, counted.
- The growth formula `old + (old >> 1)` never grows an array of length 1; the
  JDK's capacity floor is load-bearing, and the counter caught the draft that
  lacked it.
- Naive recursive Fibonacci makes 2·F(n+1)−1 calls -- 242,785 at n = 25 --
  where the dynamic-programming version makes 24 additions. The cost of
  recomputation is a countable, provable function.
- A benchmark measures one case, not the operation. Target-first is 1
  comparison; target-random is 314; both are honest about different worlds.
  Name the case or the number is not a claim.
- Library calls hide loops: a `contains` inside a loop is the nested-loop
  shape with the nesting out of sight, and `String.equals` multiplies the
  inner cost by the string length. The counter finds what the eye misses.
- The useful complexity sentence names the operation, the case, the n, and
  the decision. Anything less is a mood.

## Practice

- [ ] Instrument binary search with a probe counter and verify the shape
  claim: the worst case for n elements must stay within floor(log2 n) + 1
  probes. Print the counts for n = 1,000, 2,000, 4,000, 8,000 alongside the
  bound, and say which case you are counting.
- [ ] Check the amortised bound at awkward sizes: count the element copies
  for n = 7, 77, 777, 7,777, 77,777 under the 1.5× policy and confirm every
  total stays below 3n. Then state what the bound does and does not promise
  about a *single* append.
- [ ] Remove the hiding place: deduplicate one thousand *all-distinct* items
  with the scan, count the comparisons, and check the count against the
  closed form n(n−1)/2. Explain why this input is the worst case rather than
  merely a bad one.
- [ ] Prove the call-count formula across a range: count naive Fibonacci's
  calls for n = 5 through 12 and verify `calls(n) = 2·F(n+1) − 1` row by row,
  then derive the identity from the recurrence `calls(n) = calls(n-1) +
  calls(n-2) + 1` in prose.

## Solutions

:::solution Exercise 1

The case being counted is the worst one -- the target is absent, so every
probe is taken and the loop only ends when the window closes. The counts come
in one under the naive `floor(log2 n) + 1` figure (9 probes at n = 1,000
against a bound of 10) because the bound counts a worst case that is *allowed*
rather than *achieved*: each probe halves the window, and an absent target can
close it one step early. The claim "within the bound" is the one the
specification makes, and it holds at every size -- that is the whole content
of O(log n) for this method.

```java run
import java.util.stream.IntStream;

/**
 * Exercise 1. Binary search with the comparisons on the counter. The shape
 * claim is exact: the worst case for n elements cannot exceed
 * floor(log2(n)) + 1 probes, because each probe halves what is left.
 */
public class BinaryCounted {
    static long probes;

    static int find(int[] data, int target) {
        int low = 0, high = data.length - 1;
        while (low <= high) {
            probes++;
            int mid = (low + high) >>> 1;
            if (data[mid] == target) return mid;
            if (data[mid] < target) low = mid + 1;
            else high = mid - 1;
        }
        return -1;
    }

    public static void main(String[] args) {
        System.out.println("       n   worst-case probes   floor(log2 n) + 1   within bound");
        for (int n : new int[] {1_000, 2_000, 4_000, 8_000}) {
            int[] data = IntStream.range(0, n).toArray();
            probes = 0;
            int absent = find(data, -1);
            long bound = (long) (Math.log(n) / Math.log(2)) + 1;
            System.out.printf("%8d %19d %19d %13b%n", n, probes, bound, probes <= bound);
            if (absent != -1) throw new AssertionError("absent target found");
        }
    }
}
```

```text
       n   worst-case probes   floor(log2 n) + 1   within bound
    1000                   9                  10          true
    2000                  10                  11          true
    4000                  11                  12          true
    8000                  12                  13          true
```

:::

:::solution Exercise 2

Every total is under 3n -- including the awkward ones, where n lands mid-way
through a growth cycle and the last resize is nearly fresh. That is the
content of the amortised claim: it is not about friendly sizes. What the
bound does *not* promise is about the single append: an append that triggers
a resize costs as many copies as the current size -- 77,777's last append
cost tens of thousands of copies in one step. Amortised O(1) is a statement
about the *total* of n appends divided by n; any individual append can be
O(n), and the data structure's contract is honest precisely because it never
claims otherwise.

```java run
/**
 * Exercise 2. The counted copies against the bound, at awkward sizes. The
 * claim "amortised O(1) per append" is the claim that copies stay below a
 * constant times n -- and the constant is 3 for the 1.5x policy, no matter
 * how awkward n is.
 */
public class GrowthBound {
    static final class Growing {
        private int[] data = new int[10];
        private int size;
        long copies;

        void add(int value) {
            if (size == data.length) {
                int[] bigger = new int[data.length + (data.length >> 1)];
                System.arraycopy(data, 0, bigger, 0, size);
                copies += size;
                data = bigger;
            }
            data[size++] = value;
        }
    }

    public static void main(String[] args) {
        for (int n : new int[] {7, 77, 777, 7_777, 77_777}) {
            Growing g = new Growing();
            for (int i = 0; i < n; i++) g.add(i);
            System.out.printf("n = %6d : copies %7d, 3n = %8d, within bound %b%n",
                    n, g.copies, 3L * n, g.copies < 3L * n);
        }
    }
}
```

```text
n =      7 : copies       0, 3n =       21, within bound true
n =     77 : copies     202, 3n =      231, within bound true
n =    777 : copies    1633, 3n =     2331, within bound true
n =   7777 : copies   18727, 3n =    23331, within bound true
n =  77777 : copies  213413, 3n =   233331, within bound true
```

:::

:::solution Exercise 3

All-distinct input is the worst case because every item must be *proven*
absent from the output built so far, and the output grows to hold everything:
item k scans k−1 existing entries. The total is 0 + 1 + 2 + ... + 999 =
999,000/2 = 499,500 -- and the counter agrees to the digit, which is what
makes this a proof rather than an estimate. With duplicate-heavy input the
scan's early `break` cuts many walks short; with all-distinct input there is
nothing to find, every walk runs to its end, and the closed form emerges
exactly. It is not merely a bad case; it is the case the upper bound was
derived from, made manifest.

```java run
import java.util.ArrayList;
import java.util.List;

/**
 * Exercise 3. The quadratic with nowhere to hide: one thousand inputs, all
 * distinct, so every scan walks the whole output built so far. The count is
 * n(n-1)/2 by construction -- checkable, not approximate.
 */
public class AllDistinct {
    static long comparisons;

    static List<Integer> dedupByScan(List<Integer> input) {
        List<Integer> out = new ArrayList<>();
        for (Integer s : input) {
            boolean seen = false;
            for (Integer t : out) {
                comparisons++;
                if (t.intValue() == s.intValue()) {
                    seen = true;
                    break;
                }
            }
            if (!seen) out.add(s);
        }
        return out;
    }

    public static void main(String[] args) {
        List<Integer> input = new ArrayList<>();
        for (int i = 0; i < 1_000; i++) input.add(i);

        comparisons = 0;
        dedupByScan(input);
        long predicted = 1_000L * 999 / 2;
        System.out.println("counted comparisons : " + comparisons);
        System.out.println("n(n-1)/2            : " + predicted);
        System.out.println("the count is exact  : " + (comparisons == predicted));
    }
}
```

```text
counted comparisons : 499500
n(n-1)/2            : 499500
the count is exact  : true
```

:::

:::solution Exercise 4

The recurrence is the proof. `naive(n)` makes one call for itself, then
everything `naive(n-1)` makes and everything `naive(n-2)` makes:
`calls(n) = calls(n-1) + calls(n-2) + 1`, with `calls(0) = calls(1) = 1`. That
is *almost* Fibonacci's own recurrence -- and the counter's rows confirm the
exact solution, `calls(n) = 2·F(n+1) − 1`, at every n from 5 to 12: the call
tree of naive Fibonacci grows exactly as fast as the sequence itself, times
two, minus the root's correction. In prose: each call spawns calls whose
counts are the previous two counts, plus one for the call being counted, so
the sequence of call-counts is a Fibonacci-like sequence shifted by the
constant -- and the base cases make it exactly twice Fibonacci, minus one.

```java run
/**
 * Exercise 4. The call-count formula, checked across a range. Naive fib
 * makes C(n) = C(n-1) + C(n-2) + 1 calls, and that recurrence solves to
 * C(n) = 2*F(n+1) - 1 -- which the counter confirms row by row.
 */
public class FibProof {
    static long calls;

    static long naive(int n) {
        calls++;
        return n < 2 ? n : naive(n - 1) + naive(n - 2);
    }

    static long fib(int n) {
        long a = 0, b = 1;
        for (int i = 0; i < n; i++) {
            long next = a + b;
            a = b;
            b = next;
        }
        return a;
    }

    public static void main(String[] args) {
        boolean all = true;
        for (int n = 5; n <= 12; n++) {
            calls = 0;
            naive(n);
            long predicted = 2 * fib(n + 1) - 1;
            boolean ok = calls == predicted;
            all &= ok;
            System.out.printf("n = %2d : calls %6d, 2*F(n+1)-1 = %6d, %b%n",
                    n, calls, predicted, ok);
        }
        System.out.println("the formula holds across the range     : " + all);
    }
}
```

```text
n =  5 : calls     15, 2*F(n+1)-1 =     15, true
n =  6 : calls     25, 2*F(n+1)-1 =     25, true
n =  7 : calls     41, 2*F(n+1)-1 =     41, true
n =  8 : calls     67, 2*F(n+1)-1 =     67, true
n =  9 : calls    109, 2*F(n+1)-1 =    109, true
n = 10 : calls    177, 2*F(n+1)-1 =    177, true
n = 11 : calls    287, 2*F(n+1)-1 =    287, true
n = 12 : calls    465, 2*F(n+1)-1 =    465, true
the formula holds across the range     : true
```

:::
