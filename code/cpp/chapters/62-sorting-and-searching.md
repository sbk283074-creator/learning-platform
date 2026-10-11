---
chapter: 62
part: 9
title: Sorting and Searching
summary: What the standard library's sorts actually cost, counted rather than remembered — insertion sort against introsort against merge sort, the inputs that make a naive quicksort quadratic, why std::sort is not stable, finding the k-th element without sorting, binary search on a million values, and the comparator that turns a defined program into an undefined one.
minutes: 105
tags: [sorting, searching, comparisons, stability, introsort, quicksort, merge-sort, nth-element, binary-search, lower-bound, strict-weak-ordering, comparator, cost-model]
---

Chapter 61 chose a container by counting the work it does. This chapter counts the
work of the two operations that go with every container: putting its elements in
order, and finding one of them. Both are places where the standard library already
has an answer, so the question is never "how do I write a sort" — it is *which*
sort, and what the one you picked actually costs.

Every number below is a comparison count. A comparison count has one property that
makes it the right unit for this chapter: it is reproducible. It depends on the
algorithm and the input, and on nothing else — not the optimiser, not the machine,
not how busy it is.

## Counting the comparisons

Four ways to put the same numbers in order. Each one counts every comparison
through a single `operator<`:

```cpp run-files
/* ===== sortcount.cpp ===== */
// How many comparisons does each sort make?
//
// Every comparison goes through one operator< that bumps a counter, so the
// numbers below are exact. They are also reproducible: a comparison count
// depends on the algorithm and the input, never on the optimiser's mood.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>

namespace {
long long g_compares = 0;

unsigned next_random(unsigned& x) {
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    return x;
}
}  // namespace

struct Counted {
    int value;
};

bool operator<(const Counted& a, const Counted& b) {
    ++g_compares;
    return a.value < b.value;
}

std::vector<Counted> make_data(int n, unsigned seed) {
    std::vector<Counted> v;
    v.reserve(static_cast<std::size_t>(n));
    unsigned x = seed;
    for (int i = 0; i < n; ++i)
        v.push_back(Counted{static_cast<int>(next_random(x) % 1000000u)});
    return v;
}

long long count_insertion(std::vector<Counted> v) {
    g_compares = 0;
    for (std::size_t i = 1; i < v.size(); ++i) {
        Counted key = v[i];
        std::size_t j = i;
        while (j > 0 && key < v[j - 1]) {
            v[j] = v[j - 1];
            --j;
        }
        v[j] = key;
    }
    return g_compares;
}

long long count_std_sort(std::vector<Counted> v) {
    g_compares = 0;
    std::sort(v.begin(), v.end());
    return g_compares;
}

long long count_stable_sort(std::vector<Counted> v) {
    g_compares = 0;
    std::stable_sort(v.begin(), v.end());
    return g_compares;
}

long long count_heap_sort(std::vector<Counted> v) {
    g_compares = 0;
    std::make_heap(v.begin(), v.end());
    std::sort_heap(v.begin(), v.end());
    return g_compares;
}

int main() {
    std::printf("%8s %12s %12s %12s %12s %10s\n", "n", "insertion",
                "std::sort", "stable_sort", "heap_sort", "n*log2(n)");
    for (int n : {1000, 10000, 100000}) {
        const std::vector<Counted> data = make_data(n, 12345u);
        const double nlogn = n * std::log2(static_cast<double>(n));
        const long long s = count_std_sort(data);
        const long long st = count_stable_sort(data);
        const long long h = count_heap_sort(data);
        if (n <= 10000)
            std::printf("%8d %12lld %12lld %12lld %12lld %10.0f\n", n,
                        count_insertion(data), s, st, h, nlogn);
        else
            std::printf("%8d %12s %12lld %12lld %12lld %10.0f\n", n, "-", s, st,
                        h, nlogn);
    }
}
```

```text
       n    insertion    std::sort  stable_sort    heap_sort  n*log2(n)
    1000       255602        11445        20455        10515       9966
   10000     25280670       148962       183313       138850     132877
  100000            -      1851252      3515424      1722909    1660964
```

Start with the column that is not a puzzle. Insertion sort makes 255,602
comparisons for a thousand values and 25,280,670 for ten thousand — nearly a
hundred times the work for ten times the input. That is the quadratic term with a
constant of about one quarter, and it is why insertion sort is a building block
inside other sorts rather than a sort you choose.

The other three columns are all within a small multiple of `n·log2(n)`, and the
multiples are worth reading. `std::sort` lands at 1.15, 1.12 and 1.11 times
`n·log2(n)` at the three sizes — remarkably steady. `heap_sort` lands at 0.92, 0.93
and 0.93 times **`std::sort`**, which means the heap sort makes *fewer* comparisons
than the standard sort at every size measured. And `stable_sort` makes more than
`std::sort` at every size — 1.79, 1.23 and 1.90 times — but the multiple does not
settle, because a merge's comparison count depends on how much working buffer the
library was able to get.

So the ranking by comparison count is not the ranking by reputation. `std::sort` is
not the cheapest of the three; it is the one with the best *balance*. A comparison
count is a partial cost model, and this chapter keeps using it because it is
reproducible, not because it is complete — a comparison between two elements a
million apart in memory is not the same operation as a comparison between
neighbours, and the count cannot see the difference. Chapter 60 measured what that
difference is worth.

## The input decides

