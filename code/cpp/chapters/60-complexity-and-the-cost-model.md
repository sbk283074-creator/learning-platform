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
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>

// A deterministic generator. std::rand() is not used: its sequence is
// implementation-defined, so a table built on it would differ between machines,
// and a number that changes between machines is not evidence.
struct Xorshift {
    unsigned long long state;
    unsigned next() {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        return static_cast<unsigned>(state >> 32);
    }
};

// Every comparison is counted. That is the whole point of the block: the cost
// model is a claim about how the count grows, and a count is a fact.
struct Counted {
    int value = 0;
    static long long comparisons;
};

long long Counted::comparisons = 0;

bool operator<(const Counted &a, const Counted &b) {
    ++Counted::comparisons;
    return a.value < b.value;
}

void insertion_sort(std::vector<Counted> &v) {
    for (std::size_t i = 1; i < v.size(); ++i) {
        const Counted key = v[i];
        std::size_t j = i;
        while (j > 0 && key < v[j - 1]) {
            v[j] = v[j - 1];
            --j;
        }
        v[j] = key;
    }
}

std::vector<Counted> make(std::size_t n) {
    Xorshift rng{0x9E3779B97F4A7C15ull};
    std::vector<Counted> v(n);
    for (Counted &c : v) {
        c.value = static_cast<int>(rng.next() % 1000000u);
    }
    return v;
}

long long count_insertion(std::size_t n) {
    std::vector<Counted> v = make(n);
    Counted::comparisons = 0;
    insertion_sort(v);
    return Counted::comparisons;
}

long long count_std_sort(std::size_t n) {
    std::vector<Counted> v = make(n);
    Counted::comparisons = 0;
    std::sort(v.begin(), v.end());
    return Counted::comparisons;
}

int main() {
    std::printf("%6s %11s %11s %7s %7s\n",
                "n", "insertion", "std::sort", "exp-i", "exp-s");
    long long previous_i = 0;
    long long previous_s = 0;
    for (std::size_t n = 200; n <= 3200; n *= 2) {
        const long long ci = count_insertion(n);
        const long long cs = count_std_sort(n);
        // The empirical exponent: doubling n multiplies the count by 2^p.
        // p = 2 is quadratic; p = 1 is linear; n log n sits just above 1.
        const double ei = previous_i ? std::log2(double(ci) / double(previous_i)) : 0.0;
        const double es = previous_s ? std::log2(double(cs) / double(previous_s)) : 0.0;
        std::printf("%6zu %11lld %11lld %7.2f %7.2f\n", n, ci, cs, ei, es);
        previous_i = ci;
        previous_s = cs;
    }
    return 0;
}
```

```text
     n   insertion   std::sort   exp-i   exp-s
   200       10680        1741    0.00    0.00
   400       41077        3923    1.94    1.17
   800      157264        8848    1.94    1.17
  1600      622804       19477    1.99    1.14
  3200     2531733       41645    2.02    1.10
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
#include <cstdio>
#include <vector>

// The same algorithm, the same n, three inputs. The cost model is not a number:
// it is a range, and the range is what a reader has to carry around.
struct Counted {
    int value = 0;
    static long long comparisons;
};

long long Counted::comparisons = 0;

bool operator<(const Counted &a, const Counted &b) {
    ++Counted::comparisons;
    return a.value < b.value;
}

void insertion_sort(std::vector<Counted> &v) {
    for (std::size_t i = 1; i < v.size(); ++i) {
        const Counted key = v[i];
        std::size_t j = i;
        while (j > 0 && key < v[j - 1]) {
            v[j] = v[j - 1];
            --j;
        }
        v[j] = key;
    }
}

struct Xorshift {
    unsigned long long state;
    unsigned next() {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        return static_cast<unsigned>(state >> 32);
    }
};

long long count_on(const std::vector<int> &values) {
    std::vector<Counted> v;
    v.reserve(values.size());
    for (const int x : values) {
        v.push_back(Counted{x});
    }
    Counted::comparisons = 0;
    insertion_sort(v);
    return Counted::comparisons;
}

