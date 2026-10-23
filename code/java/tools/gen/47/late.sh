cat > Late.java <<'EOF'
public class Late {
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
        Grid grid = Grid.of(ROOM);
        Grid.Cell from = Grid.find(grid, 'S', ROOM);
        Grid.Cell to = Grid.find(grid, 'T', ROOM);

        Pathfinder.Result early = Pathfinder.bfs(grid, from, to);
        Pathfinder.Result late = Pathfinder.bfsLateMark(grid, from, to);

        System.out.println("an open room: " + grid.walkableCount() + " walkable cells, "
                + from + " to " + to);
        System.out.println();
        System.out.println("                 expanded  dequeues  peak frontier  steps");
        row("mark on enqueue", early);
        row("mark on dequeue", late);
        System.out.println();
        System.out.println("same steps  : " + (early.steps() == late.steps())
                + "  (" + early.steps() + " both ways)");
        System.out.println("same path   : " + early.path().equals(late.path()));
        System.out.println("extra polls : " + (late.polled() - early.polled())
                + " for the same " + early.expanded() + " cells");
        System.out.println();
        System.out.println("the late version queued the same cell from several directions,");
        System.out.println("and every duplicate cost a slot and a dequeue to discover.");
    }

    static void row(String label, Pathfinder.Result r) {
        System.out.printf("%-16s %-9d %-9d %-14d %d%n",
                label, r.expanded(), r.polled(), r.frontierPeak(), r.steps());
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Late.java
java -cp out Late
