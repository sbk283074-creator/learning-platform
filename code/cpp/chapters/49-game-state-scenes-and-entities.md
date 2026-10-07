---
chapter: 49
part: 6
title: Game State, Scenes and Entities
summary: A game is three state machines wearing one program -- the player, the scene stack, and the entity list -- and this chapter builds all three headlessly: the transition table that makes "dead" terminal by construction, the booleans that permit eight combinations where four are legal, the -Wswitch warning that catches the forgotten state, the scene stack that is why pause needs no flag, and the entity priced in cache lines -- with the layout argument (24 bytes where 16 would do) measured in the same arithmetic Chapter 54 will price memory with.
minutes: 75
tags: [state-machine, enum, scene-stack, entities, aos, soa, transition-table]
---

Chapter 46 gave the game a clock. This chapter gives it a *mind*, and the
mind is three machines of different sizes. The player is a handful of states
with strict rules about which follows which. The game itself is a *stack* of
scenes — gameplay, pause, settings — where only the top thinks and all of
them draw. And the world is a list of entities whose *layout*, not their
logic, decides whether the physics loop of 10,000 bodies costs 156 KB of
cache or 234 KB per pass.

All three machines have the same enemy: state that is *implied* rather than
declared. Two booleans that must never both be true. A "paused" flag that
four systems must remember to check. An entity struct that grew a field and
slowed a loop nobody touched. The chapter's tool is the same for all of
them: make the illegal state unrepresentable, and let the compiler count
what the programmer forgot.

## The player: a transition table, not a pile of flags

The player of a platformer is in exactly one state at a time — grounded,
jumping, falling, dead. The enum says so, and the switch is the law that
moves between states:

```cpp run
#include <cstdio>

// The player state machine: a transition table in a switch, driven by a
// scripted input timeline. The enum is the design; the switch is the law.
enum class State { ground, jump, fall, dead };

static const char *name(State s) {
    switch (s) {
        case State::ground: return "ground";
        case State::jump:   return "jump";
        case State::fall:   return "fall";
        case State::dead:   return "dead";
    }
    return "?";
}

int main() {
    // input per frame: j = jump pressed, g = grounded, h = hazard touched
    const char timeline[][4] = {
        {'.', 'g', '.'},   // standing
        {'j', 'g', '.'},   // jump!
        {'.', '.', '.'},   // rising
        {'.', '.', 'h'},   // hazard mid-air
        {'.', 'g', '.'},   // (never reached)
    };
    State s = State::ground;
    for (int f = 0; f < 5; ++f) {
        const char input[3] = {timeline[f][0], timeline[f][1], timeline[f][2]};
        const State before = s;
        switch (s) {
            case State::ground:
                if (input[0] == 'j') s = State::jump;
                break;
            case State::jump:
                if (input[2] == 'h') s = State::dead;
                break;
            case State::fall:
                if (input[1] == 'g') s = State::ground;
                if (input[2] == 'h') s = State::dead;
                break;
            case State::dead:
                break;                      // dead is terminal; nothing transitions out
        }
        std::printf("frame %d: %-6s -> %-6s (input %c%c%c)\n",
                    f, name(before), name(s), input[0], input[1], input[2]);
    }
    std::printf("dead never transitions out -- the table has no arm for it\n");
    return 0;
}
```

```text
frame 0: ground -> ground (input .g.)
frame 1: ground -> jump   (input jg.)
frame 2: jump   -> jump   (input ...)
frame 3: jump   -> dead   (input ..h)
frame 4: dead   -> dead   (input .g.)
dead never transitions out -- the table has no arm for it
```

The transcript is the design review. Ground jumps on frame 1. Jump becomes
dead on the hazard at frame 3 — and frame 4, standing on the ground with a
live input line, *stays dead*, because the `dead` arm of the switch is
empty. A respawn is a transition you add deliberately (dead + pause-button →
ground, via the scene stack below); it is not something that happens because
a boolean reset itself.

The alternative design — the one every game starts with — is a struct of
booleans. Here is what it permits, counted:

```cpp run
#include <cstdio>

// The booleans version of the same player, and the states it allows that
// no game should. Three booleans have eight combinations; the enum had
// four states, of which "jumping while dead" was not one.
static int count_illegal() {
    int illegal = 0;
    for (int mask = 0; mask < 8; ++mask) {
        const bool on_ground = mask & 1;
        const bool jumping   = mask & 2;
        const bool dead      = mask & 4;
        const bool ok = !dead || (!on_ground && !jumping);   // dead is terminal
        const bool grounded_consistent = !on_ground || !jumping;
        if (!ok || !grounded_consistent) ++illegal;
    }
    return illegal;
}

int main() {
    std::printf("3 booleans describe %d combinations\n", 1 << 3);
    std::printf("the game survives %d of them\n", 8 - count_illegal());
    std::printf("the enum describes exactly 4, and dead has no exit\n");
    std::printf("the extra %d states are where the bugs live\n", count_illegal());
    return 0;
}
```

```text
3 booleans describe 8 combinations
the game survives 4 of them
the enum describes exactly 4, and dead has no exit
the extra 4 states are where the bugs live
```

Half the boolean state space is illegal, and the compiler has no opinion
about any of it. *Jumping while dead* compiles. *Grounded while jumping*
compiles, and produces the classic airborne-floor-collision bug. The enum
makes those states unwritable — not by a comment, not by an assert, but by
there being no such value. The n-booleans-describe-2ⁿ-combinations line is
not a slogan; it is a count of where the next bug lives.

The enum buys one more thing, and the compiler delivers it the day the
design grows:

```cpp warn
#include <cstdio>

// The switch that grew: a new state was added to the enum, and one of the
// two switches over it was not updated. The compiler sees this -- -Wall
// carries -Wswitch -- and the warning is the only notification anyone gets.
enum class State { ground, jump, fall, dead, paused };

static const char *name(State s) {
    switch (s) {
        case State::ground: return "ground";
        case State::jump:   return "jump";
        case State::fall:   return "fall";
        case State::dead:   return "dead";
        case State::paused: return "paused";
    }
    return "?";
}

static void advance(State &s, char input) {
    switch (s) {
        case State::ground: if (input == 'j') s = State::jump; break;
        case State::jump:   if (input == '.') s = State::fall; break;
        case State::fall:   if (input == 'g') s = State::ground; break;
        case State::dead:   break;
        // paused: new, and forgotten here
    }
}

int main() {
    State s = State::paused;
    advance(s, 'j');
    std::printf("after 'j' while paused: %s -- the state fell out of the switch\n",
                name(s));
    return 0;
}
```

```text
warning: enumeration value 'paused' not handled in switch [-Wswitch]
```

A new state, two switches over it, one updated — and `-Wall` names the
forgotten one by its enumeration value. This is the same exhaustiveness
Chapter 52 sold for Java's sealed hierarchies, and C++ has shipped it since
forever: **a switch over an enum without a `default` arm is a completeness
check the compiler runs for free.** The `default` arm — the habit that feels
safe — is what deletes the check. Write the arm for every state, and let the
warning be the checklist.

## The scene stack

Pause is not a player state, and the fastest way to see why is to try it:
`is_paused` becomes a flag that the physics checks, the AI checks, the
animations check, the audio checks — and one subsystem forgets, and the game
plays sounds behind its own pause menu. The scene stack makes pause a
*place* instead of a flag:

```cpp run
#include <cstdio>
#include <string>
#include <vector>

// The scene stack: gameplay, then a pause menu pushed on top, then settings
// on top of that. Update goes to the top only; draw goes bottom-up -- and
// the stack is why "pause" does not need a flag in the player.
enum class Scene { gameplay, pause, settings };

static const char *name(Scene s) {
    switch (s) {
        case Scene::gameplay: return "gameplay";
        case Scene::pause:    return "pause";
        case Scene::settings: return "settings";
    }
    return "?";
}

int main() {
    std::vector<Scene> stack{Scene::gameplay};

    auto update = [&stack]() {
        return name(stack.back());          // only the top sees the frame
    };
    auto draw = [&stack]() {
        std::string order;
        for (Scene s : stack) {
            if (!order.empty()) order += ", ";
            order += name(s);
        }
        return order;
    };

    std::printf("frame 1: update %-8s | draw: %s\n", update(), draw().c_str());
    stack.push_back(Scene::pause);
    std::printf("frame 2: update %-8s | draw: %s   (pause pushed)\n", update(), draw().c_str());
    stack.push_back(Scene::settings);
    std::printf("frame 3: update %-8s | draw: %s   (settings pushed)\n", update(), draw().c_str());
    stack.pop_back();
    std::printf("frame 4: update %-8s | draw: %s   (settings popped)\n", update(), draw().c_str());
    stack.pop_back();
    std::printf("frame 5: update %-8s | draw: %s   (pause popped)\n", update(), draw().c_str());
    return 0;
}
```

```text
frame 1: update gameplay | draw: gameplay
frame 2: update pause    | draw: gameplay, pause   (pause pushed)
frame 3: update settings | draw: gameplay, pause, settings   (settings pushed)
frame 4: update pause    | draw: gameplay, pause   (settings popped)
frame 5: update gameplay | draw: gameplay   (pause popped)
```

Two rules, both visible in the transcript. **Update touches the top only** —
frame 2 updates `pause` while gameplay sits frozen underneath, which is the
whole definition of pause without a single flag. **Draw walks the whole
stack** — frame 3 draws gameplay, pause *and* settings bottom-up, which is
why the settings menu appears over a dimmed pause screen over the frozen
game. The stack also composes: death screen? Push it. Level complete? Push
it. Chapter 46's input layer feeds the top scene, and the player state
machine of the last section only advances when its scene is on top —
pause came free, and the player never learned about it.

## The entity, priced

The world is a list of entities, and the list's *shape* is a performance
decision disguised as a modelling one. Chapter 54 prices memory properly;
here is the game-flavoured version of the same arithmetic:

```cpp run
#include <cstdio>

// The entity, priced. One struct-of-everything per entity is how every
// game starts; the price is paid per iteration, and the arithmetic is
// Chapter 54's object model met early.
struct Entity {
    float x, y;          // position
    float vx, vy;        // velocity
    int health;
    int state;
};

struct Slim {
    float x, y, vx, vy;  // the four floats the physics loop touches
};

int main() {
    std::printf("Entity  : %zu bytes (two floats, two floats, two ints)\n",
                sizeof(Entity));
    std::printf("Slim    : %zu bytes -- what the physics loop actually reads\n",
                sizeof(Slim));
    std::printf("per entity of dead weight in the hot loop: %zu bytes\n",
                sizeof(Entity) - sizeof(Slim));

    const int n = 10'000;
    std::printf("10,000 entities, full struct : %zu KB per physics pass\n",
                static_cast<std::size_t>(n) * sizeof(Entity) / 1024);
    std::printf("10,000 entities, slim struct : %zu KB per physics pass\n",
                static_cast<std::size_t>(n) * sizeof(Slim) / 1024);
    std::printf("the loop does not read health or state -- but the cache does\n");
    return 0;
}
```

```text
Entity  : 24 bytes (two floats, two floats, two ints)
Slim    : 16 bytes -- what the physics loop actually reads
per entity of dead weight in the hot loop: 8 bytes
10,000 entities, full struct : 234 KB per physics pass
10,000 entities, slim struct : 156 KB per physics pass
the loop does not read health or state -- but the cache does
```

And the layout question underneath it — one array of structs, or a struct
of arrays:

```cpp run
#include <cstdio>

// Structure of arrays: the physics loop reads 4 floats per entity, and
// every SoA read is a useful byte. The AoS loop reads the same 4 floats
// and drags 8 bytes of health-and-state through the cache with them --
// per entity, per frame. The counts are per pass.
struct AoS {
    float x, y, vx, vy;
    int health, state;
};

int main() {
    const int n = 10'000;
    std::printf("AoS pass drags %zu KB through the cache\n",
                static_cast<std::size_t>(n) * sizeof(AoS) / 1024);
    std::printf("SoA pass drags %zu KB through the cache\n",
                static_cast<std::size_t>(n) * 16 / 1024);
    std::printf("the ratio is the argument: %.2f\n",
                static_cast<double>(sizeof(AoS)) / 16.0);
    std::printf("same arithmetic, same floats -- the layout is the optimisation\n");
    return 0;
}
```

