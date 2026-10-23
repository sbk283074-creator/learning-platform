cat > Admissible.java <<'EOF'
public class Admissible {
    public static void main(String[] args) {
        Grid grid = Grid.of(Runner.MAP);
        Grid.Cell from = Grid.find(grid, 'S', Runner.MAP);
        Grid.Cell to = Grid.find(grid, 'T', Runner.MAP);

        int truth = Pathfinder.bfs(grid, from, to).steps();
        System.out.println("the cheapest route costs " + truth
                + " steps, and breadth-first is how we know");
        System.out.println();
        System.out.println("the guess at the start, against the truth:");
        System.out.println();
        System.out.printf("  %-11s %-10s %-13s %-11s %s%n",
                "heuristic", "h(start)", "h <= " + truth, "admissible", "A* steps");
        for (Pathfinder.Heuristic h : Pathfinder.Heuristic.values()) {
            int guess = Pathfinder.estimate(from, to, h);
            Pathfinder.Result r = Pathfinder.astar(grid, from, to, h);
            System.out.printf("  %-11s %-10d %-13s %-11s %d%n",
                    h, guess, guess <= truth, guess <= truth ? "yes" : "NO", r.steps());
        }
        System.out.println();
        System.out.println("TRIPLED guesses 45 steps for a route that costs 15, so it is not");
        System.out.println("admissible -- and it still returned the cheapest route here.");
        System.out.println("That is the trap: the guarantee is gone on every map, and the");
        System.out.println("wrong answer only appears on some of them.");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Admissible.java
java -cp out Admissible
