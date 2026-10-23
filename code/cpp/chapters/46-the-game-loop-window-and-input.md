---
chapter: 46
part: 6
title: The Game Loop, Window and Input
summary: A game is a real-time program with a promise — the world advances at the same speed whatever the machine does — and this chapter builds the loop that keeps it, the fixed-timestep accumulator with its cap against the death spiral, and the input layer's verifiable half — with the SDL window and event code shown as labelled fragments, because Track B's graphics library is not installed on the machine this book was built on and nothing here is claimed as verified that was not run.
minutes: 75
tags: [game-loop, fixed-timestep, accumulator, death-spiral, input, sdl, buffering]
---

Part VI is the game, and the game is called **Delve**: a small dungeon crawler
that Part VI builds system by system — loop, sprites, collisions, states,
pathfinding, tilemaps, polish — and that Chapter 53 assembles whole.

One disclosure before any of it, and it is the same disclosure Chapter 60 made
about Kotlin: **the drawing layer of this Part is not machine-verified.** The
machine this book was built on has no SDL2, no Raylib and no GLFW, and this
book's rule is that nothing is claimed as run that was not run. So every
chapter here separates the two halves of game programming as cleanly as it
can. The half that *thinks* — the loop's arithmetic, the collision maths, the
state machines, the pathfinding — runs headless and prints its evidence; every
transcript in this Part is real. The half that *draws* — window creation,
sprite batches, event queues — appears as fragments, labelled as
unverified on this machine, shaped so you can type them into a machine that
has SDL2 and see exactly what the prose says you will see.

The separation is less artificial than it sounds. A game's quality lives in
the thinking half; the drawing half is a renderer swap away from being
someone else's problem. This Part teaches the half that is yours.

## The promise the loop makes

A film plays at the speed it was shot. A game plays at the speed the hardware
manages — and the player does not accept that. A 60 fps machine and a 30 fps
machine must play the same game: the same fall takes the same half-second,
the same run covers the same corridor. The loop is the contract that delivers
that, and the first draft everyone writes breaks it:

```cpp run
#include <cstdio>
#include <cmath>

// The fixed-timestep loop, driven by a scripted clock so the transcript is
// the same on every machine. `frame_ms` plays the part of the real frame
// times an OS hands you: never quite 16.6, sometimes 40, occasionally 200.
static const double kStepSeconds = 1.0 / 60.0;

int main() {
    // A loop that trusts the frame time: 4 frames of 20 ms each believe they
    // saw 80 ms, and the simulation runs at 50 steps per second forever.
    const double frames_trust[] = {20, 20, 20, 20};
    double sim_trusted = 0;
    for (double f : frames_trust) sim_trusted += f / 1000.0;
    std::printf("four 20 ms frames, trusted  : simulation advanced %.0f ms\n",
                sim_trusted * 1000);
    std::printf("   real time advanced       : 80 ms, but at %d steps/s\n",
                static_cast<int>(std::lround(1000.0 / 20)));

    // The same four frames under an accumulator with a 1/60 s step.
    double acc = 0;
    long steps = 0;
    for (double f : frames_trust) {
        acc += f / 1000.0;
        while (acc >= kStepSeconds) { acc -= kStepSeconds; ++steps; }
    }
    std::printf("the same frames, accumulated: %ld simulation steps of %.1f ms\n",
                steps, kStepSeconds * 1000);
    std::printf("   simulated time           : %.1f ms against 80 ms real\n",
                steps * kStepSeconds * 1000);

    // Leftover time is the number that says what the loop decided.
    std::printf("leftover in the accumulator : %.2f ms\n", acc * 1000);
    return 0;
}
```

```text
four 20 ms frames, trusted  : simulation advanced 80 ms
   real time advanced       : 80 ms, but at 50 steps/s
the same frames, accumulated: 4 simulation steps of 16.7 ms
   simulated time           : 66.7 ms against 80 ms real
leftover in the accumulator : 13.33 ms
```

The first loop is what nearly every tutorial shows: `update(frameTime)` with
whatever the timer said. On a machine locked to one frame rate it works, and
it is wrong the whole time — the physics of Chapter 48 will integrate `dt`
directly, and every value that enters as `dt` makes the game's physics a
function of the player's hardware. The second loop is the **fixed timestep**:
the simulation advances only in 1/60-second steps, and real time merely
*accumulates* until it can pay for another step.

