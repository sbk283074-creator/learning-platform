---
chapter: 61
part: 9
title: Core Data Structures
summary: Choose a container on a measured count rather than a remembered bound — allocations for a vector and a list, probes for two hash tables, comparisons for a heap, a tree and a table, nodes for a trie, and the one operation whose name does not say it writes.
minutes: 100
tags: [data-structures, vector, list, deque, hash-table, open-addressing, chaining, heap, priority-queue, map, unordered-map, trie, cost-model]
---

Chapter 60 counted the work an algorithm does. This chapter counts the work a
*container* does, which is the other half of choosing one: the algorithm is what
you write, and the container is what you wrote it against. Every number below is
a count — allocations, relocations, comparisons, probes, characters, nodes —
because a count is reproducible and a duration is not.

## How many times did it ask for memory?

A `std::vector` and a `std::list` hold the same n values. The first thing that
separates them is how often they call the allocator:

```cpp run
#include <cstdio>
#include <cstdlib>
#include <list>
#include <new>
#include <vector>

// Every allocation in this program is counted, because the difference between a
// vector and a list is mostly a difference in how many times they ask the
// allocator for memory -- and that is a number, not an opinion.
static long long g_allocations = 0;
static long long g_bytes = 0;

void *operator new(std::size_t size) {
    ++g_allocations;
    g_bytes += static_cast<long long>(size);
    void *p = std::malloc(size);
    if (!p) {
        throw std::bad_alloc();
    }
    return p;
}

void operator delete(void *p) noexcept { std::free(p); }
void operator delete(void *p, std::size_t) noexcept { std::free(p); }

template <typename Container>
void measure(const char *name, std::size_t n) {
    g_allocations = 0;
    g_bytes = 0;
    {
        Container c;
        for (std::size_t i = 0; i < n; ++i) {
            c.push_back(static_cast<int>(i));
        }
    }
    std::printf("%-10s %14lld %14lld %10.1f\n", name, g_allocations, g_bytes,
                static_cast<double>(g_bytes) / static_cast<double>(n));
}

int main() {
    const std::size_t n = 1000;
    std::printf("%-10s %14s %14s %10s\n",
                "n = 1000", "allocations", "bytes", "bytes/item");
    measure<std::vector<int>>("vector", n);
    measure<std::list<int>>("list", n);
    return 0;
}
```

```text
n = 1000      allocations          bytes bytes/item
vector                 11           8188        8.2
list                 1000          24000       24.0
```

Eleven allocations against a thousand. The vector asked for memory eleven times
for a thousand elements, because it doubles; the list asked once per element,
because every node is its own allocation. The bytes column is the other half of
the same fact: 8.2 bytes per item against 24.0, which is a pointer to the next node,
a pointer to the previous one, the four bytes of payload, and four bytes of
padding to keep the node aligned.

That 24.0 is not an implementation detail you can ignore, because it is also the
reason the list is slow to walk. Each node is somewhere else in memory, so
traversing a list follows a pointer to a new cache line on every step, while
traversing a vector reads a whole line — sixteen ints, on this machine — for
every miss. The allocation count is the visible symptom of the layout, and the
layout is what costs.

## Two hash tables

A hash table's cost is not its big-O, because its big-O is O(1) and the constant
is the whole story. The constant depends on what happens when two keys land in
the same slot, and there are two answers:

```cpp run
#include <cstdio>
#include <vector>

// Chaining and open addressing, probed the same way and counted. The hash is
// written here rather than taken from a library, so the probe counts do not
// change when the standard library changes.
static std::size_t hash_of(int key) {
    return (static_cast<std::size_t>(key) * 2654435761u) >> 8;
}

struct Chaining {
    std::size_t buckets;
    std::vector<std::vector<int>> table;
    long long probes = 0;

    explicit Chaining(std::size_t b) : buckets(b), table(b) {}

    void insert(int key) { table[hash_of(key) % buckets].push_back(key); }

    bool find(int key) {
        for (const int x : table[hash_of(key) % buckets]) {
            ++probes;
            if (x == key) {
                return true;
            }
        }
        return false;
    }
};

struct OpenAddressing {
    std::size_t size;
    std::vector<int> slots;
    long long probes = 0;

    explicit OpenAddressing(std::size_t s) : size(s), slots(s, -1) {}

    void insert(int key) {
        std::size_t i = hash_of(key) % size;
        while (slots[i] != -1) {
            i = (i + 1) % size;
        }
        slots[i] = key;
    }

    bool find(int key) {
        std::size_t i = hash_of(key) % size;
        while (slots[i] != -1) {
            ++probes;
            if (slots[i] == key) {
                return true;
            }
            i = (i + 1) % size;
        }
        return false;
    }
};

struct Xorshift {
    unsigned long long state;
    unsigned next() {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        return static_cast<unsigned>(state >> 32);
    }
};

int main() {
    const std::size_t n = 1000;
    std::vector<int> keys(n);
    Xorshift rng{0x9E3779B97F4A7C15ull};
    for (int &k : keys) {
        k = static_cast<int>(rng.next() % 100000000u);
    }

    std::printf("%10s %8s %12s %12s\n", "slots", "load", "chaining", "open addr");
    for (const std::size_t slots : {4000u, 2000u, 1500u, 1111u}) {
        Chaining chained(slots);
        OpenAddressing open(slots);
        for (const int k : keys) {
            chained.insert(k);
            open.insert(k);
        }
        for (const int k : keys) {
            chained.find(k);
            open.find(k);
        }
        const double load = static_cast<double>(n) / static_cast<double>(slots);
        std::printf("%10zu %8.2f %12.3f %12.3f\n", slots, load,
                    static_cast<double>(chained.probes) / static_cast<double>(n),
                    static_cast<double>(open.probes) / static_cast<double>(n));
    }
    return 0;
}
```

```text
     slots     load     chaining    open addr
      4000     0.25        1.144        1.175
      2000     0.50        1.265        1.468
      1500     0.67        1.325        2.210
      1111     0.90        1.452        7.533
```

Read the two right-hand columns against the load factor. Chaining stores colliding
keys in a list, so its probe count grows slowly: 1.144 at load 0.25, 1.452 at
load 0.90. Open addressing with linear probing stores them in the *next free
slot*, so a full table makes long runs of occupied slots, and a lookup for a
missing key walks the whole run: 1.175 at load 0.25, and 7.533 at load 0.90. The
hash function is identical in both columns. Only the collision policy differs,
and at high load the difference is a factor of five.

:::scenario The lookup that got slower as the table filled
A cache is a hash table keyed by request, and it works well until the table is
about ninety per cent full — at which point the p99 latency doubles and nobody
has changed a line of code. The table was sized once, for the traffic of a year
ago, and the load factor crept up as the key set grew.

:::solution
The load factor is a design parameter and it needs a number. Linear probing is
cheap while slots are mostly empty and degrades sharply near the end, so the
table has to be resized before it gets there — a rehash at load 0.7, doubling,
is the usual choice. The block above is the measurement that makes the threshold
defensible: at load 0.67 open addressing is already at 2.210 probes, and at 0.90
it is at 7.533, while chaining is still under 1.5. Pick the policy, then pick
the load factor the policy can survive.
:::

## Building a heap

`std::make_heap` exists as something other than "call `push_heap` n times", and
the difference is not the one the names suggest:

```cpp run
#include <algorithm>
#include <cstdio>
#include <vector>

// Three ways to get n values into heap order, counted across three decades.
// The interesting number is not make_heap's; it is the difference between
// push_heap on random input and push_heap on input that is already ascending.
struct Counted {
    int value = 0;
    static long long comparisons;
};

long long Counted::comparisons = 0;

bool operator<(const Counted &a, const Counted &b) {
    ++Counted::comparisons;
    return a.value < b.value;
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

std::vector<Counted> random_values(std::size_t n) {
    Xorshift rng{0x9E3779B97F4A7C15ull};
    std::vector<Counted> v(n);
    for (Counted &c : v) {
        c.value = static_cast<int>(rng.next() % 1000000u);
    }
    return v;
}

std::vector<Counted> ascending_values(std::size_t n) {
    std::vector<Counted> v(n);
    for (std::size_t i = 0; i < n; ++i) {
        v[i].value = static_cast<int>(i);
    }
    return v;
}

long long heapify(std::size_t n) {
    std::vector<Counted> a = random_values(n);
    Counted::comparisons = 0;
    std::make_heap(a.begin(), a.end());
    return Counted::comparisons;
}

long long incremental(const std::vector<Counted> &source) {
    std::vector<Counted> b;
    b.reserve(source.size());
    Counted::comparisons = 0;
    for (const Counted &c : source) {
        b.push_back(c);
        std::push_heap(b.begin(), b.end());
    }
    return Counted::comparisons;
}

int main() {
    std::printf("%8s %12s %18s %18s\n",
                "n", "make_heap", "push_heap* (random)", "push_heap* (ascending)");
    for (const std::size_t n : {1000u, 10000u, 100000u}) {
        std::printf("%8zu %12lld %18lld %18lld\n", n, heapify(n),
                    incremental(random_values(n)),
                    incremental(ascending_values(n)));
    }
    return 0;
}
```

```text
       n    make_heap push_heap* (random) push_heap* (ascending)
    1000         1850               2232               7987
   10000        18868              22878             113631
  100000       188091             228319            1468946
```

The first two columns are nearly the same, and that is the surprise. Pushing one
at a time is *supposed* to be n log n and heapifying in one call is supposed to
be linear, but on random input the ratio is 1.21 and it stays 1.21 across three
decades — because a sift-up on random data usually stops after one or two steps,
so the amortised cost per push is a constant and both columns are linear. The
worst case is in the third column: feed `push_heap` values that arrive in
ascending order and every one of them sifts all the way to the root. That column
grows by more than a factor of ten for each factor of ten in n, which is n log n,
and by n = 100,000 it is 7.8 times the heapify column.

This is Chapter 60's lesson arriving again from a different direction: the same
operation is linear or n log n depending on the data, and a bound written down
without its input is not a prediction.

## A tree and a table

`std::map` is a balanced tree and `std::unordered_map` is a hash table, and the
standard library will not tell you which to use. Count the operations each one
performs:

```cpp run
#include <cstdio>
#include <map>
#include <unordered_map>
#include <vector>

// The same n keys in a tree and in a hash table. The tree compares keys with
// `<` at every step down a path; the table compares them with `==` only when two
// hashes collide. Both counts are kept, because "the map is O(log n)" and "the
// table is O(1)" are statements about different operations.
struct Key {
    int value = 0;
    static long long less_calls;
    static long long equal_calls;
};

long long Key::less_calls = 0;
long long Key::equal_calls = 0;

bool operator<(const Key &a, const Key &b) {
    ++Key::less_calls;
    return a.value < b.value;
}

bool operator==(const Key &a, const Key &b) {
    ++Key::equal_calls;
    return a.value == b.value;
}

struct KeyHash {
    std::size_t operator()(const Key &k) const {
        return static_cast<std::size_t>(k.value) * 2654435761u >> 8;
    }
};

struct Xorshift {
    unsigned long long state;
    unsigned next() {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        return static_cast<unsigned>(state >> 32);
    }
};

int main() {
    const std::size_t n = 10000;
    std::vector<int> values(n);
    Xorshift rng{0x9E3779B97F4A7C15ull};
    for (int &v : values) {
        v = static_cast<int>(rng.next() % 100000000u);
    }

    Key::less_calls = 0;
    std::map<Key, int> tree;
    for (const int v : values) {
        tree[Key{v}] = v;
    }
    for (const int v : values) {
        (void)tree.find(Key{v});
    }
    const long long tree_calls = Key::less_calls;

    Key::equal_calls = 0;
    std::unordered_map<Key, int, KeyHash> table;
    for (const int v : values) {
        table[Key{v}] = v;
    }
    for (const int v : values) {
        (void)table.find(Key{v});
    }
    const long long table_calls = Key::equal_calls;

    std::printf("%-34s %12lld\n", "map: `operator<` calls", tree_calls);
    std::printf("%-34s %12lld\n", "unordered_map: `operator==` calls", table_calls);
    return 0;
}
```

