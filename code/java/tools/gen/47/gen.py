#!/usr/bin/env python3
"""Generate chapters/47-pathfinding-and-enemy-ai.md.

    python3 tools/gen/47/gen.py

An enemy that walks at the player is a search problem. This chapter is the
search: the grid as a graph, breadth-first as the baseline, A* as the same
algorithm with a better queue, and the enemy's policy for *when* to run it.

Everything the chapter claims is a count -- expanded, polled, frontier peak --
and never a stopwatch, because a count is reproducible on any machine.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from javagen import Gen  # noqa: E402

CHAPTERS = HERE.parent.parent.parent / "chapters"
gen = Gen(HERE, CHAPTERS, "47-pathfinding-and-enemy-ai.md")

BLOCKS = {
    "core": gen.run_files(["Grid.java", "Pathfinder.java", "Runner.java"]),
    "graph": gen.sh("graph.sh", "run-project"),
    "bfs": gen.sh("bfs.sh", "run-project"),
    "late": gen.sh("late.sh", "run-project"),
    "astar": gen.sh("astar.sh", "run-project"),
    "admissible": gen.sh("admissible.sh", "run-project"),
    "equality": gen.bad("Equality.java", "incomparable types"),
    "noroute": gen.sh("unreachable.sh", "run-project"),
    "state": gen.sh("state.sh", "run-project"),
    "scenario": gen.sh("scenario.sh", "run-project"),
    "sol1": gen.sh("sol1.sh", "run-project"),
    "sol2": gen.sh("sol2.sh", "run-project"),
    "sol3": gen.sh("sol3.sh", "run-project"),
    "sol4": gen.sh("sol4.sh", "run-project"),
}

TEMPLATE = r"""---
chapter: 47
part: 7
title: Pathfinding and Enemy AI
summary: An enemy that walks at the player is a search problem, and the search is two data structures and a guess. Breadth-first is correct and expands almost the whole level; the same algorithm with a priority queue expands a third of it; the counter to read is cells expanded and never seconds; marking a cell when you dequeue it instead of when you queue it returns the same route at twice the cost; a heuristic that overestimates is faster and guarantees nothing, and you can test that in one line; on an open map an exact heuristic is worth nothing because every cell ties; a comparator that is not a total order makes the route depend on the order you happened to list the neighbours in; and the enemy only has to think when the world changes.
minutes: 80
tags: [pathfinding, astar, breadth-first, heuristic, graph, enemy-ai, game]
---

Chapter 46 ended with a level that knows what its tiles are and where its
inhabitants spawn. What it does not have is anything that can decide where to go.
An enemy that walks at the player is a search problem, and this chapter is the
search: the grid as a graph, breadth-first as the baseline, A* as the same
algorithm with a better queue, and the enemy's policy for *when* to run it.

One theme runs through all of it. Every claim here is a **count** -- cells
expanded, cells dequeued, the largest the frontier ever got -- and never a
stopwatch. A search that is correct and a search that is fast are two different
claims, and a number you can reproduce on any machine is the only kind of evidence
a book can hand you. Chapter 56 turns that discipline into a subject of its own;
Chapter 59 comes back to the priority queue as a data structure.

## The whole thing, running first

Before the pieces: a 14x7 level, a start, a goal, and the two searches this
chapter is about. `Grid` is the map, `Pathfinder` is both searches, and `Runner`
is the program that drives them.

@@core@@

Five things in that transcript are the chapter.

**39 of the 98 cells are walkable, and the search only ever sees those.**
`neighbours` filters solidity, so the graph has 39 nodes and no wall is ever
visited. That is the difference between a grid and a graph you build: the grid
*is* the adjacency list, and building one would be copying.

**Breadth-first expanded 36 of the 39 walkable cells to find a 15-step route.**
That is the honest cost of a search with no idea where the goal is. The goal is
the last thing it reaches, and by then there is almost nothing left to reach.

**The peak frontier is 3.** Thirty-six expansions and never more than three cells
waiting at once. That is what a corridor map does -- the frontier is the width of
the level's narrowest point, and this level is one cell wide everywhere. It also
means the maze is a poor place to measure a heuristic, which is why the next
section but one brings an open room.

**The two heuristics saved 2 and 14 expansions.** `MANHATTAN` at 34 against 36 is
almost nothing. `TRIPLED` at 22 is a third off. Both returned a 15-step route.

**Sixteen cells became four waypoints.** An enemy does not need to be told every
cell it will stand in; it needs the corners. `smooth` collapses a straight run to
its two ends, and both runs in the middle of that route are straight.

