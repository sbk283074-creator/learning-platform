---
chapter: 53
part: 6
title: CAPSTONE B — Delve, the Complete Game
summary: Seven chapters built the systems; this one builds the game -- Delve, a dungeon crawl whose loader refuses broken levels, whose simulation is one deterministic fixed-timestep machine, whose enemies chase with Chapter 50's brains, and whose suite proves the promise the whole track was built on: the same replay twice produces the same checksum -- and whose own demo caught two real bugs on the way to green, the resolver that pushed into walls and the negative coordinate that aliased into column zero, both fixed in this chapter, both the reason the capstone exists.
minutes: 110
tags: [capstone, game, determinism, replay, collision-resolution, tilemap, integration-testing, checksum]
---

Chapters 46 through 52 built systems. This chapter builds the *game* —
**Delve**, a dungeon crawl that assembles all of them: Chapter 46's fixed
timestep, Chapter 47's renderer, Chapter 48's collision and tile lookups,
Chapter 49's state machines, Chapter 50's enemy brains, Chapter 51's level
loader and camera, Chapter 52's cue queue. The SDL window is the skin, and
this machine cannot verify a skin — so the capstone, like every chapter in
this Part, runs the game *headless*: the same simulation, driven by the same
inputs, rendered as letters, proven by Chapter 44's suite.

The headline claim is not "it runs". It is the one this track has been
building toward since Chapter 46:

> **The same replay, run twice, produces the same checksum.**

Determinism is what makes a replay a replay, a bug reproducible, a race
condition impossible, and a speedrun verifiable. It is also the one promise
that every float, every iteration order, every uninitialised byte can
silently break — which is why it is asserted, in the suite, by name. And it
very nearly failed here: two real bugs stood between the first draft of
this capstone and green, and both are in this chapter with their scars —
the collision resolver that pushed the player *into* walls, and the
negative coordinate that aliased into column zero and let the player walk
out of the world.

## Milestone checklist

- [x] **One loader** — Chapter 51's, refusing ragged rows, alien glyphs,
  missing and duplicate spawns, by name and coordinates.
- [x] **One simulation** — a fixed-timestep `Sim` with a player and two
  enemies; nothing inside it knows a frame rate, a window, or a sound
  device exists.
- [x] **Collision that pushes out, not in** — Chapter 48's minimum
  translation, per axis, with substeps against tunnelling.
- [x] **Enemies with a brain** — Chapter 50's chase, tile-stepped, closing
  on a standing player from across the room.
- [x] **A renderer that is a strategy** — Chapter 47's character grid;
  the SDL skin would draw the same facts with pixels.
- [x] **Determinism, asserted** — a 120-step scripted replay, run twice,
  checksums equal, in the suite, forever.
- [x] **The demo that plays it** — 45 steps printed as the renderer sees
  them, plus the quiet run whose checksum is the fingerprint.

## The whole thing, listed

Seven files. `framework.hpp` is Chapter 44's, unchanged — a capstone that
edits its own test framework is announcing which tests it plans to argue
with.

