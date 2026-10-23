cat > Graph.java <<'EOF'
public class Graph {
    public static void main(String[] args) {
        Grid grid = Grid.of(Runner.MAP);
        int total = grid.width() * grid.height();
        System.out.println("size       : " + grid.width() + "x" + grid.height() + " = " + total + " cells");
        System.out.println("walkable   : " + grid.walkableCount());
        System.out.println("solid      : " + (total - grid.walkableCount()));
        System.out.println();
        System.out.println("--- the neighbours of a few cells ---");
        show(grid, new Grid.Cell(1, 1));
        show(grid, new Grid.Cell(1, 3));
        show(grid, new Grid.Cell(12, 5));
        show(grid, new Grid.Cell(0, 0));
        System.out.println();
        int max = 0;
        Grid.Cell busiest = new Grid.Cell(0, 0);
        for (int y = 0; y < grid.height(); y++) {
            for (int x = 0; x < grid.width(); x++) {
                if (!grid.walkable(x, y)) {
                    continue;
                }
                int n = grid.neighbours(new Grid.Cell(x, y)).size();
                if (n > max) {
                    max = n;
                    busiest = new Grid.Cell(x, y);
                }
            }
        }
        System.out.println("the busiest cell is " + busiest + " with " + max + " neighbours");
        System.out.println("every cell in this map is a corridor: four is possible and never reached");
    }

    static void show(Grid grid, Grid.Cell cell) {
        System.out.println("  " + cell + " walkable " + grid.walkable(cell.x(), cell.y())
                + ", neighbours " + grid.neighbours(cell).size()
                + " " + grid.neighbours(cell));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Graph.java
java -cp out Graph
