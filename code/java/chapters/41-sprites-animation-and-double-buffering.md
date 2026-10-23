---
chapter: 41
part: 7
title: Sprites, Animation and Double Buffering
summary: A sprite is an image with holes in it, and the holes are the whole difficulty. Alpha as a fourth channel and why TYPE_INT_RGB cannot hold it, drawing a sprite without drawing its transparent pixels, animation as a frame sequence with three modes that cover almost everything, sprite sheets and the shared-memory trap in getSubimage, and double buffering as the reason a frame is one visible state instead of forty.
minutes: 75
tags: [sprites, animation, alpha, double-buffering, atlas, bufferedimage]
---

Chapter 40's canvas could only hold solid rectangles, which is not a game. A sprite is an image with
holes in it — the parts of the rectangle that are not the character — and those holes are where the
difficulty lives. Draw the whole rectangle and your hero is a box with a person painted on it.

This chapter adds the fourth channel that makes holes possible, builds animation on top of the fixed
timestep from Chapter 40, and then solves a problem that has nothing to do with either: a frame is not
one drawing, it is forty drawings, and the player must never see thirty-nine of them.

## A sprite with holes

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

// ===== Sprite.java =====

import java.awt.image.BufferedImage;

/**
 * A sprite built from a text pattern and a palette, because this book has no image
 * assets and a sprite defined in the source can be read, diffed and asserted on.
 * '.' is transparent; any other character indexes the palette.
 */
public final class Sprite {
    private final BufferedImage image;

    private Sprite(int width, int height) {
        this.image = new BufferedImage(width, height, BufferedImage.TYPE_INT_ARGB);
    }

    public static Sprite of(String[] rows, int... palette) {
        Sprite sprite = new Sprite(rows[0].length(), rows.length);
        for (int y = 0; y < rows.length; y++) {
            for (int x = 0; x < rows[y].length(); x++) {
                char c = rows[y].charAt(x);
                if (c == '.') {
                    continue;
                }
                sprite.image.setRGB(x, y, palette[Character.digit(c, 10) - 1]);
            }
        }
        return sprite;
    }

    public int width() {
        return image.getWidth();
    }

    public int height() {
        return image.getHeight();
    }

    public int at(int x, int y) {
        return image.getRGB(x, y);
    }

    public boolean opaque(int x, int y) {
        return (image.getRGB(x, y) >>> 24) == 0xff;
    }

    public int opaqueCount() {
        int n = 0;
        for (int y = 0; y < height(); y++) {
            for (int x = 0; x < width(); x++) {
                if (opaque(x, y)) {
                    n++;
                }
            }
        }
        return n;
    }

    /** Transparent pixels are not drawn at all, which is the whole point of alpha. */
    public void drawOnto(Canvas canvas, int left, int top) {
        for (int y = 0; y < height(); y++) {
            for (int x = 0; x < width(); x++) {
                int argb = image.getRGB(x, y);
                if ((argb >>> 24) != 0) {
                    canvas.set(left + x, top + y, argb);
                }
            }
        }
    }

    public BufferedImage image() {
        return image;
    }
}

// ===== Anim.java =====

/**
 * A frame sequence. Three modes cover almost everything: loop for a walk cycle,
 * ping-pong for a door or a flame, once for an explosion that should end.
 */
public final class Anim {
    public enum Mode { LOOP, PING_PONG, ONCE }

    private final int frames;
    private final long frameMs;
    private final Mode mode;

    private int index;
    private int direction = 1;
    private long carry;
    private boolean done;

    public Anim(int frames, long frameMs, Mode mode) {
        this.frames = frames;
        this.frameMs = frameMs;
        this.mode = mode;
    }

    public void advance(long elapsedMs) {
        if (done) {
            return;
        }
        carry += elapsedMs;
        while (carry >= frameMs && !done) {
            carry -= frameMs;
            step();
        }
    }

