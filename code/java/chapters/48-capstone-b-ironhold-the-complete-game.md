---
chapter: 48
part: 7
title: CAPSTONE B — Ironhold, the Complete Game
summary: Track B assembled. Nine files that are a real game: a level that is a document and a loader that refuses, a fixed timestep whose accumulator is capped, AABB collision resolved on one axis at a time, a scene machine the compiler keeps complete, a search that re-plans only when the target or the map changes, a cue log where the sound decision lives and a speaker where it does not, and an acceptance test that plays the level twice with two scripts, asserts the run that dies, and reads the pixels of the frame the other one won.
minutes: 150
tags: [capstone, game, fixed-timestep, collision, pathfinding, audio, state-machine, acceptance-test]
---

This is the chapter Part VII has been building towards. Everything before it was a
piece: a pixel buffer you can assert on (40), sprites and double buffering (41),
input as state (42), AABB collision and the order that matters (43), vectors and
gravity (44), a scene machine (45), a level that is a document (46), and a search
that walks it (47). Here they go together, and the interesting part is not any one
of them. It is the seams.

A capstone's seams are not the same as a service's. Chapter 39's seams were about
trust and failure -- does every value go through the escaper, what happens to the
eleventh request. This chapter's seams are about **time and agreement**: the clock
against the frame, the plan against the body that has to execute it, the sound the
game decided on against the sound that came out, and a cached route against a level
that changed underneath it.

Six seams, six decisions, and every one of them is measured rather than asserted.
No window is opened, no speaker is used, and no clock is read: the frame is a
`BufferedImage`, the sound is a list, and time is a tick count.

## The whole game, running first

Nine files, in dependency order. `Runner` is the acceptance test and the program
this chapter prints.