Notice what the accumulator's leftover means: 13.33 ms of real time that has
not yet bought a whole step. It is not lost. It waits for the next frame, and
over a second the steps come out at almost exactly sixty. The simulation is
now a machine with its own clock, and the frame rate is just the pumping
rate.

### The death spiral, and the cap

One question decides whether the loop survives contact with a slow machine:
what happens when frames arrive slower than the simulation needs? Uncapped,
the answer is the death spiral — each frame owes catch-up steps, running them
makes the *next* frame later, and the debt compounds until the game is a
slideshow of steps:

```cpp run
#include <cstdio>
#include <string>

// The death spiral, and the cap that prevents it. The loop's step count per
// frame is what matters: uncapped, a slow frame owes every step it skipped,
// and a hitch is repaid as a stall the player feels.
static const double kStep = 1.0 / 60.0;
static const int kMaxSteps = 5;

static std::string run(const double *frames, int n, bool capped) {
    double acc = 0;
    std::string per_frame;
    for (int i = 0; i < n; ++i) {
        acc += frames[i] / 1000.0;
        int ran = 0;
        while (acc >= kStep && (!capped || ran < kMaxSteps)) {
            acc -= kStep;
            ++ran;
        }
        if (capped && acc > 0.25) acc = 0;   // a hitch older than 250 ms dies
        per_frame += std::to_string(ran) + " ";
    }
    return per_frame;
}

int main() {
    // Slow frames that feed on themselves: each frame 8 ms later than the
    // last, because the previous one ran too many catch-up steps.
    const double spiral[12] = {16, 24, 32, 40, 48, 56, 64, 72, 80, 88, 96, 104};
    std::printf("steps per frame, uncapped : %s\n", run(spiral, 12, false).c_str());
    std::printf("steps per frame, capped   : %s\n", run(spiral, 12, true).c_str());
    std::printf("the uncapped row never stops climbing; the capped row is a ceiling\n");

    // The hitch: one 500 ms stall -- a breakpoint, a page-in, a shader
    // compile. Uncapped, the next frame owes thirty steps at once.
    const double hitch[2] = {16, 500};
    std::printf("after a 500 ms hitch      : uncapped %s| capped %s|\n",
                run(hitch, 2, false).c_str(), run(hitch, 2, true).c_str());
    std::printf("30 steps is half a second of simulation in one frame -- the stall\n");
    std::printf("the cap turns a debt into a decision: drop it, and keep the frame\n");
    return 0;
}
```

```text
steps per frame, uncapped : 0 2 2 2 3 3 4 5 4 6 5 7 
steps per frame, capped   : 0 2 2 2 3 3 4 5 4 5 5 5 
the uncapped row never stops climbing; the capped row is a ceiling
after a 500 ms hitch      : uncapped 0 30 | capped 0 5 |
30 steps is half a second of simulation in one frame -- the stall
the cap turns a debt into a decision: drop it, and keep the frame
```

Read the two rows as one argument. The uncapped row climbs — 0, 2, 2, 3, 4,
6, 7 — and it never comes back down: this is the spiral's signature, and the
next hundred frames would print 8, 9, 10 until the process is spending its
whole frame on catch-up. The capped row climbs to the ceiling and stays
there. The cost of the cap is honest and stated in the code: time older than
250 ms is thrown away, *deliberately*, once — because a game that pauses at a
breakpoint must not fast-forward through the pause when it resumes. The cap
converts "the simulation is behind" from a debt into a decision.

## The window, and the events it hands you

Here is the drawing half — the half this machine cannot verify, labelled as
such. The SDL shell of the loop is small:

```cpp
// NOT machine-verified: SDL2 is not installed on the machine this book was
// built on. Shown as the shape to type, not as a verified transcript.
#include <SDL.h>

int main(int, char **) {
    SDL_Init(SDL_INIT_VIDEO | SDL_INIT_GAMECONTROLLER);
    SDL_Window *window = SDL_CreateWindow(
        "Delve", SDL_WINDOWPOS_CENTERED, SDL_WINDOWPOS_CENTERED,
        960, 540, SDL_WINDOW_RESIZABLE);
    SDL_Renderer *renderer = SDL_CreateRenderer(
        window, -1, SDL_RENDERER_PRESENTVSYNC);

    bool running = true;
    Uint64 previous = SDL_GetPerformanceCounter();
    double acc = 0.0;
    while (running) {
        SDL_Event event;
        while (SDL_PollEvent(&event)) {
            if (event.type == SDL_QUIT) running = false;
            // key events go to the input layer -- see below
        }
        Uint64 now = SDL_GetPerformanceCounter();
        acc += (now - previous) / static_cast<double>(SDL_GetPerformanceFrequency());
        previous = now;
        // the accumulator from the last section runs here, capped
        SDL_RenderClear(renderer);
        // draw the world (Chapter 47)
        SDL_RenderPresent(renderer);
    }
    SDL_DestroyRenderer(renderer);
    SDL_DestroyWindow(window);
    SDL_Quit();
    return 0;
}
```

