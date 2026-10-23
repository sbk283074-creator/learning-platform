---
chapter: 63
part: 9
title: Graphs
summary: The two ways to store a graph and the two questions that pull them in opposite directions, breadth-first search with a certificate that its distances are optimal, depth-first search with and without the call stack, topological order and the cycle it reports for free, Dijkstra against the version that cannot be wrong, and A* as Dijkstra plus a heuristic — including what a weak heuristic buys.
minutes: 115
tags: [graphs, adjacency-list, adjacency-matrix, bfs, dfs, topological-sort, cycle-detection, dijkstra, a-star, priority-queue, bellman-ford, shortest-path]
---

A graph is two things: a set of vertices, and a set of pairs of them. Everything
else — every algorithm in this chapter — is a choice about how to answer two
questions about those pairs: *who are this vertex's neighbours*, and *are these two
vertices joined*. There is no storage that answers both well, and which one you are
asking is the design decision.

Chapter 62 counted comparisons. This chapter counts the same kind of thing: cells
read, entries examined, vertices settled. Every number below comes from a run.

## Two ways to store a graph

A thousand vertices, five thousand edges — sparse enough that a matrix spends most
of its cells saying "no edge here":

```cpp run
@@ADJACENCY@@
```

```text
@@ADJACENCY_OUT@@
```

The storage column is the first thing to read. The matrix is 1,000,000 bytes and the
list is 40,000 — twenty-five times smaller, because the matrix stores a byte for
every *possible* pair and the list stores an entry for every *actual* one. At a
thousand vertices the difference is a megabyte; at a million vertices the matrix
would be a terabyte and the list would still be proportional to the edges.

Then the two questions, and they disagree. Asking every vertex for its neighbours
costs the matrix 1,000,000 cell reads — it has to look at the whole row, because a
zero and a one look the same until you read it — and the list 10,000, one per
entry. That is a factor of a hundred. But asking whether a specific pair is joined
costs the matrix exactly one read per query and the list about ten, because the
list has to walk the neighbours of the first vertex looking for the second. Over a
thousand queries that is 1,000 reads against 10,034.

The last line is the check that the two structures describe the same graph: they
visited the same 10,000 neighbour entries, and the two structures agree.

So the rule is not "lists are better". It is that a matrix answers *is there an
edge* in constant time and a list answers *what are the neighbours* in time
proportional to the answer. Traversal is the neighbour question, which is why
almost every algorithm below uses a list — and why a matrix is the right structure
for the one problem that is mostly the other question: a dense graph where you look
up pairs.

## Breadth-first search

Breadth-first search explores in rings. Start at the source, visit everything one
step away, then everything two steps away, and the ring number is the shortest
distance in an unweighted graph:

```cpp run
@@BFS@@
```

```text
@@BFS_OUT@@
```

A hundred thousand vertices and three hundred thousand edges: 600,000 adjacency
entries in all, and the search examined 599,996 of them. That is the whole cost
argument. Every entry is looked at once, because a vertex is enqueued once and its
row is walked once when it comes off the queue, so the work is proportional to the
graph rather than to the number of paths through it — and the number of paths is
exponential.

The last two lines are the part worth dwelling on. A BFS that returns distances is
claiming something strong: that each one is the *shortest*. Checking that claim by
enumerating paths is hopeless, but there is a certificate that costs one pass over
the edges. First, no edge may span more than one level — if two vertices are joined
and their distances differ by two or more, one of them is wrong. Second, every
vertex at level *k* must have a neighbour at level *k−1*, or its distance could be
reduced. Both hold here: zero violations of either.

That is the shape of a good verification. Not "the answer looks right", but "here
is a property that would be violated if the answer were wrong", checked in the same
order of time the algorithm took.

## Depth-first search

Depth-first search goes as deep as it can before backing up. Written recursively,
that sentence is the code: recurse on the first unvisited neighbour and let the
language remember where you were:

```cpp run
@@DFS@@
```

```text
@@DFS_OUT@@
```

The two formulations do identical work — 50,000 vertices visited, 99,998 adjacency
entries examined, both reaching all 50,000 vertices. The last row is where they
differ, and the difference is the whole lesson. On a path graph the recursion goes
49,999 frames deep, because the deepest path from the first vertex to the last is
49,999 edges. The iterative version, which keeps its own stack, never holds more
than **one** entry.

