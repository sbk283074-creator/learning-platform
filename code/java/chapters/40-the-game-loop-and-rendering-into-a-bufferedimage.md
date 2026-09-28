---
chapter: 40
part: 7
title: The Game Loop and Rendering into a BufferedImage
summary: A game is two loops pretending to be one: an update loop that must run at a fixed rate and a render loop that runs as fast as it can. Fixed timestep with an accumulator, why variable timestep makes the same second produce different physics, tunnelling, the spiral of death and the clamp that prevents it, and rendering into a BufferedImage so that every frame can be asserted on as pixels and printed as text.
minutes: 75
tags: [game, loop, timestep, bufferedimage, pixels, rendering, headless]
---

A game is two loops pretending to be one. One of them updates the world — move the ball, resolve the
collision, advance the animation — and it must happen at a **fixed rate**, because the physics only
means something if a step is always the same size. The other one draws, and it should happen as often
as the machine allows, because a frame the machine could have drawn is a frame the player did not see.

Beginners write one loop, and the first three bugs of every game come from that decision. You move the
ball by `speed * deltaTime` where `deltaTime` is however long the last frame took, and now your game
plays differently on a 144 Hz monitor than on a laptop at 30. You move the ball by a fixed amount per
frame, and now it moves twice as fast on a fast machine. You notice that a slow frame makes the next
frame do more work, and you have built a machine that can never catch up.

This chapter separates the two loops, and it renders into a `BufferedImage` so that every claim about
what is on screen can be checked.

## A canvas you can assert on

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

// ===== Loop.java =====

/**
 * A fixed-timestep loop, in whole milliseconds. No wall clock anywhere: the
 * caller supplies how long the frame took, which is what makes a game testable.
 */
public final class Loop {
    public static final long STEP_MS = 16;

    private long accumulated;
    private long steps;
    private int clamped;

    /**
     * Consumes the elapsed time in whole steps. `maxSteps` is the spiral-of-death
     * guard: without it, one slow frame makes the next frame do more work, which
     * makes it slower, until the game is a slideshow that never catches up.
     */
    public int advance(long elapsedMs, int maxSteps) {
        accumulated += elapsedMs;
        int ran = 0;
        while (accumulated >= STEP_MS && ran < maxSteps) {
            accumulated -= STEP_MS;
            steps++;
            ran++;
        }
        if (accumulated >= STEP_MS) {
            accumulated = 0;
            clamped++;
        }
        return ran;
    }

    /** How far into the next step we are, as a percentage. Render interpolation uses it. */
    public int alphaPercent() {
        return (int) (accumulated * 100 / STEP_MS);
    }

    public long steps() {
        return steps;
    }

    public int clamped() {
        return clamped;
    }
}

// ===== Game.java =====

public final class Game {
    private static final int WIDTH = 24;
    private static final int HEIGHT = 6;

    public static void main(String[] args) {
        Canvas canvas = new Canvas(WIDTH, HEIGHT);
        canvas.rect(2, 1, 4, 3, 0x3366cc);
        canvas.rect(9, 2, 2, 2, 0xcc3333);
        canvas.set(14, 4, 0xffffff);

        System.out.println("--- one frame, as text ---");
        for (String row : canvas.rows()) {
            System.out.println(row);
        }
        System.out.println("lit pixels : " + canvas.lit());
        System.out.println("a lit one  : " + Canvas.hex(canvas.get(3, 2)));
        System.out.println("a dark one : " + Canvas.hex(canvas.get(0, 0)));

        System.out.println();
        System.out.println("--- how many steps a frame is worth ---");
        for (long frame : new long[]{8, 16, 33, 100, 500}) {
            Loop loop = new Loop();
            int ran = loop.advance(frame, 5);
            System.out.println(frame + " ms frame -> " + ran + " step(s), "
                    + loop.alphaPercent() + "% into the next, clamped "
                    + loop.clamped() + " time(s)");
        }

        System.out.println();
        System.out.println("--- a ball, eight frames of 33 ms ---");
        Loop loop = new Loop();
        int x = 1;
        int dx = 1;
        for (int frame = 0; frame < 8; frame++) {
            int steps = loop.advance(33, 5);
            for (int s = 0; s < steps; s++) {
                x += dx;
                if (x == 0 || x == WIDTH - 1) {
                    dx = -dx;
                }
            }
            System.out.println("frame " + frame + "  steps " + steps + "  x " + x);
        }
        System.out.println("total steps : " + loop.steps());

        canvas.clear();
        canvas.set(x, 3, 0xffffff);
        for (String row : canvas.rows()) {
            System.out.println(row);
        }
    }
}
```

```text
--- one frame, as text ---
........................
..####..................
..####...##.............
..####...##.............
..............#.........
........................
lit pixels : 17
a lit one  : 0x3366cc
a dark one : 0x000000