    private void step() {
        switch (mode) {
            case LOOP -> index = (index + 1) % frames;
            case PING_PONG -> {
                index += direction;
                if (index >= frames - 1) {
                    index = frames - 1;
                    direction = -1;
                } else if (index <= 0) {
                    index = 0;
                    direction = 1;
                }
            }
            case ONCE -> {
                if (index < frames - 1) {
                    index++;
                } else {
                    done = true;
                }
            }
        }
    }

    public int index() {
        return index;
    }

    public boolean done() {
        return done;
    }

    public void reset() {
        index = 0;
        direction = 1;
        carry = 0;
        done = false;
    }
}

// ===== Scene.java =====

public final class Scene {
    private static final int[] PALETTE = {0xffcc2222, 0xff22cc22};

    public static void main(String[] args) {
        Sprite[] walk = {
                Sprite.of(new String[]{".1.", "111", ".1."}, PALETTE),
                Sprite.of(new String[]{"1.1", "121", "1.1"}, PALETTE),
        };

        System.out.println("--- the two frames ---");
        for (Sprite sprite : walk) {
            System.out.println(sprite.width() + "x" + sprite.height()
                    + ", opaque " + sprite.opaqueCount());
            System.out.println("  transparent at (0,0) : " + !sprite.opaque(0, 0));
            System.out.println("  opaque at (1,1)      : " + sprite.opaque(1, 1));
        }

        Canvas canvas = new Canvas(12, 5);
        walk[0].drawOnto(canvas, 1, 1);
        System.out.println();
        System.out.println("--- frame 0 on the canvas ---");
        for (String row : canvas.rows()) {
            System.out.println(row);
        }
        System.out.println("lit : " + canvas.lit());

        System.out.println();
        System.out.println("--- a walk cycle, 100 ms per tick ---");
        Anim anim = new Anim(2, 250, Anim.Mode.LOOP);
        for (int tick = 0; tick < 6; tick++) {
            anim.advance(100);
            canvas.clear();
            walk[anim.index()].drawOnto(canvas, 4, 1);
            System.out.println("tick " + tick + "  frame " + anim.index());
            for (String row : canvas.rows()) {
                System.out.println("  " + row);
            }
        }
    }
}
```

```text
--- the two frames ---
3x3, opaque 5
  transparent at (0,0) : true
  opaque at (1,1)      : true
3x3, opaque 7
  transparent at (0,0) : false
  opaque at (1,1)      : true

--- frame 0 on the canvas ---
............
..#.........
.###........
..#.........
............
lit : 5

--- a walk cycle, 100 ms per tick ---
tick 0  frame 0
  ............
  .....#......
  ....###.....
  .....#......
  ............
tick 1  frame 0
  ............
  .....#......
  ....###.....
  .....#......
  ............
tick 2  frame 1
  ............
  ....#.#.....
  ....###.....
  ....#.#.....
  ............
tick 3  frame 1
  ............
  ....#.#.....
  ....###.....
  ....#.#.....
  ............
tick 4  frame 0
  ............
  .....#......
  ....###.....
  .....#......
  ............
tick 5  frame 0
  ............
  .....#......
  ....###.....
  .....#......
  ............
```

`Sprite.of` takes a text pattern and a palette, and `.` means *transparent*. Two decisions there are
worth unpacking.

**The pattern is in the source, not in a file.** This book has no image assets, and it is not a
compromise: a sprite defined as text can be read in the page, diffed in a commit, and asserted on in a
test. A PNG can be none of those. When Chapter 48 builds the real game, the sprites are still patterns,
for exactly this reason.

**`drawOnto` skips transparent pixels entirely.** That single `if` is what a sprite *is*:

```java
int argb = image.getRGB(x, y);
if ((argb >>> 24) != 0) {
    canvas.set(left + x, top + y, argb);
}
```

Without it, every sprite would paint its own background over whatever was behind it, and a character
standing in front of a wall would erase the wall. Alpha is not decoration; it is the difference between
"placed on top of" and "replaces".

## Alpha is a channel, and not every image has it

```sh run-project
cat > Alpha.java <<'EOF'
import java.awt.AlphaComposite;
import java.awt.Graphics2D;
import java.awt.image.BufferedImage;

