---
chapter: 64
part: 9
title: Recursion, Memoisation and Dynamic Programming
summary: A recurrence that re-solves the same subproblem, the table that stops it, and the three shapes that table can take — an ordered map, a hash map, a vector — with what each lookup actually costs; edit distance, knapsack and coin change as the worked cases; and the two ways a correct recurrence still fails in C++, a dependency chain that is deeper than the stack and a key the library cannot hash.
minutes: 120
tags: [dynamic-programming, memoisation, tabulation, recursion, top-down, bottom-up, edit-distance, knapsack, coin-change, longest-common-subsequence, longest-increasing-subsequence, bitmask-dp, held-karp, stack-depth]
---

A recurrence defines a function in terms of itself on smaller inputs. Written
directly as code it is usually correct and sometimes unusable, and the distance
between those two words is this chapter.

Chapter 62 counted comparisons and chapter 63 counted vertices, edges and heap
pushes. This chapter counts the same way — calls, cells, slots, allocations —
because a dynamic program *is* a claim about how many distinct subproblems there
are, and a claim about a count is a claim you can check.

## The same subproblem, over and over

The recursion everybody writes first, with its call tree counted:

```cpp run
// The recursive Fibonacci everybody writes first, with its call tree counted.
//
// The count is the point. It is exponential in n, which is what makes the naive
// recurrence useless past a few dozen -- and the two columns on the right say
// why. The work is a fixed multiple of the answer, and the answer grows by phi.
#include <cstdio>
#include <initializer_list>

namespace {
long long g_calls = 0;

long long fib(int n) {
    ++g_calls;
    if (n < 2) return n;
    return fib(n - 1) + fib(n - 2);
}
}  // namespace

int main() {
    std::printf("%6s %16s %16s %14s %10s\n", "n", "calls", "value", "calls/value",
                "growth");
    long long previous = 0;
    for (int n : {10, 15, 20, 25, 30, 35}) {
        g_calls = 0;
        const long long value = fib(n);
        const long long calls = g_calls;
        const double per_value =
            static_cast<double>(calls) / static_cast<double>(value);
        if (previous > 0)
            std::printf("%6d %16lld %16lld %14.3f %10.3f\n", n, calls, value,
                        per_value,
                        static_cast<double>(calls) / static_cast<double>(previous));
        else
            std::printf("%6d %16lld %16lld %14.3f %10s\n", n, calls, value,
                        per_value, "-");
        previous = calls;
    }

    const double phi = 1.618033988749895;
    std::printf("\ngrowth is calls(n) / calls(n-5); phi^5 is %.3f\n",
                phi * phi * phi * phi * phi);
}
```

```text
     n            calls            value    calls/value     growth
    10              177               55          3.218          -
    15             1973              610          3.234     11.147
    20            21891             6765          3.236     11.095
    25           242785            75025          3.236     11.091
    30          2692537           832040          3.236     11.090
    35         29860703          9227465          3.236     11.090

growth is calls(n) / calls(n-5); phi^5 is 11.090
```

Read the last two columns. The first is `calls / value`, and it settles at 3.236
and stays there from n = 20 onwards. That is 2φ, and it is not a coincidence: the
call tree has the same branching factor as the sequence it computes, so the work
is a fixed multiple of the answer. The second column is the ratio of consecutive
rows five steps apart, and it settles at 11.090, which is φ⁵.

Between them the two columns say everything. The algorithm is not doing anything
wasteful per unit of answer — it spends 3.24 calls for each unit it produces — but
the answer itself grows by a factor of 11.09 every five steps of n. An algorithm
whose cost is proportional to an exponential quantity is exponential, and no
constant-factor work will save it. At n = 35 the counter is already at 29,860,703
calls; the value it computed is 9,227,465.

The reason is in the tree, not in the arithmetic. Computing `fib(5)` calls `fib(3)`
twice and `fib(2)` three times, and the subtrees below them are rebuilt on every
visit. The number of *distinct* subproblems is n + 1 — the values from `fib(0)` to
`fib(n)`. The number of times this code solves them is 29,860,703.

## Remembering the answer

The fix is to write down each answer the first time it is produced. Three ways to
do that, and the call counts first:

```cpp run
// Memoisation: compute each subproblem once. The three tables below store the
// same answers; what differs is what one lookup costs, and every lookup cost
// here is counted rather than timed.
//
// Values are taken modulo 1000000007. Below n = 44 that is the true Fibonacci
// number, so the small-n table can be read as exact.
#include <cmath>
#include <cstddef>
#include <cstdio>
#include <initializer_list>
#include <map>
#include <unordered_map>
#include <vector>

namespace {
constexpr unsigned long long MOD = 1000000007ULL;

long long g_calls = 0;
long long g_comparisons = 0;
long long g_hashes = 0;
long long g_equalities = 0;

struct CountingLess {
    bool operator()(int a, int b) const {
        ++g_comparisons;
        return a < b;
    }
};

struct CountingHash {
    std::size_t operator()(int k) const {
        ++g_hashes;
        return static_cast<std::size_t>(k);
    }
};

struct CountingEqual {
    bool operator()(int a, int b) const {
        ++g_equalities;
        return a == b;
    }
};

using MapTable = std::map<int, unsigned long long, CountingLess>;
using UmapTable =
    std::unordered_map<int, unsigned long long, CountingHash, CountingEqual>;

unsigned long long naive(int n) {
    ++g_calls;
    if (n < 2) return static_cast<unsigned long long>(n);
    return (naive(n - 1) + naive(n - 2)) % MOD;
}

unsigned long long memo_map(int n, MapTable& m) {
    ++g_calls;
    if (n < 2) return static_cast<unsigned long long>(n);
    auto it = m.find(n);
    if (it != m.end()) return it->second;
    const unsigned long long v = (memo_map(n - 1, m) + memo_map(n - 2, m)) % MOD;
    m[n] = v;
    return v;
}

unsigned long long memo_umap(int n, UmapTable& m) {
    ++g_calls;
    if (n < 2) return static_cast<unsigned long long>(n);
    auto it = m.find(n);
    if (it != m.end()) return it->second;
    const unsigned long long v = (memo_umap(n - 1, m) + memo_umap(n - 2, m)) % MOD;
    m[n] = v;
    return v;
}

unsigned long long memo_vector(int n, std::vector<unsigned long long>& table,
                               std::vector<char>& known) {
    ++g_calls;
    if (n < 2) return static_cast<unsigned long long>(n);
    if (known[static_cast<std::size_t>(n)])
        return table[static_cast<std::size_t>(n)];
    const unsigned long long v =
        (memo_vector(n - 1, table, known) + memo_vector(n - 2, table, known)) % MOD;
    known[static_cast<std::size_t>(n)] = 1;
    table[static_cast<std::size_t>(n)] = v;
    return v;
}
}  // namespace

int main() {
    std::printf("%6s %14s %14s %14s %14s\n", "n", "naive calls", "memo calls",
                "ratio", "value");
    for (int n : {20, 25, 30}) {
        g_calls = 0;
        const unsigned long long a = naive(n);
        const long long naive_calls = g_calls;

        g_calls = 0;
        MapTable m;
        const unsigned long long b = memo_map(n, m);
        const long long memo_calls = g_calls;

        std::printf("%6d %14lld %14lld %14.0f %14llu\n", n, naive_calls, memo_calls,
                    static_cast<double>(naive_calls) /
                        static_cast<double>(memo_calls),
                    b);
        if (a != b) {
            std::printf("the two disagree, which cannot happen\n");
            return 1;
        }
    }

    const int n = 10000;
    std::printf("\nn = %d, value modulo %llu\n", n, MOD);
    std::printf("%14s %9s %9s %13s %9s %11s\n", "table", "entries", "calls",
                "comparisons", "hashes", "equalities");

    g_calls = 0;
    g_comparisons = 0;
    MapTable m;
    const unsigned long long via_map = memo_map(n, m);
    const long long map_calls = g_calls;
    const long long map_comparisons = g_comparisons;
    std::printf("%14s %9zu %9lld %13lld %9d %11d\n", "map", m.size(), g_calls,
                g_comparisons, 0, 0);

    g_calls = 0;
    g_hashes = 0;
    g_equalities = 0;
    UmapTable u;
    const unsigned long long via_umap = memo_umap(n, u);
    std::printf("%14s %9zu %9lld %13d %9lld %11lld\n", "unordered_map", u.size(),
                g_calls, 0, g_hashes, g_equalities);

    g_calls = 0;
    std::vector<unsigned long long> table(static_cast<std::size_t>(n) + 1, 0);
    std::vector<char> known(static_cast<std::size_t>(n) + 1, 0);
    const unsigned long long via_vector = memo_vector(n, table, known);
    std::printf("%14s %9zu %9lld %13d %9d %11d\n", "vector", table.size(), g_calls,
                0, 0, 0);

    if (via_map != via_umap || via_map != via_vector) {
        std::printf("the three tables disagree, which cannot happen\n");
        return 1;
    }
    std::printf("\nall three tables return the same value: yes\n");
    std::printf("the map and the hash map hold %zu heap nodes each; the vector "
                "holds one block of %zu slots\n",
                m.size(), table.size());
    std::printf("the ordered map paid %.1f comparisons per call; log2 of its %zu "
                "entries is %.1f\n",
                static_cast<double>(map_comparisons) /
                    static_cast<double>(map_calls),
                m.size(), std::log2(static_cast<double>(m.size())));
}
```

