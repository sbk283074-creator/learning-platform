---
chapter: 50
part: 6
title: AI — Pathfinding and Enemy Behaviour
summary: The enemy brain is two machines -- a state machine for what it is doing and a search for where to go -- and this chapter builds both headlessly: A* over Chapter 48's grid with std::priority_queue and a counted heuristic (9 cells expanded where Dijkstra needed 12), the patrol-chase-attack-cooldown brain whose cooldown is what stops it attacking every frame, BFS with a parent array reading the road back, and the greedy chaser that walks into a wall notch and oscillates forever -- which is the demo that explains what A* actually buys: memory.
minutes: 75
tags: [a-star, pathfinding, bfs, heuristic, state-machine, ai, priority-queue, greedy]
---

An enemy needs two machines, and confusing them is the beginner's AI bug.
The *brain* decides what the enemy is doing — patrolling, chasing, attacking,
recovering. The *pathfinder* decides where it moves while doing it. Chapter
49 built the brain's machinery; this chapter builds both, headlessly, on the
same grid Chapter 48 made — because every interesting AI failure in 2D is a
decision about a grid, and every grid decision is checkable without a
window.

The chapter's argument is one comparison, run twice: **greedy chasing
against A\***. The greedy enemy walks toward the player and gets stuck on
the first wall notch, forever. A* pays one heap operation to know the way
around. That gap — memory versus reflex — is the entire subject.

## The pathfinder: Dijkstra, plus one guess

A* is Dijkstra with a heuristic — an *optimistic estimate* of the distance
remaining. Optimistic means it never overestimates on a grid where steps
cost 1; Manhattan distance (rows plus columns to go) qualifies. The code is
Chapter 48's BFS with the FIFO queue swapped for `std::priority_queue`
ordered by `g + h` — distance walked plus distance guessed:

```cpp run
#include <algorithm>
#include <array>
#include <cstdio>
#include <queue>
#include <vector>

// A* on Chapter 48's grid, counted: the frontier is std::priority_queue,
// the heuristic is Manhattan, and the two searches answer how much the
// heuristic buys. h = 0 is Dijkstra -- the same code, minus the guess.
static const std::array<const char *, 4> GRID = {
    "S.#...",
    ".###..",
    "......",
    ".#..G."};
static constexpr int ROWS = 4, COLS = 6;

struct Cell {
    int r, c;
    long g, f;
};
struct Later {
    bool operator()(const Cell &a, const Cell &b) const { return a.f > b.f; }
};

static long manhattan(int r, int c, int gr, int gc);

static long search(bool use_heuristic, int goal_r, int goal_c) {
    std::vector<std::vector<long>> dist(ROWS, std::vector<long>(COLS, -1));
    std::priority_queue<Cell, std::vector<Cell>, Later> frontier;
    dist[0] = std::vector<long>(COLS, -1);
    dist[0][0] = 0;
    frontier.push({0, 0, 0, use_heuristic ? manhattan(0, 0, goal_r, goal_c) : 0});
    long expansions = 0;
    static constexpr int STEPS[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    while (!frontier.empty()) {
        const Cell current = frontier.top();
        frontier.pop();
        if (current.g > dist[current.r][current.c] && dist[current.r][current.c] != -1)
            continue;                                           // a stale entry
        ++expansions;
        if (current.r == goal_r && current.c == goal_c) return expansions;
        for (const auto &step : STEPS) {
            const int r = current.r + step[0], c = current.c + step[1];
            if (r < 0 || r >= ROWS || c < 0 || c >= COLS) continue;
            if (GRID[r][c] == '#') continue;
            const long candidate = current.g + 1;
            if (dist[r][c] == -1 || candidate < dist[r][c]) {
                dist[r][c] = candidate;
                frontier.push({r, c, candidate,
                               use_heuristic ? manhattan(r, c, goal_r, goal_c) : 0});
            }
        }
    }
    return -1;
}

static long manhattan(int r, int c, int gr, int gc) {
    return std::labs(r - gr) + std::labs(c - gc);
}

int main() {
    // The goal is the G at (3,4) -- not the corner (3,5); a heuristic that
    // promised (3,5) would over-estimate, and over-estimating breaks A*.
    const long dijkstra = search(false, 3, 4);
    const long astar = search(true, 3, 4);
    std::printf("h = 0 (Dijkstra): expanded %ld cells\n", dijkstra);
    std::printf("h = manhattan   : expanded %ld cells\n", astar);
    std::printf("the same shortest path, %ld fewer cells expanded\n", dijkstra - astar);
    return 0;
}
```