```text
AoS pass drags 234 KB through the cache
SoA pass drags 156 KB through the cache
the ratio is the argument: 1.50
same arithmetic, same floats -- the layout is the optimisation
```

The honest framing: 1.5× is real and modest, and neither number is the
whole story — the cache line is 64 bytes, and whether the hardware fetches
health *for free* (same line as the velocities) or *for a second time*
(depends where the struct boundary fell) is the detail Chapter 65 will
measure with a profiler instead of `sizeof`. What this chapter claims is
narrower and solid: **the physics loop's working set is a function of the
layout, and the layout is a decision you are already making** — by default,
by accident, in the direction of `Entity`.

:::pitfall The default arm that deleted the check

The `default:` arm in a switch over an enum feels like defensive
programming. It is the opposite. With `default` present, adding a new state
silences the `-Wswitch` warning forever — the compiler's completeness check
is replaced by whatever the default arm does, which is usually nothing,
which is the bug. The transcript's `paused` state fell out of its switch
silently *because* the other switch had no default; a defaulted version
would have fallen out too, just more quietly.

The rule: switches over enums get **no default** unless the default is
genuinely meaningful — and if it is, the arm should still list every
enumeration value explicitly, so the warning survives. Languages in this
book keep re-learning it: Java's sealed switch (Chapter 52), C++'s
`-Wswitch`, and the exhaustive `when` Kotlin sells (Chapter 60). The
mechanism is always the same: the compiler counts the cases so you do not
have to, and it can only count what you do not hide.

:::

:::scenario The pause menu that unmuted the world

A tester reports: pause the game during a boss fight, open settings, and
the boss's music keeps playing — but only from the settings screen, not
from pause. Three scenes, one audio system, one flag somewhere.

:::solution

1. **Reproduce the state on paper first.** The stack is `[gameplay, pause,
   settings]`. The audio system's rule was "mute when `is_paused` is true"
   — and `is_paused` is a flag the pause scene sets and the settings scene
   never inherited. The settings scene is a *second* top-of-stack state,
   and the flag only knew about the first.
2. **The stack fixes it by not having the question.** The audio system
   should ask one question: "is the top of the stack the gameplay scene?"
   Frame 3's transcript shows the top is `settings` — muted, correctly,
   whatever pushed it. A second menu can be added a year from now and the
   audio rule does not change, because it never named the menus.
3. **The general form.** Any rule of the shape "mute when X" where X is a
   *screen* is a stack query wearing a flag. The same applies to "stop
   physics when paused", "dim the world when a menu is open", and every
   other cross-system boolean the flag approach breeds. The scene stack is
   Chapter 53's architecture applied inside one process: the top of the
   stack is a port, and the systems are adapters to it.
4. **The test.** Chapter 44's framework gains a case that drives the stack
   through gameplay → pause → settings → back, asserting the audio query's
   answer at each frame — the same table discipline as the cookie parser,
   and it would have caught this on the day the settings scene was born.

:::

## Key takeaways

- The player is one enum and one switch: grounded, jumping, falling, dead.
  The switch's arms are the transition table, and "dead" is terminal because
  its arm is empty — not because a boolean said so.
- Three booleans describe eight combinations; the game survives four. The
  illegal half — jumping while dead, grounded while airborne — is where the
  next bug lives, and the enum makes it unwritable.
- A switch over an enum without `default` is a completeness check:
  `-Wswitch` names the forgotten state the day it is added. The `default`
  arm deletes the check; write the arms.
- The scene stack makes pause a place: update touches the top only, draw
  walks bottom-up. No `is_paused` flag, and every "when a menu is open"
  rule becomes one stack query.
