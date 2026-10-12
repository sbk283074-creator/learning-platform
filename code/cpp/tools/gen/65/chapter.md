---
chapter: 65
part: 10
title: Performance and Profiling
summary: A profiler that counts instead of samples, the cache modelled well enough to explain a factor of fifty-nine, the four loop orders of a matrix multiply and why the tiled one wins, what data layout costs when you read one field of four, the branch counts that are identical when the timings are not, allocation and copying counted rather than felt, and the one thing a performance chapter cannot put in a fence — a duration.
minutes: 125
tags: [performance, profiling, cache, locality, cache-misses, data-layout, struct-of-arrays, false-sharing, branch-prediction, branchless, allocation, reserve, small-string-optimisation, copies, moves, benchmark, frame-budget, undefined-behaviour]
---

Chapter 60 ended with a measurement that moved when the source was recompiled, and
said so. This chapter is about the other kind: the measurements that explain
*why* it moved, and that stay put.

The rule is the same one this part of the book has used throughout. A count is a
property of the algorithm and the input. A duration is a property of the algorithm
and the compiler and the machine and the load on it. So a fence may contain a
count, and it may contain a *verdict* — "at least 1.25 times faster: yes" — but
never a duration, because a duration in a fence makes the fence wrong on the next
machine, and a chapter that is wrong about its own output is worse than a chapter
that says nothing.

## Where the time goes

The first question about a slow program is not "how do I make it faster". It is
"which part of it is slow", and the answer is usually not the part you would guess.
A profiler that samples the stack gives you that answer as a list of functions and
percentages, and the percentages are durations in disguise. Here is the same
information as counts:

```cpp run
@@COUNT@@
```

```text
@@COUNT_OUT@@
```

The shape is the whole lesson. Sorting is 99,877,378 of the 99,937,378 counted
operations — 99.9 per cent — and the other three phases together are 60,000. That
is a ratio of 1,665 to one. If you made loading, cleaning and emitting infinitely
fast you would remove 0.06 per cent of the work and the program would still take
as long as it takes. If you replace the sort, you remove 99.9 per cent of it.

The second table is that replacement, and it is worth reading the columns rather
than the totals. The merge sort's 574,464 operations are 90.5 per cent of the new
total of 634,464, so sorting is *still* the dominant phase. It is just dominant
over a total that is 157 times smaller. Optimisation does not usually make the hot
spot disappear; it makes the whole program small enough that the next hot spot is
the one you look at.

Two things make this a profile rather than an estimate. Every phase adds to the
same counter, so the shares are exact. And the counter counts *element
operations* — one per record loaded, per record cleaned, per comparison-and-shift
in the insertion sort, per merge step — which is a definition rather than a
measurement, and a definition that holds on any machine.

## The cache, counted

Chapter 60 showed two traversal orders and let the clock decide. The clock gave a
ratio, and a ratio is exactly the number that cannot go in a fence. The same
experiment with a cache model in the middle gives counts instead:

```cpp run-files
/* ===== lines.cpp ===== */
@@LINES@@
```

```text
@@LINES_OUT@@
```

A 256 by 256 matrix of `int` is 262,144 bytes and the modelled cache is 32,768
bytes, so the matrix is eight times too big to fit and the traversal order decides
everything. The four orders do the same arithmetic — the program checks that they
produce the same matrix — and they cost wildly different amounts of memory
traffic:

- `jki` misses on **every one of its 33,554,432 accesses**. A 100 per cent miss
  rate is not a subtle effect; walking down a column touches a new cache line on
  every step and never reuses one.
- `ijk`, the order almost everybody writes first, misses 16,915,456 times — 50.3
  per cent. The `k` loop walks `A` along a row and `B` down a column, so half the
  accesses are the bad direction.
- `ikj` misses 1,052,672 times, 3.1 per cent, by reordering the loops so that both
  `B` and `C` are walked along rows.
- The tiled version misses 566,272 times, 1.7 per cent, and it is the best of the
  four.