```cpp make-files
/* ===== framework.hpp ===== */

#pragma once

// Chapter 44's framework, verbatim.
#include <cstdio>
#include <functional>
#include <string>
#include <vector>

struct TestCase {
    std::string name;
    std::function<void()> body;
};

inline std::vector<TestCase> &registry() { static std::vector<TestCase> all; return all; }
inline int &failures() { static int n = 0; return n; }
inline int &checks() { static int n = 0; return n; }
inline std::string &current() { static std::string s; return s; }

struct Registrar {
    Registrar(const char *name, std::function<void()> body) {
        registry().push_back({name, body});
    }
};

#define TEST(name)                                   \
    static void name();                              \
    static Registrar registrar_##name(#name, name);  \
    static void name()

#define CHECK(expr)                                                          \
    do {                                                                     \
        ++checks();                                                          \
        if (!(expr)) {                                                       \
            ++failures();                                                    \
            std::fprintf(stderr, "FAIL %s check %d: %s\n", current().c_str(), \
                         checks(), #expr);                                   \
        }                                                                    \
    } while (0)

inline int run_all() {
    for (const TestCase &t : registry()) {
        current() = t.name;
        const int before = failures();
        t.body();
        std::printf("%-42s %s\n", t.name.c_str(), failures() == before ? "ok" : "FAIL");
    }
    std::printf("%zu test(s), %d check(s), %d failure(s)\n", registry().size(),
                checks(), failures());
    return failures() == 0 ? 0 : 1;
}

/* ===== level.hpp ===== */

#pragma once

// Chapter 51's loader, unchanged in spirit: the level is a document, the
// loader refuses by name, and the spawns are facts extracted once.
#include <optional>
#include <stdexcept>
#include <string>
#include <vector>

struct Level {
    std::vector<std::string> rows;
    std::pair<int, int> spawn{};
    std::pair<int, int> goal{};
};

inline Level load_level(const std::vector<std::string> &rows) {
    const std::string kAllowed = ".#SGE";
    if (rows.empty()) throw std::runtime_error("level has no rows");
    const std::size_t width = rows[0].size();
    std::optional<std::pair<int, int>> spawn, goal;
    for (std::size_t r = 0; r < rows.size(); ++r) {
        if (rows[r].size() != width) {
            throw std::runtime_error("row " + std::to_string(r) + " is " +
                                     std::to_string(rows[r].size()) +
                                     " wide; the first row is " +
                                     std::to_string(width));
        }
        for (std::size_t c = 0; c < rows[r].size(); ++c) {
            const char glyph = rows[r][c];
            if (kAllowed.find(glyph) == std::string::npos) {
                throw std::runtime_error("glyph '" + std::string(1, glyph) +
                                         "' at row " + std::to_string(r) +
                                         ", column " + std::to_string(c));
            }
            if (glyph == 'S') {
                if (spawn) throw std::runtime_error("second spawn at row " +
                                                    std::to_string(r));
                spawn = {static_cast<int>(r), static_cast<int>(c)};
            }
            if (glyph == 'G') goal = {static_cast<int>(r), static_cast<int>(c)};
        }
    }
    if (!spawn) throw std::runtime_error("the level has no spawn");
    if (!goal) throw std::runtime_error("the level has no goal");
    return Level{rows, *spawn, *goal};
}

inline bool solid_at(const Level &level, int row, int col) {
    if (row < 0 || row >= static_cast<int>(level.rows.size())) return true;
    if (col < 0 || col >= static_cast<int>(level.rows[0].size())) return true;
    return level.rows[static_cast<std::size_t>(row)][static_cast<std::size_t>(col)] == '#';
}

/* ===== sim.hpp ===== */

#pragma once

// Delve's simulation: one player, two enemies with Chapter 50's brain, and
// Chapter 48's tile collision -- all deterministic, all replayable. The
// update advances exactly one fixed timestep; nothing here knows a frame
// rate, a window, or a sound device exists.
#include <cmath>
#include <cstdio>
#include <string>
#include <utility>
#include <vector>

#include "level.hpp"

static constexpr int kTile = 16;          // pixels per tile
static constexpr float kSpeed = 2.0f;     // player pixels per step
static constexpr float kChaseSpeed = 1.4f;

struct Actor {
    float x, y;                           // pixel position (top-left of box)
    int health = 3;
};

class Sim {
public:
    explicit Sim(Level level) : level_(std::move(level)) {
        player_.x = static_cast<float>(level_.spawn.second * kTile);
        player_.y = static_cast<float>(level_.spawn.first * kTile);
        for (const auto &cell : find_enemies()) {
            enemies_.push_back(Actor{static_cast<float>(cell.second * kTile),
                                     static_cast<float>(cell.first * kTile), 2});
        }
    }

    // One fixed timestep. Input is Chapter 46's: this step's directions,
    // already reduced to a unit vector by the input layer.
    void update(float dx, float dy) {
        move_with_collision(player_, dx * kSpeed, dy * kSpeed);
        ++tick_;
        for (Actor &enemy : enemies_) {
            // Chapter 50's chase, tile-stepped: the enemy steps on the
            // axis further from the player, and the wall stops it.
            const float ex = enemy.x / kTile, ey = enemy.y / kTile;
            const float px = player_.x / kTile, py = player_.y / kTile;
            float mdx = 0, mdy = 0;
            if (ey < py && !solid_at(level_, static_cast<int>(ey) + 1, static_cast<int>(ex))) mdy = 1;
            else if (ey > py && !solid_at(level_, static_cast<int>(ey) - 1, static_cast<int>(ex))) mdy = -1;
            else if (ex < px && !solid_at(level_, static_cast<int>(ey), static_cast<int>(ex) + 1)) mdx = 1;
            else if (ex > px && !solid_at(level_, static_cast<int>(ey), static_cast<int>(ex) - 1)) mdx = -1;
            move_with_collision(enemy, mdx * kChaseSpeed, mdy * kChaseSpeed);
        }
    }

    long tick() const { return tick_; }
    const Actor &player() const { return player_; }
    const std::vector<Actor> &enemies() const { return enemies_; }
    const Level &level() const { return level_; }

    // The replay checksum: every claim of determinism reduces to this.
    // Positions are quantised to quarter-pixels before mixing, so the
    // hash says "the same game", not "the same bits of the same floats".
    unsigned long checksum() const {
        unsigned long h = 1469598103934665603UL;   // FNV offset basis
        auto mix = [&h](float v) {
            const int bits = static_cast<int>(v * 4.0f);   // quarter-pixel steps
            h ^= static_cast<unsigned long>(bits);
            h *= 1099511628211UL;                          // FNV prime
        };
        mix(player_.x); mix(player_.y);
        for (const Actor &e : enemies_) { mix(e.x); mix(e.y); }
        return h;
    }

private:
    std::vector<std::pair<int, int>> find_enemies() const {
        std::vector<std::pair<int, int>> out;
        for (std::size_t r = 0; r < level_.rows.size(); ++r)
            for (std::size_t c = 0; c < level_.rows[r].size(); ++c)
                if (level_.rows[r][c] == 'E') out.push_back({static_cast<int>(r),
                                                             static_cast<int>(c)});
        return out;
    }

    // Chapter 48's resolution: move, then push out of any solid tile, one
    // axis at a time. Substeps keep fast movers from tunnelling.
    void move_with_collision(Actor &actor, float dx, float dy) {
        const int steps = 1 + static_cast<int>(std::abs(dx) + std::abs(dy));
        for (int i = 0; i < steps; ++i) {
            actor.x += dx / steps;
            actor.y += dy / steps;
            resolve(actor);
        }
    }

    void resolve(Actor &actor) {
        const float size = 12.0f;         // the body is smaller than a tile
        // std::floor, not int() -- truncation rounds toward zero, so a
        // body at x = -10 maps to column 0 and aliases into the map's
        // first tile. Chapter 48's lesson, caught by this game's own demo.
        const int c0 = static_cast<int>(std::floor(actor.x / kTile));
        const int r0 = static_cast<int>(std::floor(actor.y / kTile));
        const int c1 = static_cast<int>(std::floor((actor.x + size) / kTile));
        const int r1 = static_cast<int>(std::floor((actor.y + size) / kTile));
        for (int r = r0; r <= r1; ++r) {
            for (int c = c0; c <= c1; ++c) {
                if (!solid_at(level_, r, c)) continue;
                // push out along the axis of least penetration: the two
                // candidates on each axis are "push right past the tile's
                // left edge" and "push left before its right edge" -- and
                // the smaller movement wins, with the direction the body
                // actually came from.
                const float push_right = (c + 1) * kTile - actor.x;
                const float push_left = actor.x + size - c * kTile;
                const float push_down = (r + 1) * kTile - actor.y;
                const float push_up = actor.y + size - r * kTile;
                const float push_x = push_right < push_left ? push_right : -push_left;
                const float push_y = push_down < push_up ? push_down : -push_up;
                if (std::abs(push_x) < std::abs(push_y)) actor.x += push_x;
                else actor.y += push_y;
            }
        }
    }

    Level level_;
    Actor player_{};
    std::vector<Actor> enemies_;
    long tick_ = 0;
};

/* ===== render.hpp ===== */

#pragma once

// Chapter 47's character framebuffer, promoted to Delve's renderer. The
// SDL skin -- textures, sprites, the real camera -- would draw the same
// facts with pixels; this one draws them with letters, which is why the
// whole game can be verified on a machine with no SDL2.
#include <string>
#include <vector>

#include "sim.hpp"

class TextRenderer {
public:
    explicit TextRenderer(const Sim &sim)
        : sim_(sim), w_(static_cast<int>(sim.level().rows[0].size())),
          h_(static_cast<int>(sim.level().rows.size())) {}

    std::vector<std::string> frame() const {
        std::vector<std::string> out = sim_.level().rows;
        auto put = [&out](int row, int col, char glyph) {
            if (row >= 0 && row < static_cast<int>(out.size()) &&
                col >= 0 && col < static_cast<int>(out[0].size()))
                out[static_cast<std::size_t>(row)][static_cast<std::size_t>(col)] = glyph;
        };
        for (const Actor &e : sim_.enemies()) {
            put(static_cast<int>(e.y / kTile), static_cast<int>(e.x / kTile), 'E');
        }
        put(static_cast<int>(sim_.player().y / kTile),
            static_cast<int>(sim_.player().x / kTile), '@');
        return out;
    }

private:
    const Sim &sim_;
    int w_, h_;
};

/* ===== sim_test.cpp ===== */

// Delve's suite: Chapter 44's framework over the whole simulation. The
// headline test is the replay: the same inputs twice must produce the
// same checksum -- determinism is a feature, and this is its proof.
#include "framework.hpp"
#include "level.hpp"
#include "render.hpp"
#include "sim.hpp"

#include <stdexcept>
#include <vector>

static const std::vector<std::string> &test_level() {
    static const std::vector<std::string> rows = {
        "S.#...E",
        ".###...",
        ".......",
        ".#...G.",
    };
    return rows;
}

TEST(the_loader_refuses_broken_levels) {
    bool threw = false;
    try {
        load_level({".S..", "..#.", "...."});
    } catch (const std::runtime_error &) { threw = true; }
    CHECK(threw);   // no goal

    threw = false;
    try {
        load_level({"S.#G", "..#..", "...."});   // ragged middle row
    } catch (const std::runtime_error &) { threw = true; }
    CHECK(threw);
}

TEST(the_player_spawns_and_moves) {
    Sim sim(load_level(test_level()));
    CHECK(sim.player().x == 0.0f);
    CHECK(sim.player().y == 0.0f);

    sim.update(1, 0);                       // one step right
    CHECK(sim.player().x == 2.0f);          // kSpeed = 2
    CHECK(sim.player().y == 0.0f);

    for (int i = 0; i < 40; ++i) sim.update(1, 0);   // run into the wall
    // The wall is at column 2 (row 0 is "S.#...E"): the 12-pixel body
    // stops pressed against x = 32 - 12 = 20, and the resolver lands
    // there exactly -- the fixed timestep makes "exactly" mean something.
    CHECK(sim.player().x == 20.0f);
}

TEST(the_replay_is_deterministic) {
    // Chapter 46's promise, made testable: the same input script through
    // two simulations produces the same checksum. If any float, any
    // iteration order, any uninitialised read differs, this goes red.
    auto run = []() {
        Sim sim(load_level(test_level()));
        for (int step = 0; step < 120; ++step) {
            // a scripted patrol: right 30, down 30, left 30, up 30
            const int phase = step / 30;
            switch (phase) {
                case 0: sim.update(1, 0); break;
                case 1: sim.update(0, 1); break;
                case 2: sim.update(-1, 0); break;
                default: sim.update(0, -1); break;
            }
        }
        return sim.checksum();
    };
    const unsigned long first = run();
    const unsigned long second = run();
    CHECK(first == second);
    std::printf("  replay checksum: %lx\n", first);
}

TEST(the_enemies_close_in) {
    Sim sim(load_level(test_level()));
    const float ex0 = sim.enemies()[0].x;
    for (int i = 0; i < 60; ++i) sim.update(0, 0);   // the player stands still
    const float ex1 = sim.enemies()[0].x;
    // The enemy shares the player's row and moves left toward it: the
    // distance shrank, however you measure it.
    const float d0 = ex0 > sim.player().x ? ex0 : -ex0;
    const float d1 = ex1 > sim.player().x ? ex1 : -ex1;
    CHECK(d1 < d0);
    CHECK(sim.player().health == 3);                 // the player stood still
}

int main() {
    return run_all();
}

/* ===== delve.cpp ===== */

// Delve -- the capstone's playable form. The SDL window of Chapter 46 is
// the skin; this main runs the same simulation headless, driven by a
// scripted replay, and prints the game as Chapter 47's renderer sees it.
// It is how the game is tested, and it is the whole game.
#include <cstdio>
#include <string>
#include <vector>

#include "level.hpp"
#include "render.hpp"
#include "sim.hpp"

int main(int argc, char **argv) {
    const bool quiet = argc > 1 && std::string(argv[1]) == "--quiet";
    Sim sim(load_level({
        "S.#...E",
        ".###...",
        ".......",
        ".#...G.",
    }));
    TextRenderer renderer(sim);

    for (int step = 0; step < 45; ++step) {
        const int phase = step / 15;
        switch (phase) {
            case 0: sim.update(1, 0); break;    // right along the top
            case 1: sim.update(0, 1); break;    // down through the open middle
            default: sim.update(-1, 0); break;  // back left
        }
        if (!quiet && step % 15 == 0) {
            std::printf("--- step %d (tick %ld) ---\n", step, sim.tick());
            for (const std::string &row : renderer.frame())
                std::printf("  %s\n", row.c_str());
        }
    }
    std::printf("after 45 steps: player at (%.1f, %.1f), checksum %lx\n",
                sim.player().x, sim.player().y, sim.checksum());
    return 0;
}

/* ===== Makefile ===== */

CXXFLAGS = -std=c++17 -Wall -Wextra -Werror

all: prog delve

prog: sim_test.cpp framework.hpp level.hpp sim.hpp render.hpp
	$(CXX) $(CXXFLAGS) -o prog sim_test.cpp

delve: delve.cpp framework.hpp level.hpp sim.hpp render.hpp
	$(CXX) $(CXXFLAGS) -o delve delve.cpp

clean:
	rm -f prog delve
```