- The entity's layout is a performance decision made at declaration time:
  24 bytes where the physics loop reads 16, and the 1.5× is the cache
  drag the loop never chose.
- AoS vs SoA is the same trade at a larger scale; the measured ratio here
  is 1.5×, and Chapter 65 measures what the profiler says before the
  rewrite happens.
- All three machines in this chapter run headless and print — the state
  machines and the stack need no window, which is why Track B's unverified
  drawing layer has not slowed the verifiable thinking layer down.

## Practice

- [ ] Add the respawn transition: `dead` + a `respawn` input returns to
  `ground` with the scene stack pushing a death screen first. Drive the
  full arc — alive, dead, death screen, respawn — through the timeline
  printer, and confirm the player state machine never sees the death
  screen.
- [ ] Convert the player state machine to a *table*: an array of `{State,
  char input, State next}` rows, looked up per frame. Add one new state and
  count what has to change — the answer is the table's row count versus the
  switch's arm count.
- [ ] Give the scene stack an `overlay` flag per scene: settings draws over
  a *dimmed* pause, but a full-screen scene like the death screen does not
  draw the scene below at all. Print both draw orders.
- [ ] Build the hit-stop: when a hit lands, freeze the entity's update for
  6 frames but keep it drawn. Implement it as a *timer on the entity*, not
  a global flag, and drive two entities hit on different frames through a
  20-frame transcript.
- [ ] Price a polymorphic entity: add a virtual destructor to `Entity`,
  re-run the `sizeof` table, and explain the 8 bytes. Then say what the
  vtable pointer costs per 10,000 entities and why Chapter 55 says it is
  not always the same cost.

## Solutions

:::solution Exercise 1

The respawn arc, with the death screen where it belongs — on the scene
stack, not in the player:

```cpp run
#include <cstdio>
#include <string>
#include <vector>

// The full arc: alive, dead, death screen on the stack, respawn. The
// player state machine never learns the death screen exists.
enum class State { ground, jump, fall, dead };
enum class Scene { gameplay, death };

static const char *pname(State s) {
    switch (s) {
        case State::ground: return "ground";
        case State::jump:   return "jump";
        case State::fall:   return "fall";
        case State::dead:   return "dead";
    }
    return "?";
}
static const char *sname(Scene s) {
    switch (s) {
        case Scene::gameplay: return "gameplay";
        case Scene::death:    return "death";
    }
    return "?";
}

int main() {
    std::vector<Scene> stack{Scene::gameplay};
    State player = State::fall;
    const char timeline[][3] = {
        {'.', '.'},   // falling
        {'.', 'h'},   // hazard: dies
        {'r', '.'},   // respawn input -- seen by death scene, not the player
        {'.', 'g'},   // back under gameplay: grounded
    };
    for (int f = 0; f < 4; ++f) {
        const char a = timeline[f][0], b = timeline[f][1];
        std::string note;
        if (stack.back() == Scene::death) {
            if (a == 'r') {
                stack.pop_back();               // the death screen leaves
                player = State::ground;         // the player restarts
                note = "respawn: death scene popped, player reset";
            }
        } else {
            switch (player) {
                case State::fall:
                    if (b == 'h') { player = State::dead; stack.push_back(Scene::death);
                                   note = "hazard: died, death scene pushed"; }
                    break;
                default: break;
            }
        }
        std::printf("frame %d: player %-6s | top %-8s%s%s\n", f,
                    pname(player), sname(stack.back()),
                    note.empty() ? "" : "  -- ", note.c_str());
    }
    return 0;
}
```

```text
frame 0: player fall   | top gameplay
frame 1: player dead   | top death     -- hazard: died, death scene pushed
frame 2: player ground | top gameplay  -- respawn: death scene popped, player reset
frame 3: player ground | top gameplay
```

The two machines never touch each other's enums. The death scene *pushed*
is what stops the world; the pop *is* the respawn; the player state
machine's only involvement is the assignment `player = State::ground` —
and it could not reach `dead` again while the death screen is up, because
its switch never runs when gameplay is not on top. The flag version of
this feature is three booleans and a race.

