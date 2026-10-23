import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * The tile registry. A tile is an id; everything the game knows about it hangs off
 * that id and nowhere else.
 */
public final class Tiles {
    /** One kind of tile. Immutable, so it can be handed out freely. */
    public record Tile(int id, String name, boolean solid, int colour) {
        @Override
        public String toString() {
            return name;
        }
    }

    public static final int EMPTY = 0;
    public static final int FLOOR = 1;
    public static final int WALL = 2;
    public static final int WATER = 3;
    public static final int DOOR = 4;

    private static final List<Tile> ALL = List.of(
            new Tile(EMPTY, "empty", false, 0x101820),
            new Tile(FLOOR, "floor", false, 0x2e3440),
            new Tile(WALL, "wall", true, 0x8f6f4a),
            new Tile(WATER, "water", false, 0x2f6f9f),
            new Tile(DOOR, "door", true, 0xb08a3a));

    private static final Map<Integer, Tile> BY_ID = index();

    private Tiles() {
    }

    private static Map<Integer, Tile> index() {
        Map<Integer, Tile> byId = new LinkedHashMap<>();
        for (Tile tile : ALL) {
            byId.put(tile.id(), tile);
        }
        return Map.copyOf(byId);
    }

    public static Tile of(int id) {
        Tile tile = BY_ID.get(id);
        if (tile == null) {
            throw new IllegalArgumentException("no tile with id " + id);
        }
        return tile;
    }

    public static boolean solid(int id) {
        return of(id).solid();
    }

    public static String name(int id) {
        return of(id).name();
    }

    public static int colour(int id) {
        return of(id).colour();
    }

    public static List<Tile> all() {
        return ALL;
    }
}