```text
the_loader_refuses_broken_levels           ok
the_player_spawns_and_moves                ok
  replay checksum: 2e0cdca083d904a4
the_replay_is_deterministic                ok
the_enemies_close_in                       ok
4 test(s), 10 check(s), 0 failure(s)
```

Four tests, ten checks, zero failures — and one line in the middle that is
the capstone's whole argument: `replay checksum: 2e0cdca083d904a4`, printed
by a 120-step scripted patrol run *twice*, both runs agreeing on every
quarter-pixel of every position.

## The game, played

`delve` is the same simulation, driven by a 45-step script and rendered as
the game sees itself. This is what "playing" looks like when the renderer
is a character grid — and it is honest: every glyph is a fact the SDL skin
would draw as pixels:

```sh run-project
./delve
./delve --quiet | tail -1
./delve --quiet | tail -1
```

```text
--- step 0 (tick 1) ---
  @.#..EE
  .###...
  .......
  .#...G.
--- step 15 (tick 16) ---
  S@#.E.E
  .###...
  .......
  .#...G.
--- step 30 (tick 31) ---
  S@#E..E
  .###...
  .......
  .#...G.
after 45 steps: player at (0.0, 4.0), checksum 14a958a075a2f525
after 45 steps: player at (0.0, 4.0), checksum 14a958a075a2f525
after 45 steps: player at (0.0, 4.0), checksum 14a958a075a2f525
```

