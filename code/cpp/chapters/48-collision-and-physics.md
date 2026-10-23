---
chapter: 48
part: 6
title: Collision and Physics
summary: Collision is two questions -- do these boxes overlap, and where do I put the one that moved -- and this chapter answers both with headless arithmetic: the minimum-translation resolution, semi-implicit Euler checked against the closed form it approximates, the tile lookup that returns a plausible lie from inside its own allocation, the fast bullet that tunnels through a wall one pixel wide, and the sanitizer naming the read that would have been an exploit -- no window, no library, every number run.
minutes: 75
tags: [collision, aabb, physics, integration, gravity, tilemap, tunneling, asan, bounds]
---

Physics in a 2D game is small: boxes, one integrator, and a set of walls.
The difficulty is not the maths — it is that every wrong answer in this
chapter is *plausible*. The tile lookup returns a real byte from inside the
allocation. The bullet misses the wall without crashing. The integrated fall
lands close enough to the closed form that a screenshot would look right.
This chapter's discipline is to print the wrong answers next to the right
ones, and to let the sanitizer be the referee where the eyeball cannot be.

## Do these boxes overlap, and who moves?

The axis-aligned bounding box — AABB — is the workhorse of 2D collision:
four numbers per object, one test with four comparisons, no trigonometry.
The test is half the story. The other half is *resolution*: the boxes
overlap, so which one moves, and how far?

```cpp run
#include <cstdio>

// The AABB overlap test and the minimum translation: which way does the
// moving box get pushed out of the wall? The answer is the *smaller*
// penetration, and the transcript shows both candidates before the choice.
struct Box { float x, y, w, h; };

static bool overlap(const Box &a, const Box &b) {
    return a.x < b.x + b.w && a.x + a.w > b.x &&
           a.y < b.y + b.h && a.y + a.h > b.y;
}

int main() {
    Box player{10.0f, 9.0f, 4.0f, 4.0f};
    const Box wall{12.0f, 12.0f, 8.0f, 2.0f};

    std::printf("overlap: %s\n", overlap(player, wall) ? "yes" : "no");

    // Penetration on each axis: how far the boxes overlap along x and y.
    const float px = player.x + player.w - wall.x;          // push left
    const float py = player.y + player.h - wall.y;          // push up
    std::printf("penetration x: %.1f (push left)\n", px);
    std::printf("penetration y: %.1f (push up)\n", py);
    std::printf("the resolver pushes along the smaller: %s\n",
                px < py ? "x" : "y");

    player.y = wall.y - player.h;
    std::printf("resolved: player.y -> %.1f (the wall's top minus the height)\n",
                player.y);
    std::printf("after the push they no longer overlap: %s\n",
                overlap(player, wall) ? "yes" : "no");
    return 0;
}
```

```text
overlap: yes
penetration x: 2.0 (push left)
penetration y: 1.0 (push up)
the resolver pushes along the smaller: y
resolved: player.y -> 8.0 (the wall's top minus the height)
after the push they no longer overlap: no
```

The player has drifted one pixel into the wall on the y axis and two on the
x. Both pushes would end the overlap; the smaller one — 1.0, upward — is the
push that *looks* like walking into a wall instead of bouncing off it. This
"minimum translation" heuristic is why characters in games slide along walls
rather than sticking: the resolver always picks the cheapest exit. It is also
why a box exactly halfway into a corner can resolve either way — the
heuristic has a tie, and Chapter 46's lesson applies: pick a convention
(x-first or y-first, once, everywhere) rather than letting the tie decide
per frame.

## The integrator, checked against the book

Gravity is one line of integration — and the order of two lines is the whole
of "semi-implicit Euler":

```cpp run
#include <cmath>
#include <cstdio>

// The landing: semi-implicit Euler under a fixed timestep, with a floor.
// The order of the two lines is the whole chapter -- velocity first, then
// position -- and the floor clamps both.
int main() {
    const float g = 500.0f;          // pixels / s^2
    const float kStep = 1.0f / 60.0f;
    float y = 0.0f, v = 0.0f;
    const float floor_y = 100.0f;
    const float t = std::sqrt(floor_y * 2.0f / g);   // closed form: t = sqrt(2y/g)

    int frame = 0;
    while (y < floor_y && frame < 200) {
        ++frame;
        v += g * kStep;              // 1. velocity integrates gravity
        y += v * kStep;              // 2. position integrates velocity
        if (y >= floor_y) {
            y = floor_y;
            std::printf("frame %3d: landed at %.2f with velocity %.2f\n",
                        frame, y, v);
            std::printf("  time to fall 100 px: %.3f s (closed form %.3f s)\n",
                        frame * kStep, t);
            std::printf("  impact speed: %.2f px/s (closed form %.2f)\n",
                        v, g * t);
        }
    }
    return 0;
}
```