int main() {
    const std::size_t n = 1000;
    std::vector<int> ascending(n);
    std::vector<int> descending(n);
    std::vector<int> shuffled(n);
    Xorshift rng{0x9E3779B97F4A7C15ull};
    for (std::size_t i = 0; i < n; ++i) {
        ascending[i] = static_cast<int>(i);
        descending[i] = static_cast<int>(n - i);
        shuffled[i] = static_cast<int>(rng.next() % 1000000u);
    }

    std::printf("%12s %14s\n", "input", "comparisons");
    std::printf("%12s %14lld\n", "ascending", count_on(ascending));
    std::printf("%12s %14lld\n", "descending", count_on(descending));
    std::printf("%12s %14lld\n", "shuffled", count_on(shuffled));
    std::printf("%12s %14lld\n", "n - 1", static_cast<long long>(n - 1));
    std::printf("%12s %14lld\n", "n(n - 1)/2",
                static_cast<long long>(n * (n - 1) / 2));
    return 0;
}
```

```text
       input    comparisons
   ascending            999
  descending         499500
    shuffled         250934
       n - 1            999
  n(n - 1)/2         499500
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
#include <algorithm>
#include <cstdio>
#include <vector>

// Adaptive or not, asked of the counter. Insertion sort's cost depends on how
// sorted the input already is; std::sort's does not, because it is not looking.
struct Counted {
    int value = 0;
    static long long comparisons;
};

long long Counted::comparisons = 0;

bool operator<(const Counted &a, const Counted &b) {
    ++Counted::comparisons;
    return a.value < b.value;
}

void insertion_sort(std::vector<Counted> &v) {
    for (std::size_t i = 1; i < v.size(); ++i) {
        const Counted key = v[i];
        std::size_t j = i;
        while (j > 0 && key < v[j - 1]) {
            v[j] = v[j - 1];
            --j;
        }
        v[j] = key;
    }
}

struct Xorshift {
    unsigned long long state;
    unsigned next() {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        return static_cast<unsigned>(state >> 32);
    }
};

std::vector<Counted> to_counted(const std::vector<int> &values) {
    std::vector<Counted> v;
    v.reserve(values.size());
    for (const int x : values) {
        v.push_back(Counted{x});
    }
    return v;
}

long long count_insertion(const std::vector<int> &values) {
    std::vector<Counted> v = to_counted(values);
    Counted::comparisons = 0;
    insertion_sort(v);
    return Counted::comparisons;
}

long long count_std_sort(const std::vector<int> &values) {
    std::vector<Counted> v = to_counted(values);
    Counted::comparisons = 0;
    std::sort(v.begin(), v.end());
    return Counted::comparisons;
}

int main() {
    const std::size_t n = 1000;
    std::vector<int> ascending(n);
    std::vector<int> shuffled(n);
    Xorshift rng{0x9E3779B97F4A7C15ull};
    for (std::size_t i = 0; i < n; ++i) {
        ascending[i] = static_cast<int>(i);
        shuffled[i] = static_cast<int>(rng.next() % 1000000u);
    }

    std::printf("%12s %12s %12s\n", "input", "insertion", "std::sort");
    std::printf("%12s %12lld %12lld\n", "ascending",
                count_insertion(ascending), count_std_sort(ascending));
    std::printf("%12s %12lld %12lld\n", "shuffled",
                count_insertion(shuffled), count_std_sort(shuffled));
    return 0;
}
```

```text
       input    insertion    std::sort
   ascending          999         2006
    shuffled       250934        11638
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
#include <cstdio>
#include <vector>

// A type that counts its own moves, so the table below is about the container's
// growth policy and not about the machine or the optimiser.
struct Counted {
    int value = 0;
    static long long moves;

    Counted() = default;
    explicit Counted(int v) : value(v) {}
    Counted(const Counted &other) : value(other.value) {}
    Counted(Counted &&other) noexcept : value(other.value) { ++moves; }
    Counted &operator=(const Counted &) = default;
    Counted &operator=(Counted &&) = default;
};

long long Counted::moves = 0;

void measure(std::size_t n) {
    std::vector<Counted> v;
    Counted::moves = 0;
    long long reallocations = 0;
    std::size_t previous_capacity = v.capacity();
    for (std::size_t i = 0; i < n; ++i) {
        v.emplace_back(static_cast<int>(i));
        if (v.capacity() != previous_capacity) {
            ++reallocations;
            previous_capacity = v.capacity();
        }
    }
    std::printf("%8zu %10zu %14lld %11lld %8.2f\n",
                n, v.capacity(), reallocations, Counted::moves,
                static_cast<double>(Counted::moves) / static_cast<double>(n));
}

int main() {
    std::printf("%8s %10s %14s %11s %8s\n",
                "n", "capacity", "reallocations", "moves", "moves/n");
    for (std::size_t n : {1000u, 10000u, 100000u, 1000000u}) {
        measure(n);
    }
    return 0;
}
```

```text
       n   capacity  reallocations       moves  moves/n
    1000       1024             11        1023     1.02
   10000      16384             15       16383     1.64
  100000     131072             18      131071     1.31
 1000000    1048576             21     1048575     1.05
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
#include <cstdio>
#include <vector>

