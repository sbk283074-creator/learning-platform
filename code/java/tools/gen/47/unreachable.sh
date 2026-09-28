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