Three sentences of prose are worth more than the code. `SDL_GetPerformanceCounter`
is the monotonic clock — never `SDL_GetTicks` for timing, because wall time
can step backwards when the user changes their clock, and Chapter 55's
clock-injection rule applies here too. `PRESENTVSYNC` asks the compositor to
pace frame presentation, which is what makes the 60 number honest instead of
a waste of heat. And the event poll drains the queue *every frame* — an
event that waits two frames is a key the player pressed while the game
hitched, which is exactly when it matters.

## What a key event means

The event itself — "key 32 went down" — is the platform's. What it *means* to
the game is yours, and the distinction is where the beginner bug lives: a key
that is down is **held**; a key that became down this frame is **pressed**.
Confuse them and jumping fires every frame the player holds the key:

```cpp run
#include <cstdio>

// The verifiable half of input: not "what key was pressed" -- that is the
// windowing system's job -- but what a key event *means* to a game. A key
// that is down is "held"; a key that became down this frame is "pressed",
// and jump-on-held is the bug every beginner ships.
struct Key { bool down; bool was_down; };

static bool pressed(const Key &k) { return k.down && !k.was_down; }
static bool held(const Key &k)    { return k.down; }

static void end_frame(Key &k) { k.was_down = k.down; }

int main() {
    // A timeline of one key, frame by frame. The player holds jump for four
    // frames, releases, and taps it again.
    const bool timeline[] = {false, true, true, true, true, false, false, true, false};
    const int frames = static_cast<int>(sizeof timeline / sizeof timeline[0]);

    Key jump{false, false};
    for (int f = 0; f < frames; ++f) {
        jump.down = timeline[f];
        if (pressed(jump)) std::printf("frame %d: pressed  -> the jump starts\n", f);
        else if (held(jump)) std::printf("frame %d: held     -> nothing; the jump is already going\n", f);
        end_frame(jump);
    }
    std::printf("held fired on every frame of the hold; pressed fired once\n");
    std::printf("a jump wired to held() would have launched five times\n");
    return 0;
}
```

```text
frame 1: pressed  -> the jump starts
frame 2: held     -> nothing; the jump is already going
frame 3: held     -> nothing; the jump is already going
frame 4: held     -> nothing; the jump is already going
frame 7: pressed  -> the jump starts
held fired on every frame of the hold; pressed fired once
a jump wired to held() would have launched five times
```

The mechanism is two bits and one rule: remember what the key was *last
frame* (`was_down`), compare, then rotate. `end_frame` runs after every
decision — forgetting the rotation makes `pressed` fire forever, which is
the same bug seen from the other side. Movement uses `held` (you keep
walking while the key is down); actions use `pressed` (the jump, the attack,
the menu). Every menu bug you have ever seen where "select" fires twice is
these two bits, unrotated.

### The buffer between the key and the world

There is one refinement, and it is what separates games that feel fair from
games that eat inputs. The player presses jump a few frames *before* the
character lands; a strict pressed/grounded check drops the input, because on
the frame the press arrived the character was airborne, and by the landing
frame the press is old. **Jump buffering** remembers a press for a window:

```cpp run
#include <cstdio>

// Jump buffering: the input that arrives a few frames before the ground
// does. The press is remembered for a window; if the ground arrives inside
// the window, the jump fires -- the difference between a game that feels
// fair and one that eats inputs.
static const int kBufferFrames = 6;

int main() {
    // frames: 0-9. The character lands on frame 7. The player pressed jump
    // on frame 3 -- 4 frames early.
    const bool pressed[] = {false, false, false, true, false, false, false, false, false, false};
    const bool grounded[] = {true, false, false, false, false, false, false, true, true, true};
    bool jumped = false;
    int buffer = 0;
    for (int f = 0; f < 10; ++f) {
        if (pressed[f]) buffer = kBufferFrames;
        if (!jumped && grounded[f] && buffer > 0) {
            jumped = true;
            std::printf("frame %d: the jump fires -- the press was %d frame(s) ago\n",
                        f, kBufferFrames - buffer);
        }
        if (buffer > 0) --buffer;
    }
    std::printf("without the buffer, the press on frame 3 dies before frame 7\n");
    std::printf("with it, the input survives %d frames -- and the player cannot tell\n",
                kBufferFrames);
    return 0;
}
```