## A grid is a graph

Chapter 46 built a tile registry, and this chapter puts it down again --
deliberately. A registry answers "what is this cell". Pathfinding asks exactly one
question: **can something stand here.** A boolean grid is the smaller thing that
answers it, and the smaller thing is the right call.

The whole of the graph is one method.

@@graph@@

`neighbours` is the only place in the program that knows what adjacency means.
Everything above it -- breadth-first, A*, the enemy -- is written against that one
method, which is why changing the movement rule is a change to one method rather
than to three searches.

Read the four sample cells as a specification.

`(1, 1)` has two neighbours, not four: it is in the corner of the open space and
two of its sides are wall. `(1, 3)` has three. `(12, 5)` has two. And `(0, 0)` has
**zero** -- it is solid, so it is not in the graph at all, and asking for its
neighbours returns an empty list rather than throwing. Out of bounds is solid, so
`walkable` needs no special case at the border: the same rule that stops the player
walking off the map stops the search.

The order of that list is not decoration. Up, right, down, left, always -- and the
sections below are why. Two searches that differ only in the order they offer
neighbours will be compared with each other, and a comparison against a list that
shuffles is not a comparison.

The last line is worth a pause. **Every cell in this map is a corridor, so no cell
reaches four neighbours.** Four is possible -- open ground in the middle of a room
-- and this map never has it. A maze is a graph of degree three, and that is why
its frontier never gets wide.

## Breadth-first, and the line that ruins it

Breadth-first is the baseline. It is correct whenever every step costs the same,
which for a tile grid is most of the time, and it is the search to write first
because it is the one the others are checked against.

@@bfs@@

The route is 16 cells, the waypoints are 4, and the picture is the whole
algorithm: breadth-first grows outward in rings, so the first time it touches the
goal it has found the fewest-steps route. Nothing in the code says "fewest steps".
It falls out of the order cells are removed from a queue.

Now read the counts. `expanded 36 of 39` -- the search looked at almost the entire
level to find a route through it. And `dequeues 36` with `peak frontier 3`: three
numbers that all measure "work" and all measure something different. `expanded` is
cells the search did work on, `dequeues` is cells it took out of the queue, and
`peak frontier` is how much memory the queue ever held. Keep all three in the
result record. They are the evidence for everything below.

Now the line that ruins it. Breadth-first has to know which cells it has already
seen, and there are two places to say so: when a cell is **put into** the queue, or
when it is **taken out**.

@@late@@

The two versions return the same route, the same 13 steps, the same path --
`same steps: true`, `same path: true`. The only difference is 35 extra dequeues
and a frontier that peaked at 11 instead of 6.

That is the shape of the mistake, and it is why it ships. Marking late is not
*wrong*: a cell is expanded once, the route is the shortest one, and every test you
write about the answer passes. What it costs is that a cell can be put in the queue
many times -- once for every neighbour that can see it -- and each duplicate costs
a slot in the queue and a dequeue to discover that it is a duplicate.

**A bug that does not change the answer has to be found in a counter.** That is the
argument for keeping the counters at all. The two transcripts are the tell:
`expanded 50` with `dequeues 50` is the signature of "every cell was queued exactly
once", and `expanded 50` with `dequeues 85` is the signature of the late version.
Two numbers, read side by side, and the mistake is visible without a debugger.

## A* is the same search with a better queue

A* is breadth-first with two changes: the queue is ordered by a guess instead of
being first-in-first-out, and each cell carries the cost of getting to it. Write
the cost `g`, the guess `h`, and their sum `f = g + h`. A* always expands the cell
with the smallest `f`.

That is the entire algorithm. The interesting part is what the guess does to the
frontier.

@@astar@@

The first row of each table is the check that the two searches are the same
search. `ZERO` means "guess nothing", so `f = g`, and a priority queue ordered by
`g` on a graph with unit edge costs pops cells in exactly the order a queue does.
36 expansions for `ZERO`, 36 for breadth-first, same map. If those two numbers ever
disagree, one of the two searches is wrong.

Then the maze, where the guess is worth almost nothing: 34 against 36. And the open
room, where it is worth exactly nothing: **50 against 50.** That second number is
the most interesting one in the chapter, and it is not a bug.

On an open grid, Manhattan distance is not an estimate of the remaining cost. It
*is* the remaining cost, because there is nothing in the way. So for every cell,
`g + h` equals the true total cost of the route through that cell -- the same
number for every cell in the room. **Every cell ties.** A* then has nothing to
choose between, the tie-break decides, and the tie-break in `Pathfinder` falls back
to the smallest `g`, which is first-in-first-out, which is breadth-first. Fifty
expansions.