--- how many steps a frame is worth ---
8 ms frame -> 0 step(s), 50% into the next, clamped 0 time(s)
16 ms frame -> 1 step(s), 0% into the next, clamped 0 time(s)
33 ms frame -> 2 step(s), 6% into the next, clamped 0 time(s)
100 ms frame -> 5 step(s), 0% into the next, clamped 1 time(s)
500 ms frame -> 5 step(s), 0% into the next, clamped 1 time(s)

--- a ball, eight frames of 33 ms ---
frame 0  steps 2  x 3
frame 1  steps 2  x 5
frame 2  steps 2  x 7
frame 3  steps 2  x 9
frame 4  steps 2  x 11
frame 5  steps 2  x 13
frame 6  steps 2  x 15
frame 7  steps 2  x 17
total steps : 16
........................
........................
........................
.................#......
........................
........................
```

Three things in that transcript are the foundation of this whole part of the book.

**The frame is text.** `rows()` prints `#` where a pixel is lit and `.` where it is not, which means a
rendering bug is a diff. This is the entire reason for rendering into a `BufferedImage` rather than
onto a window: a window cannot be asserted on, and an image can.

**Drawing off the edge is not an error.** `set` clips. Every frame of every game draws something partly
off-screen — a sprite walking out of a room, a tile at the edge of the view — and if that throws, the
game throws sixty times a second. Clipping in the drawing function is what makes "draw at x" a total
function instead of a partial one.

**The loop never reads the clock.** `advance(elapsedMs)` takes the frame time as an argument. That is
the decision that makes a game testable: a test says "here is a 33 ms frame" and gets an answer, and
the answer does not depend on how busy the machine is. A loop that calls `System.nanoTime()` itself is
a loop you can only test by waiting.

## Fixed timestep, and what the accumulator is for

The loop's job is to convert *variable* frame times into a *fixed* number of updates:

```java
public int advance(long elapsedMs, int maxSteps) {
    accumulated += elapsedMs;
    int ran = 0;
    while (accumulated >= STEP_MS && ran < maxSteps) {
        accumulated -= STEP_MS;
        steps++;
        ran++;
    }
    if (accumulated >= STEP_MS) {
        accumulated = 0;
        clamped++;
    }
    return ran;
}
```

`accumulated` is the time the world owes you. A frame of 8 ms does not produce an update — it produces
half of one, which the accumulator remembers, and the next 8 ms frame completes it. A frame of 33 ms
produces two updates and carries 1 ms forward. Over any stretch of time, the number of updates is
`elapsed / STEP_MS`, whatever happened frame by frame.

`alphaPercent()` is the leftover, and it exists for one reason: **rendering happens between updates.**
If you draw at the moment the update finishes, then at 100 fps you draw the same state twice in a row
and the motion stutters. The fix is to interpolate the draw by `alpha` — draw the ball at
`previous + (current - previous) * alpha` — which costs you one previous-position field per moving
thing and buys smooth motion at any frame rate.

### Why variable timestep is not the same thing

