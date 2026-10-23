---
chapter: 60
part: 9
title: Complexity and the Cost Model
summary: Count the work instead of asserting a big-O, watch one algorithm cost five hundred times more on one input than another, see why a million appends move a million elements and not a trillion, find the quadratic hidden inside a library call, measure the cache, and learn what a benchmark needs before it can be trusted.
minutes: 95
tags: [complexity, big-o, cost-model, amortised-cost, growth-rates, benchmarking, chrono, cache, data-structures, performance]
---

## The count is the fact

"O(n log n)" is a bound, and a bound is not a measurement. It says what happens
as n goes to infinity; it says nothing about whether the code in front of you is
fast, and it is compatible with a constant factor of a million. What *can* be
measured is the work itself. Count the comparisons, and the growth rate stops
being an assertion and becomes a number:

```cpp run
@@COUNT@@
```

```text
@@COUNT_OUT@@
```

Read the last two columns. Doubling n multiplies insertion sort's comparison
count by about 2^1.94 — call it four — and `std::sort`'s by about 2^1.17, call it
two and a bit. Those exponents *are* the cost model, measured rather than
asserted: insertion sort is quadratic, `std::sort` is n log n, and by n = 3200
the two counts differ by a factor of sixty. Nothing in the program knows what a
big-O is. It counts comparisons, and the arithmetic does the rest.

The generator is worth a sentence, because it is part of the evidence. It is a
xorshift, not `std::rand`. `std::rand`'s sequence is implementation-defined, so a
table built on it would differ between machines — and a number that changes
between machines is not evidence. It is also not the *only* thing that could
change: compiling the same program at `-O2` gives the same table, because the
count is a property of the algorithm and not of the optimiser.

## One algorithm, three inputs

A bound is not a number, and a single run is not a cost. The same insertion
sort, the same n = 1000, three inputs:

```cpp run
@@CASES@@
```

```text
@@CASES_OUT@@
```

999 comparisons on input that is already sorted, 499,500 on input that is
reversed, 250,934 on input that is shuffled. The best case is n − 1 and the
worst case is n(n − 1)/2; the block prints both expressions beside the counts so
that the two ends can be checked against arithmetic instead of trusted. The
shuffled case sits at about n²/4, which is the average, and the average is the
one that matters — it is what you get on the data you did not choose.

The span from 999 to 499,500 is a factor of five hundred, and it is the same
algorithm. That is why "the cost of insertion sort" is not a useful phrase and
"the cost of insertion sort on nearly-sorted input" is. `std::sort` behaves
differently, and the difference is worth seeing:

```cpp run
@@ADAPTIVE@@
```

```text
@@ADAPTIVE_OUT@@
```

Insertion sort's count moves by a factor of 251 between the two inputs; `std::sort`'s
moves by a factor of 5.8. `std::sort` is not indifferent to its input either —
its pivots happen to fall better on ordered data — but the *exponent* does not
change, and that is the difference in kind. An adaptive algorithm can beat its
own worst case; a comparison sort with an n log n guarantee cannot go below it.

## Amortised cost

`std::vector` doubles its capacity when it runs out, which means a `push_back`
is occasionally expensive and usually free. The reason that is not a disaster is
amortisation, and amortisation is easier to believe when the relocations are
counted:

```cpp run
@@AMORTISE@@
```

```text
@@AMORTISE_OUT@@
```

Across four decades of n the reallocation count goes 11, 15, 18, 21 — that is
log n, and it barely moves. The cost is in the moves column: 1,023, 16,383,
131,071, 1,048,575. Each of those is the final capacity minus one, and the final
capacity never reaches twice n, so the total relocation work stays under 2n for
any n you like. Divide by n and it never reaches two. That is what "amortised
O(1)" means: not that any single `push_back` is cheap, but that the expensive
ones are paid for by the cheap ones in a ratio that does not grow.

## The operation whose name does not mention cost

:::pitfall The quadratic that is not in your source
`insert(begin(), x)` reads like `push_back(x)`. It is not. Inserting at the front
of a vector moves every element that is already there, so a loop of n front
inserts is quadratic — and nothing in the call site says so, because the cost is
in the container's contract and not in the function's name. The same is true of
`erase(begin())`, of `insert` in the middle, and of any operation whose
documentation says "linear in the distance to the end". Read that phrase as
"O(n) per call, O(n²) in a loop", and count the relocations when you are not
sure.
:::

```cpp run
@@QUADRATIC@@
```

```text
@@QUADRATIC_OUT@@
```

Both loops add a thousand elements. `push_back` relocates 1,023 of them — one
per element, the amortised cost from the previous section. `insert(begin(), x)`
relocates 500,500 — five hundred per element, and 500,500 is n(n − 1)/2 plus the
n temporaries. The same n, the same container, the same type, and a factor of
490 between them, decided entirely by which end of the vector you touched.

## The cache

:::scenario The two loops that do the same work
A routine sums a matrix. It was written in storage order and ran fast; somebody
rewrote the loop to walk the columns instead, because that matched how the data
was being produced. Same matrix, same number of additions, same result — and it
got several times slower. Nothing about the algorithm changed.

:::solution
The algorithm did not change; the *access pattern* did. Walking down the columns
of a row-major matrix touches a new cache line on every step, and each of those
misses costs the full latency of main memory. Walking along a row uses all
sixteen ints in a line before moving on. The fix is to walk in storage order, or
to change the storage so that the order you need is the order you have. The block
below does the same number of additions both ways and lets the clock say which
one the hardware prefers.
:::

```cpp run-files
@@CACHE@@
```

```text
@@CACHE_OUT@@
```