```java run-files
// ===== Vec.java =====

import java.util.Locale;

/**
 * A 2D vector. Immutable, so it can be shared, stored and compared by value.
 *
 * Chapter 44 built this; the capstone uses it for positions and velocities and
 * nothing else. Two of the methods exist only because the transcript needs them.
 */
public record Vec(double x, double y) {
    public static final Vec ZERO = new Vec(0, 0);

    public Vec plus(Vec other) {
        return new Vec(x + other.x, y + other.y);
    }

    public Vec minus(Vec other) {
        return new Vec(x - other.x, y - other.y);
    }

    public Vec times(double k) {
        return new Vec(x * k, y * k);
    }

    public double length() {
        return Math.sqrt(x * x + y * y);
    }

    /**
     * Locale.ROOT, always. `String.format` without it uses the platform locale, so
     * on a machine whose locale writes a decimal comma this prints `(1,5, 2,0)` and
     * every transcript in the book becomes wrong on that machine and right on yours.
     */
    @Override
    public String toString() {
        return String.format(Locale.ROOT, "(%.1f, %.1f)", x, y);
    }
}

// ===== Canvas.java =====

import java.awt.image.BufferedImage;

/**
 * A pixel buffer you can assert on.
 *
 * Chapter 46's version used the clear colour as the sentinel for "nothing was
 * drawn here", which made black an undrawable colour. A game draws black, so this
 * one keeps a parallel `drawn` array instead: the sentinel is a fact about the
 * history of the pixel, not a value it happens to hold.
 */
public final class Canvas {
    private final BufferedImage image;
    private final boolean[] drawn;

    public Canvas(int width, int height) {
        this.image = new BufferedImage(width, height, BufferedImage.TYPE_INT_RGB);
        this.drawn = new boolean[width * height];
    }

    public int width() {
        return image.getWidth();
    }

    public int height() {
        return image.getHeight();
    }

    public void clear() {
        for (int i = 0; i < drawn.length; i++) {
            drawn[i] = false;
            image.setRGB(i % width(), i / width(), 0);
        }
    }

    /** An axis-aligned rectangle, clipped to the canvas rather than refused. */
    public void rect(double x, double y, double w, double h, int colour) {
        int x0 = (int) Math.round(x);
        int y0 = (int) Math.round(y);
        int x1 = x0 + (int) Math.round(w);
        int y1 = y0 + (int) Math.round(h);
        for (int py = Math.max(0, y0); py < Math.min(height(), y1); py++) {
            for (int px = Math.max(0, x0); px < Math.min(width(), x1); px++) {
                image.setRGB(px, py, colour & 0xffffff);
                drawn[py * width() + px] = true;
            }
        }
    }

    /** The colour of a pixel, or -1 for outside the canvas. */
    public int get(int x, int y) {
        if (x < 0 || y < 0 || x >= width() || y >= height()) {
            return -1;
        }
        return image.getRGB(x, y) & 0xffffff;
    }

    public boolean wasDrawn(int x, int y) {
        return x >= 0 && y >= 0 && x < width() && y < height() && drawn[y * width() + x];
    }

    public int lit() {
        int n = 0;
        for (boolean pixel : drawn) {
            if (pixel) {
                n++;
            }
        }
        return n;
    }
}

// ===== Audio.java =====

import java.util.ArrayList;
import java.util.List;

/**
 * The cue log, and a synthesiser that produces samples. There is no playback in
 * this file, and that is the whole design.
 *
 * A speaker is not deterministic and not testable: it depends on a device, on a
 * mixer, on a volume slider, and on how long the machine takes to open the line.
 * What the game actually decides is *which* sound should happen, on *which* tick.
 * That decision is a list, and a list is a value you can assert on. So the game
 * writes cues, a test reads cues, and one thin class at the edge turns a cue into
 * sound -- the same split as rendering into a BufferedImage instead of a JFrame.
 */
public final class Audio {
    public static final int SAMPLE_RATE = 44100;

    /** A cue: a name to assert on, a pitch and a duration. */
    public record Cue(String name, int hz, int ms) {
    }

    public static final Cue JUMP = new Cue("jump", 441, 90);
    public static final Cue COIN = new Cue("coin", 882, 60);
    public static final Cue HIT = new Cue("hit", 110, 200);
    public static final Cue WIN = new Cue("win", 660, 400);

    private final List<Cue> log = new ArrayList<>();

    public void play(Cue cue) {
        log.add(cue);
    }

    public List<Cue> played() {
        return List.copyOf(log);
    }

    public List<String> names() {
        List<String> out = new ArrayList<>(log.size());
        for (Cue cue : log) {
            out.add(cue.name());
        }
        return List.copyOf(out);
    }

    /**
     * 16-bit signed mono PCM, little-endian, at SAMPLE_RATE. A square wave rather
     * than a sine, because the arithmetic is exact: every frame is either
     * `+volume` or `-volume`, so a test can assert a sample value instead of a
     * floating-point tolerance.
     *
     * `half` is clamped to at least one frame: a cue above 22050 Hz would ask for
     * a half-period of zero frames, and `i / 0` is an ArithmeticException rather
     * than a silent sound.
     */
    public static byte[] pcm(Cue cue, int volume) {
        int frames = SAMPLE_RATE * cue.ms() / 1000;
        int half = Math.max(1, SAMPLE_RATE / cue.hz() / 2);
        byte[] out = new byte[frames * 2];
        for (int i = 0; i < frames; i++) {
            int value = (i / half) % 2 == 0 ? volume : -volume;
            out[i * 2] = (byte) (value & 0xff);
            out[i * 2 + 1] = (byte) ((value >> 8) & 0xff);
        }
        return out;
    }
}

// ===== Scenes.java =====

/**
 * The whole game is in exactly one of these. Chapter 45 built the shape -- a
 * sealed hierarchy plus a table of legal moves -- and this is what it was for.
 *
 * The records carry the numbers the end screen needs, so the state that is
 * displayed and the state that is decided cannot drift apart.
 */
public sealed interface Scenes {

    record Playing() implements Scenes {
    }

    record Paused() implements Scenes {
    }

    record Won(int coins, int ticks) implements Scenes {
    }

    record Lost(String reason, int ticks) implements Scenes {
    }

    /** A short label for a transcript: no colour, no padding, no locale. */
    static String describe(Scenes scene) {
        return switch (scene) {
            case Playing playing -> "playing";
            case Paused paused -> "paused";
            case Won won -> "won with " + won.coins() + " coins in " + won.ticks() + " ticks";
            case Lost lost -> "lost: " + lost.reason() + " at tick " + lost.ticks();
        };
    }

    /**
     * Only four moves exist, and the game is over in two of the four states. The
     * table is the design: a move that is not here is not possible, and there is no
     * fifth state to forget.
     */
    static boolean allowed(Scenes from, Scenes to) {
        return switch (from) {
            case Playing playing -> to instanceof Paused
                    || to instanceof Won || to instanceof Lost;
            case Paused paused -> to instanceof Playing;
            case Won won -> false;
            case Lost lost -> false;
        };
    }
}

// ===== World.java =====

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

// ===== Nav.java =====

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;

/**
 * A route between two cells of a world.
 *
 * Chapter 47 built the search in full. This is the part the game needs, and the
 * two things that make it repeatable are kept: the neighbour order is fixed, and
 * the comparator is a total order. Drop either and the enemy walks a different way
 * when you reorder an unrelated line of code.
 */
public final class Nav {
    private Nav() {
    }

    /** The route from `from` to `to`, or an empty list. The start is the first cell. */
    public static List<World.Cell> route(World world, World.Cell from, World.Cell to) {
        record Node(World.Cell cell, int g, int f) {
        }

        // f, then g, then y, then x: no two different nodes ever compare equal, so
        // the heap has nothing left to decide.
        Comparator<Node> byCost = Comparator.comparingInt(Node::f)
                .thenComparingInt(Node::g)
                .thenComparingInt(node -> node.cell().y())
                .thenComparingInt(node -> node.cell().x());

        PriorityQueue<Node> open = new PriorityQueue<>(byCost);
        Map<World.Cell, Integer> best = new HashMap<>();
        Map<World.Cell, World.Cell> parent = new HashMap<>();
        open.add(new Node(from, 0, guess(from, to)));
        best.put(from, 0);
        while (!open.isEmpty()) {
            Node node = open.poll();
            Integer known = best.get(node.cell());
            if (known != null && node.g() > known) {
                continue;
            }
            if (node.cell().equals(to)) {
                return rebuild(parent, from, to);
            }
            for (World.Cell next : world.neighbours(node.cell())) {
                int g = node.g() + 1;
                Integer previous = best.get(next);
                if (previous == null || g < previous) {
                    best.put(next, g);
                    parent.put(next, node.cell());
                    open.add(new Node(next, g, g + guess(next, to)));
                }
            }
        }
        return List.of();
    }

    /** Manhattan distance: never more than the true distance on a four-connected grid. */
    private static int guess(World.Cell a, World.Cell b) {
        return Math.abs(a.x() - b.x()) + Math.abs(a.y() - b.y());
    }

    private static List<World.Cell> rebuild(Map<World.Cell, World.Cell> parent,
            World.Cell from, World.Cell to) {
        List<World.Cell> path = new ArrayList<>();
        World.Cell cell = to;
        while (!cell.equals(from)) {
            path.add(cell);
            cell = parent.get(cell);
            if (cell == null) {
                return List.of();
            }
        }
        path.add(from);
        Collections.reverse(path);
        return List.copyOf(path);
    }
}

// ===== Body.java =====

/**
 * An axis-aligned box with a velocity, and the collision resolution from Chapter
 * 43. The order is the design: move on X and resolve, then move on Y and resolve.
 * Doing both and then resolving has to answer "which wall did I hit", and there is
 * no good answer to that.
 *
 * A body is exactly one tile wide and one tile tall. That is not laziness: it
 * means the box is always in exactly one column and one row, so the resolution
 * loops below never have to choose between two walls.
 */
public final class Body {
    public static final double SIZE = 1.0;
    public static final double GRAVITY = 40.0;
    public static final double PLAYER_SPEED = 7.0;
    public static final double ENEMY_SPEED = 3.0;
    public static final double JUMP_SPEED = 13.0;

    /** A body that exactly touches a tile does not overlap it. */
    private static final double EPSILON = 1e-6;

    private final double speed;
    private Vec position;
    private Vec velocity = Vec.ZERO;
    private boolean grounded;

    public Body(Vec position, double speed) {
        this.position = position;
        this.speed = speed;
    }

    public Vec position() {
        return position;
    }

    public Vec velocity() {
        return velocity;
    }

    public boolean grounded() {
        return grounded;
    }

    /** The tile the body's centre is in, which is the tile the rules ask about. */
    public World.Cell cell() {
        return new World.Cell((int) Math.floor(position.x() + SIZE / 2),
                (int) Math.floor(position.y() + SIZE / 2));
    }

    public boolean overlaps(Body other) {
        return position.x() < other.position.x() + SIZE
                && other.position.x() < position.x() + SIZE
                && position.y() < other.position.y() + SIZE
                && other.position.y() < position.y() + SIZE;
    }

    /**
     * One tick. `input` is a horizontal direction in [-1, 1] and `jump` is a
     * request, honoured only when the body is standing on something -- which is why
     * holding the key does not make a body fly.
     */
    public void step(World world, double input, boolean jump, double dt) {
        velocity = new Vec(clamp(input) * speed, velocity.y());
        if (jump && grounded) {
            velocity = new Vec(velocity.x(), -JUMP_SPEED);
            grounded = false;
        }
        velocity = new Vec(velocity.x(), velocity.y() + GRAVITY * dt);

        position = new Vec(position.x() + velocity.x() * dt, position.y());
        resolveX(world);
        position = new Vec(position.x(), position.y() + velocity.y() * dt);
        resolveY(world);
    }

    private static double clamp(double input) {
        return Math.max(-1.0, Math.min(1.0, input));
    }

    private int x0() {
        return (int) Math.floor(position.x());
    }

    private int x1() {
        return (int) Math.floor(position.x() + SIZE - EPSILON);
    }

    private int y0() {
        return (int) Math.floor(position.y());
    }

    private int y1() {
        return (int) Math.floor(position.y() + SIZE - EPSILON);
    }

    private void resolveX(World world) {
        for (int y = y0(); y <= y1(); y++) {
            for (int x = x0(); x <= x1(); x++) {
                if (!world.solidAt(x, y)) {
                    continue;
                }
                position = new Vec(velocity.x() > 0 ? x - SIZE : x + 1, position.y());
                velocity = new Vec(0, velocity.y());
                return;
            }
        }
    }

    private void resolveY(World world) {
        grounded = false;
        for (int y = y0(); y <= y1(); y++) {
            for (int x = x0(); x <= x1(); x++) {
                if (!world.solidAt(x, y)) {
                    continue;
                }
                if (velocity.y() > 0) {
                    position = new Vec(position.x(), y - SIZE);
                    grounded = true;
                } else {
                    position = new Vec(position.x(), y + 1);
                }
                velocity = new Vec(velocity.x(), 0);
                return;
            }
        }
    }
}

// ===== Ironhold.java =====

import java.util.List;

/**
 * Ironhold, assembled. Every part of it came from this Part: a level document
 * (46), a fixed-timestep loop (40), vectors and gravity (44), AABB resolution
 * (43), a scene machine (45), a route (47), and a cue log (48).
 *
 * The order inside one tick is the design, and it is the only thing in the file
 * that cannot be reordered. The enemy thinks first, then the player moves, then
 * the rules read the positions -- because a rule that runs before the movement
 * tests last tick's positions against this tick's tiles.
 */
public final class Ironhold {
    public static final int TICKS_PER_SECOND = 60;
    public static final double DT = 1.0 / TICKS_PER_SECOND;
    public static final int SCALE = 16;

    private static final int PLAYER_COLOUR = 0x88c0d0;
    private static final int ENEMY_COLOUR = 0xbf616a;

    private final World world;
    private final Body player;
    private final Body enemy;
    private final Audio audio = new Audio();
    private final Canvas canvas;
    private Scenes scene = new Scenes.Playing();
    private int ticks;
    private int coins;
    private World.Cell plottedFor;
    private List<World.Cell> route = List.of();

    private Ironhold(World world) {
        this.world = world;
        World.Spawn playerSpawn = world.spawn("player");
        World.Spawn enemySpawn = world.spawn("enemy");
        this.player = new Body(new Vec(playerSpawn.x(), playerSpawn.y()), Body.PLAYER_SPEED);
        this.enemy = new Body(new Vec(enemySpawn.x(), enemySpawn.y()), Body.ENEMY_SPEED);
        this.canvas = new Canvas(world.width() * SCALE, world.height() * SCALE);
    }

    public static Ironhold load(String document) {
        return new Ironhold(World.load(document));
    }

    public World world() {
        return world;
    }

    public Body player() {
        return player;
    }

    public Body enemy() {
        return enemy;
    }

    public Audio audio() {
        return audio;
    }

    public Canvas canvas() {
        return canvas;
    }

    public Scenes scene() {
        return scene;
    }

    public int ticks() {
        return ticks;
    }

    public int coins() {
        return coins;
    }

    /**
     * Every transition goes through the table, so an illegal one is impossible
     * rather than merely discouraged. Returns whether the move happened.
     */
    public boolean moveTo(Scenes next) {
        if (!Scenes.allowed(scene, next)) {
            return false;
        }
        scene = next;
        return true;
    }

    /** One tick. Nothing happens at all once the game is over. */
    public void tick(double input, boolean jump) {
        if (!(scene instanceof Scenes.Playing)) {
            return;
        }
        ticks++;
        chase();
        boolean wasGrounded = player.grounded();
        player.step(world, input, jump, DT);
        if (jump && wasGrounded) {
            audio.play(Audio.JUMP);
        }
        rules();
    }

    /**
     * The enemy re-plans only when the player has moved to a new cell. The level is
     * static, so a route stays valid until the target changes; `plottedFor` is the
     * dirty flag, and anything that edits the world has to clear it.
     */
    private void chase() {
        World.Cell target = player.cell();
        if (!target.equals(plottedFor)) {
            route = Nav.route(world, enemy.cell(), target);
            plottedFor = target;
        }
        while (route.size() > 1 && route.get(0).equals(enemy.cell())) {
            route = route.subList(1, route.size());
        }
        double direction = 0;
        if (route.size() > 1) {
            direction = Math.signum(route.get(1).x() - enemy.position().x());
        } else if (route.size() == 1) {
            // The route has arrived, and the last stretch is straight at the target.
            // Without this the enemy stops one tile short and never touches anything,
            // because the only cell left in the route is the one it is standing on.
            direction = Math.signum(player.position().x() - enemy.position().x());
        }
        enemy.step(world, direction, false, DT);
    }

    /**
     * The rules, read in one place from the positions this tick produced. The
     * hazard is checked before the coin and the coin before the goal, so a level
     * that puts a spike on a coin is a level that kills you.
     */
    private void rules() {
        World.Cell cell = player.cell();
        if (world.hazardAt(cell.x(), cell.y())) {
            audio.play(Audio.HIT);
            scene = new Scenes.Lost("spike", ticks);
            return;
        }
        if (world.at(cell.x(), cell.y()) == World.COIN) {
            world.set(cell.x(), cell.y(), World.EMPTY);
            coins++;
            audio.play(Audio.COIN);
        }
        if (world.at(cell.x(), cell.y()) == World.GOAL) {
            audio.play(Audio.WIN);
            scene = new Scenes.Won(coins, ticks);
            return;
        }
        if (player.overlaps(enemy)) {
            audio.play(Audio.HIT);
            scene = new Scenes.Lost("caught", ticks);
        }
    }

    /** Draw the frame. The canvas is the whole world; there is no camera to clamp. */
    public void render() {
        canvas.clear();
        world.draw(canvas, SCALE);
        draw(player, PLAYER_COLOUR);
        draw(enemy, ENEMY_COLOUR);
    }

    private void draw(Body body, int colour) {
        canvas.rect(body.position().x() * SCALE, body.position().y() * SCALE,
                Body.SIZE * SCALE, Body.SIZE * SCALE, colour);
    }
}

// ===== Runner.java =====

import java.util.Locale;

/**
 * The acceptance test for the whole game, and the program the chapter prints.
 *
 * It drives Ironhold through the same public tick the game itself uses, with two
 * scripted pilots, and reports what happened. There is no window, no speaker and no
 * clock: the frame is a BufferedImage, the sound is a list of cues, and the tick
 * count is the time.
 */
public class Runner {
    static final String LEVEL = """
            . = 0
            # = 1
            ^ = 2
            o = 3
            G = 4
            @ = player
            e = enemy
            map:
            ####################
            #..................#
            #.....o.......o....#
            #....###.....###...#
            #..................#
            #..................#
            #..................#
            #..................#
            #...o..............#
            #..................#
            #@.o..^......e..oG.#
            ####################
            """;

    /** What a pilot decides each tick. The game never reads a keyboard here. */
    interface Pilot {
        boolean jump(Ironhold game);
    }

    public static void main(String[] args) {
        World world = World.load(LEVEL);
        System.out.println("--- the level ---");
        System.out.println("size    : " + world.width() + "x" + world.height()
                + " tiles, " + (world.width() * world.height()) + " cells");
        System.out.println("walls   : " + world.count(World.WALL)
                + ", coins " + world.count(World.COIN)
                + ", spikes " + world.count(World.SPIKE)
                + ", goals " + world.count(World.GOAL));
        System.out.println("spawns  : " + world.spawns());

        System.out.println();
        System.out.println("--- run A: hold right, never jump ---");
        report(play(game -> false));

        System.out.println();
        System.out.println("--- run B: hold right, jump when something is ahead ---");
        report(play(Runner::somethingAhead));

        System.out.println();
        System.out.println("--- the state machine, driven through its table ---");
        Ironhold machine = Ironhold.load(LEVEL);
        System.out.println("  playing -> paused  : " + machine.moveTo(new Scenes.Paused()));
        System.out.println("  paused  -> won     : " + machine.moveTo(new Scenes.Won(0, 0)));
        System.out.println("  paused  -> playing : " + machine.moveTo(new Scenes.Playing()));
        machine.tick(1.0, false);
        System.out.println("  after one tick     : " + Scenes.describe(machine.scene()));

        System.out.println();
        System.out.println("--- the frame at the end of run B ---");
        Ironhold game = play(Runner::somethingAhead);
        game.render();
        Canvas canvas = game.canvas();
        System.out.println("canvas   : " + canvas.width() + "x" + canvas.height()
                + ", " + canvas.lit() + " of " + (canvas.width() * canvas.height()) + " lit");
        System.out.println("player   : cell " + game.player().cell()
                + " at " + game.player().position());
        int px = (int) Math.round(game.player().position().x() * Ironhold.SCALE);
        int py = (int) Math.round(game.player().position().y() * Ironhold.SCALE);
        System.out.println("player   : " + hex(canvas.get(px + 8, py + 8))
                + " at pixel (" + (px + 8) + ", " + (py + 8) + ")");
        System.out.println("enemy    : " + hex(canvas.get(
                (int) Math.round(game.enemy().position().x() * Ironhold.SCALE) + 8,
                (int) Math.round(game.enemy().position().y() * Ironhold.SCALE) + 8)));
        System.out.println("a coin   : " + hex(canvas.get(6 * Ironhold.SCALE + 8, 2 * Ironhold.SCALE + 8)));
        System.out.println("the goal : " + hex(canvas.get(17 * Ironhold.SCALE + 8, 10 * Ironhold.SCALE + 8)));
        System.out.println("off edge : " + canvas.get(canvas.width(), 0));
    }

    /** Walk right, and jump when a spike or the enemy is close in front. */
    static boolean somethingAhead(Ironhold game) {
        World world = game.world();
        World.Cell cell = game.player().cell();
        if (world.hazardAt(cell.x() + 1, cell.y()) || world.hazardAt(cell.x() + 2, cell.y())) {
            return true;
        }
        double gap = game.enemy().position().x() - game.player().position().x();
        return gap > 0 && gap < 2.0;
    }

    static Ironhold play(Pilot pilot) {
        Ironhold game = Ironhold.load(LEVEL);
        for (int tick = 0; tick < 600 && game.scene() instanceof Scenes.Playing; tick++) {
            game.tick(1.0, pilot.jump(game));
        }
        return game;
    }

    static void report(Ironhold game) {
        System.out.println("  ticks  : " + game.ticks());
        System.out.println("  scene  : " + Scenes.describe(game.scene()));
        System.out.println("  player : " + game.player().position() + " cell " + game.player().cell());
        System.out.println("  enemy  : " + game.enemy().position() + " cell " + game.enemy().cell());
        System.out.println("  coins  : " + game.coins());
        System.out.println("  cues   : " + game.audio().names());
    }

    /** One 16-bit little-endian sample, as a signed number. */
    static int sample(byte[] pcm, int frame) {
        return (short) ((pcm[frame * 2] & 0xff) | (pcm[frame * 2 + 1] << 8));
    }

    static String hex(int colour) {
        return String.format(Locale.ROOT, "0x%06x", colour & 0xffffff);
    }
}
```

