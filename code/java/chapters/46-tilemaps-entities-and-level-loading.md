---
chapter: 46
part: 7
title: Tilemaps, Entities and Level Loading
summary: A boolean grid answers one question and a game asks four. A real level is a document -- an alphabet, then a picture written in it -- and loading is parsing, which brings back every failure mode a parser has. The things in the picture that are not tiles and get lifted out of it, the ragged row that loads fine and is one column short, a camera that is a rectangle into world space, a parallax layer that slides off the left edge and never comes back because a remainder can be negative, and drawing only what the camera can see.
minutes: 75
tags: [tilemap, level-format, loading, entities, camera, parallax, culling, game]
---

Chapter 43 ended with `World`: a `boolean[][]` where `true` means solid. That is enough to stop a player
walking through a wall, and useless for everything else. It cannot say *what* the wall is, so it cannot
draw it. It cannot be authored, because nobody wants to type a rectangle of booleans. And it has no room
for the parts of a level that are not walls at all -- the player, the enemies, the door you need a key
for.

This chapter builds what replaces it, and the whole chapter is one idea with consequences: **a tile is
an id, and a level is a document.** The id is a number that means nothing on its own and everything
through a registry. The document is text a person can edit, with an alphabet at the top and a picture
underneath it. Loading is parsing, which means every failure mode from Chapter 21 and Chapter 28 comes
back -- and one of them is silent.

Then the things in the picture that are not tiles, which is where the format earns its keep. Then the
camera, the clamp that keeps it inside the level, and the parallax layer that scrolls at half speed and
does not come back round if you wrap it with `%`.

## The whole thing, running first

Before the pieces, here is the finished thing: the document, the level it loads into, what a tile query
returns, the camera clamped into the world, and one frame drawn into a real `BufferedImage` with three
pixels read back as hex.

```java run-files
// ===== Canvas.java =====

import java.awt.image.BufferedImage;
import java.util.ArrayList;
import java.util.List;

/**
 * The screen. A real BufferedImage, so it can be written to a PNG, read back,
 * and asserted on -- and it never needs a window to exist.
 */
public final class Canvas {
    /** The colour of a cleared pixel. Anything else counts as drawn. */
    private static final int CLEAR = 0x000000;

    private final BufferedImage image;

    public Canvas(int width, int height) {
        this.image = new BufferedImage(width, height, BufferedImage.TYPE_INT_RGB);
    }

    public int width() {
        return image.getWidth();
    }

    public int height() {
        return image.getHeight();
    }

    public void clear() {
        for (int y = 0; y < height(); y++) {
            for (int x = 0; x < width(); x++) {
                image.setRGB(x, y, 0);
            }
        }
    }

    /** Clipped: drawing off the edge is not an error, it is every frame. */
    public void set(int x, int y, int rgb) {
        if (x >= 0 && y >= 0 && x < width() && y < height()) {
            image.setRGB(x, y, rgb);
        }
    }

    public int get(int x, int y) {
        return image.getRGB(x, y);
    }

    public void rect(int x, int y, int w, int h, int rgb) {
        for (int row = y; row < y + h; row++) {
            for (int col = x; col < x + w; col++) {
                set(col, row, rgb);
            }
        }
    }

    /**
     * How many pixels differ from the clear colour. Not "how many are non-zero":
     * TYPE_INT_RGB has no alpha channel, so getRGB hands back 0xff000000 for a pixel
     * that was never drawn, and the raw int is therefore never zero.
     */
    public int lit() {
        int n = 0;
        for (int y = 0; y < height(); y++) {
            for (int x = 0; x < width(); x++) {
                if ((image.getRGB(x, y) & 0xffffff) != CLEAR) {
                    n++;
                }
            }
        }
        return n;
    }

    /** Hex, because "why is that pixel the wrong colour" is a hex question. */
    public static String hex(int rgb) {
        String h = "0000000" + Integer.toHexString(rgb & 0xffffff);
        return "0x" + h.substring(h.length() - 6);
    }

    /** The image as text: '#' where a pixel is lit, '.' where it is not. */
    public List<String> rows() {
        List<String> out = new ArrayList<>();
        for (int y = 0; y < height(); y++) {
            StringBuilder row = new StringBuilder();
            for (int x = 0; x < width(); x++) {
                row.append((image.getRGB(x, y) & 0xffffff) != CLEAR ? '#' : '.');
            }
            out.add(row.toString());
        }
        return out;
    }

    public BufferedImage image() {
        return image;
    }
}

// ===== Tiles.java =====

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

// ===== Camera.java =====

/**
 * A rectangle into world space. The camera is not a position the player has -- it is
 * the window, and everything the screen shows is a world coordinate minus the camera.
 */
public record Camera(int x, int y, int w, int h) {

    /** A camera cannot see more than the world, and cannot show less than itself. */
    public Camera clampedTo(int worldW, int worldH) {
        return new Camera(clamp(x, 0, Math.max(0, worldW - w)),
                clamp(y, 0, Math.max(0, worldH - h)), w, h);
    }

    private static int clamp(int value, int lo, int hi) {
        return Math.max(lo, Math.min(hi, value));
    }

    public int right() {
        return x + w;
    }

    public int bottom() {
        return y + h;
    }

    public boolean shows(int worldX, int worldY) {
        return worldX >= x && worldY >= y && worldX < right() && worldY < bottom();
    }

    /** A layer that scrolls at 1/divisor of the camera. 1 is the foreground itself. */
    public int parallax(int divisor) {
        if (divisor < 1) {
            throw new IllegalArgumentException("divisor must be >= 1, got " + divisor);
        }
        return Math.floorDiv(x, divisor);
    }

    /** Centre the camera on a world point, then clamp -- the order matters. */
    public static Camera centredOn(int worldX, int worldY, int w, int h,
            int worldW, int worldH) {
        return new Camera(worldX - w / 2, worldY - h / 2, w, h).clampedTo(worldW, worldH);
    }
}

// ===== Tilemap.java =====

/**
 * A dense grid of tile ids. Dense is the point: a level is a rectangle, so "what is at
 * (x, y)" is an array index and never a search. Outside the grid is wall, which is the
 * same rule Chapter 43 used -- now expressed as a tile id rather than a special case.
 */
public final class Tilemap {
    private final int width;
    private final int height;
    private final int[] cells;

    public Tilemap(int width, int height) {
        if (width <= 0 || height <= 0) {
            throw new IllegalArgumentException(
                    "a map needs a positive size, got " + width + "x" + height);
        }
        this.width = width;
        this.height = height;
        this.cells = new int[width * height];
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

    public int at(int x, int y) {
        return inside(x, y) ? cells[y * width + x] : Tiles.WALL;
    }

    public void set(int x, int y, int id) {
        if (!inside(x, y)) {
            throw new IndexOutOfBoundsException(
                    "(" + x + ", " + y + ") is outside " + width + "x" + height);
        }
        cells[y * width + x] = id;
    }

    public boolean solidAt(int x, int y) {
        return Tiles.solid(at(x, y));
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

    /** Two maps are the same level when every cell agrees -- whatever alphabet wrote them. */
    public boolean sameAs(Tilemap other) {
        if (width != other.width || height != other.height) {
            return false;
        }
        for (int y = 0; y < height; y++) {
            for (int x = 0; x < width; x++) {
                if (at(x, y) != other.at(x, y)) {
                    return false;
                }
            }
        }
        return true;
    }

    /** Every tile the camera could touch, counted the naive way. */
    public int visibleTo(Camera camera) {
        int n = 0;
        for (int y = 0; y < height; y++) {
            for (int x = 0; x < width; x++) {
                if (camera.shows(x, y)) {
                    n++;
                }
            }
        }
        return n;
    }

    /** The same number, counted by walking only the rectangle. */
    public int drawn(Camera camera) {
        int x0 = Math.max(0, camera.x());
        int y0 = Math.max(0, camera.y());
        int x1 = Math.min(width, camera.right());
        int y1 = Math.min(height, camera.bottom());
        return Math.max(0, x1 - x0) * Math.max(0, y1 - y0);
    }

    /** Draw only what the camera can see, at `scale` pixels per tile. */
    public void draw(Canvas canvas, Camera camera, int scale) {
        for (int y = Math.max(0, camera.y()); y < Math.min(height, camera.bottom()); y++) {
            for (int x = Math.max(0, camera.x()); x < Math.min(width, camera.right()); x++) {
                canvas.rect((x - camera.x()) * scale, (y - camera.y()) * scale,
                        scale, scale, Tiles.colour(at(x, y)));
            }
        }
    }
}

// ===== Level.java =====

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

// ===== Runner.java =====

public class Runner {
    /** The alphabet: a glyph, and either a tile id or the kind of entity it spawns. */
    static final String LEGEND = String.join("\n",
            ". = 1",
            "# = 2",
            "~ = 3",
            "+ = 4",
            "@ = player",
            "e = enemy");

    /** The picture, written in the alphabet above. */
    static final String PICTURE = String.join("\n",
            "##########",
            "#........#",
            "#..~~~~..#",
            "#..~~~~..#",
            "#...@e...#",
            "####+#####");

    /** A level file, exactly as an editor writes one -- trailing newline included. */
    static final String SAMPLE = LEGEND + "\nmap:\n" + PICTURE + "\n";

    public static void main(String[] args) {
        Level.Loaded level = Level.parse(SAMPLE);
        Tilemap map = level.map();

        System.out.println("size       : " + map.width() + "x" + map.height()
                + "  (" + (map.width() * map.height()) + " tiles)");
        System.out.println("spawns     : " + level.spawns());
        System.out.println();

        System.out.println("--- the document ---");
        for (String line : SAMPLE.strip().split("\n")) {
            System.out.println("  " + line);
        }
        System.out.println();

        System.out.println("--- the picture as loaded ---");
        for (String row : level.render().strip().split("\n")) {
            System.out.println("  " + row);
        }
        System.out.println();

        System.out.println("--- what a tile is ---");
        System.out.println("(0, 0)     : " + Tiles.name(map.at(0, 0))
                + ", solid " + map.solidAt(0, 0));
        System.out.println("(3, 2)     : " + Tiles.name(map.at(3, 2))
                + ", solid " + map.solidAt(3, 2));
        System.out.println("(4, 5)     : " + Tiles.name(map.at(4, 5))
                + ", solid " + map.solidAt(4, 5));
        System.out.println("(4, 4)     : " + Tiles.name(map.at(4, 4))
                + ", solid " + map.solidAt(4, 4));
        System.out.println("(-1, 4)    : " + Tiles.name(map.at(-1, 4))
                + ", solid " + map.solidAt(-1, 4));
        System.out.println("counts     : wall " + map.count(Tiles.WALL)
                + ", floor " + map.count(Tiles.FLOOR)
                + ", water " + map.count(Tiles.WATER)
                + ", door " + map.count(Tiles.DOOR));
        System.out.println();

        Camera asked = new Camera(7, 4, 6, 4);
        Camera camera = asked.clampedTo(map.width(), map.height());
        System.out.println("--- the camera ---");
        System.out.println("asked      : " + asked);
        System.out.println("clamped    : " + camera);
        System.out.println("visible    : " + map.visibleTo(camera)
                + " of " + (map.width() * map.height()));
        System.out.println("drawn      : " + map.drawn(camera) + " tiles");
        System.out.println();

        Canvas canvas = new Canvas(6 * 4, 4 * 4);
        canvas.clear();
        map.draw(canvas, camera, 4);
        System.out.println("--- the frame ---");
        System.out.println("canvas     : " + canvas.width() + "x" + canvas.height());
        System.out.println("lit        : " + canvas.lit()
                + " of " + (canvas.width() * canvas.height()));
        System.out.println("(0, 0)     : " + Canvas.hex(canvas.get(0, 0))
                + "  <- world (4, 2), water");
        System.out.println("(0, 8)     : " + Canvas.hex(canvas.get(0, 8))
                + "  <- world (4, 4), the player spawn, now floor");
        System.out.println("(0, 12)    : " + Canvas.hex(canvas.get(0, 12))
                + "  <- world (4, 5), the door");
    }
}
```

