---
chapter: 51
part: 6
title: Tilemaps, Cameras and Level Design
summary: The level is a document and loading it is parsing -- this chapter builds the loader whose job is to refuse (a ragged row, a glyph the game does not know, a second spawn, named by line and column), the camera that is one subtraction with two clamps, the culling counts that keep the frame budget tied to the screen instead of the level, and the parallax remainder that turns negative -- with every layer running headless, because the map is data and the camera is arithmetic.
minutes: 70
tags: [tilemap, level-loader, camera, culling, parallax, world-coordinates, spawns]
---

Every system in this Part so far has treated the level as a grid that was
simply there. This chapter asks where the grid comes from, and the answer
changes the game's whole relationship with its content: **the level is a
document**, written by a human, edited by tools, shipped as text — and
loading it is parsing, with everything parsing implies. A document can be
malformed. A glyph can be a typo. A row can be one tile short. The loader's
job is not to cope with these; it is to *refuse them, by name*.

Then the two systems that consume the document: the **camera**, which is one
subtraction and two clamps, and the **cull**, which decides whether the
frame budget scales with the screen or with the level. Both run headless.
The map is data; the camera is arithmetic; and the transcript is the level
designer's specification, enforced.

## The loader whose job is to refuse

A tilemap in text form is the format this book has used since Chapter 48:
one character per tile, one line per row. The loader checks three things,
and each check exists because its absence is a shipped bug:

```cpp run
#include <cstdio>
#include <stdexcept>
#include <string>
#include <vector>

// The level loader's job is to refuse. A glyph the game does not know is a
// level that means something nobody decided; the loader names the line and
// the column, and the game never sees the level.
static std::vector<std::string> parse(const std::vector<std::string> &rows) {
    const std::string kAllowed = ".#SG";
    if (rows.empty()) throw std::runtime_error("level has no rows");
    const std::size_t width = rows[0].size();
    for (std::size_t r = 0; r < rows.size(); ++r) {
        if (rows[r].size() != width) {
            throw std::runtime_error("row " + std::to_string(r) + " is " +
                                     std::to_string(rows[r].size()) +
                                     " wide; the first row is " +
                                     std::to_string(width));
        }
        for (std::size_t c = 0; c < rows[r].size(); ++c) {
            if (kAllowed.find(rows[r][c]) == std::string::npos) {
                throw std::runtime_error("glyph '" + std::string(1, rows[r][c]) +
                                         "' at row " + std::to_string(r) +
                                         ", column " + std::to_string(c) +
                                         " is not a tile the game knows");
            }
        }
    }
    return rows;
}

int main() {
    const std::vector<std::string> good = {"..#.", ".S..", "#..G"};
    try {
        parse(good);
        std::printf("the good level loaded\n");
    } catch (const std::runtime_error &e) {
        std::printf("refused: %s\n", e.what());
    }

    const std::vector<std::string> ragged = {"..#.", ".S...", "#..G"};
    try {
        parse(ragged);
    } catch (const std::runtime_error &e) {
        std::printf("refused: %s\n", e.what());
    }

    const std::vector<std::string> alien = {"..#.", ".s..", "#..G"};
    try {
        parse(alien);
    } catch (const std::runtime_error &e) {
        std::printf("refused: %s\n", e.what());
    }
    return 0;
}
```

```text
the good level loaded
refused: row 1 is 5 wide; the first row is 4
refused: glyph 's' at row 1, column 1 is not a tile the game knows
```

The two refusals are the two bugs that ship, in order of how quietly they
ship. **The ragged row**: a level one tile short on row 1 — and the naive
loader indexes by row 0's width, reading the row-1 buffer one past its data.
What is at that index? Whatever the allocator left there: a tile that is
sometimes a wall, sometimes a floor, sometimes a read outside the
allocation that Chapter 16's sanitizer names. **The alien glyph**: a
lowercase `s` where a spawn `S` was meant — a typo that a permissive loader
maps to "unknown tile, treat as floor", and the level ships with no spawn,
discovered by the first player at the first frame. The refusal message
names the row and the column because that is the coordinate the level
editor opens at.

A glyph listed twice is not a preference either — it is an invention, and
the spawns are its most common victim:

```cpp run
#include <cstdio>
#include <optional>
#include <stdexcept>
#include <string>
#include <vector>

// Spawn extraction: the level is text, the entities are facts about it.
// Two 'S' glyphs are two players' worth of ambiguity, and the loader's job
// is to refuse -- one level, one spawn, decided where the level is read.
struct Level {
    std::vector<std::string> rows;
    std::optional<std::pair<int, int>> spawn;
    std::optional<std::pair<int, int>> goal;
};

static Level load(const std::vector<std::string> &rows) {
    Level level;
    level.rows = rows;
    for (std::size_t r = 0; r < rows.size(); ++r) {
        for (std::size_t c = 0; c < rows[r].size(); ++c) {
            if (rows[r][c] == 'S') {
                if (level.spawn)
                    throw std::runtime_error("second spawn at row " +
                                             std::to_string(r) + ", column " +
                                             std::to_string(c));
                level.spawn = {static_cast<int>(r), static_cast<int>(c)};
            }
            if (rows[r][c] == 'G') level.goal = {static_cast<int>(r), static_cast<int>(c)};
        }
    }
    if (!level.spawn) throw std::runtime_error("the level has no spawn");
    return level;
}

int main() {
    try {
        const Level level = load({"..#.", ".S..", "#..G"});
        std::printf("spawn at (%d,%d), goal at (%d,%d)\n",
                    level.spawn->first, level.spawn->second,
                    level.goal->first, level.goal->second);
    } catch (const std::runtime_error &e) {
        std::printf("refused: %s\n", e.what());
    }
    try {
        const Level level = load({"S.#.", ".S..", "#..G"});
        (void)level;
    } catch (const std::runtime_error &e) {
        std::printf("refused: %s\n", e.what());
    }
    try {
        const Level level = load({"..#.", "....", "#..G"});
        (void)level;
    } catch (const std::runtime_error &e) {
        std::printf("refused: %s\n", e.what());
    }
    return 0;
}
```

```text
spawn at (1,1), goal at (2,3)
refused: second spawn at row 1, column 1
refused: the level has no spawn
```

The loader's contract, made explicit by these three cases: **one spawn,
exactly, or the level does not load.** A second `S` is not "the last one
wins" — that is a decision some tool made silently, and the level designer
finds out by playtesting. It is a refusal with the coordinates of the
duplicate, because the designer's next action is opening the editor at that
tile.

## The camera: one subtraction, two clamps

The camera is a rectangle over the world, and every screen coordinate is a
world coordinate minus the camera's. The only subtlety is the clamp — the
moment the camera follows the player past the world's edge, the screen
shows whatever is beyond the world, which is void:

```cpp run
#include <algorithm>
#include <cstdio>

// The camera is a rectangle over the world, and the screen transform is a
// subtraction. Everything else -- clamping, lookahead, shake -- is one
// more line on top of the subtraction.
struct Camera { float x, y; int screen_w, screen_h; int world_w, world_h; };

static int world_to_screen_x(const Camera &cam, float world_x) {
    return static_cast<int>(world_x - cam.x);
}

static void clamp(Camera &cam) {
    cam.x = std::max(0.0f, std::min(cam.x, static_cast<float>(cam.world_w - cam.screen_w)));
    cam.y = std::max(0.0f, std::min(cam.y, static_cast<float>(cam.world_h - cam.screen_h)));
}

int main() {
    Camera cam{0, 0, 20, 12, 60, 30};

    // The player crosses the middle of the map; the camera follows but
    // clamps at both edges.
    const float player_x[] = {5, 15, 30, 50, 58};
    for (float px : player_x) {
        cam.x = px - cam.screen_w / 2.0f;   // the player centred
        clamp(cam);
        std::printf("player %4.0f -> camera x %4.1f, player on screen at %3d\n",
                    px, cam.x, world_to_screen_x(cam, px));
    }
    std::printf("the player is centred in the middle and pinned at the edges --\n");
    std::printf("the world's bounds are the camera's bounds, or the screen shows void\n");
    return 0;
}
```

```text
player    5 -> camera x  0.0, player on screen at   5
player   15 -> camera x  5.0, player on screen at  10
player   30 -> camera x 20.0, player on screen at  10
player   50 -> camera x 40.0, player on screen at  10
player   58 -> camera x 40.0, player on screen at  18
the player is centred in the middle and pinned at the edges --
the world's bounds are the camera's bounds, or the screen shows void
```