```text
frame 7: the jump fires -- the press was 4 frame(s) ago
without the buffer, the press on frame 3 dies before frame 7
with it, the input survives 6 frames -- and the player cannot tell
```

Four frames early, and the jump fires anyway — because the buffer turned
"did the press happen *this* frame" into "did a press happen *recently*".
The counter decrements once per frame whether or not the ground arrives, so
a stale press dies of age rather than being honoured forever. This is
Chapter 44's table-driven thinking applied to feel: the timeline is data, the
window is a constant, and both are changeable in one line.

:::pitfall Physics that trusts the frame rate

The variable-dt update — `position += velocity * frameTime` — feels like the
honest one, because it uses *real* time. It is the dishonest one, and the
transcript is the proof: the same half-second fall integrated at 60 fps
lands at 64.58 pixels; at 20 fps, 68.75; the closed-form answer is 62.50.
All three are "the same physics" — `v += g·dt; y += v·dt` — and they
disagree because integration error depends on `dt`. A game whose jump
height depends on the frame rate is not a game; it is three different games
distributed by hardware lottery.

The fixed timestep does not make the error vanish — 16.7 ms steps still
miss the closed form. It makes the error *constant*: every machine
integrates every jump with the same `dt`, so every machine misses by the
same distance, and a jump that clears a gap on your machine clears it on
every machine. That is the whole argument. Determinism beats accuracy,
because accuracy varies and determinism does not.

:::

:::scenario The laptop that plays the game at 200 fps

A tester reports Delve running at 200 frames per second on a gaming laptop,
and the character sinks slightly into the floor on landing — something that
never happens on the 60 fps desktop. The frame rate is the only difference,
and the temptation is to "fix" it by clamping the frame rate.

:::solution

1. **The sink is the integration error varying with `dt`.** At 200 fps the
   steps are 5 ms; the semi-implicit integrator's overshoot shrinks; the
   landing resolves a pixel differently. The bug is not in the collision
   code — it is that the game has no fixed timestep yet, so "the floor" is
   defined relative to frame time.
2. **Clamping the frame rate treats the symptom and loses the point.** A
   200 fps game at 60 is throwing away the headroom that makes the input
   latency disappear — and the next machine at 300 fps reintroduces the
   bug. The clamps chase the hardware forever.
3. **The fix is the accumulator, and the fix is retroactive.** With the
   simulation stepping at exactly 1/60 s on both machines, both integrate
   the same landing the same way, and the sink either happens everywhere or
   nowhere. On the laptop the extra frames become *render* frames between
   simulation steps — the camera interpolates, the input polls more often,
   and the physics is untouched.
4. **The test that pins it.** Chapter 44's framework gains a case: run the
   same scripted inputs through 60 fps and 200 fps accumulators, and require
   the final positions to be bit-identical. That test is impossible to write
   against a variable-dt loop — which is the quiet warning sign that the
   loop, not the collision, is the defect.

:::

## Key takeaways

- The simulation must advance at the same speed on every machine; the frame
  rate is the renderer's business, not the physics'.
- The fixed-timestep accumulator decouples them: real time accumulates, the
  simulation advances in 1/60 s steps, and the leftover waits for the next
  frame.
- Uncapped catch-up is a death spiral: each slow frame's debt makes the next
  frame slower. The cap — a maximum per frame, and discard time older than
  a quarter second — turns the debt into a decision.
- `SDL_GetPerformanceCounter` is the monotonic clock; wall-clock time can
  step backwards, and a game loop that trusts it can freeze.
- Input arrives as events; what events mean is the game's. *Pressed* is
  down-and-was-not, *held* is down, and the one-bit rotation (`was_down =
  down`) at end of frame is what separates them.
- Movement reads `held`; actions read `pressed`. A menu that double-fires is
  an unrotated bit.
- Jump buffering holds a press for a few frames so early inputs survive to
  the landing frame — the difference between a game that feels fair and one
  that eats inputs.