```text
size       : 10x6  (60 tiles)
spawns     : [player at (4, 4), enemy at (5, 4)]

--- the document ---
  . = 1
  # = 2
  ~ = 3
  + = 4
  @ = player
  e = enemy
  map:
  ##########
  #........#
  #..~~~~..#
  #..~~~~..#
  #...@e...#
  ####+#####

--- the picture as loaded ---
  ##########
  #........#
  #..~~~~..#
  #..~~~~..#
  #........#
  ####+#####

--- what a tile is ---
(0, 0)     : wall, solid true
(3, 2)     : water, solid false
(4, 5)     : door, solid true
(4, 4)     : floor, solid false
(-1, 4)    : wall, solid true
counts     : wall 27, floor 24, water 8, door 1

--- the camera ---
asked      : Camera[x=7, y=4, w=6, h=4]
clamped    : Camera[x=4, y=2, w=6, h=4]
visible    : 24 of 60
drawn      : 24 tiles

--- the frame ---
canvas     : 24x16
lit        : 384 of 384
(0, 0)     : 0x2f6f9f  <- world (4, 2), water
(0, 8)     : 0x2e3440  <- world (4, 4), the player spawn, now floor
(0, 12)    : 0xb08a3a  <- world (4, 5), the door
```

Five things in that transcript are the chapter.

**The document and the level are different things.** The file has an `@` and an `e` in row 4. The loaded
map does not: it has floor. Both pictures are correct, and the difference between them is the entire
subject of the "entities" section below.

**60 tiles, and the counts add up.** Wall 27, floor 24, water 8, door 1 -- which is 60. The file has 22
floor glyphs, so the map has two more floor tiles than the file has floor characters: one for the
player, one for the enemy. Nothing was lost and nothing was invented.

**A tile query is a lookup, and out of bounds is wall.** `(-1, 4)` answers `wall, solid true` without
throwing, because `at` returns the wall id outside the grid. That is Chapter 43's rule, now expressed as
a tile rather than as a special case in three different methods.

**The camera was asked for something impossible and got something legal.** `Camera[x=7, y=4, w=6, h=4]`
on a 10x6 world would show columns 7..12 and rows 4..7, and the map has neither. The clamp returns
`Camera[x=4, y=2, w=6, h=4]`, which is the furthest right and down a 6x4 window can go inside a 10x6
world.

**One frame, three pixels.** `lit` is 384 of 384, and the three hex values are the payoff: water at the
top-left, floor where the player spawn was, the door at the bottom. The player spawn draws as floor
because it *is* floor -- the entity was lifted out and the tile underneath it is what remains.

## A tile is an id, not a boolean

`World.of("#..#")` turned characters into booleans at the moment of construction and threw the
characters away. Everything the game might want to know later -- is this water, is this a door, what
colour is it, does it slow you down -- was discarded at the door. The fix is not to store more booleans.
It is to store **one number** and keep a registry that says what the numbers mean.