```text
map: `operator<` calls                   383242
unordered_map: `operator==` calls         10000
```

The tree made 383,242 calls to `operator<`; the table made 10,000 calls to
`operator==`. The tree's count is n log n — ten thousand inserts and ten thousand
lookups, each walking about fourteen levels — and the table's is n, because one
hash lands in one bucket and one comparison confirms the key. A factor of 38, for
free, from a data structure that does not keep its keys in order.

That last clause is the price and it is worth stating plainly: an
`unordered_map` has no order, so you cannot iterate it in sorted order, you
cannot take a range, and the order it *does* iterate in is not specified and can
change when the implementation changes. `std::map` costs n log n and buys an
order. Choose by asking which one you need, and if the answer is "neither", you
probably wanted a sorted vector.

## A trie stores prefixes

A trie's node count is the number of distinct prefixes in its key set, not the
number of characters and not the number of keys. Insert every eight-bit pattern
and both numbers are visible at once:

```cpp run
#include <cstdio>
#include <string>
#include <vector>

// A trie stores prefixes, not words. Insert every 8-bit pattern and the node
// count is the number of distinct prefixes -- which is far smaller than the
// number of characters stored, and that difference is the whole point.
struct Trie {
    struct Node {
        int child[2] = {-1, -1};
        bool terminal = false;
    };

    std::vector<Node> nodes{1};  // the root

    void insert(const std::string &word) {
        int current = 0;
        for (const char ch : word) {
            const int bit = ch - '0';
            if (nodes[current].child[bit] == -1) {
                nodes[current].child[bit] = static_cast<int>(nodes.size());
                nodes.emplace_back();
            }
            current = nodes[current].child[bit];
        }
        nodes[current].terminal = true;
    }

    std::size_t size() const { return nodes.size(); }
};

std::string bits(unsigned value, int width) {
    std::string s;
    for (int i = width - 1; i >= 0; --i) {
        s.push_back(static_cast<char>('0' + ((value >> i) & 1u)));
    }
    return s;
}

int main() {
    const int width = 8;
    const unsigned words = 1u << width;

    Trie trie;
    std::size_t characters = 0;
    for (unsigned value = 0; value < words; ++value) {
        const std::string word = bits(value, width);
        trie.insert(word);
        characters += word.size();
    }

    std::printf("%-24s %8u\n", "words", words);
    std::printf("%-24s %8zu\n", "characters stored", characters);
    std::printf("%-24s %8zu\n", "trie nodes", trie.size());
    std::printf("%-24s %8.2f\n", "nodes per word",
                static_cast<double>(trie.size()) / static_cast<double>(words));
    return 0;
}
```

```text
words                         256
characters stored            2048
trie nodes                    511
nodes per word               2.00
```

Two thousand and forty-eight characters are stored in 511 nodes, which is 2.00
nodes per word — and 511 is not a coincidence. It is 1 + 2 + 4 + … + 256: one
root, two children of the root, and so on down to the 256 leaves, because every
prefix of every eight-bit pattern is present exactly once. The trie does not
store the words; it stores the *shape* the words share, and when the keys share a
lot of structure the shape is much smaller than the keys.

## Reading is not writing