An exact heuristic on an open map buys you nothing. A heuristic earns its keep
where the terrain forces detours, because that is where the guess stops being the
answer and starts being a *direction*.

`TRIPLED` is the third row of both tables and it is a different animal: 22 on the
maze and 14 on the open room, against 36 and 50. On the open room it also has the
biggest frontier in either table -- 12, double the others -- because a search that
commits to a direction does not rule anything out on the way. Fewer expansions and
more memory is a real trade. The next section is what it costs you.

## The heuristic has to be admissible

A guess is **admissible** when it never overestimates the true cost of the
remaining route. That is the condition for A* to return the shortest route, and it
is a condition you can test rather than believe.

@@admissible@@

The test is one line: take the guess at the start and compare it with a distance
you already know is true. Breadth-first gave us 15 steps, so any `h(start)` above
15 is a heuristic that lies about the remaining work.

`MANHATTAN` returns exactly 15. On a four-connected grid where every step costs 1,
Manhattan distance can never exceed the true distance -- to get from here to there
you must cover the horizontal gap and the vertical gap, and you cannot cover both
in one step. It is admissible, and here it is also *exact*, which is why it bought
nothing on the open room.

`TRIPLED` returns 45. It is the same Manhattan distance multiplied by three, and
45 is greater than 15, so it is not admissible. And here is the honest part of the
transcript: **it still found the 15-step route.** The guarantee is gone; this map
does not punish you for it.

That is exactly why the mistake ships. An inadmissible heuristic does not return a
wrong answer on every map. It returns a wrong answer on *some* maps, and the
guarantee you gave up was the thing that would have told you which. If you want the
speed and can accept a route up to `k` times the best one, the technique has a name
-- weighted A* -- and the price is stated in advance instead of discovered later.

The one-line check is worth adding to your own code. `h(start)` against a known
distance costs nothing, runs in a test, and turns "I think this heuristic is fine"
into a number.

:::danger The `==` that compiles, and the `==` that does not

Two comparisons from the same afternoon, and only one of them is caught for you.
The first is the one the compiler refuses: asking whether a cell is one of another
cell's neighbours.

@@equality@@

`neighbours` returns a `List<Cell>` and `to` is a `Cell`, and Java has no rule for
comparing a list with an element of it. The message names both types, and this is
the good kind of failure: there is no version of that line that works, so it cannot
survive a compile.

The second comparison is the one that gets through. `Grid.Cell` is a record, so two
cells at the same place have equal state -- and `a == b` on two records compiles
happily, compares *references*, and is `false` for two cells built separately from
the same coordinates. `Pathfinder` uses `cell.equals(to)` for exactly this reason.
Records give you `equals`; they do not give you `==`.
:::

## No route is a result, not an error

A search that cannot reach the goal has to say something, and there are two
options: return a result that says so, or throw.

@@noroute@@

`Pathfinder` returns `Result(List.of(), ...)`, so `found()` is `false` and `steps()`
is `-1`, and every caller decides what that means. `Noroute` decides it means "the
level is broken" and turns it into an exception that names both cells.

The trade is real. **Returning the empty result keeps the question askable.** An
enemy that wants to know "is the player reachable from here at all" must not have
to catch an exception to find out, and a level validator asking that question of
four hundred spawn pairs must not produce four hundred stack traces. The exception
belongs at the *outer* layer -- the level loader, the tool -- and is wrong inside
the search.

Whatever you choose, the message has to name the cells. `no route from (1, 1) to
(6, 4)` is actionable; `null` is not. And if the counters travel back in the
result, you get one more diagnostic for free: a search that gives up after
reaching **7 of 19** walkable cells has proved that one of the two rooms is sealed,
while a search that reaches 19 of 19 has proved that the level is connected and the
goal is simply not in it. The first is a level with two halves; the second is a
level with no exit. Exercise 3 prints both numbers.

## The enemy only has to think when the world changes

Now the game. An enemy that walks at the player is the state machine from Chapter
45 with a search behind one of its transitions: patrol while there is nothing to
chase, chase when there is, search where the player was last seen.

The design question is not which search. It is **how often you run it.**

@@state@@

Forty frames, one search per frame, 199 cells expanded. The same enemy, thinking
again only when the player's cell changes: 4 searches, 36 expansions, the same 24
moves, the same final cell.

**Five and a half times the work for the same behaviour.** And the cheap policy is
correct for a reason that belongs to the map rather than to the enemy: the level is
static, so a route computed from a cell to a target stays valid until the target
moves. Nothing about the enemy's own movement invalidates it, because the enemy is
walking *along* the route.