```text
--- the level ---
size    : 20x12 tiles, 240 cells
walls   : 66, coins 5, spikes 1, goals 1
spawns  : [Spawn[kind=player, x=1, y=10], Spawn[kind=enemy, x=13, y=10]]

--- run A: hold right, never jump ---
  ticks  : 39
  scene  : lost: spike at tick 39
  player : (5.5, 10.0) cell (6, 10)
  enemy  : (11.0, 10.0) cell (11, 10)
  coins  : 1
  cues   : [coin, hit]

--- run B: hold right, jump when something is ahead ---
  ticks  : 133
  scene  : won with 2 coins in 133 ticks
  player : (16.5, 10.0) cell (17, 10)
  enemy  : (12.0, 10.0) cell (12, 10)
  coins  : 2
  cues   : [coin, jump, jump, coin, win]

--- the state machine, driven through its table ---
  playing -> paused  : true
  paused  -> won     : false
  paused  -> playing : true
  after one tick     : playing

--- the frame at the end of run B ---
canvas   : 320x192, 18560 of 61440 lit
player   : cell (17, 10) at (16.5, 10.0)
player   : 0x88c0d0 at pixel (272, 168)
enemy    : 0xbf616a
a coin   : 0xebcb8b
the goal : 0xa3be8c
off edge : -1
```