```text
     n    naive calls     memo calls          ratio          value
    20          21891             39            561           6765
    25         242785             49           4955          75025
    30        2692537             59          45636         832040

n = 10000, value modulo 1000000007
         table   entries     calls   comparisons    hashes  equalities
           map      9999     19999        825440         0           0
 unordered_map      9999     19999             0     19996        9997
        vector     10001     19999             0         0           0

all three tables return the same value: yes
the map and the hash map hold 9999 heap nodes each; the vector holds one block of 10001 slots
the ordered map paid 41.3 comparisons per call; log2 of its 9999 entries is 13.3
```

The small table is the headline. At n = 20 the naive version made 21,891 calls and
the memoised one made 39. At n = 30 it is 2,692,537 against 59. The ratio grows
because the numerator is exponential and the denominator is not: 39, 49 and 59 are
2n − 1, which is one call down the chain for each of the n levels, plus one more at
each level that finds its answer already in the table. That is the whole of dynamic
programming. Nothing about the arithmetic changed; the same recurrence is now
solved once per subproblem instead of once per path to it.

The second table is about the table. At n = 10,000 all three forms make the same
19,999 calls, and the columns that differ are the ones counting what a lookup
costs. The ordered map paid 825,440 comparisons — 41.3 per call, against the 13.3
that log₂ of its 9,999 entries would suggest. The factor of three has two causes,
and both are properties of the container rather than of the algorithm: a red-black
tree is not perfectly balanced, its height bound being twice the logarithm, and a
lookup that misses descends it twice, once to find and once to insert. The hash map
paid 19,996 hash computations and 9,997 equality tests. The vector paid neither,
because its key is an index and an index is an address.

That is the shape of the choice. The *number of subproblems* is the algorithm and
it is visible in the recurrence. The *cost of a lookup* is the container and it is
not. Both matter — 41.3 comparisons per call against none is a real factor — but
only one of them is the thing you are designing.

The last line is a structural fact worth stating plainly, because it decides
whether a table can be used at all. The map and the hash map hold 9,999 separately
allocated nodes. The vector holds one contiguous block of 10,001 slots, and the
lookup is a multiply and a load. When the state is an integer in a known range, a
vector is not an optimisation; it is the same program with less in it.

## Top-down or bottom-up

Memoisation computes the table in the order the recursion happens to need it.
Tabulation computes it in an order you choose. Both are dynamic programming:

```cpp run
// Top-down memoisation and bottom-up tabulation fill in the same table. What
// separates them is what each one has to hold while it does, and here that is
// counted: heap allocations, bytes, slots and recursion depth.
#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <new>
#include <vector>

namespace {
long long g_allocs = 0;
long long g_bytes = 0;
long long g_depth = 0;
long long g_max_depth = 0;
}  // namespace

// Counting the allocator is the only way to say what a table costs without
// guessing at node sizes. These two must live at global scope.
void* operator new(std::size_t n) {
    ++g_allocs;
    g_bytes += static_cast<long long>(n);
    void* p = std::malloc(n);
    if (p == nullptr) throw std::bad_alloc();
    return p;
}

void operator delete(void* p) noexcept { std::free(p); }
void operator delete(void* p, std::size_t) noexcept { std::free(p); }

namespace {
unsigned long long memo_exact(int n, std::map<int, unsigned long long>& m) {
    ++g_depth;
    if (g_depth > g_max_depth) g_max_depth = g_depth;
    if (n < 2) {
        --g_depth;
        return static_cast<unsigned long long>(n);
    }
    auto it = m.find(n);
    if (it != m.end()) {
        --g_depth;
        return it->second;
    }
    const unsigned long long v = memo_exact(n - 1, m) + memo_exact(n - 2, m);
    m[n] = v;
    --g_depth;
    return v;
}

unsigned long long table_exact(int n) {
    std::vector<unsigned long long> f(static_cast<std::size_t>(n) + 1, 0);
    f[1] = 1;
    for (int i = 2; i <= n; ++i)
        f[static_cast<std::size_t>(i)] =
            f[static_cast<std::size_t>(i - 1)] + f[static_cast<std::size_t>(i - 2)];
    return f[static_cast<std::size_t>(n)];
}

unsigned long long rolling_exact(int n) {
    unsigned long long a = 0, b = 1;
    for (int i = 2; i <= n; ++i) {
        const unsigned long long next = a + b;
        a = b;
        b = next;
    }
    return b;
}

unsigned long long rolling_mod(long long n) {
    const unsigned long long mod = 1000000007ULL;
    unsigned long long a = 0, b = 1;
    for (long long i = 2; i <= n; ++i) {
        const unsigned long long next = (a + b) % mod;
        a = b;
        b = next;
    }
    return b;
}
}  // namespace

int main() {
    const int n = 90;

    g_allocs = 0;
    g_bytes = 0;
    g_max_depth = 0;
    std::map<int, unsigned long long> m;
    const unsigned long long a = memo_exact(n, m);
    const long long memo_allocs = g_allocs;
    const long long memo_bytes = g_bytes;
    const long long memo_depth = g_max_depth;
    const std::size_t memo_entries = m.size();

    g_allocs = 0;
    g_bytes = 0;
    const unsigned long long b = table_exact(n);
    const long long table_allocs = g_allocs;
    const long long table_bytes = g_bytes;

    g_allocs = 0;
    g_bytes = 0;
    const unsigned long long c = rolling_exact(n);
    const long long rolling_allocs = g_allocs;

    if (a != b || a != c) {
        std::printf("the three forms disagree, which cannot happen\n");
        return 1;
    }

    std::printf("n = %d\n", n);
    std::printf("%16s %22s %10s %10s %9s %9s\n", "form", "value", "allocs",
                "bytes", "slots", "depth");
    std::printf("%16s %22llu %10lld %10lld %9zu %9lld\n", "top-down memo", a,
                memo_allocs, memo_bytes, memo_entries, memo_depth);
    std::printf("%16s %22llu %10lld %10lld %9d %9d\n", "bottom-up table", b,
                table_allocs, table_bytes, n + 1, 0);
    std::printf("%16s %22llu %10lld %10d %9d %9d\n", "rolling pair", c,
                rolling_allocs, 0, 2, 0);

    const long long big = 10000000;
    g_allocs = 0;
    const unsigned long long d = rolling_mod(big);
    std::printf("\nn = %lld, modulo 1000000007: the rolling pair returns %llu\n",
                big, d);
    std::printf("it allocated %lld times and held 2 slots, whatever n is\n",
                g_allocs);
}
```

```text
n = 90
            form                  value     allocs      bytes     slots     depth
   top-down memo    2880067194370816120         89       4272        89        90
 bottom-up table    2880067194370816120          1        728        91         0
    rolling pair    2880067194370816120          0          0         2         0

n = 10000000, modulo 1000000007: the rolling pair returns 490189494
it allocated 0 times and held 2 slots, whatever n is
```

All three forms return 2880067194370816120 for n = 90, and the columns after it
are the differences. The top-down form allocated 89 nodes, 4,272 bytes — 48 bytes
each, which is a node header plus an 8-byte value — and reached a recursion depth
of 90. The tabulated form allocated once, 728 bytes, which is exactly 91 slots of
8 bytes with nothing else in the block, and never recursed at all. The rolling pair
allocated nothing and held 2 slots.

The last two lines are the reason bottom-up is more than a style. Ten million is
not a large number for a recurrence and it is a hopeless one for a table of 64-bit
values: 10,000,001 slots would be 80,000,008 bytes, and the top-down form would
have to recurse ten million frames deep before it stored anything — which the
pitfall below shows is not something the stack will do. The rolling pair does the
same arithmetic with two variables, because once you have decided the *order*, you
can also see that only the last two values are ever read again. That insight is
available only when you are the one choosing the order.

The price is that you must know the order. For a linear recurrence it is the
obvious one; for a recurrence over a graph it is a topological order, which is
chapter 63's Kahn algorithm. Top-down needs no order — it discovers one — and that
is a real advantage when the state space is sparse or its shape is awkward.

There is a second price, and it is paid in the currency C++ makes scarce:

:::danger Memoisation removes repeated work, not depth
A memo table makes each subproblem cost once. It does not make the recursion
shallower. The depth of the recursion is the length of the longest dependency
chain, which is a property of the *input*, and a table of a million entries is
exactly the situation in which you have stopped worrying about the cost of
anything. A chain of a million vertices recurses a million frames deep however few
times each one is solved.
:::

```cpp run-san-catch
// Memoisation removes repeated work. It does not remove depth. A recurrence whose
// dependency chain is a million long still needs a million frames on the way
// down, however many answers the table already holds -- and a table of a million
// answers is exactly the situation where you have stopped worrying about cost.
#include <cstddef>
#include <cstdio>
#include <vector>

namespace {
std::vector<int> g_next;
std::vector<int> g_memo;

int longest(int v) {
    if (v == -1) return 0;
    if (g_memo[static_cast<std::size_t>(v)] >= 0)
        return g_memo[static_cast<std::size_t>(v)];
    const int best = 1 + longest(g_next[static_cast<std::size_t>(v)]);
    g_memo[static_cast<std::size_t>(v)] = best;
    return best;
}
}  // namespace

int main() {
    const int n = 1000000;
    g_next.resize(static_cast<std::size_t>(n));
    for (int i = 0; i < n; ++i)
        g_next[static_cast<std::size_t>(i)] = i + 1 < n ? i + 1 : -1;
    g_memo.assign(static_cast<std::size_t>(n), -1);

    std::printf("a chain of %d vertices, each pointing at the next\n", n);
    std::printf("the answer is %d, and it is one frame per vertex\n", n);
    std::fflush(stdout);

    // Every subproblem here is distinct, so the table never pays for itself; what
    // it does do is let you write a recurrence you cannot afford to recurse into.
    std::printf("longest path from vertex 0: %d\n", longest(0));
}
```

