import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;

/**
 * A route between two cells of a world.
 *
 * Chapter 47 built the search in full. This is the part the game needs, and the
 * two things that make it repeatable are kept: the neighbour order is fixed, and
 * the comparator is a total order. Drop either and the enemy walks a different way
 * when you reorder an unrelated line of code.
 */
public final class Nav {
    private Nav() {
    }

    /** The route from `from` to `to`, or an empty list. The start is the first cell. */
    public static List<World.Cell> route(World world, World.Cell from, World.Cell to) {
        record Node(World.Cell cell, int g, int f) {
        }

        // f, then g, then y, then x: no two different nodes ever compare equal, so
        // the heap has nothing left to decide.
        Comparator<Node> byCost = Comparator.comparingInt(Node::f)
                .thenComparingInt(Node::g)
                .thenComparingInt(node -> node.cell().y())
                .thenComparingInt(node -> node.cell().x());

        PriorityQueue<Node> open = new PriorityQueue<>(byCost);
        Map<World.Cell, Integer> best = new HashMap<>();
        Map<World.Cell, World.Cell> parent = new HashMap<>();
        open.add(new Node(from, 0, guess(from, to)));
        best.put(from, 0);
        while (!open.isEmpty()) {
            Node node = open.poll();
            Integer known = best.get(node.cell());
            if (known != null && node.g() > known) {
                continue;
            }
            if (node.cell().equals(to)) {
                return rebuild(parent, from, to);
            }
            for (World.Cell next : world.neighbours(node.cell())) {
                int g = node.g() + 1;
                Integer previous = best.get(next);
                if (previous == null || g < previous) {
                    best.put(next, g);
                    parent.put(next, node.cell());
                    open.add(new Node(next, g, g + guess(next, to)));
                }
            }
        }
        return List.of();
    }

    /** Manhattan distance: never more than the true distance on a four-connected grid. */
    private static int guess(World.Cell a, World.Cell b) {
        return Math.abs(a.x() - b.x()) + Math.abs(a.y() - b.y());
    }

    private static List<World.Cell> rebuild(Map<World.Cell, World.Cell> parent,
            World.Cell from, World.Cell to) {
        List<World.Cell> path = new ArrayList<>();
        World.Cell cell = to;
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
}