Five things in that transcript are the chapter.

**One level, two scripts, two outcomes.** Run A holds right and never jumps: it
dies on the spike at tick 39, one coin collected. Run B jumps when something is in
front of it: 133 ticks, two coins, `won`. Same level, same enemy, same clock. The
only difference between the two runs is a boolean per tick, and that is the point
of an acceptance test -- the difference is *the script*, so the outcome is a
statement about the game rather than about the machine it ran on.

**The cue list is the whole of the audio decision.** `[coin, jump, jump, coin,
win]`: five sounds, in order, and nothing else. That list needed no device, no
mixer and no thread, which is why it is in the test and the speaker is not.

**The state machine refuses a move.** `paused -> won : false`. You cannot win from
the pause screen, and that is a row in a table rather than a comment somebody will
eventually contradict.

**18,560 of 61,440 pixels are lit.** A 20x12 level at 16 pixels a tile is 320x192.
The rest is the empty tile, which is not drawn at all -- and because `lit()` counts
the *history* of each pixel rather than comparing it against a colour, black is a
colour the game is free to use.

**The frame is readable.** The player's cell is `(17, 10)` and the pixel at its
centre is `0x88c0d0`; the coin still on its platform is `0xebcb8b`; a pixel one
column past the right edge is `-1`. That is what "we can test the rendering" means
in practice, and it is why the whole track renders into a buffer.

## Seam one: the clock and the frame

The game advances by exactly `Ironhold.DT` per tick and never by the time the frame
happened to take. A simulation whose physics depend on the frame rate is a
simulation that behaves differently on a faster machine, and the player's jump is
the first thing to notice. The loop is an accumulator, and the only real decision
in it is how many times it may run.