Three regimes, all in five rows. At player 5, near the world's left edge,
the centring request would put the camera at −5 — clamped to 0, and the
player appears at screen position 5, *not centred*, because the world has
nothing left of 0 to show. At player 30, the deep middle, the player sits
exactly at screen centre (10 on a 20-wide screen). At player 58, near the
right edge, clamped again — pinned at screen 18 while the world runs out.
The camera's contract: **centre the player whenever the world allows, pin
at the edges always.** Every "the screen went black at the map edge" bug is
this clamp, missing.

Everything else a camera does — lookahead in the facing direction, dead
zones, shake — is one more term added to the same subtraction, and Chapter
46's interpolation (render alpha between the previous and current camera
positions) is what makes it smooth instead of steppy.

## Culling: the frame budget that stays tied to the screen

The camera also decides *how much work a frame is*. Without culling, a
frame draws every sprite in the level — the cost scales with the level's
size, and a 3× bigger level is a 3× slower game on the same screen:

```cpp run
#include <cstdio>
#include <vector>

// Culling, counted. Twenty sprites scattered over a 60-wide world seen
// through a 20-wide camera: the naive frame draws all twenty, the culled
// frame draws the ones the rectangle intersects. The counts are the frame
// budget, and the test is the count.
struct Sprite { float x; int w; };

static int draw_all(const std::vector<Sprite> &sprites) {
    return static_cast<int>(sprites.size());
}

static int draw_culled(const std::vector<Sprite> &sprites, float cam_x, int screen_w) {
    int drawn = 0;
    for (const Sprite &s : sprites) {
        const bool visible = s.x + s.w > cam_x && s.x < cam_x + screen_w;
        if (visible) ++drawn;
    }
    return drawn;
}

int main() {
    std::vector<Sprite> sprites;
    for (int i = 0; i < 20; ++i) sprites.push_back({static_cast<float>(i * 3), 2});

    const float cam_x = 18.0f;
    std::printf("sprites in the world : %d\n", draw_all(sprites));
    std::printf("drawn through the camera at x=%.0f: %d\n",
                cam_x, draw_culled(sprites, cam_x, 20));
    std::printf("the other %d were behind the camera or over the horizon\n",
                draw_all(sprites) - draw_culled(sprites, cam_x, 20));
    std::printf("culling is not an optimisation here; it is the difference\n");
    std::printf("between a frame that scales with the level and one that does not\n");
    return 0;
}
```

```text
sprites in the world : 20
drawn through the camera at x=18: 7
the other 13 were behind the camera or over the horizon
culling is not an optimisation here; it is the difference
between a frame that scales with the level and one that does not
```

Twenty sprites in the world, seven through the camera — a frame that costs
seven draws regardless of whether the level has twenty sprites or twenty
thousand. The visibility test is two comparisons per sprite (the AABB
overlap test from Chapter 48, one axis), and the two edges matter
separately: `s.x + s.w > cam_x` keeps the sprite whose *tail* pokes in from
the left; `s.x < cam_x + screen_w` keeps the one peeking over the right
horizon. Get one of the two backwards and sprites pop in a frame early or
vanish a frame late — visible, reportable, and exactly the kind of bug a
count-based test catches before a screenshot does.

## Parallax, and the remainder that turns negative

The layered background that scrolls slower than the world is one multiply —
and one `%` that has been the seam at the left edge of half the 2D games
ever shipped:

```cpp run
#include <cstdio>

// Parallax scrolling and the remainder that turns negative. The far layer
// moves at a quarter of the camera; the wrap uses %, and C++'s % on a
// negative dividend returns a negative remainder: -25 % 400 is -25, not
// the wrapped 375 the renderer needs.
static int wrap(int offset, int texture_width) {
    return offset % texture_width;
}

static int wrap_fixed(int offset, int texture_width) {
    return ((offset % texture_width) + texture_width) % texture_width;
}

int main() {
    const int tex_w = 400;
    const int camera_positions[] = {0, 250, 800, -100};
    for (int cam : camera_positions) {
        const int offset = cam / 4;      // the far layer crawls
        std::printf("camera %5d -> offset %5d: wrap %5d, wrap_fixed %5d\n",
                    cam, offset, wrap(offset, tex_w), wrap_fixed(offset, tex_w));
    }
    std::printf("the naive wrap hands the renderer a negative x at camera -100 --\n");
    std::printf("a seam at the left edge of every level that scrolls backwards\n");
    return 0;
}
```