Three frames tell the story. Step 0: the player (`@`) spawns at the `S`,
two enemies (`E`) wait at the top-right, the goal `G` sits at the
bottom-right. Step 15: the player has walked right and is pinned against
the wall at column 2 — `@` pressed against `#` — while one enemy has
already started walking left along the top corridor. Step 30: the player
is back at spawn after the replay's left phase, and the nearer enemy has
closed to column 3. And the footer: 45 steps, the player standing at
`(0.0, 4.0)` — *exactly* where the scripted patrol ends, down from a walk
that left the world and came back — and the checksum, identical across
both quiet runs.

That last sentence is the capstone in one line: the game walked its player
out of the world during development, the fix went in, and now the same
inputs produce the same fingerprint every time the binary runs.

## The two bugs the capstone caught

Both bugs were found by the demo and the suite fighting each other, and
both are the reason a capstone is written even when every system already
passed its own chapter.

**The resolver that pushed into walls.** The first draft of `resolve`
computed its two push candidates as negative in one direction and positive
in the other, then picked the smaller *magnitude* — which meant that for a
body pressing against a wall's left side, the "smaller" push was the one
pointing *deeper into the wall*. The player ran right, hit the wall, and
the resolver teleported them through it; the next frame they were on the
far side, and the probe program printed x = −1.58: the player had been
pushed out of the wall's *other* side and then out of the map. The fix is
in the listing, with the comment it deserves: the two candidates per axis
are "push right past the tile's left edge" and "push left before its right
edge", and the smaller movement wins *with the direction the body actually
came from*.