That is not because the iterative version is clever. It is because the two versions
are not storing the same thing. The recursive one stores *where to resume* — one
frame per vertex on the current path — and the iterative one stores *what is still
to be done*, which on a path is always a single vertex. Both are correct, and the
recursive one is borrowing a resource you do not control:

:::danger Recursion depth is a limit you did not set
The call stack is a fixed size, typically a few megabytes, and it is shared with
everything else the thread is doing. A recursive traversal of a graph with a long
path in it needs one frame per vertex on that path, so the depth is a property of
the *input* and not of the code. A depth-first search that is correct on a test
graph of a thousand vertices is a crash on a production graph with a long chain in
it — and the input that breaks it is exactly the input an adversary would send.
:::

```cpp run-san-catch
@@RECURSION@@
```

```text
ERROR: AddressSanitizer: stack-overflow
```

A million vertices in a path, and the search dies on the way down. The program had
already printed its first line, so the failure is not a compile error and not a
logic error — it is the process running out of stack. The fix is the iterative
version, which moves the same information to the heap where it can grow; the
alternative, raising the stack limit, is a number you have to guess and a bug that
comes back when the input grows.

## Ordering the vertices

A directed acyclic graph has a topological order: a line-up in which every edge
points forwards. It is how you sequence a build, a course list, or a set of
migrations — and the algorithm that produces it reports cycles without being asked:

```cpp run
@@TOPO@@
```

```text
@@TOPO_OUT@@
```

Kahn's algorithm is short. Count each vertex's in-degree, put the ones with none
into a queue, and repeatedly take a vertex out and decrement its successors'
counts. A vertex enters the queue exactly when its last dependency is satisfied, so
the order it comes out in is a valid order, and the 100,000 vertices are all
emitted with the largest in-degree being 16.

Now the second half, which is the reason to prefer this algorithm to the recursive
alternative. Add one edge that points backwards — reversing an edge that already
exists, so a two-cycle is certain — and the count stops at 99,561. The 439 vertices
that were never emitted are not a random 439: they are exactly the vertices a cycle
can reach, which is the set of tasks that can never be started. The algorithm did
not detect a cycle as a special case; the cycle is simply what makes the in-degree
never reach zero, and the shortfall *is* the report.

That is worth noticing because the recursive topological sort — the one that emits
a vertex after its descendants — needs a separate colouring pass to find cycles,
and gets it wrong by returning a plausible order for a graph that has none. The
count is cheaper and it cannot lie.

## Dijkstra

Weighted edges, and the ring trick no longer works: the shortest path to a vertex
may go through a vertex that is further away in edge count. Dijkstra fixes that by
always expanding the unsettled vertex with the smallest known distance, which needs
a priority queue:

```cpp run
@@DIJKSTRA@@
```

```text
@@DIJKSTRA_OUT@@
```

The first line is the correctness check, and it is the one that matters: on a graph
small enough for the quadratic version — the one that scans every vertex for the
minimum instead of using a heap — the two implementations disagree about **zero**
distances out of two thousand. That is the kind of check that makes the rest of the
numbers worth reading. A heap-based Dijkstra is easy to get subtly wrong, and a
wrong answer is usually a plausible number rather than an exception.

Then the scale run, and the number worth looking at is not the vertex count. Of the
111,522 entries pushed onto the heap, 17,525 were popped and discarded as out of
date. That is 15.7 per cent of the pushes doing nothing but taking up space, and it
is the price of the trick that makes this implementation short: when a shorter path
to a vertex is found, the old entry is left in the heap rather than removed, and the
pop checks whether the entry still matches the recorded distance.

The alternative is a real decrease-key, which needs an indexed heap — more code, and
a heap you have to write yourself, because `std::priority_queue` cannot do it. The
lazy version pushes 1.19 entries per vertex reached. Both are correct; the lazy one
trades a little memory and a little work for a lot less code, and now you know how
much.

:::pitfall A priority queue needs an ordering, and it will not invent one
`std::priority_queue` is a max-heap by default and it orders its elements with
`operator<`. A type without one does not go in:
:::

```cpp bad
@@PQ@@
```

```text
error: invalid operands to binary expression ('const Edge' and 'const Edge')
```