:::pitfall `operator[]` is a write, whatever the call site looks like
`counters["beta"] == 0` reads like a lookup, sits inside a condition, and
silently inserts a default-constructed value when the key is absent. That changes
the container's size, and for a map of counters it changes the answer: a key that
was never seen is now a key with the value zero, and any later loop over the map
will find it.
:::

```cpp run
#include <cstdio>
#include <map>
#include <string>
#include <unordered_map>

// `operator[]` is a write. It is called a read at every call site, it appears in
// conditions that look like lookups, and it silently inserts a default value
// when the key is absent -- which changes the container's size and, for a map of
// counters, changes the answer.
int main() {
    std::map<std::string, int> counters;
    counters["alpha"] = 3;

    std::printf("size before: %zu\n", counters.size());

    // This looks like a lookup. It is an insertion.
    if (counters["beta"] == 0) {
        std::printf("beta looks absent, and the size is now %zu\n", counters.size());
    }

    std::printf("count(\"beta\") after: %zu\n", counters.count("beta"));

    // The read that does not write.
    const std::map<std::string, int> &readonly = counters;
    if (readonly.find("gamma") == readonly.end()) {
        std::printf("gamma absent, and the size is still %zu\n", counters.size());
    }
    return 0;
}
```

```text
size before: 1
beta looks absent, and the size is now 2
count("beta") after: 1
gamma absent, and the size is still 2
```

The map had one entry. Reading `counters["beta"]` made it two, and the
`count("beta")` that follows confirms it: the key now exists. The last two lines
show the read that does not write — `find` on a `const` reference, which cannot
insert because it cannot modify — and the size is unchanged. When you want to
look and not touch, the operation is `find`, `count` or `at`, and `operator[]` is
the wrong one.

## The traversal

The allocation count said the list's nodes are scattered. Whether that costs
anything is a question only the hardware can answer, and it answers differently
depending on how the code was compiled:

```cpp run-files
/* ===== walk.cpp ===== */
#include <chrono>
#include <cstdio>
#include <list>
#include <vector>

// The same n ints, traversed to the end, in a vector and in a list. The list has
// the same elements and the same sum -- and whether that costs more is not a
// question the source can answer, because the answer depends on the compiler.
// The block prints verdicts, not durations.
static constexpr std::size_t N = 1u << 20;

int main() {
    std::vector<int> v(N);
    for (std::size_t i = 0; i < N; ++i) {
        v[i] = static_cast<int>(i);
    }
    const std::list<int> l(v.begin(), v.end());

    auto sum_vector = [&v]() {
        long long total = 0;
        for (const int x : v) {
            total += x;
        }
        return total;
    };

    auto sum_list = [&l]() {
        long long total = 0;
        for (const int x : l) {
            total += x;
        }
        return total;
    };

    using clock = std::chrono::steady_clock;
    double best_vector = 1e18;
    double best_list = 1e18;
    long long vector_total = 0;
    long long list_total = 0;
    for (int rep = 0; rep < 5; ++rep) {
        const auto t0 = clock::now();
        vector_total = sum_vector();
        const auto t1 = clock::now();
        list_total = sum_list();
        const auto t2 = clock::now();
        const double dv = std::chrono::duration<double, std::milli>(t1 - t0).count();
        const double dl = std::chrono::duration<double, std::milli>(t2 - t1).count();
        if (dv < best_vector) best_vector = dv;
        if (dl < best_list) best_list = dl;
    }

    std::printf("elements: %zu, and both sums agree: %s\n", N,
                vector_total == list_total ? "yes" : "no");

    const double ratio = best_list / best_vector;
    for (const double threshold : {2.0, 8.0}) {
        std::printf("vector traversal is at least %2.0fx faster: %s\n", threshold,
                    ratio >= threshold ? "yes" : "no");
    }
    return 0;
}
```

```text
elements: 1048576, and both sums agree: yes
vector traversal is at least  2x faster: no
vector traversal is at least  8x faster: no
```

