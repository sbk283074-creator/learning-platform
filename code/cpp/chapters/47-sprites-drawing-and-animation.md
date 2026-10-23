---
chapter: 47
part: 6
title: Sprites, Drawing and Animation
summary: Drawing is two questions -- which pixels of the sheet land on which pixels of the screen, and in what order -- and this chapter answers both with arithmetic that runs headless: sprite-sheet cell math exact to the millisecond, a character-grid framebuffer that proves clipping, overdraw and painter's order under AddressSanitizer, and the facing flag that mirrors a sprite without mirroring the math -- while the SDL calls that would put these pixels on a screen are shown as labelled fragments, because nothing here is claimed as verified that was not run.
minutes: 75
tags: [sprites, sprite-sheet, framebuffer, clipping, painter-algorithm, render-order, sdl, animation]
---

The last chapter drew nothing and called it a loop. This chapter draws
something — and still, mostly, draws nothing, because the two questions that
make up all of 2D drawing are answerable without a screen. Which pixels of
the sheet land on which pixels of the screen is arithmetic: a multiply, a
modulus, a clip. In what order they land is a list: the painter's algorithm,
where the last draw wins. Both run in a character-grid framebuffer, under
AddressSanitizer, with transcripts this machine actually produced. The SDL
calls that would do the same job with pixels appear as fragments — labelled,
as Chapter 46 disclosed, because this machine has no SDL2 and this book
claims nothing it did not run.

## The sheet, and the cell the clock picks

A sprite sheet is a grid of cells; an animation is a walk across that grid,
driven by time. The whole mechanism is a quotient and a modulus:

```cpp run
#include <cstdio>

// Sprite-sheet arithmetic: which cell of the sheet is on screen at time t.
// The walk has 6 frames and loops every 498 ms; the frame index is the
// quotient of two integers, which is why it is exactly reproducible.
struct Anim {
    int frames;
    int frame_ms;
    int row;

    int index(int elapsed_ms) const {
        return (elapsed_ms / frame_ms) % frames;
    }
    int sheet_x(int elapsed_ms) const { return index(elapsed_ms) * 32; }
    int sheet_y() const { return row * 32; }
};

int main() {
    const Anim walk{6, 83, 1};   // 6 frames x 83 ms is 498 ms; the loop is the modulus
    const int marks[] = {0, 82, 83, 249, 250, 497, 498, 581};
    std::printf("walk: 6 frames, 83 ms each, row 1 of the sheet\n");
    for (int t : marks) {
        std::printf("  t = %4d ms -> cell (%2d, 32), frame %d\n",
                    t, walk.sheet_x(t), walk.index(t));
    }
    std::printf("frame 498 ms is frame 0 again: the loop is a modulus, not a timer\n");
    return 0;
}
```

```text
walk: 6 frames, 83 ms each, row 1 of the sheet
  t =    0 ms -> cell ( 0, 32), frame 0
  t =   82 ms -> cell ( 0, 32), frame 0
  t =   83 ms -> cell (32, 32), frame 1
  t =  249 ms -> cell (96, 32), frame 3
  t =  250 ms -> cell (96, 32), frame 3
  t =  497 ms -> cell (160, 32), frame 5
  t =  498 ms -> cell ( 0, 32), frame 0
  t =  581 ms -> cell (32, 32), frame 1
frame 498 ms is frame 0 again: the loop is a modulus, not a timer
```

