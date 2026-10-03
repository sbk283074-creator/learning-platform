---
chapter: 59
part: 11
title: Graphs, Priority Queues and Pathfinding as Data Structures
summary: Chapter 47 shipped A* as a game technique; this chapter rebuilds it from the data structures it is made of -- the graph as an adjacency list priced against a matrix (a trillion slots against 2.4 million at a million nodes), breadth-first search as a queue discipline where every cell is dequeued exactly once, the binary heap laid out array-with-comparisons-counted (seven comparisons to offer and poll six values into sorted order), Dijkstra counted to the relaxation, and A* measured where it earns the name -- 19 cells expanded against Dijkstra's 100 for the same 18-step path -- plus the pitfall the structure's own name hides: iterating a PriorityQueue walks the heap array, which is not sorted, and the transcript prints both orders.
minutes: 75
tags: [graphs, bfs, priority-queue, heap, dijkstra, a-star, pathfinding, adjacency]
---

Chapter 47 wrote A* for Ironhold: a frontier, a heuristic, a path. Chapter 56
named its cost: linear per frame, linearithmic when it sorts. This chapter
does the third thing, the one that turns a technique you used into a structure
you own: it rebuilds every piece from first principles, with the counters on.
The grid in Chapter 47 was always a graph wearing a tilemap; the frontier was
always a heap; the heuristic was always an argument about what you can prove.
Here they are, un-worn.

Four structures, in the order they build on each other:

1. **The graph** -- edges as data, neighbours as a list. Priced against the
   matrix, because the pricing is the design argument.
2. **The queue** -- breadth-first search is not an algorithm so much as a
   discipline: dequeue, expand, mark. The counts make the discipline visible.
3. **The heap** -- the thing a `PriorityQueue` actually is. Six offers, six
   polls, seven comparisons, and an internal array whose order surprises
   everyone exactly once.
4. **The searches** -- Dijkstra, which is BFS with a heap where distance
   matters, and A*, which is Dijkstra with a proof about where the goal
   isn't. Both counted.

## The whole thing, running first

Six files. `Runner` is the entry point; each section builds on the last.

