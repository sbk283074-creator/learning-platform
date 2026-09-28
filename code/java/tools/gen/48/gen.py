#!/usr/bin/env python3
"""Generate chapters/48-capstone-b-ironhold-the-complete-game.md.

    python3 tools/gen/48/gen.py

The whole game, assembled: a level document (46), a fixed-timestep loop (40),
vectors and gravity (44), AABB resolution (43), a scene machine (45), a route
(47), and a cue log and a synthesiser (48). The chapter is about the seams --
where two pieces meet and neither of them is wrong.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from javagen import Gen  # noqa: E402

CHAPTERS = HERE.parent.parent.parent / "chapters"
gen = Gen(HERE, CHAPTERS, "48-capstone-b-ironhold-the-complete-game.md")

BLOCKS = {
    "core": gen.run_files(["Vec.java", "Canvas.java", "Audio.java", "Scenes.java",
                           "World.java", "Nav.java", "Body.java", "Ironhold.java",
                           "Runner.java"]),
    "clock": gen.sh("clock.sh", "run-project"),
    "sounds": gen.sh("sounds.sh", "run-project"),
    "speaker": gen.compile("Speaker.java"),
    "level": gen.sh("level.sh", "run-project"),
    "nav": gen.sh("nav.sh", "run-project"),
    "unhandled": gen.bad("Unhandled.java", "does not cover all possible input values"),
    "scenario": gen.sh("scenario.sh", "run-project"),
}

TEMPLATE = r"""---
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

@@core@@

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

@@clock@@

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

@@scenario@@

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

@@sounds@@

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

@@speaker@@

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

@@level@@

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

@@nav@@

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

@@unhandled@@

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
"""

gen.write(TEMPLATE, BLOCKS)
