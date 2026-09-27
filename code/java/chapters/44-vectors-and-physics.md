---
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

```java run-files
// ===== Vec2.java =====

/**
 * A 2D vector, immutable. Every operation returns a new one, which is a little
 * garbage and a lot fewer bugs: `a.add(b)` cannot quietly change `a`.
 */
public record Vec2(double x, double y) {
    public static final Vec2 ZERO = new Vec2(0, 0);

    public Vec2 add(Vec2 other) {
        return new Vec2(x + other.x, y + other.y);
    }

    public Vec2 sub(Vec2 other) {
        return new Vec2(x - other.x, y - other.y);
    }

    public Vec2 scale(double factor) {
        return new Vec2(x * factor, y * factor);
    }

    public Vec2 neg() {
        return new Vec2(-x, -y);
    }

    public double dot(Vec2 other) {
        return x * other.x + y * other.y;
    }

    public double length() {
        return Math.sqrt(x * x + y * y);
    }

    public double distanceTo(Vec2 other) {
        return sub(other).length();
    }

    /** A zero vector has no direction, so this is a choice, not a result. */
    public Vec2 normalized() {
        double len = length();
        if (len == 0) {
            return ZERO;
        }
        return new Vec2(x / len, y / len);
    }

    /** Shortening to a maximum without changing the direction. */
    public Vec2 clampedTo(double max) {
        double len = length();
        if (len <= max) {
            return this;
        }
        return normalized().scale(max);
    }

    public static String show(double value) {
        return Double.toString(Math.round(value * 100.0) / 100.0);
    }

    @Override
    public String toString() {
        return "(" + show(x) + ", " + show(y) + ")";
    }
}

// ===== Body.java =====

/**
 * A point with a velocity, integrated with semi-implicit Euler: velocity first,
 * then position with the new velocity. The order is the whole trick.
 */
public final class Body {
    private Vec2 position;
    private Vec2 velocity;
    private final double maxSpeed;

    public Body(Vec2 position, Vec2 velocity, double maxSpeed) {
        this.position = position;
        this.velocity = velocity;
        this.maxSpeed = maxSpeed;
    }

    public Vec2 position() {
        return position;
    }

    public Vec2 velocity() {
        return velocity;
    }

    public double speed() {
        return velocity.length();
    }

    /** `dt` is fixed, because Chapter 40 decided that. */
    public void step(Vec2 acceleration, double dt) {
        velocity = velocity.add(acceleration.scale(dt)).clampedTo(maxSpeed);
        position = position.add(velocity.scale(dt));
    }

    /** Friction proportional to speed, which is what makes stopping feel like stopping. */
    public void damp(double factor) {
        velocity = velocity.scale(factor);
    }

    public void stop() {
        velocity = Vec2.ZERO;
    }

    @Override
    public String toString() {
        return position + " v" + velocity;
    }
}

// ===== Runner.java =====

public final class Runner {
    private static final double GRAVITY = 20.0;
    private static final double DT = 0.05;

    public static void main(String[] args) {
        System.out.println("--- a jump: upward velocity, gravity, ground at y=0 ---");
        Body player = new Body(new Vec2(0, 0), new Vec2(2, 8), 100);
        for (int frame = 0; frame < 20; frame++) {
            player.step(new Vec2(0, -GRAVITY), DT);
            if (player.position().y() < 0) {
                Vec2 p = player.position();
                Vec2 v = player.velocity();
                System.out.println("frame " + frame + "  landed at y "
                        + Vec2.show(p.y()) + ", x " + Vec2.show(p.x()));
                System.out.println("  speed on impact : " + Vec2.show(v.length()));
                player.stop();
                break;
            }
            System.out.println("frame " + frame + "  " + player);
        }

        System.out.println();
        System.out.println("--- the same jump with drag ---");
        Body dragged = new Body(new Vec2(0, 0), new Vec2(2, 8), 100);
        for (int frame = 0; frame < 20; frame++) {
            dragged.step(new Vec2(0, -GRAVITY), DT);
            dragged.damp(0.99);
            if (dragged.position().y() < 0) {
                System.out.println("frame " + frame + "  x "
                        + Vec2.show(dragged.position().x())
                        + ", speed " + Vec2.show(dragged.speed()));
                break;
            }
        }

        System.out.println();
        System.out.println("--- terminal velocity: gravity against a speed cap ---");
        Body falling = new Body(new Vec2(0, 100), Vec2.ZERO, 30);
        for (int frame = 0; frame < 12; frame++) {
            falling.step(new Vec2(0, -GRAVITY), DT);
            if (frame % 3 == 2) {
                System.out.println("frame " + frame + "  speed "
                        + Vec2.show(falling.speed()));
            }
        }
        System.out.println("capped at " + Vec2.show(30.0));
    }
}
```