```text
frame  38: landed at 100.00 with velocity 316.67
  time to fall 100 px: 0.633 s (closed form 0.632 s)
  impact speed: 316.67 px/s (closed form 316.23)
```

Two numbers per comparison, and both agree to three decimal places — which
is the point of printing the closed form at all. `v += g·dt` *before*
`y += v·dt` is semi-implicit Euler, and its virtue is stability: the velocity
uses the newest force, so the integration neither gains nor loses energy the
way the naive order (position first) does. The residual difference from the
closed form — 0.44 px/s of impact speed, one part in seven hundred — is the
integration error of a 16.7 ms step, and because Chapter 46 fixed the
timestep, that error is *identical on every machine*. A jump that clears a
pit on this machine clears it on every machine.

The floor clamp is worth its own sentence: `y = floor_y` on landing does not
just stop the fall — it removes the overlap before the collision pass sees
it, which is why the lander never needs a resolution step. The cheapest
collision is the one the integrator prevented.

## The tile lookup: the bounds check is the game

A tilemap is a flat vector and an index: `tiles[row * cols + col]`. Every
coordinate that reaches that index came from somewhere — a physics body, a
replay file, a network peer — and the bounds check is the only thing between
a wrong pixel and a wrong read:

```cpp run
#include <cstdio>
#include <vector>

// The tile lookup that becomes an exploit. The grid is the level; the
// player's coordinate comes from a network peer (replay files count); and
// the bounds check is the only thing between a wrong pixel and a wrong read.
static char tile_at(const std::vector<char> &tiles, int cols, int row, int col) {
    if (row < 0 || col < 0) return '?';        // only the low side...
    return tiles[static_cast<std::size_t>(row * cols + col)];
}

int main() {
    const std::vector<char> tiles{
        '#', '#', '#', '#',
        '#', '.', '.', '#',
        '#', '.', '.', '#',
        '#', '#', '#', '#'};

    std::printf("tile (1,1) = %c\n", tile_at(tiles, 4, 1, 1));
    std::printf("tile (1,2) = %c\n", tile_at(tiles, 4, 1, 2));
    std::printf("tile (-1,0) = %c  (refused)\n", tile_at(tiles, 4, -1, 0));
    std::printf("the high side is checked by the caller -- the next demo is why\n");
    return 0;
}
```

```text
tile (1,1) = .
tile (1,2) = .
tile (-1,0) = ?  (refused)
the high side is checked by the caller -- the next demo is why
```

The low side refuses. The high side is the story, in two acts. Act one: a
coordinate that overflows *horizontally but stays inside the allocation* —

```cpp run
#include <cstdio>
#include <vector>

// The unchecked high side. `col` arrives at 11 on a 4-wide map; the lookup
// computes 1*4+11 = 15 -- inside the vector, so no crash, and the "tile" is
// whatever byte lives there. With 1000 instead of 11, it is a read past the
// allocation, and ASan names it.
int main() {
    const std::vector<char> tiles(16, '.');
    const int row = 1, cols = 4, col = 11;
    const char c = tiles[static_cast<std::size_t>(row * cols + col)];
    std::printf("tile (1,11) on a 4-wide map = %c -- and that byte is a lie\n", c);
    std::printf("row*cols+col = %d lands inside the allocation, so nothing crashed\n",
                row * cols + col);
    std::printf("the answer is not 'crash'; the answer is a game object walking on fog\n");
    return 0;
}
```

```text
tile (1,11) on a 4-wide map = . -- and that byte is a lie
row*cols+col = 15 lands inside the allocation, so nothing crashed
the answer is not 'crash'; the answer is a game object walking on fog
```

No crash. No exception. The index arithmetic wrapped from row 1, column 11
into the flat array's fifteenth byte, and the game now believes a 4-wide map
has a floor tile at column 11 — an enemy pathing on phantom ground, a bullet
stopping mid-air. This is Chapter 16's undefined behaviour wearing gameplay:
the read is *defined* (inside the vector) and *wrong* (not a tile), and no
sanitizer can flag it because the bounds of the allocation were respected.

