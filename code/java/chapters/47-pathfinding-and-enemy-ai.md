---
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

```java run-files
// ===== Grid.java =====

import java.util.ArrayList;
import java.util.List;
import java.util.Set;

/**
 * A walkable grid. Pathfinding asks one question of a tile -- can something stand on it
 * -- so a boolean grid is enough here, and the smaller thing is the right call. Chapter
 * 46's registry answers this through `solidAt`; this chapter does not need the names.
 */
public final class Grid {
    /** A cell. A record, so it is a value: two cells at the same place are the same cell. */
    public record Cell(int x, int y) {
        @Override
        public String toString() {
            return "(" + x + ", " + y + ")";
        }
    }

    private final int width;
    private final int height;
    private final boolean[] solid;

    private Grid(int width, int height, boolean[] solid) {
        this.width = width;
        this.height = height;
        this.solid = solid;
    }

    public static Grid of(String... rows) {
        int w = rows[0].length();
        for (int y = 0; y < rows.length; y++) {
            if (rows[y].length() != w) {
                throw new IllegalArgumentException(
                        "row " + y + " is " + rows[y].length() + " wide, row 0 is " + w);
            }
        }
        boolean[] cells = new boolean[w * rows.length];
        for (int y = 0; y < rows.length; y++) {
            for (int x = 0; x < w; x++) {
                char c = rows[y].charAt(x);
                cells[y * w + x] = c == '#';
            }
        }
        return new Grid(w, rows.length, cells);
    }

    /** Where the 'S' is, so the sample maps can be written as pictures. */
    public static Cell find(Grid grid, char glyph, String... rows) {
        for (int y = 0; y < rows.length; y++) {
            int x = rows[y].indexOf(glyph);
            if (x >= 0) {
                return new Cell(x, y);
            }
        }
        throw new IllegalArgumentException("no '" + glyph + "' in the map");
    }

    public int width() {
        return width;
    }

    public int height() {
        return height;
    }

    public boolean solidAt(int x, int y) {
        if (x < 0 || y < 0 || x >= width || y >= height) {
            return true;
        }
        return solid[y * width + x];
    }

    public boolean walkable(int x, int y) {
        return !solidAt(x, y);
    }

    /**
     * The four neighbours, always in the same order. The order is part of the output:
     * every search below is deterministic because this list is.
     */
    public List<Cell> neighbours(Cell cell) {
        List<Cell> out = new ArrayList<>(4);
        add(out, cell.x(), cell.y() - 1);
        add(out, cell.x() + 1, cell.y());
        add(out, cell.x(), cell.y() + 1);
        add(out, cell.x() - 1, cell.y());
        return out;
    }

    private void add(List<Cell> out, int x, int y) {
        if (walkable(x, y)) {
            out.add(new Cell(x, y));
        }
    }

    public int walkableCount() {
        int n = 0;
        for (boolean cell : solid) {
            if (!cell) {
                n++;
            }
        }
        return n;
    }

    /** The grid as text, with a set of cells marked. */
    public String render(Set<Cell> marks) {
        StringBuilder out = new StringBuilder();
        for (int y = 0; y < height; y++) {
            for (int x = 0; x < width; x++) {
                if (solidAt(x, y)) {
                    out.append('#');
                } else if (marks.contains(new Cell(x, y))) {
                    out.append('o');
                } else {
                    out.append('.');
                }
            }
            out.append('\n');
        }
        return out.toString();
    }
}

// ===== Pathfinder.java =====

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.Deque;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;
import java.util.Set;

/**
 * Two searches over the same graph, and what each one costs. Breadth-first is correct
 * when every step costs the same and expands in rings. A* is the same search that spends
 * its effort toward the goal -- and the only difference is which cell comes off the
 * frontier next.
 */
public final class Pathfinder {

    /** A search, and what it cost. `polled` counts dequeues; `expanded` counts cells. */
    public record Result(List<Grid.Cell> path, int expanded, int polled, int frontierPeak) {

        public boolean found() {
            return !path.isEmpty();
        }

        /** Steps taken, or -1 when there is no route. */
        public int steps() {
            return path.isEmpty() ? -1 : path.size() - 1;
        }
    }

    public enum Heuristic { ZERO, MANHATTAN, TRIPLED }

    private Pathfinder() {
    }

    /** Breadth-first: mark a cell seen when it is queued. */
    public static Result bfs(Grid grid, Grid.Cell from, Grid.Cell to) {
        return bfs(grid, from, to, true);
    }

    /** The same search, marking a cell seen when it is dequeued instead. */
    public static Result bfsLateMark(Grid grid, Grid.Cell from, Grid.Cell to) {
        return bfs(grid, from, to, false);
    }

    private static Result bfs(Grid grid, Grid.Cell from, Grid.Cell to, boolean markOnQueue) {
        Deque<Grid.Cell> queue = new ArrayDeque<>();
        Set<Grid.Cell> seen = new HashSet<>();
        Map<Grid.Cell, Grid.Cell> parent = new HashMap<>();
        queue.add(from);
        if (markOnQueue) {
            seen.add(from);
        }
        int expanded = 0;
        int polled = 0;
        int peak = 0;
        while (!queue.isEmpty()) {
            peak = Math.max(peak, queue.size());
            Grid.Cell cell = queue.poll();
            polled++;
            if (!markOnQueue && !seen.add(cell)) {
                continue;
            }
            expanded++;
            if (cell.equals(to)) {
                return new Result(reconstruct(parent, from, to), expanded, polled, peak);
            }
            for (Grid.Cell next : grid.neighbours(cell)) {
                if (markOnQueue) {
                    if (seen.add(next)) {
                        parent.put(next, cell);
                        queue.add(next);
                    }
                } else if (!seen.contains(next)) {
                    // Queue it even if somebody else already did: the duplicate costs a
                    // slot, and the first enqueue still wins the parent.
                    parent.putIfAbsent(next, cell);
                    queue.add(next);
                }
            }
        }
        return new Result(List.of(), expanded, polled, peak);
    }

    public static Result astar(Grid grid, Grid.Cell from, Grid.Cell to, Heuristic heuristic) {
        record Node(Grid.Cell cell, int g, int f) {
        }

        // A total order on the keys. Without the last three comparisons the path depends
        // on the order cells happened to be inserted, which is a bug you cannot see.
        Comparator<Node> byCost = Comparator.comparingInt(Node::f)
                .thenComparingInt(Node::g)
                .thenComparingInt(node -> node.cell().y())
                .thenComparingInt(node -> node.cell().x());

        PriorityQueue<Node> open = new PriorityQueue<>(byCost);
        Map<Grid.Cell, Integer> best = new HashMap<>();
        Map<Grid.Cell, Grid.Cell> parent = new HashMap<>();
        open.add(new Node(from, 0, estimate(from, to, heuristic)));
        best.put(from, 0);
        int expanded = 0;
        int polled = 0;
        int peak = 0;
        while (!open.isEmpty()) {
            peak = Math.max(peak, open.size());
            Node node = open.poll();
            polled++;
            Integer known = best.get(node.cell());
            if (known != null && node.g() > known) {
                continue;
            }
            expanded++;
            if (node.cell().equals(to)) {
                return new Result(reconstruct(parent, from, to), expanded, polled, peak);
            }
            for (Grid.Cell next : grid.neighbours(node.cell())) {
                int g = node.g() + 1;
                Integer previous = best.get(next);
                if (previous == null || g < previous) {
                    best.put(next, g);
                    parent.put(next, node.cell());
                    open.add(new Node(next, g, g + estimate(next, to, heuristic)));
                }
            }
        }
        return new Result(List.of(), expanded, polled, peak);
    }

    static int estimate(Grid.Cell a, Grid.Cell b, Heuristic heuristic) {
        int manhattan = Math.abs(a.x() - b.x()) + Math.abs(a.y() - b.y());
        return switch (heuristic) {
            case ZERO -> 0;
            case MANHATTAN -> manhattan;
            case TRIPLED -> 3 * manhattan;
        };
    }

    private static List<Grid.Cell> reconstruct(Map<Grid.Cell, Grid.Cell> parent,
            Grid.Cell from, Grid.Cell to) {
        List<Grid.Cell> path = new ArrayList<>();
        Grid.Cell cell = to;
        while (!cell.equals(from)) {
            path.add(cell);
            cell = parent.get(cell);
            if (cell == null) {
                return List.of();
            }
        }
        path.add(from);
        Collections.reverse(path);
        return List.copyOf(path);
    }

    /** The waypoints, with the straight runs collapsed to their ends. */
    public static List<Grid.Cell> smooth(List<Grid.Cell> path) {
        if (path.size() < 3) {
            return path;
        }
        List<Grid.Cell> out = new ArrayList<>();
        out.add(path.get(0));
        for (int i = 1; i < path.size() - 1; i++) {
            Grid.Cell before = path.get(i - 1);
            Grid.Cell here = path.get(i);
            Grid.Cell after = path.get(i + 1);
            boolean straight = (before.x() == here.x() && here.x() == after.x())
                    || (before.y() == here.y() && here.y() == after.y());
            if (!straight) {
                out.add(here);
            }
        }
        out.add(path.get(path.size() - 1));
        return List.copyOf(out);
    }
}

// ===== Runner.java =====

import java.util.HashSet;

public class Runner {
    static final String[] MAP = {
        "##############",
        "#S......#....#",
        "#.##########.#",
        "#............#",
        "#.##########.#",
        "#...........T#",
        "##############",
    };

    public static void main(String[] args) {
        Grid grid = Grid.of(MAP);
        Grid.Cell from = Grid.find(grid, 'S', MAP);
        Grid.Cell to = Grid.find(grid, 'T', MAP);

        System.out.println("map       : " + grid.width() + "x" + grid.height()
                + ", " + grid.walkableCount() + " walkable cells");
        System.out.println("from      : " + from + "   to " + to);
        System.out.println();

        Pathfinder.Result bfs = Pathfinder.bfs(grid, from, to);
        System.out.println("--- breadth-first ---");
        System.out.println("steps     : " + bfs.steps());
        System.out.println("expanded  : " + bfs.expanded() + " cells, " + bfs.polled()
                + " dequeues, peak frontier " + bfs.frontierPeak());
        System.out.println("waypoints : " + Pathfinder.smooth(bfs.path()));
        System.out.println();

        System.out.println("--- A*, by heuristic ---");
        for (Pathfinder.Heuristic heuristic : Pathfinder.Heuristic.values()) {
            Pathfinder.Result r = Pathfinder.astar(grid, from, to, heuristic);
            System.out.printf("%-10s steps %-3d expanded %-4d peak frontier %d%n",
                    heuristic, r.steps(), r.expanded(), r.frontierPeak());
        }
        System.out.println();

        System.out.println("--- the route ---");
        System.out.print(grid.render(new HashSet<>(bfs.path())));
    }
}
```

