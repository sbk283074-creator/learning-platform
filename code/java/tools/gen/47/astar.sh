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