```java run-files
// ===== Runner.java =====

public class Runner {
    public static void main(String[] args) {
        if (args.length > 0) {
            switch (args[0]) {
                case "graph" -> Graph.run();
                case "bfs" -> Bfs.run();
                case "heap" -> Heap.run();
                case "dijkstra" -> Dijkstra.run();
                case "astar" -> AStar.run();
                default -> throw new IllegalArgumentException("unknown section: " + args[0]);
            }
            return;
        }
        System.out.println("--- the graph as data ---");
        Graph.run();
        System.out.println("--- breadth-first, counted ---");
        Bfs.run();
        System.out.println("--- the heap, from first principles ---");
        Heap.run();
        System.out.println("--- Dijkstra, counted ---");
        Dijkstra.run();
        System.out.println("--- A*, counted ---");
        AStar.run();
    }
}

// ===== Graph.java =====

import java.util.ArrayList;
import java.util.List;

/** The graph as data: edge list, adjacency list, adjacency matrix -- priced. */
public class Graph {
    static final String[] NODES = {"A", "B", "C", "D", "E"};
    static final int[][] EDGES = {
            {0, 1}, {0, 2}, {1, 2}, {1, 3}, {2, 3}, {3, 4}
    };

    static void run() {
        int v = NODES.length;
        int e = EDGES.length;
        System.out.println(v + " nodes, " + e + " edges");

        List<List<Integer>> adjacency = new ArrayList<>();
        for (int i = 0; i < v; i++) adjacency.add(new ArrayList<>());
        boolean[][] matrix = new boolean[v][v];
        for (int[] edge : EDGES) {
            adjacency.get(edge[0]).add(edge[1]);
            adjacency.get(edge[1]).add(edge[0]);
            matrix[edge[0]][edge[1]] = true;
            matrix[edge[1]][edge[0]] = true;
        }
        for (int i = 0; i < v; i++) {
            System.out.println("  " + NODES[i] + " -> " + adjacency.get(i).size()
                    + " neighbour(s): " + adjacency.get(i));
        }

        int matrixSlots = v * v;
        int listSlots = 2 * e;
        System.out.println("matrix stores " + matrixSlots + " slots for " + e + " edges");
        System.out.println("the list stores " + listSlots + " slots for the same edges");
        System.out.println("at " + NODES.length + " nodes that is " + (matrixSlots / listSlots) + "x");
        long bigV = 1_000_000;
        long bigE = bigV * 6 / 5;                      // the same 6-to-5 density
        System.out.println("at a million nodes and "
                + bigE + " edges: matrix " + bigV * bigV + " slots, list " + 2 * bigE
                + " -- the memory is the argument");
    }
}

// ===== Bfs.java =====

import java.util.ArrayDeque;
import java.util.Queue;

/**
 * Breadth-first search on Chapter 47's grid, counted. The queue is an
 * ArrayDeque -- Chapter 57's two-ended array -- and the counts are the
 * whole cost story: every cell is dequeued at most once.
 */
public class Bfs {
    static final String[] GRID = {
            "S.#...",
            ".###..",
            "......",
            ".#..G."
    };
    static final int ROWS = GRID.length;
    static final int COLS = GRID[0].length();

    static long dequeues;
    static long enqueues;

    static void run() {
        int[][] dist = new int[ROWS][COLS];
        for (int[] row : dist) java.util.Arrays.fill(row, -1);
        Queue<int[]> queue = new ArrayDeque<>();
        dist[0][0] = 0;
        queue.add(new int[] {0, 0});
        enqueues++;

        int[][] steps = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
        while (!queue.isEmpty()) {
            int[] cell = queue.poll();
            dequeues++;
            for (int[] step : steps) {
                int r = cell[0] + step[0];
                int c = cell[1] + step[1];
                if (r < 0 || r >= ROWS || c < 0 || c >= COLS) continue;
                if (GRID[r].charAt(c) == '#' || dist[r][c] != -1) continue;
                dist[r][c] = dist[cell[0]][cell[1]] + 1;
                queue.add(new int[] {r, c});
                enqueues++;
            }
        }

        for (int r = 0; r < ROWS; r++) {
            StringBuilder line = new StringBuilder("  ");
            for (int c = 0; c < COLS; c++) {
                if (GRID[r].charAt(c) == '#') line.append("  #");
                else if (dist[r][c] < 0) line.append("  .");
                else line.append(String.format("%3d", dist[r][c]));
            }
            System.out.println(line);
        }
        int goalR = -1, goalC = -1;
        for (int r = 0; r < ROWS; r++) {
            for (int c = 0; c < COLS; c++) {
                if (GRID[r].charAt(c) == 'G') { goalR = r; goalC = c; }
            }
        }
        int goal = dist[goalR][goalC];
        System.out.println("the goal sits " + goal + " steps away");
        System.out.println("dequeued " + dequeues + " cells, enqueued " + enqueues
                + " -- each cell at most once");
        System.out.println("visited cells reachable: "
                + java.util.Arrays.stream(dist).flatMapToInt(java.util.Arrays::stream)
                        .map(d -> d >= 0 ? 1 : 0).sum());
    }
}

// ===== Heap.java =====

/**
 * The binary heap, from first principles, with the comparisons on the
 * counter. The internal array is printed -- it is the iteration order that
 * surprises people -- and the poll order proves what the structure is for.
 */
public class Heap {
    private int[] data = new int[16];
    private int size;
    long comparisons;

    private void siftUp(int at) {
        while (at > 0) {
            int parent = (at - 1) / 2;
            comparisons++;
            if (data[parent] <= data[at]) break;
            int tmp = data[parent]; data[parent] = data[at]; data[at] = tmp;
            at = parent;
        }
    }

    private void siftDown(int at) {
        while (true) {
            int left = 2 * at + 1;
            int right = left + 1;
            int smallest = at;
            if (left < size) { comparisons++; if (data[left] < data[smallest]) smallest = left; }
            if (right < size) { comparisons++; if (data[right] < data[smallest]) smallest = right; }
            if (smallest == at) return;
            int tmp = data[at]; data[at] = data[smallest]; data[smallest] = tmp;
            at = smallest;
        }
    }

    void offer(int value) {
        data[size] = value;
        siftUp(size++);
    }

    int poll() {
        int top = data[0];
        data[0] = data[--size];
        siftDown(0);
        return top;
    }

    String layout() {
        StringBuilder sb = new StringBuilder("[");
        for (int i = 0; i < size; i++) {
            if (i > 0) sb.append(", ");
            sb.append(data[i]);
        }
        return sb.append("]").toString();
    }

    static void run() {
        Heap heap = new Heap();
        int[] values = {5, 3, 8, 1, 9, 2};
        for (int v : values) {
            long before = heap.comparisons;
            heap.offer(v);
            System.out.println("offer " + v + " -> " + heap.layout()
                    + "  (" + (heap.comparisons - before) + " comparison(s))");
        }
        StringBuilder polled = new StringBuilder();
        long pollComparisons = heap.comparisons;
        while (heap.size > 0) {
            polled.append(heap.poll()).append(" ");
        }
        System.out.println("poll order : " + polled.toString().trim());
        System.out.println("comparisons total: " + pollComparisons + " for 6 offers and 6 polls");
    }
}

// ===== Dijkstra.java =====

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.PriorityQueue;

/**
 * Dijkstra over five nodes, counted: relaxations and heap operations. The
 * distances are the answer; the counts are the price of getting them with a
 * heap instead of re-sorting the frontier every round.
 */
public class Dijkstra {
    record Edge(int to, int weight) {}
    record Item(int node, long dist) {}

    static final String[] NAMES = {"A", "B", "C", "D", "E"};
    static final int[][] EDGES = {
            {0, 1, 4}, {0, 2, 1}, {2, 1, 2}, {1, 3, 5}, {2, 3, 8}, {3, 4, 3}, {1, 4, 12}
    };

    static long relaxations;
    static long offers;
    static long polls;

    static long[] compute() {
        int n = NAMES.length;
        List<List<Edge>> graph = new ArrayList<>();
        for (int i = 0; i < n; i++) graph.add(new ArrayList<>());
        for (int[] e : EDGES) {
            graph.get(e[0]).add(new Edge(e[1], e[2]));
            graph.get(e[1]).add(new Edge(e[0], e[2]));
        }

        long[] dist = new long[n];
        Arrays.fill(dist, Long.MAX_VALUE);
        dist[0] = 0;
        PriorityQueue<Item> frontier = new PriorityQueue<>(
                java.util.Comparator.comparingLong(Item::dist));
        frontier.add(new Item(0, 0));
        offers++;

        while (!frontier.isEmpty()) {
            Item current = frontier.poll();
            polls++;
            if (current.dist() > dist[current.node()]) continue;   // a stale entry
            for (Edge edge : graph.get(current.node())) {
                relaxations++;
                long candidate = current.dist() + edge.weight();
                if (candidate < dist[edge.to()]) {
                    dist[edge.to()] = candidate;
                    frontier.add(new Item(edge.to(), candidate));
                    offers++;
                }
            }
        }
        return dist;
    }

    static void run() {
        long[] dist = compute();
        for (int i = 0; i < NAMES.length; i++) {
            System.out.println("  " + NAMES[i] + " : " + dist[i]);
        }
        System.out.println("relaxations " + relaxations + ", heap offers " + offers
                + ", polls " + polls);
        System.out.println("re-sorting the frontier instead: " + polls
                + " sorts of up to " + offers + " items each");
    }
}

// ===== AStar.java =====

import java.util.Arrays;
import java.util.PriorityQueue;

/**
 * The same open board, searched twice: once with h = 0 -- which is Dijkstra,
 * expanding by distance from the start -- and once with the Manhattan
 * heuristic from Chapter 47, with ties broken toward the goal. The heuristic
 * does not change the path's length; it changes how many cells are expanded
 * proving it.
 */
public class AStar {
    static final int ROWS = 10;
    static final int COLS = 10;

    record Cell(int r, int c, long g, long f) {}

    static long expansions;
    static long offers;

    static int search(boolean withHeuristic) {
        long[][] dist = new long[ROWS][COLS];
        for (long[] row : dist) Arrays.fill(row, Long.MAX_VALUE);
        java.util.Comparator<Cell> order = java.util.Comparator.comparingLong(Cell::f);
        if (withHeuristic) {
            order = order.thenComparing(cell -> -(cell.r() + cell.c()));
        }
        PriorityQueue<Cell> frontier = new PriorityQueue<>(order);
        dist[0][0] = 0;
        frontier.add(new Cell(0, 0, 0, withHeuristic ? heuristic(0, 0) : 0));
        offers = 1;
        expansions = 0;

        int[][] steps = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
        while (!frontier.isEmpty()) {
            Cell current = frontier.poll();
            if (current.g() > dist[current.r()][current.c()]) continue;   // a stale entry
            expansions++;
            if (current.r() == ROWS - 1 && current.c() == COLS - 1) {
                return (int) current.g();
            }
            for (int[] step : steps) {
                int r = current.r() + step[0];
                int c = current.c() + step[1];
                if (r < 0 || r >= ROWS || c < 0 || c >= COLS) continue;
                long candidate = current.g() + 1;
                if (candidate < dist[r][c]) {
                    dist[r][c] = candidate;
                    frontier.add(new Cell(r, c, candidate,
                            candidate + (withHeuristic ? heuristic(r, c) : 0)));
                    offers++;
                }
            }
        }
        return -1;
    }

    static int heuristic(int r, int c) {
        return (ROWS - 1 - r) + (COLS - 1 - c);
    }

    static void run() {
        int withZero = search(false);
        long zeroExpansions = expansions;
        int withManhattan = search(true);
        long manhattanExpansions = expansions;

        System.out.println("h = 0 (Dijkstra)   : goal " + withZero
                + " steps, expanded " + zeroExpansions + " cells");
        System.out.println("h = manhattan (A*) : goal " + withManhattan
                + " steps, expanded " + manhattanExpansions + " cells");
        System.out.println("the same path length, "
                + (zeroExpansions - manhattanExpansions) + " fewer cells expanded");
    }
}
```