```text
map       : 14x7, 39 walkable cells
from      : (1, 1)   to (12, 5)

--- breadth-first ---
steps     : 15
expanded  : 36 cells, 36 dequeues, peak frontier 3
waypoints : [(1, 1), (1, 3), (12, 3), (12, 5)]

--- A*, by heuristic ---
ZERO       steps 15  expanded 36   peak frontier 3
MANHATTAN  steps 15  expanded 34   peak frontier 3
TRIPLED    steps 15  expanded 22   peak frontier 3

--- the route ---
##############
#o......#....#
#o##########.#
#oooooooooooo#
#.##########o#
#...........o#
##############
```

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

```sh run-project
cat > Graph.java <<'EOF'
public class Graph {
    public static void main(String[] args) {
        Grid grid = Grid.of(Runner.MAP);
        int total = grid.width() * grid.height();
        System.out.println("size       : " + grid.width() + "x" + grid.height() + " = " + total + " cells");
        System.out.println("walkable   : " + grid.walkableCount());
        System.out.println("solid      : " + (total - grid.walkableCount()));
        System.out.println();
        System.out.println("--- the neighbours of a few cells ---");
        show(grid, new Grid.Cell(1, 1));
        show(grid, new Grid.Cell(1, 3));
        show(grid, new Grid.Cell(12, 5));
        show(grid, new Grid.Cell(0, 0));
        System.out.println();
        int max = 0;
        Grid.Cell busiest = new Grid.Cell(0, 0);
        for (int y = 0; y < grid.height(); y++) {
            for (int x = 0; x < grid.width(); x++) {
                if (!grid.walkable(x, y)) {
                    continue;
                }
                int n = grid.neighbours(new Grid.Cell(x, y)).size();
                if (n > max) {
                    max = n;
                    busiest = new Grid.Cell(x, y);
                }
            }
        }
        System.out.println("the busiest cell is " + busiest + " with " + max + " neighbours");
        System.out.println("every cell in this map is a corridor: four is possible and never reached");
    }

    static void show(Grid grid, Grid.Cell cell) {
        System.out.println("  " + cell + " walkable " + grid.walkable(cell.x(), cell.y())
                + ", neighbours " + grid.neighbours(cell).size()
                + " " + grid.neighbours(cell));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Graph.java
java -cp out Graph
```