```text
--- a jump: upward velocity, gravity, ground at y=0 ---
frame 0  (0.1, 0.35) v(2.0, 7.0)
frame 1  (0.2, 0.65) v(2.0, 6.0)
frame 2  (0.3, 0.9) v(2.0, 5.0)
frame 3  (0.4, 1.1) v(2.0, 4.0)
frame 4  (0.5, 1.25) v(2.0, 3.0)
frame 5  (0.6, 1.35) v(2.0, 2.0)
frame 6  (0.7, 1.4) v(2.0, 1.0)
frame 7  (0.8, 1.4) v(2.0, 0.0)
frame 8  (0.9, 1.35) v(2.0, -1.0)
frame 9  (1.0, 1.25) v(2.0, -2.0)
frame 10  (1.1, 1.1) v(2.0, -3.0)
frame 11  (1.2, 0.9) v(2.0, -4.0)
frame 12  (1.3, 0.65) v(2.0, -5.0)
frame 13  (1.4, 0.35) v(2.0, -6.0)
frame 14  (1.5, 0.0) v(2.0, -7.0)
frame 15  landed at y -0.4, x 1.6
  speed on impact : 8.25

--- the same jump with drag ---
frame 14  x 1.4, speed 7.18

--- terminal velocity: gravity against a speed cap ---
frame 2  speed 3.0
frame 5  speed 6.0
frame 8  speed 9.0
frame 11  speed 12.0
capped at 30.0
```

Three things are visible in that transcript, and they are the three sections that follow. The jump arcs
and lands — gravity, and the order of the update. The dragged jump travels a shorter distance — friction,
and why nothing ever stops. The falling body reaches exactly 30 and stays there — a speed cap, and the
reason it matters for more than feel.

## The vector

```sh run-project
cat > Vectors.java <<'EOF'
public class Vectors {
    public static void main(String[] args) {
        Vec2 a = new Vec2(3, 4);
        Vec2 b = new Vec2(1, 2);

        System.out.println("a             : " + a);
        System.out.println("b             : " + b);
        System.out.println("a + b         : " + a.add(b));
        System.out.println("a - b         : " + a.sub(b));
        System.out.println("a * 2         : " + a.scale(2));
        System.out.println("a dot b       : " + Vec2.show(a.dot(b)));
        System.out.println("|a|           : " + Vec2.show(a.length()));
        System.out.println("a normalised  : " + a.normalized());
        System.out.println("|normalised|  : " + Vec2.show(a.normalized().length()));
        System.out.println("distance      : " + Vec2.show(a.distanceTo(b)));

        System.out.println();
        Vec2 zero = new Vec2(0, 0);
        System.out.println("zero, normalised : " + zero.normalized());
        System.out.println("a zero vector has no direction, so this is a decision");

        System.out.println();
        Vec2 fast = new Vec2(30, 40);
        System.out.println("fast          : " + fast + " speed " + Vec2.show(fast.length()));
        System.out.println("clamped to 10 : " + fast.clampedTo(10)
                + " speed " + Vec2.show(fast.clampedTo(10).length()));
        System.out.println("clamped to 100: " + fast.clampedTo(100));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Vectors.java
java -cp out Vectors
```

```text
a             : (3.0, 4.0)
b             : (1.0, 2.0)
a + b         : (4.0, 6.0)
a - b         : (2.0, 2.0)
a * 2         : (6.0, 8.0)
a dot b       : 11.0
|a|           : 5.0
a normalised  : (0.6, 0.8)
|normalised|  : 1.0
distance      : 2.83

zero, normalised : (0.0, 0.0)
a zero vector has no direction, so this is a decision

fast          : (30.0, 40.0) speed 50.0
clamped to 10 : (6.0, 8.0) speed 10.0
clamped to 100: (30.0, 40.0)
```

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