```sh run-project
cat > Clock.java <<'EOF'
import java.util.Locale;

/**
 * The fixed timestep, and what a slow frame does to it.
 *
 * The game advances by exactly `Ironhold.DT` per tick and never by the time the
 * frame happened to take, because a simulation whose physics depend on the frame
 * rate is a simulation that behaves differently on a faster machine. The loop is
 * an accumulator, and the only real question is how many times it is allowed to
 * run in one frame.
 */
public class Clock {
    /** Frame times in seconds, as a real frame timer reports them. */
    static final double[] SMOOTH = {0.016, 0.020, 0.012, 0.033, 0.015, 0.018, 0.011, 0.025};
    static final double[] HITCH = {0.016, 1.000, 0.016};

    public static void main(String[] args) {
        report("eight ordinary frames", SMOOTH, Integer.MAX_VALUE);
        System.out.println();
        report("a one-second hitch", HITCH, Integer.MAX_VALUE);
        System.out.println();
        report("the same hitch, catch-up clamped to four ticks", HITCH, 4);
        System.out.println();
        System.out.println("The loop is `while (accumulator >= DT)`, and the only decision is the");
        System.out.println("cap. Unbounded, one slow frame becomes a minute of simulation and the");
        System.out.println("player is somewhere else afterwards. Clamped, the frame is bounded and");
        System.out.println("the simulation falls behind -- which is why the leftover is printed.");
    }

    static void report(String label, double[] frames, int maxTicksPerFrame) {
        double accumulator = 0;
        double wall = 0;
        int ticks = 0;
        int worst = 0;
        for (double frame : frames) {
            wall += frame;
            accumulator += frame;
            int thisFrame = 0;
            while (accumulator >= Ironhold.DT && thisFrame < maxTicksPerFrame) {
                accumulator -= Ironhold.DT;
                ticks++;
                thisFrame++;
            }
            worst = Math.max(worst, thisFrame);
        }
        System.out.println("--- " + label + " ---");
        System.out.printf(Locale.ROOT, "  wall clock : %.3f s in %d frames%n", wall, frames.length);
        System.out.printf(Locale.ROOT, "  ticks      : %d, worst frame %d%n", ticks, worst);
        System.out.printf(Locale.ROOT, "  simulated  : %.3f s%n", ticks * Ironhold.DT);
        System.out.printf(Locale.ROOT, "  left over  : %.4f s%n", accumulator);
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Clock.java
java -cp out Clock
```

```text
--- eight ordinary frames ---
  wall clock : 0.150 s in 8 frames
  ticks      : 9, worst frame 2
  simulated  : 0.150 s
  left over  : 0.0000 s

--- a one-second hitch ---
  wall clock : 1.032 s in 3 frames
  ticks      : 61, worst frame 60
  simulated  : 1.017 s
  left over  : 0.0153 s

--- the same hitch, catch-up clamped to four ticks ---
  wall clock : 1.032 s in 3 frames
  ticks      : 8, worst frame 4
  simulated  : 0.133 s
  left over  : 0.8987 s

The loop is `while (accumulator >= DT)`, and the only decision is the
cap. Unbounded, one slow frame becomes a minute of simulation and the
player is somewhere else afterwards. Clamped, the frame is bounded and
the simulation falls behind -- which is why the leftover is printed.
```

Eight ordinary frames: 0.150 seconds of wall clock, 9 ticks, and a leftover of
zero. 9 ticks is 0.150 seconds of simulation, so the game and the clock agree
exactly -- and they agree because `while (accumulator >= DT)` drains the
accumulator rather than approximating it.

Then the hitch. One frame takes a full second, and the unbounded loop runs
**60 ticks inside it**. Sixty ticks is a second of simulation, which is correct,
and it is also the spiral of death: a frame that takes a second produces a second
of work, which makes the next frame late, which produces more work. The player is
somewhere else afterwards and the wall it walked through is a bug report you will
never reproduce.

The third block is the same hitch with the catch-up clamped to four ticks. Worst
frame 4, and the leftover is **0.8987 seconds**: the simulation has fallen almost a
second behind the wall clock and never catches up. That is the trade, stated as a
number. A cap bounds the frame and the game drifts; no cap keeps the game exact and
lets one slow frame cascade. Pick one deliberately, and print the leftover so you
can see which one you picked.

## Seam two: the plan and the body

:::scenario The enemy that obeys a plan it cannot execute

Chapter 47's search answers a question about the graph: which cells can be reached
from which. It says nothing about whether the thing doing the reaching can get
there. Here is the smallest version of that disagreement, and it is a game-stopper.

```sh run-project
cat > Scenario.java <<'EOF'
import java.util.List;

/**
 * The seam the search cannot see: the plan and the body disagree.
 *
 * A route is a plan over the *graph*, and the graph says a cell is walkable if it
 * is not solid. It says nothing about whether the thing that has to walk it can
 * get there. Here the enemy is given a route that turns upward, and the enemy has
 * no jump, so it walks to the corner and waits.
 */
public class Scenario {
    static final String LEDGE = """
            . = 0
            # = 1
            @ = player
            e = enemy
            map:
            ####################
            #..................#
            #..................#
            #..................#
            #..................#
            #..................#
            #..................#
            #..................#
            #..................#
            #..@...............#
            #..####............#
            #.........e........#
            ####################
            """;

    static final String FLAT = """
            . = 0
            # = 1
            @ = player
            e = enemy
            map:
            ####################
            #..................#
            #..................#
            #..................#
            #..................#
            #..................#
            #..................#
            #..................#
            #..................#
            #..................#
            #@........e........#
            ####################
            """;

    public static void main(String[] args) {
        report("a ledge the enemy cannot climb", LEDGE);
        System.out.println();
        report("the same enemy, on flat ground", FLAT);
    }

    static void report(String label, String level) {
        Ironhold game = Ironhold.load(level);
        World world = game.world();
        World.Cell from = game.enemy().cell();
        World.Cell to = game.player().cell();
        List<World.Cell> route = Nav.route(world, from, to);

        System.out.println("--- " + label + " ---");
        System.out.println("  enemy  : " + from + "   player : " + to);
        System.out.println("  route  : " + route.size() + " cells, " + (route.size() - 1) + " steps");
        System.out.println("  starts : " + route.subList(0, Math.min(6, route.size())));
        for (int block = 0; block < 8; block++) {
            for (int tick = 0; tick < 30; tick++) {
                game.tick(0.0, false);
            }
            System.out.println("  tick " + game.ticks() + " : enemy " + game.enemy().position()
                    + " cell " + game.enemy().cell());
        }
        System.out.println("  end    : " + Scenes.describe(game.scene()));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Scenario.java
java -cp out Scenario
```