The diagnostic is about `Edge` and not about the queue, which is the clue. There is
nothing wrong with `std::priority_queue`; there is something missing from `Edge`.
The fix is either an `operator<`, or a comparator passed as the third template
argument — and for a shortest-path search the second is almost always what you want,
because the ordering you need is "smallest distance first", which is a property of
the search rather than of the edge.

## A* is Dijkstra plus a heuristic

Dijkstra expands in every direction, because it does not know where the goal is. A\*
adds a guess — an estimate of the remaining distance — and expands the vertex that
looks most promising:

```cpp run
@@ASTAR@@
```

```text
@@ASTAR_OUT@@
```

The two halves of that table are the same grid and the same heuristic, and they say
opposite things.

On unit terrain the Manhattan distance is exactly the remaining cost on open
ground, so the estimate is as sharp as a grid heuristic can be, and A\* settles
18,071 nodes where Dijkstra settles 67,048 — 0.27 times as many, or about a factor
of 3.7 less work for the same answer. The path length is 598, which is 299 + 299:
the heuristic knew the goal was 598 steps away and did not waste time on anything
that looked longer.

On terrain that costs between one and five, the heuristic is still Manhattan
distance — because the estimate must never exceed the true cost, and the cheapest
step costs one, so anything larger would risk overestimating and losing the
guarantee that the first path found is the shortest. The result is a table where A\*
settles 67,045 nodes against Dijkstra's 67,048 and pushes *more* entries onto the
heap, 71,393 against 67,049. The heuristic is still admissible. It is also worth
almost nothing.

:::scenario The pathfinding that got slower after a good idea
A game's units path across a map, and someone adds terrain: mud costs three times as
much to cross as grass. The pathfinder already used A\* with a Manhattan heuristic,
and the code did not change. What changed is that the estimate is now far below the
truth — the same corner-to-corner trip costs 1,366 instead of 598, so the heuristic
is out by a factor of about 2.3 — and a search guided by an estimate that loose
spreads out almost as widely as Dijkstra would. The frame budget that used to have
room for a hundred units now has room for thirty. Nobody broke anything; the
heuristic quietly stopped being useful.

:::solution
The heuristic is a function of the map, so it has to be updated with the map. If the
cheapest terrain costs one, then one is what the estimate must use — the admissibility
rule is not negotiable, because a heuristic that overestimates can return a path that
is not the shortest, which is a bug that shows up as units taking a wrong route
rather than as a crash. The fix is to make the estimate tighter without breaking the
bound: precompute, for each map region, the cheapest possible cost of leaving it
towards the goal, and use that as the multiplier on the Manhattan distance. It stays
a lower bound, and it is no longer off by a factor of two.
:::

The two rows also explain when not to use A\* at all. If you have no admissible
heuristic, the honest thing is Dijkstra: A\* with a useless heuristic is Dijkstra
with extra bookkeeping, and the second table shows it costing more heap pushes than
the search it is supposed to improve on.

## Key takeaways

- **A matrix answers "is there an edge" in one read and "who are the neighbours" in
  V reads; a list does the opposite.** For a thousand vertices and five thousand
  edges, the matrix cost 1,000,000 cell reads to walk every neighbour list and the
  list cost 10,000 — but 1,000 edge queries cost the matrix 1,000 reads and the list
  10,034.
- **Storage follows the same split.** The same graph is 1,000,000 bytes as a matrix
  and 40,000 as a list.
- **BFS examines each adjacency entry once.** 599,996 of 600,000 for a graph with
  100,000 vertices and 300,000 edges, and the shortest distances can be certified in
  one further pass — 0 edges spanning more than one level, 0 vertices without a
  neighbour a level below.
- **Recursion depth is a property of the input.** On a path graph of 50,000 vertices
  the recursive DFS went 49,999 frames deep and the iterative one held 1 entry; at a
  million vertices the recursive one overflows the stack.
- **Kahn's algorithm reports cycles by its count.** 100,000 vertices emitted for the
  DAG, 99,561 when one edge is reversed — the 439 missing vertices are the ones a
  cycle can reach.
- **Lazy deletion costs 17,525 stale heap entries out of 111,522 pushes** — 15.7 per
  cent, or 1.19 pushes per vertex reached.