```sh run-project
cat > Timestep.java <<'EOF'
public class Timestep {
    private static final int WALL = 8;

    public static void main(String[] args) {
        System.out.println("--- one second, variable timestep: updates == frames ---");
        for (int fps : new int[]{100, 50, 25, 10}) {
            System.out.println(String.format("%4d fps : %3d update(s)",
                    fps, updates(fps)));
        }
        System.out.println("the simulation ran a different number of times");

        System.out.println();
        System.out.println("--- the same second, fixed timestep ---");
        for (int fps : new int[]{100, 50, 25, 10}) {
            Loop loop = new Loop();
            int frames = fps;
            long frameMs = 1000L / fps;
            for (int f = 0; f < frames; f++) {
                loop.advance(frameMs, 40);
            }
            System.out.println(String.format("%4d fps : %3d update(s)",
                    fps, loop.steps()));
        }
        System.out.println("the simulation ran the same number of times");

        System.out.println();
        System.out.println("--- tunnelling: at 10 fps the ball is never in the wall ---");
        System.out.println("wall at x = " + WALL);
        System.out.println("variable, 10 fps : " + variable(10));
        System.out.println("fixed,    10 fps : " + fixed(10));

        System.out.println();
        System.out.println("--- and the guard, without which one slow frame is fatal ---");
        Loop capped = new Loop();
        System.out.println("500 ms, cap of  5 : " + capped.advance(500, 5) + " steps");
        Loop roomy = new Loop();
        System.out.println("500 ms, cap of 40 : " + roomy.advance(500, 40) + " steps");
    }

    static int updates(int fps) {
        return fps;
    }

    /** One second at `fps`, moving 60 px per second, scaled by the frame time. */
    static String variable(int fps) {
        int step = 60 / fps;
        int x = 5;
        for (int frame = 0; frame < fps; frame++) {
            x += step;
            if (x == WALL) {
                return "hit the wall at x=" + x;
            }
        }
        return "passed through to x=" + x;
    }

    /** The same second, but the step is one pixel because the timestep is fixed. */
    static String fixed(int fps) {
        Loop loop = new Loop();
        long frameMs = 1000L / fps;
        int x = 5;
        for (int frame = 0; frame < fps; frame++) {
            for (int s = 0; s < loop.advance(frameMs, 40); s++) {
                x += 1;
                if (x == WALL) {
                    return "hit the wall at x=" + x;
                }
            }
        }
        return "passed through to x=" + x;
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Timestep.java
java -cp out Timestep
```

```text
--- one second, variable timestep: updates == frames ---
 100 fps : 100 update(s)
  50 fps :  50 update(s)
  25 fps :  25 update(s)
  10 fps :  10 update(s)
the simulation ran a different number of times

--- the same second, fixed timestep ---
 100 fps :  62 update(s)
  50 fps :  62 update(s)
  25 fps :  62 update(s)
  10 fps :  62 update(s)
the simulation ran the same number of times

--- tunnelling: at 10 fps the ball is never in the wall ---
wall at x = 8
variable, 10 fps : passed through to x=65
fixed,    10 fps : hit the wall at x=8

--- and the guard, without which one slow frame is fatal ---
500 ms, cap of  5 : 5 steps
500 ms, cap of 40 : 31 steps
```

Read the two halves of that transcript. In the first, one second of play produces a different number of
updates depending on the frame rate, and the ball moves a different distance per update to compensate —
so the total distance is *roughly* the same and the **sequence of positions is completely different.**
Collision detection does not care about the total. It cares whether the ball was ever inside the wall,
and "was it" is a question about the sequence.

The tunnelling section is that bug in five lines. At 10 fps the ball moves 6 px per update and steps
from `x = 5` to `x = 11`, straight through a wall at `x = 8`; it was never at 8, so no collision was
ever detected. At the same 10 fps with a fixed timestep it moves 1 px per update, and it is at 8 on the
third update, and the collision happens. Same frame rate, same speed, same wall — the only difference
is whether the step size is fixed.

There is a name for the fix people reach for instead: **swept collision**, where you test the whole
segment the object travelled rather than its endpoint. It works, and it is more code, and it has its own
failure mode when two moving things collide. A fixed timestep is cheaper and it fixes the other bugs
too, which is why it is the default.

:::pitfall The spiral of death
The `maxSteps` parameter is not an optimisation, it is the thing that keeps the game alive. Without it:
a frame takes 500 ms because of a garbage collection pause; the accumulator is now owed 31 updates;
the next frame runs 31 updates, which takes longer than 500 ms; the accumulator is now owed even more.
The game does not slow down, it **stops**, and it stops permanently — every frame is spent servicing a
backlog that grows faster than it is consumed. The name for this is the spiral of death, and it is
most visible on the slowest machine you support.