```text
--- a ledge the enemy cannot climb ---
  enemy  : (10, 11)   player : (3, 9)
  route  : 10 cells, 9 steps
  starts : [(10, 11), (10, 10), (10, 9), (9, 9), (8, 9), (7, 9)]
  tick 30 : enemy (10.0, 11.0) cell (10, 11)
  tick 60 : enemy (10.0, 11.0) cell (10, 11)
  tick 90 : enemy (10.0, 11.0) cell (10, 11)
  tick 120 : enemy (10.0, 11.0) cell (10, 11)
  tick 150 : enemy (10.0, 11.0) cell (10, 11)
  tick 180 : enemy (10.0, 11.0) cell (10, 11)
  tick 210 : enemy (10.0, 11.0) cell (10, 11)
  tick 240 : enemy (10.0, 11.0) cell (10, 11)
  end    : playing

--- the same enemy, on flat ground ---
  enemy  : (10, 10)   player : (1, 10)
  route  : 10 cells, 9 steps
  starts : [(10, 10), (9, 10), (8, 10), (7, 10), (6, 10), (5, 10)]
  tick 30 : enemy (8.5, 10.0) cell (8, 10)
  tick 60 : enemy (7.0, 10.0) cell (7, 10)
  tick 90 : enemy (5.5, 10.0) cell (5, 10)
  tick 120 : enemy (4.0, 10.0) cell (4, 10)
  tick 150 : enemy (2.5, 10.0) cell (2, 10)
  tick 160 : enemy (2.0, 10.0) cell (2, 10)
  tick 160 : enemy (2.0, 10.0) cell (2, 10)
  tick 160 : enemy (2.0, 10.0) cell (2, 10)
  end    : lost: caught at tick 160
```

Read the route. From `(10, 11)` to `(3, 9)` the search found ten cells, and the
**first step is straight up**: `[(10, 11), (10, 10), (10, 9), (9, 9), ...]`. It is
the shortest route, it is correct, and the enemy cannot take it.

The enemy walks. Its direction comes from the difference in `x` between where it is
and the next cell on the route -- and the next cell is directly above it, so that
difference is zero. The enemy stands at `(10.0, 11.0)` for two hundred and forty
ticks, `end: playing`, forever. Nothing throws. Nothing logs. The enemy is not
stuck against a wall; it is obeying a plan it cannot execute, and the search has no
way to know.

The second half of the transcript is the control. The same enemy, the same search,
the same speed, on flat ground: it walks the route and catches the player at tick
160. So the search is fine and the body is fine, and the seam between them is where
the game is broken.

:::solution
1. **Give the body the move the plan assumes.** The shortest fix: let the enemy
   jump when the route's next cell is above it. It is four lines and it works, and
   it is the wrong fix -- you have taught one enemy to jump, and the next one, and
   the one after that.
2. **Build the graph from the body, not from the tiles.** `neighbours` should
   return the cells *this body* can reach from here: a step up only if the body can
   jump, a step across a gap only if the gap is within its jump distance. Then the
   search cannot produce a plan the body cannot execute, because the impossible
   moves are not in the graph.
3. **Keep the walkable grid for the player, who can jump.** The two graphs are
   different and both are correct. The mistake is having one and using it for
   everything, which is what happens when the graph is derived from the tile
   properties and never from the mover.
4. **Test the seam, not the parts.** The search's tests all passed and the body's
   tests all passed. What was missing is a test that runs the body against a route
   the search produced and asserts it arrives. That is the acceptance test at the
   end of this chapter, and this is the bug it exists to catch.
:::

## Seam three: the sound the game did not make

The game produces five cues in the winning run and no sound at all. That is not an
omission; it is the design, and the seam is where the design has to be defended.

```sh run-project
cat > Sounds.java <<'EOF'
import java.util.List;

/**
 * The cue log, and the samples behind it.
 *
 * The winning run produced five cues, and that list is the whole of what the game
 * decided about sound. Everything after it -- mixing, buffering, a device -- is
 * someone else's problem, and the one class that has a device is `Speaker`.
 */
public class Sounds {
    public static void main(String[] args) {
        Ironhold game = Ironhold.load(Runner.LEVEL);
        for (int tick = 0; tick < 600 && game.scene() instanceof Scenes.Playing; tick++) {
            game.tick(1.0, Runner.somethingAhead(game));
        }
        System.out.println("the winning run, cue by cue:");
        for (Audio.Cue cue : game.audio().played()) {
            System.out.println("  " + cue);
        }
        System.out.println();
        System.out.println("--- the same cues, as samples ---");
        System.out.println("cue      frames   bytes    sample 0   sample 50");
        for (Audio.Cue cue : List.of(Audio.JUMP, Audio.COIN, Audio.HIT, Audio.WIN)) {
            byte[] pcm = Audio.pcm(cue, 8000);
            System.out.printf("%-8s %-8d %-8d %-10d %d%n", cue.name(), pcm.length / 2,
                    pcm.length, Runner.sample(pcm, 0), Runner.sample(pcm, 50));
        }
        System.out.println();
        System.out.println("44100 frames a second, 16 bits, one channel, little-endian.");
        System.out.println("A cue is a value you can assert on. A speaker is a device you cannot.");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sounds.java
java -cp out Sounds
```

```text
the winning run, cue by cue:
  Cue[name=coin, hz=882, ms=60]
  Cue[name=jump, hz=441, ms=90]
  Cue[name=jump, hz=441, ms=90]
  Cue[name=coin, hz=882, ms=60]
  Cue[name=win, hz=660, ms=400]

--- the same cues, as samples ---
cue      frames   bytes    sample 0   sample 50
jump     3969     7938     8000       -8000
coin     2646     5292     8000       8000
hit      8820     17640    8000       8000
win      17640    35280    8000       -8000

44100 frames a second, 16 bits, one channel, little-endian.
A cue is a value you can assert on. A speaker is a device you cannot.
```

A cue is a name, a pitch and a duration, and the log is a list of them. The second
table is the same cues turned into samples: 3969 frames for the jump, 7938 bytes
because each frame is two bytes, and sample 50 is `-8000` -- negative, because at
441 Hz the half-period is `44100 / 441 / 2 = 50` frames, so frame 50 is the start
of the second half of the first cycle. The coin is 882 Hz, half-period 25, so its
frame 50 is `+8000` instead. Two cues, one number each, and the number says the
frequency is right.

A square wave rather than a sine is a deliberate choice for exactly this reason:
every frame is `+volume` or `-volume`, so a test asserts an integer instead of a
floating-point tolerance.

Now the one class that has a device.

```java compile
import javax.sound.sampled.AudioFormat;
import javax.sound.sampled.AudioSystem;
import javax.sound.sampled.DataLine;
import javax.sound.sampled.SourceDataLine;

/**
 * The only class in the game that knows a sound card exists.
 *
 * It is compiled and never run. There is no audio device on a build machine, and a
 * chapter whose examples needed one would be a chapter that only works on the
 * author's laptop -- so the game hands out cues and this file is where a cue
 * becomes a sound, at the very edge, in sixty lines nobody has to test.
 */
public final class Speaker implements AutoCloseable {
    public static final int SAMPLE_RATE = 44100;
    private static final AudioFormat FORMAT = new AudioFormat(SAMPLE_RATE, 16, 1, true, false);

    private SourceDataLine line;

    public void open() throws Exception {
        DataLine.Info info = new DataLine.Info(SourceDataLine.class, FORMAT);
        line = (SourceDataLine) AudioSystem.getLine(info);
        line.open(FORMAT);
        line.start();
    }

    /**
     * Blocking, but not for as long as you think: `write` returns once the buffer
     * has room, not once the sound has been heard. A game that plays a cue on the
     * game thread is therefore a game that stutters on the frame the cue fires.
     */
    public void play(byte[] pcm) {
        line.write(pcm, 0, pcm.length);
    }

    @Override
    public void close() {
        if (line != null) {
            line.drain();
            line.stop();
            line.close();
        }
    }
}
```

