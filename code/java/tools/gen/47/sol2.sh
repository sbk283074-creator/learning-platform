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