```text
size       : 14x7 = 98 cells
walkable   : 39
solid      : 59

--- the neighbours of a few cells ---
  (1, 1) walkable true, neighbours 2 [(2, 1), (1, 2)]
  (1, 3) walkable true, neighbours 3 [(1, 2), (2, 3), (1, 4)]
  (12, 5) walkable true, neighbours 2 [(12, 4), (11, 5)]
  (0, 0) walkable false, neighbours 0 []

the busiest cell is (1, 3) with 3 neighbours
every cell in this map is a corridor: four is possible and never reached
```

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

```sh run-project
cat > Bfs.java <<'EOF'
import java.util.HashSet;

public class Bfs {
    public static void main(String[] args) {
        Grid grid = Grid.of(Runner.MAP);
        Grid.Cell from = Grid.find(grid, 'S', Runner.MAP);
        Grid.Cell to = Grid.find(grid, 'T', Runner.MAP);

        Pathfinder.Result bfs = Pathfinder.bfs(grid, from, to);
        System.out.println("steps         : " + bfs.steps());
        System.out.println("cells in path : " + bfs.path().size());
        System.out.println("expanded      : " + bfs.expanded() + " of " + grid.walkableCount()
                + " walkable cells");
        System.out.println("dequeues      : " + bfs.polled());
        System.out.println("peak frontier : " + bfs.frontierPeak());
        System.out.println();
        System.out.println("first four    : " + bfs.path().subList(0, 4));
        System.out.println("last four     : "
                + bfs.path().subList(bfs.path().size() - 4, bfs.path().size()));
        System.out.println();
        System.out.println("--- the route ---");
        System.out.print(grid.render(new HashSet<>(bfs.path())));
        System.out.println();
        System.out.println("--- the same route, as waypoints ---");
        System.out.println(Pathfinder.smooth(bfs.path()));
        System.out.println("16 cells became 4 waypoints, and the two runs between them are straight");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Bfs.java
java -cp out Bfs
```

```text
steps         : 15
cells in path : 16
expanded      : 36 of 39 walkable cells
dequeues      : 36
peak frontier : 3

first four    : [(1, 1), (1, 2), (1, 3), (2, 3)]
last four     : [(11, 3), (12, 3), (12, 4), (12, 5)]

--- the route ---
##############
#o......#....#
#o##########.#
#oooooooooooo#
#.##########o#
#...........o#
##############

--- the same route, as waypoints ---
[(1, 1), (1, 3), (12, 3), (12, 5)]
16 cells became 4 waypoints, and the two runs between them are straight
```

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

```sh run-project
cat > Late.java <<'EOF'
public class Late {
    static final String[] ROOM = {
        "############",
        "#S.........#",
        "#..........#",
        "#..........#",
        "#..........#",
        "#.........T#",
        "############",
    };

    public static void main(String[] args) {
        Grid grid = Grid.of(ROOM);
        Grid.Cell from = Grid.find(grid, 'S', ROOM);
        Grid.Cell to = Grid.find(grid, 'T', ROOM);

        Pathfinder.Result early = Pathfinder.bfs(grid, from, to);
        Pathfinder.Result late = Pathfinder.bfsLateMark(grid, from, to);

        System.out.println("an open room: " + grid.walkableCount() + " walkable cells, "
                + from + " to " + to);
        System.out.println();
        System.out.println("                 expanded  dequeues  peak frontier  steps");
        row("mark on enqueue", early);
        row("mark on dequeue", late);
        System.out.println();
        System.out.println("same steps  : " + (early.steps() == late.steps())
                + "  (" + early.steps() + " both ways)");
        System.out.println("same path   : " + early.path().equals(late.path()));
        System.out.println("extra polls : " + (late.polled() - early.polled())
                + " for the same " + early.expanded() + " cells");
        System.out.println();
        System.out.println("the late version queued the same cell from several directions,");
        System.out.println("and every duplicate cost a slot and a dequeue to discover.");
    }

    static void row(String label, Pathfinder.Result r) {
        System.out.printf("%-16s %-9d %-9d %-14d %d%n",
                label, r.expanded(), r.polled(), r.frontierPeak(), r.steps());
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Late.java
java -cp out Late
```

```text
an open room: 50 walkable cells, (1, 1) to (10, 5)

                 expanded  dequeues  peak frontier  steps
mark on enqueue  50        50        6              13
mark on dequeue  50        85        11             13

same steps  : true  (13 both ways)
same path   : true
extra polls : 35 for the same 50 cells

the late version queued the same cell from several directions,
and every duplicate cost a slot and a dequeue to discover.
```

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