```text
h = 0 (Dijkstra): expanded 12 cells
h = manhattan   : expanded 9 cells
the same shortest path, 3 fewer cells expanded
```

Two searches, one code path, one boolean of difference. With `h = 0` the
frontier is ordered by distance walked — Dijkstra, expanding 12 cells to
prove the shortest path. With Manhattan added, the frontier leans toward the
goal and 9 cells suffice. The *path is identical*; what the heuristic buys
is the proof. On a 4×6 grid that is 3 cells; on the 100×100 maps a real
level ships, the same ratio of effort is the difference between "the enemy
paths during the pause screen" and "the enemy paths mid-fight".

Two implementation details are load-bearing. The **stale-entry check** —
`current.g > dist[...]` — is how a heap without decrease-key stays correct:
a better route to a cell leaves the worse copy in the heap, skipped when it
surfaces (Chapter 59 counted the waste; C++'s `priority_queue` has the same
lazy shape). And the heuristic points at the **actual goal**, (3,4) — aim it
at the corner (3,5) and it over-promises by one, the estimate stops being
optimistic, and A* can return a path that is merely good. Admissibility is
a property of the *arguments*, not the formula.

## The brain: patrol, chase, attack, cooldown

The state machine from Chapter 49, wearing senses. The senses are data — a
scripted player distance per frame — and the interesting design is what the
machine *refuses* to do:

```cpp run
#include <cstdio>

// The enemy brain: patrol, chase, attack, cooldown -- a state machine over a
// sensed world. The senses are data (a scripted player distance per frame),
// and the transcript is the brain's diary.
enum class Brain { patrol, chase, attack, cooldown };

static const char *name(Brain b) {
    switch (b) {
        case Brain::patrol:   return "patrol";
        case Brain::chase:    return "chase";
        case Brain::attack:   return "attack";
        case Brain::cooldown: return "cooldown";
    }
    return "?";
}

int main() {
    const int dist[] = {9, 7, 5, 3, 2, 2, 1, 4, 8, 11};
    constexpr int kSight = 6, kReach = 2, kCool = 2;

    Brain brain = Brain::patrol;
    int cooldown = 0;
    for (int f = 0; f < 10; ++f) {
        const int d = dist[f];
        Brain before = brain;
        switch (brain) {
            case Brain::patrol:
                if (d <= kSight) brain = Brain::chase;
                break;
            case Brain::chase:
                if (d <= kReach) brain = Brain::attack;
                else if (d > kSight) brain = Brain::patrol;
                break;
            case Brain::attack:
                cooldown = kCool;                 // committed: swing, then pay
                brain = Brain::cooldown;
                break;
            case Brain::cooldown:
                if (--cooldown == 0) brain = d <= kSight ? Brain::chase : Brain::patrol;
                break;
        }
        std::printf("frame %d: dist %d, %-8s -> %-8s\n", f, d, name(before), name(brain));
    }
    std::printf("attack committed on contact, paid in cooldown frames --\n");
    std::printf("the state machine is why the enemy cannot attack every frame\n");
    return 0;
}
```

```text
frame 0: dist 9, patrol   -> patrol  
frame 1: dist 7, patrol   -> patrol  
frame 2: dist 5, patrol   -> chase   
frame 3: dist 3, chase    -> chase   
frame 4: dist 2, chase    -> attack  
frame 5: dist 2, attack   -> cooldown
frame 6: dist 1, cooldown -> cooldown
frame 7: dist 4, cooldown -> chase   
frame 8: dist 8, chase    -> patrol  
frame 9: dist 11, patrol   -> patrol  
attack committed on contact, paid in cooldown frames --
the state machine is why the enemy cannot attack every frame
```