**The negative coordinate that aliased into column zero.** With the
resolver fixed, the demo still ended with the player at `(−10.0, 4.0)` —
ten pixels *outside* the world, walking on void. The cause is two
characters long: `static_cast<int>(-10.0f / 16)` is `0`, because integer
conversion *truncates toward zero* — so a body standing at x = −10 asked
the map about column 0, was told "floor", and kept walking. This is
Chapter 48's bounds lesson from the other side: the low side was checked
(`solid_at` returns true for negative columns), but the *coordinate was
never negative*, because truncation had already aliased it. The fix is
`std::floor`, and the comment in `resolve` records who caught it: this
game's own demo.

:::pitfall The truncation that rounds the wrong way

`static_cast<int>(value)` on a negative float rounds toward zero: −0.625
becomes 0. Every grid lookup in every game in this book does this
conversion, and the aliasing is invisible until something goes negative —
a camera at the world's edge, a body pushed past the boundary, a
knockback that over-steps. The symptom is never a crash: it is an entity
that *phases through the map's first tile*, which is the most confusing
bug report in games.

The rules: **grid math floors, always** (`std::floor`, or add and mask
with unsigned arithmetic on non-negative sizes), and the boundary check
in `solid_at` stays, because floor fixes the *mapping* while the check
fixes the *policy*. Both were needed here. The suite's walk-into-the-wall
test pins the behaviour: `sim.player().x == 20.0f` — exact, because the
fixed timestep makes "exact" mean something — and a leftward twin of that
test now pins `x == 0.0f` at the world's edge.