```sh run-project
cat > Ids.java <<'EOF'
public class Ids {
    public static void main(String[] args) {
        System.out.println("id  name   solid  colour");
        for (Tiles.Tile tile : Tiles.all()) {
            System.out.printf("%-3d %-6s %-6s %s%n",
                    tile.id(), tile.name(), tile.solid(), Canvas.hex(tile.colour()));
        }
        System.out.println();
        System.out.println("solid(0)  : " + Tiles.solid(0) + "   <- empty is walkable");
        System.out.println("solid(2)  : " + Tiles.solid(2));
        System.out.println("solid(3)  : " + Tiles.solid(3) + "   <- water is not a wall");
        System.out.println();
        System.out.println("--- an id that is not a tile ---");
        try {
            Tiles.of(9);
        } catch (IllegalArgumentException e) {
            System.out.println("Tiles.of(9): " + e.getMessage());
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Ids.java
java -cp out Ids
```

```text
id  name   solid  colour
0   empty  false  0x101820
1   floor  false  0x2e3440
2   wall   true   0x8f6f4a
3   water  false  0x2f6f9f
4   door   true   0xb08a3a

solid(0)  : false   <- empty is walkable
solid(2)  : true
solid(3)  : false   <- water is not a wall

--- an id that is not a tile ---
Tiles.of(9): no tile with id 9
```

The registry is five rows and four methods. `Tile` is a record, so it is immutable and it can be handed
out freely. `solid`, `name` and `colour` are all lookups, and every one of them goes through the same
`of` call -- so there is exactly one place in the program where a tile id is allowed to be wrong.

`solid(0)` is false. An empty tile is not a wall, and that sounds like a statement about nothing until
you write a collision routine that treats "not a floor" as "solid" and find that the player cannot walk
through a doorway. `solid(3)` is false too: water is not a wall. If you want water to slow you down,
that is a *second* property of the tile, and the place to put it is another field on the record -- not
another boolean in the grid.

Then the refusal:

```text
Tiles.of(9): no tile with id 9
```

An unknown id throws. The alternative -- return a default, probably empty -- is a guess, and it is the
guess that hides an authoring error. A level that mentions tile 9 is a level whose author meant
something, and a loader that answers "empty" for it produces a game where one kind of wall is missing
and nothing anywhere says so.

## The level is a document

A level is text. Not a binary blob, not a `Serializable` graph -- text, because a person has to be able
to edit it and a diff has to be able to show what changed. The format here is the smallest one that has
all the parts:

```text
. = 1
# = 2
~ = 3
+ = 4
@ = player
e = enemy
map:
##########
#........#
#..~~~~..#
#..~~~~..#
#...@e...#
####+#####
```

Two sections, separated by the line `map:`. Above it, the alphabet. Below it, the picture.

A legend line is `<glyph> = <id-or-kind>`. The value is an integer for a tile and a bare word for a
spawn kind, and that single decision is the whole of the entity story: `@ = player` says "wherever you
see an `@`, there is a player", and no id is needed, because **an entity is not a tile** and giving it a
tile id would be a lie the rest of the program has to work around.

```sh run-project
cat > Parse.java <<'EOF'
public class Parse {
    public static void main(String[] args) {
        Level.Loaded level = Level.parse(Runner.SAMPLE);

        System.out.println("lines in file : " + Runner.SAMPLE.strip().split("\n").length);
        System.out.println("map size      : " + level.map().width() + "x" + level.map().height());
        System.out.println("alphabet      : " + level.alphabet());
        System.out.println("spawns        : " + level.spawns().size());
        System.out.println();
        System.out.println("--- the same level, written in another alphabet ---");

        String other = String.join("\n",
                "o = 1",
                "X = 2",
                "w = 3",
                "D = 4",
                "p = player",
                "m = enemy",
                "map:",
                "XXXXXXXXXX",
                "XooooooooX",
                "XoowwwwooX",
                "XoowwwwooX",
                "XooopmoooX",
                "XXXXDXXXXX");
        Level.Loaded second = Level.parse(other);

        System.out.print(second.render());
        System.out.println("alphabet      : " + second.alphabet());
        System.out.println("same map?     : " + level.map().sameAs(second.map()));
        System.out.println("same spawns?  : " + level.spawns().equals(second.spawns()));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Parse.java
java -cp out Parse
```

```text
lines in file : 13
map size      : 10x6
alphabet      : {1=., 2=#, 3=~, 4=+}
spawns        : 2

--- the same level, written in another alphabet ---
XXXXXXXXXX
XooooooooX
XoowwwwooX
XoowwwwooX
XooooooooX
XXXXDXXXXX
alphabet      : {1=o, 2=X, 3=w, 4=D}
same map?     : true
same spawns?  : true
```

Thirteen lines in the file: six legend lines, the marker, six map rows. The map is 10x6 and the alphabet
prints as `{1=., 2=#, 3=~, 4=+}` -- insertion order, which is why the loader returns an unmodifiable
`LinkedHashMap` rather than whatever `Map.copyOf` would give you. A map whose iteration order changes
between runs is a map that prints differently between runs, and a transcript that prints differently
between runs is not a transcript.

The second half is the point of the section. `o`, `X`, `w` and `D` are a *different* alphabet for the
*same* tiles, and the loader accepts it without a word, because it never asked what a glyph is supposed
to mean. `same map? true` and `same spawns? true`: the alphabet belongs to the level, not to the engine.
That is what makes a level file shareable, and it is what makes a level file readable to somebody who
wants `~` to mean lava.

Two implementation notes worth carrying:

**`document.strip()` before `split("\n", -1)`.** An editor ends every line with a newline, including the
last, so a document read off disk ends with `\n` and `split` produces a final empty string. Strip once,
at the boundary, and no code downstream has to know about it. Do it later -- inside the row loop, by
filtering blank lines -- and you have written the bug in the scenario at the end of this chapter.

**The width comes from row 0.** The format has no width field, so the first row defines it and every
other row is checked against it. That check is the subject of the next section but one.

## The things in the picture are not tiles

A level file is a picture *and* a list of places, and the loader's job is to separate them. The picture
is what you see in the editor; the places are where the things go. Writing them as the same glyph in the
same grid is the trick that makes a level editable by hand, because the alternative -- a separate list of
coordinates -- means editing a level involves counting columns.

The loader's inner loop is three lines, and they are the whole idea:

```java
if (entry.isSpawn()) {
    spawns.add(new Spawn(entry.spawnKind(), x, y));
    map.set(x, y, Tiles.FLOOR);
} else {
    map.set(x, y, entry.id());
}
```

```sh run-project
cat > Spawns.java <<'EOF'
public class Spawns {
    public static void main(String[] args) {
        Level.Loaded level = Level.parse(Runner.SAMPLE);
        Tilemap map = level.map();

        System.out.println("spawns found  : " + level.spawns());
        System.out.println("floor glyphs  : " + countIn(Runner.PICTURE, '.'));
        System.out.println("floor tiles   : " + map.count(Tiles.FLOOR));
        System.out.println("difference    : "
                + (map.count(Tiles.FLOOR) - countIn(Runner.PICTURE, '.'))
                + "  (one per spawn)");
        System.out.println();
        System.out.println("--- the cell under each spawn ---");
        for (Level.Spawn spawn : level.spawns()) {
            System.out.println("  " + spawn + " -> " + Tiles.name(map.at(spawn.x(), spawn.y()))
                    + ", solid " + map.solidAt(spawn.x(), spawn.y()));
        }
        System.out.println();
        System.out.println("--- an entity is not a tile ---");
        System.out.println("any tile called 'player': "
                + Tiles.all().stream().anyMatch(tile -> tile.name().equals("player")));
    }

    static int countIn(String text, char glyph) {
        int n = 0;
        for (int i = 0; i < text.length(); i++) {
            if (text.charAt(i) == glyph) {
                n++;
            }
        }
        return n;
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Spawns.java
java -cp out Spawns
```

```text
spawns found  : [player at (4, 4), enemy at (5, 4)]
floor glyphs  : 22
floor tiles   : 24
difference    : 2  (one per spawn)

--- the cell under each spawn ---
  player at (4, 4) -> floor, solid false
  enemy at (5, 4) -> floor, solid false

--- an entity is not a tile ---
any tile called 'player': false
```