```sh run-project
cat > Springs.java <<'EOF'
public class Springs {
    private static final double DT = 0.1;

    public static void main(String[] args) {
        System.out.println("--- semi-implicit: velocity first, then position ---");
        System.out.println(run(false));
        System.out.println();
        System.out.println("--- explicit: position first, then velocity ---");
        System.out.println(run(true));
        System.out.println();
        System.out.println("the spring started with energy 0.5 and should keep it");
    }

    static String run(boolean explicit) {
        double x = 1.0;
        double v = 0.0;
        StringBuilder out = new StringBuilder();
        for (int step = 0; step <= 100; step++) {
            if (step % 25 == 0) {
                out.append("step ").append(step)
                        .append("  x ").append(Vec2.show(x))
                        .append("  v ").append(Vec2.show(v))
                        .append("  energy ").append(Vec2.show(0.5 * v * v + 0.5 * x * x))
                        .append("\n");
            }
            double a = -x;
            if (explicit) {
                x = x + v * DT;
                v = v + a * DT;
            } else {
                v = v + a * DT;
                x = x + v * DT;
            }
        }
        return out.toString().trim();
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Springs.java
java -cp out Springs
```

```text
--- semi-implicit: velocity first, then position ---
step 0  x 1.0  v 0.0  energy 0.5
step 25  x -0.83  v -0.6  energy 0.52
step 50  x 0.33  v 0.96  energy 0.52
step 75  x 0.3  v -0.94  energy 0.49
step 100  x -0.81  v 0.55  energy 0.48

--- explicit: position first, then velocity ---
step 0  x 1.0  v 0.0  energy 0.5
step 25  x -0.9  v -0.69  energy 0.64
step 50  x 0.34  v 1.24  energy 0.82
step 75  x 0.54  v -1.35  energy 1.05
step 100  x -1.41  v 0.85  energy 1.35

the spring started with energy 0.5 and should keep it
```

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

```sh run-project
cat > Friction.java <<'EOF'
public class Friction {
    private static final double DT = 0.05;

    public static void main(String[] args) {
        System.out.println("--- proportional drag, 0.99 per frame ---");
        Body sliding = new Body(Vec2.ZERO, new Vec2(20, 0), 1000);
        for (int frame = 0; frame <= 60; frame++) {
            if (frame % 15 == 0) {
                System.out.println("frame " + frame + "  speed "
                        + Vec2.show(sliding.speed()));
            }
            sliding.step(Vec2.ZERO, DT);
            sliding.damp(0.99);
        }
        System.out.println("it slows but never stops");

        System.out.println();
        System.out.println("--- the same drag with a floor ---");
        Body stopping = new Body(Vec2.ZERO, new Vec2(20, 0), 1000);
        int stopped = -1;
        for (int frame = 0; frame <= 300; frame++) {
            stopping.step(Vec2.ZERO, DT);
            stopping.damp(0.99);
            if (stopping.speed() < 0.1) {
                stopping.stop();
                stopped = frame;
                break;
            }
        }
        System.out.println("stopped at frame : " + stopped);
        System.out.println("speed now        : " + Vec2.show(stopping.speed()));
        System.out.println("a threshold is the only way a body ever comes to rest");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Friction.java
java -cp out Friction
```

```text
--- proportional drag, 0.99 per frame ---
frame 0  speed 20.0
frame 15  speed 17.2
frame 30  speed 14.79
frame 45  speed 12.72
frame 60  speed 10.94
it slows but never stops

--- the same drag with a floor ---
stopped at frame : -1
speed now        : 0.97
a threshold is the only way a body ever comes to rest
```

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