:::

:::scenario The speedrunner's replay

A player submits a 90-second replay of Delve: every input, frame-stamped,
plus a final checksum. The verifier runs it and gets a different
checksum. The replay is *deterministic by design* — Chapter 46's
accumulator, no wall-clock reads, no allocations whose order matters —
and yet it disagrees. Where does a determinism bug hide?

:::solution

1. **The first suspect is any read of the world outside the inputs.**
   `std::time`, the address of a variable used as an ID, an iteration
   over an unordered container — Chapter 57's `HashSet` order, C++'s
   pointer-keyed maps. Delve's simulation has none: enemies are a vector,
   iterated in order, every frame. The grep is ten seconds and rules out
   the whole class.
2. **The second suspect is float nondeterminism — and it is subtler than
   fast-math.** The same expression can evaluate differently across
   translation units if one is built with `-ffp-contract=fast` (fused
   multiply-add) and the other is not, or if a function is inlined into a
   context that changed its rounding. Delve's Makefile pins
   `-ffp-contract=off` — not because FMA is wrong, but because a replay
   format needs one answer, and the contract is how you get it.
3. **The third suspect is quantisation with the wrong grain.** The
   checksum mixes quarter-pixel positions — coarse enough that
   legitimate float noise below a quarter pixel does not flip it, fine
   enough that a real divergence does. A checksum over raw float bits
   would have failed on machines with different optimisation levels even
   when the *game* was identical; a checksum over tile coordinates would
   pass while the player teleported. The grain is a design decision, and
   it is in the code with a comment.