```sh run-project
cat > Spiral.java <<'EOF'
public class Spiral {
    public static void main(String[] args) {
        Loop loop = new Loop();

        System.out.println("--- ten healthy frames ---");
        for (int frame = 0; frame < 10; frame++) {
            loop.advance(16, 40);
        }
        System.out.println("steps so far : " + loop.steps());

        System.out.println("--- then a two-second stall ---");
        System.out.println("steps taken  : " + loop.advance(2000, 40));
        System.out.println("alpha after  : " + loop.alphaPercent() + "%");
        System.out.println("clamped      : " + loop.clamped() + " time(s)");

        System.out.println("--- and the next frame is ordinary again ---");
        System.out.println("steps taken  : " + loop.advance(16, 40));
        System.out.println("the backlog was dropped, not deferred");

        System.out.println();
        Loop unguarded = new Loop();
        System.out.println("the same stall with a cap of 5 : "
                + unguarded.advance(2000, 5) + " steps");
        System.out.println("the game gives up sooner and stays responsive");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Spiral.java
java -cp out Spiral
```

```text
--- ten healthy frames ---
steps so far : 10
--- then a two-second stall ---
steps taken  : 40
alpha after  : 0%
clamped      : 1 time(s)
--- and the next frame is ordinary again ---
steps taken  : 1
the backlog was dropped, not deferred

the same stall with a cap of 5 : 5 steps
the game gives up sooner and stays responsive
```

The parameter is a statement about what you would rather lose: **simulated time, or responsiveness.**
Dropping the backlog means the simulation jumps — the ball teleports, a second of gameplay is skipped —
and the game continues. Not dropping it means the simulation is faithful and the game is unplayable.
Games choose responsiveness, because a player who sees a jump blames the game for one frame and a
player who sees a freeze stops playing.
:::

## Pixels

```sh run-project
cat > Pixels.java <<'EOF'
public class Pixels {
    public static void main(String[] args) {
        Canvas canvas = new Canvas(8, 4);
        System.out.println("fresh canvas, lit : " + canvas.lit());
        System.out.println("colour of (0,0)   : " + Canvas.hex(canvas.get(0, 0)));

        canvas.rect(2, 1, 3, 2, 0x00ff00);
        System.out.println("after a rect      : " + canvas.lit());
        System.out.println("colour inside     : " + Canvas.hex(canvas.get(3, 2)));
        System.out.println("colour outside    : " + Canvas.hex(canvas.get(6, 3)));

        System.out.println();
        System.out.println("--- drawing off the edge is not an error ---");
        canvas.rect(6, 3, 8, 8, 0xff0000);
        System.out.println("lit after         : " + canvas.lit());
        System.out.println("clipped, not wrapped");

        canvas.set(-1, -1, 0xffffff);
        canvas.set(99, 99, 0xffffff);
        System.out.println("still             : " + canvas.lit());

        System.out.println();
        for (String row : canvas.rows()) {
            System.out.println(row);
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Pixels.java
java -cp out Pixels
```

```text
fresh canvas, lit : 0
colour of (0,0)   : 0x000000
after a rect      : 6
colour inside     : 0x00ff00
colour outside    : 0x000000

--- drawing off the edge is not an error ---
lit after         : 8
clipped, not wrapped
still             : 8

........
..###...
..###...
......##
```

`BufferedImage.setRGB` and `getRGB` take and return one `int` per pixel: eight bits each of alpha, red,
green and blue, packed as `0xAARRGGBB`. Two consequences follow from that, and both of them surprise
people.

**It is not a `Color` object per pixel.** `BufferedImage.TYPE_INT_RGB` stores the pixels in one
`int[]`, so a 1920×1080 frame is about 8 MB of contiguous memory and a full-screen clear is one
`Arrays.fill`. A `Color[][]` of the same size would be two million objects.

**`getRGB` on a pixel you set is not always what you put in.** With `TYPE_INT_RGB` there is no alpha
channel, so writing `0x80FF0000` — half-transparent red — and reading it back gives you an opaque
colour, because the alpha was discarded on the way in. That is the right behaviour for an opaque
screen, and the wrong behaviour if you were hoping the image would remember. Chapter 41 uses
`TYPE_INT_ARGB` for sprites precisely because sprites do need alpha.

