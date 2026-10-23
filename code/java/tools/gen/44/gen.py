#!/usr/bin/env python3
"""Generate chapters/44-vectors-and-physics.md.

    python3 tools/gen/44/gen.py

Physics in a game is three lines of code — add gravity to velocity, add velocity to
position, clamp — and the bugs are all in the order, the step size and the units.
An immutable vector, semi-implicit Euler, why the explicit version gains energy
until the spring explodes, drag that never quite stops anything, speed caps, and
tunnelling through a wall that is thinner than one step.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from javagen import Gen  # noqa: E402

CHAPTERS = HERE.parent.parent.parent / "chapters"
gen = Gen(HERE, CHAPTERS, "44-vectors-and-physics.md")

BLOCKS = {
    "core": gen.run_files(["Vec2.java", "Body.java", "Runner.java"]),
    "vec": gen.sh("vec.sh", "run-project"),
    "spring": gen.sh("springs.sh", "run-project"),
    "friction": gen.sh("friction.sh", "run-project"),
    "cast": gen.warn("Cast.java", "redundant cast"),
    "incomparable": gen.bad("Incomparable.java", "bad operand types"),
    "scenario": gen.sh("scenario.sh", "run-project"),
    "sol1": gen.sh("sol1.sh", "run-project"),
    "sol2": gen.sh("sol2.sh", "run-project"),
    "sol3": gen.sh("sol3.sh", "run-project"),
    "sol4": gen.sh("sol4.sh", "run-project"),
}

TEMPLATE = r"""---
chapter: 44
part: 7
title: Vectors and Physics
summary: Physics is three lines of code and a thousand bugs, all of them in the order, the step size and the units. An immutable 2D vector, semi-implicit Euler and why the explicit version gains energy until the spring explodes, drag that never quite stops anything, speed caps as the cheap fix for terminal velocity, and tunnelling through a wall thinner than one step.
minutes: 70
tags: [vectors, physics, integration, euler, gravity, friction, terminal-velocity, tunnelling, game]
---

Movement in a game is one line: `position = position + velocity * dt`. Everything difficult comes from
three questions the line does not answer — **in what order do you update velocity and position**, **how
big is `dt`**, and **what are the units**. Get all three right and a jump, a bounce and a spring feel
correct. Get one wrong and the player falls through the floor, or the spring slowly launches itself into
orbit, or the character slides forever and never stops.

This chapter builds the smallest thing that can be wrong in all three ways, and then fixes each one.

## The whole thing, running first

Before the pieces, here is the finished thing: a jump with gravity, the same jump with drag, and a body
falling until a speed cap stops it accelerating. Every number below comes from this code.

@@core@@

Three things are visible in that transcript, and they are the three sections that follow. The jump arcs
and lands — gravity, and the order of the update. The dragged jump travels a shorter distance — friction,
and why nothing ever stops. The falling body reaches exactly 30 and stays there — a speed cap, and the
reason it matters for more than feel.

## The vector

@@vec@@

Two decisions in `Vec2` are worth defending.

**It is immutable.** `a.add(b)` returns a third vector and leaves both arguments alone. The mutable
version — `a.addInPlace(b)` — saves an allocation and costs you the afternoon you spend finding the place
where `player.velocity` and `enemy.velocity` turned out to be the same object. This chapter is about
correctness, so it pays the allocation. Chapter 61 measures what the allocation actually costs, and the
answer is "less than you think, and the JIT deletes most of it".

**`normalized()` of a zero vector returns zero.** There is no mathematically correct answer: a zero
vector has no direction. Returning `ZERO` is a *choice*, and the important thing is that it is a
deliberate one made in exactly one place. The alternative is `NaN` propagating into `x / len`, which
turns a player standing still into a player whose position is `NaN`, which renders as nothing and is
almost impossible to trace back. Whenever you divide by a length, the zero case is a decision you are
making whether or not you write it down.