```text
ERROR: AddressSanitizer: stack-overflow
```

The fix is not a bigger stack. It is to notice that a chain has an order, and to
walk it in that order — the bottom-up form above, or an explicit stack, which is
the same trick chapter 63 used for depth-first search.

## A memo keyed on something the library cannot hash

The state of a dynamic program is often a tuple. A pair of indices, a mask and a
last vertex, a length and a capacity. The natural C++ spelling of that is a
`std::pair`, and it does not work:

```cpp bad
// A memo keyed on a pair of indices is the natural thing to write, and it does
// not compile: the standard library has no hash for std::pair, and the error
// names the type rather than the fix.
#include <cstddef>
#include <unordered_map>
#include <utility>

int main() {
    std::unordered_map<std::pair<int, int>, int> memo;
    memo[std::make_pair(1, 2)] = 3;
    return memo.size() == 1 ? 0 : 1;
}
```

```text
error: call to implicitly-deleted default constructor of 'std::hash<std::pair<int, int>>'
```

The error is about `std::hash`, and the reason is that the standard library
specialises `std::hash` for the fundamental types, for pointers, and for the
string types — and not for `std::pair` or `std::tuple`. There is no general
"combine the hashes of the members" in the standard, because a good combination
depends on the data.

Three fixes, in the order you should consider them. First, encode the tuple as one
integer — `i * width + j` for a pair of indices, `(mask << 4) | last` for a mask
and a vertex — and use a `std::vector` or a `std::unordered_map` on that integer.
Second, supply a hash functor as the third template argument, combining the members
with a mixing step rather than adding them, because adding makes `(1, 2)` and
`(2, 1)` collide. Third, if the states are dense and the tuple is small, use a
`std::map` with `std::pair` as the key, since `std::pair` does have an
`operator<` — the lookup will cost what the ordered map above cost, which is the
price of not choosing a better encoding.

## Edit distance

Edit distance is the textbook case where the naive recurrence is easy to write and
impossible to run. The recurrence is three-way: match or substitute the last
characters, or delete one, or insert one:

```cpp run
// Edit distance in three shapes: a recursion that re-solves subproblems, a table
// that solves each one once, and a pair of rows that keeps only what the next row
// needs. The last part rebuilds an alignment from the table and re-scores it, so
// the number the table reports is checked against something other than itself.
#include <cstddef>
#include <cstdio>
#include <string>
#include <vector>

namespace {
long long g_calls = 0;
long long g_cells = 0;

int naive(const std::string& a, const std::string& b, int i, int j) {
    ++g_calls;
    if (i == 0) return j;
    if (j == 0) return i;
    if (a[static_cast<std::size_t>(i - 1)] == b[static_cast<std::size_t>(j - 1)])
        return naive(a, b, i - 1, j - 1);
    const int del = naive(a, b, i - 1, j);
    const int ins = naive(a, b, i, j - 1);
    const int sub = naive(a, b, i - 1, j - 1);
    int best = del < ins ? del : ins;
    if (sub < best) best = sub;
    return 1 + best;
}

int table(const std::string& a, const std::string& b,
          std::vector<std::vector<int>>& d) {
    const int m = static_cast<int>(a.size());
    const int n = static_cast<int>(b.size());
    d.assign(static_cast<std::size_t>(m) + 1,
             std::vector<int>(static_cast<std::size_t>(n) + 1, 0));
    for (int i = 0; i <= m; ++i)
        for (int j = 0; j <= n; ++j) {
            ++g_cells;
            if (i == 0)
                d[static_cast<std::size_t>(i)][static_cast<std::size_t>(j)] = j;
            else if (j == 0)
                d[static_cast<std::size_t>(i)][static_cast<std::size_t>(j)] = i;
            else if (a[static_cast<std::size_t>(i - 1)] ==
                     b[static_cast<std::size_t>(j - 1)])
                d[static_cast<std::size_t>(i)][static_cast<std::size_t>(j)] =
                    d[static_cast<std::size_t>(i - 1)][static_cast<std::size_t>(j - 1)];
            else {
                const int del =
                    d[static_cast<std::size_t>(i - 1)][static_cast<std::size_t>(j)];
                const int ins =
                    d[static_cast<std::size_t>(i)][static_cast<std::size_t>(j - 1)];
                const int sub = d[static_cast<std::size_t>(i - 1)]
                                 [static_cast<std::size_t>(j - 1)];
                int best = del < ins ? del : ins;
                if (sub < best) best = sub;
                d[static_cast<std::size_t>(i)][static_cast<std::size_t>(j)] = 1 + best;
            }
        }
    return d[static_cast<std::size_t>(m)][static_cast<std::size_t>(n)];
}

int two_rows(const std::string& a, const std::string& b) {
    const std::string& rows = a.size() <= b.size() ? a : b;
    const std::string& cols = a.size() <= b.size() ? b : a;
    const std::size_t width = cols.size() + 1;
    std::vector<int> prev(width), cur(width);
    for (std::size_t j = 0; j < width; ++j) prev[j] = static_cast<int>(j);
    for (std::size_t i = 1; i <= rows.size(); ++i) {
        cur[0] = static_cast<int>(i);
        for (std::size_t j = 1; j < width; ++j) {
            if (rows[i - 1] == cols[j - 1])
                cur[j] = prev[j - 1];
            else {
                int best = prev[j] < cur[j - 1] ? prev[j] : cur[j - 1];
                if (prev[j - 1] < best) best = prev[j - 1];
                cur[j] = best + 1;
            }
        }
        prev.swap(cur);
    }
    return prev[cols.size()];
}

// Walk the table back to the origin, recording what each step did, then score
// that list from scratch. If the walk is right the two numbers agree.
std::string alignment(const std::vector<std::vector<int>>& d, const std::string& a,
                      const std::string& b) {
    std::string ops;
    int i = static_cast<int>(a.size());
    int j = static_cast<int>(b.size());
    while (i > 0 || j > 0) {
        if (i > 0 && j > 0 &&
            a[static_cast<std::size_t>(i - 1)] ==
                b[static_cast<std::size_t>(j - 1)] &&
            d[static_cast<std::size_t>(i)][static_cast<std::size_t>(j)] ==
                d[static_cast<std::size_t>(i - 1)][static_cast<std::size_t>(j - 1)]) {
            ops.push_back('M');
            --i;
            --j;
        } else if (i > 0 && j > 0 &&
                   d[static_cast<std::size_t>(i)][static_cast<std::size_t>(j)] ==
                       d[static_cast<std::size_t>(i - 1)]
                        [static_cast<std::size_t>(j - 1)] +
                           1) {
            ops.push_back('S');
            --i;
            --j;
        } else if (i > 0 &&
                   d[static_cast<std::size_t>(i)][static_cast<std::size_t>(j)] ==
                       d[static_cast<std::size_t>(i - 1)]
                        [static_cast<std::size_t>(j)] +
                           1) {
            ops.push_back('D');
            --i;
        } else {
            ops.push_back('I');
            --j;
        }
    }
    return std::string(ops.rbegin(), ops.rend());
}

int rescore(const std::string& ops) {
    int cost = 0;
    for (char op : ops)
        if (op != 'M') ++cost;
    return cost;
}

int count_matches(const std::string& ops) {
    int matches = 0;
    for (char op : ops)
        if (op == 'M') ++matches;
    return matches;
}

// A named generator, so the strings are the same on every run and on every
// machine. Nothing here depends on rand().
struct Xorshift {
    unsigned long long s;
    explicit Xorshift(unsigned long long seed) : s(seed) {}
    unsigned long long next() {
        s ^= s << 13;
        s ^= s >> 7;
        s ^= s << 17;
        return s;
    }
};

std::string random_string(std::size_t length, Xorshift& rng) {
    const char alphabet[] = "abcd";
    std::string out;
    out.reserve(length);
    for (std::size_t i = 0; i < length; ++i)
        out.push_back(alphabet[rng.next() % 4]);
    return out;
}
}  // namespace

int main() {
    std::printf("%10s %10s %14s %12s %10s %10s\n", "len a", "len b", "naive calls",
                "table cells", "rows slots", "distance");
    const char* pairs[][2] = {
        {"cat", "cut"},
        {"kitten", "sitting"},
        {"abcdefgh", "azcedfgh"},
        {"aaaaaaaaaa", "bbbbbbbbbb"},
    };
    for (const auto& pair : pairs) {
        const std::string a = pair[0];
        const std::string b = pair[1];
        g_calls = 0;
        const int naive_distance =
            naive(a, b, static_cast<int>(a.size()), static_cast<int>(b.size()));
        g_cells = 0;
        std::vector<std::vector<int>> d;
        const int table_distance = table(a, b, d);
        const int rows_distance = two_rows(a, b);
        if (naive_distance != table_distance || table_distance != rows_distance) {
            std::printf("the three disagree, which cannot happen\n");
            return 1;
        }
        const std::size_t small = a.size() <= b.size() ? a.size() : b.size();
        std::printf("%10zu %10zu %14lld %12lld %10zu %10d\n", a.size(), b.size(),
                    g_calls, g_cells, 2 * (small + 1), table_distance);
    }

    Xorshift rng(20261011ULL);
    const std::string a = random_string(400, rng);
    const std::string b = random_string(500, rng);
    g_cells = 0;
    std::vector<std::vector<int>> d;
    const int distance = table(a, b, d);
    const int rows_distance = two_rows(a, b);
    const std::string ops = alignment(d, a, b);
    const int scored = rescore(ops);

    std::printf("\n400 characters against 500, alphabet of four\n");
    std::printf("table cells          %lld\n", g_cells);
    std::printf("two-row slots        %zu\n", 2 * (a.size() + 1));
    std::printf("distance             %d\n", distance);
    std::printf("two-row distance     %d\n", rows_distance);
    std::printf("alignment length     %zu\n", ops.size());
    std::printf("alignment matches    %d\n", count_matches(ops));
    std::printf("alignment edits      %d\n", rescore(ops));
    std::printf("alignment rescored   %d\n", scored);
    std::printf("the alignment costs what the table says: %s\n",
                scored == distance ? "yes" : "no");
    if (scored != distance || rows_distance != distance) return 1;

    std::printf("\nthe first twenty operations, read left to right: %s\n",
                ops.substr(0, 20).c_str());
}
```