public class Alpha {
    public static void main(String[] args) {
        BufferedImage rgb = new BufferedImage(2, 1, BufferedImage.TYPE_INT_RGB);
        BufferedImage argb = new BufferedImage(2, 1, BufferedImage.TYPE_INT_ARGB);

        int half = 0x80ff0000;
        rgb.setRGB(0, 0, half);
        argb.setRGB(0, 0, half);

        System.out.println("wrote            : 0x80ff0000");
        System.out.println("from TYPE_INT_RGB  : " + show(rgb.getRGB(0, 0)));
        System.out.println("from TYPE_INT_ARGB : " + show(argb.getRGB(0, 0)));
        System.out.println("the RGB image threw the alpha away");

        System.out.println();
        BufferedImage sheet = new BufferedImage(4, 1, BufferedImage.TYPE_INT_ARGB);
        Graphics2D g = sheet.createGraphics();
        g.setColor(new java.awt.Color(0x0000ff));
        g.fillRect(0, 0, 4, 1);
        g.setComposite(AlphaComposite.getInstance(AlphaComposite.SRC_OVER, 0.5f));
        g.setColor(new java.awt.Color(0xff0000));
        g.fillRect(0, 0, 4, 1);
        g.dispose();
        System.out.println("blue, then red at 50% : " + show(sheet.getRGB(0, 0)));
        System.out.println("alpha channel         : "
                + (sheet.getRGB(0, 0) >>> 24));
    }