```sh run-project
cat > Astar.java <<'EOF'
public class Astar {
    static final String[] ROOM = {
        "############",
        "#S.........#",
        "#..........#",
        "#..........#",
        "#..........#",
        "#.........T#",
        "############",
    };

    public static void main(String[] args) {
        table("the maze: 39 walkable cells, the route bends twice", Runner.MAP);
        System.out.println();
        table("an open room: 50 walkable cells, nothing in the way", ROOM);
    }

    static void table(String label, String[] rows) {
        Grid grid = Grid.of(rows);
        Grid.Cell from = Grid.find(grid, 'S', rows);
        Grid.Cell to = Grid.find(grid, 'T', rows);
        System.out.println("--- " + label + " ---");
        System.out.printf("%-11s %-7s %-9s %-9s %s%n",
                "heuristic", "steps", "expanded", "dequeues", "peak frontier");
        for (Pathfinder.Heuristic h : Pathfinder.Heuristic.values()) {
            Pathfinder.Result r = Pathfinder.astar(grid, from, to, h);
            System.out.printf("%-11s %-7d %-9d %-9d %d%n",
                    h, r.steps(), r.expanded(), r.polled(), r.frontierPeak());
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Astar.java
java -cp out Astar
```

```text
--- the maze: 39 walkable cells, the route bends twice ---
heuristic   steps   expanded  dequeues  peak frontier
ZERO        15      36        36        3
MANHATTAN   15      34        34        3
TRIPLED     15      22        22        3

--- an open room: 50 walkable cells, nothing in the way ---
heuristic   steps   expanded  dequeues  peak frontier
ZERO        13      50        50        6
MANHATTAN   13      50        50        6
TRIPLED     13      14        14        12
```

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

```sh run-project
cat > Admissible.java <<'EOF'
public class Admissible {
    public static void main(String[] args) {
        Grid grid = Grid.of(Runner.MAP);
        Grid.Cell from = Grid.find(grid, 'S', Runner.MAP);
        Grid.Cell to = Grid.find(grid, 'T', Runner.MAP);

        int truth = Pathfinder.bfs(grid, from, to).steps();
        System.out.println("the cheapest route costs " + truth
                + " steps, and breadth-first is how we know");
        System.out.println();
        System.out.println("the guess at the start, against the truth:");
        System.out.println();
        System.out.printf("  %-11s %-10s %-13s %-11s %s%n",
                "heuristic", "h(start)", "h <= " + truth, "admissible", "A* steps");
        for (Pathfinder.Heuristic h : Pathfinder.Heuristic.values()) {
            int guess = Pathfinder.estimate(from, to, h);
            Pathfinder.Result r = Pathfinder.astar(grid, from, to, h);
            System.out.printf("  %-11s %-10d %-13s %-11s %d%n",
                    h, guess, guess <= truth, guess <= truth ? "yes" : "NO", r.steps());
        }
        System.out.println();
        System.out.println("TRIPLED guesses 45 steps for a route that costs 15, so it is not");
        System.out.println("admissible -- and it still returned the cheapest route here.");
        System.out.println("That is the trap: the guarantee is gone on every map, and the");
        System.out.println("wrong answer only appears on some of them.");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Admissible.java
java -cp out Admissible
```

```text
the cheapest route costs 15 steps, and breadth-first is how we know

the guess at the start, against the truth:

  heuristic   h(start)   h <= 15       admissible  A* steps
  ZERO        0          true          yes         15
  MANHATTAN   15         true          yes         15
  TRIPLED     45         false         NO          15

TRIPLED guesses 45 steps for a route that costs 15, so it is not
admissible -- and it still returned the cheapest route here.
That is the trap: the guarantee is gone on every map, and the
wrong answer only appears on some of them.
```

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

```java bad
import java.util.List;

public class Equality {
    record Cell(int x, int y) {
    }

    static List<Cell> neighbours(Cell cell) {
        return List.of(new Cell(cell.x() + 1, cell.y()), new Cell(cell.x() - 1, cell.y()));
    }

    /** True when `to` is one of the neighbours of `from`. */
    static boolean adjacent(Cell from, Cell to) {
        return neighbours(from) == to;
    }
}
```

```text
error: incomparable types: List<Cell> and Cell
```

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

```sh run-project
cat > Unreachable.java <<'EOF'
public class Unreachable {
    static final String[] SEALED = {
        "#########",
        "#S......#",
        "#########",
        "#...#...#",
        "#...#.T.#",
        "#########",
    };

    public static void main(String[] args) {
        Grid grid = Grid.of(SEALED);
        Grid.Cell from = Grid.find(grid, 'S', SEALED);
        Grid.Cell to = Grid.find(grid, 'T', SEALED);
        Pathfinder.Result route = Pathfinder.astar(grid, from, to,
                Pathfinder.Heuristic.MANHATTAN);

        System.out.println("from      : " + from + "   to " + to);
        System.out.println("found     : " + route.found());
        System.out.println("steps     : " + route.steps());
        System.out.println("expanded  : " + route.expanded() + " of "
                + grid.walkableCount() + " walkable cells");
        System.out.println("the search exhausted everything it could reach and stopped.");
        System.out.println("7 of 19 is a proof about the level, not a failure of the search.");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Unreachable.java
java -cp out Unreachable
```

```text
from      : (1, 1)   to (6, 4)
found     : false
steps     : -1
expanded  : 7 of 19 walkable cells
the search exhausted everything it could reach and stopped.
7 of 19 is a proof about the level, not a failure of the search.
```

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

