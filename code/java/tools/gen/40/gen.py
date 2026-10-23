#!/usr/bin/env python3
"""Generate chapters/40-the-game-loop-and-rendering-into-a-bufferedimage.md.

    python3 tools/gen/40/gen.py

Opens Track B. The rule for this whole part: the game renders into a BufferedImage
and every assertion is about pixels, never about a window. No JFrame is created
anywhere in this book, so every transcript here is reproducible on a machine with
no display -- and a BufferedImage can be printed as text, which is the only way a
rendering bug can be caught by a gate.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from javagen import Gen  # noqa: E402

CHAPTERS = HERE.parent.parent.parent / "chapters"
gen = Gen(HERE, CHAPTERS, "40-the-game-loop-and-rendering-into-a-bufferedimage.md")

BLOCKS = {
    "core": gen.run_files(["Canvas.java", "Loop.java", "Game.java"]),
    "pixels": gen.sh("pixels.sh", "run-project"),
    "timestep": gen.sh("timestep.sh", "run-project"),
    "png": gen.sh("png.sh", "run-project"),
    "missing": gen.bad("MissingReturn.java", "missing return statement"),
    "fallthrough": gen.warn("States.java", "fall-through"),
    "scenario": gen.sh("scenario.sh", "run-project"),
    "sol1": gen.sh("sol1.sh", "run-project"),
    "sol2": gen.sh("sol2.sh", "run-project"),
    "sol3": gen.sh("sol3.sh", "run-project"),
    "sol4": gen.sh("sol4.sh", "run-project"),
}

TEMPLATE = r"""---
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

@@core@@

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

@@timestep@@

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

@@scenario@@

The parameter is a statement about what you would rather lose: **simulated time, or responsiveness.**
Dropping the backlog means the simulation jumps — the ball teleports, a second of gameplay is skipped —
and the game continues. Not dropping it means the simulation is faithful and the game is unplayable.
Games choose responsiveness, because a player who sees a jump blames the game for one frame and a
player who sees a freeze stops playing.
:::

## Pixels

@@pixels@@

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

@@png@@

`ImageIO.write` is the whole of the "screenshot" feature, and more usefully it is the whole of the
**golden-image test**: render a frame, write it, and compare it to the frame the previous build
produced. A test that asserts `lit() == 42` tells you a pixel count changed; a test that diffs two PNGs
tells you *which* pixel and *how*. The round-trip above — write, read back, compare every pixel — is the
cheapest version of that, and it is enough to catch the bug where `ImageIO.write` silently returns
`false` because no writer for `png` was found on a trimmed runtime image.

:::danger A `switch` that falls through is a state machine that lies
Game state is the natural place for a `switch`, and a missing `break` is the classic bug:

@@fallthrough@@

State `1` prints both `walking` and `jumping`, because execution fell through. `-Xlint:all` catches it
as `[fallthrough]`, which is why this book compiles every example with `-Xlint:all -Werror`: the
compiler knows about this bug and will only tell you if you ask.

The modern fix is a `switch` *expression* with arrow labels, which cannot fall through at all — the
syntax has no `break` and no fallthrough, so the bug is not merely detected but impossible. Chapter 16
introduced them; every state machine in this part of the book uses them.

Related, and worth naming because it is the same class of mistake: a method with a branch that returns
and no fall-through return at the end is a compile error, not a warning.

@@missing@@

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
@@sol1@@

Two rectangles, 12 + 9 = 21 lit pixels, and the corner pixel is the colour of whichever rectangle owns
it. The overlapping case is worth trying on your own: the second `rect` overwrites the first, because
`set` assigns rather than blends. Blending needs alpha, which is Chapter 41.
:::

:::solution Exercise 2
@@sol2@@

Note the 8 ms row: zero updates, and 50% banked. That is the accumulator working — a frame too short to
deserve an update is not wasted, it is remembered. And sixty 16 ms frames give sixty updates, because
16 ms is exactly one step.
:::

:::solution Exercise 3
@@sol3@@

`rect(4, 1, 10, 10)` on a 6×3 canvas draws 2×2 = 4 pixels. Everything else is clipped, and the two
out-of-range `set` calls change nothing at all.
:::

:::solution Exercise 4
@@sol4@@

The whole canvas survives, including the corner pixel written by a single `set`. If that comparison ever
fails on a runtime image, the cause is almost always that `jdk.imageio` was not in the module list —
which is Chapter 38's bug wearing a different hat.
:::
"""

gen.write(TEMPLATE, BLOCKS)