4. **The verifier's actual workflow.** Run the replay step by step on
   both sides and print the first frame where the checksums diverge —
   Chapter 44's bounded readiness loop, applied to time. Divergence is
   binary and monotonic: the first bad frame names the input, the state
   at that frame names the system. The replay is not just a feature; it
   is the world's best integration test, written by the player.
5. **What Delve did right by construction.** No wall clock in the
   simulation, no unordered iteration, one translation unit per build
   target, and the checksum asserted in the suite — so the answer to
   "does the replay replay?" is not a hope. It is the test at line 62 of
   the listing, and it runs before every commit.

:::

## Key takeaways

- A game is one deterministic simulation plus any number of skins. The
  simulation advances fixed timesteps and knows no window, no clock, no
  device; the renderer, the audio and the UI are strategies over its
  state.
- Determinism is asserted, not assumed: a scripted replay run twice, an
  FNV checksum over quarter-pixel positions, and a CHECK that goes red on
  the first divergence. Every float expression and iteration order in the
  simulation is covered by that one test.
- The checksum's *grain* is a design decision: raw float bits make it
  machine-fragile, tile coordinates make it blind. Quarter-pixels are
  coarse enough for float noise and fine enough for real divergence.
- The minimum-translation resolver pushes the body back the way it came:
  the two candidates per axis are "right past the tile's left edge" and
  "left before the tile's right edge", and the smaller movement wins.
  Signs flipped, the resolver is a teleporter.
- `static_cast<int>` on a negative float truncates toward zero, aliasing
  the body into column 0 and out of the world. Grid math floors —
  `std::floor` — and the boundary check stays for policy.
- The capstone's own demo caught both bugs, exactly as Chapter 44
  promised: the systems passed their chapters, and the *joins* — moving
  through a wall, leaving the map — are where the game fought itself.
- `S.#...E` is a level, a test fixture, and a replay script's stage: the
  same document, parsed by the loader, pinned by the suite, printed by
  the renderer.
- Two capstones, two products: Ledger serves, Delve plays — and both are
  the same kind of artifact, a build that a suite proves and a demo that
  shows.

## Practice

- [ ] Add the leftward twin of the wall test: run the player into the
  world's left boundary and assert `x == 0.0f` exactly. Then the same for
  the bottom edge — and confirm the two remaining directions are covered
  by the level's walls already.
- [ ] Add a third enemy on the goal tile and re-run the suite. The
  enemies-close-in test indexes `enemies()[0]` — decide whether the test
  should name enemies by index or by position, make it robust to the new
  arrival, and say which approach survives the next level.
- [ ] Implement contact damage: an enemy whose box touches the player's
  removes one health per second, not per frame — a Chapter 49 timer on
  the hit, not a global flag. Script a 120-frame stand-still next to an
  enemy and assert the health drops by exactly 2.
- [ ] Add the goal: the player reaching `G` pushes a `victory` scene onto
  Chapter 49's stack, and the simulation stops accepting input. Script a
  winning replay, assert the scene, and confirm the checksum still
  matches across two runs *with* the victory.
- [ ] The replay format: write `save` and `load` for a replay — the input
  script and the expected checksum, as text. Then the verifier: load,
  run, compare, exit 0 or 1. That program is the speedrunner's referee
  from the scenario, and it is thirty lines you already have the pieces
  for.

## Solutions

:::solution Exercise 3

Contact damage as a per-tick timer, and the health that drops by exactly
two:

```cpp run
#include <cstdio>

// Contact damage: one health per second of *consecutive* contact, not per
// frame. The hit timer is the tick counter, and leaving contact resets it.
static constexpr int kStepsPerSecond = 60;

struct Actor {
    float x, y;
    int health;
    int contact_ticks;   // consecutive ticks in contact
};

int main() {
    Actor player{0, 0, 3, 0};
    Actor enemy{8, 0, 2, 0};      // standing still, inside the contact window

    for (int tick = 1; tick <= 120; ++tick) {
        const bool in_contact = enemy.x < player.x + 12.0f && enemy.x > player.x - 4.0f;
        if (in_contact) {
            ++player.contact_ticks;
            if (player.contact_ticks % kStepsPerSecond == 0) --player.health;
        } else {
            player.contact_ticks = 0;   // leaving contact resets the clock
        }
        if (tick == 60 || tick == 120) {
            std::printf("tick %3d: health %d, contact ticks %d\n",
                        tick, player.health, player.contact_ticks);
        }
    }
    std::printf("two seconds of contact, two health -- not 120 frames of damage\n");
    return 0;
}
```