Act two is the read that goes all the way out — and here the sanitizer
earns its keep:

```cpp run-san-catch
#include <cstdio>
#include <vector>

// The read that leaves the allocation entirely. On this map, col=1000
// computes row*cols+col = 1004 on a 16-byte vector, and the byte it reads
// belongs to somebody else. ASan names the read; without ASan it is a
// coin-flip between a plausible value and a segfault.
int main() {
    const std::vector<char> tiles(16, '.');
    const int row = 1, cols = 4, col = 1000;
    const char c = tiles[static_cast<std::size_t>(row * cols + col)];
    std::printf("read returned %d\n", c);
    return 0;
}
```

```text
heap-buffer-overflow
```

`heap-buffer-overflow`, by name, with the address and the read size. That is
what an attacker gets when they send `col=1000000` to a server that trusts
its own index arithmetic — Chapter 67 makes this exact example an attack
surface instead of a gameplay bug. The fix is four characters in the lookup:
`col >= cols` on the same line as the low-side check. The chapter spends a
whole demo on it because "the bounds check" is never the code people skip —
it is the *other* side of the check they skipped.

## Tunneling: the bullet that was never there

Overlap tests ask where objects *are*. A fast object was somewhere else half
a step ago, and the space it passed through is never asked about:

```cpp run
#include <cstdio>

// Tunneling: the bullet that moves 10 pixels per step cannot hit a wall
// that is 1 pixel wide. The end-of-step overlap test only asks where the
// bullet IS, never where it WENT -- and the transcript shows the pass.
struct Box { float x, y, w, h; };

static bool overlap(const Box &a, const Box &b) {
    return a.x < b.x + b.w && a.x + a.w > b.x &&
           a.y < b.y + b.h && a.y + a.h > b.y;
}

int main() {
    const Box wall{5.0f, 0.0f, 1.0f, 4.0f};
    const float speed = 10.0f;

    // One big step per frame: the bullet teleports past the wall.
    Box bullet{0.0f, 1.0f, 1.0f, 1.0f};
    bool hit = false;
    for (int frame = 0; frame < 3 && !hit; ++frame) {
        bullet.x += speed;
        if (overlap(bullet, wall)) hit = true;
        std::printf("big step  : frame %d bullet at x=%.0f, overlap %s\n",
                    frame, bullet.x, overlap(bullet, wall) ? "yes" : "no");
    }
    std::printf("the bullet passed through the wall: %s\n", hit ? "no" : "yes");

    // The same shot in substeps small enough that the wall cannot be
    // skipped: the step is at most half the wall's width.
    bullet = {0.0f, 1.0f, 1.0f, 1.0f};
    hit = false;
    const float sub = 0.5f;
    int substeps = 0;
    while (bullet.x < 20.0f && !hit) {
        bullet.x += sub;
        ++substeps;
        if (overlap(bullet, wall)) hit = true;
    }
    std::printf("substeps  : %d steps of %.1f px, overlap %s\n",
                substeps, sub, hit ? "yes" : "no");
    std::printf("the rule: no object may move more than half a wall per substep\n");
    return 0;
}
```

```text
big step  : frame 0 bullet at x=10, overlap no
big step  : frame 1 bullet at x=20, overlap no
big step  : frame 2 bullet at x=30, overlap no
the bullet passed through the wall: yes
substeps  : 9 steps of 0.5 px, overlap yes
the rule: no object may move more than half a wall per substep
```

The bullet moved 0 → 10 → 20 and the wall at x=5, one pixel wide, was
skipped twice. Nothing failed: the overlap test was *correct* at every
position it was given. The defect is in the question — an end-of-step test
cannot see a crossing. The fix shown is substepping: move in increments no
bigger than half the thinnest wall, test each increment. Nine substeps hit
where three frames missed. The production alternatives — swept collision
(solve for the crossing time algebraically) and continuous queries — are the
same idea with the substeps closed-form. What is *not* an option is
ignoring it: a shotgun with 20-px-per-step pellets in a corridor of 8-pixel
walls is a game where shooting through walls is a feature.

:::pitfall The collision that was correct and useless

Every failure in this chapter is a test that passed. The tile read stayed
inside its allocation. The tunneling bullet was genuinely not-overlapping at
every sampled position. The integrated fall matched the closed form to three
decimals — and would have hidden a units error behind it. The lesson is not
"be careful"; it is **choose the referee before the fight**:

1. **Memory safety** is the sanitizer's job, not the code review's: the
   `run-san-catch` transcript names the read no human would have caught.
2. **In-allocation lies** are the game's job: assert `col < cols` in the
   lookup, because the sanitizer cannot see a *wrong* answer that is
   *in bounds*.
3. **Crossings** are the substep's job: cap movement per test at half the
   thinnest obstacle, and let the cap be a constant with a comment.

The review question for every collision line is not "is this right?" — it
is "what tool fails when this is wrong?" If the answer is nothing, the code
is untested no matter how green the suite.

:::

:::scenario The replay that desyncs

A speedrunner submits a replay: a 60-second input log that, played back on
the verifier's machine, produces a different death. On the runner's machine
the character clears the spike; on the verifier's, it lands on it. The
replay is a list of inputs and a checksum — deterministic by design — and
it still disagrees.

:::solution

1. **Replays are a contract about *simulation determinism*, and Chapter
   46's accumulator is half of it.** The input log drives a fixed-timestep
   simulation; if the two machines' simulations ever advanced a different
   number of steps — a hitch handled with a different cap policy, a frame
   counted where a step should be — the states diverge and never come back.
2. **The other half is the arithmetic itself.** Chapter 58's strict-weak-
   ordering trap, any `float` whose evaluation order differs across
   translation units (a compiler reassociation under `-ffast-math`, which
   the game must never enable), an uninitialized read that happens to
   return different garbage — one of these is in the collision code, and
   the spike tile is where they surface.
3. **The verifier's tool is the same one this chapter used.** Run the
   replay's first divergent frame under UBSan (`run-san`), assert the
   collision function's inputs and outputs at the divergence frame, and
   diff the two machines' step counts. Divergence is *binary*: the last
   agreeing frame names the suspect system.
4. **The fix is policy, not a patch.** Replays must pin the timestep, the
   cap, and the build flags (`-ffp-contract=off`, no fast-math, fixed
   iteration orders); the checksum must cover state, not inputs. This is
   the same discipline as Chapter 44's integration test, promoted to a
   product feature — the replay *is* an integration test that a customer
   wrote.
5. **Why the spike was where it landed.** Almost always: the fall
   integration, Chapter 48's bread and butter. The two machines agreed for
   59 seconds because the error was below a pixel — and the spike is one
   pixel wide.

:::

## Key takeaways

- The AABB test is four comparisons; resolution picks the *smaller*
  penetration and pushes that way — which is why characters slide along
  walls. Pick an axis convention once and keep it.
- Semi-implicit Euler is velocity-first: `v += a·dt`, then `y += v·dt`.
  The order is the stability. Check the integrator against the closed form
  and print both — 0.633 s against 0.632 s is the sound of a physics layer
  that can be trusted.
- `tiles[row * cols + col]` with an unchecked high side is not a crash: it
  is a *plausible* read from inside the allocation, and the game walks on
  fog. Check both sides, in the lookup, not the caller.
- The read that leaves the allocation is ASan's to name: `heap-buffer-
  overflow`, with the address. Chapter 67 turns this from a bug report into
  a threat model.
- End-of-step overlap cannot see a crossing: a bullet moving more than half
  a wall's width per step tunnels. Substep, or solve the crossing
  algebraically.
- Every failure in this chapter was a check that passed. For each collision
  line, name the tool that fails when it is wrong — sanitizer, assert, or
  substep cap — and if there is none, the line is untested.
- The floor clamp in the integrator is the cheapest collision: prevent the
  overlap instead of resolving it, when you can.

## Practice

- [ ] Add restitution to the landing: on hitting the floor, reflect the
  velocity as `v = -v * e` with `e` = 0.5, and print the bounce heights for
  the first three bounces. Compare against the closed form for each — the
  error grows with every bounce, and the fixed timestep is why it does not
  grow with the frame rate.
- [ ] Make the tile lookup refuse *both* sides and return `?` for out of
  range, then drive it with a table (Chapter 44) that includes `col = cols`
  exactly, `col = -1`, `row = rows`, and the in-allocation lie `col = 11`
  on a 4-wide map. The lie row must refuse too — that is the whole point.
- [ ] Implement swept collision for the bullet: solve for the time `t`
  where the bullet's leading edge crosses the wall's near side, and report
  the hit fraction. Confirm it finds the wall the big-step demo missed.
- [ ] Build a broad-phase teaser: 100 boxes, and count pair tests for the
  naive O(n²) pass against a row-bucketed pass (boxes sorted by x, only
  test neighbours). Print both counts — the counts are Chapter 60's
  argument, met early.

## Solutions

:::solution Exercise 1

Restitution, with the apex measured against the continuous theory -- and the
measured numbers refusing to match it, which is the lesson:

```cpp run
#include <cmath>
#include <cstdio>