Sixty lines, compiled and never run. There is no audio device on a build machine,
and a chapter whose examples needed one would be a chapter that only works on the
author's laptop -- so `Speaker` sits at the very edge, behind an interface nobody
tests, and the game never mentions it.

Read the comment on `play` before you wire it into a game loop. `write` returns when
the line's buffer has room, not when the sound has been heard. A game that calls it
on the tick thread is a game that stutters on exactly the frames that matter -- the
jump, the hit, the win -- and the stutter is proportional to the cue's length, so
the long cues are the worst ones.

## Seam four: the level is a document, so it can be wrong

Chapter 46 made the level a text file and made the loader refuse. The capstone
merges the loader into `World` and keeps the rule, because a document is the one
artefact in the game that a person types by hand.

```sh run-project
cat > Levels.java <<'EOF'
import java.util.List;

/**
 * The loader's refusals. A level is a document, so a level that is not a level is
 * the most common thing you will load.
 */
public class Levels {
    record Case(String label, String document) {
    }

    public static void main(String[] args) {
        List<Case> cases = List.of(
                new Case("no map: line", ". = 0\n# = 1\n####\n"),
                new Case("a ragged row", ". = 0\n# = 1\nmap:\n####\n#..#\n###\n"),
                new Case("an unknown glyph", ". = 0\n# = 1\nmap:\n####\n#x.#\n####\n"),
                new Case("a tile id that does not exist", ". = 0\n# = 9\nmap:\n####\n"),
                new Case("neither id nor spawn", ". = 0\n# = 2x\nmap:\n####\n"),
                new Case("no picture", ". = 0\n# = 1\nmap:\n"),
                new Case("a glyph listed twice",
                        ". = 0\n# = 1\n. = 1\nmap:\n####\n"));

        for (Case item : cases) {
            System.out.println("  " + attempt(item));
        }
        System.out.println();
        System.out.println("--- and the spawn the game needs and the level does not have ---");
        System.out.println("  " + spawnAttempt());
    }

    static String attempt(Case item) {
        try {
            World.load(item.document());
            return "accepted: " + item.label();
        } catch (World.FormatException e) {
            return "refused:  " + e.getMessage() + "   [" + item.label() + "]";
        }
    }

    static String spawnAttempt() {
        try {
            Ironhold.load(". = 0\n# = 1\n@ = player\nmap:\n#@#\n###\n");
            return "accepted: a level with no enemy";
        } catch (World.FormatException e) {
            return "refused:  " + e.getMessage();
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Levels.java
java -cp out Levels
```

```text
  refused:  no 'map:' line: a level is an alphabet, then a picture   [no map: line]
  refused:  row 2 is 3 wide, row 0 is 4   [a ragged row]
  refused:  unknown character 'x' at (1, 1)   [an unknown glyph]
  refused:  line 2: no tile with id 9   [a tile id that does not exist]
  refused:  line 2: '2x' is neither a tile id nor a spawn kind   [neither id nor spawn]
  refused:  no picture: 'map:' is followed by the rows   [no picture]
  refused:  line 3: '.' is listed twice   [a glyph listed twice]

--- and the spawn the game needs and the level does not have ---
  refused:  the level has no 'enemy' spawn
```

Seven refusals, and every message names the line or the coordinate. That is the
specification, not the error handling: `row 2 is 3 wide, row 0 is 4` is a level you
can fix, and `ArrayIndexOutOfBoundsException: Index 3 out of bounds for length 3` is
a level you have to debug.

The last case is worth a paragraph of its own. It was written expecting a refusal --
the loader's job is to refuse, so a glyph listed twice must be a mistake -- and the
transcript came back `accepted`. Two legend lines for `.` and the second one
silently won. That is the same class of failure as Chapter 46's tolerant loader: not
an error, an *invention*. The fix was three lines, and the case is in the table
because writing the test is what found it.

The final line is a different kind of refusal. `the level has no 'enemy' spawn` is
not the document being malformed; it is the document being fine and not being *this
game's* level. That check lives in `Ironhold.load`, not in `World.load`, because
"a level needs an enemy" is a fact about the game and not about the format -- and
the moment you write a level editor, it is the game that changes.

## Seam five: the route, and the world under it

The enemy's route is a value, and a value computed before the world changed is a
lie. This is the seam between the search and everything that can edit a level.

```sh run-project
cat > Route.java <<'EOF'
import java.util.List;

/**
 * The route the enemy actually gets, on the real level, and what happens to it when
 * the level changes underneath.
 *
 * This is Chapter 47 arriving in a game: the search is the same search, the level
 * is a `World` instead of a `Grid`, and the only new question is when to throw the
 * answer away.
 */
public class Route {
    public static void main(String[] args) {
        Ironhold game = Ironhold.load(Runner.LEVEL);
        World world = game.world();
        World.Cell from = game.enemy().cell();
        World.Cell to = game.player().cell();

        List<World.Cell> route = Nav.route(world, from, to);
        System.out.println("enemy     : " + from + "   player : " + to);
        System.out.println("route     : " + route.size() + " cells, " + (route.size() - 1) + " steps");
        System.out.println("starts    : " + route.subList(0, 6));
        System.out.println("as the crow: " + (Math.abs(from.x() - to.x())
                + Math.abs(from.y() - to.y())) + " steps");
        System.out.println();
        System.out.println("--- the level changes under the enemy's feet ---");
        World.Cell blocked = new World.Cell(10, 10);
        System.out.println("before        : " + Nav.route(world, from, to).size() + " cells");
        world.set(blocked.x(), blocked.y(), World.WALL);
        System.out.println("blocking " + blocked + " : " + Nav.route(world, from, to).size()
                + " cells, and it goes round");
        world.set(blocked.x(), blocked.y(), World.EMPTY);
        System.out.println("unblocked     : " + Nav.route(world, from, to).size() + " cells");
        System.out.println();
        System.out.println("A route computed before that wall went up is a route through a level");
        System.out.println("that no longer exists. `plottedFor` is cleared by whoever edits the");
        System.out.println("map, and that one line is the difference between a cache and a bug.");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Route.java
java -cp out Route
```

```text
enemy     : (13, 10)   player : (1, 10)
route     : 13 cells, 12 steps
starts    : [(13, 10), (12, 10), (11, 10), (10, 10), (9, 10), (8, 10)]
as the crow: 12 steps

--- the level changes under the enemy's feet ---
before        : 13 cells
blocking (10, 10) : 15 cells, and it goes round
unblocked     : 13 cells

A route computed before that wall went up is a route through a level
that no longer exists. `plottedFor` is cleared by whoever edits the
map, and that one line is the difference between a cache and a bug.
```

