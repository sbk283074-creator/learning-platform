#!/usr/bin/env python3
"""Generate chapters/41-sprites-animation-and-double-buffering.md.

    python3 tools/gen/41/gen.py

Sprites with alpha, animation as a frame sequence with three modes, and double
buffering. The sprites are defined as text patterns in the source because this book
carries no image assets -- which also makes every one of them assertable and
readable in the page.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from javagen import Gen  # noqa: E402

CHAPTERS = HERE.parent.parent.parent / "chapters"
gen = Gen(HERE, CHAPTERS, "41-sprites-animation-and-double-buffering.md")

BLOCKS = {
    "core": gen.run_files(["Canvas.java", "Sprite.java", "Anim.java", "Scene.java"]),
    "alpha": gen.sh("alpha.sh", "run-project"),
    "anim": gen.sh("anim.sh", "run-project"),
    "buffer": gen.sh("buffer.sh", "run-project"),
    "atlas": gen.sh("atlas.sh", "run-project"),
    "raw": gen.warn("Frames.java", "raw type"),
    "scenario": gen.sh("scenario.sh", "run-project"),
    "sol1": gen.sh("sol1.sh", "run-project"),
    "sol2": gen.sh("sol2.sh", "run-project"),
    "sol3": gen.sh("sol3.sh", "run-project"),
    "sol4": gen.sh("sol4.sh", "run-project"),
}

TEMPLATE = r"""---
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

@@core@@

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

@@alpha@@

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

@@anim@@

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

@@atlas@@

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

@@buffer@@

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

@@scenario@@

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

@@raw@@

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
@@sol1@@

The opaque count is the sprite; the difference from `width * height` is the holes. Notice that the
canvas has more lit pixels than the sprite has opaque ones only if something was already there —
`drawOnto` adds, it does not replace, which is why the background is drawn first.
:::

:::solution Exercise 2
@@sol2@@

Forty ticks of 16 ms is 640 ms, and at 125 ms per frame that is five frame changes. The distribution
across the four frames is uneven by one, because 640 is not a multiple of 500 — which is exactly the
sort of off-by-one that makes an animation look wrong on a cycle you cannot see.
:::

:::solution Exercise 3
@@sol3@@

The second pass lands on the result of the first, so the value climbs towards white and never reaches
it. Fading something out with a fixed number of steps needs the alpha recomputed from the step index,
not accumulated.
:::

:::solution Exercise 4
@@sol4@@

Four cells of four pixels in a sixteen-pixel-wide sheet: exact. The bug this prevents is computing the
sheet width from a frame count that later changes, at which point the last cell silently runs off the
end and `getSubimage` throws a `RasterFormatException` on the one frame the artist added last.
:::
"""

gen.write(TEMPLATE, BLOCKS)
