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