One number in that table needs explaining before it is used. `ijk` makes 33,619,968
accesses and the other three make 33,554,432 — a difference of 65,536, which is
`N²`. `ijk` touches three arrays: `A` and `B` inside the `k` loop, and `C` once per
output element. The other three read one operand into a local before the innermost
loop and touch only two arrays each. Nothing in the conclusion depends on that
difference, and it is worth reading anyway: a column that does not add up is
telling you what the code does.

The gap between the worst and the best is a factor of 59. The algorithm is
identical in all four; the number of multiplications is identical; only the
addresses differ. That is the entire content of cache-friendly programming, and it
is a count.

It is also a *model*, and a model is a claim. The cache here is 64 sets of 8 ways
with 64-byte lines — a plausible L1, written down rather than measured. What the
model gets right is the mechanism: a line is fetched whole, reused while it is
resident, and evicted when the set it belongs to fills up. What it does not model
is the prefetcher, the store buffer, the TLB, or the fact that the real machine has
three levels of this. The numbers above are not what your hardware does; they are
what the *order of the accesses* costs, with everything else held still, and that
is the part you control.

## What the optimiser does not move

The reason the numbers above are the evidence for a performance claim, rather than
the timings, is worth showing rather than asserting:

```sh run-project
@@SH_OPTIMISED@@
```

```text
@@OPTIMISED_OUT@@
```

The optimiser cut the machine code from 5,540 lines to 847 — a factor of 6.5 — and
did not change a single miss. That is not because it could not; it is because
removing a miss would change which addresses the program reads, and the program's
answer depends on those. The optimiser can make the instructions around an access
cheaper. It cannot make the access somewhere else.

So: the miss count measures the algorithm and the data. The instruction count
measures the compiler. Both are counts, and they answer different questions, which
is why the chapter uses the first one for its claims and the second one only to
show what changed.

## Layout

The cache cares about which addresses you touch, and you choose those twice: once
in the order of your loops, and once in the shape of your data.

```cpp run
@@LAYOUT@@
```

```text
@@LAYOUT_OUT@@
```

A million particles, four `float` fields each. Reading only the mass field is the
same arithmetic either way — the program checks the two sums agree — and the two
layouts differ by a factor of four in the memory they touch:

- Array of structs: 16 bytes per particle, so a 64-byte line holds four particles
  and **4.0 of them are useful**. The loop walks 16,000,000 bytes to read
  4,000,000 bytes of mass.
- Struct of arrays: the mass array is contiguous, so a line holds **16.0 useful
  values** and the loop walks exactly the 4,000,000 bytes it needs. The measured
  line count is 62,500 against 250,000.

The rule generalises without needing the cache model: if you read one field of a
struct of *k* equal fields, an array of structs moves *k* times the bytes you
asked for. The fix — split the fields into separate arrays — is only available if
you own the data structure, and it is only worth it if the field you read is read
far more often than the ones you do not.

The second table is the same question asked of the compiler. Three fields, two
orders: `char, int, char` is 12 bytes and `int, char, char` is 8. The compiler
inserts padding to keep each field aligned, and it is not allowed to reorder your
members to remove it. Four bytes per object is nothing until you have a hundred
million of them.

The third table is where layout stops being a private decision. Two counters, one
written by each of two threads: eight bytes apart, they share a cache line, and
every write by one thread invalidates the line for the other. The counter that
should be free becomes a round trip between cores. Moving them 72 bytes apart
costs 64 bytes of padding and puts them on different lines. Nothing about the
counters changed except where they live.

:::warning A layout change is an interface change
Splitting a struct of arrays is not a local edit. The type stops being a value you
can pass around, every function that took one now takes four, and the code that
serialised it has to change too. Padding a counter to 64 bytes wastes memory in
every object of that type. Both are worth doing, and both should be done with the
count in hand — the four-times traffic above, the shared line above — rather than
because locality is generally a good idea.
:::

## Branches

A branch is a bet the processor makes on every execution, and the cost of losing
it is a pipeline flush. The interesting part is which quantity predicts the loss,
and it is not the one people assume:

```cpp run
@@BRANCH@@
```

```text
@@BRANCH_OUT@@
```

Both inputs have **exactly the same number of taken branches**: 499,968 taken and
500,032 not taken, out of a million. If the cost were a function of how often the
branch is taken, these two loops would cost the same. They do not, and the column
that explains it is `transitions` — the number of times the branch changes
direction. Sorted, that is 7,812. Shuffled, it is 499,979 — sixty-four times more.

A predictor's job is to guess the *next* direction from the recent past. A branch
that stays the same way for a while is easy; a branch that alternates at random is
a coin toss, and a coin toss is right half the time, which is the same as not
guessing. So the quantity that costs is the count of changes, and it is a count
you can compute from the data without running anything.

The branchless version does the same arithmetic with a mask instead of a branch —
`total += value & -(value >= 128)`. There is no branch, so there is no direction
to predict, and the `transitions` column does not apply to it. The verdicts at the
end are the timing half, and they are stated the way this chapter has to state
them: one threshold below the measured ratio and one well above it, so that the
verdicts do not turn on the exact speed of the machine. Sorted is at least 1.25
times faster than shuffled, and it is not four times faster. Branch prediction is
real and it is not a factor of ten.

There is a second lesson in the same table, and it is about the compiler rather
than the hardware. Everything above is a count, and a count is a property of the
*data*: it does not change when the compiler does. The timings are a property of
the *binary*. An optimiser is free to turn `if (value >= 128)` into a conditional
move, and a conditional move has no direction to mispredict, so the effect the
`transitions` column describes can be absent from the code you ship. That is not a
reason to distrust the count; it is a reason to measure the binary as well as the
source.

## Allocation and copying

Two operations look cheap and are not: asking the allocator for memory, and copying
an object. Both are countable, and both are usually avoidable.

```cpp run
@@ALLOC@@
```

```text
@@ALLOC_OUT@@
```

Growing a vector to a million elements without reserving takes **21 allocations**,
because the capacity doubles and each doubling reallocates. Reserving takes **one**.
The `moves` column is the cost that is easy to miss: the unreserved vector moved
**1,048,575 elements** — one per element it holds, on average — because every
reallocation has to move everything already there. Reserving moved zero.

The last two rows are the contrast that makes the point. A `std::list` makes **one
allocation per element** — a million of them — and 24,000,000 bytes for 4,000,000
bytes of payload, because each node carries two pointers of its own. A `std::deque`
makes 988 allocations, which is a good compromise and a reminder that the
"list versus vector" question has a third answer.

The same counting applied to strings finds the boundary at which a string stops
being free:

```cpp run
@@STRINGS@@
```

```text
@@STRINGS_OUT@@
```

Building a 100,000-character string one character at a time takes 13 allocations,
and reserving first takes 1 — the same doubling story, with the same fix. The
second table is the part that surprises people. A `std::string` is 24 bytes, and it
holds its characters *inside itself* up to a length of 22. Lengths 0 through 22
make no allocation at all; length 23 makes one. This is the small-string
optimisation, and its boundary is a property of your standard library — 22 here,
15 on some others — which is why it is worth measuring rather than assuming.

```cpp run
@@COPIES@@
```

```text
@@COPIES_OUT@@
```

Ten thousand calls, each handing a 64-character string to a function. By value,
that is **10,000 allocations** — one per call, because the parameter is a copy and
the string is longer than the small-string buffer. By `const` reference, zero. By
`std::string_view`, zero. The three signatures read the same at the call site and
cost three different amounts.

The rest of the table separates two things people use interchangeably.
`push_back(Tracked(i))` constructs a temporary and then *moves* it into the vector:
0 copies, 10,000 moves. `emplace_back(i)` constructs it in place: 0 copies, 0
moves. Both are correct, and `emplace_back` is strictly less work. And the last two
blocks are the reason the move constructor exists at all: moving a vector of ten
thousand elements copies **nothing** — it takes the pointer — while copying it
copies all ten thousand. A type that has a move constructor is a type that can be
put in a container without a tax.