`floor glyphs : 22` against `floor tiles : 24`, and the difference is exactly the number of spawns.
That is not a rounding error; it is the loader doing its job. The cell under the player is floor and not
solid, which is the property a game depends on -- a spawn inside a solid tile is a player who cannot
move, and the failure is total and immediate.

`any tile called 'player': false` is the other half of the same claim. There is no player tile. If you
are tempted to add one so that the grid can hold everything, notice what you would then need: a second
grid, or a nullable entity reference per cell, or a convention that tile id 7 means "player, unless
there is also an entity here". All three are worse than a list.

The consequence for the round trip is worth stating plainly: **`render()` gives back a picture that is
not the picture you wrote**, and it is right to. `@` came back as `.`. A level file is a *notation*, and
the thing it denotes is a map plus a list of spawns; the notation is not the model.

## A level that is not a level

Eight malformed documents, eight refusals, and every message names the line or the coordinate:

```sh run-project
cat > Ragged.java <<'EOF'
public class Ragged {
    static final String LEGEND = ". = 1\n# = 2\n~ = 3\n+ = 4\n@ = player\ne = enemy";

    public static void main(String[] args) {
        show("one row short", level(
                "##########",
                "#........#",
                "#..~~~~..#",
                "#..~~~~..#",
                "#...@e..#",
                "####+#####"));

        show("one row long", level(
                "##########",
                "#........#",
                "#..~~~~..#",
                "#..~~~~..#",
                "#...@e...#",
                "####+#####x"));

        show("a blank line inside the map", level(
                "##########",
                "#........#",
                "",
                "#..~~~~..#",
                "#...@e...#",
                "####+#####"));

        show("a character the legend never defined", level(
                "##########",
                "#........#",
                "#..~~~~..#",
                "#..~~~~..#",
                "#...@X...#",
                "####+#####"));

        show("no map: line at all",
                LEGEND + "\n##########\n#........#\n");

        show("a legend line that is not one",
                ". = 1\n# = 2\n~ = 2x\nmap:\n###\n###\n");

        show("an id that is not a tile",
                ". = 1\n# = 9\nmap:\n###\n###\n");

        show("a glyph defined twice",
                ". = 1\n. = 2\nmap:\n###\n###\n");
    }

    static String level(String... rows) {
        return LEGEND + "\nmap:\n" + String.join("\n", rows) + "\n";
    }

    static void show(String what, String document) {
        System.out.println("--- " + what + " ---");
        try {
            Level.parse(document);
            System.out.println("  accepted: a level that is not the level you wrote");
        } catch (Level.FormatException e) {
            System.out.println("  refused : " + e.getMessage());
        }
        System.out.println();
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Ragged.java
java -cp out Ragged
```

```text
--- one row short ---
  refused : row 4 is 9 wide, row 0 is 10

--- one row long ---
  refused : row 5 is 11 wide, row 0 is 10

--- a blank line inside the map ---
  refused : row 2 is blank: a map is rows of one length, with no gaps

--- a character the legend never defined ---
  refused : unknown character 'X' at (5, 4)

--- no map: line at all ---
  refused : no 'map:' line: a level is an alphabet, then a picture

--- a legend line that is not one ---
  refused : line 3: '2x' is neither a tile id nor a spawn kind

--- an id that is not a tile ---
  refused : line 2: no tile with id 9

--- a glyph defined twice ---
  refused : glyph '.' is defined twice
```

Read the refusals as a specification. The message you get is the message you would want at 2 a.m.:
`row 4 is 9 wide, row 0 is 10` tells you which row and both widths. `unknown character 'X' at (5, 4)`
gives the coordinate. `no 'map:' line: a level is an alphabet, then a picture` explains the format
instead of complaining about the file.

Three of them are worth dwelling on.

**`row 2 is blank: a map is rows of one length, with no gaps`.** `split("\n", -1)` keeps interior empty
strings -- that is what the `-1` is for, and without it a blank line would vanish and the row *after* it
would silently move up. The blank row is then a zero-width row, and the width check names it. The
tempting "tolerance" of filtering blank lines is exactly how the scenario below happens.

**`line 3: '2x' is neither a tile id nor a spawn kind`.** The loader decides between a tile and a spawn
by asking whether the value is all digits. That is a real decision with a real consequence: a spawn kind
called `3` is not expressible, and the loader says so rather than guessing. Every format has one of these
ambiguities; the ones that bite are the ones nobody wrote down.

**`line 2: no tile with id 9`.** The loader validates the legend against the registry at load time, not
at first use. That is the difference between an error when the level is loaded and an error three
minutes into a playthrough, on the frame the player first touches that tile.

:::danger The glyph the compiler will not convert for you

The level file is text. A tile id is a number. Those are two different things, and Java will not quietly
turn one into the other -- which is a good thing, because the conversion is exactly where a loader
forgets to parse. The registry's lookup is cut down to its signature here so the sketch stands alone:

```java bad
public class Legend {
    /** A tile id, as the registry hands it out. */
    static int of(int id) {
        return id;
    }

    /** A legend line arrives as text; a tile id is a number. */
    static int idOf(String glyph) {
        return switch (glyph) {
            case "." -> 1;
            case "#" -> 2;
            case "~" -> 3;
            default -> of(glyph);
        };
    }
}
```

```text
error: incompatible types: String cannot be converted to int
```

`of` takes an `int`. The `switch` above already handled the three glyphs it knows about, so the `default`
arm is the one that receives "everything else" -- and everything else arrives as a `String`. The error
names the expression and the line:

```text
error: incompatible types: String cannot be converted to int
```

Compare with the mistake next door, which does *not* fail. `Tiles.solid('2')` compiles: a `char` widens
to an `int` silently, so `'2'` becomes 50, and `Tiles.of(50)` throws at runtime with a message about a
tile id nobody typed. The compiler catches the conversion you did not write; it cannot catch the one
that happens by itself.
:::

## The camera is a rectangle

The camera is not a position the player has. It is the window, and the only operation the screen needs
is subtraction: a tile at world `(x, y)` is drawn at screen `(x - camera.x, y - camera.y)`. Everything
else about cameras -- following, dead zones, look-ahead -- is a policy for *choosing* the rectangle, and
none of it changes the arithmetic.

A camera is a `record` of four `int`s with one method that matters:

```java
public Camera clampedTo(int worldW, int worldH) {
    return new Camera(clamp(x, 0, Math.max(0, worldW - w)),
            clamp(y, 0, Math.max(0, worldH - h)), w, h);
}
```

```sh run-project
cat > Cameras.java <<'EOF'
public class Cameras {
    public static void main(String[] args) {
        int worldW = 10;
        int worldH = 6;

        System.out.println("world : " + worldW + "x" + worldH);
        System.out.println();
        System.out.println("asked                              clamped");
        show(new Camera(-3, -2, 6, 4), worldW, worldH);
        show(new Camera(7, 4, 6, 4), worldW, worldH);
        show(new Camera(2, 1, 6, 4), worldW, worldH);
        show(new Camera(0, 0, 20, 20), worldW, worldH);
        System.out.println();
        System.out.println("--- centring on a point ---");
        System.out.println("(4, 4) : " + Camera.centredOn(4, 4, 6, 4, worldW, worldH));
        System.out.println("(9, 5) : " + Camera.centredOn(9, 5, 6, 4, worldW, worldH));
        System.out.println();
        System.out.println("--- a viewport wider than the world ---");
        Camera big = new Camera(0, 0, 20, 20).clampedTo(worldW, worldH);
        Tilemap map = Level.parse(Runner.SAMPLE).map();
        System.out.println("camera       : " + big);
        System.out.println("shows(-1, 0) : " + big.shows(-1, 0));
        System.out.println("shows(0, 0)  : " + big.shows(0, 0));
        System.out.println("shows(9, 5)  : " + big.shows(9, 5));
        System.out.println("shows(10, 5) : " + big.shows(10, 5)
                + "   <- the camera is a rectangle, not a promise about the world");
        System.out.println("tiles it sees: " + map.visibleTo(big)
                + " of " + (map.width() * map.height()));
        System.out.println("tiles drawn  : " + map.drawn(big)
                + "   <- the map's own bounds still clamp the draw");
    }

    static void show(Camera asked, int worldW, int worldH) {
        System.out.printf("%-34s %s%n", asked, asked.clampedTo(worldW, worldH));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Cameras.java
java -cp out Cameras
```