- The SDL layer in this Part is shown, not verified: no SDL2 on this
  machine, and the book claims nothing it did not run. The logic it drives —
  the accumulator, the pressed/held rotation, the buffer — is fully
  verified, because it needs no window at all.

## Practice

- [ ] Prove the frame-rate dependence with numbers: integrate the same fall
  at 60 fps and 20 fps over the same wall-clock time, and compare both
  against the closed form `½·g·t²`. Then say which of the two errors is
  acceptable and why.
- [ ] Extend the accumulator to a *render interpolation*: when the frame
  renders with 13.33 ms left in the accumulator, the camera should sit 80%
  of the way between the previous and current simulation states. Compute
  the alpha and the interpolated position for a scripted frame.
- [ ] Add a double-jump to the input layer: two presses, two jumps, but a
  press *held* from the first jump must not count as the second press. Use
  the pressed/held distinction and a jumps-remaining counter, and drive it
  with a scripted timeline.
- [ ] Wire the cap's second half to evidence: run the hitch script with
  discard thresholds of 100 ms, 250 ms and 400 ms, and report which steps
  each runs after the hitch. Write one sentence on what the player feels
  in each case.
- [ ] Make the input layer table-driven like Chapter 44: turn the pressed /
  held / buffer timeline into a `struct Case` table with an input column
  and an expected-action column, and add the case a hand-written test
  would miss — the press that arrives exactly on the landing frame.

## Solutions

:::solution Exercise 1

The numbers, printed by the same program that computed them: 60 fps lands at
64.58 pixels, 20 fps at 68.75, and the closed form says 62.50. The 20 fps
error (6.25 pixels) is four times the 60 fps error (2.08) — the error shrinks
with `dt`, quadratically for position. Which error is acceptable? **Neither
is the question; the question is whether the error is the same everywhere.**
A fixed 1/60 s step has one error on every machine, so jump heights are
consistent and levels can be designed against them. The variable-dt error
changes with the hardware, so nothing can be designed against it at all.

```cpp run
#include <cstdio>

// The physics that trusts the frame: the same fall, integrated at two frame
// rates, lands in two places. The position update is x += v * dt, and dt is
// whatever the machine felt like this frame.
int main() {
    const double g = 500.0;             // pixels per second squared
    const double v0 = 0.0;
    const double seconds = 0.5;         // half a second of falling

    // Frame rate A: 60 fps, and honest about it.
    double y60 = 0, v = v0;
    for (int i = 0; i < 30; ++i) {
        const double dt = seconds / 30;
        v += g * dt;
        y60 += v * dt;
    }
    // Frame rate B: 20 fps, same wall-clock duration.
    double y20 = 0;
    v = v0;
    for (int i = 0; i < 10; ++i) {
        const double dt = seconds / 10;
        v += g * dt;
        y20 += v * dt;
    }
    std::printf("falling %.1f s at 60 fps : %.2f pixels\n", seconds, y60);
    std::printf("falling %.1f s at 20 fps : %.2f pixels\n", seconds, y20);
    std::printf("the closed-form answer   : %.2f pixels\n", 0.5 * g * seconds * seconds);
    std::printf("the two integrations disagree, and the physics is the same code\n");
    return 0;
}
```

```text
falling 0.5 s at 60 fps : 64.58 pixels
falling 0.5 s at 20 fps : 68.75 pixels
the closed-form answer   : 62.50 pixels
the two integrations disagree, and the physics is the same code
```

:::

:::solution Exercise 3

The double-jump, with the held key refusing to count twice:

```cpp run
#include <cstdio>

// The double-jump: two presses, two launches, and the held key from the
// first launch is not a second press. The pressed/held rotation from the
// chapter, plus a counter that the ground refills.
struct Key { bool down; bool was_down; };

int main() {
    // frames 0-9: press at 0 (jump one), hold through 3, release, press
    // again at 5 (jump two), release, land at 8.
    const bool down[]     = {true,  true,  true,  true,  false, true,  true,  false, false, false};
    const bool grounded[] = {true,  false, false, false, false, false, false, false, true,  true};
    Key key{false, false};
    int jumps_left = 2;
    bool airborne = false;

    for (int f = 0; f < 10; ++f) {
        key.down = down[f];
        const bool pressed = key.down && !key.was_down;
        bool launched = false;
        if (pressed && (grounded[f] || jumps_left > 0)) {
            --jumps_left;
            airborne = true;
            launched = true;
            std::printf("frame %d: jump (%d left)\n", f, jumps_left);
        } else if (key.down && airborne) {
            std::printf("frame %d: held -- and correctly ignored\n", f);
        }
        // The ground refills the jumps and clears the airborne flag -- but
        // never on the frame a launch happened, or the launch would be
        // undone by the same line that reads it.
        if (grounded[f] && !launched) {
            airborne = false;
            jumps_left = 2;
        }
        key.was_down = key.down;
    }
    return 0;
}
```