- **A\* is only as good as its heuristic.** With an exact-on-open-ground estimate it
  settled 18,071 nodes against Dijkstra's 67,048; with the same estimate on terrain
  costing 1 to 5 it settled 67,045 and pushed more entries than Dijkstra did.

## Practice

- [ ] Count the connected components of a graph built from five planted groups of a
      thousand vertices, and report the count and the largest component.
- [ ] Run a breadth-first search on a grid and reconstruct the shortest path from
      parent pointers, then walk it back and check every step is a single move
      between open cells.
- [ ] Show that Dijkstra gives a wrong distance when one edge is negative, and give
      the correct distance from Bellman-Ford.
- [ ] Compute the longest path in a dependency graph of 50,000 tasks — the critical
      path — and check that no task starts before its dependencies finish.

## Solutions

:::solution Exercise 1

A traversal that has to be started again from every unvisited vertex counts the
pieces:

```cpp run
@@COMPONENTS@@
```

```text
@@COMPONENTS_OUT@@
```

Five groups of a thousand vertices, each made connected by a spanning path and then
given extra edges inside the group. The search found five components and a largest
component of exactly 1,000, which is the number that was planted.

The important detail is that the extra edges were added *inside* a group. An edge
between two groups would have merged them, and the count would have been four — so
the check is not "does the code run", it is "does the answer equal a number I chose
in advance". That is why the test plants the structure instead of generating a
random graph and asserting whatever comes out.

:::

:::solution Exercise 2

The distance is one number; the path is the one you can act on:

```cpp run
@@GRIDPATH@@
```

```text
@@GRIDPATH_OUT@@
```

A breadth-first search on a 200×200 grid with twenty per cent of the cells blocked
gives a shortest path of 398 steps from one corner to the other, and 398 is
199 + 199 — a staircase with no detours, which is what a twenty per cent wall
density usually allows between opposite corners.

The last two lines are the check. Reconstructing the path from the parent pointers
and walking it backwards gives 398 steps, matching the recorded distance; and every
step is a single move between two cells that are not walls. That second check is the
one that catches the real bug: a parent pointer set from the wrong vertex, or one
overwritten after it was used, produces a path that looks plausible and jumps.

:::

:::solution Exercise 3

Four vertices and four arcs are enough:

```cpp run
@@NEGATIVE@@
```

```text
@@NEGATIVE_OUT@@
```

Dijkstra says the distance to vertex 3 is 2. It is 1, and the path is
0 → 2 → 1 → 3, costing 2 + (−2) + 1.

The reason is in the algorithm's central claim. Dijkstra marks a vertex finished
when it is popped, on the argument that every future path to it goes through a
vertex at least as far away and every edge adds a non-negative amount — so nothing
later can be shorter. The arc 2 → 1 has a negative cost, and the argument collapses:
vertex 1 is popped at distance 1 and marked done, and the arc that would have taken
it to 0 is not seen until vertex 2 is popped afterwards. The relaxation itself is not
blocked — the recorded distance to vertex 1 does drop to 0, as the table shows — but
vertex 1 is already finished, so its outgoing arc is never looked at again and the
improvement never reaches vertex 3. Bellman-Ford makes no such claim. It relaxes
every arc V−1 times, so a shorter path found late is still used, which costs a factor
of V and buys correctness on any graph without a negative cycle.

:::

:::solution Exercise 4

The longest path in a dependency graph is the earliest the job can finish:

```cpp run
@@CRITICAL@@
```

```text
@@CRITICAL_OUT@@
```

Fifty thousand tasks with durations between one and ten, and 150,000 dependencies,
finish in 133 time units. That is the critical path — the longest chain through the
graph — and it is the answer to a scheduling question, because no amount of parallel
capacity can finish the job before the longest chain does.

Computing it is a shortest-path search with the comparison flipped, and it needs the
same topological order: process the vertices in an order where every dependency is
already done, and set each task's earliest finish to its own duration plus the
largest earliest finish among its dependencies. The last line checks the schedule
rather than the number: no task starts before a dependency finishes, across all
150,000 arcs.

The sum of all durations, 275,237, is there to be compared with 133. That gap is the
whole reason scheduling is worth doing — the work is two thousand times the
makespan, because most of it can happen at once, and the critical path is what says
how little of it has to.

:::
