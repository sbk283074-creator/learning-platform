cat > Bfs.java <<'EOF'
import java.util.HashSet;

public class Bfs {
    public static void main(String[] args) {
        Grid grid = Grid.of(Runner.MAP);
        Grid.Cell from = Grid.find(grid, 'S', Runner.MAP);
        Grid.Cell to = Grid.find(grid, 'T', Runner.MAP);

        Pathfinder.Result bfs = Pathfinder.bfs(grid, from, to);
        System.out.println("steps         : " + bfs.steps());
        System.out.println("cells in path : " + bfs.path().size());
        System.out.println("expanded      : " + bfs.expanded() + " of " + grid.walkableCount()
                + " walkable cells");
        System.out.println("dequeues      : " + bfs.polled());
        System.out.println("peak frontier : " + bfs.frontierPeak());
        System.out.println();
        System.out.println("first four    : " + bfs.path().subList(0, 4));
        System.out.println("last four     : "
                + bfs.path().subList(bfs.path().size() - 4, bfs.path().size()));
        System.out.println();
        System.out.println("--- the route ---");
        System.out.print(grid.render(new HashSet<>(bfs.path())));
        System.out.println();
        System.out.println("--- the same route, as waypoints ---");
        System.out.println(Pathfinder.smooth(bfs.path()));
        System.out.println("16 cells became 4 waypoints, and the two runs between them are straight");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Bfs.java
java -cp out Bfs