```sh run-project
cat > State.java <<'EOF'
import java.util.List;

public class State {
    /** Where the player is: four stops, held for ten frames each. */
    static final List<Grid.Cell> STOPS = List.of(
            new Grid.Cell(1, 1),
            new Grid.Cell(1, 3),
            new Grid.Cell(7, 3),
            new Grid.Cell(12, 3));
    static final int FRAMES_PER_STOP = 10;
    static final int FRAMES = STOPS.size() * FRAMES_PER_STOP;

    enum Policy { EVERY_FRAME, TARGET_MOVED }

    public static void main(String[] args) {
        Grid grid = Grid.of(Runner.MAP);
        Grid.Cell spawn = new Grid.Cell(12, 1);
        System.out.println("the player stands still for " + FRAMES_PER_STOP
                + " frames at a time, " + STOPS.size() + " stops, " + FRAMES + " frames");
        System.out.println("the enemy starts at " + spawn + " and walks one cell per frame");
        System.out.println();
        System.out.printf("%-14s %-7s %-10s %-7s %s%n",
                "policy", "paths", "expanded", "moved", "enemy ends at");
        for (Policy policy : Policy.values()) {
            run(grid, spawn, policy);
        }
        System.out.println();
        System.out.println("the player changed cell three times, so four searches did the");
        System.out.println("work of forty -- and the enemy walked the same route either way.");
    }

    static void run(Grid grid, Grid.Cell spawn, Policy policy) {
        Grid.Cell enemy = spawn;
        List<Grid.Cell> path = List.of();
        Grid.Cell lastTarget = null;
        int paths = 0;
        int expanded = 0;
        int moved = 0;
        for (int frame = 0; frame < FRAMES; frame++) {
            Grid.Cell target = STOPS.get(frame / FRAMES_PER_STOP);
            if (policy == Policy.EVERY_FRAME || !target.equals(lastTarget)) {
                Pathfinder.Result result = Pathfinder.astar(grid, enemy, target,
                        Pathfinder.Heuristic.MANHATTAN);
                path = result.path();
                expanded += result.expanded();
                paths++;
                lastTarget = target;
            }
            if (path.size() > 1) {
                enemy = path.get(1);
                path = path.subList(1, path.size());
                moved++;
            }
        }
        System.out.printf("%-14s %-7d %-10d %-7d %s%n",
                policy == Policy.EVERY_FRAME ? "every frame" : "target moved",
                paths, expanded, moved, enemy);
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out State.java
java -cp out State
```

```text
the player stands still for 10 frames at a time, 4 stops, 40 frames
the enemy starts at (12, 1) and walks one cell per frame

policy         paths   expanded   moved   enemy ends at
every frame    40      199        24      (12, 3)
target moved   4       36         24      (12, 3)

the player changed cell three times, so four searches did the
work of forty -- and the enemy walked the same route either way.
```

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

```sh run-project
cat > Scenario.java <<'EOF'
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;

public class Scenario {
    static final String[] ROOM = {
        "############",
        "#S.........#",
        "#..........#",
        "#..........#",
        "#..........#",
        "#.........T#",
        "############",
    };

    /** The two orders a person writes when they think the order is a detail. */
    enum Order {
        NESW(new int[] {0, 1, 0, -1}, new int[] {-1, 0, 1, 0}),
        ESWN(new int[] {1, 0, -1, 0}, new int[] {0, 1, 0, -1});

        final int[] dx;
        final int[] dy;

        Order(int[] dx, int[] dy) {
            this.dx = dx;
            this.dy = dy;
        }
    }

    static List<Grid.Cell> neighbours(Grid grid, Grid.Cell cell, Order order) {
        List<Grid.Cell> out = new ArrayList<>(4);
        for (int i = 0; i < 4; i++) {
            int x = cell.x() + order.dx[i];
            int y = cell.y() + order.dy[i];
            if (grid.walkable(x, y)) {
                out.add(new Grid.Cell(x, y));
            }
        }
        return out;
    }

    static int h(Grid.Cell a, Grid.Cell b) {
        return Math.abs(a.x() - b.x()) + Math.abs(a.y() - b.y());
    }

    /** A*, with the comparator and the neighbour order both pluggable. */
    static List<Grid.Cell> search(Grid grid, Grid.Cell from, Grid.Cell to,
            Order order, boolean totalOrder) {
        record Node(Grid.Cell cell, int g, int f) {
        }
        Comparator<Node> byCost = totalOrder
                ? Comparator.comparingInt(Node::f)
                        .thenComparingInt(Node::g)
                        .thenComparingInt(node -> node.cell().y())
                        .thenComparingInt(node -> node.cell().x())
                : Comparator.comparingInt(Node::f);

        PriorityQueue<Node> open = new PriorityQueue<>(byCost);
        Map<Grid.Cell, Integer> best = new HashMap<>();
        Map<Grid.Cell, Grid.Cell> parent = new HashMap<>();
        open.add(new Node(from, 0, h(from, to)));
        best.put(from, 0);
        while (!open.isEmpty()) {
            Node node = open.poll();
            Integer known = best.get(node.cell());
            if (known != null && node.g() > known) {
                continue;
            }
            if (node.cell().equals(to)) {
                List<Grid.Cell> path = new ArrayList<>();
                Grid.Cell cell = to;
                while (!cell.equals(from)) {
                    path.add(cell);
                    cell = parent.get(cell);
                }
                path.add(from);
                Collections.reverse(path);
                return path;
            }
            for (Grid.Cell next : neighbours(grid, node.cell(), order)) {
                int g = node.g() + 1;
                Integer previous = best.get(next);
                if (previous == null || g < previous) {
                    best.put(next, g);
                    parent.put(next, node.cell());
                    open.add(new Node(next, g, g + h(next, to)));
                }
            }
        }
        return List.of();
    }

    public static void main(String[] args) {
        Grid grid = Grid.of(ROOM);
        Grid.Cell from = Grid.find(grid, 'S', ROOM);
        Grid.Cell to = Grid.find(grid, 'T', ROOM);

        System.out.println("one map, one algorithm, two neighbour orders:");
        System.out.println();
        round(grid, from, to, false);
        System.out.println();
        round(grid, from, to, true);
    }

    static void round(Grid grid, Grid.Cell from, Grid.Cell to, boolean totalOrder) {
        System.out.println(totalOrder
                ? "--- the comparator that is a total order ---"
                : "--- the comparator on f alone ---");
        Map<String, List<Grid.Cell>> routes = new HashMap<>();
        for (Order order : Order.values()) {
            List<Grid.Cell> path = search(grid, from, to, order, totalOrder);
            routes.put(order.name(), path);
            System.out.println("  " + order + "   steps " + (path.size() - 1)
                    + "   waypoints " + Pathfinder.smooth(path).size()
                    + "   " + Pathfinder.smooth(path));
        }
        List<Grid.Cell> a = routes.get("NESW");
        List<Grid.Cell> b = routes.get("ESWN");
        System.out.println("  same route? " + a.equals(b));
        if (!a.equals(b)) {
            System.out.println();
            for (Order order : Order.values()) {
                System.out.println("  " + order + " walked:");
                for (String row : grid.render(new HashSet<>(routes.get(order.name()))).split("\n")) {
                    System.out.println("    " + row);
                }
            }
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Scenario.java
java -cp out Scenario
```