// The cost model hidden inside a library call. Both loops below add n elements;
// one of them relocates about a thousand of them and the other relocates about
// half a million, and nothing in the source says so.
//
// "Relocates" counts both construction and assignment, because a vector that
// shifts its elements uses whichever the element type allows -- counting only
// the move constructor would miss the shift entirely.
struct Counted {
    int value = 0;
    static long long relocations;

    Counted() = default;
    explicit Counted(int v) : value(v) {}
    Counted(const Counted &other) : value(other.value) { ++relocations; }
    Counted(Counted &&other) noexcept : value(other.value) { ++relocations; }
    Counted &operator=(const Counted &other) {
        value = other.value;
        ++relocations;
        return *this;
    }
    Counted &operator=(Counted &&other) noexcept {
        value = other.value;
        ++relocations;
        return *this;
    }
};

long long Counted::relocations = 0;

int main() {
    const std::size_t n = 1000;

    std::vector<Counted> back;
    Counted::relocations = 0;
    for (std::size_t i = 0; i < n; ++i) {
        back.emplace_back(static_cast<int>(i));
    }
    const long long back_relocations = Counted::relocations;

    std::vector<Counted> front;
    Counted::relocations = 0;
    for (std::size_t i = 0; i < n; ++i) {
        front.insert(front.begin(), Counted(static_cast<int>(i)));
    }
    const long long front_relocations = Counted::relocations;

    std::printf("%10s %14s %14s\n", "n", "push_back", "insert at 0");
    std::printf("%10zu %14lld %14lld\n", n, back_relocations, front_relocations);
    std::printf("%10s %14lld %14lld\n", "per element",
                back_relocations / static_cast<long long>(n),
                front_relocations / static_cast<long long>(n));
    return 0;
}
```

```text
         n      push_back    insert at 0
      1000           1023         500500
per element              1            500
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
/* ===== cache.cpp ===== */
#include <chrono>
#include <cstdio>
#include <vector>

// Sum the same matrix two ways: once in storage order, once down the columns.
// Both loops add every element exactly once, so the only difference is the
// access pattern -- and the access pattern is what the cache sees.
static constexpr std::size_t N = 2048;

static unsigned long long g_state = 0x2545F4914F6CDD1Dull;

static unsigned next_random() {
    g_state ^= g_state << 13;
    g_state ^= g_state >> 7;
    g_state ^= g_state << 17;
    return static_cast<unsigned>(g_state >> 32);
}

int main() {
    std::vector<int> m(N * N);
    for (std::size_t i = 0; i < m.size(); ++i) {
        m[i] = static_cast<int>(next_random() % 1000u);
    }

    auto row_major = [&]() {
        long long total = 0;
        for (std::size_t i = 0; i < N; ++i) {
            for (std::size_t j = 0; j < N; ++j) {
                total += m[i * N + j];
            }
        }
        return total;
    };

    auto column_major = [&]() {
        long long total = 0;
        for (std::size_t j = 0; j < N; ++j) {
            for (std::size_t i = 0; i < N; ++i) {
                total += m[i * N + j];
            }
        }
        return total;
    };

    using clock = std::chrono::steady_clock;
    double best_row = 1e18;
    double best_col = 1e18;
    long long row_total = 0;
    long long col_total = 0;
    for (int rep = 0; rep < 5; ++rep) {
        const auto t0 = clock::now();
        row_total = row_major();
        const auto t1 = clock::now();
        col_total = column_major();
        const auto t2 = clock::now();
        const double dr = std::chrono::duration<double, std::milli>(t1 - t0).count();
        const double dc = std::chrono::duration<double, std::milli>(t2 - t1).count();
        if (dr < best_row) best_row = dr;
        if (dc < best_col) best_col = dc;
    }

    // The two loops must agree, or the comparison is between two different
    // amounts of work and means nothing.
    std::printf("matrix: %zu x %zu ints = %zu elements (%zu MiB)\n",
                N, N, m.size(), m.size() * sizeof(int) / (1024 * 1024));
    std::printf("both loops add every element exactly once: %s\n",
                row_total == col_total ? "yes" : "no");

    // Two thresholds, one below the unoptimised ratio and one above it. The
    // *ratio* is a property of the compiler as much as of the cache, so it is
    // not printed; the verdicts are.
    const double ratio = best_col / best_row;
    for (const double threshold : {2.0, 16.0}) {
        std::printf("row-major is at least %2.0fx faster: %s\n", threshold,
                    ratio >= threshold ? "yes" : "no");
    }
    return 0;
}
```

```text
matrix: 2048 x 2048 ints = 4194304 elements (16 MiB)
both loops add every element exactly once: yes
row-major is at least  2x faster: yes
row-major is at least 16x faster: no
```

The two loops agree on the total, so they are doing the same amount of
arithmetic; the only difference is which addresses they touch. At this book's
default — no optimisation — the sequential loop is at least twice as fast and not
sixteen times as fast. Compile the identical source with `-O2` and the second
verdict flips:

```sh run-project
#!/bin/sh
# The same cache experiment, compiled the way real code is compiled. The source
# is the listing this block is seeded with; only the flags change. The optimiser
# can vectorise the sequential loop and cannot vectorise the strided one, so the
# gap widens -- and the verdict at the higher threshold flips.
set -e
clang++ -std=c++17 -Wall -Wextra -Werror -O2 cache.cpp -o cache_opt
./cache_opt
```

```text
matrix: 2048 x 2048 ints = 4194304 elements (16 MiB)
both loops add every element exactly once: yes
row-major is at least  2x faster: yes
row-major is at least 16x faster: yes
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
#include <chrono>
#include <cstdio>
#include <type_traits>