That property has an end, and you should write down where. The moment the map
changes -- a door opens, a crate is pushed, a wall is destroyed -- every cached path
is a route through a level that no longer exists, and an enemy following one walks
into a wall it does not know about. The fix is a **dirty flag**, set by whatever
mutates the map and checked alongside "did the target move". One boolean, and it is
the difference between an optimisation and a bug.

The same reasoning scales the other way. With forty enemies on the level, the naive
policy is forty searches per frame; the dirty-flag policy is forty searches per
*player move*. Whether even that is affordable is a question you answer with the
counters, not with a feeling -- and Chapter 56 is about answering it properly.

:::scenario The enemy that walks a different way on Tuesdays

The tie-break is not a detail, and the open room is where that becomes obvious.
Every cell in it has the same `f`, so *every* comparison A* makes is a tie, and the
tie-break decides the whole route. Here is one map, one algorithm, one guess, run
twice with the neighbours offered in two different orders.

@@scenario@@

Three routes, 13 steps each, and the only line that changed between the first two
is the order of the four `add` calls inside `neighbours`. Nobody would call that a
design decision. It changed which corner the enemy walks around, and it changed
whether the route needs four waypoints or six.

The bottom half is the same code with one extra pair of comparisons. The comparator
goes from `comparingInt(Node::f)` to `f`, then `g`, then `y`, then `x` -- a **total
order**, which is to say an order in which no two different nodes ever compare
equal. The route is now the same under both neighbour orders, and it is the best of
the three: three waypoints instead of four or six.

`PriorityQueue` has no opinion about ties. It is a binary heap, and when two
elements compare equal, the one that comes out first is whichever happens to be at
the top of the heap -- which depends on the order they were inserted, which depends
on the order the neighbours were offered, which depends on a line in a method three
files away. You did not choose that order. You can, and the fix is four
comparisons.

The general rule is worth more than the fix: **a comparator that is not a total
order is not a comparator, it is a suggestion.** It compiles, it passes every test
you write against one map, and it makes your game's behaviour depend on the
internals of a data structure.

:::solution
1. **Make the order total.** `f`, then `g`, then the cell's coordinates. The last
   two are arbitrary -- `y` then `x` is fine, so is the reverse -- and they only
   have to be consistent. The point is that two different nodes never compare
   equal, so the heap has nothing left to decide.
2. **Look for the same trap everywhere else.** Any `HashSet` or `HashMap` you
   iterate has an order you did not choose. `Pathfinder` iterates `neighbours`,
   which is a `List`, and rebuilds the route by walking parents, so the comparator
   is the only order that matters -- and that is a property worth preserving on
   purpose rather than by luck.
3. **Test it by permuting the inputs.** The check that catches this is not a test of
   the answer. It is the same search run twice with the neighbours offered in two
   different orders, asserting the route is the same. Two runs, one assertion, and
   it covers the whole family.
4. **Prefer the comparator you can read.** `comparingInt(Node::f)` followed by
   `thenComparingInt(Node::g)` is the same number of lines as the bug and it is
   correct. There is no readability argument for the shorter version.
:::

## Key takeaways

- A grid is a graph and the grid is the adjacency list. `neighbours` is the only
  place adjacency is defined, so it is the only place a movement rule can change.
- Out of bounds is solid, so `neighbours` needs no special case at the border, and
  a solid cell has no neighbours rather than an exception.
- The neighbour order is part of the output. A fixed order is what makes two runs
  comparable, and comparability is what makes a counter mean anything.
- Breadth-first is the baseline: correct for unit costs, and it expands almost the
  whole level because it has no idea where the goal is.
- Mark a cell when you queue it, not when you dequeue it. The late version returns
  the same route and pays 35 extra dequeues and a frontier twice as deep.
- `expanded`, `dequeues` and `peak frontier` are three different numbers and all
  three are evidence. A bug that does not change the answer is only visible in a
  counter.
- A* is breadth-first with a priority queue and a guess. `ZERO` reproduces
  breadth-first exactly, which is the check that the two searches are one search.
- On an open map an *exact* heuristic is worth nothing, because every cell has the
  same `f`. A heuristic pays off where the terrain forces detours.
- An overestimating heuristic is faster and guarantees nothing. `h(start)` against a
  distance you know is true is a one-line admissibility test.
- The comparator must be a total order. `PriorityQueue` has no opinion about ties,
  so an `f`-only comparator makes the route a function of the neighbour order -- and
  on an open map every cell ties.