```text
one map, one algorithm, two neighbour orders:

--- the comparator on f alone ---
  NESW   steps 13   waypoints 4   [(1, 1), (2, 1), (2, 5), (10, 5)]
  ESWN   steps 13   waypoints 6   [(1, 1), (2, 1), (2, 4), (8, 4), (8, 5), (10, 5)]
  same route? false

  NESW walked:
    ############
    #oo........#
    #.o........#
    #.o........#
    #.o........#
    #.ooooooooo#
    ############
  ESWN walked:
    ############
    #oo........#
    #.o........#
    #.o........#
    #.ooooooo..#
    #.......ooo#
    ############

--- the comparator that is a total order ---
  NESW   steps 13   waypoints 3   [(1, 1), (10, 1), (10, 5)]
  ESWN   steps 13   waypoints 3   [(1, 1), (10, 1), (10, 5)]
  same route? true
```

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
```sh run-project
cat > Sol1.java <<'EOF'
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

public class Sol1 {
    static final String[] ROOM = {
        "############",
        "#S.........#",
        "#..........#",
        "#..........#",
        "#..........#",
        "#.........T#",
        "############",
    };

    /** Four neighbours, as the chapter's Grid has it. */
    static List<Grid.Cell> four(Grid grid, Grid.Cell cell) {
        List<Grid.Cell> out = new ArrayList<>(4);
        add(grid, out, cell.x(), cell.y() - 1);
        add(grid, out, cell.x() + 1, cell.y());
        add(grid, out, cell.x(), cell.y() + 1);
        add(grid, out, cell.x() - 1, cell.y());
        return out;
    }

    /**
     * Eight neighbours, with the corner rule: a diagonal step is refused when both
     * cells it passes between are solid, or the enemy walks through a wall corner.
     */
    static List<Grid.Cell> eight(Grid grid, Grid.Cell cell) {
        List<Grid.Cell> out = new ArrayList<>(8);
        for (int dy = -1; dy <= 1; dy++) {
            for (int dx = -1; dx <= 1; dx++) {
                if (dx == 0 && dy == 0) {
                    continue;
                }
                if (dx != 0 && dy != 0
                        && !(grid.walkable(cell.x() + dx, cell.y())
                                && grid.walkable(cell.x(), cell.y() + dy))) {
                    continue;
                }
                add(grid, out, cell.x() + dx, cell.y() + dy);
            }
        }
        return out;
    }

    static void add(Grid grid, List<Grid.Cell> out, int x, int y) {
        if (grid.walkable(x, y)) {
            out.add(new Grid.Cell(x, y));
        }
    }

    static int bfs(Grid grid, Grid.Cell from, Grid.Cell to, boolean diagonal) {
        Deque<Grid.Cell> queue = new ArrayDeque<>();
        Set<Grid.Cell> seen = new HashSet<>();
        Map<Grid.Cell, Integer> distance = new HashMap<>();
        queue.add(from);
        seen.add(from);
        distance.put(from, 0);
        while (!queue.isEmpty()) {
            Grid.Cell cell = queue.poll();
            if (cell.equals(to)) {
                return distance.get(cell);
            }
            for (Grid.Cell next : diagonal ? eight(grid, cell) : four(grid, cell)) {
                if (seen.add(next)) {
                    distance.put(next, distance.get(cell) + 1);
                    queue.add(next);
                }
            }
        }
        return -1;
    }

    public static void main(String[] args) {
        report("an open room", ROOM);
        System.out.println();
        report("the maze, whose corridors are one cell wide", Runner.MAP);
    }

    static void report(String label, String[] rows) {
        Grid grid = Grid.of(rows);
        Grid.Cell from = Grid.find(grid, 'S', rows);
        Grid.Cell to = Grid.find(grid, 'T', rows);
        int dx = Math.abs(from.x() - to.x());
        int dy = Math.abs(from.y() - to.y());
        int straight = bfs(grid, from, to, false);
        int diagonal = bfs(grid, from, to, true);

        System.out.println("--- " + label + " ---");
        System.out.println("  four-way   : " + straight + " steps");
        System.out.println("  eight-way  : " + diagonal + " steps");
        System.out.println("  manhattan  : " + (dx + dy) + "   chebyshev: " + Math.max(dx, dy));
        System.out.println("  is manhattan <= " + diagonal + "? " + ((dx + dy) <= diagonal));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sol1.java
java -cp out Sol1
```

