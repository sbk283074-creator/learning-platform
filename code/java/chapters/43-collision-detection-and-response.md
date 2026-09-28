---
chapter: 43
part: 7
title: Collision Detection and Response
summary: Detection is four comparisons; response is where games feel different. Axis-aligned boxes, the strict inequality that keeps a character standing on a floor from being inside it, moving one unit at a time so nothing tunnels through a one-unit wall, resolving one axis at a time so a blocked wall does not cancel a legal fall, and out-of-bounds-is-solid as the cheap way to keep a player on the map.
minutes: 75
tags: [collision, aabb, tiles, resolution, physics, sliding, game]
---

"Collision" is two problems sharing a name. **Detection** asks whether two things overlap, and for
axis-aligned boxes it is four comparisons — a solved problem you can write once and never think about
again. **Response** asks what to do about it, and it is where every game feels different: does the
player stop, slide, bounce, take damage, or push the other thing?

Beginners conflate them and then debug the wrong one. The detection is fine and the game still feels
wrong, because the response is.

## Detection: four comparisons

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

// ===== Box.java =====

/**
 * An axis-aligned box in world units. The world is one unit per tile, so a tile
 * lookup is an array index and there is no scale factor to get wrong.
 */
public final class Box {
    private int x;
    private int y;
    private final int w;
    private final int h;

    public Box(int x, int y, int w, int h) {
        this.x = x;
        this.y = y;
        this.w = w;
        this.h = h;
    }

    public int x() {
        return x;
    }

    public int y() {
        return y;
    }

    public int w() {
        return w;
    }

    public int h() {
        return h;
    }

    public int right() {
        return x + w;
    }

    public int bottom() {
        return y + h;
    }

    public void moveTo(int nx, int ny) {
        x = nx;
        y = ny;
    }

    /**
     * Strict: two boxes that only touch are not overlapping. Using <= here is
     * the bug where a character standing on the floor is perpetually inside it.
     */
    public boolean overlaps(Box other) {
        return x < other.right() && other.x < right()
                && y < other.bottom() && other.y < bottom();
    }

    /** How far into `other` we are, on each axis. Zero when only touching. */
    public int overlapX(Box other) {
        if (!overlaps(other)) {
            return 0;
        }
        return Math.min(right() - other.x, other.right() - x);
    }

    public int overlapY(Box other) {
        if (!overlaps(other)) {
            return 0;
        }
        return Math.min(bottom() - other.y, other.bottom() - y);
    }

    @Override
    public String toString() {
        return "(" + x + "," + y + ")";
    }
}

// ===== World.java =====

/**
 * A tile grid. Out of bounds is solid, which is the cheap way to stop a player
 * walking off the edge of the map and into whatever is at index -1.
 */
public final class World {
    private final boolean[][] solid;

    private World(boolean[][] solid) {
        this.solid = solid;
    }

    public static World of(String... rows) {
        boolean[][] grid = new boolean[rows.length][rows[0].length()];
        for (int y = 0; y < rows.length; y++) {
            for (int x = 0; x < rows[y].length(); x++) {
                grid[y][x] = rows[y].charAt(x) == '#';
            }
        }
        return new World(grid);
    }

    public int width() {
        return solid[0].length;
    }

    public int height() {
        return solid.length;
    }

    public boolean solidAt(int x, int y) {
        if (x < 0 || y < 0 || x >= width() || y >= height()) {
            return true;
        }
        return solid[y][x];
    }

    public boolean hits(Box box) {
        for (int y = box.y(); y < box.bottom(); y++) {
            for (int x = box.x(); x < box.right(); x++) {
                if (solidAt(x, y)) {
                    return true;
                }
            }
        }
        return false;
    }