The two loops agree on the total, so they are doing the same amount of
arithmetic; the only difference is which addresses they touch. At this book's
default — no optimisation — the sequential loop is at least twice as fast and not
sixteen times as fast. Compile the identical source with `-O2` and the second
verdict flips:

```sh run-project
@@SH_OPTIMISED@@
```

```text
@@OPTIMISED_OUT@@
```

That is the honest shape of this measurement, and it is worth reading carefully.
The *ratio* between the two loops is a property of the compiler as much as of
the cache: on this machine it is about three without optimisation and about
twenty-six with `-O2`, because the optimiser can vectorise the sequential loop
and cannot vectorise the strided one. The *verdict* — sequential is faster — does
not depend on the compiler at all. So the block prints the verdicts and not the ratio, and
the ratio is the thing to be suspicious of when somebody quotes one.

## What a benchmark needs

Before a stopwatch means anything, the clock has to be able to measure a
duration at all. That is a question with a factual answer:

```cpp run
@@CHRONO@@
```

```text
@@CHRONO_OUT@@
```

`steady_clock` cannot be set backwards and `system_clock` can, which is why a
duration is measured with the first and a date is measured with the second.
`high_resolution_clock` is, on this implementation, the same type as
`steady_clock` — so reaching for it "because it is more precise" buys nothing.
And the periods say what the clock can resolve: one nanosecond for `steady_clock`,
one microsecond for `system_clock`. A routine that takes less than a
microsecond cannot be timed with `system_clock` at all; you will measure zero,
or a hundred microseconds, and neither number is about your code.

That is the whole of the trust argument, and it is short. Measure with a clock
that cannot go backwards. Warm up and take the best of several runs, because the
first run pays for the cache and the operating system and the last one may not.
Make the result escape, so the optimiser cannot delete the work you are timing.
And when the difference you are measuring is small, count operations instead —
the counts in this chapter are exact, reproducible, and immune to the machine
being busy.

## Key takeaways

- **A big-O is a bound; a count is a fact.** Count the comparisons and the
  exponent falls out of the arithmetic — 1.94 for insertion sort, 1.17 for
  `std::sort` on the same inputs.
- **One algorithm, many costs.** Insertion sort costs 999 comparisons on sorted
  input and 499,500 on reversed input. Say which input you mean.
- **Amortised O(1) is a ratio, not a promise.** A million `push_back`s relocate
  a million elements in total, under 2n whatever n is.
- **Read the container's guarantees, not its function names.** `insert(begin())`
  and `erase(begin())` are O(n) per call and O(n²) in a loop; the 490-fold
  difference between `push_back` and front-insert is invisible at the call site.
- **The cache rewards order.** The same additions over the same matrix differ by
  a factor that depends on the compiler, but never on the direction of the walk.
- **A benchmark needs a monotonic clock, a warm-up, a best-of-N, and a result
  that escapes.** Without those four it measures the machine.

## Practice

- [ ] Drain a queue by calling `erase(begin())` in a loop and report the
      relocations; then drain it again without moving any element, and show that
      both drains produce the same total.
- [ ] Write a counted harness for an algorithm of your own and report its
      empirical exponent, the way the first block in this chapter does.
- [ ] Implement a dynamic array whose capacity grows by one instead of doubling,
      and compare the total relocations for the same n.
- [ ] Compile the cache experiment at `-O1` and report whether either verdict
      changes; then explain what the answer says about the two thresholds.

## Solutions

:::solution Exercise 1

Keep the vector and move the head. Nothing in the container has to shift, because
nothing in the container is being removed — the elements before the head are
simply never read again:

```cpp run
@@QUEUE@@
```

```text
@@QUEUE_OUT@@
```

The two drains produce the same total, and one of them relocates 499,500
elements to do it while the other relocates none. 499,500 is n(n − 1)/2 for
n = 1000: the whole quadratic, hidden behind a call whose name does not mention
cost. When the head has moved far enough, a compaction — one `erase` of the
whole consumed prefix — costs O(n) once instead of O(n) per pop.

:::

:::solution Exercise 2

The cheapest algorithm to count is one you already have. A linear scan and a
binary search answer the same question about the same array, and the counts
differ by a factor of about fifty thousand:

```cpp run
@@SEARCH@@
```

```text
@@SEARCH_OUT@@
```

The linear scan makes 1,048,576 comparisons to find the last element — n, because
that is the worst case for a scan and the target was chosen to be the last one.
The binary search makes 20, which is ⌈log₂ n⌉ for n = 2²⁰. The exponent is not
something either program computes; it is what the two counts say when you divide
one by the other and take a logarithm.

:::

:::solution Exercise 3

The policy is the whole difference. Same type, same n, same final contents:

```cpp run
@@GROWTH@@
```

```text
@@GROWTH_OUT@@
```

Doubling relocates 1,023 elements; growing by one relocates 499,500. The second
policy is not a little worse — it is a different complexity class, because each
growth step now costs what the whole growth has cost so far, and those steps are
no longer rare. The amortised argument in the body of the chapter depends on the
growth being *multiplicative*; a fixed increment turns O(1) per append into O(n)
per append and O(n²) for the n appends.

:::

:::solution Exercise 4

Neither verdict changes:

```sh run-project
@@SH_OPTIMISED_O1@@
```

```text
@@OPTIMISED_O1_OUT@@
```

The answer says the two thresholds are coarse, and that is deliberate. The
sequential loop is faster than the strided one at every optimisation level — that
is a fact about the hardware — but *how much* faster is a fact about the
compiler, and it moves from about three to about twenty-six between `-O0` and
`-O2`. The verdict at 2x holds everywhere; the verdict at 16x holds only once
vectorisation begins. A threshold that never flips would be measuring the
compiler rather than the cache.

:::