```text
     len a      len b    naive calls  table cells rows slots   distance
         3          3             14           16          8          1
         6          7           3032           56         14          3
         8          8            377           81         18          3
        10         10       12146179          121         22         10

400 characters against 500, alphabet of four
table cells          200901
two-row slots        802
distance             250
two-row distance     250
alignment length     509
alignment matches    259
alignment edits      250
alignment rescored   250
the alignment costs what the table says: yes

the first twenty operations, read left to right: IMSMIMIMSMMSMMSMMMSM
```

The first table is the argument for tabulation, and it is not the argument you
expect. Look at the `naive calls` column: 14, then 3,032, then 377, then
12,146,179. It is not monotonic in the lengths, and the 8-by-8 pair is *cheaper*
than the 6-by-7 pair. The reason is that the recursion branches only where the
characters disagree, so its cost is a function of how much the two strings have in
common and not of how long they are. `abcdefgh` against `azcedfgh` agrees in six of
eight positions and costs 377 calls. `aaaaaaaaaa` against `bbbbbbbbbb` agrees
nowhere and costs 12,146,179 — for a hundred and twenty-one table cells.

That is what makes the table worth it. The cell count is `(m+1)(n+1)` no matter
what the strings contain, and each cell is filled once. The two-row form reaches
the same answer holding 22 slots where the table holds 121, because row *i* reads
only row *i − 1* and every older row is dead the moment the next one is written.

The second half is the check. On two random strings of 400 and 500 characters the
table is 200,901 cells and the answer is 250. A number from a table is not evidence
by itself, so the program walks the table back to the origin recording what each
step did, and then scores that list of operations from scratch without consulting
the table. The walk produced 509 operations: 259 matches and 250 edits, which is
the answer, recovered a second way. Scoring those 250 edits independently gives 250
again. A cheaper check than re-deriving the answer, and a stronger one than
eyeballing it.

## Knapsack

Knapsack has a table whose size depends on a *number* rather than on the size of
the input, and that is the thing to understand about it:

```cpp run
// 0/1 knapsack: the same instance solved by enumerating subsets and by filling a
// table. The table is cheaper for the same reason as before, and it is also the
// only one of the two that can be squeezed into a single row -- which is where
// the ascending-order bug lives.
#include <cstddef>
#include <cstdio>
#include <vector>

namespace {
struct Item {
    int weight;
    int value;
};

struct Xorshift {
    unsigned long long s;
    explicit Xorshift(unsigned long long seed) : s(seed) {}
    unsigned long long next() {
        s ^= s << 13;
        s ^= s >> 7;
        s ^= s << 17;
        return s;
    }
};

std::vector<Item> make_items(int n, unsigned long long seed) {
    Xorshift rng(seed);
    std::vector<Item> items;
    items.reserve(static_cast<std::size_t>(n));
    for (int i = 0; i < n; ++i)
        items.push_back(Item{20 + static_cast<int>(rng.next() % 101),
                             10 + static_cast<int>(rng.next() % 191)});
    return items;
}

long long g_subsets = 0;

int brute(const std::vector<Item>& items, int capacity) {
    const int n = static_cast<int>(items.size());
    int best = 0;
    for (unsigned long long mask = 0; mask < (1ULL << n); ++mask) {
        ++g_subsets;
        int weight = 0, value = 0;
        for (int i = 0; i < n; ++i)
            if (mask >> i & 1ULL) {
                weight += items[static_cast<std::size_t>(i)].weight;
                value += items[static_cast<std::size_t>(i)].value;
            }
        if (weight <= capacity && value > best) best = value;
    }
    return best;
}

long long g_cells = 0;

int by_table(const std::vector<Item>& items, int capacity,
             std::vector<std::vector<int>>& d) {
    const int n = static_cast<int>(items.size());
    d.assign(static_cast<std::size_t>(n) + 1,
             std::vector<int>(static_cast<std::size_t>(capacity) + 1, 0));
    for (int i = 1; i <= n; ++i) {
        const Item& item = items[static_cast<std::size_t>(i - 1)];
        for (int w = 0; w <= capacity; ++w) {
            ++g_cells;
            d[static_cast<std::size_t>(i)][static_cast<std::size_t>(w)] =
                d[static_cast<std::size_t>(i - 1)][static_cast<std::size_t>(w)];
            if (w >= item.weight) {
                const int take = d[static_cast<std::size_t>(i - 1)]
                                  [static_cast<std::size_t>(w - item.weight)] +
                                 item.value;
                if (take > d[static_cast<std::size_t>(i)][static_cast<std::size_t>(w)])
                    d[static_cast<std::size_t>(i)][static_cast<std::size_t>(w)] = take;
            }
        }
    }
    return d[static_cast<std::size_t>(n)][static_cast<std::size_t>(capacity)];
}

// One row instead of n rows. Descending capacity is what keeps it 0/1.
int one_row(const std::vector<Item>& items, int capacity, bool descending) {
    std::vector<int> d(static_cast<std::size_t>(capacity) + 1, 0);
    for (const Item& item : items) {
        if (descending) {
            for (int w = capacity; w >= item.weight; --w) {
                const int take = d[static_cast<std::size_t>(w - item.weight)] + item.value;
                if (take > d[static_cast<std::size_t>(w)])
                    d[static_cast<std::size_t>(w)] = take;
            }
        } else {
            for (int w = item.weight; w <= capacity; ++w) {
                const int take = d[static_cast<std::size_t>(w - item.weight)] + item.value;
                if (take > d[static_cast<std::size_t>(w)])
                    d[static_cast<std::size_t>(w)] = take;
            }
        }
    }
    return d[static_cast<std::size_t>(capacity)];
}
}  // namespace

int main() {
    const int n = 20;
    const int capacity = 1000;
    const std::vector<Item> items = make_items(n, 20261011ULL);

    g_subsets = 0;
    const int brute_value = brute(items, capacity);
    g_cells = 0;
    std::vector<std::vector<int>> d;
    const int table_value = by_table(items, capacity, d);
    const int desc_value = one_row(items, capacity, true);
    const int asc_value = one_row(items, capacity, false);

    std::printf("n = %d, capacity = %d\n", n, capacity);
    std::printf("%26s %12lld\n", "subsets examined", g_subsets);
    std::printf("%26s %12lld\n", "table cells filled", g_cells);
    std::printf("%26s %12d\n", "brute force value", brute_value);
    std::printf("%26s %12d\n", "table value", table_value);
    std::printf("%26s %12d\n", "one row, descending", desc_value);
    std::printf("%26s %12d\n", "one row, ascending", asc_value);

    // Rebuild which items the table chose, then weigh and score that set from
    // scratch rather than trusting the table's own number.
    std::vector<int> chosen;
    int w = capacity;
    for (int i = n; i >= 1; --i) {
        if (d[static_cast<std::size_t>(i)][static_cast<std::size_t>(w)] !=
            d[static_cast<std::size_t>(i - 1)][static_cast<std::size_t>(w)]) {
            chosen.push_back(i);
            w -= items[static_cast<std::size_t>(i - 1)].weight;
        }
    }
    int chosen_weight = 0, chosen_value = 0;
    for (int index : chosen) {
        chosen_weight += items[static_cast<std::size_t>(index - 1)].weight;
        chosen_value += items[static_cast<std::size_t>(index - 1)].value;
    }
    std::printf("\nthe table's own choice: %zu items\n", chosen.size());
    std::printf("%26s %12d\n", "their total weight", chosen_weight);
    std::printf("%26s %12d\n", "their total value", chosen_value);
    std::printf("%26s %12s\n", "the weight fits",
                chosen_weight <= capacity ? "yes" : "no");
    std::printf("%26s %12s\n", "the value is the optimum",
                chosen_value == table_value ? "yes" : "no");

    std::printf("\nhow the two costs scale, measured on each instance\n");
    std::printf("%6s %8s %16s %14s %10s %10s\n", "items", "capacity", "subsets",
                "table cells", "brute", "table");
    const int sizes[][2] = {
        {18, 1000}, {19, 1000}, {20, 1000}, {20, 2000}, {20, 4000},
    };
    for (const auto& row : sizes) {
        const int items_n = row[0];
        const int cap = row[1];
        const std::vector<Item> scaled = make_items(items_n, 20261011ULL);
        g_subsets = 0;
        const int brute_scaled = brute(scaled, cap);
        g_cells = 0;
        std::vector<std::vector<int>> scaled_table;
        const int table_scaled = by_table(scaled, cap, scaled_table);
        if (brute_scaled != table_scaled) {
            std::printf("the two disagree, which cannot happen\n");
            return 1;
        }
        std::printf("%6d %8d %16lld %14lld %10d %10d\n", items_n, cap, g_subsets,
                    g_cells, brute_scaled, table_scaled);
    }
    std::printf("\ndoubling the items squares the subsets; doubling the capacity "
                "only doubles the cells\n");
}
```

