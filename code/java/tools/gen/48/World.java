import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * The tiles, the map, and the loader.
 *
 * Chapter 46 kept those in three classes. The capstone keeps them in one, because
 * the loader has exactly one caller and a file that exists to be called once is a
 * file you have to open twice. What did not change is the rule that mattered: the
 * loader refuses rather than guesses.
 */
public final class World {
    public static final int EMPTY = 0;
    public static final int WALL = 1;
    public static final int SPIKE = 2;
    public static final int COIN = 3;
    public static final int GOAL = 4;

    /** What a tile is. The id is an index; everything else is what it means. */
    public record Tile(int id, String name, boolean solid, boolean hazard, int colour) {
    }

    private static final List<Tile> REGISTRY = List.of(
            new Tile(EMPTY, "empty", false, false, 0x2e3440),
            new Tile(WALL, "wall", true, false, 0x4c566a),
            new Tile(SPIKE, "spike", false, true, 0xd08770),
            new Tile(COIN, "coin", false, false, 0xebcb8b),
            new Tile(GOAL, "goal", false, false, 0xa3be8c));

    public static Tile of(int id) {
        if (id < 0 || id >= REGISTRY.size()) {
            throw new IllegalArgumentException("no tile with id " + id);
        }
        return REGISTRY.get(id);
    }

    /** A cell, so positions and routes compare by value. */
    public record Cell(int x, int y) {
        @Override
        public String toString() {
            return "(" + x + ", " + y + ")";
        }
    }

    /** Something the level places that is not a tile. */
    public record Spawn(String kind, int x, int y) {
    }

    /** A level document that is not a level. */
    public static final class FormatException extends RuntimeException {
        private static final long serialVersionUID = 1L;

        public FormatException(String message) {
            super(message);
        }
    }

    private final int width;
    private final int height;
    private final int[] cells;
    private final List<Spawn> spawns;

    private World(int width, int height, int[] cells, List<Spawn> spawns) {
        this.width = width;
        this.height = height;
        this.cells = cells;
        this.spawns = spawns;
    }

    /**
     * An alphabet, then `map:`, then a picture. A glyph that is not in the alphabet
     * is an authoring error, and a row that is not the width of row 0 is a level
     * that would otherwise invent a tile at its right-hand edge.
     */
    public static World load(String document) {
        List<String> lines = List.of(document.strip().split("\n", -1));
        int marker = lines.indexOf("map:");
        if (marker < 0) {
            throw new FormatException("no 'map:' line: a level is an alphabet, then a picture");
        }
        Map<Character, Integer> tiles = new LinkedHashMap<>();
        Map<Character, String> kinds = new LinkedHashMap<>();
        for (int i = 0; i < marker; i++) {
            String line = lines.get(i).strip();
            if (line.isEmpty()) {
                continue;
            }
            String[] parts = line.split("=", 2);
            if (parts.length != 2 || parts[0].strip().length() != 1) {
                throw new FormatException("line " + (i + 1) + ": not '<glyph> = <value>'");
            }
            char glyph = parts[0].strip().charAt(0);
            String value = parts[1].strip();
            // Two lines for one glyph is an authoring mistake, not a preference: the
            // second silently wins and the level is not the level the author read.
            if (tiles.containsKey(glyph) || kinds.containsKey(glyph)) {
                throw new FormatException("line " + (i + 1) + ": '" + glyph
                        + "' is listed twice");
            }
            if (value.matches("\\d+")) {
                int id = Integer.parseInt(value);
                if (id < 0 || id >= REGISTRY.size()) {
                    throw new FormatException("line " + (i + 1) + ": no tile with id " + id);
                }
                tiles.put(glyph, id);
            } else if (value.matches("[a-z][a-z-]*")) {
                kinds.put(glyph, value);
            } else {
                throw new FormatException("line " + (i + 1) + ": '" + value
                        + "' is neither a tile id nor a spawn kind");
            }
        }
        List<String> picture = lines.subList(marker + 1, lines.size());
        if (picture.isEmpty()) {
            throw new FormatException("no picture: 'map:' is followed by the rows");
        }
        int w = picture.get(0).length();
        if (w == 0) {
            throw new FormatException("row 0 is blank: a map is rows of one length");
        }
        int h = picture.size();
        int[] cells = new int[w * h];
        List<Spawn> spawns = new ArrayList<>();
        for (int y = 0; y < h; y++) {
            String row = picture.get(y);
            if (row.length() != w) {
                throw new FormatException("row " + y + " is " + row.length()
                        + " wide, row 0 is " + w);
            }
            for (int x = 0; x < w; x++) {
                char glyph = row.charAt(x);
                Integer id = tiles.get(glyph);
                String kind = kinds.get(glyph);
                if (id != null) {
                    cells[y * w + x] = id;
                } else if (kind != null) {
                    spawns.add(new Spawn(kind, x, y));
                    cells[y * w + x] = EMPTY;
                } else {
                    throw new FormatException("unknown character '" + glyph
                            + "' at (" + x + ", " + y + ")");
                }
            }
        }
        return new World(w, h, cells, List.copyOf(spawns));
    }

    public int width() {
        return width;
    }

    public int height() {
        return height;
    }

    public boolean inside(int x, int y) {
        return x >= 0 && y >= 0 && x < width && y < height;
    }

    /** Out of bounds is wall: the rule that stops the player stops the search too. */
    public int at(int x, int y) {
        return inside(x, y) ? cells[y * width + x] : WALL;
    }

    public boolean solidAt(int x, int y) {
        return of(at(x, y)).solid();
    }

    public boolean hazardAt(int x, int y) {
        return of(at(x, y)).hazard();
    }

    public void set(int x, int y, int id) {
        if (inside(x, y)) {
            cells[y * width + x] = id;
        }
    }

    public int count(int id) {
        int n = 0;
        for (int cell : cells) {
            if (cell == id) {
                n++;
            }
        }
        return n;
    }

    public List<Spawn> spawns() {
        return spawns;
    }

    /** A spawn by kind. The level promises one of each, and a missing one throws. */
    public Spawn spawn(String kind) {
        for (Spawn spawn : spawns) {
            if (spawn.kind().equals(kind)) {
                return spawn;
            }
        }
        throw new FormatException("the level has no '" + kind + "' spawn");
    }

    /**
     * The four neighbours, always in the same order. The order is part of the
     * result: every route this world can produce depends on it, so it is fixed here
     * rather than left to whoever calls.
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
        if (!solidAt(x, y)) {
            out.add(new Cell(x, y));
        }
    }

    public void draw(Canvas canvas, int scale) {
        for (int y = 0; y < height; y++) {
            for (int x = 0; x < width; x++) {
                int id = cells[y * width + x];
                if (id == EMPTY) {
                    continue;
                }
                canvas.rect(x * scale, y * scale, scale, scale, of(id).colour());
            }
        }
    }
}