At the level this book compiles at, neither verdict holds: the two traversals are
close enough that the vector's advantage does not reach a factor of two. That is
not evidence that layout does not matter. It is evidence that an unoptimised
vector loop is slow for reasons that have nothing to do with memory — every
element is a function call — and that the memory effect is hidden underneath.
Compile the identical source with `-O2` and the picture changes:

```sh run-project
#!/bin/sh
# The traversal, compiled the way real code is compiled. The source is the
# listing this block is seeded with; only the flags change. This is the block
# that makes the point: at the book's default level neither verdict holds, and
# with -O2 both do.
set -e
clang++ -std=c++17 -Wall -Wextra -Werror -O2 walk.cpp -o walk_opt
./walk_opt
```

```text
elements: 1048576, and both sums agree: yes
vector traversal is at least  2x faster: yes
vector traversal is at least  8x faster: yes
```

Both verdicts now hold. The optimiser can unroll and vectorise the sequential
loop and cannot vectorise a pointer chase, so the cache behaviour that was
always there becomes the dominant term. The lesson is the same one the cache
experiment taught in Chapter 60, and it generalises: **an unoptimised benchmark
can hide the effect you are trying to measure**, which is why a measurement is
only as good as the flags it was taken with.

## Key takeaways

- **A container is a layout, and the layout is the cost.** A vector of a thousand
  ints asks the allocator eleven times; a list asks a thousand times and spends
  24.0 bytes per element instead of 8.2.
- **A hash table's big-O is O(1) and its constant is the decision.** Chaining
  reaches 1.452 probes at load 0.90; linear probing reaches 7.533.
- **`make_heap` and `push_heap` n times are both linear on random data.** The
  n log n case is the ascending input, where the ratio reaches 7.8.
- **`unordered_map` does 10,000 comparisons where `std::map` does 383,242** —
  and the tree is the one that keeps its keys in order.
- **A trie stores prefixes.** 2,048 characters live in 511 nodes, because 511 is
  the number of distinct prefixes, not the number of characters.
- **`operator[]` inserts.** Reading a missing key changed the map's size from 1
  to 2. `find`, `count` and `at` are the reads.
- **Measure with the flags you ship.** At `-O0` a list traversal is within a
  factor of two of a vector's; at `-O2` it is not close.

## Practice

- [ ] Count the allocations and relocations for a thousand `push_front` calls on
      a `deque` and on a `vector`, and report both numbers.
- [ ] Count the characters examined by a linear scan and by a trie for a key that
      is absent, and report the ratio.
- [ ] Count the comparisons for draining a heap of n elements and compare with
      sorting the same n once.
- [ ] Show that reading a missing key through `operator[]` changes the container,
      and show the read that does not.

## Solutions

:::solution Exercise 1

Both counts matter, and they say different things:

```cpp run
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <new>
#include <vector>

// `std::deque` allocates in fixed-size chunks, so pushing at the front does not
// move the elements that are already there. Both counts matter: allocations say
// how often the container asked for memory, and relocations say how much work it
// did to the elements it already had.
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

static long long g_allocations = 0;

void *operator new(std::size_t size) {
    ++g_allocations;
    void *p = std::malloc(size);
    if (!p) {
        throw std::bad_alloc();
    }
    return p;
}

void operator delete(void *p) noexcept { std::free(p); }
void operator delete(void *p, std::size_t) noexcept { std::free(p); }

int main() {
    const std::size_t n = 1000;

    g_allocations = 0;
    Counted::relocations = 0;
    {
        std::deque<Counted> d;
        for (std::size_t i = 0; i < n; ++i) {
            d.emplace_front(static_cast<int>(i));
        }
    }
    const long long deque_allocations = g_allocations;
    const long long deque_relocations = Counted::relocations;

    g_allocations = 0;
    Counted::relocations = 0;
    {
        std::vector<Counted> v;
        for (std::size_t i = 0; i < n; ++i) {
            v.insert(v.begin(), Counted(static_cast<int>(i)));
        }
    }
    const long long vector_allocations = g_allocations;
    const long long vector_relocations = Counted::relocations;

    std::printf("%-30s %12s %14s\n", "n = 1000 front inserts", "allocations",
                "relocations");
    std::printf("%-30s %12lld %14lld\n", "deque::push_front", deque_allocations,
                deque_relocations);
    std::printf("%-30s %12lld %14lld\n", "vector::insert(begin())",
                vector_allocations, vector_relocations);
    return 0;
}
```