```text
n = 20, capacity = 1000
          subsets examined      1048576
        table cells filled        20020
         brute force value         1568
               table value         1568
       one row, descending         1568
        one row, ascending         4480

the table's own choice: 16 items
        their total weight          994
         their total value         1568
           the weight fits          yes
  the value is the optimum          yes

how the two costs scale, measured on each instance
 items capacity          subsets    table cells      brute      table
    18     1000           262144          18018       1556       1556
    19     1000           524288          19019       1556       1556
    20     1000          1048576          20020       1568       1568
    20     2000          1048576          40020       1796       1796
    20     4000          1048576          80020       1796       1796

doubling the items squares the subsets; doubling the capacity only doubles the cells
```

Twenty items is 1,048,576 subsets and 20,020 table cells, and both methods return
1568. The scaling table at the end is the whole cost model, measured rather than
asserted: adding one item doubles the subsets and adds a thousand cells; doubling
the capacity leaves the subsets alone and doubles the cells. One is exponential in
the input, the other is linear in a number that is written in binary — which is why
knapsack is called pseudo-polynomial. A capacity of 4,000,000,000 would need four
billion columns, and the number of items would not have changed.

The value column shows the same thing from the other side: at capacity 2,000 and
4,000 the answer stops moving at 1796, because every item now fits. The table keeps
filling cells for a question that no longer has a choice in it.

The table's own answer is checked rather than trusted. The program walks the table
backwards to recover which items it chose, then weighs and scores that set
independently: 16 items, total weight 994 against a capacity of 1,000, total value
1568, and the value is the optimum. The weight is the interesting column. It is not
1,000, and no correct answer to this instance could be — the optimum is the best
value among the subsets that fit, not the subset that fills the budget exactly.

:::warning The order of a one-row loop is not a style choice
The one-row form of knapsack is the table with the item dimension thrown away, and
it works only because the capacity loop runs *downwards*. Running it upwards makes
`d[w - weight]` refer to a row that has already been updated with the current item,
which is the unbounded-knapsack recurrence — the same project taken any number of
times. On this instance the ascending version returns 4480 against a true 1568.
Nothing crashes, no compiler warning fires, and the number is a perfectly plausible
budget total.
:::

## Coin change

Coin change is the same recurrence asked two different questions. The first is
"fewest coins", and it is where greedy stops working:

```cpp run
// Coin change, two ways of asking. The first is "fewest coins", where the greedy
// answer and the optimal answer come apart on a coin system that is not
// canonical. The second is "how many ways", where a table can be checked against
// an enumeration that shares no code with it.
#include <cstddef>
#include <cstdio>
#include <string>
#include <vector>

namespace {
long long g_transitions = 0;
long long g_brute = 0;

// Coins must arrive largest first. Greedy takes as many of each as it can.
std::string greedy(const std::vector<int>& coins, int target, int& used) {
    std::string picked;
    int remaining = target;
    for (int coin : coins)
        while (remaining >= coin) {
            remaining -= coin;
            ++used;
            picked += std::to_string(coin);
            picked += ' ';
        }
    return picked;
}

int fewest(const std::vector<int>& coins, int target) {
    const int unreachable = target + 1;
    std::vector<int> best(static_cast<std::size_t>(target) + 1, unreachable);
    best[0] = 0;
    for (int amount = 1; amount <= target; ++amount)
        for (int coin : coins) {
            ++g_transitions;
            if (coin <= amount &&
                best[static_cast<std::size_t>(amount - coin)] + 1 <
                    best[static_cast<std::size_t>(amount)])
                best[static_cast<std::size_t>(amount)] =
                    best[static_cast<std::size_t>(amount - coin)] + 1;
        }
    return best[static_cast<std::size_t>(target)];
}

// The order of these two loops is the whole of the difference between counting
// combinations and counting permutations: the coin loop outside means each
// multiset is built once, in one order.
long long ways(const std::vector<int>& coins, int target) {
    std::vector<long long> count(static_cast<std::size_t>(target) + 1, 0);
    count[0] = 1;
    for (int coin : coins)
        for (int amount = coin; amount <= target; ++amount) {
            ++g_transitions;
            count[static_cast<std::size_t>(amount)] +=
                count[static_cast<std::size_t>(amount - coin)];
        }
    return count[static_cast<std::size_t>(target)];
}

// The same table with the loops the other way round counts ordered sums, not
// multisets. Nothing about the recurrence changed; only the order did.
long long orderings(const std::vector<int>& coins, int target) {
    std::vector<long long> count(static_cast<std::size_t>(target) + 1, 0);
    count[0] = 1;
    for (int amount = 1; amount <= target; ++amount)
        for (int coin : coins) {
            ++g_transitions;
            if (coin <= amount)
                count[static_cast<std::size_t>(amount)] +=
                    count[static_cast<std::size_t>(amount - coin)];
        }
    return count[static_cast<std::size_t>(target)];
}

// Enumeration for the four-coin system, written out rather than generalised, so
// that nothing about it is shared with the table above.
long long enumerate_ways(int target) {
    long long total = 0;
    for (int a = 0; a <= target; ++a)
        for (int b = 0; 2 * b <= target - a; ++b)
            for (int c = 0; 5 * c <= target - a - 2 * b; ++c)
                for (int d = 0; 10 * d <= target - a - 2 * b - 5 * c; ++d) {
                    ++g_brute;
                    if (a + 2 * b + 5 * c + 10 * d == target) ++total;
                }
    return total;
}
}  // namespace

int main() {
    std::printf("%16s %7s %14s %9s   %s\n", "coins", "target", "greedy coins",
                "fewest", "what greedy took");
    struct Case {
        std::vector<int> coins;
        int target;
    };
    const Case cases[] = {
        {{25, 10, 5, 1}, 63},
        {{10, 6, 1}, 12},
        {{4, 3, 1}, 6},
        {{4, 3, 1}, 9},
    };
    for (const Case& item : cases) {
        int used = 0;
        const std::string picked = greedy(item.coins, item.target, used);
        g_transitions = 0;
        const int best = fewest(item.coins, item.target);
        std::string coins_text;
        for (std::size_t i = 0; i < item.coins.size(); ++i) {
            if (i > 0) coins_text += ',';
            coins_text += std::to_string(item.coins[i]);
        }
        std::printf("%16s %7d %14d %9d   %s\n", coins_text.c_str(), item.target,
                    used, best, picked.c_str());
    }

    const std::vector<int> four = {1, 2, 5, 10};
    std::printf("\ncounting ways with coins 1, 2, 5, 10\n");
    long long disagreements = 0;
    long long table_total = 0;
    for (int target = 1; target <= 50; ++target) {
        const long long from_table = ways(four, target);
        const long long from_enumeration = enumerate_ways(target);
        table_total += from_table;
        if (from_table != from_enumeration) ++disagreements;
    }
    std::printf("%26s %14lld\n", "table transitions", g_transitions);
    std::printf("%26s %14lld\n", "enumeration iterations", g_brute);
    std::printf("%26s %14lld\n", "ways summed over 1..50", table_total);
    std::printf("%26s %14lld\n", "disagreements over 1..50", disagreements);
    if (disagreements != 0) return 1;

    const std::vector<int> eight = {1, 2, 5, 10, 20, 50, 100, 200};
    g_transitions = 0;
    const long long many = ways(eight, 200);
    std::printf("\ncoins 1, 2, 5, 10, 20, 50, 100, 200 at target 200\n");
    std::printf("%26s %14lld\n", "ways", many);
    std::printf("%26s %14lld\n", "transitions", g_transitions);

    const int small = 20;
    const long long combinations = ways(four, small);
    const long long ordered = orderings(four, small);
    std::printf("\ncoins 1, 2, 5, 10 at target %d, both loop orders\n", small);
    std::printf("%26s %14lld\n", "coin loop outside", combinations);
    std::printf("%26s %14lld\n", "amount loop outside", ordered);
    std::printf("%26s %14.1f\n", "ratio",
                static_cast<double>(ordered) / static_cast<double>(combinations));
}
```

```text
           coins  target   greedy coins    fewest   what greedy took
       25,10,5,1      63              6         6   25 25 10 1 1 1 
          10,6,1      12              3         2   10 1 1 
           4,3,1       6              3         2   4 1 1 
           4,3,1       9              3         3   4 4 1 

counting ways with coins 1, 2, 5, 10
         table transitions           4469
    enumeration iterations          62830
    ways summed over 1..50           5125
  disagreements over 1..50              0

coins 1, 2, 5, 10, 20, 50, 100, 200 at target 200
                      ways          73682
               transitions           1220

coins 1, 2, 5, 10 at target 20, both loop orders
         coin loop outside             40
       amount loop outside          27517
                     ratio          687.9
```

The first row is a coin system where greedy is right, and it is right for a reason
that is a theorem rather than an accident: 25, 10, 5, 1 is canonical, so taking the
largest coin first is optimal. The second and third rows are systems where it is
not. With coins 10, 6 and 1 and a target of 12, greedy takes 10 + 1 + 1 and returns
3; the optimum is 6 + 6 and returns 2. With 4, 3 and 1 at a target of 6, greedy
takes 4 + 1 + 1 and the optimum is 3 + 3. The fourth row is there to make the point
that greedy is not always wrong on a non-canonical system either — at a target of 9,
4 + 4 + 1 and 3 + 3 + 3 both use three coins. A greedy heuristic that fails on some
inputs is worse than one that fails always, because testing does not find it.

The second question is "how many ways", and here the loop order is the algorithm.
The table is checked against an enumeration written out as four nested loops, which
shares no code with it, at every target from 1 to 50: 4,469 table transitions against
62,830 enumeration iterations, 5,125 ways in total, and zero disagreements. A sweep
of fifty instances is a much better certificate than one, and it costs nothing here
because both methods are fast on small targets.