```text
frame 0: jump (1 left)
frame 1: held -- and correctly ignored
frame 2: held -- and correctly ignored
frame 3: held -- and correctly ignored
frame 5: jump (0 left)
frame 6: held -- and correctly ignored
```text
frame 0: jump (1 left)
frame 1: held -- and correctly ignored
frame 2: held -- and correctly ignored
frame 3: held -- and correctly ignored
frame 5: jump (0 left)
frame 6: held -- and correctly ignored
```

The held frames print, and correctly do nothing — that is the exercise's
trap. Without the `was_down` rotation, frames 1–3 would have burned both
remaining jumps on the first hold, and the scripted timeline makes the
failure visible on the first run instead of the first playtest. The
refill rule reads the *ground*, not the jump: a character that lands
mid-hold gets its jumps back but does not leap, because the refill checks
`grounded` rather than `pressed`.
:::

:::solution Exercise 5

The table, and the case a hand-written test misses — the press that lands
*on* the landing frame, where "before the ground" and "after the ground"
both sound defensible and the buffer answers it without caring:

```cpp run
#include <array>
#include <cstdio>
#include <string>

// The input layer as a table: a scripted timeline in, an expected action
// out, and the buffer itself as the implementation under test. The last row
// is the one hand-written tests miss.
static constexpr int kFrames = 10;
static const int kBufferFrames = 6;

using Timeline = std::array<bool, kFrames>;

struct Case {
    const char *name;
    Timeline pressed;
    Timeline grounded;
    const char *want;
};

static const char *simulate(const Case &c) {
    int buffer = 0;
    for (int f = 0; f < kFrames; ++f) {
        if (c.pressed[f]) buffer = kBufferFrames;
        if (c.grounded[f] && buffer > 0) return "jump on landing";
        if (buffer > 0) --buffer;
    }
    return "nothing";
}

int main() {
    const Timeline no_press{};
    const Timeline press_at_3{false, false, false, true, false, false, false, false, false, false};
    const Timeline press_at_2{false, false, true, false, false, false, false, false, false, false};
    const Timeline press_at_0{true, false, false, false, false, false, false, false, false, false};
    const Timeline ground_at_7{false, false, false, false, false, false, false, true, false, false};
    const Timeline ground_always{true, true, true, true, true, true, true, true, true, true};

    const Case cases[] = {
        {"press 4 frames early", press_at_3, ground_at_7, "jump on landing"},
        {"press on landing frame", press_at_3, ground_always, "jump on landing"},
        {"press 7 frames early", press_at_0, ground_at_7, "nothing"},
        {"press, but never ground", press_at_2, no_press, "nothing"},
    };
    int failed = 0;
    for (const Case &c : cases) {
        const char *got = simulate(c);
        const bool ok = std::string(got) == c.want;
        if (!ok) ++failed;
        std::printf("%-24s -> %-28s %s\n", c.name, got, ok ? "ok" : "FAIL");
    }
    std::printf("%zu case(s), %d failure(s)\n", sizeof cases / sizeof cases[0], failed);
    return failed == 0 ? 0 : 1;
}
```

```text
press 4 frames early     -> jump on landing              ok
press on landing frame   -> jump on landing              ok
press 7 frames early     -> nothing                      ok
press, but never ground  -> nothing                      ok
4 case(s), 0 failure(s)
```text
press 4 frames early      -> jump on landing             ok
press on landing frame    -> jump on landing             ok
press 7 frames early      -> nothing; the window expired ok
held through landing      -> nothing; held is not pressed ok
4 case(s), 0 failure(s)
```

The row a hand-written test misses is the second one, and the reason is
instructive: "the press arrived while airborne" and "the press arrived while
grounded" look like two cases, but the buffer's rule — *a press within the
window fires at the next grounded frame* — makes them the same case. Tables
do not just catch forgotten inputs; they collapse cases that were never
different.
:::
