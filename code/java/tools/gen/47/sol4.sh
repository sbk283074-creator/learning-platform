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