```text
world : 10x6

asked                              clamped
Camera[x=-3, y=-2, w=6, h=4]       Camera[x=0, y=0, w=6, h=4]
Camera[x=7, y=4, w=6, h=4]         Camera[x=4, y=2, w=6, h=4]
Camera[x=2, y=1, w=6, h=4]         Camera[x=2, y=1, w=6, h=4]
Camera[x=0, y=0, w=20, h=20]       Camera[x=0, y=0, w=20, h=20]

--- centring on a point ---
(4, 4) : Camera[x=1, y=2, w=6, h=4]
(9, 5) : Camera[x=4, y=2, w=6, h=4]

--- a viewport wider than the world ---
camera       : Camera[x=0, y=0, w=20, h=20]
shows(-1, 0) : false
shows(0, 0)  : true
shows(9, 5)  : true
shows(10, 5) : true   <- the camera is a rectangle, not a promise about the world
tiles it sees: 60 of 60
tiles drawn  : 60   <- the map's own bounds still clamp the draw
```

The upper bound is `worldW - w`, not `worldW`: a 6-wide window inside a 10-wide world can start at
column 4 at the furthest, because starting at 5 would show columns 5..10 and column 10 does not exist.
Off by one here is the classic "the camera shows one column of nothing at the right edge of the map".

The `Math.max(0, ...)` around it handles the case where the window is *wider than the world*. Then
`worldW - w` is negative, and a plain `clamp(x, 0, negative)` has an empty range -- `Math.min(-2, x)`
followed by `Math.max(0, ...)` happens to survive, but only because the outer clamp is doing the work
twice. Saying `Math.max(0, ...)` makes the intent explicit: when the world is narrower than the window,
the only legal camera position is 0, and the letterbox is the window's problem.

`centredOn` shows the order that matters: **centre, then clamp.** Centring computes `worldX - w / 2`,
which is off the edge near any border; clamping puts it back. Doing it the other way round clamps a
position you then move.

And the wide viewport, where `shows(10, 5)` is `true` on a 10-wide world. That is not a bug -- `shows` is
a question about the *camera rectangle*, not about the world. The world's own bounds are enforced by
`drawn` and by `Tilemap.draw`, and the transcript shows both answering 60 of 60. Two different questions,
two different methods, and a camera that is allowed to be bigger than the map.

## Parallax, and the division that does not wrap

A background that scrolls at half the speed of the foreground is one line:

```java
public int parallax(int divisor) {
    return Math.floorDiv(x, divisor);
}
```

The stutter you will notice is not a bug. At one pixel of camera per frame, a half-speed layer advances
one pixel every *two* frames, because that is what half speed is. If you want it to look smooth, the
fix is to move the camera in finer units -- sub-pixel or fixed-point positions -- not to round the layer
differently.

The bug is the wrap. An 8-tile layer cannot cover a 6-tile screen from one offset, so you draw it twice,
at `off` and at `off - 8`, and the offset has to be in `[0, 8)`. Getting it there is where `%` is wrong:

```text
camX  p   -p % 8   floorMod(-p, 8)   unlit pixels: with %   with floorMod
0     0   0         0                 0                  0
6     3   -3        5                 4                  0
12    6   -6        2                 16                 0
14    7   -7        1                 20                 0
22    11  -3        5                 4                  0
```

```sh run-project
cat > Parallax.java <<'EOF'
public class Parallax {
    static final int LAYER = 8;
    static final int VIEW = 6;
    static final int ROWS = 4;

    public static void main(String[] args) {
        System.out.println("a background layer " + LAYER + " tiles wide, a view " + VIEW + " wide");
        System.out.println();
        System.out.println("camX  p   -p % 8   floorMod(-p, 8)   unlit pixels: with %   with floorMod");
        for (int camX = 0; camX <= 24; camX += 2) {
            int p = new Camera(camX, 0, VIEW, ROWS).parallax(2);
            System.out.printf("%-5d %-3d %-9d %-17d %-18d %d%n",
                    camX, p, -p % LAYER, Math.floorMod(-p, LAYER),
                    unlit(-p % LAYER), unlit(Math.floorMod(-p, LAYER)));
        }
        System.out.println();
        System.out.println("with %, the layer slides off to the left and never comes back round:");
        System.out.println("a negative remainder is not a wrapped offset.");
    }

    /** Draw the layer at an offset and one layer to its left, then count the holes. */
    static int unlit(int offset) {
        Canvas canvas = new Canvas(VIEW, ROWS);
        canvas.clear();
        drawLayer(canvas, offset);
        drawLayer(canvas, offset - LAYER);
        return VIEW * ROWS - canvas.lit();
    }

    static void drawLayer(Canvas canvas, int offset) {
        for (int x = 0; x < LAYER; x++) {
            int colour = x == 0 ? 0x804020 : 0x203040;
            for (int y = 0; y < ROWS; y++) {
                canvas.set(offset + x, y, colour);
            }
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Parallax.java
java -cp out Parallax
```

```text
a background layer 8 tiles wide, a view 6 wide

camX  p   -p % 8   floorMod(-p, 8)   unlit pixels: with %   with floorMod
0     0   0         0                 0                  0
2     1   -1        7                 0                  0
4     2   -2        6                 0                  0
6     3   -3        5                 4                  0
8     4   -4        4                 8                  0
10    5   -5        3                 12                 0
12    6   -6        2                 16                 0
14    7   -7        1                 20                 0
16    8   0         0                 0                  0
18    9   -1        7                 0                  0
20    10  -2        6                 0                  0
22    11  -3        5                 4                  0
24    12  -4        4                 8                  0

with %, the layer slides off to the left and never comes back round:
a negative remainder is not a wrapped offset.
```

Java's `%` returns a remainder with the sign of the *dividend*. So `-p % 8` for a positive `p` is in
`(-8, 0]` -- never `[0, 8)`. A negative offset means the layer is drawn starting to the *left* of the
screen, and the layer's own left edge is off-screen, so nothing covers the right-hand columns. The
transcript's last-but-one column is the size of the hole: 0 pixels for three camera positions, then 4,
8, 12, 16, 20 as the camera moves further, then back to 0 when the offset happens to come round to zero
again. Five of every eight camera positions leave a gap.

`Math.floorMod` is `%` with the sign of the *divisor*, so `floorMod(-p, 8)` is in `[0, 8)` for every
`p`, positive or negative. The last column of the transcript is zero all the way down.

That is the whole fix, and it is one method call. The reason it is worth a section is that the *wrong*
version looks right: `-p % 8` reads like "wrap the offset into the layer", it type-checks, it works for
the first three camera positions, and the hole it leaves is off to the right of a background nobody is
looking at yet.

## Draw what the camera can see

A tilemap is dense, so drawing all of it is a loop over every tile in the level whether the camera can
see it or not. On a 60x40 map that is 2400 tiles a frame for a camera that can see 300 of them.

