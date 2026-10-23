import java.util.List;

public class Equality {
    record Cell(int x, int y) {
    }

    static List<Cell> neighbours(Cell cell) {
        return List.of(new Cell(cell.x() + 1, cell.y()), new Cell(cell.x() - 1, cell.y()));
    }

    /** True when `to` is one of the neighbours of `from`. */
    static boolean adjacent(Cell from, Cell to) {
        return neighbours(from) == to;
    }
}