`std::sort` is not one algorithm. It is introsort: quicksort, with a depth limit and
a fallback, chosen so that no input can make it quadratic. To see why that
guarantee is worth having, write the quicksort it protects you from — Lomuto
partition, last element as pivot, correct on the average case — and feed both sorts
the same three inputs:

```cpp run
// A quicksort that picks the last element as the pivot, against std::sort,
// on three inputs. The pattern of the input decides everything.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>

namespace {
long long g_compares = 0;

unsigned next_random(unsigned& x) {
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    return x;
}
}  // namespace

struct Counted {
    int value;
};

bool operator<(const Counted& a, const Counted& b) {
    ++g_compares;
    return a.value < b.value;
}

// Lomuto partition with the last element as pivot. Correct, and quadratic on
// any input the pivot splits badly.
void naive_quicksort(std::vector<Counted>& v, int lo, int hi) {
    if (lo >= hi)
        return;
    const int pivot = v[static_cast<std::size_t>(hi)].value;
    int i = lo - 1;
    for (int j = lo; j < hi; ++j) {
        ++g_compares;
        if (v[static_cast<std::size_t>(j)].value < pivot) {
            ++i;
            std::swap(v[static_cast<std::size_t>(i)], v[static_cast<std::size_t>(j)]);
        }
    }
    ++i;
    std::swap(v[static_cast<std::size_t>(i)], v[static_cast<std::size_t>(hi)]);
    naive_quicksort(v, lo, i - 1);
    naive_quicksort(v, i + 1, hi);
}

long long count_naive(std::vector<Counted> v) {
    g_compares = 0;
    naive_quicksort(v, 0, static_cast<int>(v.size()) - 1);
    return g_compares;
}

long long count_std(std::vector<Counted> v) {
    g_compares = 0;
    std::sort(v.begin(), v.end());
    return g_compares;
}

std::vector<Counted> ascending(int n) {
    std::vector<Counted> v;
    v.reserve(static_cast<std::size_t>(n));
    for (int i = 0; i < n; ++i)
        v.push_back(Counted{i});
    return v;
}

std::vector<Counted> all_equal(int n) {
    std::vector<Counted> v;
    v.reserve(static_cast<std::size_t>(n));
    for (int i = 0; i < n; ++i)
        v.push_back(Counted{7});
    return v;
}

std::vector<Counted> shuffled(int n, unsigned seed) {
    std::vector<Counted> v;
    v.reserve(static_cast<std::size_t>(n));
    unsigned x = seed;
    for (int i = 0; i < n; ++i)
        v.push_back(Counted{static_cast<int>(next_random(x) % 1000000u)});
    return v;
}

int main() {
    std::printf("%10s %16s %16s %14s\n", "input", "naive quicksort",
                "std::sort", "n*n/2");
    for (int n : {1000, 2000, 4000}) {
        const double quadratic = static_cast<double>(n) * n / 2.0;
        const std::vector<Counted> a = ascending(n);
        const std::vector<Counted> e = all_equal(n);
        const std::vector<Counted> r = shuffled(n, 999u);
        std::printf("n=%d %-6s %16lld %16lld %14.0f\n", n, "sorted",
                    count_naive(a), count_std(a), quadratic);
        std::printf("n=%d %-6s %16lld %16lld %14.0f\n", n, "equal",
                    count_naive(e), count_std(e), quadratic);
        std::printf("n=%d %-6s %16lld %16lld %14.0f\n", n, "random",
                    count_naive(r), count_std(r), quadratic);
    }
}
```

```text
     input  naive quicksort        std::sort          n*n/2
n=1000 sorted           499500             2006         500000
n=1000 equal            499500             2006         500000
n=1000 random            11048            11341         500000
n=2000 sorted          1999000             4006        2000000
n=2000 equal           1999000             4006        2000000
n=2000 random            23730            24900        2000000
n=4000 sorted          7998000             8006        8000000
n=4000 equal           7998000             8006        8000000
n=4000 random            55834            55817        8000000
```

On the first two rows the naive sort is exactly quadratic: 499,500 comparisons at
n = 1,000, 1,999,000 at n = 2,000, 7,998,000 at n = 4,000. Those are not
approximately `n²/2`; they are `n(n−1)/2` to the unit, because when the input is
already in order — or when every element is equal — the last element is always the
largest, the partition puts everything on one side, and the recursion never
balances. The fourth column is the same quantity computed independently, and the
two agree at every size.

`std::sort` on those same two inputs makes 2,006, 4,006 and 8,006 comparisons:
linear, at `2n + 6`. That is this implementation's answer and not a promise the
standard makes — the standard promises O(n log n), and linear is inside it. What
the numbers do show is that introsort is not merely *bounded* on the adversarial
inputs, it is comfortable on them.

And then the third row of each group, which is the point. On random input the naive
quicksort is not worse than `std::sort` at all: 11,048 against 11,341 at n = 1,000.
At n = 4,000 the two are level — 55,834 against 55,817, seventeen comparisons apart
out of fifty-six thousand. The algorithm that is quadratic on two of its three
inputs is indistinguishable from the standard sort on the third. Nothing about the
code changed; only the order the values arrived in.

## Stability

A sort is stable if elements that compare equal keep their relative order. It is
easy to read that sentence, nod, and write code that depends on it without
checking. Sort sixty-four records that share eight keys, and print the arrival
order of each one:

```cpp run
// Is std::sort stable? Sort records that share a key and watch the tags.
#include <algorithm>
#include <cstdio>
#include <vector>

struct Item {
    int key;
    int tag;  // the order the item arrived in
};

bool by_key(const Item& a, const Item& b) {
    return a.key < b.key;
}

std::vector<Item> make_items() {
    std::vector<Item> v;
    // Eight keys, eight items each, arriving in tag order.
    for (int round = 0; round < 8; ++round)
        for (int k = 0; k < 8; ++k)
            v.push_back(Item{k, static_cast<int>(v.size())});
    return v;
}

void print_tags(const char* label, const std::vector<Item>& v) {
    std::printf("%-14s", label);
    for (const Item& it : v)
        std::printf(" %d", it.tag);
    std::printf("\n");
}

int main() {
    const std::vector<Item> base = make_items();

    std::vector<Item> sorted = base;
    std::sort(sorted.begin(), sorted.end(), by_key);

    std::vector<Item> stable = base;
    std::stable_sort(stable.begin(), stable.end(), by_key);

    std::printf("keys          ");
    for (const Item& it : base)
        std::printf(" %d", it.key);
    std::printf("\n");
    print_tags("arrival tags", base);
    print_tags("std::sort", sorted);
    print_tags("stable_sort", stable);

    // Key 0 arrived with tags 0, 8, 16, ... in that order. A stable sort must
    // keep them ascending; std::sort is free to interleave them.
    int sort_ascending = 1;
    int stable_ascending = 1;
    int previous_sort = -1;
    int previous_stable = -1;
    for (const Item& it : sorted)
        if (it.key == 0) {
            if (it.tag < previous_sort)
                sort_ascending = 0;
            previous_sort = it.tag;
        }
    for (const Item& it : stable)
        if (it.key == 0) {
            if (it.tag < previous_stable)
                stable_ascending = 0;
            previous_stable = it.tag;
        }

    bool same = true;
    for (std::size_t i = 0; i < sorted.size(); ++i)
        if (sorted[i].tag != stable[i].tag)
            same = false;

    std::printf("\nkey 0's tags stayed in arrival order:\n");
    std::printf("  std::sort    %s\n", sort_ascending ? "yes" : "no");
    std::printf("  stable_sort  %s\n", stable_ascending ? "yes" : "no");
    std::printf("the two orders agree: %s\n", same ? "yes" : "no");
}
```

```text
keys           0 1 2 3 4 5 6 7 0 1 2 3 4 5 6 7 0 1 2 3 4 5 6 7 0 1 2 3 4 5 6 7 0 1 2 3 4 5 6 7 0 1 2 3 4 5 6 7 0 1 2 3 4 5 6 7 0 1 2 3 4 5 6 7
arrival tags   0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47 48 49 50 51 52 53 54 55 56 57 58 59 60 61 62 63
std::sort      0 8 32 24 56 48 40 16 33 57 1 49 9 41 17 25 2 18 58 50 42 26 10 34 3 11 19 59 51 43 27 35 36 28 60 4 44 12 52 20 5 29 37 61 45 21 13 53 30 38 62 22 46 14 6 54 31 55 47 7 15 23 39 63
stable_sort    0 8 16 24 32 40 48 56 1 9 17 25 33 41 49 57 2 10 18 26 34 42 50 58 3 11 19 27 35 43 51 59 4 12 20 28 36 44 52 60 5 13 21 29 37 45 53 61 6 14 22 30 38 46 54 62 7 15 23 31 39 47 55 63

key 0's tags stayed in arrival order:
  std::sort    no
  stable_sort  yes
the two orders agree: no
```

The keys come out sorted in both cases — that is the part both sorts guarantee. The
tags are where they part. Key 0 arrived with tags 0, 8, 16, 24, 32, 40, 48 and 56,
in that order. `std::sort` returned them as 0, 8, 32, 24, 56, 48, 40 and 16: the
same eight records, in an order that has nothing to do with when they arrived.
`stable_sort` returned them ascending.

:::scenario The report that sorted itself wrong
A service writes an audit log as records with a timestamp and an actor, and a
reporting job sorts the day's records by actor. Two records from the same actor in
the same second come out in a different order every time the job runs, so the
"before" and "after" rows of the same action swap places, and a reviewer reading
the report sees the actor do things in an impossible sequence. Nobody changed the
sort. The job used `std::sort`, and the record order it was relying on was never
guaranteed.

:::solution
There are two fixes and they are not equivalent. `stable_sort` keeps the arrival
order, at the cost of the buffer `stable_sort` needs — the block above shows its
comparison count is higher than `std::sort`'s. The other fix is to stop relying on
the arrival order: sort by a comparator that names every field the report cares
about, so `(actor, second, sequence)` is the key and the order is fully determined.
Prefer the second when you can, because it makes the requirement explicit in the
code rather than in a property of the algorithm — and use `stable_sort` when the
arrival order *is* the tie-break you want.
:::

The rule that follows is mechanical. If two records can compare equal and their
relative order matters, either say so with a comparator that includes the
tie-break, or say so with `stable_sort`. "It happened to come out right" is not one
of the options, because the library is allowed to change its mind about the input
that made it come out right.

## The k-th element without sorting

Finding the median of a million values does not require putting them in order, and
the standard library has the operation that says so:

```cpp run
// Finding the median: a full sort against nth_element.
//
// The interesting column is comparisons *per element*. A full sort's grows
// with n; a selection's does not.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>

namespace {
long long g_compares = 0;

unsigned next_random(unsigned& x) {
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    return x;
}
}  // namespace

struct Counted {
    int value;
};

bool operator<(const Counted& a, const Counted& b) {
    ++g_compares;
    return a.value < b.value;
}

std::vector<Counted> make_data(int n, unsigned seed) {
    std::vector<Counted> v;
    v.reserve(static_cast<std::size_t>(n));
    unsigned x = seed;
    for (int i = 0; i < n; ++i)
        v.push_back(Counted{static_cast<int>(next_random(x) % 100000000u)});
    return v;
}

long long count_sort(std::vector<Counted> v) {
    g_compares = 0;
    std::sort(v.begin(), v.end());
    return g_compares;
}

long long count_nth(std::vector<Counted> v) {
    g_compares = 0;
    std::nth_element(v.begin(), v.begin() + v.size() / 2, v.end());
    return g_compares;
}

int main() {
    const unsigned seed = 4242u;
    std::printf("%10s %14s %14s %9s %9s %9s\n", "n", "full sort",
                "nth_element", "sort/n", "nth/n", "log2(n)");
    for (int n : {1000, 10000, 100000, 1000000}) {
        const std::vector<Counted> data = make_data(n, seed);
        const long long s = count_sort(data);
        const long long t = count_nth(data);
        std::printf("%10d %14lld %14lld %9.1f %9.1f %9.1f\n", n, s, t,
                    static_cast<double>(s) / n, static_cast<double>(t) / n,
                    std::log2(static_cast<double>(n)));
    }

    // The selection's per-element count does not settle down as n grows; it
    // moves with the input. Three different inputs of the same size:
    const int n = 100000;
    std::printf("\nnth_element comparisons per element at n = %d:\n", n);
    for (unsigned s : {4242u, 777u, 99999u}) {
        const long long t = count_nth(make_data(n, s));
        std::printf("  seed %-7u %9.2f\n", s, static_cast<double>(t) / n);
    }

    // The counts mean nothing unless the answer is right.
    std::vector<Counted> reference = make_data(n, seed);
    std::sort(reference.begin(), reference.end());
    const int expected = reference[static_cast<std::size_t>(n) / 2].value;
    std::vector<Counted> selected = make_data(n, seed);
    std::nth_element(selected.begin(), selected.begin() + n / 2, selected.end());
    std::printf("\nnth_element put the median in place: %s\n",
                selected[static_cast<std::size_t>(n) / 2].value == expected ? "yes"
                                                                          : "no");
}
```

```text
         n      full sort    nth_element    sort/n     nth/n   log2(n)
      1000          11581           3253      11.6       3.3      10.0
     10000         150926          20728      15.1       2.1      13.3
    100000        1858614         171275      18.6       1.7      16.6
   1000000       22529655        3227026      22.5       3.2      19.9

nth_element comparisons per element at n = 100000:
  seed 4242         1.71
  seed 777          2.77
  seed 99999        3.88

nth_element put the median in place: yes
```

Read the per-element columns, because that is where the two algorithms separate.
The full sort's comparisons per element climb: 11.6, 15.1, 18.6, 22.5 — tracking
`log2(n)` at between 1.12 and 1.16 times it at every size, which is what "the sort
must look at every element a logarithmic number of times" looks like as a number. The
selection's does not climb: 3.3, 2.1, 1.7, 3.2. It has no trend in `n` at all.

It does move, though, and the second table shows what moves it: the input. Three
different inputs of the same size give 1.71, 2.77 and 3.88 comparisons per element.
So the honest statement is the one the numbers support — a full sort costs about
`1.13·n·log2(n)` comparisons, and a selection costs a small multiple of `n` that
depends on the data. The last line checks the answer rather than the cost:
`nth_element` put the median in place.

## Searching a sorted range

`nth_element` needs no order, but a search does, and the binary-search family is
what a sorted range buys you. A million sorted values, one target that is present:

```cpp run
// Searching a sorted vector of a million values with the binary-search family.
#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

namespace {
long long g_compares = 0;
}  // namespace

struct Counted {
    int value;
};

// One comparator, both argument orders -- that is what the binary-search family
// needs: lower_bound calls comp(element, value), upper_bound calls comp(value,
// element).
struct LessValue {
    bool operator()(const Counted& a, int b) const {
        ++g_compares;
        return a.value < b;
    }
    bool operator()(int a, const Counted& b) const {
        ++g_compares;
        return a < b.value;
    }
};

int main() {
    const int n = 1000000;
    std::vector<Counted> v;
    v.reserve(static_cast<std::size_t>(n));
    for (int i = 0; i < n; ++i)
        v.push_back(Counted{i * 2});  // even values, sorted, one gap between

    const int present = 500000;  // v[250000]
    const int absent = 500001;   // in the gap
    const LessValue less;

    std::printf("%-16s %14s %22s\n", "operation", "comparisons", "result");

    g_compares = 0;
    auto lb = std::lower_bound(v.begin(), v.end(), present, less);
    const long long lb_cmp = g_compares;

    g_compares = 0;
    auto ub = std::upper_bound(v.begin(), v.end(), present, less);
    const long long ub_cmp = g_compares;

    g_compares = 0;
    auto er = std::equal_range(v.begin(), v.end(), present, less);
    const long long er_cmp = g_compares;

    g_compares = 0;
    const bool bs = std::binary_search(v.begin(), v.end(), present, less);
    const long long bs_cmp = g_compares;

    const auto index = static_cast<long>(lb - v.begin());
    const auto index2 = static_cast<long>(ub - v.begin());
    std::printf("%-16s %14lld %22s\n", "lower_bound", lb_cmp,
                ("v[" + std::to_string(index) + "] = " +
                 std::to_string(lb->value)).c_str());
    std::printf("%-16s %14lld %22s\n", "upper_bound", ub_cmp,
                ("v[" + std::to_string(index2) + "] = " +
                 std::to_string(ub->value)).c_str());
    std::printf("%-16s %14lld %22s\n", "equal_range", er_cmp,
                er.first != er.second ? "one match" : "none");
    std::printf("%-16s %14lld %22s\n", "binary_search", bs_cmp,
                bs ? "true" : "false");

    g_compares = 0;
    const auto lb2 = std::lower_bound(v.begin(), v.end(), absent, less);
    const long long lb2_cmp = g_compares;
    std::printf("\nabsent value %d: lower_bound made %lld comparisons and "
                "landed on %d\n",
                absent, lb2_cmp, lb2->value);
}
```

