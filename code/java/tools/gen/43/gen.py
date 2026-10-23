#!/usr/bin/env python3
"""Generate chapters/43-collision-detection-and-response.md.

    python3 tools/gen/43/gen.py

Collision is two problems wearing one name: detecting that two boxes overlap, which
is four comparisons, and deciding what to do about it, which is where every game
feels different. Axis-aligned boxes, the strict inequality that keeps a character
standing on a floor from being inside it, moving one axis at a time so a blocked
wall does not stop a legal fall, and out-of-bounds-is-solid.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from javagen import Gen  # noqa: E402

CHAPTERS = HERE.parent.parent.parent / "chapters"
gen = Gen(HERE, CHAPTERS, "43-collision-detection-and-response.md")

BLOCKS = {
    "core": gen.run_files(["Canvas.java", "Box.java", "World.java", "Runner.java"]),
    "overlap": gen.sh("overlap.sh", "run-project"),
    "resolve": gen.sh("resolve.sh", "run-project"),
    "tiles": gen.sh("tiles.sh", "run-project"),
    "empty": gen.warn("Empty.java", "empty statement"),
    "unreachable": gen.bad("Unreachable.java", "unreachable statement"),
    "scenario": gen.sh("scenario.sh", "run-project"),
    "sol1": gen.sh("sol1.sh", "run-project"),
    "sol2": gen.sh("sol2.sh", "run-project"),
    "sol3": gen.sh("sol3.sh", "run-project"),
    "sol4": gen.sh("sol4.sh", "run-project"),
}

TEMPLATE = r"""---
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

@@core@@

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

@@overlap@@

The touching cases in that transcript are the ones to look at: two boxes sharing an edge report `false`,
and the overlap depth is `0`. A containment — one box entirely inside another — reports an overlap on
both axes, which is the case that a naive "push out along the smaller axis" resolution handles worst,
because the smaller axis is not necessarily the right one to escape along.

## Response: one axis at a time

@@resolve@@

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

@@scenario@@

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

@@tiles@@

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

@@empty@@

`if (x == 1) ;` — the semicolon is the body. The next statement runs unconditionally. In collision code
this reads as `if (overlapping);` followed by the resolution, and the resolution happens whether or not
anything overlapped. `-Xlint:all` reports it as `[empty]`; `-Werror` refuses to build. Put the body in
braces and the bug cannot hide.

@@unreachable@@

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
@@sol1@@

Touching is not overlapping on either axis, which is the property that makes resting on a floor
possible. If your version reports `true` for the touching cases, check for `<=` in the comparison — and
then watch a character vibrate on the ground for a while, because that is what it looks like.
:::

:::solution Exercise 2
@@sol2@@

The loop stops the moment `moveX` returns less than it was asked for, and the final assertion is the one
worth keeping in a test: **the player is never inside a solid tile.** That is an invariant you can check
after every frame of a real game, and it catches every response bug eventually.
:::

:::solution Exercise 3
@@sol3@@

The speed resets on the frame the fall is cut short, so the next frame's gravity starts from 1 rather
than from 3. Reset only the vertical component — zeroing the horizontal one too is the bug where
touching a wall stops you walking.
:::

:::solution Exercise 4
@@sol4@@

X reports 0 every frame (the wall is one unit away from the start), Y reports 1 every frame. The box
descends along the wall and lands on the floor, which is what the player expects from pressing
right-and-down into a corner.
:::
"""

gen.write(TEMPLATE, BLOCKS)