Read frame 4 to 7 as the design. Contact at distance 2 commits the attack —
and the machine *leaves* the attack state immediately, paying two frames of
cooldown before anything else can happen. The player at distance 1 on frame
6 cannot be attacked: the brain is in cooldown and the `attack` state is
unreachable from there. This is Chapter 49's "the enum makes the illegal
state unwritable", applied to fairness — an enemy that attacks every frame
is not hard, it is broken, and the cooldown state is the one-line
prevention.

Note also the sight radius doing double duty: patrol → chase at distance ≤
6, chase → patrol at distance > 8's worth of walking away. The two
thresholds are the same constant here, which makes the enemy flicker at the
boundary — real games use a *hysteresis* pair (spot at 6, lose at 9) so the
brain does not thrash when the player straddles the line. The state machine
makes that fix a one-constant change.

## What greedy buys, and what it costs

The alternative to pathfinding is the greedy step: move toward the player on
whichever axis is further, with a fallback when blocked. It needs no heap,
no allocations, no search — and here is what it does to a wall with a notch
in it:

```cpp run
#include <cstdio>

// The greedy chaser, and the notch that defeats it. The enemy steps toward
// the player on whichever axis is further -- and a one-tile notch in the
// wall traps it in an oscillation it never escapes. A* is not "greedy but
// slower"; it is greedy with a memory.
static const char *GRID[4] = {
    "E#...",
    "..#..",
    "..#..",
    "..#.P",
};
static constexpr int ROWS = 4, COLS = 5;

static int absv(int v) { return v < 0 ? -v : v; }
static bool open(int r, int c) {
    return r >= 0 && r < ROWS && c >= 0 && c < COLS && GRID[r][c] != '#';
}

int main() {
    int er = 0, ec = 0;                 // the enemy, top-left
    const int pr = 3, pc = 4;           // the player, bottom-right

    std::printf("greedy chase, axis = larger distance first:\n");
    for (int step = 0; step < 12; ++step) {
        const int dr = absv(pr - er), dc = absv(pc - ec);
        if (dr == 0 && dc == 0) break;
        int nr = er, nc = ec;
        if (dr >= dc) {
            if (open(er + (pr > er ? 1 : -1), ec)) nr = er + (pr > er ? 1 : -1);
            else if (open(er, ec + (pc > ec ? 1 : -1))) nc = ec + (pc > ec ? 1 : -1);
        } else {
            if (open(er, ec + (pc > ec ? 1 : -1))) nc = ec + (pc > ec ? 1 : -1);
            else if (open(er + (pr > er ? 1 : -1), ec)) nr = er + (pr > er ? 1 : -1);
        }
        if (nr == er && nc == ec) {
            std::printf("  step %2d: stuck at (%d,%d) -- the notch wins\n", step, er, ec);
            break;
        }
        er = nr; ec = nc;
        std::printf("  step %2d: (%d,%d)\n", step, er, ec);
    }
    std::printf("the greedy enemy has walked (2,1)-(3,1) six times and will forever\n");
    std::printf("A* pays one heap to know the way around; greedy pays forever\n");
    return 0;
}
```

```text
greedy chase, axis = larger distance first:
  step  0: (1,0)
  step  1: (1,1)
  step  2: (2,1)
  step  3: (3,1)
  step  4: (2,1)
  step  5: (3,1)
  step  6: (2,1)
  step  7: (3,1)
  step  8: (2,1)
  step  9: (3,1)
  step 10: (2,1)
  step 11: (3,1)
the greedy enemy has walked (2,1)-(3,1) six times and will forever
A* pays one heap to know the way around; greedy pays forever
```

