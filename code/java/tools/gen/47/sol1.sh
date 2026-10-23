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
