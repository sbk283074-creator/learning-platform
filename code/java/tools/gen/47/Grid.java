import java.util.ArrayList;
import java.util.List;
import java.util.Set;

/**
 * A walkable grid. Pathfinding asks one question of a tile -- can something stand on it
 * -- so a boolean grid is enough here, and the smaller thing is the right call. Chapter
 * 46's registry answers this through `solidAt`; this chapter does not need the names.
 */
public final class Grid {
    /** A cell. A record, so it is a value: two cells at the same place are the same cell. */
    public record Cell(int x, int y) {
        @Override
        public String toString() {
            return "(" + x + ", " + y + ")";
        }
    }

    private final int width;
    private final int height;
    private final boolean[] solid;

    private Grid(int width, int height, boolean[] solid) {
        this.width = width;
        this.height = height;
        this.solid = solid;
    }

    public static Grid of(String... rows) {
        int w = rows[0].length();
        for (int y = 0; y < rows.length; y++) {
            if (rows[y].length() != w) {
                throw new IllegalArgumentException(
                        "row " + y + " is " + rows[y].length() + " wide, row 0 is " + w);
            }
        }
        boolean[] cells = new boolean[w * rows.length];
        for (int y = 0; y < rows.length; y++) {
            for (int x = 0; x < w; x++) {
                char c = rows[y].charAt(x);
                cells[y * w + x] = c == '#';
            }
        }
        return new Grid(w, rows.length, cells);
    }

    /** Where the 'S' is, so the sample maps can be written as pictures. */
    public static Cell find(Grid grid, char glyph, String... rows) {
        for (int y = 0; y < rows.length; y++) {
            int x = rows[y].indexOf(glyph);
            if (x >= 0) {
                return new Cell(x, y);
            }
        }
        throw new IllegalArgumentException("no '" + glyph + "' in the map");
    }

    public int width() {
        return width;
    }

    public int height() {
        return height;
    }

    public boolean solidAt(int x, int y) {
        if (x < 0 || y < 0 || x >= width || y >= height) {
            return true;
        }
        return solid[y * width + x];
    }

    public boolean walkable(int x, int y) {
        return !solidAt(x, y);
    }

    /**
     * The four neighbours, always in the same order. The order is part of the output:
     * every search below is deterministic because this list is.
     */
    public List<Cell> neighbours(Cell cell) {
        List<Cell> out = new ArrayList<>(4);
        add(out, cell.x(), cell.y() - 1);
        add(out, cell.x() + 1, cell.y());
        add(out, cell.x(), cell.y() + 1);
        add(out, cell.x() - 1, cell.y());
        return out;
    }

    private void add(List<Cell> out, int x, int y) {
        if (walkable(x, y)) {
            out.add(new Cell(x, y));
        }
    }

    public int walkableCount() {
        int n = 0;
        for (boolean cell : solid) {
            if (!cell) {
                n++;
            }
        }
        return n;
    }

    /** The grid as text, with a set of cells marked. */
    public String render(Set<Cell> marks) {
        StringBuilder out = new StringBuilder();
        for (int y = 0; y < height; y++) {
            for (int x = 0; x < width; x++) {
                if (solidAt(x, y)) {
                    out.append('#');
                } else if (marks.contains(new Cell(x, y))) {
                    out.append('o');
                } else {
                    out.append('.');
                }
            }
            out.append('\n');
        }
        return out.toString();
    }
}