:::pitfall A benchmark with undefined behaviour measures nothing
A checksum loop that multiplies into an `int` and overflows looks like a
micro-benchmark. It is not a measurement, because the compiler is entitled to
assume the overflow never happens, and the loop it optimises is not the loop that
was written:

```cpp run-san-catch
@@UB@@
```

```text
runtime error: signed integer overflow
```

The sanitizer catches it, and the reason to care is not correctness in the abstract.
The optimiser's transformations are all justified by the absence of UB, so a
benchmark containing it is measuring code that does not exist in the form you wrote.
Fix the overflow — widen the accumulator, or define the arithmetic to wrap with
unsigned — and then measure.
:::

:::scenario The endpoint that got slower as the data got smaller
A reporting service builds a summary from a table of events, and it has always
been fast enough. Then the event volume drops — a quiet week — and the endpoint
gets *slower*. Nobody changed the code. The profiling pass finds that sorting is
99.9 per cent of the work, which is expected, and that the sort is an insertion
sort, which was fine when the table was small. What changed is that the summary now
includes a batch of *old* events loaded from an archive, appended to the fresh
ones, so the array is no longer nearly sorted and the insertion sort's inner loop
walks the whole prefix instead of stopping early.

:::solution
The insertion sort's cost was never a function of the input *size*; it is a
function of how far each element has to move, and a nearly sorted array moves each
element a short way. Concatenating an archive onto the front destroys that property
without changing the length by much — which is why the regression looked like a
mystery. The fix is to stop relying on an accidental property of the data: sort
each batch separately and merge, or use a sort whose worst case is `n log n` rather
than `n²`. The chapter's own numbers are the argument — replacing the quadratic
sort cut the total from 99,937,378 counted operations to 634,464, a factor of 157,
without touching the other three phases at all.
:::

## Key takeaways

- **A profile is a list of where the work is, and it is usually one place.**
  99,877,378 of 99,937,378 counted operations were in the sort — 99.9 per cent,
  against 60,000 for the other three phases combined.
- **Optimising the hot spot does not remove it; it shrinks the total under it.**
  After the merge sort, sorting was still 90.5 per cent of the work, over a total
  157 times smaller.
- **The traversal order is worth a factor of 59.** Walking a 256 by 256 matrix
  column-first missed on 100 per cent of 33,554,432 accesses; the tiled order
  missed on 1.7 per cent, 566,272 times.
- **The optimiser cannot move an access.** `-O0` and `-O2` builds of the same
  source produced byte-identical miss counts, while the disassembly went from
  5,540 lines to 847.
- **Reading one field of *k* equal fields costs *k* times the traffic in an array
  of structs as in a struct of arrays.** Four fields meant 4.0 useful values per
  line against 16.0, and 250,000 lines against 62,500.