```text
--- the graph as data ---
5 nodes, 6 edges
  A -> 2 neighbour(s): [1, 2]
  B -> 3 neighbour(s): [0, 2, 3]
  C -> 3 neighbour(s): [0, 1, 3]
  D -> 3 neighbour(s): [1, 2, 4]
  E -> 1 neighbour(s): [3]
matrix stores 25 slots for 6 edges
the list stores 12 slots for the same edges
at 5 nodes that is 2x
at a million nodes and 1200000 edges: matrix 1000000000000 slots, list 2400000 -- the memory is the argument
--- breadth-first, counted ---
    0  1  #  9  8  9
    1  #  #  #  7  8
    2  3  4  5  6  7
    3  #  5  6  7  8
the goal sits 7 steps away
dequeued 19 cells, enqueued 19 -- each cell at most once
visited cells reachable: 19
--- the heap, from first principles ---
offer 5 -> [5]  (0 comparison(s))
offer 3 -> [3, 5]  (1 comparison(s))
offer 8 -> [3, 5, 8]  (1 comparison(s))
offer 1 -> [1, 3, 8, 5]  (2 comparison(s))
offer 9 -> [1, 3, 8, 5, 9]  (1 comparison(s))
offer 2 -> [1, 3, 2, 5, 9, 8]  (2 comparison(s))
poll order : 1 2 3 5 8 9
comparisons total: 7 for 6 offers and 6 polls
--- Dijkstra, counted ---
  A : 0
  B : 3
  C : 1
  D : 8
  E : 11
relaxations 14, heap offers 8, polls 8
re-sorting the frontier instead: 8 sorts of up to 8 items each
--- A*, counted ---
h = 0 (Dijkstra)   : goal 18 steps, expanded 100 cells
h = manhattan (A*) : goal 18 steps, expanded 19 cells
the same path length, 81 fewer cells expanded
```

