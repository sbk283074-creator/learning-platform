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
@@SORTCOUNT@@
```

```text
@@SORTCOUNT_OUT@@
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
@@ADVERSARIAL@@
```

```text
@@ADVERSARIAL_OUT@@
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
@@STABILITY@@
```

```text
@@STABILITY_OUT@@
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
@@NTH@@
```

```text
@@NTH_OUT@@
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
@@BOUNDS@@
```

```text
@@BOUNDS_OUT@@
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
@@WEAKORDER@@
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
@@LIST_SORT@@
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
@@SH_OPTIMISED@@
```

```text
@@OPTIMISED_OUT@@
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
@@ADAPTIVE@@
```

```text
@@ADAPTIVE_OUT@@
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
@@PARTIAL@@
```

```text
@@PARTIAL_OUT@@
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
@@SEARCH@@
```

```text
@@SEARCH_OUT@@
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
@@MULTIKEY@@
```

```text
@@MULTIKEY_OUT@@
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