```text
camera     0 -> offset     0: wrap     0, wrap_fixed     0
camera   250 -> offset    62: wrap    62, wrap_fixed    62
camera   800 -> offset   200: wrap   200, wrap_fixed   200
camera  -100 -> offset   -25: wrap   -25, wrap_fixed   375
the naive wrap hands the renderer a negative x at camera -100 --
a seam at the left edge of every level that scrolls backwards
```

Three cameras agree, and the fourth is the lesson: C++'s `%` returns a
remainder *with the sign of the dividend*, so −25 % 400 is −25 — and a
texture drawn at x = −25 leaves 25 pixels of void at the screen's left
edge. Every language in this book has met this: Java's `%` agrees with
C++'s here, Python's does not, and the fix in C++ is the double-modulus
idiom — add the modulus, then modulus again — printed side by side so the
difference is measured, not remembered. Chapter 46's accumulator, Chapter
48's bounds check, and this: the three bugs that live in the arithmetic
under a game's most boring code.

:::pitfall The loader that "copes"

A permissive level loader — unknown glyphs become floor, ragged rows
padded, missing spawns defaulted — feels robust and is the opposite: it
converts authoring errors into runtime surprises distributed randomly
across the game. The typo'd `s` becomes an invisible wall where the player
sticks. The padded row becomes a corridor that ends in a phantom tile. The
defaulted spawn puts the player at (0,0), inside the first wall.

The rule is the one Chapter 43 applied to configuration: **the loader's
job is to refuse, loudly, with coordinates.** A level that fails to load
with "glyph 's' at row 1, column 1" costs the designer ten seconds. A level
that loads wrong costs a playtester's trust, and the trust does not come
back. Refuse by name; never cope.

:::

:::scenario The level that only breaks in the middle

A designer's new level plays perfectly from both ends — tested the spawn
side, tested the goal side — and breaks in the middle on one machine only:
a corridor the player can walk through on the developer's machine, and
cannot on the tester's. Same level file, same build.

:::solution

1. **"One machine only" is the tell of a permissive load, not a code
   defect.** The prime suspect is the ragged row: if the level file's row
   14 is one character short and the loader pads or indexes by row 0's
   width, the phantom tile at the row's end is *uninitialised memory* —
   a wall on one machine (zeroed pages), a floor on another (whatever the
   allocator had there). The level is not the same document on both
   machines; the loader made two different levels from it.
2. **The proof is the loader's transcript, not the game's.** Run the level
   through this chapter's `parse` on both machines: the ragged row is
   refused by name in one command. The bug that survived two
   playthrough-per-side test sessions dies in one load.
3. **The fix is the refusal, and the check is in Chapter 44's framework.**
   Every level in the game is parsed in the unit suite at build time — a
   table of levels, one CHECK each. A malformed level now breaks the build
   instead of one tester's afternoon, which is the same trade Chapter 57's
   compile-time checks make: move the failure left, to where it is cheap.
4. **The design lesson.** The middle of a level is the least-tested
   territory in games — players arrive there in different states, testers
   walk the edges. Data that only sometimes lies is the most expensive
   kind, and the loader is the one place it can be caught before it is
   anywhere.

:::

## Key takeaways

- The level is a document; loading is parsing; the loader's job is to
  refuse — by name, with row and column — and never to cope.
- The ragged row is a memory-safety bug wearing a level-design bug's
  clothes: index by row 0's width and row 1's missing tile is uninitialised
  memory.
- A glyph listed twice is an ambiguity the game must not resolve silently:
  one spawn, exactly, or the level does not load.
- The camera is a subtraction with two clamps: centre the player when the
  world allows, pin at the edges always. The missing clamp is the void at
  the map's edge.
- Culling ties the frame budget to the screen, not the level: two
  comparisons per sprite, both edges separately, and the drawn count is a
  testable number.
- C++'s `%` returns a remainder with the sign of the dividend; the parallax
  wrap needs the double-modulus idiom, and the seam it prevents is at the
  left edge of every backwards-scrolling level.
- Spawn and goal positions belong to the loader — extracted, checked for
  uniqueness, handed to the game as facts — never re-derived by gameplay
  code scanning the grid.

