cat > State.java <<'EOF'
import java.util.List;

public class State {
    /** Where the player is: four stops, held for ten frames each. */
    static final List<Grid.Cell> STOPS = List.of(
            new Grid.Cell(1, 1),
            new Grid.Cell(1, 3),
            new Grid.Cell(7, 3),
            new Grid.Cell(12, 3));
    static final int FRAMES_PER_STOP = 10;
    static final int FRAMES = STOPS.size() * FRAMES_PER_STOP;

    enum Policy { EVERY_FRAME, TARGET_MOVED }

    public static void main(String[] args) {
        Grid grid = Grid.of(Runner.MAP);
        Grid.Cell spawn = new Grid.Cell(12, 1);
        System.out.println("the player stands still for " + FRAMES_PER_STOP
                + " frames at a time, " + STOPS.size() + " stops, " + FRAMES + " frames");
        System.out.println("the enemy starts at " + spawn + " and walks one cell per frame");
        System.out.println();
        System.out.printf("%-14s %-7s %-10s %-7s %s%n",
                "policy", "paths", "expanded", "moved", "enemy ends at");
        for (Policy policy : Policy.values()) {
            run(grid, spawn, policy);
        }
        System.out.println();
        System.out.println("the player changed cell three times, so four searches did the");
        System.out.println("work of forty -- and the enemy walked the same route either way.");
    }

    static void run(Grid grid, Grid.Cell spawn, Policy policy) {
        Grid.Cell enemy = spawn;
        List<Grid.Cell> path = List.of();
        Grid.Cell lastTarget = null;
        int paths = 0;
        int expanded = 0;
        int moved = 0;
        for (int frame = 0; frame < FRAMES; frame++) {
            Grid.Cell target = STOPS.get(frame / FRAMES_PER_STOP);
            if (policy == Policy.EVERY_FRAME || !target.equals(lastTarget)) {
                Pathfinder.Result result = Pathfinder.astar(grid, enemy, target,
                        Pathfinder.Heuristic.MANHATTAN);
                path = result.path();
                expanded += result.expanded();
                paths++;
                lastTarget = target;
            }
            if (path.size() > 1) {
                enemy = path.get(1);
                path = path.subList(1, path.size());
                moved++;
            }
        }
        System.out.printf("%-14s %-7d %-10d %-7d %s%n",
                policy == Policy.EVERY_FRAME ? "every frame" : "target moved",
                paths, expanded, moved, enemy);
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out State.java
java -cp out State