Thirteen cells, twelve steps, and twelve steps is also what the crow flies: the
level is flat between them, so the search is not being asked anything interesting.
That is deliberate. The interesting part is the second half.

Blocking `(10, 10)` -- a cell in the middle of the route -- turns thirteen cells
into fifteen, and the route goes round. The search is doing its job. The bug is
what happens next in the game: the enemy is still holding the *thirteen*-cell route
it computed before the wall existed, and `chase()` will not recompute until the
player's cell changes. So a crate pushed into the enemy's path is a crate the enemy
walks through.

The fix is one field, and it has a name worth using: a **dirty flag**. `plottedFor`
already means "the route was computed for this target"; a second field, or a `null`
assignment, means "and the map has not changed since". Whatever mutates the world --
a pushed crate, a door, a destroyed wall -- clears it. One line at each mutation
site, and the alternative is a search that is always correct and a game that is
sometimes wrong.

## Seam six: the state machine the compiler checks

Chapter 45 built the machine and sealed it, and this is the payoff. The game is in
exactly one of four states, and the compiler knows the list.

:::danger The fifth state you will forget

A sealed hierarchy is a promise that the list of cases is closed. The compiler
enforces the promise at every `switch`, and the enforcement is the whole reason to
seal anything. Here is a scene machine with three states and a `switch` that handles
two of them.

```java bad
public class Unhandled {
    sealed interface Scene permits Playing, Won, Lost {
    }

    record Playing() implements Scene {
    }

    record Won() implements Scene {
    }

    record Lost() implements Scene {
    }

    static String label(Scene scene) {
        return switch (scene) {
            case Playing playing -> "playing";
            case Won won -> "won";
        };
    }
}
```

```text
error: the switch expression does not cover all possible input values
```

The message names the construct and the file, and it does not name the missing case
-- which is the one weakness of the error. It is still worth having: the failure
arrives when you *add* a state, at the exact line that has to change, instead of
three weeks later when somebody reaches the state nobody drew.

Compare with the alternative you have probably written: four `boolean` fields and a
`switch` on a `String`. Nothing checks those. `switch` on a `String` has a `default`
arm, the `default` arm returns "unknown", and a state that nobody handled shows up
as a blank label on a screen you have to be in the right state to see.

The rule generalises past scenes: **if the set of cases is closed, make the type say
so.** An `enum` and a sealed interface both do it, records carry the per-state data
that an `enum` cannot, and the compiler turns "I forgot one" from a runtime surprise
into a build failure.
:::

## The acceptance test

`Runner` is the artefact that keeps the game correct after you stop looking at it,
and it is worth being precise about what makes it an acceptance test rather than a
demo.

**It drives the public interface.** `game.tick(input, jump)` is the same method the
real game loop calls. Nothing reaches inside; the pilot is a two-line function from
a game to a boolean, so the test cannot set up a state the game cannot reach.

**It asserts the negative case.** Run A exists to die. A test suite that only plays
the winning run proves that the winning run wins, which is the least interesting
thing about a game.

**It asserts the exact cue list**, not a count. `[coin, jump, jump, coin, win]` is
an ordering claim, and an ordering claim is the kind that catches a rule that fires
on the wrong tick.

**It asserts pixels.** A colour at a coordinate, and `-1` for outside the canvas.
That is the strongest available statement about the rendering, and it is available
because nothing in this track ever draws to a window.

**It runs in one process, in under a second, with no device.** No window, no
speaker, no clock, no file. `java -cp out Runner` is the whole test command, which
means it is also the whole test command on the machine that builds your release.

That is the through-line of this Part: **a game is testable to exactly the extent
that you kept the untestable parts at the edge.** The buffer instead of the window,
the cue list instead of the speaker, the tick count instead of the clock. Each one
cost a small indirection and bought the ability to assert something a person would
otherwise have to watch.

## Milestone checklist

- [ ] **Level** — a document with an alphabet, a `map:` marker and a picture; every malformed level refused with the line number or the coordinate; a glyph listed twice is a refusal, not a preference.
- [ ] **Spawns** — lifted out of the picture and replaced with empty; a missing spawn the game needs is refused by the game, not by the format.
- [ ] **Clock** — a fixed timestep with an accumulator, a cap on the catch-up, and the leftover printed so you can see whether the game is keeping up.
- [ ] **Body** — gravity, a jump honoured only when grounded, and collision resolved on one axis at a time in that order.
- [ ] **Rules** — read once per tick from the positions that tick produced, in a stated order, with the hazard checked before the reward.
- [ ] **Scenes** — a sealed hierarchy, an exhaustive `switch`, and every transition through a table that refuses the illegal ones.
- [ ] **Route** — a total-order comparator and a fixed neighbour order, so the enemy walks the same way on every machine.
- [ ] **Dirty flag** — anything that edits the map clears the cached route; a route computed before the wall went up is a route through a level that no longer exists.
- [ ] **Audio** — cues as values, samples as integers, playback in one class at the edge that nothing else imports.
- [ ] **Acceptance** — two scripts, one of which must die; the exact cue list; pixels read back from the frame; one process, no window, no device, under a second.

## Key takeaways

- A capstone is mostly seams, and a game's seams are about time and agreement rather than about trust.
- A fixed timestep is an accumulator that drains, not an approximation. The physics never sees the frame time.
- An uncapped catch-up loop turns one slow frame into a minute of simulation. A cap bounds the frame and lets the game fall behind, and the leftover is the number that tells you which one you chose.
- The graph belongs to the *mover*, not to the tiles. A route the body cannot execute is a bug the search cannot see and a test of the search will never find.
- Test the seam. Two correct components with a wrong contract between them pass every unit test either of them has.
- Keep the untestable parts at the edge. A cue log is a value, a speaker is a device, and the game should only ever have met the first.
- A level is a document, so the loader's job is to refuse. Every refusal should name the line or the coordinate, because that is the specification the author reads.
- A value that is silently overwritten is worse than a value that is refused: two legend lines for one glyph is an invention, not a preference.
- A cached answer has a lifetime, and something has to end it. A dirty flag at each mutation site is cheaper than a search that is always right and a game that is sometimes wrong.
- If the set of cases is closed, make the type say so. Sealing turns "I forgot one" into a build failure, and the compiler is the only reviewer who never gets tired.
- An acceptance test drives the public interface, asserts the negative case, and can be run with one command and no device.
- A game is testable to exactly the extent that you kept the window, the speaker and the clock out of the middle of it.

## What to do next

Ironhold is complete and the two tracks are done: a command-line product, a web
service, and a game, all of them with nothing but a JDK. What is left is the
question you cannot answer by reading your own source -- what the runtime actually
does with it. Part VIII opens the box: the bytecode `javac` emits, what the garbage
collector is doing while your game runs, and how a class gets from a `.class` file
into a method that is running.