```text
operation           comparisons                 result
lower_bound                  19     v[250000] = 500000
upper_bound                  20     v[250001] = 500002
equal_range                  39              one match
binary_search                20                   true

absent value 500001: lower_bound made 20 comparisons and landed on 500002
```

`log2(1,000,000)` is 19.93, and the counts land where that predicts: 19 comparisons
for `lower_bound`, 20 for `upper_bound`, 20 for `binary_search`, and 39 for
`equal_range`, which is a `lower_bound` and an `upper_bound` and therefore the sum.
The result column shows the distinction the two bounds exist for: `lower_bound`
lands on the first value **not less than** the target and finds 500,000, while
`upper_bound` lands on the first value **greater** than it and finds 500,002.

The last line is the case that matters in practice, because a search that finds
nothing is the common one. The target 500,001 is absent — the vector holds only even
values — and `lower_bound` still answers in 20 comparisons, landing on 500,002, which
is exactly the insertion point. A binary search does not need the value to be there
to be useful.

## A comparator that is not an ordering

Every sort in this chapter was handed a comparator. The one the algorithms require
is a *strict weak ordering*, and one character is enough to break it:

```cpp run-san-catch
// A comparator that says "less or equal" is not a strict weak ordering.
// std::sort is allowed to assume it is one, and it acts on that assumption.
#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
    // A thousand equal values. Every comparison the sort makes is between two
    // elements the comparator calls ordered -- it says 7 is less than 7.
    std::vector<int> v(1000, 7);

    std::printf("sorting 1000 equal values with `a <= b`\n");
    std::fflush(stdout);
    std::sort(v.begin(), v.end(), [](int a, int b) { return a <= b; });
    std::printf("finished\n");
}
```

```text
ERROR: AddressSanitizer: heap-buffer-overflow
```

:::danger `a <= b` is not a comparator
`std::sort`'s comparator must answer "is `a` strictly less than `b`", so the answer
to `comp(x, x)` must be `false` for every `x`. `a <= b` answers `true` when the two
are equal, which says that every element is less than itself, and no ordering has
that property. The standard's response to a comparator that is not a strict weak
ordering is that the behaviour is undefined — and undefined includes *reading past
the end of the vector*, which is what the sanitizer caught here, in the sort's own
partition step.
:::

Two things about that report are worth more than the error itself.

The first is that the bug is silent on most inputs. A comparator that is merely
inconsistent does not have to be diagnosed, does not have to crash, and usually
produces an array that looks sorted — the report above needed a thousand *equal*
values to appear. An invalid ordering is not a mistake the compiler or the runtime
is obliged to catch, which is exactly why the one-character version is worth
recognising on sight.

The second is the shape of the fix. The correct comparator for ascending order is
`a < b`. If you want the reverse, it is `a > b` — not `a >= b`. Both of the wrong
versions are the same mistake, and both are written by people who are thinking
about the comparison they want rather than the predicate the algorithm needs.

## The sort that is not there

A list has no `operator-` between its iterators, and that single missing operation
is why you cannot sort one with `std::sort`:

```cpp bad
// std::sort needs random-access iterators. A std::list has bidirectional ones.
#include <algorithm>
#include <list>

int main() {
    std::list<int> values{3, 1, 2};
    std::sort(values.begin(), values.end());
}
```

```text
error: invalid operands to binary expression ('std::__list_iterator<int, void *>' and 'std::__list_iterator<int, void *>')
```

The diagnostic points at `__last - __first`, which is the first thing `std::sort`
does. `std::sort` requires random-access iterators — it needs to jump to the middle
of the range in constant time — and a `std::list` provides bidirectional ones, which
can step but cannot jump. This is not a limitation to work around with a cast or a
copy: `std::list` carries its own `sort` member for precisely this reason, and a
linked list is sorted by relinking its nodes rather than by moving its elements.

:::pitfall The container decides which algorithms exist
The failure above is a *feature* of the iterator categories, and it applies well
beyond sorting. `std::sort`, `std::nth_element`, `std::partial_sort` and
`std::lower_bound` all need random access; a `std::list` or a `std::map` iterator
cannot be handed to any of them. `std::find`, `std::count` and `std::for_each` work
on anything that can be stepped through. When a standard algorithm refuses to
compile, the message names the iterator category, and the answer is usually "use
the container's own member" or "use the algorithm that matches what you have".
:::

## What the optimiser does not change

Chapters 60 and 61 each ended with a measurement that moved when the source was
recompiled with `-O2`. This one does not:

```sh run-project
# The comparison counts do not depend on the optimiser. The harness already
# built `prog` from this source with no -O flag; build the same source again
# with -O2 and compare the two transcripts byte for byte.
clang++ -std=c++17 -Wall -Wextra -Werror -O2 -o prog_opt sortcount.cpp

./prog > default.txt
./prog_opt > opt2.txt

if cmp -s default.txt opt2.txt; then
    echo "the -O2 transcript is identical to the default build: yes"
else
    echo "the -O2 transcript is identical to the default build: no"
fi
tail -n 1 opt2.txt
```

```text
the -O2 transcript is identical to the default build: yes
  100000            -      1851252      3515424      1722909    1660964
```

The two transcripts are identical, byte for byte. That is the difference between
the two kinds of number this part of the book has used, and it is worth stating
plainly. A *duration* is a property of the algorithm and the compiler and the
machine and the load on it, which is why Chapter 60 could not put one in a fence. A
*count* is a property of the algorithm and the input. The optimiser cannot remove a
comparison, because removing it would change what the program computes — it can only
make the surrounding loop cheaper, and the count does not see that.

That is not an argument that counts are the whole truth. It is an argument that they
are the part of the truth you can check, and that a claim you can check is worth more
than a claim you can only believe.

## Key takeaways

- **A comparison count is reproducible; a duration is not.** `std::sort`'s count is
  1.11 to 1.15 times `n·log2(n)` at three sizes, and the `-O2` transcript is
  byte-identical to the default one.
- **Insertion sort is quadratic.** 255,602 comparisons for a thousand values,
  25,280,670 for ten thousand.
- **A naive quicksort is `n(n−1)/2` on sorted or all-equal input** — 499,500 at
  n = 1,000 — and within 0.04 per cent of `std::sort` on random input (55,834
  against 55,817 at n = 4,000).
- **`heap_sort` makes fewer comparisons than `std::sort`** — 0.92, 0.93 and 0.93
  times as many — so the comparison count does not rank the sorts the way their
  reputations do.
- **`std::sort` is not stable.** Key 0 arrived 0, 8, 16, … and came back
  0, 8, 32, 24, 56, 48, 40, 16. Use `stable_sort`, or name the tie-break.
- **A full sort's comparisons per element grow like `log2(n)`** (11.6 to 22.5);
  `nth_element`'s do not (3.3, 2.1, 1.7, 3.2) and move with the data instead.
- **Binary search answers in about twenty comparisons among a million values** —
  19 for `lower_bound`, 20 for `binary_search` — against 1,000,000 for a scan, and
  it works on an absent value too.
- **`a <= b` is not a strict weak ordering**, and `std::sort` will read past the end
  of a thousand equal values when you hand it one.

## Practice

- [ ] Count the comparisons insertion sort and `std::sort` each make on input that is
      already sorted, on input in the opposite order, and on random input, at one
      size. Say which sort wins on which input.
- [ ] Count the comparisons for finding the ten smallest values three ways: a full
      sort, `partial_sort`, and `nth_element`. Report all three at one size.
- [ ] Count the comparisons for answering "is this value present" by scanning an
      unsorted vector, by `binary_search` on a sorted one, and by `std::set::find`.
      The value is absent.
- [ ] Sort a table by two fields two ways — one comparator on both fields, and two
      passes where only the second is stable — and show that the two orders agree.
      Then replace the second pass with `std::sort` and show that they do not.

## Solutions

:::solution Exercise 1

Adaptivity is a two-edged property, and the counts show both edges:

```cpp run
// Insertion sort is adaptive: it is cheap on data that is already in order.
// std::sort is not. Count the comparisons on three inputs.
#include <algorithm>
#include <cstdio>
#include <vector>

namespace {
long long g_compares = 0;

unsigned next_random(unsigned& x) {
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    return x;
}
}  // namespace

struct Counted {
    int value;
};

bool operator<(const Counted& a, const Counted& b) {
    ++g_compares;
    return a.value < b.value;
}

long long count_insertion(std::vector<Counted> v) {
    g_compares = 0;
    for (std::size_t i = 1; i < v.size(); ++i) {
        Counted key = v[i];
        std::size_t j = i;
        while (j > 0 && key < v[j - 1]) {
            v[j] = v[j - 1];
            --j;
        }
        v[j] = key;
    }
    return g_compares;
}

long long count_std(std::vector<Counted> v) {
    g_compares = 0;
    std::sort(v.begin(), v.end());
    return g_compares;
}

int main() {
    const int n = 10000;
    std::vector<Counted> sorted;
    sorted.reserve(static_cast<std::size_t>(n));
    for (int i = 0; i < n; ++i)
        sorted.push_back(Counted{i});

    std::vector<Counted> reversed(sorted.rbegin(), sorted.rend());

    std::vector<Counted> random;
    random.reserve(static_cast<std::size_t>(n));
    unsigned x = 24680u;
    for (int i = 0; i < n; ++i)
        random.push_back(Counted{static_cast<int>(next_random(x) % 1000000u)});

    std::printf("%-12s %14s %14s\n", "input", "insertion", "std::sort");
    std::printf("%-12s %14lld %14lld\n", "sorted", count_insertion(sorted),
                count_std(sorted));
    std::printf("%-12s %14lld %14lld\n", "reversed", count_insertion(reversed),
                count_std(reversed));
    std::printf("%-12s %14lld %14lld\n", "random", count_insertion(random),
                count_std(random));
}
```