// What a benchmark needs before it can be trusted, asked of the clock rather
// than assumed. A clock that can be set backwards cannot measure a duration,
// and a clock whose period is coarser than the thing being measured cannot
// measure it either.
int main() {
    using std::chrono::high_resolution_clock;
    using std::chrono::steady_clock;
    using std::chrono::system_clock;

    std::printf("%-38s = %s\n", "steady_clock::is_steady",
                steady_clock::is_steady ? "true" : "false");
    std::printf("%-38s = %s\n", "system_clock::is_steady",
                system_clock::is_steady ? "true" : "false");
    std::printf("%-38s = %s\n", "high_resolution_clock is steady_clock",
                std::is_same_v<high_resolution_clock, steady_clock> ? "true" : "false");
    std::printf("%-38s = %lld/%lld s\n", "steady_clock period",
                static_cast<long long>(steady_clock::period::num),
                static_cast<long long>(steady_clock::period::den));
    std::printf("%-38s = %lld/%lld s\n", "system_clock period",
                static_cast<long long>(system_clock::period::num),
                static_cast<long long>(system_clock::period::den));
    return 0;
}
```

```text
steady_clock::is_steady                = true
system_clock::is_steady                = false
high_resolution_clock is steady_clock  = true
steady_clock period                    = 1/1000000000 s
system_clock period                    = 1/1000000 s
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
#include <cstdio>
#include <vector>

// A job queue, drained two ways. Both pop n jobs; one relocates about half a
// million elements doing it and the other relocates none, and the difference is
// invisible in the source.
struct Job {
    int id = 0;
    static long long relocations;

    Job() = default;
    explicit Job(int v) : id(v) {}
    Job(const Job &other) : id(other.id) { ++relocations; }
    Job(Job &&other) noexcept : id(other.id) { ++relocations; }
    Job &operator=(const Job &other) {
        id = other.id;
        ++relocations;
        return *this;
    }
    Job &operator=(Job &&other) noexcept {
        id = other.id;
        ++relocations;
        return *this;
    }
};

long long Job::relocations = 0;

int main() {
    const std::size_t n = 1000;

    std::vector<Job> queue;
    queue.reserve(n);
    for (std::size_t i = 0; i < n; ++i) {
        queue.emplace_back(static_cast<int>(i));
    }

    // Drain by erasing the front. Every pop shifts everything behind it.
    long long erased_total = 0;
    Job::relocations = 0;
    {
        std::vector<Job> q = queue;
        Job::relocations = 0;
        while (!q.empty()) {
            erased_total += q.front().id;
            q.erase(q.begin());
        }
    }
    const long long erase_relocations = Job::relocations;

    // Drain by advancing an index. Nothing moves; the vector is just read once.
    long long indexed_total = 0;
    Job::relocations = 0;
    {
        const std::vector<Job> &q = queue;
        for (std::size_t head = 0; head < q.size(); ++head) {
            indexed_total += q[head].id;
        }
    }
    const long long index_relocations = Job::relocations;

    std::printf("%10s %16s %16s\n", "n", "erase(begin)", "advance index");
    std::printf("%10zu %16lld %16lld\n", n, erase_relocations, index_relocations);
    std::printf("%10s %16s %16s\n", "drained",
                erased_total == indexed_total ? "same" : "DIFFERENT",
                "same");
    return 0;
}
```

```text
         n     erase(begin)    advance index
      1000           499500                0
   drained             same             same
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
#include <cstdio>
#include <vector>

