#!/usr/bin/env python3
"""Generate chapters/46-tilemaps-entities-and-level-loading.md.

    python3 tools/gen/46/gen.py

A boolean grid answers one question and a game asks four. This chapter replaces it
with a tile id plus a registry, makes the level a document a person can edit, and
then deals with everything a document implies: parsing, refusals, the things in the
picture that are not tiles, a camera that is a rectangle into world space, a parallax
layer that never wraps because a remainder can be negative, and drawing only what the
camera can see.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from javagen import Gen  # noqa: E402

CHAPTERS = HERE.parent.parent.parent / "chapters"
gen = Gen(HERE, CHAPTERS, "46-tilemaps-entities-and-level-loading.md")

BLOCKS = {
    "core": gen.run_files(["Canvas.java", "Tiles.java", "Camera.java", "Tilemap.java",
                           "Level.java", "Runner.java"]),
    "ids": gen.sh("ids.sh", "run-project"),
    "parse": gen.sh("parse.sh", "run-project"),
    "spawn": gen.sh("spawn.sh", "run-project"),
    "ragged": gen.sh("ragged.sh", "run-project"),
    "legend": gen.bad("Legend.java", "cannot be converted to int"),
    "camera": gen.sh("camera.sh", "run-project"),
    "parallax": gen.sh("parallax.sh", "run-project"),
    "cull": gen.sh("cull.sh", "run-project"),
    "scenario": gen.sh("scenario.sh", "run-project"),
    "sol1": gen.sh("sol1.sh", "run-project"),
    "sol2": gen.sh("sol2.sh", "run-project"),
    "sol3": gen.sh("sol3.sh", "run-project"),
    "sol4": gen.sh("sol4.sh", "run-project"),
}

TEMPLATE = r"""---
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

@@core@@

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

@@ids@@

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

@@parse@@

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

@@spawn@@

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

@@ragged@@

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

@@legend@@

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

@@camera@@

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

@@parallax@@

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

@@cull@@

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

@@scenario@@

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
@@sol1@@

The walk is the test, and it says something the tile names do not: the player stops at the same `x` in
row 2 as in row 4, and row 2 is four tiles of water. Water is a *name*, not a property; `solidAt` is the
property, and it answers false for water and true for the door.

That distinction is the whole reason the registry exists. A `boolean[][]` could have told you row 2 was
walkable, but it could not have told you it was water, and the moment you want water to slow the player
down -- or drown them, or reflect a light off it -- you need the name as well as the flag.
:::

:::solution Exercise 2
@@sol2@@

`cull` is four `Math` calls and a record, and it agrees with `drawn` because it *is* `drawn` with the
arithmetic factored out. The interesting row is the second camera: asked for 20x15 at `(55, 35)` on a
60x40 map, it can only have 5 columns and 5 rows, so 25 of its 300 tiles exist. The clamp and the cull
are the same computation seen from two sides -- one decides where the camera may be, the other decides
what it can therefore see.
:::

:::solution Exercise 3
@@sol3@@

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
@@sol4@@

The silhouette cannot tell the wall from the floor, because `rows()` answers "was anything drawn here",
and a floor tile was drawn. That is not a defect in `rows()` -- a frame's silhouette is exactly what you
want when you are checking a sprite's shape -- but it is the wrong tool for "is this pixel the right
colour". Ask `get` for that, and the three hex values separate wall, floor and never-drawn.

`Math.min(map.width(), camera.right())` is what stops the draw loop at column 4 instead of asking for
column 5. Without it, `at(5, 0)` would still answer -- out of bounds is wall, so it would not throw --
and the loop would quietly draw a wall that is not in the level, one column past the edge, forever. The
`min` is not a safety check against a crash; it is what keeps the letterbox from being filled in.
:::
"""

gen.write(TEMPLATE, BLOCKS)