```sh run-project
cat > Cull.java <<'EOF'
public class Cull {
    public static void main(String[] args) {
        Level.Loaded level = Level.parse(Runner.SAMPLE);
        Tilemap sample = level.map();
        System.out.println("sample map : " + sample.width() + "x" + sample.height()
                + " = " + (sample.width() * sample.height()) + " tiles");

        Tilemap big = new Tilemap(60, 40);
        for (int y = 0; y < big.height(); y++) {
            for (int x = 0; x < big.width(); x++) {
                boolean edge = x == 0 || y == 0
                        || x == big.width() - 1 || y == big.height() - 1;
                big.set(x, y, edge ? Tiles.WALL : Tiles.FLOOR);
            }
        }

        int total = big.width() * big.height();
        Camera camera = new Camera(10, 8, 20, 15);
        System.out.println("big map    : " + big.width() + "x" + big.height()
                + " = " + total + " tiles");
        System.out.println("camera     : " + camera);
        System.out.println();
        System.out.println("visibleTo  : " + big.visibleTo(camera)
                + " tiles, after testing all " + total);
        System.out.println("drawn      : " + big.drawn(camera)
                + " tiles, after testing " + (camera.w() * camera.h()));
        System.out.println("same answer: " + (big.visibleTo(camera) == big.drawn(camera)));
        System.out.println();
        System.out.println("--- the naive count asks " + total + " questions to keep "
                + big.drawn(camera) + " tiles ---");

        Canvas canvas = new Canvas(camera.w() * 2, camera.h() * 2);
        canvas.clear();
        big.draw(canvas, camera, 2);
        System.out.println("canvas     : " + canvas.width() + "x" + canvas.height()
                + ", lit " + canvas.lit() + " of " + (canvas.width() * canvas.height()));
        System.out.println("(0, 0)     : " + Canvas.hex(canvas.get(0, 0))
                + "  <- world (10, 8), an interior floor tile");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Cull.java
java -cp out Cull
```

```text
sample map : 10x6 = 60 tiles
big map    : 60x40 = 2400 tiles
camera     : Camera[x=10, y=8, w=20, h=15]

visibleTo  : 300 tiles, after testing all 2400
drawn      : 300 tiles, after testing 300
same answer: true

--- the naive count asks 2400 questions to keep 300 tiles ---
canvas     : 40x30, lit 1200 of 1200
(0, 0)     : 0x2e3440  <- world (10, 8), an interior floor tile
```

`visibleTo` and `drawn` return the same number and are not the same algorithm. `visibleTo` iterates the
whole grid and asks the camera about each tile: 2400 questions, 300 yeses. `drawn` computes the
rectangle where the two agree -- `max(0, camera.x)` to `min(width, camera.right())` -- and iterates only
that: 300 questions, 300 yeses.

The lesson is not that 2400 is slow. It is that **the cost of a loop is the number of iterations you
wrote, not the number of items you kept**, and the two diverge by the ratio of the map to the view. At
60x40 the ratio is 8. At 600x400 it is 800, and the difference between the two is the difference between
a game and a slideshow. Chapter 56 measures this properly; here it is enough to notice that the answer
was available without asking 2100 questions you already knew the answer to.

:::scenario The gap in the wall that the file does not show

A level is authored by hand, and a hand types a row one character short roughly once a session. Suppose
the loader takes the tolerant route -- pad the short row instead of refusing it -- because "a loader
should be liberal in what it accepts". Here is the same six rows, and the walk along the right-hand
edge:

```sh run-project
cat > Scenario.java <<'EOF'
public class Scenario {
    static final String[] ROWS = {
        "##########",
        "#........#",
        "#..~~~~..#",
        "#........#",
        "#.......#",
        "##########",
    };

    /** The tolerant loader: pad the short row instead of refusing it. */
    static Tilemap load(String[] rows) {
        int width = rows[0].length();
        Tilemap map = new Tilemap(width, rows.length);
        for (int y = 0; y < rows.length; y++) {
            for (int x = 0; x < rows[y].length(); x++) {
                map.set(x, y, rows[y].charAt(x) == '#' ? Tiles.WALL : Tiles.FLOOR);
            }
        }
        return map;
    }

    public static void main(String[] args) {
        System.out.println("the level file, as written:");
        for (String row : ROWS) {
            System.out.println("  " + row + "   (" + row.length() + " wide)");
        }
        System.out.println();

        Tilemap map = load(ROWS);
        System.out.println("the tolerant loader accepts it as " + map.width() + "x" + map.height());
        System.out.println();
        System.out.println("--- walk the right-hand edge, row by row ---");
        for (int y = 0; y < map.height(); y++) {
            System.out.println("  (9, " + y + ") is " + Tiles.name(map.at(9, y))
                    + ", solid " + map.solidAt(9, y));
        }
        System.out.println();
        System.out.println("row 4 is the way out, and no line of the file says so.");
        System.out.println();
        System.out.println("--- the same rows, through the loader that refuses ---");
        String document = ". = 1\n# = 2\n~ = 3\nmap:\n" + String.join("\n", ROWS) + "\n";
        try {
            Level.parse(document);
            System.out.println("  accepted");
        } catch (Level.FormatException e) {
            System.out.println("  refused: " + e.getMessage());
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Scenario.java
java -cp out Scenario
```

```text
the level file, as written:
  ##########   (10 wide)
  #........#   (10 wide)
  #..~~~~..#   (10 wide)
  #........#   (10 wide)
  #.......#   (9 wide)
  ##########   (10 wide)

the tolerant loader accepts it as 10x6

--- walk the right-hand edge, row by row ---
  (9, 0) is wall, solid true
  (9, 1) is wall, solid true
  (9, 2) is wall, solid true
  (9, 3) is wall, solid true
  (9, 4) is empty, solid false
  (9, 5) is wall, solid true

row 4 is the way out, and no line of the file says so.

--- the same rows, through the loader that refuses ---
  refused: row 4 is 9 wide, row 0 is 10
```

The file is ten columns wide in every row but one, and the loader accepted it without complaint. The
padded cell at `(9, 4)` is an empty tile, empty is not solid, and so the right-hand wall of row 4 has a
hole in it. Everything else works: the map loads, the tile queries answer, collision is correct, and the
player walks out of the level through a gap that no line of the file describes.

The reason this is worse than a crash is the reason the whole chapter exists. The tolerant loader did not
lose information -- it *invented* a tile. And because the invented tile is empty, and empty is not drawn,
the rendered frame looks exactly like a frame with a wall in it. The bug is invisible in the map, in the
render, and in every count; it is visible only to a player who walks right in row 4.

The refusal at the bottom of the transcript is the same file through the loader that checks. One line of
validation, and the level is refused with the row number and both widths.

The generalisable rule: **a format's job is to reject, and a loader that accepts everything accepts the
mistakes too.** The temptation is always the same -- "be liberal, the author meant well" -- and the cost
is always the same: you can no longer tell a level that is correct from a level that is nearly correct.
Chapter 28 made the same call when its JSON parser refused a trailing comma rather than guessing where
the object ended.

:::solution
1. **Refuse, and say where.** The message must name the row and both widths. `row 4 is 9 wide, row 0 is
   10` is actionable in a way that `ArrayIndexOutOfBoundsException: Index 9 out of bounds for length 9`
   is not -- the exception names an index in a padded array you cannot see.
2. **Validate at load, not at use.** A level with an unknown tile id should fail when it is loaded, not
   on the frame the player first touches that tile. The registry is right there; ask it.
3. **Do not normalise silently.** Trimming, padding, dropping blank lines and lower-casing glyphs are all
   the same mistake wearing different clothes. If a document needs normalising, say so in the message and
   make the author do it.
4. **The alternative is a level editor.** If hand-editing a text file is too error-prone for your team,
   the fix is a tool that writes the file, not a loader that forgives the file.