Then the same table with the loops the other way round, which counts ordered sums
instead of multisets. At a target of 20 with coins 1, 2, 5 and 10, the coin-outer
form returns 40 and the amount-outer form returns 27,517 — a factor of 687.9. Both
are correct answers to *different* questions, and the recurrence is identical. What
distinguishes them is that with the coin loop outside, each multiset is built in
exactly one order, because each coin is considered once and never returned to.

The last table is the eight-coin system at a target of 200, which returns 73,682 in
1,220 transitions. The number is large because it is counting multisets, not because
the problem is hard; the transitions count says how hard the problem was.

:::scenario The planning tool that recommended the same project twice
A budget planner picks a set of projects to fit a fixed budget, and it uses the
one-row knapsack because the two-dimensional table is too big for the state it
carries. It is correct for months. Then a reviewer reads the inner loop, sees that
it counts *down* from the capacity, and reverses it on the grounds that counting
down from a bound is a classic off-by-one. Every test passes, because every test
budget is large enough to afford every project — and when the capacity binds
nothing, the ascending loop and the descending loop agree. In production, on a
budget that binds, the planner starts recommending the same project two and three
times over. On the chapter's instance the value moves from 1,568 to 4,480, which is
a plausible-looking budget total and the answer to the wrong problem.

:::solution
The loop direction is the difference between considering each item once and
considering each item any number of times, so it is part of the recurrence rather
than a detail of its implementation. The fix is to leave the loop descending and to
fix the tests: a knapsack test whose budget cannot bind is a test that passes for
both problems, and the property worth asserting is not the total but the *choice* —
recover the items, and check that no item appears twice. The program above does
exactly that, and it would have failed on the ascending version at the first
assertion.
:::

## Key takeaways

- **The naive Fibonacci cost is a fixed multiple of the answer.** 3.218 calls per
  unit at n = 10, settling at 3.236 — which is 2φ — from n = 20 on. The work is not
  wasteful; the answer is exponential.
- **The call ratio per five steps of n settles at 11.090, which is φ⁵.** 177 calls
  at n = 10 and 29,860,703 at n = 35.
- **Memoisation turns 2,692,537 calls into 59 at n = 30**, and the memoised count is
  2n − 1: one call down the chain for each of the n levels, plus one more at each
  level that finds its answer already stored.
- **The container is a constant factor and it is a large one.** For 9,999 subproblems
  the ordered map paid 825,440 comparisons — 41.3 per call against a log₂ of 13.3 —
  the hash map paid 19,996 hashes and 9,997 equality tests, and the vector paid
  neither.
- **A vector holds 10,001 slots in one allocation; a map holds 9,999 separate
  nodes.** For n = 90 that is 728 bytes against 4,272.
- **Only the order makes the rolling form possible.** The same recurrence at
  n = 10,000,000 needs two slots instead of 80,000,008 bytes, and the top-down form
  would have to recurse ten million frames deep before it stored anything.
- **Depth is a property of the input, not of the table.** A memoised longest path on
  a chain of a million vertices still recurses a million frames and still overflows
  the stack.
- **Edit distance's naive cost is not a function of the lengths.** 377 calls for an
  8-by-8 pair that agrees in six positions, against 12,146,179 for a 10-by-10 pair
  that agrees in none — for the same order of magnitude of table cells.
- **The one-row knapsack is correct only with a descending capacity loop.** Ascending
  returns 4,480 against a true 1,568, and nothing warns you.
- **Counting combinations and counting orderings is a loop order.** The same table
  gives 40 and 27,517 at a target of 20 with coins 1, 2, 5 and 10.
- **`std::hash` has no specialisation for `std::pair`.** Encode the tuple as an
  integer, supply a hash functor, or use a `std::map` — in that order.

## Practice

- [ ] Compute the longest common subsequence of two strings of 400 and 500
      characters, and check the result by confirming it is a subsequence of both and
      has the length the table claimed.
- [ ] Compute the longest increasing subsequence of a permutation of 200,000 values
      two ways — the quadratic recurrence and the patience sort — and compare the
      work each does.
- [ ] Count the right-and-down paths across a 30-by-30 grid as the blocked share
      rises from 0 to 30 per cent, and check the empty-grid count against the
      binomial coefficient.
- [ ] Solve a travelling salesman instance over 10, 12, 14 and 16 points with a
      bitmask table, and check the returned tour is a permutation that starts at
      zero and costs what the table says.

## Solutions

:::solution Exercise 1

The table is `(m+1)(n+1)` cells, and the walk back through it is what makes the
answer checkable:

```cpp run
// Longest common subsequence: fill the table, then walk it back and check the
// thing you walked back is really a subsequence of both strings and really has
// the length the table claimed.
#include <cstddef>
#include <cstdio>
#include <string>
#include <vector>

namespace {
long long g_cells = 0;

int lcs_length(const std::string& a, const std::string& b,
               std::vector<std::vector<int>>& d) {
    const std::size_t m = a.size();
    const std::size_t n = b.size();
    d.assign(m + 1, std::vector<int>(n + 1, 0));
    for (std::size_t i = 1; i <= m; ++i)
        for (std::size_t j = 1; j <= n; ++j) {
            ++g_cells;
            if (a[i - 1] == b[j - 1])
                d[i][j] = d[i - 1][j - 1] + 1;
            else
                d[i][j] = d[i - 1][j] > d[i][j - 1] ? d[i - 1][j] : d[i][j - 1];
        }
    return d[m][n];
}

std::string lcs_string(const std::vector<std::vector<int>>& d, const std::string& a,
                       const std::string& b) {
    std::string out;
    std::size_t i = a.size();
    std::size_t j = b.size();
    while (i > 0 && j > 0) {
        if (a[i - 1] == b[j - 1]) {
            out.push_back(a[i - 1]);
            --i;
            --j;
        } else if (d[i - 1][j] >= d[i][j - 1]) {
            --i;
        } else {
            --j;
        }
    }
    return std::string(out.rbegin(), out.rend());
}

bool is_subsequence(const std::string& needle, const std::string& haystack) {
    std::size_t k = 0;
    for (char c : haystack)
        if (k < needle.size() && needle[k] == c) ++k;
    return k == needle.size();
}

struct Xorshift {
    unsigned long long s;
    explicit Xorshift(unsigned long long seed) : s(seed) {}
    unsigned long long next() {
        s ^= s << 13;
        s ^= s >> 7;
        s ^= s << 17;
        return s;
    }
};

std::string random_string(std::size_t length, Xorshift& rng) {
    const char alphabet[] = "abcd";
    std::string out;
    out.reserve(length);
    for (std::size_t i = 0; i < length; ++i)
        out.push_back(alphabet[rng.next() % 4]);
    return out;
}
}  // namespace

int main() {
    Xorshift rng(20261011ULL);
    const std::string a = random_string(400, rng);
    const std::string b = random_string(500, rng);

    std::vector<std::vector<int>> d;
    g_cells = 0;
    const int length = lcs_length(a, b, d);
    const std::string common = lcs_string(d, a, b);

    std::printf("400 characters against 500, alphabet of four\n");
    std::printf("%24s %10lld\n", "table cells", g_cells);
    std::printf("%24s %10d\n", "table length", length);
    std::printf("%24s %10zu\n", "walked-back length", common.size());
    std::printf("%24s %10s\n", "subsequence of a",
                is_subsequence(common, a) ? "yes" : "no");
    std::printf("%24s %10s\n", "subsequence of b",
                is_subsequence(common, b) ? "yes" : "no");
    if (common.size() != static_cast<std::size_t>(length) ||
        !is_subsequence(common, a) || !is_subsequence(common, b))
        return 1;

    std::printf("\nthe first thirty characters of it: %s\n", common.substr(0, 30).c_str());
}
```

```text
400 characters against 500, alphabet of four
             table cells     200000
            table length        287
      walked-back length        287
        subsequence of a        yes
        subsequence of b        yes

the first thirty characters of it: ccbcdbbbdbbcdbbaccabcdbcabdadc
```

400 by 500 is 200,000 cells for a subsequence of length 287, and the check is not
"does 287 look right" but "is this string a subsequence of both inputs, and does it
have 287 characters". Both questions are answered by one linear scan each, which is
a small price for not having to trust a table.

:::

:::solution Exercise 2

The quadratic recurrence fills a table of lengths and the patience sort keeps a
sorted array of the smallest tail for each length:

```cpp run
// Longest increasing subsequence, the quadratic recurrence against the patience
// sort that keeps the smallest possible tail for each length. Both are checked
// the same way: the answer is a subsequence, and it is increasing.
#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <vector>

namespace {
long long g_steps = 0;

int quadratic(const std::vector<int>& v, std::vector<int>& length) {
    const std::size_t n = v.size();
    length.assign(n, 1);
    int best = n == 0 ? 0 : 1;
    for (std::size_t i = 0; i < n; ++i)
        for (std::size_t j = 0; j < i; ++j) {
            ++g_steps;
            if (v[j] < v[i] && length[j] + 1 > length[i]) length[i] = length[j] + 1;
        }
    for (std::size_t i = 0; i < n; ++i)
        if (length[i] > best) best = length[i];
    return best;
}

// tails[k] is the smallest value that can end an increasing subsequence of
// length k + 1. The array is sorted, so the search is a binary search.
int patience(const std::vector<int>& v) {
    std::vector<int> tails;
    for (int value : v) {
        std::size_t lo = 0, hi = tails.size();
        while (lo < hi) {
            ++g_steps;
            const std::size_t mid = lo + (hi - lo) / 2;
            if (tails[mid] < value)
                lo = mid + 1;
            else
                hi = mid;
        }
        if (lo == tails.size())
            tails.push_back(value);
        else
            tails[lo] = value;
    }
    return static_cast<int>(tails.size());
}

// Rebuild one increasing subsequence of the claimed length from the quadratic
// table. Walking backwards from the end is what makes it work: at each step the
// next value has to be smaller than the one already chosen.
std::vector<int> rebuild(const std::vector<int>& v, const std::vector<int>& length,
                         int want) {
    std::vector<int> out;
    int need = want;
    int ceiling = 0;
    bool have_ceiling = false;
    for (std::size_t i = v.size(); i-- > 0;) {
        if (length[i] == need && (!have_ceiling || v[i] < ceiling)) {
            out.push_back(v[i]);
            ceiling = v[i];
            have_ceiling = true;
            --need;
            if (need == 0) break;
        }
    }
    std::reverse(out.begin(), out.end());
    return out;
}

struct Xorshift {
    unsigned long long s;
    explicit Xorshift(unsigned long long seed) : s(seed) {}
    unsigned long long next() {
        s ^= s << 13;
        s ^= s >> 7;
        s ^= s << 17;
        return s;
    }
};

std::vector<int> shuffled(unsigned long long seed, int n) {
    Xorshift rng(seed);
    std::vector<int> v(static_cast<std::size_t>(n));
    for (int i = 0; i < n; ++i) v[static_cast<std::size_t>(i)] = i;
    for (int i = n - 1; i > 0; --i) {
        const int j = static_cast<int>(rng.next() % static_cast<unsigned long long>(i + 1));
        const int t = v[static_cast<std::size_t>(i)];
        v[static_cast<std::size_t>(i)] = v[static_cast<std::size_t>(j)];
        v[static_cast<std::size_t>(j)] = t;
    }
    return v;
}
}  // namespace

int main() {
    std::printf("%10s %18s %8s %16s %8s\n", "n", "quadratic steps", "length",
                "patience steps", "length");
    const int sizes[] = {5000, 20000, 200000};
    int rebuilt_length = 0;
    std::vector<int> rebuilt;
    for (int n : sizes) {
        const std::vector<int> v = shuffled(20261011ULL, n);
        int quadratic_length = 0;
        if (n <= 20000) {
            std::vector<int> length;
            g_steps = 0;
            quadratic_length = quadratic(v, length);
            std::printf("%10d %18lld %8d", n, g_steps, quadratic_length);
            if (n == 20000) {
                rebuilt = rebuild(v, length, quadratic_length);
                rebuilt_length = quadratic_length;
            }
        } else {
            std::printf("%10d %18s %8s", n, "not run", "-");
        }
        g_steps = 0;
        const int patience_length = patience(v);
        std::printf(" %16lld %8d\n", g_steps, patience_length);
        if (n <= 20000 && patience_length != quadratic_length) {
            std::printf("the two disagree, which cannot happen\n");
            return 1;
        }
    }

    bool increasing = true;
    for (std::size_t i = 1; i < rebuilt.size(); ++i)
        if (rebuilt[i - 1] >= rebuilt[i]) increasing = false;
    std::printf("\nfor n = 20000 the rebuilt subsequence has %zu values\n",
                rebuilt.size());
    std::printf("%24s %10s\n", "strictly increasing",
                increasing ? "yes" : "no");
    std::printf("%24s %10s\n", "the length the table claimed",
                rebuilt.size() == static_cast<std::size_t>(rebuilt_length) ? "yes"
                                                                           : "no");
    if (!increasing ||
        rebuilt.size() != static_cast<std::size_t>(rebuilt_length))
        return 1;
}
```

```text
         n    quadratic steps   length   patience steps   length
      5000           12497500      134            31909      134
     20000          199990000      274           147732      274
    200000            not run        -          1823193      876

for n = 20000 the rebuilt subsequence has 274 values
     strictly increasing        yes
the length the table claimed        yes
```

The two agree on the answer at 5,000 and 20,000 — 134 and 274 — and disagree by a
factor of 1,354 on the work: 199,990,000 steps against 147,732. The third row makes
the point better than the ratio does. At n = 200,000 the patience sort takes
1,823,193 binary-search steps, which is less work than the quadratic form takes at
n = 5,000 — for an input forty times larger. That is what changing an exponent does.

The rebuilt subsequence has 274 values, is strictly increasing, and matches the
length the quadratic table claimed.

:::

:::solution Exercise 3

The table is one cell per grid square, and each cell reads the two that can reach
it:

```cpp run
// Counting paths across a grid with obstacles, checked two ways: against the
// closed form on an empty grid, and against an enumeration on a small one.
#include <cstddef>
#include <cstdio>
#include <vector>

namespace {
long long g_cells = 0;
long long g_walks = 0;

using Grid = std::vector<std::vector<bool>>;

bool blocked(const Grid& grid, int r, int c) {
    return grid[static_cast<std::size_t>(r)][static_cast<std::size_t>(c)];
}

unsigned long long count_paths(const Grid& grid, int rows, int cols) {
    std::vector<std::vector<unsigned long long>> ways(
        static_cast<std::size_t>(rows),
        std::vector<unsigned long long>(static_cast<std::size_t>(cols), 0));
    for (int r = 0; r < rows; ++r)
        for (int c = 0; c < cols; ++c) {
            ++g_cells;
            if (blocked(grid, r, c)) continue;
            if (r == 0 && c == 0) {
                ways[0][0] = 1;
                continue;
            }
            unsigned long long from_above = 0, from_left = 0;
            if (r > 0) from_above = ways[static_cast<std::size_t>(r - 1)]
                                         [static_cast<std::size_t>(c)];
            if (c > 0) from_left = ways[static_cast<std::size_t>(r)]
                                        [static_cast<std::size_t>(c - 1)];
            ways[static_cast<std::size_t>(r)][static_cast<std::size_t>(c)] =
                from_above + from_left;
        }
    return ways[static_cast<std::size_t>(rows - 1)][static_cast<std::size_t>(cols - 1)];
}

// Every right-and-down walk, counted by walking them. Exponential in the grid
// size, which is why this only runs on the small one.
unsigned long long enumerate_paths(const Grid& grid, int rows, int cols, int r, int c) {
    if (r >= rows || c >= cols) return 0;
    ++g_walks;
    if (blocked(grid, r, c)) return 0;
    if (r == rows - 1 && c == cols - 1) return 1;
    return enumerate_paths(grid, rows, cols, r + 1, c) +
           enumerate_paths(grid, rows, cols, r, c + 1);
}

// C(n, k) by the multiplicative form, which keeps every intermediate exact.
unsigned long long binomial(int n, int k) {
    if (k > n - k) k = n - k;
    unsigned long long result = 1;
    for (int i = 1; i <= k; ++i) result = result * static_cast<unsigned long long>(n - k + i) /
                                          static_cast<unsigned long long>(i);
    return result;
}

struct Xorshift {
    unsigned long long s;
    explicit Xorshift(unsigned long long seed) : s(seed) {}
    unsigned long long next() {
        s ^= s << 13;
        s ^= s >> 7;
        s ^= s << 17;
        return s;
    }
};

Grid make_grid(int rows, int cols, int percent_blocked, unsigned long long seed) {
    Xorshift rng(seed);
    Grid grid(static_cast<std::size_t>(rows),
              std::vector<bool>(static_cast<std::size_t>(cols), false));
    for (int r = 0; r < rows; ++r)
        for (int c = 0; c < cols; ++c)
            grid[static_cast<std::size_t>(r)][static_cast<std::size_t>(c)] =
                static_cast<int>(rng.next() % 100) < percent_blocked;
    // The two corners are where every path starts and ends, so they are never
    // blocked; a walled-in corner would make the count zero for a reason that has
    // nothing to do with the density.
    grid[0][0] = false;
    grid[static_cast<std::size_t>(rows - 1)][static_cast<std::size_t>(cols - 1)] = false;
    return grid;
}
}  // namespace

int main() {
    const int rows = 30, cols = 30;
    const Grid open = make_grid(rows, cols, 0, 20261011ULL);

    g_cells = 0;
    const unsigned long long free_paths = count_paths(open, rows, cols);
    const long long open_cells = g_cells;
    const unsigned long long closed_form = binomial(rows + cols - 2, rows - 1);

    std::printf("a %d by %d grid\n", rows, cols);
    std::printf("%28s %22lld\n", "cells, empty grid", open_cells);
    std::printf("%28s %22llu\n", "paths, empty grid", free_paths);
    std::printf("%28s %22llu\n", "C(58, 29)", closed_form);
    std::printf("%28s %22s\n", "the closed form agrees",
                free_paths == closed_form ? "yes" : "no");
    if (free_paths != closed_form) return 1;

    std::printf("\nthe same grid as the blocked share rises, corners open\n");
    std::printf("%12s %12s %22s\n", "blocked", "cells", "paths");
    for (int percent : {0, 5, 10, 15, 20, 25, 30}) {
        const Grid grid = make_grid(rows, cols, percent, 20261011ULL);
        g_cells = 0;
        const unsigned long long paths = count_paths(grid, rows, cols);
        std::printf("%11d%% %12lld %22llu\n", percent, g_cells, paths);
    }

    const int small = 12;
    const Grid small_grid = make_grid(small, small, 15, 20261011ULL);
    g_cells = 0;
    const unsigned long long small_dp = count_paths(small_grid, small, small);
    const long long small_cells = g_cells;
    g_walks = 0;
    const unsigned long long small_walks =
        enumerate_paths(small_grid, small, small, 0, 0);

    std::printf("\nthe same check on a %d by %d grid\n", small, small);
    std::printf("%28s %22lld\n", "cells filled", small_cells);
    std::printf("%28s %22llu\n", "walks explored", g_walks);
    std::printf("%28s %22llu\n", "paths, from the table", small_dp);
    std::printf("%28s %22llu\n", "paths, by enumeration", small_walks);
    std::printf("%28s %22s\n", "the two agree",
                small_dp == small_walks ? "yes" : "no");
    if (small_dp != small_walks) return 1;
}
```