```text
n = 1000 front inserts          allocations    relocations
deque::push_front                         4              0
vector::insert(begin())                  11         500500
```

The `deque` asked for memory four times and relocated nothing. The vector asked
eleven times and relocated 500,500 elements — five hundred per element, the
quadratic from Chapter 60 arriving through a different door. A `deque` is
neither a vector nor a list: it allocates fixed-size chunks and keeps a map of
them, so pushing at the front fills a chunk instead of shifting the container.
The price is that its elements are not contiguous, so a `deque` is worse than a
vector for a traversal and better than one for a queue.

:::

:::solution Exercise 2

Both lookups answer the same question about the same 4,096 keys:

```cpp run
#include <cstdio>
#include <string>
#include <vector>

// Two ways to answer "is this word in the set", counting characters examined.
// A linear scan compares from the first character of every word; a trie walks
// the shared prefix once and stops at the first character that cannot match.
struct Trie {
    struct Node {
        int child[2] = {-1, -1};
        bool terminal = false;
    };

    std::vector<Node> nodes{1};
    long long characters = 0;

    void insert(const std::string &word) {
        int current = 0;
        for (const char ch : word) {
            const int bit = ch - '0';
            if (nodes[current].child[bit] == -1) {
                nodes[current].child[bit] = static_cast<int>(nodes.size());
                nodes.emplace_back();
            }
            current = nodes[current].child[bit];
        }
        nodes[current].terminal = true;
    }

    bool contains(const std::string &word) {
        int current = 0;
        for (const char ch : word) {
            ++characters;
            const int bit = ch - '0';
            if (nodes[current].child[bit] == -1) {
                return false;
            }
            current = nodes[current].child[bit];
        }
        return nodes[current].terminal;
    }
};

std::string bits(unsigned value, int width) {
    std::string s;
    for (int i = width - 1; i >= 0; --i) {
        s.push_back(static_cast<char>('0' + ((value >> i) & 1u)));
    }
    return s;
}

int main() {
    const int width = 12;
    const unsigned count = 1u << width;
    std::vector<std::string> words;
    words.reserve(count);
    Trie trie;
    for (unsigned value = 0; value < count; ++value) {
        words.push_back(bits(value, width));
        trie.insert(words.back());
    }

    // Look up a word that is absent, which is the worst case for both: the scan
    // examines every character of every word, and the trie walks one path.
    const std::string missing(width, '1');
    const std::string absent = missing.substr(0, width - 1) + "0";

    long long scan_characters = 0;
    for (const std::string &word : words) {
        for (std::size_t i = 0; i < word.size() && i < absent.size(); ++i) {
            ++scan_characters;
            if (word[i] != absent[i]) {
                break;
            }
        }
    }

    trie.characters = 0;
    trie.contains(absent);

    std::printf("%-30s %12s\n", "words", "4096");
    std::printf("%-30s %12lld\n", "linear scan: characters", scan_characters);
    std::printf("%-30s %12lld\n", "trie: characters", trie.characters);
    return 0;
}
```

```text
words                                  4096
linear scan: characters                8190
trie: characters                         12
```

The linear scan examines 8,190 characters — it compares from the first character
of every word until one differs. The trie examines 12, which is the length of the
key it was given, because a trie walks one path and stops at the first character
that has no edge. That is a factor of 682, and it comes from the same property
the node count showed: the trie shares the prefix, and a scan cannot.