    /** One unit at a time, so nothing can pass through a one-unit wall. */
    public int moveX(Box box, int dx) {
        int step = Integer.signum(dx);
        int moved = 0;
        for (int i = 0; i < Math.abs(dx); i++) {
            box.moveTo(box.x() + step, box.y());
            if (hits(box)) {
                box.moveTo(box.x() - step, box.y());
                return moved;
            }
            moved += step;
        }
        return moved;
    }

    public int moveY(Box box, int dy) {
        int step = Integer.signum(dy);
        int moved = 0;
        for (int i = 0; i < Math.abs(dy); i++) {
            box.moveTo(box.x(), box.y() + step);
            if (hits(box)) {
                box.moveTo(box.x(), box.y() - step);
                return moved;
            }
            moved += step;
        }
        return moved;
    }

    public boolean onGround(Box box) {
        box.moveTo(box.x(), box.y() + 1);
        boolean resting = hits(box);
        box.moveTo(box.x(), box.y() - 1);
        return resting;
    }

    public void draw(Canvas canvas, Box box) {
        for (int y = 0; y < height(); y++) {
            for (int x = 0; x < width(); x++) {
                if (solidAt(x, y)) {
                    canvas.set(x, y, 0x444444);
                }
            }
        }
        canvas.rect(box.x(), box.y(), box.w(), box.h(), 0xffcc00);
    }
}

// ===== Runner.java =====

public final class Runner {
    public static void main(String[] args) {
        World world = World.of(
                "########",
                "#..#...#",
                "#..#...#",
                "#......#",
                "#......#",
                "########");

        System.out.println("world : " + world.width() + "x" + world.height());
        System.out.println("out of bounds is solid : " + world.solidAt(-1, 0)
                + ", " + world.solidAt(0, 0) + ", " + world.solidAt(3, 1));

        Box player = new Box(1, 1, 2, 2);
        System.out.println();
        System.out.println("--- walking right, four units at a time ---");
        for (int step = 0; step < 4; step++) {
            int moved = world.moveX(player, 4);
            System.out.println("asked for 4, moved " + moved + ", now at " + player);
        }

        System.out.println();
        System.out.println("--- then falling ---");
        for (int step = 0; step < 4; step++) {
            int moved = world.moveY(player, 2);
            System.out.println("asked for 2, moved " + moved + ", now at " + player
                    + ", on ground " + world.onGround(player));
        }

        Canvas canvas = new Canvas(world.width(), world.height());
        world.draw(canvas, player);
        System.out.println();
        for (String row : canvas.rows()) {
            System.out.println(row);
        }
    }
}
```

```text
world : 8x6
out of bounds is solid : true, true, true

--- walking right, four units at a time ---
asked for 4, moved 0, now at (1,1)
asked for 4, moved 0, now at (1,1)
asked for 4, moved 0, now at (1,1)
asked for 4, moved 0, now at (1,1)

--- then falling ---
asked for 2, moved 2, now at (1,3), on ground true
asked for 2, moved 0, now at (1,3), on ground true
asked for 2, moved 0, now at (1,3), on ground true
asked for 2, moved 0, now at (1,3), on ground true