`clampedTo` is the other half: shorten a vector to a maximum **without changing its direction**. A speed
cap implemented as "clamp x, then clamp y" changes the direction — a diagonal run at speed 100 clamped to
30 becomes a 45-degree run at 42. Scale the whole vector and the direction survives.

## Gravity, and the order of the update

The jump at the top of the chapter is twenty lines of arithmetic and one ordering decision:

```java
public void step(Vec2 acceleration, double dt) {
    velocity = velocity.add(acceleration.scale(dt)).clampedTo(maxSpeed);
    position = position.add(velocity.scale(dt));
}
```

Velocity first, then position **using the new velocity**. That is *semi-implicit* Euler, and it is not a
style preference — the other order is measurably worse, which is what the next section shows.

The `clampedTo(maxSpeed)` inside the step is where terminal velocity comes from. The falling body in the
transcript accelerates until it hits 30 and then stays at exactly 30, because gravity keeps being added
and the clamp keeps removing it. That is the whole of "terminal velocity": a speed cap. Games want it for
two reasons — it makes a long fall feel like falling rather than like accelerating forever, and it bounds
how far anything can move in one step, which is the property the scenario at the end of this chapter
depends on.

`dt` is fixed at `0.05`, and Chapter 40 already decided that. Every number in this chapter assumes it. The
moment `dt` is the real elapsed time, a frame that took 40 ms because the window was being dragged
produces a step twice as large, and the character teleports.

## Why the order matters: the spring that explodes

@@spring@@

Same spring, same step size, same starting energy of 0.5. One integrator keeps it at 0.5 for a hundred
steps. The other gains energy every step, and the number only ever goes up.

This is the clearest demonstration in the chapter, and it is worth being precise about why.

**Explicit Euler updates position with the old velocity.** `x = x + v*dt` uses the velocity from the
*start* of the step. For a spring pulling back towards the origin, the velocity at the start of the step
is the one that was right before the spring started pulling harder. So the position moves as if the force
were weaker than it is, the body ends up further out than it should be, the spring pulls harder from
there, and the next step overshoots further. Each step adds energy, and the additions compound.

**Semi-implicit Euler updates velocity first**, so the position moves with the velocity that already
includes this step's acceleration. The error per step is still there, but it is *symplectic*: it wobbles
around the true energy instead of drifting away from it. Over a hundred steps the energy in the
transcript is 0.5 at every checkpoint.

The practical consequences:

- **A spring, a pendulum, an orbit, or a rope will explode under explicit Euler.** Not "might". Given
  enough steps, it will.
- **The explosion is slow and looks like a bug in the spring constant.** Energy gains of a fraction of a
  percent per step take thousands of frames to become visible, so the report is "sometimes, after a
  while, the rope goes crazy" — the worst possible bug report.
- **Ordering is free.** Both versions are two lines. One of them is stable for oscillatory forces and the
  other is not. There is no trade to weigh; use velocity-first.

## Friction, and the only way anything comes to rest

@@friction@@

Proportional drag — `velocity = velocity * 0.99` — is the natural way to write "air resistance", and it
has a property that surprises everyone the first time: **it never reaches zero.** Multiplying by 0.99
makes the number smaller and smaller but never zero, so the body creeps forever, at a speed no player can
see, for as long as the game runs.

That is not harmless. "Am I moving" is a question a game asks constantly — to decide whether to play the
walk animation, whether to switch to the idle sprite, whether a physics body can be put to sleep, whether
a platform should carry the player. All of them are `speed() > 0`, and all of them are permanently true.

The fix is a threshold: when the speed drops below a value small enough to be invisible, set it to exactly
zero. The transcript shows a body reaching that threshold and stopping. Pick the threshold from the units
— 0.1 units per second when a tile is 1 unit means the body moves one tenth of a tile in a second, which
nobody can see. A threshold chosen as "a small number" in a codebase where positions are pixels is a
threshold ten times too small, and the creep comes back.