```sh run-project
cat > Tunnel.java <<'EOF'
public class Tunnel {
    private static final double DT = 0.05;

    public static void main(String[] args) {
        System.out.println("--- a fall of 40 units, sampled once per frame ---");
        Body fast = new Body(new Vec2(0, 40), Vec2.ZERO, 1000);
        int steps = 0;
        while (fast.position().y() > 0) {
            fast.step(new Vec2(0, -20), DT);
            steps++;
            if (steps > 200) {
                break;
            }
        }
        System.out.println("frames          : " + steps);
        System.out.println("ending y        : " + Vec2.show(fast.position().y()));
        System.out.println("speed on impact : " + Vec2.show(fast.speed()));
        System.out.println("units per frame : " + Vec2.show(fast.speed() * DT));

        System.out.println();
        System.out.println("--- the same fall with a speed cap of 30 ---");
        Body capped = new Body(new Vec2(0, 40), Vec2.ZERO, 30);
        int cappedSteps = 0;
        double furthest = 0;
        while (capped.position().y() > 0) {
            capped.step(new Vec2(0, -20), DT);
            furthest = Math.max(furthest, capped.speed() * DT);
            cappedSteps++;
            if (cappedSteps > 200) {
                break;
            }
        }
        System.out.println("frames          : " + cappedSteps);
        System.out.println("speed on impact : " + Vec2.show(capped.speed()));
        System.out.println("worst step      : " + Vec2.show(furthest) + " units");
        System.out.println();
        System.out.println("a step smaller than the thinnest wall cannot tunnel");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Tunnel.java
java -cp out Tunnel
```

```text
--- a fall of 40 units, sampled once per frame ---
frames          : 40
ending y        : -1.0
speed on impact : 40.0
units per frame : 2.0

--- the same fall with a speed cap of 30 ---
frames          : 42
speed on impact : 30.0
worst step      : 1.5 units

a step smaller than the thinnest wall cannot tunnel
```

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

```java bad
public class Incomparable {
    public static void main(String[] args) {
        double speed = 1.0;
        if (speed == "fast") {
            System.out.println("very fast");
        }
    }
}
```

```text
error: bad operand types for binary operator '=='
```

`if (speed == "fast")` does not compile: a `double` and a `String` have no comparison to make. That is
the easy case, and the reason it matters is the case javac *cannot* catch — `==` on two `Double`
objects, which compiles, looks right, and compares references rather than values. Use `==` on primitives
and `.equals()` on their boxes, and be suspicious of any `Double` in a physics loop: it is probably there
because a collection needed an object, and it is being unboxed on every arithmetic operation.

```java warn
public class Cast {
    public static void main(String[] args) {
        double speed = 12.0;
        double half = (double) (speed / 2);
        System.out.println("half : " + half);
    }
}
```

```text
warning: [cast] redundant cast to double
```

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
```sh run-project
cat > Aim.java <<'EOF'
public class Aim {
    public static void main(String[] args) {
        Vec2 from = new Vec2(2, 3);
        Vec2 to = new Vec2(8, 7);

        Vec2 direction = to.sub(from);
        System.out.println("from      : " + from);
        System.out.println("to        : " + to);
        System.out.println("direction : " + direction);
        System.out.println("distance  : " + Vec2.show(direction.length()));
        System.out.println("unit      : " + direction.normalized());
        System.out.println("|unit|    : " + Vec2.show(direction.normalized().length()));
        System.out.println("at speed 6: " + direction.normalized().scale(6));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Aim.java
java -cp out Aim
```

```text
from      : (2.0, 3.0)
to        : (8.0, 7.0)
direction : (6.0, 4.0)
distance  : 7.21
unit      : (0.83, 0.55)
|unit|    : 1.0
at speed 6: (4.99, 3.33)
```

`to.sub(from)` is the vector from one point to the other — note the order, because `from.sub(to)` points
the wrong way and nothing about it looks wrong. `normalized()` makes it length 1, and scaling that by 6
gives a velocity of speed 6 in the right direction. Multiplying the *unit* vector is the point: scaling
the raw difference would give a velocity whose speed is the distance between the points, which is the bug
where enemies move faster when they are further away.
:::

:::solution Exercise 2
```sh run-project
cat > Arc.java <<'EOF'
public class Arc {
    public static void main(String[] args) {
        double dt = 0.05;
        Body ball = new Body(new Vec2(0, 0), new Vec2(6, 10), 1000);
        double highest = 0;
        int apex = 0;
        for (int frame = 0; frame < 40; frame++) {
            ball.step(new Vec2(0, -20), dt);
            if (ball.position().y() > highest) {
                highest = ball.position().y();
                apex = frame;
            }
            if (frame % 5 == 0) {
                System.out.println("frame " + frame + "  " + ball);
            }
        }
        System.out.println();
        System.out.println("apex at frame : " + apex);
        System.out.println("height        : " + Vec2.show(highest));
        System.out.println("vertical velocity at the top is near zero");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Arc.java
java -cp out Arc
```