```text
input             insertion      std::sort
sorted                 9999          20006
reversed           49995000          30021
random             24748531         149593
```

On input that is already in order, insertion sort makes 9,999 comparisons — one per
element after the first — and `std::sort` makes 20,006. The simple sort wins, by
about a factor of two. On input in the opposite order insertion sort makes
49,995,000 comparisons, which is `n(n−1)/2` exactly, and `std::sort` makes 30,021:
insertion sort is 1,665 times worse. On random input it is 24,748,531 against
149,593, a factor of 165.

So "insertion sort is O(n²) and `std::sort` is O(n log n)" is true and is not the
whole answer, because the input decides which regime you are in. Insertion sort is
the right sort for data that is *nearly* in order, which is why it is the last step
inside `std::sort` itself — and it is the wrong sort for anything else.

:::

:::solution Exercise 2

The three answers differ by a factor of eighteen at the small end:

```cpp run
// The k smallest values: a full sort, a partial sort, and a selection.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>

namespace {
long long g_compares = 0;

unsigned next_random(unsigned& x) {
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    return x;
}
}  // namespace

struct Counted {
    int value;
};

bool operator<(const Counted& a, const Counted& b) {
    ++g_compares;
    return a.value < b.value;
}

std::vector<Counted> make_data(int n, unsigned seed) {
    std::vector<Counted> v;
    v.reserve(static_cast<std::size_t>(n));
    unsigned x = seed;
    for (int i = 0; i < n; ++i)
        v.push_back(Counted{static_cast<int>(next_random(x) % 100000000u)});
    return v;
}

long long count_sort(std::vector<Counted> v) {
    g_compares = 0;
    std::sort(v.begin(), v.end());
    return g_compares;
}

long long count_partial(std::vector<Counted> v, int k) {
    g_compares = 0;
    std::partial_sort(v.begin(), v.begin() + k, v.end());
    return g_compares;
}

long long count_nth(std::vector<Counted> v, int k) {
    g_compares = 0;
    std::nth_element(v.begin(), v.begin() + k, v.end());
    return g_compares;
}

int main() {
    const int n = 100000;
    const std::vector<Counted> data = make_data(n, 31337u);
    const long long full = count_sort(data);

    std::printf("%10s %14s %14s %14s %12s\n", "k", "full sort",
                "partial_sort", "nth_element", "n*log2(k)");
    for (int k : {10, 100, 1000, 10000}) {
        const double target = n * std::log2(static_cast<double>(k));
        std::printf("%10d %14lld %14lld %14lld %12.0f\n", k, full,
                    count_partial(data, k), count_nth(data, k), target);
    }

    // The answers must agree, or the comparison counts are meaningless.
    // nth_element does not sort its prefix, so check the property it promises:
    // the element at k is the one that belongs there.
    std::vector<Counted> reference = data;
    std::sort(reference.begin(), reference.end());

    std::vector<Counted> a = data;
    std::partial_sort(a.begin(), a.begin() + 10, a.end());
    int agree = 1;
    for (int i = 0; i < 10; ++i)
        if (a[static_cast<std::size_t>(i)].value !=
            reference[static_cast<std::size_t>(i)].value)
            agree = 0;

    std::vector<Counted> b = data;
    std::nth_element(b.begin(), b.begin() + 10, b.end());
    const int at_k = b[10].value == reference[10].value;

    std::printf("\nthe ten smallest agree: %s\n", agree ? "yes" : "no");
    std::printf("nth_element put the right value at index 10: %s\n",
                at_k ? "yes" : "no");
}
```

```text
         k      full sort   partial_sort    nth_element    n*log2(k)
        10        1875431         100389         140534       332193
       100        1875431         107994         140694       664386
      1000        1875431         187558         148808       996578
     10000        1875431         777582         150292      1328771

the ten smallest agree: yes
nth_element put the right value at index 10: yes
```

The full sort costs 1,875,431 comparisons whatever you ask for afterwards. Asking
for the ten smallest with `partial_sort` costs 100,389 — 18.7 times less — and even
asking for the ten thousand smallest costs 777,582, still less than half the full
sort. `nth_element` is nearly flat across the same range: 140,534 at k = 10 and
150,292 at k = 10,000, a rise of seven per cent, because it only has to place one
element and does not care how many others you wanted.

The last two lines check that the cheap answers are the right answers: the ten
smallest agree with the full sort, and `nth_element` put the correct value at index
ten. Note that `nth_element` does *not* sort the ten smallest — it guarantees only
that the element at the position you asked for is the one that belongs there. If you
want them in order, that is `partial_sort`.

:::

:::solution Exercise 3

A million values, a target that is not among them:

```cpp run
// Is x in this data? A linear scan, a binary search, and a tree lookup.
#include <algorithm>
#include <cstdio>
#include <set>
#include <vector>

namespace {
long long g_compares = 0;
}  // namespace

struct Counted {
    int value;
};

bool operator<(const Counted& a, const Counted& b) {
    ++g_compares;
    return a.value < b.value;
}

int main() {
    const int n = 1000000;
    std::vector<Counted> sorted;
    sorted.reserve(static_cast<std::size_t>(n));
    for (int i = 0; i < n; ++i)
        sorted.push_back(Counted{i * 2});

    std::vector<int> plain;
    plain.reserve(static_cast<std::size_t>(n));
    for (const Counted& c : sorted)
        plain.push_back(c.value);

    // A value that is not present, so every structure has to run to the end.
    const int target = 1000001;

    g_compares = 0;
    int found = 0;
    for (int v : plain) {
        ++g_compares;
        if (v == target) {
            found = 1;
            break;
        }
    }
    const long long linear = g_compares;

    g_compares = 0;
    const bool in_sorted = std::binary_search(sorted.begin(), sorted.end(),
                                              Counted{target});
    const long long binary = g_compares;

    std::set<Counted> tree(sorted.begin(), sorted.end());
    g_compares = 0;
    const bool in_tree = tree.find(Counted{target}) != tree.end();
    const long long tree_cmp = g_compares;

    std::printf("%-24s %14s %10s\n", "structure", "comparisons", "found");
    std::printf("%-24s %14lld %10s\n", "unsorted vector, scan", linear,
                found ? "yes" : "no");
    std::printf("%-24s %14lld %10s\n", "sorted vector, binary_search", binary,
                in_sorted ? "yes" : "no");
    std::printf("%-24s %14lld %10s\n", "std::set, find", tree_cmp,
                in_tree ? "yes" : "no");
    std::printf("\nn = %d, and the value searched for is absent\n", n);
}
```

```text
structure                   comparisons      found
unsorted vector, scan           1000000         no
sorted vector, binary_search             21         no
std::set, find                       28         no

n = 1000000, and the value searched for is absent
```

The scan makes 1,000,000 comparisons — it has no choice, because nothing about an
unsorted vector tells it when to stop. `binary_search` makes 21 and `std::set::find`
makes 28. Both are logarithmic, and the difference between them is the price of the
structure: a `std::set` is a balanced tree that stores one node per element and
follows a pointer at every step, so it makes 28 comparisons where the contiguous
vector makes 21 — and it had to be built one node at a time before the search could
start, which is Chapter 61's allocation count arriving as a construction cost.

That is the trade in one line. A sorted vector is cheaper to search *and* cheaper to
store; a `std::set` is the structure to choose when the collection has to change
while you are searching it, because inserting into a sorted vector is the linear
operation from Chapter 61 and inserting into a tree is logarithmic.

:::

:::solution Exercise 4

The two-pass trick works, and only because the second pass is stable:

```cpp run
// Sorting by two keys: one comparator that looks at both, against two passes
// where only the second one has to be stable.
#include <algorithm>
#include <cstdio>
#include <vector>

namespace {
long long g_compares = 0;
}  // namespace

struct Row {
    int dept;
    int name;
};

int by_dept_then_name(const Row& a, const Row& b) {
    ++g_compares;
    if (a.dept != b.dept)
        return a.dept < b.dept;
    return a.name < b.name;
}

int by_name(const Row& a, const Row& b) {
    ++g_compares;
    return a.name < b.name;
}

int by_dept(const Row& a, const Row& b) {
    ++g_compares;
    return a.dept < b.dept;
}

std::vector<Row> make_rows() {
    std::vector<Row> v;
    unsigned x = 13579u;
    for (int i = 0; i < 4000; ++i) {
        x ^= x << 13;
        x ^= x >> 17;
        x ^= x << 5;
        v.push_back(Row{static_cast<int>(x % 8), static_cast<int>(i)});
    }
    return v;
}

int main() {
    const std::vector<Row> base = make_rows();

    std::vector<Row> one_pass = base;
    g_compares = 0;
    std::sort(one_pass.begin(), one_pass.end(), by_dept_then_name);
    const long long one_cmp = g_compares;

    std::vector<Row> two_pass = base;
    g_compares = 0;
    std::sort(two_pass.begin(), two_pass.end(), by_name);
    std::stable_sort(two_pass.begin(), two_pass.end(), by_dept);
    const long long two_cmp = g_compares;

    int same = 1;
    for (std::size_t i = 0; i < base.size(); ++i)
        if (one_pass[i].dept != two_pass[i].dept ||
            one_pass[i].name != two_pass[i].name)
            same = 0;

    std::printf("rows: %zu, departments: 8\n", base.size());
    std::printf("%-34s %12lld\n", "one comparator on (dept, name)", one_cmp);
    std::printf("%-34s %12lld\n", "sort by name, stable_sort by dept", two_cmp);
    std::printf("\nthe two orders are identical: %s\n", same ? "yes" : "no");

    // Why the second pass has to be stable: the same two passes with a
    // non-stable second pass lose the name ordering inside each department.
    std::vector<Row> unstable = base;
    std::sort(unstable.begin(), unstable.end(), by_name);
    std::sort(unstable.begin(), unstable.end(), by_dept);
    int still_same = 1;
    for (std::size_t i = 0; i < base.size(); ++i)
        if (unstable[i].name != two_pass[i].name)
            still_same = 0;
    std::printf("the same passes with std::sort twice agree: %s\n",
                still_same ? "yes" : "no");
}
```

```text
rows: 4000, departments: 8
one comparator on (dept, name)            53488
sort by name, stable_sort by dept         89035

the two orders are identical: yes
the same passes with std::sort twice agree: no
```

Sorting four thousand rows by two fields takes 53,488 comparisons with a single
comparator and 89,035 with two passes — 1.66 times as much, because the rows are
compared twice. Both orders come out identical, which is the property that makes the
two-pass form worth knowing: it lets you sort by a key you can name one pass at a
time.

The last line is the trap. Run the same two passes with `std::sort` for both, and the
orders no longer agree — the second pass scrambles the tie-break the first pass
established. The second pass must be stable, and that is not a detail of the
implementation: it is the whole mechanism.

:::