Clipping is the other half of the transcript. `rect(6, 3, 8, 8)` on an 8×4 canvas draws a 2×1 rectangle:
the part that is on the canvas. The count goes up by exactly 2 and nothing throws. Negative coordinates
and coordinates past the end behave the same way.

:::scenario The colour you set is not the colour you get

A test renders a half-transparent red square onto a `TYPE_INT_RGB` canvas, reads the pixel back, and
expects `0x80FF0000`. It gets `0xFFFF0000`. Nothing threw, the square is in the right place, and the
test fails on a value that looks like a typo in the test.

Work out where the alpha went, and whether the test or the canvas is wrong.

:::solution
1. **The alpha was discarded on the way in, not lost on the way out.** `TYPE_INT_RGB` has no alpha
   channel: a pixel is 24 bits in an `int`. `setRGB` keeps the low 24 bits and drops the top eight, so
   `0x80FF0000` is stored as `0x00FF0000`.
2. **The read is not lying, it is re-describing.** `getRGB` on an image with no alpha reports every
   pixel as opaque, because that is what the image can represent — hence the `0xFF` in the top byte.
   Write `0x80FF0000`, read `0xFFFF0000`: the round trip is lossy in exactly the byte you cared about.
3. **The canvas is right and the test was wrong.** An opaque screen is what a game frame is; a frame
   buffer with an alpha channel is four bytes per pixel spent on information the display throws away.
   Ask for alpha when you need it — `TYPE_INT_ARGB` is the type that keeps it, which is why sprites use
   it and the frame buffer does not. Choosing the type is choosing the contract.
4. **The general rule: `getRGB` returns what the image can represent, not what you passed in.** Every
   lossy step between the write and the read is invisible at the call site, so the only thing that finds
   it is a round-trip test — and a round-trip test is two lines.
5. **The same trap is everywhere a value is narrowed**: a colour into a channel with no room for it, a
   `long` into an `int`, a `float` into a `double` and back. Write a value, read it, compare. If the
   comparison can fail, it will, and it will fail on the one input you did not try.
:::

## A frame you can keep

```sh run-project
cat > Png.java <<'EOF'
import java.awt.image.BufferedImage;
import java.io.File;
import javax.imageio.ImageIO;

public class Png {
    public static void main(String[] args) throws Exception {
        Canvas canvas = new Canvas(6, 3);
        canvas.rect(1, 1, 2, 1, 0xff8800);

        File file = new File("frame.png");
        ImageIO.write(canvas.image(), "png", file);
        BufferedImage back = ImageIO.read(file);

        System.out.println("written      : " + file.getName());
        System.out.println("read back    : " + back.getWidth() + "x" + back.getHeight());
        System.out.println("same size    : "
                + (back.getWidth() == canvas.width()
                   && back.getHeight() == canvas.height()));

        boolean same = true;
        for (int y = 0; y < canvas.height(); y++) {
            for (int x = 0; x < canvas.width(); x++) {
                if (back.getRGB(x, y) != canvas.get(x, y)) {
                    same = false;
                }
            }
        }
        System.out.println("pixels equal : " + same);
        System.out.println("a pixel      : " + Canvas.hex(back.getRGB(1, 1)));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Png.java
java -cp out Png
```

```text
written      : frame.png
read back    : 6x3
same size    : true
pixels equal : true
a pixel      : 0xff8800
```

`ImageIO.write` is the whole of the "screenshot" feature, and more usefully it is the whole of the
**golden-image test**: render a frame, write it, and compare it to the frame the previous build
produced. A test that asserts `lit() == 42` tells you a pixel count changed; a test that diffs two PNGs
tells you *which* pixel and *how*. The round-trip above — write, read back, compare every pixel — is the
cheapest version of that, and it is enough to catch the bug where `ImageIO.write` silently returns
`false` because no writer for `png` was found on a trimmed runtime image.

:::danger A `switch` that falls through is a state machine that lies
Game state is the natural place for a `switch`, and a missing `break` is the classic bug:

```java warn
public class States {
    public static void main(String[] args) {
        int state = 1;
        switch (state) {
            case 1:
                System.out.println("walking");
            case 2:
                System.out.println("jumping");
                break;
            default:
                break;
        }
    }
}
```

```text
warning: [fallthrough] possible fall-through into case
```