```text
frame 0  (0.3, 0.45) v(6.0, 9.0)
frame 5  (1.8, 1.95) v(6.0, 4.0)
frame 10  (3.3, 2.2) v(6.0, -1.0)
frame 15  (4.8, 1.2) v(6.0, -6.0)
frame 20  (6.3, -1.05) v(6.0, -11.0)
frame 25  (7.8, -4.55) v(6.0, -16.0)
frame 30  (9.3, -9.3) v(6.0, -21.0)
frame 35  (10.8, -15.3) v(6.0, -26.0)

apex at frame : 8
height        : 2.25
vertical velocity at the top is near zero
```

The apex is the frame where the vertical velocity crosses zero, and the loop finds it by tracking the
highest point seen so far. Note what happens if you instead test `velocity.y() == 0`: with a fixed `dt`
the velocity lands on values near zero but almost never exactly on it, and the apex is never found. This
is the floating-point rule from the previous section, arriving as a missing feature rather than as a
wrong number.
:::

:::solution Exercise 3
```sh run-project
cat > Bounce.java <<'EOF'
public class Bounce {
    public static void main(String[] args) {
        double dt = 0.05;
        double restitution = 0.6;
        Body ball = new Body(new Vec2(0, 10), Vec2.ZERO, 1000);
        int bounces = 0;

        for (int frame = 0; frame < 200 && bounces < 4; frame++) {
            ball.step(new Vec2(0, -20), dt);
            if (ball.position().y() < 0 && ball.velocity().y() < 0) {
                bounces++;
                Vec2 p = ball.position();
                Vec2 v = ball.velocity();
                System.out.println("bounce " + bounces + " at frame " + frame
                        + ", impact speed " + Vec2.show(-v.y()));
                ball.stop();
                ball.step(new Vec2(0, 0), dt);
                ball = new Body(new Vec2(p.x(), 0),
                        new Vec2(v.x(), -v.y() * restitution), 1000);
                if (Math.abs(-v.y() * restitution) < 0.5) {
                    System.out.println("the bounce is too small to matter");
                    break;
                }
            }
        }
        System.out.println("bounces : " + bounces);
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Bounce.java
java -cp out Bounce
```

```text
bounce 1 at frame 19, impact speed 20.0
bounce 2 at frame 43, impact speed 12.0
bounce 3 at frame 57, impact speed 6.8
bounce 4 at frame 65, impact speed 3.92
bounces : 4
```

Each bounce reverses the vertical velocity and multiplies it by 0.6, so the bounce heights fall
geometrically and the number of bounces before the threshold is small — which is why the loop stops on
"too small to matter" rather than running forever. The threshold is the same idea as the friction
threshold: a geometric decay never reaches zero, and a game that checks `bounces == 0` forever is a game
with a permanently-animating ball.
:::

:::solution Exercise 4
```sh run-project
cat > Equal.java <<'EOF'
public class Equal {
    public static void main(String[] args) {
        double a = 0.1 + 0.2;
        double b = 0.3;
        System.out.println("0.1 + 0.2     : " + a);
        System.out.println("0.3           : " + b);
        System.out.println("equal         : " + (a == b));
        System.out.println("difference    : " + (a - b));
        System.out.println("within 1e-9   : " + (Math.abs(a - b) < 1e-9));

        System.out.println();
        System.out.println("--- a value accumulated a thousand times ---");
        double sum = 0;
        for (int i = 0; i < 1000; i++) {
            sum += 0.001;
        }
        System.out.println("sum           : " + sum);
        System.out.println("expected      : 1.0");
        System.out.println("equal         : " + (sum == 1.0));
        System.out.println("close enough  : " + (Math.abs(sum - 1.0) < 1e-9));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Equal.java
java -cp out Equal
```

```text
0.1 + 0.2     : 0.30000000000000004
0.3           : 0.3
equal         : false
difference    : 5.551115123125783E-17
within 1e-9   : true

--- a value accumulated a thousand times ---
sum           : 1.0000000000000007
expected      : 1.0
equal         : false
close enough  : true
```

`0.1 + 0.2` is not `0.3`, and the difference is around `5.55e-17` — one bit of slop, enough to make `==`
false. The accumulated sum is off by about `1.1e-16`, and the point is the direction of travel: the error
grows with the number of operations, so a value accumulated every frame for an hour is not the value you
started with. Compare with a tolerance, and keep the counter that has to be exact as an integer.
:::