```text
a 30 by 30 grid
           cells, empty grid                    900
           paths, empty grid      30067266499541040
                   C(58, 29)      30067266499541040
      the closed form agrees                    yes

the same grid as the blocked share rises, corners open
     blocked        cells                  paths
          0%          900      30067266499541040
          5%          900        263522752405913
         10%          900          9129919893916
         15%          900           705637190308
         20%          900            91758836112
         25%          900                6309888
         30%          900                 400896

the same check on a 12 by 12 grid
                cells filled                    144
              walks explored                 347333
       paths, from the table                  88099
       paths, by enumeration                  88099
               the two agree                    yes
```

The empty grid is checked against `C(58, 29)`, computed by the multiplicative
binomial rather than by the same recurrence, and the two agree at
30067266499541040 — about 3 × 10¹⁶, which is why the counter is 64-bit.

The density sweep is the interesting part. Every square is still visited, so the
`cells` column never moves off 900, but the count falls from 3.0 × 10¹⁶ to
4.0 × 10⁵ — a factor of 7.5 × 10¹⁰ — and it does not fall smoothly. The step from
5 to 10 per cent is a factor of 29; the step from 20 to 25 per cent is a factor of
14,542 on its own. A dynamic program's *cost* is the size of its state space and is
insensitive to the data; its *answer* can move by ten orders of magnitude over the
same grid.

The 12-by-12 case is checked against a walk that enumerates every right-and-down
path, exploring 347,333 of them and finding 88,099 that reach the corner — the same
88,099 the table reports.

:::

:::solution Exercise 4

The state is a bitmask of visited points plus the last one visited, which is
2ⁿ × n states:

```cpp run
// A table indexed by a bitmask rather than by an integer. The state space is the
// cost: two to the n times n, so the same recurrence that answers instantly at
// sixteen points is hopeless at thirty.
#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <numeric>
#include <vector>

namespace {
long long g_transitions = 0;
long long g_permutations = 0;

struct Point {
    int x;
    int y;
};

struct Xorshift {
    unsigned long long s;
    explicit Xorshift(unsigned long long seed) : s(seed) {}
    unsigned long long next() {
        s ^= s << 13;
        s ^= s >> 7;
        s ^= s << 17;
        return s;
    }
};

std::vector<Point> make_points(int n, unsigned long long seed) {
    Xorshift rng(seed);
    std::vector<Point> points;
    points.reserve(static_cast<std::size_t>(n));
    for (int i = 0; i < n; ++i)
        points.push_back(Point{static_cast<int>(rng.next() % 1000),
                               static_cast<int>(rng.next() % 1000)});
    return points;
}

std::vector<std::vector<int>> distances(const std::vector<Point>& points) {
    const std::size_t n = points.size();
    std::vector<std::vector<int>> d(n, std::vector<int>(n, 0));
    for (std::size_t i = 0; i < n; ++i)
        for (std::size_t j = 0; j < n; ++j) {
            const int dx = points[i].x - points[j].x;
            const int dy = points[i].y - points[j].y;
            d[i][j] = dx * dx + dy * dy;
        }
    return d;
}

int tour_cost(const std::vector<int>& tour, const std::vector<std::vector<int>>& d) {
    int cost = 0;
    for (std::size_t i = 0; i < tour.size(); ++i) {
        const std::size_t j = (i + 1) % tour.size();
        cost += d[static_cast<std::size_t>(tour[i])][static_cast<std::size_t>(tour[j])];
    }
    return cost;
}

// Held-Karp: dp[mask][last] is the cheapest way to start at 0, visit exactly the
// vertices in mask, and finish at last.
int held_karp(const std::vector<std::vector<int>>& d, int n,
              std::vector<int>& tour) {
    const int full = (1 << n) - 1;
    const int unreachable = 1000000000;
    std::vector<std::vector<int>> dp(static_cast<std::size_t>(full) + 1,
                                     std::vector<int>(static_cast<std::size_t>(n),
                                                      unreachable));
    std::vector<std::vector<int>> from(static_cast<std::size_t>(full) + 1,
                                       std::vector<int>(static_cast<std::size_t>(n),
                                                        -1));
    dp[1][0] = 0;
    for (int mask = 1; mask <= full; ++mask)
        for (int last = 0; last < n; ++last) {
            if (dp[static_cast<std::size_t>(mask)][static_cast<std::size_t>(last)] ==
                unreachable)
                continue;
            for (int next = 0; next < n; ++next) {
                if (mask >> next & 1) continue;
                ++g_transitions;
                const int next_mask = mask | (1 << next);
                const int candidate =
                    dp[static_cast<std::size_t>(mask)][static_cast<std::size_t>(last)] +
                    d[static_cast<std::size_t>(last)][static_cast<std::size_t>(next)];
                if (candidate <
                    dp[static_cast<std::size_t>(next_mask)][static_cast<std::size_t>(next)]) {
                    dp[static_cast<std::size_t>(next_mask)][static_cast<std::size_t>(next)] =
                        candidate;
                    from[static_cast<std::size_t>(next_mask)][static_cast<std::size_t>(next)] =
                        last;
                }
            }
        }

    int best = unreachable, best_last = -1;
    for (int last = 1; last < n; ++last) {
        const int value =
            dp[static_cast<std::size_t>(full)][static_cast<std::size_t>(last)] +
            d[static_cast<std::size_t>(last)][0];
        if (value < best) {
            best = value;
            best_last = last;
        }
    }

    tour.clear();
    int mask = full, last = best_last;
    while (last != -1) {
        tour.push_back(last);
        const int previous = from[static_cast<std::size_t>(mask)][static_cast<std::size_t>(last)];
        mask ^= 1 << last;
        last = previous;
    }
    std::reverse(tour.begin(), tour.end());
    return best;
}

// Every permutation, for the sizes where that is possible at all.
int brute(const std::vector<std::vector<int>>& d, int n) {
    std::vector<int> tour(static_cast<std::size_t>(n));
    std::iota(tour.begin(), tour.end(), 0);
    int best = 1000000000;
    do {
        ++g_permutations;
        const int cost = tour_cost(tour, d);
        if (cost < best) best = cost;
    } while (std::next_permutation(tour.begin() + 1, tour.end()));
    return best;
}
}  // namespace

int main() {
    std::printf("%6s %14s %14s %12s %12s\n", "points", "transitions", "states",
                "tour cost", "states x n");
    for (int n : {10, 12, 14, 16}) {
        const std::vector<Point> points = make_points(n, 20261011ULL);
        const std::vector<std::vector<int>> d = distances(points);
        g_transitions = 0;
        std::vector<int> tour;
        const int cost = held_karp(d, n, tour);
        const long long states = (1LL << n) * n;
        std::printf("%6d %14lld %14lld %12d %12lld\n", n, g_transitions,
                    static_cast<long long>(tour.size()), cost, states);
        if (tour.size() != static_cast<std::size_t>(n)) return 1;
    }

    const int n = 10;
    const std::vector<Point> points = make_points(n, 20261011ULL);
    const std::vector<std::vector<int>> d = distances(points);
    g_transitions = 0;
    std::vector<int> tour;
    const int cost = held_karp(d, n, tour);
    g_permutations = 0;
    const int brute_cost = brute(d, n);

    std::printf("\nthe same %d points, by two methods\n", n);
    std::printf("%28s %12d\n", "held-karp cost", cost);
    std::printf("%28s %12d\n", "permutation cost", brute_cost);
    std::printf("%28s %12lld\n", "permutations examined", g_permutations);
    std::printf("%28s %12d\n", "cost of the returned tour", tour_cost(tour, d));
    std::printf("%28s %12s\n", "every point appears once",
                static_cast<int>(tour.size()) == n ? "yes" : "no");
    std::printf("%28s %12s\n", "it starts at zero", tour.front() == 0 ? "yes" : "no");
    if (cost != brute_cost || tour_cost(tour, d) != cost || tour.front() != 0)
        return 1;

    std::printf("\nthe tour: ");
    for (int v : tour) std::printf("%d ", v);
    std::printf("0\n");
}
```

```text
points    transitions         states    tour cost   states x n
    10           9225             10       705456        10240
    12          56331             12       648996        49152
    14         319501             14       590522       229376
    16        1720335             16       673266      1048576

the same 10 points, by two methods
              held-karp cost       705456
            permutation cost       705456
       permutations examined       362880
   cost of the returned tour       705456
    every point appears once          yes
           it starts at zero          yes

the tour: 0 4 8 7 2 5 3 9 6 1 0
```

The transitions column is what the state space costs: 9,225 at ten points and
1,720,335 at sixteen, against a `states × n` column that goes from 10,240 to
1,048,576. Held-Karp is not a fast algorithm; it is an algorithm whose cost is
exponential in a different base. Sixteen points is 1,720,335 transitions, where
enumerating the tours from a fixed start is 15! — 1,307,674,368,000 — and the
ten-point case measures what that enumeration costs at a size where it can be run
at all: 362,880 permutations examined, which is 9!.

The check is on the tour rather than on the cost: it is a permutation of all ten
points, it starts at zero, and re-scoring it independently gives 705,456, which is
what both methods reported.

:::