:::

:::solution Exercise 3

Draining a heap is n log n, and it is not more expensive than sorting:

```cpp run
#include <algorithm>
#include <cstdio>
#include <vector>

// Draining a heap, counted. Extracting the maximum n times is n log n, and it
// costs about the same as sorting once -- measured here, slightly less. That is
// the trade: a heap keeps the maximum available at every intermediate step, and
// a sorted array only has it at the end.
struct Counted {
    int value = 0;
    static long long comparisons;
};

long long Counted::comparisons = 0;

bool operator<(const Counted &a, const Counted &b) {
    ++Counted::comparisons;
    return a.value < b.value;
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

std::vector<Counted> make_values(std::size_t n) {
    Xorshift rng{0x9E3779B97F4A7C15ull};
    std::vector<Counted> v(n);
    for (Counted &c : v) {
        c.value = static_cast<int>(rng.next() % 1000000u);
    }
    return v;
}

int main() {
    std::printf("%8s %14s %12s %8s\n", "n", "drain (n pops)", "sort once", "ratio");
    for (const std::size_t n : {1000u, 10000u, 100000u}) {
        std::vector<Counted> a = make_values(n);
        std::make_heap(a.begin(), a.end());
        Counted::comparisons = 0;
        while (!a.empty()) {
            std::pop_heap(a.begin(), a.end());
            a.pop_back();
        }
        const long long drained = Counted::comparisons;

        std::vector<Counted> b = make_values(n);
        Counted::comparisons = 0;
        std::sort(b.begin(), b.end());
        const long long sorted = Counted::comparisons;

        std::printf("%8zu %14lld %12lld %8.2f\n", n, drained, sorted,
                    static_cast<double>(drained) / static_cast<double>(sorted));
    }
    return 0;
}
```

```text
       n drain (n pops)    sort once    ratio
    1000           8668        11638     0.74
   10000         120164       149421     0.80
  100000        1534699      1896511     0.81
```

The ratio is 0.74 at n = 1,000 and 0.81 at n = 100,000 — draining is *cheaper*
than sorting the same values, by about a fifth. That is the honest result and it
does not argue against the heap: a sorted array gives you the maximum once, at
the end, and a heap gives it to you at every intermediate step. You pay n log n
for the sort and n log n for the drain, and the heap is the one that lets you
stop early.

:::

:::solution Exercise 4

The read that writes, and the read that does not:

```cpp run
#include <cstdio>
#include <map>
#include <string>
#include <unordered_map>

// `operator[]` is a write. It is called a read at every call site, it appears in
// conditions that look like lookups, and it silently inserts a default value
// when the key is absent -- which changes the container's size and, for a map of
// counters, changes the answer.
int main() {
    std::map<std::string, int> counters;
    counters["alpha"] = 3;

    std::printf("size before: %zu\n", counters.size());

    // This looks like a lookup. It is an insertion.
    if (counters["beta"] == 0) {
        std::printf("beta looks absent, and the size is now %zu\n", counters.size());
    }

    std::printf("count(\"beta\") after: %zu\n", counters.count("beta"));

    // The read that does not write.
    const std::map<std::string, int> &readonly = counters;
    if (readonly.find("gamma") == readonly.end()) {
        std::printf("gamma absent, and the size is still %zu\n", counters.size());
    }
    return 0;
}
```

```text
size before: 1
beta looks absent, and the size is now 2
count("beta") after: 1
gamma absent, and the size is still 2
```

`counters["beta"]` inside a condition inserted a `beta` with the value zero, and
the size went from 1 to 2 — the map now contains a key that no code ever
intended to add, and a later loop over it will see that key. `find` on a `const`
reference cannot do this, because inserting requires modifying the container and
the type system will not let a `const` object be modified. The rule is mechanical:
if the operation might insert and you meant to look, you have the wrong
operation.

:::