- **Field order is the compiler's business and padding is the cost.** `char, int,
  char` is 12 bytes; `int, char, char` is 8. Two counters eight bytes apart share a
  cache line; 72 bytes apart they do not.
- **What costs a branch is how often it changes direction, not how often it is
  taken.** 499,968 taken branches either way, and 7,812 transitions against
  499,979.
- **The count is a property of the data; the timing is a property of the binary.**
  An optimiser may replace the branch with a conditional move, and a conditional
  move has nothing to mispredict.
- **Reserving is the difference between 21 allocations and 1**, and between moving
  1,048,575 elements and moving none.
- **A `std::list` makes one allocation per element** — a million, and 24,000,000
  bytes for 4,000,000 of payload.
- **A `std::string` holds 22 characters before it allocates.** Length 22 is free;
  length 23 is not.
- **Passing a 64-character string by value costs one allocation per call.** Ten
  thousand calls, ten thousand allocations; by `const` reference or `string_view`,
  none.

## Practice

- [ ] Time a breadth-first sweep of a 1024 by 1024 grid against a 60 Hz frame
      budget, and report it as a verdict rather than a duration.
- [ ] Look up 200,000 keys in a `std::map`, a `std::unordered_map` and a sorted
      `std::vector`, and compare them by the operation each one actually performs.
- [ ] Multiply two 256 by 256 matrices with the loops reordered and with tiles of
      4, 8, 16, 32, 64 and 128, and find the tile size the cache prefers.
- [ ] Count the copies and moves involved in passing a string to a function three
      ways, and in moving a vector against copying it.

## Solutions

:::solution Exercise 1

The budget is a duration, so it is used as a threshold and never printed. The
counts either side of it are exact:

```cpp run
@@BUDGET@@
```

```text
@@BUDGET_OUT@@
```

The sweep visits 996,682 cells and examines 3,982,836 edges — exactly four per
cell, which is what a four-neighbour grid should give and is a check on the
traversal rather than on the machine. It does not fit in one 60 Hz frame and it
comfortably fits in twenty. Both of those are verdicts; the ratio behind them is a
property of this machine and this compiler, and it is not in the fence.

:::

:::solution Exercise 2

Three structures, one query, and the columns are what each one actually does:

```cpp run
@@MAPS@@
```

```text
@@MAPS_OUT@@
```

All three find the same 44,491 keys. The tree spends 5,310,161 comparisons — 26.6
per lookup — and the sorted array spends 3,538,403, or 17.7. That is not an
accident of implementation: a balanced tree is about `log₂ n` levels deep but its
nodes are scattered, and each level costs a pointer chase, while a binary search
over a contiguous array is about `log₂ n` *comparisons* with none of that. The hash
table spends no comparisons at all; it spends 200,000 hashes and 44,491 equality
tests, one hash per lookup and an equality test only when a bucket is occupied.

The verdicts are counts, and they say the tree does more than twenty times the
hash table's work. That ratio is the one that does not move. What the work is
*worth* in seconds does. Timed on an idle machine, the hash table came out about
five times faster than the tree and the sorted array about twice — but over twelve
runs the array's ratio wandered between 1.6 and 3.2 and the table's between 2.0 and
6.5. That band is too wide to put a rung below and a rung above, which is what the
verdicts in this chapter need, so this block reports the ratio of operations and
leaves the two timings here, where they can be called what they are.

What the counts do say is that the tree performs 5,310,161 comparisons where the
hash table performs 244,491 operations: twenty-two times the work for the same
44,491 answers. The asymptotic story is about how the counts grow, not about what
one step costs — a hash is dearer than a comparison, and the table's memory
accesses land wherever the hash sends them.

:::

:::solution Exercise 3

Blocking is the standard fix for the column-order misses, and the tile size is a
real choice:

```cpp run
@@MATRIX@@
```

```text
@@MATRIX_OUT@@
```

Every tiled order beats the naive one — 16,915,456 misses down to 266,240 at the
worst tile size — and the sweep has a clear minimum at 16, with 127,232 misses.
The two ends explain each other. At a tile of 4 the working set is tiny but the
loop overhead and the `C` traffic dominate. At 64 and 128 the tile's own working
set — three arrays of `tile²` ints, 49,152 and 196,608 bytes — no longer fits in
the 32 KiB cache, and the misses jump back up to 1,064,960 and 1,056,768. The best
tile is the largest one that still fits, and the table says which one that is
rather than guessing.

:::

:::solution Exercise 4

The same function written three ways, and the same vector moved and copied:

```cpp run
@@COPIES@@
```

```text
@@COPIES_OUT@@
```

By value, 10,000 allocations for 10,000 calls; by `const` reference and by
`std::string_view`, none. All three return 64, so the difference is invisible in
the result.

The vector half is the sharper one. `push_back` of a temporary into a reserved
vector performs 10,000 moves and no copies, because the temporary is an rvalue and
the vector takes its buffer. `emplace_back` performs neither, because the element
is constructed where it will live. And moving the vector itself copies nothing at
all — ten thousand elements change owner by having a pointer copied — while copying
it copies every one of them.

:::