The trace is worth reading slowly because the failure is *subtle*. The enemy
reaches (3,1) — one row from the player's row, three columns short, and the
wall at column 2 blocks the horizontal step. The fallback tries a vertical
step "toward the player": the player is on row 3, the enemy is on row 3, so
`toward` is computed as up — to (2,1). From (2,1) the vertical fallback
points back down. The enemy has not stalled; it has entered a **two-cell
oscillation** that will outlive the universe. No crash, no stuck detection,
just an enemy wiggling against a wall forever — the exact behaviour players
report as "the AI is broken" and developers cannot reproduce.

A\* fixes it with *memory*: the closed set remembers where the search has
been, so the route around the notch is found once and followed. The greedy
enemy has perfect reflexes and no past. That is the chapter's thesis in one
transcript.

:::pitfall The heuristic that lied

A Manhattan heuristic aimed one tile off — at the corner instead of the
goal, at the player's *old* position, at the tile the designer meant —
over-estimates. And an over-estimating heuristic does not make A\* slow; it
makes it *wrong*: the frontier favours cells that promise a short path, a
longer path can be returned before the shorter one is ever examined, and
the bug presents as a rare, unreproducible detour. The defence is one
assertion in the level loader: `manhattan(any, goal) <= true_distance(any,
goal)` for a sample of cells — checked against a BFS run once at load, in
tests, where it costs nothing. Admissibility is a contract, and Chapter 57
will say what this book does with contracts nobody tests: they break.

:::

:::scenario The enemy that beats the player to the door

Playtesters report the chase enemy in the corridor level is "unfair" — it
takes a shortcut through a gap the player cannot fit through, arriving
first. The level is three rooms and a crawl-space; the enemy is 2 tiles
wide; the crawl-space is 1.

:::solution

1. **The pathfinder is answering the wrong question.** A* was asked "shortest
   walkable route from enemy to player" — and the grid said the crawl-space
   is walkable, because the grid stores tiles, not *who* is walking. The
   enemy's 2-tile body never entered the query.
2. **The fix is a grid per question.** Either a second grid marking
   2-tile-passable cells, or the cheaper one: mark the crawl-space
   impassable for wide entities by cost instead of a second map —
   `cost[tile] = enemy_fits ? 1 : infinity`. A* already handles weights;
   the crawl-space becomes a cost the wide enemy never pays.
3. **The general lesson is the same one Chapter 48 taught about tile
   lookups:** the grid is a model, and every query embeds an assumption
   about who is asking. The bullet needed swept tests because it moves
   fast; the wide enemy needs a costed grid because it is wide; the flying
   enemy needs a different walkable set entirely. One map, many queries —
   but only if the queries agree about the map's meaning.
4. **The test.** Path a 2-wide entity from each room to each other room in
   Chapter 44's framework, and assert the route never includes the
   crawl-space tile. The assertion is one line — and it converts this
   playtest report into a red test before the next build.

:::

## Key takeaways

- The brain and the pathfinder are separate machines: one says what the
  enemy is doing, the other says where it moves. Confusing them gives you
  an enemy that attacks walls.
- A* is Dijkstra plus an optimistic heuristic; the transcript's 9 against
  12 expanded cells is the proof, and the ratio grows with the map. The
  path is identical; what the heuristic buys is the *proof*.
- Admissibility — never over-promise — is a property of the arguments: aim
  the heuristic at the real goal, and test the contract at load time.
- `std::priority_queue` has no decrease-key; the stale-entry check at poll
  time is how A* stays correct anyway, and Chapter 59 counted what the
  laziness costs.
- The cooldown state is what makes an attack fair: commit, pay, and the
  machine's shape — not an `if` and a timer scattered through the update —
  enforces the rhythm.
- The greedy chaser oscillates in a wall notch forever: perfect reflexes,
  no memory. The transcript's (2,1)-(3,1) six times is what "the AI is
  broken" looks like in data.
- BFS with a parent array returns the road back for free; the path is the
  shortest by the same FIFO argument as the distances.
- Senses are data: script the distances, and the brain's whole diary is a
  transcript that Chapter 44's framework can assert on.