State `1` prints both `walking` and `jumping`, because execution fell through. `-Xlint:all` catches it
as `[fallthrough]`, which is why this book compiles every example with `-Xlint:all -Werror`: the
compiler knows about this bug and will only tell you if you ask.

The modern fix is a `switch` *expression* with arrow labels, which cannot fall through at all — the
syntax has no `break` and no fallthrough, so the bug is not merely detected but impossible. Chapter 16
introduced them; every state machine in this part of the book uses them.

Related, and worth naming because it is the same class of mistake: a method with a branch that returns
and no fall-through return at the end is a compile error, not a warning.

```java bad
public class MissingReturn {
    public static void main(String[] args) {
        System.out.println(clamp(5, 0, 10));
    }

    static int clamp(int v, int lo, int hi) {
        if (v < lo) {
            return lo;
        }
        if (v > hi) {
            return hi;
        }
    }
}
```

```text
error: missing return statement
```

`clamp` handles "too low" and "too high" and forgets "just right", which is the case that happens almost
every time. javac refuses to compile it. Compare with the version that returns `v` at the end and
compiles silently while returning `0` — the compiler catches the *absent* branch and cannot catch the
*wrong* one.
:::

## Where the window comes in

Everything above is headless, and the window is the last thing you add, not the first. When you do:

```java
JFrame frame = new JFrame("bulletin");
frame.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
frame.add(new JPanel() {
    @Override
    protected void paintComponent(Graphics g) {
        super.paintComponent(g);
        g.drawImage(canvas.image(), 0, 0, null);
    }
});
frame.pack();
frame.setVisible(true);
```

The panel's `paintComponent` draws the `BufferedImage`, and nothing else. Game state lives in objects
that have never heard of Swing; the panel is a view that reads them. That separation is what made every
transcript in this chapter possible, and it is the same separation that makes the game testable in
Chapter 48.

The one rule you cannot avoid: **Swing is single-threaded.** Everything that touches a component must
run on the event dispatch thread, and your game loop must not. Chapter 42 is about the seam between
them. Until then, note that `repaint()` is the only thing the loop is allowed to call, and it is safe
from any thread.

## Key takeaways

- A game is two loops: update at a fixed rate, render as fast as you can.
- A fixed timestep means the same elapsed time always produces the same number of updates, whatever the frame rate did.
- The accumulator converts variable frame times into fixed updates; `alpha` is the leftover, and interpolation by `alpha` is what makes motion smooth above 60 fps.
- Variable timestep gives roughly the same total distance but a completely different sequence of positions — and collision detection is a question about the sequence.
- Tunnelling is what happens when one update moves an object further than the obstacle is thick; a fixed timestep fixes it for free.
- Without a `maxSteps` clamp, one slow frame creates a backlog that grows faster than it is consumed: the spiral of death.
- The clamp trades simulated time for responsiveness, and games choose responsiveness.
- Rendering into a `BufferedImage` makes a frame assertable and printable; a window can be neither.
- Drawing off the edge must clip, not throw — every frame draws something partly off-screen.
- `TYPE_INT_RGB` discards alpha, so a pixel you write is not always the pixel you read back.
- A loop that takes its frame time as a parameter is testable; one that calls `nanoTime()` itself can only be tested by waiting.

## Practice

- [ ] Draw two rectangles of different colours on one canvas, print it as text, and report the number of lit pixels.
- [ ] Report how many updates frames of 8, 16, 33, 50 and 100 ms produce with a cap of 4, and how many sixty 16 ms frames produce in total.
- [ ] Draw a rectangle that overflows the canvas on every side and show that only the visible part is drawn.
- [ ] Write a canvas to a PNG, read it back, and assert that every pixel survived the round trip.

## Solutions

:::solution Exercise 1
```sh run-project
cat > Draw.java <<'EOF'
public class Draw {
    public static void main(String[] args) {
        Canvas canvas = new Canvas(20, 5);
        canvas.rect(3, 1, 6, 2, 0x0000ff);
        canvas.rect(12, 2, 3, 3, 0x00ff00);
        for (String row : canvas.rows()) {
            System.out.println(row);
        }
        System.out.println("lit pixels : " + canvas.lit());
        System.out.println("colour     : " + Canvas.hex(canvas.get(4, 2)));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Draw.java
java -cp out Draw
```