```text
--- an open room ---
  four-way   : 13 steps
  eight-way  : 9 steps
  manhattan  : 13   chebyshev: 9
  is manhattan <= 9? false

--- the maze, whose corridors are one cell wide ---
  four-way   : 15 steps
  eight-way  : 15 steps
  manhattan  : 15   chebyshev: 11
  is manhattan <= 15? true
```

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
```sh run-project
cat > Sol2.java <<'EOF'
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.Deque;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;
import java.util.Set;

public class Sol2 {
    static final int W = 25;
    static final int H = 15;
    static final Set<Grid.Cell> MUD = new HashSet<>();

    /** A wall down the middle with one mud gate in it, and the long way round. */
    static String[] rows() {
        char[][] g = new char[H][W];
        for (int y = 0; y < H; y++) {
            for (int x = 0; x < W; x++) {
                boolean edge = x == 0 || y == 0 || x == W - 1 || y == H - 1;
                g[y][x] = edge ? '#' : '.';
            }
        }
        for (int y = 1; y <= 12; y++) {
            g[y][8] = '#';
        }
        g[8][8] = '~';
        g[1][1] = 'S';
        g[12][22] = 'T';
        String[] out = new String[H];
        for (int y = 0; y < H; y++) {
            out[y] = new String(g[y]);
            for (int x = 0; x < W; x++) {
                if (g[y][x] == '~') {
                    MUD.add(new Grid.Cell(x, y));
                }
            }
        }
        return out;
    }

    /** The cost of stepping onto a cell. The start is never entered, so never charged. */
    static int costOf(Grid.Cell cell) {
        return MUD.contains(cell) ? 5 : 1;
    }

    static List<Grid.Cell> bfs(Grid grid, Grid.Cell from, Grid.Cell to) {
        Deque<Grid.Cell> queue = new ArrayDeque<>();
        Set<Grid.Cell> seen = new HashSet<>();
        Map<Grid.Cell, Grid.Cell> parent = new HashMap<>();
        queue.add(from);
        seen.add(from);
        while (!queue.isEmpty()) {
            Grid.Cell cell = queue.poll();
            if (cell.equals(to)) {
                return walk(parent, from, to);
            }
            for (Grid.Cell next : grid.neighbours(cell)) {
                if (seen.add(next)) {
                    parent.put(next, cell);
                    queue.add(next);
                }
            }
        }
        return List.of();
    }

    /** Uniform-cost search: the frontier is ordered by g alone, so cost is the objective. */
    static List<Grid.Cell> dijkstra(Grid grid, Grid.Cell from, Grid.Cell to) {
        record Node(Grid.Cell cell, int g) {
        }
        PriorityQueue<Node> open = new PriorityQueue<>(
                Comparator.comparingInt(Node::g)
                        .thenComparingInt(node -> node.cell().y())
                        .thenComparingInt(node -> node.cell().x()));
        Map<Grid.Cell, Integer> best = new HashMap<>();
        Map<Grid.Cell, Grid.Cell> parent = new HashMap<>();
        open.add(new Node(from, 0));
        best.put(from, 0);
        while (!open.isEmpty()) {
            Node node = open.poll();
            Integer known = best.get(node.cell());
            if (known != null && node.g() > known) {
                continue;
            }
            if (node.cell().equals(to)) {
                return walk(parent, from, to);
            }
            for (Grid.Cell next : grid.neighbours(node.cell())) {
                int g = node.g() + costOf(next);
                Integer previous = best.get(next);
                if (previous == null || g < previous) {
                    best.put(next, g);
                    parent.put(next, node.cell());
                    open.add(new Node(next, g));
                }
            }
        }
        return List.of();
    }

    static List<Grid.Cell> walk(Map<Grid.Cell, Grid.Cell> parent, Grid.Cell from, Grid.Cell to) {
        List<Grid.Cell> path = new ArrayList<>();
        Grid.Cell cell = to;
        while (!cell.equals(from)) {
            path.add(cell);
            cell = parent.get(cell);
        }
        path.add(from);
        Collections.reverse(path);
        return path;
    }

    static int price(List<Grid.Cell> path) {
        int total = 0;
        for (int i = 1; i < path.size(); i++) {
            total += costOf(path.get(i));
        }
        return total;
    }

    public static void main(String[] args) {
        String[] rows = rows();
        Grid grid = Grid.of(rows);
        Grid.Cell from = Grid.find(grid, 'S', rows);
        Grid.Cell to = Grid.find(grid, 'T', rows);

        System.out.println("a wall down the middle with one mud gate in it, and a long");
        System.out.println("way round the bottom: " + from + " to " + to + ".");
        System.out.println("mud costs 5 to enter, everything else costs 1.");
        System.out.println();
        System.out.printf("  %-22s %-7s %-7s %s%n", "search", "steps", "cost", "through the gate");
        report("breadth-first (steps)", bfs(grid, from, to));
        report("uniform-cost (cost)", dijkstra(grid, from, to));
        System.out.println();
        System.out.println("Breadth-first is right about steps and wrong about the game:");
        System.out.println("the cheap route is two steps longer, and a search that counts");
        System.out.println("steps cannot see the difference.");
    }

    static void report(String label, List<Grid.Cell> path) {
        System.out.printf("  %-22s %-7d %-7d %s%n",
                label, path.size() - 1, price(path),
                path.contains(new Grid.Cell(8, 8)) ? "yes" : "no");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sol2.java
java -cp out Sol2
```