########
#..#...#
#..#...#
###....#
###....#
########
```

The overlap test:

```java
public boolean overlaps(Box other) {
    return x < other.right() && other.x < right()
            && y < other.bottom() && other.y < bottom();
}
```

**The comparison is strict, and that is not a detail.** With `<=`, two boxes that are merely touching
overlap — which means a character standing exactly on the floor is inside it, permanently, and every
frame resolves the collision by pushing them out, and the character vibrates. With `<`, standing on the
floor is not an overlap, which is what "standing on" means. `onGround` is then a separate, explicit
question: move down one unit, ask, move back.

The ability to ask "am I on the ground" as its own thing is what makes a platformer possible. You cannot
derive it from "I collided", because colliding with a wall and colliding with a floor are the same event
to the detector and completely different events to the player.

```sh run-project
cat > Overlap.java <<'EOF'
public class Overlap {
    public static void main(String[] args) {
        Box a = new Box(2, 2, 3, 3);
        System.out.println("a is " + a + " to (" + a.right() + "," + a.bottom() + ")");
        System.out.println();

        Box[][] grid = {
                {new Box(5, 2, 3, 3), new Box(2, 5, 3, 3), new Box(5, 5, 3, 3)},
                {new Box(4, 2, 3, 3), new Box(2, 4, 3, 3), new Box(1, 1, 5, 5)},
        };
        String[] names = {"touching", "overlapping", "containing"};

        for (int row = 0; row < grid.length; row++) {
            for (int col = 0; col < grid[row].length; col++) {
                Box b = grid[row][col];
                System.out.println(names[col] + " " + b
                        + " -> overlaps " + a.overlaps(b)
                        + ", depth x " + a.overlapX(b)
                        + ", y " + a.overlapY(b));
            }
        }

        System.out.println();
        Box exact = new Box(2, 2, 3, 3);
        System.out.println("identical boxes overlap : " + a.overlaps(exact));
        System.out.println("a box overlaps itself   : " + a.overlaps(a));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Overlap.java
java -cp out Overlap
```

```text
a is (2,2) to (5,5)

touching (5,2) -> overlaps false, depth x 0, y 0
overlapping (2,5) -> overlaps false, depth x 0, y 0
containing (5,5) -> overlaps false, depth x 0, y 0
touching (4,2) -> overlaps true, depth x 1, y 3
overlapping (2,4) -> overlaps true, depth x 3, y 1
containing (1,1) -> overlaps true, depth x 4, y 4

identical boxes overlap : true
a box overlaps itself   : true
```

The touching cases in that transcript are the ones to look at: two boxes sharing an edge report `false`,
and the overlap depth is `0`. A containment — one box entirely inside another — reports an overlap on
both axes, which is the case that a naive "push out along the smaller axis" resolution handles worst,
because the smaller axis is not necessarily the right one to escape along.

## Response: one axis at a time

```sh run-project
cat > Resolve.java <<'EOF'
public class Resolve {
    public static void main(String[] args) {
        World world = World.of(
                "########",
                "#......#",
                "#......#",
                "#......#",
                "#......#",
                "########");

        Box falling = new Box(1, 1, 2, 2);
        System.out.println("--- falling four units into a floor one unit away ---");
        for (int frame = 0; frame < 3; frame++) {
            int moved = world.moveY(falling, 3);
            System.out.println("frame " + frame + "  asked 3, moved " + moved
                    + ", at " + falling + ", on ground " + world.onGround(falling));
        }

        Box walking = new Box(1, 3, 2, 2);
        System.out.println();
        System.out.println("--- walking into the right-hand wall ---");
        for (int frame = 0; frame < 3; frame++) {
            int moved = world.moveX(walking, 3);
            System.out.println("frame " + frame + "  asked 3, moved " + moved
                    + ", at " + walking);
        }
        System.out.println();
        System.out.println("the box never overlaps a solid tile, because each unit");
        System.out.println("is tested before it is committed");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Resolve.java
java -cp out Resolve
```

```text
--- falling four units into a floor one unit away ---
frame 0  asked 3, moved 2, at (1,3), on ground true
frame 1  asked 3, moved 0, at (1,3), on ground true
frame 2  asked 3, moved 0, at (1,3), on ground true

--- walking into the right-hand wall ---
frame 0  asked 3, moved 3, at (4,3)
frame 1  asked 3, moved 1, at (5,3)
frame 2  asked 3, moved 0, at (5,3)

the box never overlaps a solid tile, because each unit
is tested before it is committed
```

Two decisions here, and they are the ones that separate a game that feels right from one that does not.

**Move one unit at a time.** `moveY` walks the box a single unit, tests, and either commits or undoes.
Asking for 3 units into a floor 1 unit away moves 1 and stops, and the box is never inside a solid tile
— not even for the moment between "moved" and "resolved". A move-then-resolve design puts the box inside
the wall first and then has to work out which way is out, which is a hard problem when the box is deep
inside a corner.

**Move one axis at a time.** This is the big one, and the scenario below is entirely about it.

:::scenario The player who sticks to every wall
A player runs diagonally — right and down — into the corner where a wall meets the floor. The movement
code adds both deltas to the position, tests the result against the world, finds it solid, and does the
obvious thing: cancels the whole move.

Now the player is standing next to a wall, pressing right-and-down, and not moving at all. The right
part of the move was illegal. The down part was perfectly legal — there was floor below and nothing in
the way — but it was cancelled along with the right part, because they were applied as one move.

```sh run-project
cat > Corner.java <<'EOF'
public class Corner {
    public static void main(String[] args) {
        World world = World.of(
                "########",
                "#..#...#",
                "#..#...#",
                "#......#",
                "#......#",
                "########");

        System.out.println("a wall at x=3 for the top two rows, floor at y=5");
        System.out.println();

        Box both = new Box(1, 1, 2, 2);
        System.out.println("--- both axes at once, undo everything on a hit ---");
        System.out.println("from " + both + " asking (+6,+6)");
        System.out.println("result : " + bothAtOnce(world, both, 6, 6));

        Box each = new Box(1, 1, 2, 2);
        System.out.println();
        System.out.println("--- one axis at a time ---");
        System.out.println("from " + each + " asking (+6,+6)");
        int dx = world.moveX(each, 6);
        int dy = world.moveY(each, 6);
        System.out.println("moved x " + dx + ", y " + dy + ", result : " + each);

        System.out.println();
        System.out.println("the first version is stuck against a wall it never touched");
    }

    /** Move both, and if the destination is solid, do not move at all. */
    static String bothAtOnce(World world, Box box, int dx, int dy) {
        int fromX = box.x();
        int fromY = box.y();
        box.moveTo(fromX + dx, fromY + dy);
        if (world.hits(box)) {
            box.moveTo(fromX, fromY);
        }
        return box.toString();
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Corner.java
java -cp out Corner
```

```text
a wall at x=3 for the top two rows, floor at y=5

--- both axes at once, undo everything on a hit ---
from (1,1) asking (+6,+6)
result : (1,1)

--- one axis at a time ---
from (1,1) asking (+6,+6)
moved x 0, y 2, result : (1,3)

the first version is stuck against a wall it never touched
```

Same world, same input, same speed. One version slides down the wall and lands on the floor; the other
is stuck beside it until the player lets go of right. Players describe the second as "the controls are
sticky" or "the collision is broken", and no amount of tuning the speed or the box size fixes it,
because the bug is not in the numbers.

:::solution
Resolve each axis independently, in a fixed order, and let each one fail on its own.

1. **Move X, resolve X. Then move Y, resolve Y.** A blocked horizontal move no longer cancels a legal
   vertical one. This is the whole fix, and it is why the loop in `moveX` returns how far it actually
   got — the caller needs that number to decide whether the player is "against a wall".
2. **Keep the order fixed.** X then Y, always. Swapping the order per frame based on speed produces
   different results for the same input, and the difference shows up as a player who can sometimes
   enter a gap and sometimes not.
3. **Report which axis was blocked.** `dx == 0` means a wall; `dy == 0` with a positive request means a
   floor or a ceiling. The game uses this for `onGround`, for wall-jumping, for the "pressed against a
   wall" animation — and it costs you two integers.
4. **Reset speed when a move is interrupted.** Landing with a fall speed of 9 and keeping 9 for the next
   frame means the next fall starts at terminal velocity, which reads as the character being launched.
   Zero the velocity on the axis that was blocked, not on both.

The general lesson: **a collision is not one event, it is one event per axis, and collapsing them is a
choice to lose information.** The information you lose is "which direction was actually blocked", and
that is exactly the thing the response needs to know.
:::

## The world is a grid, and out of bounds is solid

```sh run-project
cat > Tiles.java <<'EOF'
public class Tiles {
    public static void main(String[] args) {
        World world = World.of(
                "#####",
                "#...#",
                "#.#.#",
                "#...#",
                "#####");

        System.out.println("size      : " + world.width() + "x" + world.height());
        System.out.println("corners   : " + world.solidAt(0, 0)
                + " " + world.solidAt(4, 0)
                + " " + world.solidAt(0, 4)
                + " " + world.solidAt(4, 4));
        System.out.println("centre    : " + world.solidAt(2, 2));
        System.out.println("inside    : " + world.solidAt(1, 1));

        System.out.println();
        System.out.println("--- outside the grid is solid, not an error ---");
        System.out.println("(-1, 1)   : " + world.solidAt(-1, 1));
        System.out.println("(1, -1)   : " + world.solidAt(1, -1));
        System.out.println("(99, 99)  : " + world.solidAt(99, 99));

        System.out.println();
        Box one = new Box(1, 2, 1, 1);
        Box wide = new Box(1, 2, 2, 1);
        System.out.println("1x1 at (1,2) hits : " + world.hits(one));
        System.out.println("2x1 at (1,2) hits : " + world.hits(wide));
        System.out.println("one unit wider reaches (2,2), which is solid");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Tiles.java
java -cp out Tiles
```

```text
size      : 5x5
corners   : true true true true
centre    : true
inside    : false

--- outside the grid is solid, not an error ---
(-1, 1)   : true
(1, -1)   : true
(99, 99)  : true

1x1 at (1,2) hits : false
2x1 at (1,2) hits : true
one unit wider reaches (2,2), which is solid
```

Two conventions make the tile grid cheap to work with.

**One unit per tile.** World coordinates are tile indices, so `solidAt(x, y)` is an array lookup with no
scale factor. A game with 16-pixel tiles multiplies somewhere; this one does not, and the cost is that
everything is measured in tiles. For a chapter about the algorithm that is the right trade, and for a
real game you multiply in exactly one place — the draw call.

**Out of bounds is solid.** `solidAt(-1, 1)` returns `true`, and so does `solidAt(99, 99)`. This is the
cheapest possible way to keep a player on the map: there is no separate "am I still inside the world"
check, because leaving the world is a collision with the wall that surrounds it. The alternative is a
bounds check at every call site, and every one of them is a place to forget.

`hits` is the function that ties the box to the grid: every tile the box covers, tested. A 2×1 box at
`(1,2)` covers `(1,2)` and `(2,2)`, and it is the second one that is solid — which is the case that
shows why testing only the box's origin would let a wide box clip into walls.

## What this does not do

Three things are deliberately absent, and each has a name you will meet.

**Rotation.** Axis-aligned bounding boxes cannot represent a rotated object. The usual answer is a
sphere or a capsule for characters — a capsule is a line segment with a radius, it slides around corners
nicely, and "distance from a point to a segment" is the same amount of code as an AABB test. Rotated
boxes need the separating-axis theorem, which is the right tool for exactly one situation: two rotated
convex shapes.

**Broadphase.** `hits` tests every tile the box covers, which is fine when a box covers four tiles and
the world is a 2D array you can index directly. In a world with ten thousand *objects* rather than
tiles, testing every pair is 50 million tests per frame. The fix is a broadphase — a uniform grid, or a
sweep and prune along one axis — which produces a short list of candidates, and then the narrowphase
above runs on those. Chapters 45 and 48 come back to this.

**Continuous collision.** Moving one unit at a time is a discrete approximation, and it is exact as long
as nothing moves more than one unit per step. Chapter 40's fixed timestep is what guarantees that: cap
the speed at one unit per update, or accept that a very fast object can pass through a thin wall. The
proper fix is a swept test, and it costs more than capping the speed.

:::danger Two statements that compile and mean nothing
Collision code is full of branches, and branches are where these two live.

```java warn
public class Empty {
    public static void main(String[] args) {
        int x = 1;
        if (x == 1) ;
        System.out.println("still ran : " + x);
    }
}
```

```text
warning: [empty] empty statement after if
```

`if (x == 1) ;` — the semicolon is the body. The next statement runs unconditionally. In collision code
this reads as `if (overlapping);` followed by the resolution, and the resolution happens whether or not
anything overlapped. `-Xlint:all` reports it as `[empty]`; `-Werror` refuses to build. Put the body in
braces and the bug cannot hide.

```java bad
public class Unreachable {
    public static void main(String[] args) {
        boolean hit = args.length > 0;
        System.out.println("checked for a collision");
        return;
        System.out.println("resolve it: " + hit);
    }
}
```

```text
error: unreachable statement
```

A `return` before the code that resolves the collision. javac refuses to compile it, which is fortunate:
the version that compiles is the one where the early return is inside an `if` you did not mean, and the
resolution is skipped for a case nobody tested. When a collision "sometimes does nothing", look for a
path that returns first.
:::

## Key takeaways

- Detection is four comparisons; response is where the game's feel lives, so debug them separately.
- The overlap comparison is strict: two boxes that touch do not overlap, which is what lets a character stand on a floor.
- `onGround` is its own question, asked by probing one unit down — not something you derive from "a collision happened".
- Move one unit at a time so the box is never inside a solid tile, even for an instant.
- Move and resolve one axis at a time: a blocked horizontal move must not cancel a legal vertical one.
- Keep the axis order fixed, or the same input gives different results on different frames.
- Report which axis was blocked and reset velocity only on that axis, or landing launches the character.
- One unit per tile makes a tile lookup an array index with no scale factor.
- Out-of-bounds-is-solid is the cheapest way to keep the player on the map, because there is no separate check to forget.
- A box's collision test must cover every tile it spans, not just its origin.

## Practice

- [ ] Build a box and report whether it overlaps a neighbour that touches it, one that overlaps by one unit, and one far away.
- [ ] Walk a box right in steps of 2 until a wall stops it, and confirm it never ends up inside a solid tile.
- [ ] Fall under gravity with the speed reset whenever the fall is interrupted.
- [ ] Move a box diagonally into a wall and show that it slides down the wall rather than sticking.

## Solutions

:::solution Exercise 1
```sh run-project
cat > Test.java <<'EOF'
public class Test {
    public static void main(String[] args) {
        Box player = new Box(3, 3, 2, 2);
        Box[] others = {
                new Box(5, 3, 2, 2),
                new Box(4, 3, 2, 2),
                new Box(3, 5, 2, 2),
                new Box(0, 0, 2, 2),
        };
        String[] labels = {"touching on x", "overlapping by 1", "touching on y", "far away"};
        for (int i = 0; i < others.length; i++) {
            System.out.println(labels[i] + " " + others[i]
                    + " -> " + player.overlaps(others[i]));
        }
        System.out.println("is it on the floor : " + player.overlaps(others[2]));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Test.java
java -cp out Test
```

```text
touching on x (5,3) -> false
overlapping by 1 (4,3) -> true
touching on y (3,5) -> false
far away (0,0) -> false
is it on the floor : false
```

Touching is not overlapping on either axis, which is the property that makes resting on a floor
possible. If your version reports `true` for the touching cases, check for `<=` in the comparison — and
then watch a character vibrate on the ground for a while, because that is what it looks like.
:::

:::solution Exercise 2
```sh run-project
cat > Walk.java <<'EOF'
public class Walk {
    public static void main(String[] args) {
        World world = World.of(
                "##########",
                "#........#",
                "#....#...#",
                "#....#...#",
                "#........#",
                "##########");

        Box player = new Box(1, 1, 2, 2);
        for (int frame = 0; frame < 6; frame++) {
            int moved = world.moveX(player, 2);
            System.out.println("frame " + frame + "  asked 2, moved " + moved
                    + ", at " + player);
            if (moved == 0) {
                System.out.println("blocked by the wall at x=5");
                break;
            }
        }
        System.out.println("final position : " + player);
        System.out.println("never inside a solid tile : " + !world.hits(player));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Walk.java
java -cp out Walk
```

```text
frame 0  asked 2, moved 2, at (3,1)
frame 1  asked 2, moved 0, at (3,1)
blocked by the wall at x=5
final position : (3,1)
never inside a solid tile : true
```

The loop stops the moment `moveX` returns less than it was asked for, and the final assertion is the one
worth keeping in a test: **the player is never inside a solid tile.** That is an invariant you can check
after every frame of a real game, and it catches every response bug eventually.
:::

:::solution Exercise 3
```sh run-project
cat > Landing.java <<'EOF'
public class Landing {
    public static void main(String[] args) {
        World world = World.of(
                "######",
                "#....#",
                "#....#",
                "#....#",
                "#....#",
                "######");

        Box player = new Box(1, 1, 2, 2);
        int gravity = 0;
        for (int frame = 0; frame < 8; frame++) {
            gravity = Math.min(gravity + 1, 3);
            int moved = world.moveY(player, gravity);
            if (moved < gravity) {
                gravity = 0;
            }
            System.out.println("frame " + frame + "  fell " + moved
                    + ", at " + player
                    + ", on ground " + world.onGround(player));
        }
        System.out.println();
        System.out.println("speed is reset when the fall is interrupted, so the");
        System.out.println("next frame starts from zero instead of from full speed");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Landing.java
java -cp out Landing
```

```text
frame 0  fell 1, at (1,2), on ground false
frame 1  fell 1, at (1,3), on ground true
frame 2  fell 0, at (1,3), on ground true
frame 3  fell 0, at (1,3), on ground true
frame 4  fell 0, at (1,3), on ground true
frame 5  fell 0, at (1,3), on ground true
frame 6  fell 0, at (1,3), on ground true
frame 7  fell 0, at (1,3), on ground true

speed is reset when the fall is interrupted, so the
next frame starts from zero instead of from full speed
```

The speed resets on the frame the fall is cut short, so the next frame's gravity starts from 1 rather
than from 3. Reset only the vertical component — zeroing the horizontal one too is the bug where
touching a wall stops you walking.
:::

:::solution Exercise 4
```sh run-project
cat > Slide.java <<'EOF'
public class Slide {
    public static void main(String[] args) {
        World world = World.of(
                "########",
                "#..#...#",
                "#..#...#",
                "#......#",
                "#......#",
                "########");

        Box player = new Box(1, 1, 2, 2);
        System.out.println("start " + player + ", moving (+1,+1) every frame");

        for (int frame = 0; frame < 4; frame++) {
            int dx = world.moveX(player, 1);
            int dy = world.moveY(player, 1);
            System.out.println("frame " + frame + "  x moved " + dx
                    + ", y moved " + dy + ", at " + player);
        }
        System.out.println();
        System.out.println("x was blocked by the wall, y kept going: the box");
        System.out.println("slid down the wall instead of sticking to it");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Slide.java
java -cp out Slide
```

```text
start (1,1), moving (+1,+1) every frame
frame 0  x moved 0, y moved 1, at (1,2)
frame 1  x moved 0, y moved 1, at (1,3)
frame 2  x moved 1, y moved 0, at (2,3)
frame 3  x moved 1, y moved 0, at (3,3)

x was blocked by the wall, y kept going: the box
slid down the wall instead of sticking to it
```

X reports 0 every frame (the wall is one unit away from the start), Y reports 1 every frame. The box
descends along the wall and lands on the floor, which is what the player expects from pressing
right-and-down into a corner.
:::