```text
....................
...######...........
...######...###.....
............###.....
............###.....
lit pixels : 21
colour     : 0x0000ff
```

Two rectangles, 12 + 9 = 21 lit pixels, and the corner pixel is the colour of whichever rectangle owns
it. The overlapping case is worth trying on your own: the second `rect` overwrites the first, because
`set` assigns rather than blends. Blending needs alpha, which is Chapter 41.
:::

:::solution Exercise 2
```sh run-project
cat > Steps.java <<'EOF'
public class Steps {
    public static void main(String[] args) {
        for (long frame : new long[]{8, 16, 33, 50, 100}) {
            Loop loop = new Loop();
            int ran = loop.advance(frame, 4);
            System.out.println(frame + " ms -> " + ran + " step(s), "
                    + loop.alphaPercent() + "% into the next");
        }
        System.out.println();
        Loop loop = new Loop();
        int total = 0;
        for (int frame = 0; frame < 60; frame++) {
            total += loop.advance(16, 4);
        }
        System.out.println("sixty 16 ms frames gave " + total + " steps");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Steps.java
java -cp out Steps
```

```text
8 ms -> 0 step(s), 50% into the next
16 ms -> 1 step(s), 0% into the next
33 ms -> 2 step(s), 6% into the next
50 ms -> 3 step(s), 12% into the next
100 ms -> 4 step(s), 0% into the next

sixty 16 ms frames gave 60 steps
```

Note the 8 ms row: zero updates, and 50% banked. That is the accumulator working — a frame too short to
deserve an update is not wasted, it is remembered. And sixty 16 ms frames give sixty updates, because
16 ms is exactly one step.
:::

:::solution Exercise 3
```sh run-project
cat > Clip.java <<'EOF'
public class Clip {
    public static void main(String[] args) {
        Canvas canvas = new Canvas(6, 3);
        System.out.println("size          : " + canvas.width() + "x" + canvas.height());

        canvas.rect(4, 1, 10, 10, 0xffffff);
        System.out.println("lit, clipped  : " + canvas.lit());
        System.out.println("expected      : " + (2 * 2));
        for (String row : canvas.rows()) {
            System.out.println(row);
        }

        canvas.set(-3, -3, 0xffffff);
        canvas.set(60, 60, 0xffffff);
        System.out.println("lit, still    : " + canvas.lit());
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Clip.java
java -cp out Clip
```

```text
size          : 6x3
lit, clipped  : 4
expected      : 4
......
....##
....##
lit, still    : 4
```

`rect(4, 1, 10, 10)` on a 6×3 canvas draws 2×2 = 4 pixels. Everything else is clipped, and the two
out-of-range `set` calls change nothing at all.
:::

:::solution Exercise 4
```sh run-project
cat > RoundTrip.java <<'EOF'
import java.awt.image.BufferedImage;
import java.io.File;
import javax.imageio.ImageIO;

public class RoundTrip {
    public static void main(String[] args) throws Exception {
        Canvas canvas = new Canvas(8, 4);
        canvas.rect(2, 1, 3, 2, 0x123456);
        canvas.set(7, 3, 0xabcdef);

        File file = new File("shot.png");
        ImageIO.write(canvas.image(), "png", file);
        BufferedImage back = ImageIO.read(file);

        int same = 0;
        for (int y = 0; y < canvas.height(); y++) {
            for (int x = 0; x < canvas.width(); x++) {
                if (back.getRGB(x, y) == canvas.get(x, y)) {
                    same++;
                }
            }
        }
        System.out.println("pixels        : " + (canvas.width() * canvas.height()));
        System.out.println("identical     : " + same);
        System.out.println("round-tripped : " + (same == canvas.width() * canvas.height()));
        System.out.println("corner pixel  : " + Canvas.hex(back.getRGB(7, 3)));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out RoundTrip.java
java -cp out RoundTrip
```

```text
pixels        : 32
identical     : 32
round-tripped : true
corner pixel  : 0xabcdef
```

The whole canvas survives, including the corner pixel written by a single `set`. If that comparison ever
fails on a runtime image, the cause is almost always that `jdk.imageio` was not in the module list —
which is Chapter 38's bug wearing a different hat.
:::