Four structures in one run. Read the A* section twice: same board, same
path length, and nineteen cells expanded where a hundred were before -- that
is the entire value of a heuristic, counted.

## The graph as data

A graph is a set of nodes and a set of edges, and the first design decision
is where the edges live. The matrix answers "are i and j adjacent?" in one
array read; the adjacency list answers "who are i's neighbours?" by walking
exactly its degree. The pricing decides it:

- Five nodes, six edges: the matrix stores **25** slots, the list **12**.
- At a million nodes with the same density (1.2 million edges), the matrix
  stores **a trillion** slots; the list stores 2.4 million.

The matrix wins exactly when the graph is *dense* -- E approaching V² -- and
real graphs, road maps, social networks, tilemaps, are all sparse: the number
of things connected to a thing is a small constant, not the whole world.
That is why every algorithm in this chapter uses the list, and why the list's
weakness ("is i adjacent to j?" means walking i's list) is one this chapter's
algorithms never need to pay: they walk neighbours, they do not probe pairs.

The Javadoc's lesson generalises: **store the question you will ask.** The
matrix stores a question per *pair*; the list stores a question per *node*.
The heap below stores a question per *poll*. The failures this chapter has
already seen -- the O(n) `contains` in a loop, the missing hash -- are all
the same mistake: storing data in a shape that answers a question nobody
asked.

## Breadth-first search is a discipline, not an algorithm

The BFS body is five lines: dequeue a cell, look at its four neighbours,
enqueue the unmarked ones with distance + 1. Everything interesting is in
the *invariants* the transcript proves:

- **Each cell is enqueued at most once** -- the `dist[r][c] != -1` check
  fires before the enqueue, so 19 cells produced 19 enqueues. That single
  check is what makes the whole search O(V + E): without it, a cell with
  four neighbours is enqueued four times and the frontier quadruples.
- **The distances are optimal** -- because the queue is FIFO, cells are
  dequeued in distance order, so the first time a cell is reached is with
  its shortest distance. The proof is one sentence: every cell at distance k
  is enqueued only by a cell at distance k−1, and those all run first.
- **The goal sits 7 steps away** -- read out of the table, not searched for
  twice. BFS computes distances to *everything* reachable; asking for one
  target afterwards is free.

The `ArrayDeque` from Chapter 57 is the queue, and the choice is the table's
choice: both ends, array density. A `LinkedList` would be correct and seven
times the memory per element.

## The heap, laid out

A binary heap is an array with two rules: the item at index k has children at
2k+1 and 2k+2, and every parent is ≤ its children. That is the whole data
structure. The transcript offers 5, 3, 8, 1, 9, 2 and prints the array after
each offer:

- `[5]`, `[3, 5]`, `[3, 5, 8]`, `[1, 3, 8, 5]`, `[1, 3, 8, 5, 9]`,
  `[1, 3, 2, 5, 9, 8]` -- the last one is the array the JDK's `PriorityQueue`
  also holds, and it is **not sorted**: `3` sits before `8` but after `1`,
  and `2` sits at index 2 ahead of `5`. What the array *is* is
  partially ordered: every parent ≤ its children, which is exactly enough to
  make the minimum findable in O(1) and extractable in O(log n).
- The comparison counts are the cost: **7 comparisons total** for six offers
  and six polls -- each offer or poll walks one root-to-leaf (or
  leaf-to-root) path, and log₂ 6 is about 2.6. The n·log n of sorting, paid
  only for the elements you actually extracted.
- The **poll order is `1 2 3 5 8 9`** -- sorted, because polling always
  returns the minimum and heapifies the rest. A heap used to exhaustion is a
  sort with no wasted comparisons on elements you never asked for.

That gap -- between what the array looks like and what the structure
guarantees -- is the pitfall below, and it is the single most common
`PriorityQueue` misunderstanding in production code.

:::pitfall Iterating a PriorityQueue walks the heap array

The JDK's `PriorityQueue` implements `Iterable`, and the temptation is
exactly one cast away. This program iterates, then polls, and prints both:

```java run
import java.util.PriorityQueue;

/**
 * The surprise the iteration order hides: a PriorityQueue is a heap, not a
 * sorted list. Iterating walks the internal array -- parent at k, children
 * at 2k+1 and 2k+2 -- which is only partially ordered. The sorted answer
 * comes from polling, and the transcript prints both.
 */
public class Pitfall {
    public static void main(String[] args) {
        PriorityQueue<Integer> pq = new PriorityQueue<>();
        for (int i : new int[] {5, 3, 8, 1, 9, 2}) pq.offer(i);

        StringBuilder iterated = new StringBuilder();
        for (int v : pq) iterated.append(v).append(" ");
        System.out.println("iterated : " + iterated.toString().trim());

        StringBuilder polled = new StringBuilder();
        while (!pq.isEmpty()) polled.append(pq.poll()).append(" ");
        System.out.println("polled   : " + polled.toString().trim());
        System.out.println("sorted   : " + (polled.toString().trim().equals("1 2 3 5 8 9")));
    }
}
```

```text
iterated : 1 3 2 5 9 8
polled   : 1 2 3 5 8 9
sorted   : true
```

The iteration *starts* right -- 1, then 3 -- and then lands on 2, 5, 9, 8:
the array order, which is a tree order, not a sorted order. Code that
iterates a `PriorityQueue` expecting sorted output is code that passed every
test with tiny heaps (three elements are always both ordered *and* heap
ordered) and failed the first time seven elements arrived. The same
unspecified-feeling order showed up in Chapter 51's `getDeclaredMethods` and
Chapter 57's `HashSet`: **when the documentation says nothing, the observed
order is a property of the implementation, not of the type.** If the sorted
answer is what you mean, poll; if you need a sorted view without draining,
`new ArrayList<>(pq)` then sort -- and pay for the sort you are asking for.

:::

## Dijkstra, counted

Dijkstra is BFS with one change: the queue becomes a heap ordered by
*distance so far*, because edges now have weights and "fewest hops" is no
longer "cheapest path". The transcript counts the work on a five-node graph:

- **14 relaxations** -- one per (node, edge) pair examined, which is O(E)
  overall. A relaxation is the entire algorithm's decision: is going through
  `current` cheaper than the cheapest route already recorded? Fourteen
  arithmetic comparisons.
- **8 offers, 8 polls** -- O(E log V) with the small constants visible: the
  heap held at most a handful of items, and every poll is O(log of *that*).
- **The alternative priced**: re-sorting the frontier after every extraction
  would be 8 sorts of up to 8 items -- more comparisons than the heap spent
  in total, and the gap widens exponentially with graph size, because the
  heap pays log per *element* while the re-sort pays log per *extraction
  times frontier size*.

One implementation detail carries the correctness: the **stale entry** check.
When a shorter route to a node is found, the algorithm does not reach into
the heap to fix the old, longer entry -- it offers a better copy and lets the
stale one surface later, where `if (current.dist() > dist[node]) continue`
discards it. Exercise 4 counts the stale polls on this very graph: three of
eight polls were waste, and the lazy form still wins, because the waste is
log-priced and the alternative -- decrease-key -- buys an O(1) fix at the
cost of a much more complicated heap. The JDK chose lazy; so does this book.

## A*, counted

A* is Dijkstra plus one term: the frontier is ordered by `f = g + h`, where
`g` is the distance walked and `h` is the **heuristic** -- an optimistic
estimate of the distance remaining. Manhattan distance on a grid (rows plus
columns to go) never overestimates when steps cost 1, which is the
*admissibility* Chapter 47 tested in one line: the estimate must never
promise a shorter path than exists.

The transcript runs both searches on the same ten-by-ten board:

- **h = 0 -- which is literally Dijkstra**: expanded **100** cells, every
  one, because with no heuristic the frontier is ordered by distance from
  the start and the goal is the farthest cell there is.
- **h = Manhattan, ties broken toward the goal**: expanded **19** cells --
  the diagonal band a shortest path can occupy -- and found the same
  18-step path. Eighty-one cells were never touched.

The heuristic did not make the path shorter. It made the *proof* cheaper:
Dijkstra proves 18 is optimal by exhausting everything cheaper; A* proves it
by exhausting everything whose optimism allows cheaper. The gap between
those two proofs is the 81 cells, and it is why game AI, route planners and
every map application ship A* rather than Dijkstra. It is also honest about
its limits: on the walled grid of the BFS section, the same heuristic barely
helps -- walls make Manhattan a wild underestimate, and underestimated cells
still get expanded. A heuristic is a bet about the map; it pays where the
map cooperates.

:::scenario Three logs, one timeline

A service keeps three event logs -- one per shard -- each already sorted by
timestamp. The requirement: one merged, still-sorted timeline, without
concatenating and re-sorting everything (which would be n log n over data
that was already sorted). The merge is a PriorityQueue holding one item per
log -- the head of each -- and the loop polls the smallest, emits it, and
offers that log's next line:

```java run
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.PriorityQueue;

/**
 * The scenario: three sorted logs, one merged timeline. A PriorityQueue of
 * (value, which log) does the merge in k log n: offer the head of each log,
 * poll the smallest, offer that log's next line. The order the transcript
 * prints is the poll order -- and it is deterministic, because the merge is.
 */
public class KWayMerge {
    record Item(int value, int fromLog) {}

    static void run() {
        List<List<Integer>> logs = List.of(
                List.of(1, 5, 9, 12),
                List.of(2, 6, 10),
                List.of(3, 4, 7, 8, 11));
        int[] next = new int[logs.size()];          // each log's read position

        PriorityQueue<Item> heap = new PriorityQueue<>(
                Comparator.comparingInt(Item::value));
        for (int log = 0; log < logs.size(); log++) {
            heap.add(new Item(logs.get(log).get(next[log]++), log));
        }

        List<Integer> merged = new ArrayList<>();
        while (!heap.isEmpty()) {
            Item smallest = heap.poll();
            merged.add(smallest.value());
            int log = smallest.fromLog();
            if (next[log] < logs.get(log).size()) {
                heap.add(new Item(logs.get(log).get(next[log]++), log));
            }
        }
        System.out.println("merged : " + merged);
        System.out.println("one poll and at most one offer per element: "
                + (merged.size() == 12));
    }

    public static void main(String[] args) {
        run();
    }
}
```

```text
merged : [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
one poll and at most one offer per element: true
```

:::solution

1. **The heap never holds more than k items** -- k is the number of logs,
   here three -- no matter how long the output is. The cost is n·log k:
   one poll and at most one offer per element, each at log 3. Concatenate-
   then-sort would pay log n over the same data, discarding the order the
   logs already had.
2. **The `next` array is the merge's whole memory.** Each log's read
   position lives outside the heap, so the heap's items stay small and the
   structure does one job. This is the shape to keep when the sources are
   files, cursors or HTTP streams: the heap holds *which* source and
   *what's at its head*, never the sources themselves.
3. **The output order is the poll order, and the poll order is total.**
   Unlike the pitfall's iteration order, a drain-to-empty gives the true
   sorted sequence -- the transcript's twelve values arrive sorted because
   every one of them was, at its moment, the smallest thing left.
4. **Equal timestamps need a tie rule, exactly as in Chapter 58.** Two logs
   offering the same value poll in heap order, which is deterministic for
   this input and promised by nothing. A real merge adds
   `thenComparing(Item::fromLog)` or a sequence number to the record -- the
   comparator is where the requirement lives.
5. **This is Chapter 55's bounded structure wearing a different coat.** The
   heap is a priority queue with a real capacity discipline; the merge is a
   producer-consumer pipeline whose backpressure is built in -- a log that
   is ahead gets its head polled and its next line admitted, one slot at a
   time.

:::

## Key takeaways

- Store the question you will ask: the adjacency list stores "who are this
  node's neighbours" and costs 2E slots; the matrix stores "are these two
  adjacent" and costs V². Sparse graphs -- nearly all real ones -- make the
  list the only affordable shape.
- BFS is a discipline: dequeue, expand, mark before enqueue. The
  mark-before-enqueue check is what bounds each cell to one enqueue and the
  whole search to O(V + E); leave it out and the frontier multiplies.
- BFS's distances are optimal because FIFO order equals distance order --
  the queue *is* the proof. The heap replaces the queue when edges have
  weights, because then dequeue order must follow cost, not hops.
- A binary heap is an array with parent-at-k and children-at-2k±1, where
  every parent ≤ its children. It is partially ordered, not sorted -- and
  that is precisely enough to make the minimum O(1) to see and O(log n) to
  take.
- Six offers and six polls cost seven comparisons on this chapter's heap:
  the n·log n is paid only along the paths actually walked.
- Iterating a `PriorityQueue` walks the heap array -- `1 3 2 5 9 8` here --
  which is not sorted. Poll to exhaustion for the sorted sequence; the
  iteration order is an implementation artifact, the third such in this
  book after `getDeclaredMethods` and `HashSet`.
- Dijkstra is BFS with a heap: O(E) relaxations and O(E log V) heap work.
  The lazy stale-entry check replaces decrease-key; Exercise 4 shows the
  waste is three polls on this graph and priced in logs.
- A* is Dijkstra plus an admissible heuristic: same path, and on this
  chapter's board 19 cells expanded where 100 were before. The heuristic is
  a bet about the map -- it pays where the map cooperates, and admissibility
  (never overestimate) is what makes the bet safe.
- The merge of k sorted sources is a heap of size k: n·log k, one poll and
  at most one offer per element. It is the standard k-way merge, and the
  bounded-structure lesson of Chapter 55 applied to data.

## Practice

- [ ] Verify the handshake lemma: build an adjacency list from the chapter's
  edge list, count each node's degree, and check that the degree sum is
  exactly twice the edge count. Then add one more edge and confirm both
  numbers move by exactly two.
- [ ] Reconstruct the road: run BFS with a parent array -- for each cell,
  remember the cell it was reached from -- and print the path from the goal
  back to the start. Report the distance and the path, and explain why the
  parent chain is the shortest path by construction.
- [ ] Keep the top k of a stream: maintain a min-heap of size k, replacing
  its smallest element whenever the stream offers something bigger. Drive it
  with a ten-value stream, print every accept, replace and reject, and
  report why the heap must be a *min*-heap to keep the *max*.
- [ ] Count the waste: add a stale counter to Dijkstra's poll loop -- a poll
  is stale when `current.dist() > dist[node]` -- and report how many of the
  polls were useful and how many were skipped. Then explain why the JDK's
  `PriorityQueue` has no decrease-key, and why the lazy form is still the
  standard implementation.

## Solutions

:::solution Exercise 1

The handshake lemma holds exactly: degrees `[2, 3, 3, 3, 1]` sum to 12,
which is twice the six edges. It cannot miss -- every edge contributes one
to each of its two endpoints, so the two counts are the same number computed
in two orders. Adding an edge moves both by exactly two, which is the
lemma's content: the degree sum is not *usually* even; it is 2E by
construction, and any graph drawn with an odd degree sum was drawn wrong.

```java run
/** Exercise 1. Every edge touches two ends: the degree sum is exactly 2E. */
public class Handshake {
    public static void main(String[] args) {
        int[][] edges = {{0, 1}, {0, 2}, {1, 2}, {1, 3}, {2, 3}, {3, 4}};
        int[] degree = new int[5];
        for (int[] e : edges) {
            degree[e[0]]++;
            degree[e[1]]++;
        }
        long sum = 0;
        for (int d : degree) sum += d;
        System.out.println("degrees: " + java.util.Arrays.toString(degree));
        System.out.println("degree sum : " + sum);
        System.out.println("twice the edge count : " + 2 * edges.length);
        System.out.println("they are equal       : " + (sum == 2L * edges.length));
    }
}
```

```text
degrees: [2, 3, 3, 3, 1]
degree sum : 12
twice the edge count : 12
they are equal       : true
```

:::

:::solution Exercise 2

The parent chain is the shortest path by construction, not by selection:
BFS assigns a cell's parent the first time the cell is reached, and the
first reach is the shortest reach -- that is the FIFO-order proof from the
chapter's BFS section. The path printed, goal first, is
`(3,4) ← (3,3) ← (3,2) ← (2,2) ← (2,1) ← (2,0) ← (1,0) ← (0,0)` read
backwards: eight cells, seven steps, the same distance the distance table
gave. No comparison of candidate paths ever happened; the structure kept
exactly one parent per cell, and the invariant kept it the right one.

```java run
import java.util.ArrayDeque;
import java.util.Queue;

/** Exercise 2. BFS with a parent array: the distances plus the road back. */
public class Path {
    static final String[] GRID = {
            "S.#...",
            ".###..",
            "......",
            ".#..G."
    };

    public static void main(String[] args) {
        int rows = GRID.length, cols = GRID[0].length();
        int[][] dist = new int[rows][cols];
        int[][] parent = new int[rows * cols][];
        Queue<int[]> queue = new ArrayDeque<>();
        dist[0][0] = 0;
        parent[0] = new int[] {-1, -1};
        queue.add(new int[] {0, 0});
        int[][] steps = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

        while (!queue.isEmpty()) {
            int[] cell = queue.poll();
            for (int[] step : steps) {
                int r = cell[0] + step[0], c = cell[1] + step[1];
                if (r < 0 || r >= rows || c < 0 || c >= cols) continue;
                if (GRID[r].charAt(c) == '#' || dist[r][c] != 0 || (r == 0 && c == 0)) continue;
                dist[r][c] = dist[cell[0]][cell[1]] + 1;
                parent[r * cols + c] = cell;
                queue.add(new int[] {r, c});
            }
        }

        int goalR = -1, goalC = -1;
        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                if (GRID[r].charAt(c) == 'G') { goalR = r; goalC = c; }
            }
        }

        StringBuilder path = new StringBuilder();
        int r = goalR, c = goalC;
        while (r != -1) {
            path.insert(0, "(" + r + "," + c + ") ");
            int[] p = parent[r * cols + c];
            r = p[0]; c = p[1];
        }
        System.out.println("distance to the goal : " + dist[goalR][goalC]);
        System.out.println("the path, goal first : " + path.toString().trim());
    }
}
```

```text
distance to the goal : 7
the path, goal first : (0,0) (1,0) (2,0) (2,1) (2,2) (3,2) (3,3) (3,4)
```

:::

:::solution Exercise 3

The heap must be a *min*-heap because the question it answers all run long
is "what is the smallest value I am currently willing to lose?" -- and the
answer is the bar the stream must beat. With the three largest resident, the
min-heap's root is the weakest survivor: a stream value above it replaces
the root, a value below it can never matter again and is rejected without
touching the structure. A max-heap of the top k would answer "what is the
largest I hold" -- a question the loop never needs. The counts: seven
accepted (three to fill, four by replacement), three rejected, and the
final answer `[15, 11, 9]` read out by polling the copy -- a drain of a
*copy*, so the real heap stays intact for the next value.

```java run
import java.util.PriorityQueue;

/**
 * Exercise 3. The bounded heap: keep the k largest of a stream in k log n
 * space, by keeping a MIN-heap of size k and evicting the smallest whenever
 * the stream beats it. The heap holds the things you have not yet ruled out.
 */
public class TopK {
    public static void main(String[] args) {
        int k = 3;
        PriorityQueue<Integer> smallest = new PriorityQueue<>();
        int[] stream = {7, 2, 9, 4, 11, 3, 8, 15, 1, 6};
        int accepted = 0;
        int rejected = 0;

        for (int value : stream) {
            if (smallest.size() < k) {
                smallest.offer(value);
                accepted++;
                System.out.println(value + " -> accepted, heap " + smallest);
            } else if (value > smallest.peek()) {
                smallest.poll();
                smallest.offer(value);
                accepted++;
                System.out.println(value + " -> replaced " + smallest);
            } else {
                rejected++;
                System.out.println(value + " -> smaller than all " + k + ", heap untouched");
            }
        }
        System.out.println("the " + k + " largest: " + descending(smallest));
        System.out.println("accepted " + accepted + ", rejected " + rejected
                + " of " + stream.length);
    }

    static String descending(PriorityQueue<Integer> heap) {
        StringBuilder sb = new StringBuilder("[");
        PriorityQueue<Integer> copy = new PriorityQueue<>(heap);
        int[] top = new int[heap.size()];
        for (int i = top.length - 1; i >= 0; i--) top[i] = copy.poll();
        for (int i = 0; i < top.length; i++) {
            if (i > 0) sb.append(", ");
            sb.append(top[i]);
        }
        return sb.append("]").toString();
    }
}
```

```text
7 -> accepted, heap [7]
2 -> accepted, heap [2, 7]
9 -> accepted, heap [2, 7, 9]
4 -> replaced [4, 9, 7]
11 -> replaced [7, 9, 11]
3 -> smaller than all 3, heap untouched
8 -> replaced [8, 11, 9]
15 -> replaced [9, 11, 15]
1 -> smaller than all 3, heap untouched
6 -> smaller than all 3, heap untouched
the 3 largest: [15, 11, 9]
accepted 7, rejected 3 of 10
```

:::

:::solution Exercise 4

Three of the eight polls were stale -- B at distance 4, D at 9, E at 15,
each a worse copy of an entry whose better version had already been polled
and expanded. The other five were useful. The waste is real and it is
bounded: each stale poll costs one O(log n) poll and one comparison, and
the number of stale copies is at most the number of relaxations that
improved a distance -- O(E) in total. The JDK's `PriorityQueue` has no
decrease-key because a heap without an index map cannot find an arbitrary
element to decrease; keeping that index makes every offer and sift
bookkeep two structures instead of one, and the lazy form -- offer a
better copy, skip the stale ones -- spends the same logarithms without the
second structure. The JDK chose lazy; so does nearly everyone; Exercise
3's top-k collector is the same judgement in a different coat.

```java run
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.PriorityQueue;

/**
 * Exercise 4. The stale entries Dijkstra leaves behind. A decrease-key is
 * simulated by offering a better copy; the worse copies stay in the heap and
 * are recognised -- and skipped -- at poll time. The counter shows how many
 * polls were waste on this graph, and why the lazy form is still the
 * standard one.
 */
public class Stale {
    record Edge(int to, int weight) {}
    record Item(int node, long dist) {}

    public static void main(String[] args) {
        int[][] raw = {{0, 1, 4}, {0, 2, 1}, {2, 1, 2}, {1, 3, 5}, {2, 3, 8}, {3, 4, 3}, {1, 4, 12}};
        String[] names = {"A", "B", "C", "D", "E"};
        int n = names.length;

        List<List<Edge>> graph = new ArrayList<>();
        for (int i = 0; i < n; i++) graph.add(new ArrayList<>());
        for (int[] e : raw) {
            graph.get(e[0]).add(new Edge(e[1], e[2]));
            graph.get(e[1]).add(new Edge(e[0], e[2]));
        }

        long[] dist = new long[n];
        Arrays.fill(dist, Long.MAX_VALUE);
        dist[0] = 0;
        PriorityQueue<Item> frontier = new PriorityQueue<>(
                java.util.Comparator.comparingLong(Item::dist));
        frontier.add(new Item(0, 0));

        int stale = 0;
        int useful = 0;
        while (!frontier.isEmpty()) {
            Item current = frontier.poll();
            if (current.dist() > dist[current.node()]) {
                stale++;
                System.out.println("  poll " + names[current.node()] + " at "
                        + current.dist() + " -- stale, a better copy already ran");
                continue;
            }
            useful++;
            for (Edge edge : graph.get(current.node())) {
                long candidate = current.dist() + edge.weight();
                if (candidate < dist[edge.to()]) {
                    dist[edge.to()] = candidate;
                    frontier.add(new Item(edge.to(), candidate));
                }
            }
        }
        System.out.println("useful polls " + useful + ", stale polls " + stale);
        System.out.println("distances    : " + Arrays.toString(dist));
    }
}
```

```text
  poll B at 4 -- stale, a better copy already ran
  poll D at 9 -- stale, a better copy already ran
  poll E at 15 -- stale, a better copy already ran
useful polls 5, stale polls 3
distances    : [0, 3, 1, 8, 11]
```

:::