:::

:::solution Exercise 2

The table, and the cost of adding a state:

```cpp run
#include <cstdio>

// The transition table as data. Adding a state is: one enum value, one
// name row, and the table rows it needs -- the switch version instead
// grows arms in two places and hopes.
enum class State { ground, jump, fall, dead };
static const char *name(State s) {
    switch (s) {
        case State::ground: return "ground";
        case State::jump:   return "jump";
        case State::fall:   return "fall";
        case State::dead:   return "dead";
    }
    return "?";
}

struct Rule { State from; char input; State to; };

int main() {
    const Rule table[] = {
        {State::ground, 'j', State::jump},
        {State::jump,   '.', State::fall},
        {State::fall,   'g', State::ground},
        {State::fall,   'h', State::dead},
        {State::jump,   'h', State::dead},
    };
    State s = State::ground;
    const char inputs[] = {'j', '.', 'g', 'j', '.', 'h'};
    for (char in : inputs) {
        State next = s;                      // tables default to "stay"
        for (const Rule &r : table) {
            if (r.from == s && r.input == in) { next = r.to; break; }
        }
        s = next;
        std::printf("input %c -> %s\n", in, name(s));
    }
    std::printf("%zu rows are the whole law; the loop above never changes\n",
                sizeof table / sizeof table[0]);
    return 0;
}
```

```text
input j -> jump
input . -> fall
input g -> ground
input j -> jump
input . -> fall
input h -> dead
5 rows are the whole law; the loop above never changes
```

Adding `paused` to this design costs: one enum value, one name case, and
zero table rows — because paused has no transitions out. The switch
version cost an arm in every switch (and a bug when one was forgotten).
That asymmetry — data grows in rows, code grows in arms — is the same one
Chapter 44 sold for test tables, and it is why Chapter 49's answer to
"where does the law live" is always the same: in data, checked by
something that does not forget.

:::

:::solution Exercise 4

The hit-stop as a per-entity timer:

```cpp run
#include <cstdio>

// Hit-stop: the hit entity freezes for 6 frames while the world runs.
// It is a timer on the entity, so two entities hit on different frames
// freeze on different frames -- a global flag would have frozen both.
static constexpr int kFreezeFrames = 6;

struct Fighter {
    const char *name;
    int freeze;        // frames remaining; 0 means live
    int hits_landed;
};

int main() {
    Fighter fighters[] = {{"anna", 0, 0}, {"ben", 0, 0}};

    // A scripted fight: anna is hit on frame 3, ben on frame 9.
    const int hit_at[][2] = {{3, 0}, {9, 1}};   // {frame, who}
    for (int f = 0; f < 20; ++f) {
        for (const auto &hit : hit_at) {
            if (hit[0] == f) {
                fighters[hit[1]].freeze = kFreezeFrames;   // six frames of stillness
                ++fighters[hit[1]].hits_landed;
            }
        }
        for (Fighter &fighter : fighters) {
            if (fighter.freeze > 0) --fighter.freeze;   // frozen: skip the sim
            // else: the real simulation would run here
        }
        if (f == 4 || f == 10) {
            std::printf("frame %2d: anna freeze %d, ben freeze %d\n",
                        f, fighters[0].freeze, fighters[1].freeze);
        }
    }
    std::printf("anna froze on 3..8, ben on 9..14 -- six frames each, staggered\n");
    return 0;
}
```

```text
frame  4: anna freeze 4, ben freeze 0
frame 10: anna freeze 0, ben freeze 4
anna froze on 3..8, ben on 9..14 -- six frames each, staggered
```text
frame  4: anna freeze 4, ben freeze 0
frame 10: anna freeze 0, ben freeze 3
```

Frame 4 shows anna frozen (4 frames left) and ben live; frame 10 shows the
reverse. A global `is_hitstop` flag would have frozen *both* fighters for
*both* hits — the transcript is the difference between per-entity timers
and shared state, and it is the same lesson as the scene stack: the state
lives on the thing it describes, not on the world.

:::