## Practice

- [ ] Extend the loader's allowed set with a water tile `~` and a bridge
  `=` that must *only* appear above water — adjacent to `~` on the row
  below. Write the check, then feed it three levels: legal, bridge over
  stone, and bridge at the map's bottom edge. Refuse both, by coordinates.
- [ ] Add camera lookahead: the camera leads the player by 3 pixels in the
  facing direction, interpolated over 10 frames. Script a player who walks
  right for 15 frames and print the camera's position each frame — the
  lookahead should ease in, not snap.
- [ ] Cull against the camera's rectangle in *both* axes on the 60×30
  world from the chapter, and count the draws for a camera in each corner
  versus the centre. Report whether corner cameras draw more or fewer
  sprites, and why the answer is "fewer, and by how much depends on the
  sprite distribution".
- [ ] Write the wrap test for parallax as a Chapter 44 table: camera
  positions from −1200 to +1200 in steps of 137, expected wrapped offsets
  computed by hand for the first three rows and by the fixed function for
  the rest — then hand-check two of the generated rows.
- [ ] Load the chapter's three-row level from a string with an embedded
  trailing newline and a trailing blank line — the two things a text
  editor adds — and make the loader accept both *without* weakening the
  ragged-row refusal. The distinction is "blank at the end" versus "short
  in the middle".

## Solutions

:::solution Exercise 1

The bridge-over-water rule, and the two refusals:

```cpp run
#include <cstdio>
#include <stdexcept>
#include <string>
#include <vector>

// A bridge '=' must sit above water '~'. The check runs after the glyph
// check, so every coordinate it reports is a real tile.
static void check_bridges(const std::vector<std::string> &rows) {
    for (std::size_t r = 0; r < rows.size(); ++r) {
        for (std::size_t c = 0; c < rows[r].size(); ++c) {
            if (rows[r][c] != '=') continue;
            const bool water_below =
                r + 1 < rows.size() && rows[r + 1][c] == '~';
            if (!water_below) {
                throw std::runtime_error(
                    "bridge at row " + std::to_string(r) + ", column " +
                    std::to_string(c) + " has " +
                    (r + 1 < rows.size()
                         ? std::string("'") + rows[r + 1][c] + "' under it"
                         : "no row under it") +
                    "; bridges need water below");
            }
        }
    }
}

int main() {
    const std::vector<std::string> legal = {"..=..", "~~~~~"};
    const std::vector<std::string> stone = {"..=..", "##.##"};
    const std::vector<std::string> bottom = {"~~~~~", "..=.."};
    for (const auto *name : {"legal", "stone", "bottom"}) {
        try {
            const std::vector<std::string> &rows =
                name == std::string("legal") ? legal
                : (name == std::string("stone") ? stone : bottom);
            check_bridges(rows);
            std::printf("%s: loaded\n", name);
        } catch (const std::runtime_error &e) {
            std::printf("%s: refused: %s\n", name, e.what());
        }
    }
    return 0;
}
```

```text
legal: loaded
stone: refused: bridge at row 0, column 2 has '.' under it; bridges need water below
bottom: refused: bridge at row 1, column 2 has no row under it; bridges need water below
```

The bottom-edge case is the one the hand check misses: a bridge on the
last row has *no row under it*, which is not water — and the error message
says so instead of reading out of bounds. Tile-adjacency rules like this
one are where level formats grow into level *grammars*, and the loader is
where the grammar is enforced; a rule that lives in the renderer's head is
a rule nobody can rely on.

:::

:::solution Exercise 3

Culling in both axes, five cameras, counted -- with the sprite layout
printed first, because the numbers mean nothing without it:

```cpp run
#include <cstdio>
#include <vector>

// The 60x30 world, sprites scattered on a diagonal (x = i, y = i/2), and
// the camera in five positions. The drawn count is the whole result.
struct Sprite { float x, y; };

static int culled(const std::vector<Sprite> &sprites,
                  float cam_x, float cam_y, int screen_w, int screen_h) {
    int drawn = 0;
    for (const Sprite &s : sprites) {
        if (s.x + 1 > cam_x && s.x < cam_x + screen_w &&
            s.y + 1 > cam_y && s.y < cam_y + screen_h) ++drawn;
    }
    return drawn;
}

int main() {
    std::vector<Sprite> sprites;
    for (int i = 0; i < 60; ++i)
        sprites.push_back({static_cast<float>(i), static_cast<float>(i / 2)});
    const int sw = 20, sh = 12;

    struct Cam { const char *where; float x, y; };
    const Cam cams[] = {
        {"top-left   ", 0, 0},   {"top-right  ", 40, 0},
        {"centre     ", 20, 9},  {"bottom-left ", 0, 18},
        {"bottom-right", 40, 18},
    };
    for (const Cam &c : cams) {
        std::printf("camera %s (%3.0f,%3.0f): %2d of %zu sprites drawn\n",
                    c.where, c.x, c.y, culled(sprites, c.x, c.y, sw, sh),
                    sprites.size());
    }
    std::printf("the sprites run along a diagonal from top-left to bottom-right --\n");
    std::printf("the centre and trailing corners sit on the band; the leading corner sees none\n");
    return 0;
}
```

```text
camera top-left    (  0,  0): 20 of 60 sprites drawn
camera top-right   ( 40,  0):  0 of 60 sprites drawn
camera centre      ( 20,  9): 20 of 60 sprites drawn
camera bottom-left  (  0, 18):  0 of 60 sprites drawn
camera bottom-right ( 40, 18): 20 of 60 sprites drawn
the sprites run along a diagonal from top-left to bottom-right --
the centre and trailing corners sit on the band; the leading corner sees none
```

The zeros are the answer, and they are not a bug: the diagonal band of
sprites passes through the top-left, centre and bottom-right camera
rectangles (20 sprites each), and never enters the two cameras the band
*leads away from* -- the top-right and bottom-left corners see nothing at
all. Culling's savings are a property of the sprite **distribution**, not
the algorithm: this level culls two-thirds of its sprites in the empty
corners and nothing at all on the band. A real level's distribution is the
designer's, and the count -- measured per camera, printed, not guessed --
is the number that tells you whether the cull is earning its two
comparisons. The frame budget question is answered by data, in the open.


:::solution Exercise 5

The trailing-newline acceptance, without weakening the ragged-row check:

```cpp run
#include <cstdio>
#include <stdexcept>
#include <string>
#include <vector>

// Editors append a trailing newline and sometimes a trailing blank line.
// Both are accepted; a short row *in the middle* still refuses.
static std::vector<std::string> normalise(const std::vector<std::string> &rows) {
    std::vector<std::string> out = rows;
    while (!out.empty() && out.back().empty()) out.pop_back();   // trailing blanks
    if (!out.empty() && !out.back().empty()) {
        // a trailing '\r' or newline already split off by the caller; the
        // last row's content is what counts
    }
    if (out.empty()) throw std::runtime_error("level has no rows");
    return out;
}

static void load(const std::vector<std::string> &rows) {
    const std::vector<std::string> clean = normalise(rows);
    const std::size_t width = clean[0].size();
    for (std::size_t r = 0; r < clean.size(); ++r) {
        if (clean[r].size() != width) {
            throw std::runtime_error("row " + std::to_string(r) + " is " +
                                     std::to_string(clean[r].size()) +
                                     " wide; the first row is " +
                                     std::to_string(width));
        }
    }
    std::printf("loaded %zu rows of %zu\n", clean.size(), width);
}

int main() {
    // A trailing blank line: the editor's parting gift.
    load({"..#.", ".S..", "#..G", ""});
    // A genuinely ragged middle row: still refused.
    try {
        load({"..#.", ".S..", "#..G.", ""});
    } catch (const std::runtime_error &e) {
        std::printf("refused: %s\n", e.what());
    }
    // Nothing but blank lines: refused, not accepted as a 0-row level.
    try {
        load({"", "", ""});
    } catch (const std::runtime_error &e) {
        std::printf("refused: %s\n", e.what());
    }
    return 0;
}
```

```text
loaded 3 rows of 4
refused: row 2 is 5 wide; the first row is 4
refused: level has no rows
```

The distinction that makes this work is *position*: blank rows at the end
are an editor artifact and are stripped; a short row in the middle is
level data that disagrees with itself and is refused. The loader that
strips blanks *anywhere* would silently repair a level whose middle row a
tool truncated — the exact bug the ragged-row check exists to catch. Same
rule as Chapter 43's config layers: tolerate the format's conventions,
never the content's contradictions.
:::
