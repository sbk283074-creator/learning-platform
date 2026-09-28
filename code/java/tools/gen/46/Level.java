import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * The level loader. A level is a document -- an alphabet, then a picture written in it
 * -- and loading is parsing. The things in the picture that are not tiles are lifted
 * out of it and replaced with floor, because an entity is not a tile and never was.
 */
public final class Level {
    public static final String MAP_MARKER = "map:";

    /** Something that is not a tile: where to put an entity. */
    public record Spawn(String kind, int x, int y) {
        @Override
        public String toString() {
            return kind + " at (" + x + ", " + y + ")";
        }
    }

    /** A parsed level, plus the alphabet it was written in. */
    public record Loaded(Tilemap map, List<Spawn> spawns, Map<Integer, Character> alphabet) {

        /** The picture as loaded -- which is not the picture as written. */
        public String render() {
            StringBuilder out = new StringBuilder();
            for (int y = 0; y < map.height(); y++) {
                for (int x = 0; x < map.width(); x++) {
                    out.append(alphabet.getOrDefault(map.at(x, y), '?'));
                }
                out.append('\n');
            }
            return out.toString();
        }
    }

    /** A level document that is not a level. */
    public static final class FormatException extends RuntimeException {
        private static final long serialVersionUID = 1L;

        public FormatException(String message) {
            super(message);
        }
    }

    /** One legend line: a glyph, and what it means. */
    private record Entry(char glyph, int id, String spawnKind) {
        boolean isSpawn() {
            return spawnKind != null;
        }
    }

    private Level() {
    }

    public static Loaded parse(String document) {
        String[] lines = document.strip().split("\n", -1);

        int marker = -1;
        for (int i = 0; i < lines.length; i++) {
            if (lines[i].strip().equals(MAP_MARKER)) {
                marker = i;
                break;
            }
        }
        if (marker < 0) {
            throw new FormatException(
                    "no '" + MAP_MARKER + "' line: a level is an alphabet, then a picture");
        }
        if (marker == 0) {
            throw new FormatException("the legend is empty");
        }

        Map<Character, Entry> byGlyph = new LinkedHashMap<>();
        Map<Integer, Entry> byId = new LinkedHashMap<>();
        for (int i = 0; i < marker; i++) {
            Entry entry = readEntry(lines[i], i + 1);
            if (byGlyph.putIfAbsent(entry.glyph(), entry) != null) {
                throw new FormatException("glyph '" + entry.glyph() + "' is defined twice");
            }
            if (!entry.isSpawn() && byId.putIfAbsent(entry.id(), entry) != null) {
                throw new FormatException("tile id " + entry.id() + " is defined twice");
            }
        }

        int rows = lines.length - marker - 1;
        if (rows == 0) {
            throw new FormatException("the map is empty");
        }
        int width = lines[marker + 1].length();
        for (int y = 0; y < rows; y++) {
            String row = lines[marker + 1 + y];
            if (row.isEmpty()) {
                throw new FormatException("row " + y
                        + " is blank: a map is rows of one length, with no gaps");
            }
            if (row.length() != width) {
                throw new FormatException(
                        "row " + y + " is " + row.length() + " wide, row 0 is " + width);
            }
        }

        Tilemap map = new Tilemap(width, rows);
        List<Spawn> spawns = new ArrayList<>();
        for (int y = 0; y < rows; y++) {
            String row = lines[marker + 1 + y];
            for (int x = 0; x < width; x++) {
                char glyph = row.charAt(x);
                Entry entry = byGlyph.get(glyph);
                if (entry == null) {
                    throw new FormatException(
                            "unknown character '" + glyph + "' at (" + x + ", " + y + ")");
                }
                if (entry.isSpawn()) {
                    spawns.add(new Spawn(entry.spawnKind(), x, y));
                    map.set(x, y, Tiles.FLOOR);
                } else {
                    map.set(x, y, entry.id());
                }
            }
        }

        Map<Integer, Character> alphabet = new LinkedHashMap<>();
        for (Entry entry : byGlyph.values()) {
            if (!entry.isSpawn()) {
                alphabet.put(entry.id(), entry.glyph());
            }
        }
        return new Loaded(map, List.copyOf(spawns),
                Collections.unmodifiableMap(alphabet));
    }

    private static Entry readEntry(String line, int lineNo) {
        int eq = line.indexOf('=');
        if (eq < 0) {
            throw new FormatException(
                    "line " + lineNo + ": expected '<glyph> = <id-or-kind>', got '" + line + "'");
        }
        String glyphText = line.substring(0, eq).strip();
        String value = line.substring(eq + 1).strip();
        if (glyphText.length() != 1) {
            throw new FormatException("line " + lineNo
                    + ": the glyph must be exactly one character, got '" + glyphText + "'");
        }
        char glyph = glyphText.charAt(0);
        if (isDigits(value)) {
            int id = Integer.parseInt(value);
            try {
                Tiles.of(id);
            } catch (IllegalArgumentException e) {
                throw new FormatException("line " + lineNo + ": " + e.getMessage());
            }
            return new Entry(glyph, id, null);
        }
        if (!value.matches("[a-z][a-z-]*")) {
            throw new FormatException("line " + lineNo + ": '" + value
                    + "' is neither a tile id nor a spawn kind");
        }
        return new Entry(glyph, -1, value);
    }

    private static boolean isDigits(String text) {
        if (text.isEmpty()) {
            return false;
        }
        for (int i = 0; i < text.length(); i++) {
            if (text.charAt(i) < '0' || text.charAt(i) > '9') {
                return false;
            }
        }
        return true;
    }
}
