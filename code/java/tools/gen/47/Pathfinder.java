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