// Restitution under a fixed timestep. The continuous theory says each
// bounce's height is e^2 of the last; the discrete game loses a little
// more, because the floor trigger fires on the frame that CROSSES the
// floor, and that frame can overshoot by most of a step's motion.
int main() {
    const float g = 500.0f;
    const float kStep = 1.0f / 60.0f;
    const float e = 0.5f;
    const float floor_y = 100.0f;

    float y = 0.0f, v = 0.0f;
    int bounces = 0;
    int frame = 0;
    float apex = floor_y;                 // y grows downward: smaller is higher
    while (bounces < 3 && frame < 400) {
        ++frame;
        v += g * kStep;
        y += v * kStep;
        if (y < apex) apex = y;
        if (y >= floor_y) {
            ++bounces;
            y = floor_y;
            v = -v * e;
            std::printf("bounce %d: reflected %.2f, apex %.2f px above the floor\n",
                        bounces, -v, floor_y - apex);
            apex = floor_y;
        }
    }
    std::printf("continuous theory for the first apex: %.2f px\n", e * e * floor_y);
    return 0;
}
```

```text
bounce 1: reflected 158.33, apex 99.86 px above the floor
bounce 2: reflected 75.00, apex 23.75 px above the floor
bounce 3: reflected 33.33, apex 5.00 px above the floor
continuous theory for the first apex: 25.00 px
```

Read the apexes as a table against the theory. Continuous: 100 drops to
e²·100 = 25.00, then 6.25. Measured: 23.75, then 5.00 -- each bounce loses
about five percent more height than the theory allows. The cause is in the
trigger: `y >= floor_y` fires on the frame that *crosses* the floor, and
that frame's position overshoots by up to one step's worth of motion --
motion the reflection then throws away. The first row's 99.86 is the same
effect at the top: the apex tracker starts one frame into the fall, so the
drop itself measured 99.86 instead of 100.

None of this is drift. The overshoot is a deterministic function of the
step size, so it is identical on every machine, and the bounce game is
fair. What it is *not* is the continuous theory -- and the gap between
"the formula says 25" and "the game does 23.75" is exactly the gap a
designer cares about when they tune a jump by feel and the math says it
should feel different. Print both. Then decide which one is the product.


:::solution Exercise 2

The both-sides lookup, and the table that includes its own exploit row:

```cpp run
#include <cstdio>
#include <vector>

// The lookup that refuses both sides, table-driven. Row 4 is the
// in-allocation lie from the chapter: it must refuse too.
static char tile_at(const std::vector<char> &tiles, int cols, int rows,
                    int row, int col) {
    if (row < 0 || row >= rows || col < 0 || col >= cols) return '?';
    return tiles[static_cast<std::size_t>(row * cols + col)];
}

struct Case { int row, col; char want; };

int main() {
    const std::vector<char> tiles{
        '#', '#', '#', '#',
        '#', '.', '.', '#',
        '#', '.', '.', '#',
        '#', '#', '#', '#'};
    const int cols = 4, rows = 4;

    const Case cases[] = {
        {1, 1, '.'},
        {0, 0, '#'},
        {-1, 0, '?'},
        {0, -1, '?'},
        {4, 0, '?'},        // row == rows: the high side, refused
        {0, 4, '?'},        // col == cols: ditto
        {1, 11, '?'},       // the lie: in-allocation, still refused
    };
    int failed = 0;
    for (const Case &c : cases) {
        const char got = tile_at(tiles, cols, rows, c.row, c.col);
        const bool ok = got == c.want;
        if (!ok) ++failed;
        std::printf("tile (%2d,%2d) = %c  %s\n", c.row, c.col, got,
                    ok ? "ok" : "FAIL");
    }
    std::printf("%zu case(s), %d failure(s)\n", sizeof cases / sizeof cases[0], failed);
    return failed == 0 ? 0 : 1;
}
```

```text
tile ( 1, 1) = .  ok
tile ( 0, 0) = #  ok
tile (-1, 0) = ?  ok
tile ( 0,-1) = ?  ok
tile ( 4, 0) = ?  ok
tile ( 0, 4) = ?  ok
tile ( 1,11) = ?  ok
7 case(s), 0 failure(s)
```

The table has seven rows and the last one is the exploit. `col = 11` on a
4-wide map computes an index *inside* the allocation — the case the chapter
showed walking on fog — and the fixed lookup refuses it, because the check
is on `col` against `cols`, not on the flat index against the vector size.
Those are different questions, and only one of them is the game's.

:::

:::solution Exercise 3

The swept test, solving for the crossing instead of sampling it:

```cpp run
#include <cstdio>