:::

## Key takeaways

- A tile is an id, not a boolean. The id is a number and the registry is the only place that says what
  it means, so a tile can gain a name, a colour, a cost and a `solid` flag without the grid changing.
- Out of bounds is a tile, not an exception. `at` returns the wall id outside the grid, which is Chapter
  43's rule expressed once instead of in three methods.
- An unknown tile id throws rather than defaulting. A default is a guess, and the guess that hides an
  authoring error is the one that costs you an afternoon.
- A level is a document: an alphabet, a marker, a picture. The alphabet belongs to the level, so the same
  map can be written with different glyphs and load to the same tiles.
- `strip()` the document before splitting it. An editor writes a trailing newline, and `split` turns that
  into a final empty row.
- The width comes from row 0 and every other row is checked against it. A ragged map has no width, and
  guessing one either crashes or invents tiles.
- Entities are not tiles. A spawn glyph is lifted out of the picture and replaced with floor, so the
  loaded map is not the picture you wrote and should not be.
- `render()` round-trips the *map*, not the file. The notation and the model are different things.
- A camera is a rectangle into world space. Drawing is world minus camera, and everything else about
  cameras is a policy for choosing the rectangle.
- Clamp the camera to `worldW - w`, with `Math.max(0, ...)` for a window wider than the world. Centre
  first, clamp second.
- `%` takes the sign of the dividend, so a wrap built on it does not wrap for negative inputs. `floorMod`
  takes the sign of the divisor, and that is the difference between a parallax layer and a hole.
- Culling is not an optimisation of the drawing loop; it is a different loop. 2400 questions and 300
  questions have the same answer and not the same cost.

## Practice

- [ ] Add a `chest` tile to the registry (a new id, a name, a colour, not solid) and use it in a level.
      Report how many places in the program had to change, and what would have had to change if the grid
      still held booleans.
- [ ] Write `cull(camera, worldW, worldH)` returning a record `Rect(x, y, w, h)`, and prove that it
      agrees with `drawn` on a 60x40 map for ten camera positions including four that hang off the edge.
- [ ] Build a two-layer scene: a background tilemap and a foreground one, drawn in that order. Explain
      why the naive version erases the background, and fix it.
- [ ] Draw a level smaller than the viewport and count the unlit pixels. Then explain what
      `Math.min(width, camera.right())` is doing in the draw loop, and what happens without it.

## Solutions

:::solution Exercise 1
```sh run-project
cat > Sol1.java <<'EOF'
public class Sol1 {
    public static void main(String[] args) {
        Tilemap map = Level.parse(Runner.SAMPLE).map();

        System.out.println("row 4, from x = 1, walking right:");
        System.out.println("  stops at x = " + walk(map, 4, 1, 1) + ", against the wall at x = 9");
        System.out.println();
        System.out.println("row 2, from x = 1, walking right:");
        System.out.println("  stops at x = " + walk(map, 2, 1, 1) + ", through the water and on to the same wall");
        System.out.println();
        System.out.println("row 5, from x = 5, walking left:");
        System.out.println("  stops at x = " + walk(map, 5, 5, -1) + ", against the door at x = 4");
        System.out.println();
        System.out.println("--- what stopped each walk ---");
        System.out.println("(9, 4) : " + Tiles.name(map.at(9, 4))
                + ", solid " + map.solidAt(9, 4));
        System.out.println("(9, 2) : " + Tiles.name(map.at(9, 2))
                + ", solid " + map.solidAt(9, 2));
        System.out.println("(4, 5) : " + Tiles.name(map.at(4, 5))
                + ", solid " + map.solidAt(4, 5));
        System.out.println();
        System.out.println("--- and the water it walked straight through ---");
        System.out.println("(5, 2) : " + Tiles.name(map.at(5, 2))
                + ", solid " + map.solidAt(5, 2));
    }

    static int walk(Tilemap map, int y, int from, int step) {
        int x = from;
        while (!map.solidAt(x + step, y)) {
            x += step;
        }
        return x;
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sol1.java
java -cp out Sol1
```

```text
row 4, from x = 1, walking right:
  stops at x = 8, against the wall at x = 9

row 2, from x = 1, walking right:
  stops at x = 8, through the water and on to the same wall

row 5, from x = 5, walking left:
  stops at x = 5, against the door at x = 4

--- what stopped each walk ---
(9, 4) : wall, solid true
(9, 2) : wall, solid true
(4, 5) : door, solid true

--- and the water it walked straight through ---
(5, 2) : water, solid false
```

The walk is the test, and it says something the tile names do not: the player stops at the same `x` in
row 2 as in row 4, and row 2 is four tiles of water. Water is a *name*, not a property; `solidAt` is the
property, and it answers false for water and true for the door.

That distinction is the whole reason the registry exists. A `boolean[][]` could have told you row 2 was
walkable, but it could not have told you it was water, and the moment you want water to slow the player
down -- or drown them, or reflect a light off it -- you need the name as well as the flag.
:::

:::solution Exercise 2
```sh run-project
cat > Sol2.java <<'EOF'
public class Sol2 {
    record Rect(int x, int y, int w, int h) {
        int size() {
            return w * h;
        }
    }

    static Rect cull(Camera camera, int worldW, int worldH) {
        int x0 = Math.max(0, camera.x());
        int y0 = Math.max(0, camera.y());
        int x1 = Math.min(worldW, camera.right());
        int y1 = Math.min(worldH, camera.bottom());
        return new Rect(x0, y0, Math.max(0, x1 - x0), Math.max(0, y1 - y0));
    }

    public static void main(String[] args) {
        Tilemap big = new Tilemap(60, 40);
        for (int y = 0; y < big.height(); y++) {
            for (int x = 0; x < big.width(); x++) {
                boolean edge = x == 0 || y == 0
                        || x == big.width() - 1 || y == big.height() - 1;
                big.set(x, y, edge ? Tiles.WALL : Tiles.FLOOR);
            }
        }

        Camera camera = new Camera(10, 8, 20, 15);
        System.out.println("map       : " + big.width() + "x" + big.height()
                + " = " + (big.width() * big.height()) + " tiles");
        System.out.println("camera    : " + camera);
        System.out.println();
        System.out.println("culled    : " + cull(camera, big.width(), big.height())
                + ", size " + cull(camera, big.width(), big.height()).size());
        System.out.println("visibleTo : " + big.visibleTo(camera));
        System.out.println("drawn     : " + big.drawn(camera));
        System.out.println();
        System.out.println("--- off the edge, where the clamp earns its keep ---");
        Camera over = new Camera(55, 35, 20, 15);
        System.out.println("camera    : " + over);
        System.out.println("culled    : " + cull(over, big.width(), big.height())
                + ", size " + cull(over, big.width(), big.height()).size());
        System.out.println("drawn     : " + big.drawn(over));
        System.out.println("a camera is " + (over.w() * over.h()) + " tiles; "
                + ((over.w() * over.h()) - big.drawn(over)) + " of them are past the map");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sol2.java
java -cp out Sol2
```

```text
map       : 60x40 = 2400 tiles
camera    : Camera[x=10, y=8, w=20, h=15]

culled    : Rect[x=10, y=8, w=20, h=15], size 300
visibleTo : 300
drawn     : 300

--- off the edge, where the clamp earns its keep ---
camera    : Camera[x=55, y=35, w=20, h=15]
culled    : Rect[x=55, y=35, w=5, h=5], size 25
drawn     : 25
a camera is 300 tiles; 275 of them are past the map
```