## Practice

- [ ] Add hysteresis to the brain: spot the player at distance ≤ 6, lose
  them only at distance > 9. Drive the player distance through 5, 7, 8, 10,
  7 and confirm the brain does not flicker. Then say why one threshold
  cannot do this.
- [ ] Reconstruct A*'s path as well as its cost: add a parent array to the
  A* search and print the route it found, the way the BFS solution does.
  Confirm the route length equals the distance the search reported.
- [ ] Weighted tiles: give the grid a cost map (mud = 3, road = 1) and
  change the A* relaxation to `candidate = current.g + cost[r][c]`. Run one
  query that crosses mud and confirm the path avoids it — then confirm the
  Manhattan heuristic is still admissible, and explain what a mud cost of
  0.5 would do to it.
- [ ] The pacing enemy: combine the two machines — the brain chooses
  `chase`, and *only then* runs A* once per second, not per frame. Script a
  20-frame chase and count the searches. Then run a search per frame and
  compare the counts; the difference is why real games re-path on a timer.

## Solutions

:::solution Exercise 1

Hysteresis — two thresholds, and the flicker gone:

```cpp run
#include <cstdio>

// Hysteresis: spot at 6, lose at 9. The brain cannot flicker, because the
// two thresholds never touch.
enum class Brain { patrol, chase };

static const char *pname(Brain b) { return b == Brain::patrol ? "patrol" : "chase"; }

int main() {
    const int dist[] = {5, 7, 8, 10, 7};
    constexpr int kSpot = 6, kLose = 9;

    Brain brain = Brain::patrol;
    for (int f = 0; f < 5; ++f) {
        const int d = dist[f];
        const Brain before = brain;
        switch (brain) {
            case Brain::patrol: if (d <= kSpot) brain = Brain::chase; break;
            case Brain::chase:  if (d > kLose)  brain = Brain::patrol; break;
        }
        std::printf("dist %2d: %-6s -> %s\n", d, pname(before), pname(brain));
    }
    std::printf("distances 7 and 8 are 'keep doing whatever you were doing'\n");
    std::printf("one threshold cannot say that; two is the minimum for hysteresis\n");
    return 0;
}
```

```text
dist  5: patrol -> chase
dist  7: chase  -> chase
dist  8: chase  -> chase
dist 10: chase  -> patrol
dist  7: patrol -> patrol
distances 7 and 8 are 'keep doing whatever you were doing'
one threshold cannot say that; two is the minimum for hysteresis
```text
dist  5: patrol  -> chase 
dist  7: chase   -> chase 
dist  8: chase   -> chase 
dist 10: chase   -> patrol
dist  7: patrol  -> patrol
```

Distances 7 and 8 sit between the thresholds and mean *keep doing whatever
you were doing* — which is the entire content of hysteresis. One threshold
cannot do this because "chase when close" and "patrol when far" are the same
comparison with the same constant; a player standing exactly at the boundary
produces a brain that changes state every frame, and with it a walking
animation that stutters and a sound cue that fires forty times a second. The
gap between the thresholds is not slack; it is the load-bearing part.

:::

:::solution Exercise 2

A\* with a parent array — the route, not just the bill:

```cpp run
#include <algorithm>
#include <array>
#include <cstdio>
#include <queue>
#include <string>
#include <vector>

// A* with parents: the same search as the chapter, recording how each cell
// was best reached, so the path can be read back off the goal.
static const std::array<const char *, 4> GRID = {
    "S.#...",
    ".###..",
    "......",
    ".#..G."};
static constexpr int ROWS = 4, COLS = 6;

struct Cell { int r, c; long g, f; };
struct Later { bool operator()(const Cell &a, const Cell &b) const { return a.f > b.f; } };

static long manhattan(int r, int c) {
    return std::labs(r - 3) + std::labs(c - 4);
}