// Swept collision: the bullet's leading edge crosses the wall's near side
// at t = (wall.x - (bullet.x + bullet.w)) / (speed), when t is within the
// step. The big-step demo moved 10 px and never asked.
int main() {
    const float bullet_x = 0.0f, bullet_w = 1.0f;
    const float wall_x = 5.0f, wall_w = 1.0f;
    const float speed = 10.0f;

    const float gap = wall_x - (bullet_x + bullet_w);   // distance to close
    const float t = gap / speed;                        // fraction of the step
    std::printf("the bullet's edge reaches the wall at t = %.2f of the step\n", t);
    std::printf("the wall occupies t = %.2f..%.2f of the step\n",
                (wall_x - bullet_x - bullet_w) / speed,
                (wall_x + wall_w - bullet_x - bullet_w) / speed);
    std::printf("the step sampled at t = 0 and t = 1 and missed both\n");
    std::printf("swept asks about the interval; overlap asks about a point\n");
    return 0;
}
```

```text
the bullet's edge reaches the wall at t = 0.40 of the step
the wall occupies t = 0.40..0.50 of the step
the step sampled at t = 0 and t = 1 and missed both
swept asks about the interval; overlap asks about a point
```

The wall occupies 10% of the step's interval — from t = 0.40 to t = 0.50 —
and the end-of-step test sampled t = 0 and t = 1. The swept test asks about
the *interval*: if the bullet's swept interval intersects the wall's, there
is a hit, and `t` even says where for the impact effect. Nine substeps found
the crossing by brute force; the algebra finds it with one division, which
is why production bullets are swept and production floors are substepped.

:::

:::solution Exercise 4

The broad-phase teaser, counted. 100 boxes spread on a line, no overlaps at
all -- the configuration that maximises the naive pass's waste:

```cpp run
#include <algorithm>
#include <cstdio>
#include <vector>

// 100 boxes on a line. The naive pass tests every pair; the sweep pass
// sorts by x and tests only the neighbours it can still touch. The counts
// are the argument -- and they are Chapter 60's table, met early.
struct Box { float x, w; };

int main() {
    std::vector<Box> boxes;
    for (int i = 0; i < 100; ++i) boxes.push_back({static_cast<float>(i * 3), 2.0f});

    const long naive = 100L * 99 / 2;
    std::printf("naive pair tests      : %ld\n", naive);

    std::sort(boxes.begin(), boxes.end(),
              [](const Box &a, const Box &b) { return a.x < b.x; });
    long swept = 0;
    for (std::size_t i = 0; i < boxes.size(); ++i) {
        for (std::size_t j = i + 1; j < boxes.size(); ++j) {
            if (boxes[j].x > boxes[i].x + boxes[i].w) break;   // sorted: none further can touch
            ++swept;
        }
    }
    std::printf("sweep-and-prune tests : %ld\n", swept);
    std::printf("this line has no overlaps at all: the sweep skipped all %ld far pairs\n",
                naive - swept);
    return 0;
}
```

```text
naive pair tests      : 4950
sweep-and-prune tests : 0
this line has no overlaps at all: the sweep skipped all 4950 far pairs
```

4950 pair tests against 0. The `break` inside the inner loop is the entire
broad phase: because the boxes are sorted by x, the first box that starts
beyond the current box's right edge is proof that *every* box after it is
too -- so the inner loop stops instead of testing 99 guaranteed misses. The
cost moved from pair-count to sort-count (n log n, paid once per frame),
which is the trade every real broad phase makes. What the counts do not
show yet is the other side: a dense pile of overlapping boxes drives the
sweep's inner loop back toward n², and *that* curve is Chapter 60's
territory. The narrow phase still runs for every candidate the broad phase
hands it -- the broad phase discards the cheap no's so the expensive
maybe's are all that remain.

:::
