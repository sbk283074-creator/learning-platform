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