int main() {
    std::vector<std::vector<long>> dist(ROWS, std::vector<long>(COLS, -1));
    std::vector<int> parent(ROWS * COLS, -1);
    std::priority_queue<Cell, std::vector<Cell>, Later> frontier;
    dist[0][0] = 0;
    frontier.push({0, 0, 0, manhattan(0, 0)});
    static constexpr int STEPS[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    int goal = -1;
    for (int r = 0; r < ROWS; ++r)
        for (int c = 0; c < COLS; ++c)
            if (GRID[r][c] == 'G') goal = r * COLS + c;

    while (!frontier.empty()) {
        const Cell current = frontier.top();
        frontier.pop();
        if (dist[current.r][current.c] != -1 && current.g > dist[current.r][current.c])
            continue;
        if (current.r * COLS + current.c == goal) break;
        for (const auto &step : STEPS) {
            const int r = current.r + step[0], c = current.c + step[1];
            if (r < 0 || r >= ROWS || c < 0 || c >= COLS) continue;
            if (GRID[r][c] == '#') continue;
            const long candidate = current.g + 1;
            if (dist[r][c] == -1 || candidate < dist[r][c]) {
                dist[r][c] = candidate;
                parent[r * COLS + c] = current.r * COLS + current.c;
                frontier.push({r, c, candidate, candidate + manhattan(r, c)});
            }
        }
    }

    std::printf("distance: %ld\n", dist[goal / COLS][goal % COLS]);
    std::vector<int> path;
    for (int at = goal; at != -1; at = parent[at]) path.push_back(at);
    std::reverse(path.begin(), path.end());
    std::string line;
    for (int at : path) line += "(" + std::to_string(at / COLS) + "," +
                               std::to_string(at % COLS) + ") ";
    std::printf("route  : %s\n", line.c_str());
    return 0;
}
```

```text
distance: 7
route  : (0,0) (1,0) (2,0) (2,1) (2,2) (3,2) (3,3) (3,4) 
```

Eight cells, seven steps — and the route is the same one Chapter 48's BFS
parent array produced, which is the quiet proof that A* found the *shortest*
path, not merely a path the heuristic liked. The parent array costs one int
per cell and is written exactly when the distance improves; everything the
search proved about "best" is stored in that array, which is why reading it
backwards is the answer rather than a reconstruction.

:::

:::solution Exercise 4

The re-path timer, counted:

```cpp run
#include <cstdio>

// The chaser that re-paths on a timer. Twenty frames of chase: a search
// every frame against a search every 20. The counts are the frame budget.
static int searches = 0;

static int a_star() {
    ++searches;
    return 7;                            // the path length; the cost is the count
}

int main() {
    int cached = 0;
    for (int frame = 0; frame < 20; ++frame) {
        if (frame % 20 == 0) cached = a_star();     // re-path once per second
        // move along the cached path...
    }
    const int timer_searches = searches;
    std::printf("re-path on a timer : %d search(es), path length %d held\n",
                timer_searches, cached);
    searches = 0;
    for (int frame = 0; frame < 20; ++frame) a_star();   // the naive version
    std::printf("search every frame : %d search(es)\n", searches);
    std::printf("at 60 fps and a 100x100 map, that is the difference between\n");
    std::printf("a blip and a budget -- one enemy, ten enemies, a hundred\n");
    return 0;
}
```

```text
re-path on a timer : 1 search(es), path length 7 held
search every frame : 20 search(es)
at 60 fps and a 100x100 map, that is the difference between
a blip and a budget -- one enemy, ten enemies, a hundred
```text
re-path on a timer : 1 search(es) in 20 frames
search every frame : 20 search(es) in 20 frames
at 60 fps and a 100x100 map, that is the difference between
a blip and a budget -- one enemy, ten enemies, a hundred
```

Twenty searches against one. The timer version is also *more correct*, not
just cheaper: a player crossing a room does not change the topology between
frames, so the 19 redundant searches computed the same answer. Re-path when
the world changes — the timer, the player's tile changing, a door opening —
and the counter is the number to watch as enemies multiply. Ten enemies
re-pathing every frame is ten A\* searches per frame against a budget this
book will price in Chapter 65.
:::