- No route is a result, not an error. Return it and let the caller decide; the
  counters tell you whether you searched the level or only half of it.
- An enemy only has to re-plan when its target or the map changes. A static map
  makes a path valid until the target moves, and a dirty flag extends the same
  argument to the map.

## Practice

- [ ] Give the grid eight-way movement with the corner rule, find the shortest route
      across an open room, and work out what has to happen to the heuristic. Prove it
      by comparing `h(start)` with the distance you measured.
- [ ] Give each cell a cost, make mud cost 5 to enter, and build a map where the
      cheapest route is not the shortest one. Which search do you need, and what
      changes about the frontier?
- [ ] Write `reachable(grid, from)` and use it to validate a level at load time.
      Report a level where its count disagrees with the walkable count, and say what
      the level author probably did.
- [ ] Implement greedy best-first -- order the frontier by the guess alone -- and
      compare expansions with A* on the maze, an open room and a 40x30 field. Which
      map shows the biggest difference, and what did you give up to get it?

## Solutions

:::solution Exercise 1
@@sol1@@

Two maps, and the second one is the reason the exercise is worth doing. On the open
room the eight-way distance is 9 against the four-way 13, and Manhattan -- 13 -- is
suddenly *greater* than the true distance, which is the one thing an admissible
heuristic may never be. On the maze the eight-way distance is also 15, because a
maze's corridors are one cell wide and a diagonal step needs a corner to cut.

So the movement rule and the heuristic are a single decision. Diagonals change the
graph, and the moment the graph changes, `h` has to be re-derived for the new graph:
Chebyshev distance -- `max(dx, dy)` -- for eight-way movement with unit diagonal
cost, and octile distance once a diagonal costs `sqrt(2)` instead of 1. Reusing
Manhattan because it "worked before" is the same mistake as the `TRIPLED` row, with
a better excuse.
:::

:::solution Exercise 2
@@sol2@@

Two searches, 32 steps against 34, and the one with more steps is the cheap one:
36 against 34. Breadth-first is not wrong -- it answers its own question correctly
-- it is answering "fewest steps" when the game asked "cheapest route". The mud
gate is a single cell that costs five, and a search that counts steps cannot see a
cost at all.

The fix is uniform-cost search, which is A* with the guess set to zero and `g` set
to the real cost of entering a cell: order the frontier by `g` alone. Everything
else in `Pathfinder` survives -- the `best` map, the parent map, the stale-entry
check -- because the only thing that changed is what a step is worth. That is the
same observation as `ZERO` reproducing breadth-first, seen from the other side:
`f = g + h` degenerates to Dijkstra when `h` is zero, and to breadth-first when
every `g` is also equal.

The design lesson is the one to carry: **the cost of a step is a property of the
graph, not of the search.** Putting it in `neighbours` as a weight keeps one search
able to answer both questions.
:::

:::solution Exercise 3
@@sol3@@

19 walkable cells, 7 reachable, 12 stranded. The stranded twelve are drawn, they
are not solid, collision would let you walk on them, and no route from the start
ever enters them. That is a level with two rooms and no door between them, and the
author almost certainly did not mean it.

This is worth running at load time, next to the tile validation from Chapter 46,
for the same reason: it turns a mistake into a message at load instead of a bug
report three weeks later about an enemy that will not move. It is also the cheapest
check in this chapter -- a flood fill is breadth-first with the goal removed, and it
touches each cell once.

The maze row is the control. 39 walkable, 39 reachable, 0 stranded: a connected
level, which is the normal case and the one that has to stay quiet.
:::

:::solution Exercise 4
@@sol4@@

The 40x30 field is the row that explains greedy best-first. It expands 65 cells out
of 1064; A* expands all 1064. On open ground with Manhattan, every cell in the field
has the same `f`, so A* has no way to prefer one direction over another and must
sweep the whole plateau. Greedy has no `g` in its ordering at all, so it walks a
diagonal staircase toward the goal and expands roughly `width + height`.

That is the real advantage, and it is not "greedy is faster on average". It is that
greedy does not explore a plateau it has no reason to explore. The price is that it
has nothing to minimise, so there is no bound on how bad the route can be -- and on
all three maps here it returned the optimal route anyway, which is exactly the
problem. You cannot see the missing guarantee on a map that happens to be kind.

Use it when a slightly-wrong route is acceptable and the map is huge: a strategy
game moving a unit across a continent, a crowd simulation, a first pass that a
better search refines. Do not use it when the route's length is a promise you made
to the player.
:::
"""

gen.write(TEMPLATE, BLOCKS)