```text
a wall down the middle with one mud gate in it, and a long
way round the bottom: (1, 1) to (22, 12).
mud costs 5 to enter, everything else costs 1.

  search                 steps   cost    through the gate
  breadth-first (steps)  32      36      yes
  uniform-cost (cost)    34      34      no

Breadth-first is right about steps and wrong about the game:
the cheap route is two steps longer, and a search that counts
steps cannot see the difference.
```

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
```sh run-project
cat > Sol3.java <<'EOF'
import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashSet;
import java.util.Set;

public class Sol3 {
    static final String[] SEALED = {
        "#########",
        "#S......#",
        "#########",
        "#...#...#",
        "#...#.T.#",
        "#########",
    };

    /** Everything you can walk to from here, counting the start. */
    static Set<Grid.Cell> reachable(Grid grid, Grid.Cell from) {
        Deque<Grid.Cell> queue = new ArrayDeque<>();
        Set<Grid.Cell> seen = new HashSet<>();
        queue.add(from);
        seen.add(from);
        while (!queue.isEmpty()) {
            for (Grid.Cell next : grid.neighbours(queue.poll())) {
                if (seen.add(next)) {
                    queue.add(next);
                }
            }
        }
        return seen;
    }

    public static void main(String[] args) {
        report("the sealed map", SEALED);
        System.out.println();
        report("the maze", Runner.MAP);
    }

    static void report(String label, String[] rows) {
        Grid grid = Grid.of(rows);
        Grid.Cell from = Grid.find(grid, 'S', rows);
        Set<Grid.Cell> seen = reachable(grid, from);
        System.out.println("--- " + label + " ---");
        System.out.println("  walkable  : " + grid.walkableCount());
        System.out.println("  reachable : " + seen.size());
        System.out.println("  stranded  : " + (grid.walkableCount() - seen.size()));
        if (seen.size() < grid.walkableCount()) {
            System.out.println("  " + (grid.walkableCount() - seen.size())
                    + " cells are drawn, walkable, and impossible to enter");
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sol3.java
java -cp out Sol3
```

```text
--- the sealed map ---
  walkable  : 19
  reachable : 7
  stranded  : 12
  12 cells are drawn, walkable, and impossible to enter

--- the maze ---
  walkable  : 39
  reachable : 39
  stranded  : 0
```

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
```sh run-project
cat > Sol4.java <<'EOF'
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;

public class Sol4 {
    static final String[] ROOM = {
        "############",
        "#S.........#",
        "#..........#",
        "#..........#",
        "#..........#",
        "#.........T#",
        "############",
    };

    static int h(Grid.Cell a, Grid.Cell b) {
        return Math.abs(a.x() - b.x()) + Math.abs(a.y() - b.y());
    }

    /**
     * Greedy best-first: the frontier is ordered by the guess alone. `g` is still
     * carried, because the route has to be reconstructed from something.
     */
    static int[] greedy(Grid grid, Grid.Cell from, Grid.Cell to) {
        record Node(Grid.Cell cell, int g, int h) {
        }
        PriorityQueue<Node> open = new PriorityQueue<>(
                Comparator.comparingInt(Node::h)
                        .thenComparingInt(node -> node.cell().y())
                        .thenComparingInt(node -> node.cell().x()));
        Map<Grid.Cell, Integer> best = new HashMap<>();
        Map<Grid.Cell, Grid.Cell> parent = new HashMap<>();
        open.add(new Node(from, 0, h(from, to)));
        best.put(from, 0);
        int expanded = 0;
        while (!open.isEmpty()) {
            Node node = open.poll();
            Integer known = best.get(node.cell());
            if (known != null && node.g() > known) {
                continue;
            }
            expanded++;
            if (node.cell().equals(to)) {
                List<Grid.Cell> path = new ArrayList<>();
                Grid.Cell cell = to;
                while (!cell.equals(from)) {
                    path.add(cell);
                    cell = parent.get(cell);
                }
                path.add(from);
                Collections.reverse(path);
                return new int[] {path.size() - 1, expanded};
            }
            for (Grid.Cell next : grid.neighbours(node.cell())) {
                int g = node.g() + 1;
                Integer previous = best.get(next);
                if (previous == null || g < previous) {
                    best.put(next, g);
                    parent.put(next, node.cell());
                    open.add(new Node(next, g, h(next, to)));
                }
            }
        }
        return new int[] {-1, expanded};
    }

    /** A wide-open field: walls round the edge and nothing else. */
    static String[] field(int w, int h) {
        String[] rows = new String[h];
        for (int y = 0; y < h; y++) {
            StringBuilder row = new StringBuilder();
            for (int x = 0; x < w; x++) {
                boolean edge = x == 0 || y == 0 || x == w - 1 || y == h - 1;
                row.append(edge ? '#' : '.');
            }
            rows[y] = row.toString();
        }
        rows[1] = rows[1].substring(0, 1) + 'S' + rows[1].substring(2);
        rows[h - 2] = rows[h - 2].substring(0, w - 2) + 'T' + '#';
        return rows;
    }

    public static void main(String[] args) {
        table("the maze", Runner.MAP);
        System.out.println();
        table("an open room", ROOM);
        System.out.println();
        table("an open field, 40x30", field(40, 30));
    }

    static void table(String label, String[] rows) {
        Grid grid = Grid.of(rows);
        Grid.Cell from = Grid.find(grid, 'S', rows);
        Grid.Cell to = Grid.find(grid, 'T', rows);
        int[] g = greedy(grid, from, to);
        Pathfinder.Result a = Pathfinder.astar(grid, from, to, Pathfinder.Heuristic.MANHATTAN);
        System.out.println("--- " + label + " ---");
        System.out.printf("  %-20s %-7s %-10s %s%n", "search", "steps", "expanded", "of");
        System.out.printf("  %-20s %-7d %-10d %d%n", "greedy best-first", g[0], g[1],
                grid.walkableCount());
        System.out.printf("  %-20s %-7d %-10d %d%n", "A*, manhattan", a.steps(), a.expanded(),
                grid.walkableCount());
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sol4.java
java -cp out Sol4
```

```text
--- the maze ---
  search               steps   expanded   of
  greedy best-first    15      22         39
  A*, manhattan        15      34         39

--- an open room ---
  search               steps   expanded   of
  greedy best-first    13      14         50
  A*, manhattan        13      50         50

--- an open field, 40x30 ---
  search               steps   expanded   of
  greedy best-first    64      65         1064
  A*, manhattan        64      1064       1064
```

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