    static String show(int argb) {
        String hex = "00000000" + Integer.toHexString(argb);
        return "0x" + hex.substring(hex.length() - 8);
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Alpha.java
java -cp out Alpha
```

```text
wrote            : 0x80ff0000
from TYPE_INT_RGB  : 0xffff0000
from TYPE_INT_ARGB : 0x80ff0000
the RGB image threw the alpha away

blue, then red at 50% : 0xff80007f
alpha channel         : 255
```

That transcript has the single most useful fact about `BufferedImage` in it: **writing a
half-transparent pixel to a `TYPE_INT_RGB` image discards the alpha.** `0x80ff0000` goes in and
`0xffff0000` comes out, because an image with no alpha channel has nowhere to put the `0x80`. Nothing
throws and nothing warns — the value is simply changed on the way in.

The rule that follows is mechanical: **an image you composite needs `TYPE_INT_ARGB`; an image you
present does not.** Sprite sheets, overlays, anything you blend: ARGB. The frame you hand to the
screen: RGB, because there is nothing behind it and a quarter of the memory is being spent on a channel
nothing reads.

The second half is `AlphaComposite`. `SRC_OVER` is the one you want — "source over destination", the
standard "paint on top of" rule — and the float is how opaque the source is. Note what two passes at
25% produce: not 50%. Compositing is multiplicative, because each pass blends the new colour with what
is already there, and the second 25% is 25% of the way from the *result* to white, not from the
original. Anyone who has faded something out in a loop and watched it never quite disappear has met
this.

## Animation is a frame sequence, not a timer

```sh run-project
cat > Animation.java <<'EOF'
public class Animation {
    public static void main(String[] args) {
        System.out.println("--- loop, four frames, 200 ms each ---");
        Anim loop = new Anim(4, 200, Anim.Mode.LOOP);
        for (int tick = 0; tick < 10; tick++) {
            loop.advance(100);
            System.out.println("tick " + tick + "  frame " + loop.index());
        }

        System.out.println();
        System.out.println("--- ping-pong, four frames, 100 ms each ---");
        Anim swing = new Anim(4, 100, Anim.Mode.PING_PONG);
        for (int tick = 0; tick < 10; tick++) {
            swing.advance(100);
            System.out.println("tick " + tick + "  frame " + swing.index());
        }

        System.out.println();
        System.out.println("--- once, three frames, 100 ms each ---");
        Anim boom = new Anim(3, 100, Anim.Mode.ONCE);
        for (int tick = 0; tick < 5; tick++) {
            boom.advance(100);
            System.out.println("tick " + tick + "  frame " + boom.index()
                    + "  done " + boom.done());
        }
        boom.advance(1000);
        System.out.println("after it ends   frame " + boom.index()
                + "  done " + boom.done());
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Animation.java
java -cp out Animation
```

```text
--- loop, four frames, 200 ms each ---
tick 0  frame 0
tick 1  frame 1
tick 2  frame 1
tick 3  frame 2
tick 4  frame 2
tick 5  frame 3
tick 6  frame 3
tick 7  frame 0
tick 8  frame 0
tick 9  frame 1

--- ping-pong, four frames, 100 ms each ---
tick 0  frame 1
tick 1  frame 2
tick 2  frame 3
tick 3  frame 2
tick 4  frame 1
tick 5  frame 0
tick 6  frame 1
tick 7  frame 2
tick 8  frame 3
tick 9  frame 2

--- once, three frames, 100 ms each ---
tick 0  frame 1  done false
tick 1  frame 2  done false
tick 2  frame 2  done true
tick 3  frame 2  done true
tick 4  frame 2  done true
after it ends   frame 2  done true
```

`Anim` is twenty lines, and it is twenty lines because animation is not a timer — it is **an index into
a list, advanced by the fixed timestep from Chapter 40.** `advance(100)` with a 200 ms frame advances
the index every other call, and the `carry` field is what makes that exact. A `Timer` would have put
this on another thread, which is where animation bugs go to be unreproducible.

Three modes, and that is genuinely most of what games need:

| Mode | Moves | Use |
|---|---|---|
| `LOOP` | `0,1,2,3,0,1,2,3…` | walk cycles, idle breathes, anything continuous |
| `PING_PONG` | `0,1,2,3,2,1,0,1…` | a door, a flame, anything that must not jump from end to start |
| `ONCE` | `0,1,2` then `done()` | an explosion, a death, anything that ends |

`PING_PONG` exists because `LOOP` on a four-frame door animation snaps from "fully open" to "fully
closed" in one frame, and the eye reads that as a glitch. `ONCE` exists because a one-shot animation
that does not know it has finished keeps its state machine waiting forever; `done()` is the signal the
game uses to remove the object.

## Sprite sheets

```sh run-project
cat > Atlas.java <<'EOF'
import java.awt.image.BufferedImage;

public class Atlas {
    public static void main(String[] args) {
        int cell = 4;
        BufferedImage sheet = new BufferedImage(cell * 3, cell,
                BufferedImage.TYPE_INT_ARGB);
        for (int frame = 0; frame < 3; frame++) {
            for (int y = 0; y < cell; y++) {
                sheet.setRGB(frame * cell + y, y, 0xff0000ff);
            }
        }

        System.out.println("sheet     : " + sheet.getWidth() + "x" + sheet.getHeight());
        System.out.println("three cells of " + cell + "x" + cell);

        for (int frame = 0; frame < 3; frame++) {
            BufferedImage cellImage = sheet.getSubimage(frame * cell, 0, cell, cell);
            System.out.println("cell " + frame + "     : "
                    + cellImage.getWidth() + "x" + cellImage.getHeight()
                    + ", corner " + Canvas.hex(cellImage.getRGB(0, 0)));
        }

        System.out.println();
        BufferedImage shared = sheet.getSubimage(0, 0, cell, cell);
        shared.setRGB(0, 0, 0xff00ff00);
        System.out.println("a subimage shares pixels with the sheet");
        System.out.println("sheet corner : " + Canvas.hex(sheet.getRGB(0, 0)));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Atlas.java
java -cp out Atlas
```

```text
sheet     : 12x4
three cells of 4x4
cell 0     : 4x4, corner 0x0000ff
cell 1     : 4x4, corner 0x0000ff
cell 2     : 4x4, corner 0x0000ff

a subimage shares pixels with the sheet
sheet corner : 0x00ff00
```

One image, many frames, addressed by rectangle. The reason is not tidiness — it is that a graphics
driver would rather bind one texture and take twelve sub-rectangles out of it than bind twelve
separate images. Even in software rendering, one allocation beats twelve.

And then the trap, which is in the last two lines of that transcript: **`getSubimage` does not copy.**
It returns a view onto the same pixel array. Writing through it writes to the sheet. That is usually
what you want, because it means no allocation per frame — and it is exactly what you do not want if
you were expecting a frame you could draw into. The copy, when you need one, is:

```java
BufferedImage copy = new BufferedImage(w, h, BufferedImage.TYPE_INT_ARGB);
Graphics2D g = copy.createGraphics();
g.drawImage(sub, 0, 0, null);
g.dispose();
```

## Double buffering

```sh run-project
cat > Buffering.java <<'EOF'
public class Buffering {
    public static void main(String[] args) {
        Canvas front = new Canvas(8, 3);
        Canvas back = new Canvas(8, 3);

        System.out.println("--- drawing in three parts ---");
        back.rect(0, 0, 3, 1, 0xff0000);
        System.out.println("front after part 1 : " + front.lit());
        back.rect(3, 1, 3, 1, 0x00ff00);
        System.out.println("front after part 2 : " + front.lit());
        back.rect(0, 2, 8, 1, 0x0000ff);
        System.out.println("front after part 3 : " + front.lit());
        System.out.println("back, unseen       : " + back.lit());

        present(back, front);
        System.out.println("front after present: " + front.lit());

        System.out.println();
        System.out.println("--- and the next frame starts from a clean back buffer ---");
        back.clear();
        System.out.println("back cleared       : " + back.lit());
        System.out.println("front, still whole : " + front.lit());
        back.rect(2, 1, 4, 1, 0xffffff);
        present(back, front);
        for (String row : front.rows()) {
            System.out.println(row);
        }
    }

    /** The swap. One copy, one moment, no intermediate state is ever visible. */
    static void present(Canvas from, Canvas to) {
        for (int y = 0; y < from.height(); y++) {
            for (int x = 0; x < from.width(); x++) {
                to.set(x, y, from.get(x, y));
            }
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Buffering.java
java -cp out Buffering
```

```text
--- drawing in three parts ---
front after part 1 : 0
front after part 2 : 0
front after part 3 : 0
back, unseen       : 14
front after present: 14

--- and the next frame starts from a clean back buffer ---
back cleared       : 0
front, still whole : 14
........
..####..
........
```

Here is the problem, which has nothing to do with sprites. A frame is drawn in parts: background, then
the tiles, then the entities, then the HUD, and each part is a separate drawing operation. If the
player's screen is the thing being drawn into, then between the background and the HUD there is a
moment when the screen shows **last frame's HUD over this frame's background.** On a real display that
reads as flicker or tearing, and it is worse the more you draw.

The fix is older than Java: draw into an image nobody is looking at, and then put the finished image on
the screen in one step. The transcript's numbers are the whole argument — `front` stays at `0` lit
pixels through three separate drawing operations, and becomes complete at the moment of the swap.
**One frame, one visible state.**

In Swing you get this for free: `JComponent` is double-buffered by default, `paintComponent` is handed
a `Graphics` for the back buffer, and the swap happens after you return. What you must not do is draw
into the `Graphics` of a component outside `paintComponent`, or call `getGraphics()` and keep it — that
is drawing onto the front buffer, and it is why a `Canvas` in this chapter is a `BufferedImage` and not
a `java.awt.Canvas`.

:::scenario The flicker that only appears on the slow machine
You draw the frame in three parts, straight onto the visible surface. On your machine one frame takes
4 ms and the display refreshes every 16 ms, so four frames are drawn for every one the player sees, and
the last one is always complete. It looks perfect.

On a machine that takes 20 ms per frame, the display refreshes *during* the drawing. Now the player
sees the background without the player character, and then the background without the HUD, and then —
if the next frame starts before the refresh — a frame that is missing its bottom third. Nothing in your
code changed. The bug was always there; the fast machine was just drawing faster than the display could
notice.

```sh run-project
cat > Flicker.java <<'EOF'
public class Flicker {
    public static void main(String[] args) {
        Canvas front = new Canvas(6, 2);
        Canvas back = new Canvas(6, 2);

        System.out.println("--- frame 1, drawn straight to the front ---");
        System.out.println("after the background : " + draw1(front));
        System.out.println("after the player     : " + draw2(front));
        System.out.println("after the hud        : " + draw3(front));

        System.out.println();
        System.out.println("--- frame 2, drawn to a back buffer ---");
        System.out.println("after the background : " + draw1(back));
        System.out.println("after the player     : " + draw2(back));
        System.out.println("after the hud        : " + draw3(back));
        System.out.println("front is unchanged   : " + front.lit());
        swap(back, front);
        System.out.println("after the swap       : " + front.lit());

        System.out.println();
        System.out.println("three visible states became one");
    }

    static int draw1(Canvas c) {
        c.clear();
        c.rect(0, 0, 6, 1, 0x000044);
        return c.lit();
    }

    static int draw2(Canvas c) {
        c.rect(2, 0, 2, 2, 0xcc0000);
        return c.lit();
    }

    static int draw3(Canvas c) {
        c.rect(0, 1, 1, 1, 0xffffff);
        return c.lit();
    }

    static void swap(Canvas from, Canvas to) {
        for (int y = 0; y < from.height(); y++) {
            for (int x = 0; x < from.width(); x++) {
                to.set(x, y, from.get(x, y));
            }
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Flicker.java
java -cp out Flicker
```

```text
--- frame 1, drawn straight to the front ---
after the background : 6
after the player     : 8
after the hud        : 9

--- frame 2, drawn to a back buffer ---
after the background : 6
after the player     : 8
after the hud        : 9
front is unchanged   : 9
after the swap       : 9

three visible states became one
```

Three visible states became one, and on the slow machine that is the difference between a game and a
slideshow.

:::solution
Double buffer, and be strict about where drawing is allowed to happen.

1. **Draw into a back buffer that is not the screen.** A `BufferedImage` of the same size, cleared
   (or not) at the start of each frame, drawn into by everything, and presented once. This chapter's
   `present` is a per-pixel copy, which is slow and is here because it is explicit; in a real game you
   `g.drawImage(back, 0, 0, null)` and let the driver do it.
2. **Never clear between frames if you redraw everything.** A full-frame clear plus a full-frame redraw
   is two passes over every pixel. If your background covers the whole screen, you do not need the
   clear at all — and a missing clear only shows up as smearing, which is how you find out that your
   background does not actually cover everything.
3. **Keep the buffer out of the update loop.** Updating the world and drawing it are separate passes.
   Mixing them means an object drawn early in the frame shows its new position while an object drawn
   late shows its old one, which is a bug that looks exactly like the one you are trying to fix.
4. **Do not call `getGraphics()` on a component and cache it.** It is a reference to the front buffer,
   it can become invalid without warning, and everything drawn through it bypasses the swap. In Swing,
   draw only inside `paintComponent`, and call `repaint()` from anywhere.

The general point: **the display samples your frame at times you do not control, so the only safe
states are the ones you finish.** Anything drawn incrementally onto a visible surface is a race with
the refresh, and you lose it on the slowest machine you support.
:::

:::pitfall A raw collection hides the bug until it bites
Animation code accumulates lists of frames, and it is easy to leave them untyped:

```java warn
import java.util.ArrayList;
import java.util.List;

public class Frames {
    public static void main(String[] args) {
        List frames = new ArrayList();
        frames.add("run");
        frames.add("jump");
        System.out.println("frames : " + frames.size());
        System.out.println("first  : " + frames.get(0));
    }
}
```

```text
warning: [rawtypes] found raw type: List
```

`List` without a type argument is a raw type: the compiler stops checking what goes in, so
`frames.add(new Anim(...))` compiles happily next to `frames.add("run")`, and the failure arrives later
as a `ClassCastException` at a `get` three classes away. `-Xlint:all` reports it as `[rawtypes]`, and
`-Werror` — which this book has used since Chapter 37 — refuses to build.

Generics are erased at runtime (Chapter 11), so a raw list is not a "faster" list. It is a list with the
checking switched off.
:::

## Key takeaways

- A sprite is a rectangle with holes, and alpha is what makes the holes; `drawOnto` skips pixels whose alpha is zero.
- `TYPE_INT_RGB` silently discards alpha on write; composite into `TYPE_INT_ARGB` and present from RGB.
- `AlphaComposite.SRC_OVER` is "paint on top of", and two passes at 25% are not one pass at 50% — compositing is multiplicative.
- Animation is an index into a list advanced by the fixed timestep, not a `Timer` on another thread.
- Three modes cover almost everything: `LOOP`, `PING_PONG` for anything that must not snap from end to start, and `ONCE` with a `done()` flag.
- A sprite sheet is one allocation and one texture bind instead of twelve, addressed by `getSubimage`.
- `getSubimage` returns a view sharing the sheet's pixels, not a copy; writing through it edits the sheet.
- Double buffering exists because a frame is many drawings and the player must see one state: draw off-screen, then present once.
- In Swing, draw only inside `paintComponent`; a cached `getGraphics()` writes to the front buffer and bypasses the swap.
- The display samples your frame at times you do not control, so only finished states are safe.

## Practice

- [ ] Build a sprite from a five-row pattern with transparent holes, draw it, and report how many pixels are opaque and how many are transparent.
- [ ] Run a four-frame loop for forty 16 ms ticks at 125 ms per frame and report how many ticks each frame was shown for.
- [ ] Composite white over black twice at 25% and show that the result is not 50%.
- [ ] Slice four frames out of a sprite sheet and confirm the last frame is not clipped.

## Solutions

:::solution Exercise 1
```sh run-project
cat > Make.java <<'EOF'
public class Make {
    public static void main(String[] args) {
        Sprite ghost = Sprite.of(
                new String[]{"..1..", ".111.", "11111", "1...1"},
                0xff8833bb);
        System.out.println("size        : " + ghost.width() + "x" + ghost.height());
        System.out.println("opaque      : " + ghost.opaqueCount());
        System.out.println("transparent : " + (ghost.width() * ghost.height()
                - ghost.opaqueCount()));

        Canvas canvas = new Canvas(8, 5);
        ghost.drawOnto(canvas, 1, 0);
        for (String row : canvas.rows()) {
            System.out.println(row);
        }
        System.out.println("lit on the canvas : " + canvas.lit());
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Make.java
java -cp out Make
```

```text
size        : 5x4
opaque      : 11
transparent : 9
...#....
..###...
.#####..
.#...#..
........
lit on the canvas : 11
```

The opaque count is the sprite; the difference from `width * height` is the holes. Notice that the
canvas has more lit pixels than the sprite has opaque ones only if something was already there —
`drawOnto` adds, it does not replace, which is why the background is drawn first.
:::

:::solution Exercise 2
```sh run-project
cat > Cycle.java <<'EOF'
public class Cycle {
    public static void main(String[] args) {
        Anim walk = new Anim(4, 125, Anim.Mode.LOOP);
        int[] seen = new int[4];
        for (int tick = 0; tick < 40; tick++) {
            walk.advance(16);
            seen[walk.index()]++;
        }
        System.out.println("40 ticks of 16 ms at 125 ms per frame");
        for (int frame = 0; frame < 4; frame++) {
            System.out.println("frame " + frame + " shown for " + seen[frame] + " tick(s)");
        }
        System.out.println("total steps taken : " + (40 * 16) / 125);
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Cycle.java
java -cp out Cycle
```

```text
40 ticks of 16 ms at 125 ms per frame
frame 0 shown for 15 tick(s)
frame 1 shown for 9 tick(s)
frame 2 shown for 8 tick(s)
frame 3 shown for 8 tick(s)
total steps taken : 5
```

Forty ticks of 16 ms is 640 ms, and at 125 ms per frame that is five frame changes. The distribution
across the four frames is uneven by one, because 640 is not a multiple of 500 — which is exactly the
sort of off-by-one that makes an animation look wrong on a cycle you cannot see.
:::

:::solution Exercise 3
```sh run-project
cat > Blend.java <<'EOF'
import java.awt.AlphaComposite;
import java.awt.Color;
import java.awt.Graphics2D;
import java.awt.image.BufferedImage;

public class Blend {
    public static void main(String[] args) {
        BufferedImage image = new BufferedImage(4, 1, BufferedImage.TYPE_INT_ARGB);
        Graphics2D g = image.createGraphics();

        g.setColor(new Color(0x000000));
        g.fillRect(0, 0, 4, 1);

        g.setComposite(AlphaComposite.getInstance(AlphaComposite.SRC_OVER, 0.25f));
        g.setColor(new Color(0xffffff));
        g.fillRect(0, 0, 4, 1);
        System.out.println("one pass at 25% : " + show(image.getRGB(0, 0)));

        g.setComposite(AlphaComposite.getInstance(AlphaComposite.SRC_OVER, 0.25f));
        g.fillRect(0, 0, 4, 1);
        System.out.println("two passes      : " + show(image.getRGB(0, 0)));
        System.out.println("0.25 then 0.25 is not 0.5");
        g.dispose();
    }

    static String show(int argb) {
        String hex = "00000000" + Integer.toHexString(argb);
        return "0x" + hex.substring(hex.length() - 8);
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Blend.java
java -cp out Blend
```

```text
one pass at 25% : 0xff404040
two passes      : 0xff707070
0.25 then 0.25 is not 0.5
```

The second pass lands on the result of the first, so the value climbs towards white and never reaches
it. Fading something out with a fixed number of steps needs the alpha recomputed from the step index,
not accumulated.
:::

:::solution Exercise 4
```sh run-project
cat > Sheet.java <<'EOF'
import java.awt.image.BufferedImage;

public class Sheet {
    public static void main(String[] args) {
        int cell = 4;
        BufferedImage sheet = new BufferedImage(cell * 4, cell,
                BufferedImage.TYPE_INT_ARGB);
        for (int frame = 0; frame < 4; frame++) {
            sheet.setRGB(frame * cell + frame, frame, 0xff00ff00);
        }
        System.out.println("sheet : " + sheet.getWidth() + "x" + sheet.getHeight());

        for (int frame = 0; frame < 4; frame++) {
            BufferedImage one = sheet.getSubimage(frame * cell, 0, cell, cell);
            System.out.println("frame " + frame + " : " + one.getWidth()
                    + "x" + one.getHeight());
        }
        System.out.println();
        System.out.println("the last frame is not clipped, because the maths is exact");
        System.out.println("cells * cell = " + (4 * cell) + ", width = " + sheet.getWidth());
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sheet.java
java -cp out Sheet
```

```text
sheet : 16x4
frame 0 : 4x4
frame 1 : 4x4
frame 2 : 4x4
frame 3 : 4x4

the last frame is not clipped, because the maths is exact
cells * cell = 16, width = 16
```

Four cells of four pixels in a sixteen-pixel-wide sheet: exact. The bug this prevents is computing the
sheet width from a frame count that later changes, at which point the last cell silently runs off the
end and `getSubimage` throws a `RasterFormatException` on the one frame the artist added last.
:::