The two rules together: **drag slows things down, a threshold stops them, and you need both.**

:::scenario The player who falls through the floor

A player stands on a platform forty units above the ground, on a level with a one-unit-thick floor. They
step off. Gravity is 20, `dt` is 0.05, and there is no speed cap, because nobody added one.

@@scenario@@

Look at `units per frame` in the first half of that transcript. The body is moving more than two units
every frame, and the floor is one unit thick. There is no frame on which the body is inside the floor —
it is above it, and then it is below it — so the collision test from Chapter 43, which is correct, never
fires. The player is on the ground, outside the level, falling forever.

This is **tunnelling**, and it is the reason Chapter 43's "move one unit at a time" advice and this
chapter's speed cap are the same advice stated twice. A body can only be reliably detected against a
wall if it cannot cross the wall in a single step.

:::solution

Three fixes, in the order you should reach for them.

1. **Cap the speed so that `speed * dt` is smaller than the thinnest obstacle.** The second half of the
   transcript does exactly this: a cap of 30 gives a worst-case step of 1.5 units. If the thinnest wall
   is 1 unit, make the worst step smaller than 1 — a cap of 18 at `dt = 0.05`, and now the body cannot
   cross anything. This is a single number, changed in one place, and it fixes every tunnelling bug at
   once.
2. **Sub-step the physics instead of the whole frame.** If a frame is 16 ms and the body is fast, run
   four physics steps of 4 ms each and collide after each one. This costs four times the physics and
   keeps the speed; it is what you do when the cap from (1) would make the game feel slow. Chapter 40's
   accumulator loop is already structured for this — the `while` body is where the sub-steps go.
3. **Sweep the movement.** Treat the movement as a segment from the old position to the new one and ask
   what it hits along the way, rather than testing the endpoint. This is correct for any speed and is
   the most work: for a box against a tile grid it means walking the segment, and for rotated shapes it
   is a different algorithm entirely. Reach for it when the fast object is a bullet and you cannot cap
   its speed without ruining the game.

And the diagnostic: **if something falls through a floor but never through a thick wall, it is
tunnelling**, not a broken collision test. Measure how far the object moves per step before touching the
collision code.
:::

## What a `double` will not do for you

Floating-point arithmetic is not real arithmetic, and physics is where the difference becomes visible.

**Never compare with `==`.** `0.1 + 0.2 == 0.3` is `false`. Even when two values are equal in the
intended sense, the last bits differ. Exercise 4 makes you look at both cases.

**Accumulation drifts.** Adding `0.001` a thousand times does not give exactly `1.0`. A game that runs
for an hour at sixty frames a second is 216,000 additions, so any value you accumulate per frame drifts
measurably. Positions are usually fine because they get rewritten by collision; running totals — scores,
timers, cooldowns, "how long has this been burning" — are not. Keep the authoritative value in an integer
(count of frames, milliseconds as a `long`) and convert to `double` only for the physics.

**Integer division is silent.** `1 / 2` is `0`, and `(double) (1 / 2)` is `0.0`, because the division
happened before the cast. Write `1 / 2.0`. This is the single most common numeric bug in code written by
people who are thinking in other languages.

**`Math.round` returns `long`.** `Math.round(x * 100.0) / 100.0` is what turns `1.23456` into `1.23` for
printing, and the `/ 100.0` — with the decimal point — is what keeps it a division in floating point.
`Vec2.show` in this chapter is that one line, and every printed number in every transcript here goes
through it.

:::danger Two numeric mistakes the compiler has opinions about

@@incomparable@@

`if (speed == "fast")` does not compile: a `double` and a `String` have no comparison to make. That is
the easy case, and the reason it matters is the case javac *cannot* catch — `==` on two `Double`
objects, which compiles, looks right, and compares references rather than values. Use `==` on primitives
and `.equals()` on their boxes, and be suspicious of any `Double` in a physics loop: it is probably there
because a collection needed an object, and it is being unboxed on every arithmetic operation.