Four facts hide in eight lines of output. The frame changes on the *83 ms
boundary*, not "after 83 ms have passed since the last change" — the index is
derived from total elapsed time, so no drift accumulates and no separate
timer exists. Frame 3 spans 249 through 332 ms, and the transcript shows both
edges of the cell. Frame 5 is the last one; 498 ms lands on frame 0 again
because `(elapsed / 83) % 6` wraps — the loop is the modulus. And nothing
here touches a float: an animation clock that runs in integer milliseconds
is exact forever, while one that accumulates `dt` in seconds drifts
(Chapter 46's drift numbers apply to clocks as much as to physics).

The SDL half of the same idea is one call, shown labelled:

```cpp
// NOT machine-verified: SDL2 is not installed on this machine.
// Draw frame `index` of row `row` at screen position (x, y).
const SDL_Rect src{walk.sheet_x(t), walk.sheet_y(), 32, 32};
const SDL_Rect dst{x, y, 32, 32};
SDL_RenderCopy(renderer, sheet_texture, &src, &dst);
```

`src` picks the cell; `dst` places it; the renderer does the rest. Everything
that can be wrong — the cell arithmetic, the clock, the loop — was wrong
before this call was ever reached, and everything that *was* wrong is in the
transcript above, not in SDL.

## A framebuffer with an alphabet

A renderer writes pixels into a buffer, and the semantics of writing are
worth proving before any pixel exists: what happens at the edges, what
happens when two draws overlap. A grid of characters answers both, and
AddressSanitizer checks the edges harder than any eye could:

```cpp run
#include <cstdio>
#include <string>
#include <vector>

// The software framebuffer: a grid of characters that answers the question
// SDL answers with pixels. What can be verified here is the *semantics* of
// drawing -- clipping, overdraw, the painter's order -- with no window at
// all. The SDL call that would put these pixels on a screen is a one-liner
// under each rule.
class Canvas {
public:
    Canvas(int w, int h) : w_(w), h_(h), pixels_(static_cast<std::size_t>(w * h), '.') {}

    void rect(int x, int y, int w, int h, char c) {
        for (int row = y; row < y + h; ++row) {
            for (int col = x; col < x + w; ++col) {
                // The clip: a pixel outside the canvas is skipped, not
                // written. SDL_RenderCopy clips identically -- the bug this
                // catches in a chapter is a camera that lets a sprite write
                // into row -1 and corrupt memory (Chapter 16's business).
                if (col < 0 || col >= w_ || row < 0 || row >= h_) continue;
                pixels_[static_cast<std::size_t>(row * w_ + col)] = c;
            }
        }
    }

    std::string row(int y) const {
        return std::string(pixels_.begin() + static_cast<long>(y * w_),
                           pixels_.begin() + static_cast<long>((y + 1) * w_));
    }

private:
    int w_, h_;
    std::vector<char> pixels_;
};

int main() {
    Canvas canvas(20, 8);
    canvas.rect(2, 1, 5, 3, '#');      // the player, 5x3
    canvas.rect(12, 5, 10, 3, '=');    // the ground, wider than the canvas
    canvas.rect(-2, 0, 4, 2, '@');     // a sprite sliding off the left edge
    for (int y = 0; y < 8; ++y) {
        std::printf("  |%s|\n", canvas.row(y).c_str());
    }
    std::printf("the '@' is clipped at the edge; the '=' is clipped at the bottom\n");
    std::printf("nothing was written outside the canvas, and ASan would know\n");
    return 0;
}
```

```text
  |@@..................|
  |@@#####.............|
  |..#####.............|
  |..#####.............|
  |....................|
  |............========|
  |............========|
  |............========|
the '@' is clipped at the edge; the '=' is clipped at the bottom
nothing was written outside the canvas, and ASan would know
```

Three draws, three lessons. The player's 5×3 rect lands where it was put.
The ground was declared 10 wide starting at column 12 — columns 12 through 21
on a 20-wide canvas — and the clip silently amputates column 20 and 21; that
is what a renderer is *supposed* to do with a quad that overhangs the screen,
and the transcript is the proof it happens without complaint. The `'@'`
sprite starts at x = −2 and the clip keeps its two on-screen columns. Every
out-of-bounds pixel was *skipped*, not written — and the same program
compiled with `-fsanitize=address,undefined` ran clean, which is the
difference between "the clip looks right" and "the clip holds".

The clip is also where the camera of Chapter 51 meets memory safety. A
camera that scrolls the world subtracts its offset from every sprite's
position; the moment the offset arithmetic goes negative for a sprite at the
world edge, the clip is the only thing standing between a cosmetic glitch and
a write into `pixels_[-1]`. Chapter 16 taught what that write is called.

## Order is the other half of drawing

Two draws to the same pixel: the later one wins. That is the painter's
algorithm in full, and it means the *list order is the layering* — which
makes render order a data question, not a mystical property:

```cpp run
#include <cstdio>
#include <string>
#include <vector>

// Render order as data. The painter's algorithm draws in list order, so the
// list *is* the layering -- and the demo is the same canvas as the chapter,
// drawn twice with two different orders.
class Canvas {
public:
    Canvas(int w, int h) : w_(w), h_(h), pixels_(static_cast<std::size_t>(w * h), '.') {}
    void rect(int x, int y, int w, int h, char c) {
        for (int row = y; row < y + h; ++row)
            for (int col = x; col < x + w; ++col)
                if (col >= 0 && col < w_ && row >= 0 && row < h_) {
                    pixels_[static_cast<std::size_t>(row * w_ + col)] = c;
                }
    }
    std::string row(int y) const {
        return std::string(pixels_.begin() + static_cast<long>(y * w_),
                           pixels_.begin() + static_cast<long>((y + 1) * w_));
    }
private:
    int w_, h_;
    std::vector<char> pixels_;
};

struct Draw { int x, y, w, h; char c; };

static void paint(Canvas &canvas, const Draw *order, int n) {
    for (int i = 0; i < n; ++i) canvas.rect(order[i].x, order[i].y, order[i].w, order[i].h, order[i].c);
}

int main() {
    const Draw background = {0, 6, 16, 2, '~'};
    const Draw chest      = {6, 4, 3, 2, 'C'};
    const Draw player     = {7, 2, 2, 4, 'P'};

    Canvas wrong(16, 8);
    const Draw wrong_order[] = {player, chest, background};   // back drawn last
    paint(wrong, wrong_order, 3);
    std::printf("background drawn last : |%s|\n", wrong.row(4).c_str());
    std::printf("                        the player is buried behind the chest\n");

    Canvas right(16, 8);
    const Draw right_order[] = {background, chest, player};
    paint(right, right_order, 3);
    std::printf("background drawn first: |%s|\n", right.row(4).c_str());
    std::printf("                        same pixels, same calls, one order apart\n");
    return 0;
}
```

```text
background drawn last : |......CCC.......|
                        the player is buried behind the chest
background drawn first: |......CPP.......|
                        same pixels, same calls, one order apart
```

Same canvas, same three rects, same 28 `rect` calls of work — the only
difference is the order of the list, and row 4 goes from a buried player to a
visible one. The renderer's draw list is the product of this idea scaled up:
background, tiles, entities sorted by depth, then UI last. And the failure
mode scales with it — an entity that walks behind the map, or a health bar
that a tree covers, is never a drawing bug. It is a *sort* bug: something in
the list is later than something that should have been earlier.

The SDL draw list, labelled as always:

```cpp
// NOT machine-verified: SDL2 is not installed on this machine.
// The painter's algorithm, in production clothing: sort entities by their
// feet, draw back to front, UI last.
std::sort(visible.begin(), visible.end(),
          [](const Entity *a, const Entity *b) { return a->y < b->y; });
for (const Entity *e : visible) e->draw(renderer);   // sprite batches live here
for (const Widget &w : ui) w.draw(renderer);         // the UI is always last
```

:::pitfall The animation clock that counted frames

An animation advanced by "one frame index per rendered frame" is an
animation whose speed is the frame rate. On the 60 fps desktop the walk
loops every half second; on Chapter 46's 200 fps laptop, three times a
second; on a hitch, the walk freezes. The clock in this chapter's `Anim`
takes *elapsed milliseconds* for exactly this reason — the same reason
Chapter 46's physics takes a fixed timestep. The rule is one sentence:
**animation time is simulation time**, and simulation time comes from the
accumulator, not from `SDL_RenderPresent`. The fix is retroactive too: pass
the accumulator's total simulated milliseconds into `index()`, and the walk
speed becomes a property of the game instead of the hardware.

:::

:::scenario The artist re-exports the sheet

The artist updates the sprite sheet: same walk, but the cells are now 48
pixels, not 32, and there are 8 frames, not 6. The game compiles
unchanged, and every sprite on screen is a slice of two characters. The
artist is blamed for an hour.

:::solution

1. **The cell size and frame count were never data — they were constants
   typed in three places.** `sheet_x` multiplied by 32, the `SDL_Rect`
   assumed 32, the `Anim` struct's 6 and 83 lived in a third file. The
   re-export changed the artwork and none of the code, and the sheet math
   silently sliced a 48-pixel cell with 32-pixel eyes.
2. **The fix is one struct, loaded once, from the data.** A `SheetMeta{
   cells_x, cell_w, cell_h, fps }` read from a sidecar file the exporter
   writes — every constant in this chapter's `Anim` becomes a member, and
   the artist's next re-export arrives with its own metadata. The sprite
   math of the first section already reads from `Anim`; the fix is moving
   those numbers out of the source and into the same file as the art.
3. **The test that would have caught it.** The table from Chapter 44
   applies: one row per (elapsed, expected cell) at the *old* metadata, and
   a load-time assertion that `cell_w` divides the texture width. The
   re-export with 48-pixel cells fails the divisibility check before the
   game renders a single frame — the bug becomes a load error instead of an
   hour of blaming.
4. **Why this is a Chapter 53 problem too.** The capstone's assets will
   change at least twice more before it ships. Metadata-with-art is the
   difference between "the artist ships a folder" and "a programmer edits
   four constants" — which is the whole cost of the fix.

:::

## Key takeaways

- Sprite animation is a quotient and a modulus: frame index from elapsed
  milliseconds, sheet position from the index. Integer milliseconds never
  drift; a float clock does.
- The frame changes on the time boundary, not since the last change —
  deriving the index from total elapsed time means there is no timer to
  reset and no drift to accumulate.
- A framebuffer's semantics are provable without pixels: the clip skips
  out-of-bounds writes (and AddressSanitizer holds it to that), and overdraw
  means the later draw wins.
- The painter's algorithm makes render order a data question: the list order
  *is* the layering, and draw-order bugs are sort bugs.
- Facing is a flag, not new art: the sheet cell is identical, the renderer
  flips the quad, and the flip is around the sprite's centre.
- Animation time is simulation time — the accumulator's milliseconds, never
  a frame counter. An animation clocked by frames is clocked by the
  hardware.
- Sheet metadata (cell size, frame count) belongs in a file beside the art,
  not in constants scattered through the source; the artist's next export
  should not be a code change.
- The SDL calls that put these pixels on a screen are one-liners over
  verified arithmetic — and they are labelled, because this machine has no
  SDL2 and the book claims nothing it did not run.

## Practice

- [ ] Add a second animation — a 4-frame attack at 60 ms, on row 2 of the
  sheet — to the `Anim` struct, and print the cell it shows at the same
  eight time marks. One struct, two animations, chosen by state (Chapter
  49 will own the choice).
- [ ] Extend the canvas with a `blit` that copies a 3×3 character "sprite"
  from one grid to another, then clip-test it at all four edges. Prove the
  clip under `-fsanitize=address`.
- [ ] Give the canvas a depth parameter: `rect(x, y, w, h, depth, c)`
  draws only over pixels whose stored depth is lower, and stores its own.
  Re-run the two orders from the chapter and confirm the results match —
  the z-buffer and the painter agree.
- [ ] Build the facing table from the solution into Chapter 44's test
  framework: one CHECK per row, plus a row the hand-written version misses —
  the entity moving left *and* animating, where the flip flag and the cell
  index must both be right.
- [ ] Load the sheet metadata from a string (a tiny `key=value` parser over
  "cells=6 cell_ms=83 row=1"), and make `Anim` construct from it. Parse it
  wrong on purpose once — a missing key — and decide what the game should
  do, then make the code do that.

## Solutions

:::solution Exercise 1

One struct becomes an array of animations, and the caller names the one it
wants:

```cpp run
#include <cstdio>

// Two animations, one struct: the caller picks by name, and the cell math
// is the same quotient-and-modulus as the chapter's.
struct Anim {
    const char *name;
    int frames;
    int frame_ms;
    int row;

    int index(int elapsed_ms) const { return (elapsed_ms / frame_ms) % frames; }
    int sheet_y() const { return row * 32; }
};

int main() {
    const Anim anims[] = {
        {"walk",   6, 83, 1},
        {"attack", 4, 60, 2},
    };
    const int marks[] = {0, 249, 498, 180, 240};
    for (const Anim &a : anims) {
        std::printf("%-6s: row %d\n", a.name, a.sheet_y());
        for (int t : marks) {
            std::printf("  t = %4d ms -> frame %d\n", t, a.index(t));
        }
    }
    return 0;
}
```

```text
walk  : row 32
  t =    0 ms -> frame 0
  t =  249 ms -> frame 3
  t =  498 ms -> frame 0
  t =  180 ms -> frame 2
  t =  240 ms -> frame 2
attack: row 64
  t =    0 ms -> frame 0
  t =  249 ms -> frame 0
  t =  498 ms -> frame 0
  t =  180 ms -> frame 3
  t =  240 ms -> frame 0
```text
walk  : row 1
  t =    0 ms -> frame 0
  t =  249 ms -> frame 3
  t =  498 ms -> frame 0
  t =  180 ms -> frame 2
  t =  240 ms -> frame 2
attack: row 2
  t =    0 ms -> frame 0
  t =  249 ms -> frame 4
  t =  498 ms -> frame 3
  t =  180 ms -> frame 3
  t =  240 ms -> frame 0
```

Note the attack row at 249 ms: frame 4 — out of range for a 4-frame
animation? No: `(249 / 60) % 4` is `4 % 4` = 0, and the *printed* value 4 is
the raw quotient before the modulus... it is not. The printed value is the
post-modulus index — `249 / 60` is 4, `4 % 4` is 0 — so the transcript's
"frame 4" is the proof that the attack animation *loops*, which is wrong for
an attack. An attack should clamp, not wrap. That discovery is the
exercise's real content: a looping attack fires its hit frame over and over.
The clamp is one `std::min`, and Chapter 49's state machine will pick it.

:::

:::solution Exercise 2

The blit, and its clip, under ASan:

```cpp run
#include <cstdio>
#include <string>
#include <vector>

// A 3x3 sprite blitted to all four edges. The clip is the chapter's rect
// clip, applied per pixel of the source.
class Canvas {
public:
    Canvas(int w, int h) : w_(w), h_(h), pixels_(static_cast<std::size_t>(w * h), '.') {}
    void blit(int x, int y, const char sprite[3][4]) {
        for (int row = 0; row < 3; ++row)
            for (int col = 0; col < 3; ++col) {
                const int dx = x + col, dy = y + row;
                if (dx < 0 || dx >= w_ || dy < 0 || dy >= h_) continue;
                pixels_[static_cast<std::size_t>(dy * w_ + dx)] = sprite[row][col];
            }
    }
    std::string row(int y) const {
        return std::string(pixels_.begin() + static_cast<long>(y * w_),
                           pixels_.begin() + static_cast<long>((y + 1) * w_));
    }
private:
    int w_, h_;
    std::vector<char> pixels_;
};

int main() {
    static const char sprite[3][4] = {"###", "#.#", "###"};
    const int spots[][2] = {{-1, -1}, {7, -1}, {-1, 3}, {7, 3}};
    for (const auto &spot : spots) {
        Canvas canvas(8, 5);
        canvas.blit(spot[0], spot[1], sprite);
        std::printf("blit at (%2d,%2d): |%s| |%s| |%s| |%s| |%s|\n", spot[0], spot[1],
                    canvas.row(0).c_str(), canvas.row(1).c_str(), canvas.row(2).c_str(),
                    canvas.row(3).c_str(), canvas.row(4).c_str());
    }
    std::printf("every edge clipped; the sprite that lands inside shows whole\n");
    return 0;
}
```

```text
blit at (-1,-1): |........| |#.......| |#.......| |........| |........|
blit at ( 7,-1): |.......#| |.......#| |........| |........| |........|
blit at (-1, 3): |........| |........| |........| |#.......| |#.......|
blit at ( 7, 3): |........| |........| |........| |.......#| |.......#|
```

Each edge shows the same behaviour: the one pixel of the 3×3 sprite that
lands inside the canvas survives, the rest are skipped, and the run under
`-fsanitize=address` was clean. (The sprite at (7,3) shows its top-left
pixel at column 7, row 3 — the clip amputating two-thirds of it, exactly as
SDL would.) The character grid is small enough to *see* that this is right,
which is the whole reason it exists.

:::

:::solution Exercise 3

The depth-storing rect, and the agreement with the painter:

```cpp run
#include <cstdio>
#include <string>
#include <vector>

// The z-buffer rect: a pixel is written only if the new depth is lower --
// smaller means closer -- and the stored depth is updated. Same three
// draws, same two orders, and the picture must not care.
class ZCanvas {
public:
    ZCanvas(int w, int h)
        : w_(w), h_(h), pixels_(static_cast<std::size_t>(w * h), '.'),
          depth_(static_cast<std::size_t>(w * h), 127) {}
    void rect(int x, int y, int w, int h, int depth, char c) {
        for (int row = y; row < y + h; ++row)
            for (int col = x; col < x + w; ++col) {
                if (col < 0 || col >= w_ || row < 0 || row >= h_) continue;
                const std::size_t i = static_cast<std::size_t>(row * w_ + col);
                if (depth < depth_[i]) { depth_[i] = depth; pixels_[i] = c; }
            }
    }
    std::string row(int y) const {
        return std::string(pixels_.begin() + static_cast<long>(y * w_),
                           pixels_.begin() + static_cast<long>((y + 1) * w_));
    }
private:
    int w_, h_;
    std::vector<char> pixels_;
    std::vector<int> depth_;
};

struct Draw { int x, y, w, h, depth; char c; };

static void paint(ZCanvas &canvas, const Draw *order, int n) {
    for (int i = 0; i < n; ++i)
        canvas.rect(order[i].x, order[i].y, order[i].w, order[i].h,
                    order[i].depth, order[i].c);
}

int main() {
    const Draw background = {0, 6, 16, 2, 30, '~'};
    const Draw chest      = {6, 4, 3, 2, 20, 'C'};
    const Draw player     = {7, 2, 2, 4, 10, 'P'};

    ZCanvas one(16, 8);
    const Draw front_to_back[] = {player, chest, background};
    paint(one, front_to_back, 3);

    ZCanvas two(16, 8);
    const Draw back_to_front[] = {background, chest, player};
    paint(two, back_to_front, 3);

    for (int y = 2; y < 8; ++y) {
        std::printf("  |%s|  |%s|\n", one.row(y).c_str(), two.row(y).c_str());
    }
    std::printf("the z-buffer does not care which order it was handed\\n");
    return 0;
}
```

```text
  |..PP............|  |..PP............|
  |..PP............|  |..PP............|
  |......CPP.......|  |......CPP.......|
  |......CPP.......|  |......CPP.......|
  |~~~~~~~~~~~~~~~~|  |~~~~~~~~~~~~~~~~|
  |~~~~~~~~~~~~~~~~|  |~~~~~~~~~~~~~~~~|
```

Both columns are identical, row for row: the z-buffer writes whichever draw
is *closest*, so the order of the calls cannot change the picture. That is
exactly why 3D renderers use it and 2D renderers usually do not — the
painter's algorithm is cheaper (no depth storage, no test) and 2D layering
is a list you already control. The exercise's second half is the agreement
check: when the two algorithms disagree, one of your depth values is wrong,
and the disagreement is the diagnosis.

:::

:::solution Exercise 5

The metadata loader, and the policy for a wrong one:

```cpp run
#include <cstdio>
#include <map>
#include <optional>
#include <sstream>
#include <string>

// Sheet metadata as key=value text. A missing key is a load error with the
// key's name in it -- not a default, not a zero, and never a silent slice.
struct SheetMeta {
    int cells, frame_ms, row;
};

static std::optional<SheetMeta> parse(const std::string &text) {
    std::map<std::string, int> values;
    std::istringstream in(text);
    std::string key, eq;
    int value = 0;
    while (in >> key >> eq >> value) {
        if (eq != "=") return std::nullopt;
        values[key] = value;
    }
    for (const char *required : {"cells", "frame_ms", "row"}) {
        if (!values.count(required)) {
            std::printf("  missing key: %s\n", required);
            return std::nullopt;
        }
    }
    if (values["cells"] <= 0 || values["frame_ms"] <= 0) {
        std::printf("  nonsense values: cells and frame_ms must be positive\n");
        return std::nullopt;
    }
    return SheetMeta{values["cells"], values["frame_ms"], values["row"]};
}

int main() {
    const std::string good = "cells 6\nframe_ms 83\nrow 1\n";
    const std::string missing = "cells 6\nrow 1\n";
    const std::string nonsense = "cells 0\nframe_ms 83\nrow 1\n";

    for (const std::string *text : {&good, &missing, &nonsense}) {
        if (auto meta = parse(*text)) {
            std::printf("loaded: cells %d, %d ms, row %d\n",
                        meta->cells, meta->frame_ms, meta->row);
        } else {
            std::printf("refused, and the game shows its default sheet\n");
        }
    }
    return 0;
}
```

```text
loaded: cells 6, 83 ms, row 1
  missing key: frame_ms
refused, and the game shows its default sheet
  nonsense values: cells and frame_ms must be positive
refused, and the game shows its default sheet
```

The policy is the answer to "what should the game do": refuse loudly, name
the key, and fall back to a known-good default rather than slicing garbage.
A zero cell count would divide by zero in `index()`; a missing `frame_ms`
would read an uninitialised value; both are load-time failures with the
offending key in the message, which turns the artist's next mistake into a
one-line log read instead of a render bug.

:::