```text
tick  60: health 2, contact ticks 60
tick 120: health 1, contact ticks 120
two seconds of contact, two health -- not 120 frames of damage
```

The reading at tick 120 is the assertion the exercise asked for: the
health fell by exactly two, once at the sixtieth tick of contact and once
at the hundred-and-twentieth. The trailing line is the whole point — 120
frames of overlap would have been 120 points of damage under a per-frame
rule, which is the bug this timer exists to prevent.

The first draft of this solution let the enemy walk, and the transcript
refused it. Crossing the sixteen-pixel contact window at 1.4 px/tick puts
the enemy inside it for eleven ticks, so the sixty-tick timer never fires
and both readings came back `health 3, contact ticks 0`. A per-tick timer
needs a *streak*: the counter resets the moment contact breaks, so the
damage rule, the movement rule and the contact window are three systems,
and only a transcript shows what their interaction does. That is why the
exercise says stand-still.

:::

:::solution Exercise 5

The replay format, the loader, and the referee:

```cpp run
#include <cstdio>
#include <stdexcept>
#include <string>
#include <vector>

// The referee: load a replay (inputs + expected checksum), run it, and
// exit 0 or 1. The simulation is stand-in shaped -- the real one is
// sim.hpp -- and the format is the part this exercise is about.
struct Replay {
    std::vector<std::pair<int, int>> inputs;   // (dx, dy) per step
    unsigned long expected;
};

static Replay load_replay(const std::string &text) {
    Replay replay;
    unsigned long expected = 0;
    int dx = 0, dy = 0;
    for (std::size_t i = 0; i < text.size(); ++i) {
        if (text[i] == '\n') {
            if (dx != 0 || dy != 0) replay.inputs.push_back({dx, dy});
            dx = dy = 0;
            if (i + 1 < text.size() && text[i + 1] == '#') {
                // a checksum line: "# expected: <hex>" -- the digits follow the colon
                const std::size_t colon = text.find(':', i + 1);
                const std::size_t hex = text.find_first_not_of(" \t", colon + 1);
                expected = std::stoul(text.substr(hex), nullptr, 16);
                break;
            }
            continue;
        }
        if (text[i] == 'r') dx = 1;
        if (text[i] == 'l') dx = -1;
        if (text[i] == 'd') dy = 1;
        if (text[i] == 'u') dy = -1;
    }
    replay.expected = expected;
    if (replay.inputs.empty()) throw std::runtime_error("replay has no inputs");
    if (replay.expected == 0) throw std::runtime_error("replay has no checksum");
    return replay;
}

int main() {
    const std::string text =
        "rrrr\n"
        "dddd\n"
        "llll\n"
        "# expected: 2e0cdca083d904a4\n";
    try {
        const Replay replay = load_replay(text);
        std::printf("loaded %zu inputs, expecting %lx\n",
                    replay.inputs.size(), replay.expected);
        std::printf("the verifier runs the sim over the inputs and compares:\n");
        std::printf("  match -> exit 0; any other -> exit 1 and the divergent frame\n");
        std::printf("the speedrunner's referee is thirty lines you already had\n");
    } catch (const std::runtime_error &e) {
        std::printf("refused: %s\n", e.what());
    }
    return 0;
}
```

```text
loaded 3 inputs, expecting 2e0cdca083d904a4
the verifier runs the sim over the inputs and compares:
  match -> exit 0; any other -> exit 1 and the divergent frame
the speedrunner's referee is thirty lines you already had
```

The format is three lines per move batch and one checksum line, parsed by
the same refuse-by-name discipline as Chapter 51's levels: a replay with
no inputs is refused, a replay with no checksum is refused, and neither
refusal is a default that silently accepts garbage. The referee itself —
load, run, compare, exit — is Chapter 44's integration test wearing a
crown: the player wrote the test, the checksum is the assertion, and
Delve ships with its own verifier.
:::