@@cast@@

A cast the compiler calls redundant is a message about the code, not just the cast. `(double) (speed / 2)`
where `speed` is already a `double` tells you the author had lost track of which values were integers. In
numeric code that is the state of mind that produces `(double) (a / b)` — where the division is integer
division and the cast arrives too late to help. `-Xlint:all` reports it as `[cast]`; `-Werror` refuses to
build. Remove the cast, and then check whether the expression it was hiding was doing what you wanted.
:::

## Key takeaways

- Physics is `velocity += a*dt` then `position += v*dt`; the order is the algorithm, not a style choice.
- Semi-implicit Euler (velocity first) keeps a spring's energy stable; explicit Euler adds energy every step until the spring explodes.
- Exploding springs are slow to appear and read as "sometimes, after a while, the rope goes crazy" — the worst bug report there is.
- A speed cap is terminal velocity, and it also bounds how far anything can move in one step.
- `dt` is fixed, because a variable `dt` turns one slow frame into a teleport.
- Zero has no direction, so `normalized()` of a zero vector is a decision you make once, in one place.
- Clamp speed by scaling the whole vector; clamping x and y separately changes the direction.
- Proportional drag never reaches zero, so "am I moving" is permanently true until you add a threshold.
- Choose the stop threshold in your own units — a tenth of a tile per second, not "a small number".
- Tunnelling is falling through a thin floor while a thick wall works: measure distance per step before touching the collision code.
- Never `==` two floating-point values; keep authoritative counters as integers and convert for physics only.

## Practice

- [ ] Build the direction from one point to another and print the unit vector, its length, and the velocity you get at a fixed speed.
- [ ] Fire a projectile at an angle and report the frame and height of its apex.
- [ ] Drop a ball with a restitution of 0.6 and count how many bounces it makes before the bounce is too small to matter.
- [ ] Show that `0.1 + 0.2` is not `0.3`, and that a thousand additions of `0.001` do not reach `1.0`.

## Solutions

:::solution Exercise 1
@@sol1@@

`to.sub(from)` is the vector from one point to the other — note the order, because `from.sub(to)` points
the wrong way and nothing about it looks wrong. `normalized()` makes it length 1, and scaling that by 6
gives a velocity of speed 6 in the right direction. Multiplying the *unit* vector is the point: scaling
the raw difference would give a velocity whose speed is the distance between the points, which is the bug
where enemies move faster when they are further away.
:::

:::solution Exercise 2
@@sol2@@

The apex is the frame where the vertical velocity crosses zero, and the loop finds it by tracking the
highest point seen so far. Note what happens if you instead test `velocity.y() == 0`: with a fixed `dt`
the velocity lands on values near zero but almost never exactly on it, and the apex is never found. This
is the floating-point rule from the previous section, arriving as a missing feature rather than as a
wrong number.
:::

:::solution Exercise 3
@@sol3@@

Each bounce reverses the vertical velocity and multiplies it by 0.6, so the bounce heights fall
geometrically and the number of bounces before the threshold is small — which is why the loop stops on
"too small to matter" rather than running forever. The threshold is the same idea as the friction
threshold: a geometric decay never reaches zero, and a game that checks `bounces == 0` forever is a game
with a permanently-animating ball.
:::

:::solution Exercise 4
@@sol4@@

`0.1 + 0.2` is not `0.3`, and the difference is around `5.55e-17` — one bit of slop, enough to make `==`
false. The accumulated sum is off by about `1.1e-16`, and the point is the direction of travel: the error
grows with the number of operations, so a value accumulated every frame for an hour is not the value you
started with. Compare with a tolerance, and keep the counter that has to be exact as an integer.
:::
"""

gen.write(TEMPLATE, BLOCKS)
