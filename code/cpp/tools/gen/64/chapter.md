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
@@NAIVE@@
```

```text
@@NAIVE_OUT@@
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
@@MEMO@@
```

```text
@@MEMO_OUT@@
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
@@BOTTOMUP@@
```

```text
@@BOTTOMUP_OUT@@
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
@@DEPTH@@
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
@@HASH@@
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
@@EDIT@@
```

```text
@@EDIT_OUT@@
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
@@KNAPSACK@@
```

```text
@@KNAPSACK_OUT@@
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
@@COINS@@
```

```text
@@COINS_OUT@@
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
@@LCS@@
```

```text
@@LCS_OUT@@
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
@@LIS@@
```

```text
@@LIS_OUT@@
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
@@GRIDPATHS@@
```

```text
@@GRIDPATHS_OUT@@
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
@@SUBSET@@
```

```text
@@SUBSET_OUT@@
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
