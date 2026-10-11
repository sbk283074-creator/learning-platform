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
@@ALLOC@@
```

```text
@@ALLOC_OUT@@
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
@@HASH@@
```

```text
@@HASH_OUT@@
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
@@HEAP@@
```

```text
@@HEAP_OUT@@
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
@@MAPS@@
```

```text
@@MAPS_OUT@@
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
@@TRIE@@
```

```text
@@TRIE_OUT@@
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
@@OPERATOR_INDEX@@
```

```text
@@OPERATOR_INDEX_OUT@@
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
@@WALK@@
```

```text
@@WALK_OUT@@
```

At the level this book compiles at, neither verdict holds: the two traversals are
close enough that the vector's advantage does not reach a factor of two. That is
not evidence that layout does not matter. It is evidence that an unoptimised
vector loop is slow for reasons that have nothing to do with memory — every
element is a function call — and that the memory effect is hidden underneath.
Compile the identical source with `-O2` and the picture changes:

```sh run-project
@@SH_WALK_OPT@@
```

```text
@@WALK_OPT_OUT@@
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
@@DEQUE@@
```

```text
@@DEQUE_OUT@@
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
@@LOOKUP@@
```

```text
@@LOOKUP_OUT@@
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
@@HEAPPOP@@
```

```text
@@HEAPPOP_OUT@@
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
@@OPERATOR_INDEX@@
```

```text
@@OPERATOR_INDEX_OUT@@
```

`counters["beta"]` inside a condition inserted a `beta` with the value zero, and
the size went from 1 to 2 — the map now contains a key that no code ever
intended to add, and a later loop over it will see that key. `find` on a `const`
reference cannot do this, because inserting requires modifying the container and
the type system will not let a `const` object be modified. The rule is mechanical:
if the operation might insert and you meant to look, you have the wrong
operation.

:::