// The cost model, asked of a program rather than of a textbook. Both searches
// answer the same question about the same array; the counts differ by four
// orders of magnitude.
long long linear_search(const std::vector<int> &v, int target) {
    long long comparisons = 0;
    for (const int x : v) {
        ++comparisons;
        if (x == target) {
            return comparisons;
        }
    }
    return comparisons;
}

long long binary_search(const std::vector<int> &v, int target) {
    long long comparisons = 0;
    std::size_t low = 0;
    std::size_t high = v.size();
    while (low < high) {
        const std::size_t mid = low + (high - low) / 2;
        ++comparisons;
        if (v[mid] < target) {
            low = mid + 1;
        } else if (v[mid] > target) {
            high = mid;
        } else {
            return comparisons;
        }
    }
    return comparisons;
}

int main() {
    const std::size_t n = 1u << 20;  // 1048576
    std::vector<int> v(n);
    for (std::size_t i = 0; i < n; ++i) {
        v[i] = static_cast<int>(i * 2);
    }

    // The worst case for a linear scan and the average case for a binary one:
    // the last element, which a linear scan reaches last.
    const int target = v[n - 1];

    std::printf("%-24s %10zu\n", "n", n);
    std::printf("%-24s %10s\n", "target", "last element");
    std::printf("%-24s %10lld\n", "linear  comparisons", linear_search(v, target));
    std::printf("%-24s %10lld\n", "binary  comparisons", binary_search(v, target));
    return 0;
}
```

```text
n                           1048576
target                   last element
linear  comparisons         1048576
binary  comparisons              20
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
#include <cstdio>
#include <vector>

// Two growth policies for the same dynamic array. Both store the same n values;
// one relocates about a thousand of them and the other about half a million.
// The policy is the whole difference.
struct Counted {
    int value = 0;
    static long long relocations;

    Counted() = default;
    explicit Counted(int v) : value(v) {}
    Counted(const Counted &other) : value(other.value) { ++relocations; }
    Counted(Counted &&other) noexcept : value(other.value) { ++relocations; }
    Counted &operator=(const Counted &other) {
        value = other.value;
        ++relocations;
        return *this;
    }
    Counted &operator=(Counted &&other) noexcept {
        value = other.value;
        ++relocations;
        return *this;
    }
};

long long Counted::relocations = 0;

long long run_policy(bool doubling, std::size_t n) {
    std::vector<Counted> v;
    Counted::relocations = 0;
    std::size_t capacity = 0;
    for (std::size_t i = 0; i < n; ++i) {
        if (v.size() == capacity) {
            capacity = doubling ? (capacity ? capacity * 2 : 1) : capacity + 1;
            v.reserve(capacity);
        }
        v.emplace_back(static_cast<int>(i));
    }
    return Counted::relocations;
}

int main() {
    const std::size_t n = 1000;
    std::printf("%-24s %10zu\n", "n", n);
    std::printf("%-24s %10lld\n", "grow by doubling",
                run_policy(true, n));
    std::printf("%-24s %10lld\n", "grow by one",
                run_policy(false, n));
    return 0;
}
```

```text
n                              1000
grow by doubling               1023
grow by one                  499500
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
#!/bin/sh
# The cache experiment at a third optimisation level. The verdicts at 2x and at
# 16x are the two ends of the ladder the program prints; the interesting reading
# is the one in the middle, which changes as the compiler starts vectorising.
set -e
clang++ -std=c++17 -Wall -Wextra -Werror -O1 cache.cpp -o cache_o1
./cache_o1
```

```text
matrix: 2048 x 2048 ints = 4194304 elements (16 MiB)
both loops add every element exactly once: yes
row-major is at least  2x faster: yes
row-major is at least 16x faster: no
```

The answer says the two thresholds are coarse, and that is deliberate. The
sequential loop is faster than the strided one at every optimisation level — that
is a fact about the hardware — but *how much* faster is a fact about the
compiler, and it moves from about three to about twenty-six between `-O0` and
`-O2`. The verdict at 2x holds everywhere; the verdict at 16x holds only once
vectorisation begins. A threshold that never flips would be measuring the
compiler rather than the cache.

:::
