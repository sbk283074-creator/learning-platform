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