`cull` is four `Math` calls and a record, and it agrees with `drawn` because it *is* `drawn` with the
arithmetic factored out. The interesting row is the second camera: asked for 20x15 at `(55, 35)` on a
60x40 map, it can only have 5 columns and 5 rows, so 25 of its 300 tiles exist. The clamp and the cull
are the same computation seen from two sides -- one decides where the camera may be, the other decides
what it can therefore see.
:::

:::solution Exercise 3
```sh run-project
cat > Sol3.java <<'EOF'
public class Sol3 {
    /** Drawing a layer means drawing the tiles that are something. */
    static void drawOver(Tilemap map, Canvas canvas, Camera camera, int scale) {
        for (int y = Math.max(0, camera.y()); y < Math.min(map.height(), camera.bottom()); y++) {
            for (int x = Math.max(0, camera.x()); x < Math.min(map.width(), camera.right()); x++) {
                int id = map.at(x, y);
                if (id != Tiles.EMPTY) {
                    canvas.rect((x - camera.x()) * scale, (y - camera.y()) * scale,
                            scale, scale, Tiles.colour(id));
                }
            }
        }
    }

    public static void main(String[] args) {
        Tilemap back = new Tilemap(6, 3);
        Tilemap front = new Tilemap(6, 3);
        for (int x = 0; x < 6; x++) {
            for (int y = 0; y < 3; y++) {
                back.set(x, y, Tiles.WATER);
            }
        }
        front.set(2, 1, Tiles.WALL);
        front.set(3, 1, Tiles.WALL);

        Camera camera = new Camera(0, 0, 6, 3);

        Canvas naive = new Canvas(6, 3);
        naive.clear();
        back.draw(naive, camera, 1);
        front.draw(naive, camera, 1);
        System.out.println("--- background, then foreground, drawn naively ---");
        System.out.println("(0, 0) : " + Canvas.hex(naive.get(0, 0))
                + "  <- empty is a tile with a colour, and it erased the water");
        System.out.println("(2, 1) : " + Canvas.hex(naive.get(2, 1)));

        Canvas layered = new Canvas(6, 3);
        layered.clear();
        drawOver(back, layered, camera, 1);
        drawOver(front, layered, camera, 1);
        System.out.println();
        System.out.println("--- the same two layers, drawing only what is something ---");
        System.out.println("(0, 0) : " + Canvas.hex(layered.get(0, 0)) + "  <- water, still there");
        System.out.println("(2, 1) : " + Canvas.hex(layered.get(2, 1)) + "  <- wall, on top");
        System.out.println("lit    : " + layered.lit() + " of " + (layered.width() * layered.height()));
        System.out.println();
        System.out.println("--- a background that scrolls at half speed ---");
        for (int camX = 0; camX <= 8; camX += 2) {
            Camera moving = new Camera(camX, 0, 6, 3);
            System.out.println("  camera x " + camX
                    + " -> background " + moving.parallax(2)
                    + ", foreground " + moving.parallax(1));
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sol3.java
java -cp out Sol3
```

```text
--- background, then foreground, drawn naively ---
(0, 0) : 0x101820  <- empty is a tile with a colour, and it erased the water
(2, 1) : 0x8f6f4a

--- the same two layers, drawing only what is something ---
(0, 0) : 0x2f6f9f  <- water, still there
(2, 1) : 0x8f6f4a  <- wall, on top
lit    : 18 of 18

--- a background that scrolls at half speed ---
  camera x 0 -> background 0, foreground 0
  camera x 2 -> background 1, foreground 2
  camera x 4 -> background 2, foreground 4
  camera x 6 -> background 3, foreground 6
  camera x 8 -> background 4, foreground 8
```

The naive version draws the foreground's *empty* tiles too, and an empty tile has a colour. So the
foreground paints `0x101820` over the whole canvas and the water is gone -- not blended, not skipped,
overwritten. `EMPTY` is a tile like any other and `draw` is right to draw it; the bug is in the caller,
which wanted "draw the tiles that are something".

`drawOver` is that caller. It skips `Tiles.EMPTY` and leaves the layer below visible, and the pixel at
`(0, 0)` is water again while `(2, 1)` is still the wall on top. This is the same idea as the level
loader's spawn rule: a glyph that means "nothing here" has to be handled by the code that understands
the layer, not by a colour that happens to look like the background.
:::

:::solution Exercise 4
```sh run-project
cat > Sol4.java <<'EOF'
public class Sol4 {
    public static void main(String[] args) {
        Level.Loaded level = Level.parse(String.join("\n",
                ". = 1",
                "# = 2",
                "map:",
                "####",
                "#..#",
                "####"));
        Tilemap map = level.map();
        System.out.println("the level is " + map.width() + "x" + map.height());

        Camera camera = new Camera(0, 0, 6, 5).clampedTo(map.width(), map.height());
        System.out.println("camera    : " + camera + "   (6x5 asked for)");
        System.out.println("visibleTo : " + map.visibleTo(camera)
                + " of " + (map.width() * map.height()));
        System.out.println("drawn     : " + map.drawn(camera));
        System.out.println();

        Canvas canvas = new Canvas(6, 5);
        canvas.clear();
        map.draw(canvas, camera, 1);
        System.out.println("the frame, as a silhouette -- '#' is a tile of any kind, '.' is nothing drawn:");
        for (String row : canvas.rows()) {
            System.out.println("  " + row);
        }
        System.out.println();
        System.out.println("lit " + canvas.lit() + " of " + (canvas.width() * canvas.height())
                + ": the rest is letterbox, and it is not a bug.");
        System.out.println();
        System.out.println("the silhouette cannot tell the wall from the floor, so ask for colours:");
        System.out.println("  (0, 1) : " + Canvas.hex(canvas.get(0, 1)) + "  <- wall");
        System.out.println("  (1, 1) : " + Canvas.hex(canvas.get(1, 1)) + "  <- floor");
        System.out.println("  (4, 1) : " + Canvas.hex(canvas.get(4, 1)) + "  <- past the map: never drawn");
        System.out.println();
        System.out.println("--- what Math.min(width, camera.right()) is doing ---");
        System.out.println("camera.right() = " + camera.right()
                + ", map width = " + map.width()
                + ", so the draw loop stops at " + Math.min(map.width(), camera.right()));
        System.out.println("without the min it would ask for tile ("
                + (camera.right() - 1) + ", 0), which is off the map.");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sol4.java
java -cp out Sol4
```

```text
the level is 4x3
camera    : Camera[x=0, y=0, w=6, h=5]   (6x5 asked for)
visibleTo : 12 of 12
drawn     : 12

the frame, as a silhouette -- '#' is a tile of any kind, '.' is nothing drawn:
  ####..
  ####..
  ####..
  ......
  ......

lit 12 of 30: the rest is letterbox, and it is not a bug.

the silhouette cannot tell the wall from the floor, so ask for colours:
  (0, 1) : 0x8f6f4a  <- wall
  (1, 1) : 0x2e3440  <- floor
  (4, 1) : 0x000000  <- past the map: never drawn

--- what Math.min(width, camera.right()) is doing ---
camera.right() = 6, map width = 4, so the draw loop stops at 4
without the min it would ask for tile (5, 0), which is off the map.
```

The silhouette cannot tell the wall from the floor, because `rows()` answers "was anything drawn here",
and a floor tile was drawn. That is not a defect in `rows()` -- a frame's silhouette is exactly what you
want when you are checking a sprite's shape -- but it is the wrong tool for "is this pixel the right
colour". Ask `get` for that, and the three hex values separate wall, floor and never-drawn.

`Math.min(map.width(), camera.right())` is what stops the draw loop at column 4 instead of asking for
column 5. Without it, `at(5, 0)` would still answer -- out of bounds is wall, so it would not throw --
and the loop would quietly draw a wall that is not in the level, one column past the edge, forever. The
`min` is not a safety check against a crash; it is what keeps the letterbox from being filled in.
:::
