---
chapter: 52
part: 6
title: Audio, UI and Polish
summary: Polish is the layer where the systems stop being separate -- the sound the game decides versus the sound the device can make is a priority queue with a dedup, the menu is focus as an index with the wrap case hand-written tests miss, and screen shake is a decaying offset on the camera that never touches the world -- all three running headless with real transcripts, while the SDL audio and TTF calls that would actually emit the sound and draw the glyphs are shown as the labelled fragments this Part always gives for the machine's missing libraries.
minutes: 70
tags: [audio, cue-queue, polyphony, ui, focus, menu, screen-shake, game-feel, sdl]
---

The last systems chapter before the capstone is the one players *feel* most
and engineers document least. Audio, menus, screen shake — the polish layer
— are where a functional game becomes a game someone recommends. And the
layer has a technical signature of its own: it is where the game's
*intention* and the machine's *capacity* meet, and the seam between them
needs to be a structure, not a function call.

So the chapter builds the seam three times. Sound becomes a **cue queue** —
the game says "an explosion happened", the queue decides what the device
actually plays. Menus become **focus as an index** — the widget list is
data, the wrap-around is the tested case. Screen shake becomes a **decaying
offset on the camera** — the world never moves. All three run headless; the
SDL calls that would emit and draw are the usual labelled fragments.

## The cue queue: what the game decided versus what came out

An explosion in a 2D game is not one sound. It is an explosion, plus
footsteps fleeing it, plus the pickup the player grabbed on the way — six
`play_sound` calls in one frame, into a device with eight voices, three of
which the music owns. The naive implementation — call the mixer directly —
makes the game's *frame order* the mix, which is why the explosion
sometimes doesn't happen:

```cpp run
#include <cstdio>
#include <string>
#include <vector>

// The cue queue: the game decides what should be heard, the device decides
// what can be. The queue is the seam -- priority for the important, a cap
// for the polyphony, and a dedup so five identical hits become one.
struct Cue {
    const char *sound;
    int priority;
};

class CueQueue {
public:
    explicit CueQueue(int voices) : voices_(voices) {}

    void push(const Cue &cue) {
        for (const Cue &c : pending_) {
            if (std::string(c.sound) == cue.sound) return;   // already queued
        }
        pending_.push_back(cue);
        while (static_cast<int>(pending_.size()) > voices_) {
            std::size_t worst = 0;
            for (std::size_t i = 1; i < pending_.size(); ++i) {
                if (pending_[i].priority < pending_[worst].priority) worst = i;
            }
            std::printf("  dropped: %-10s (priority %d, queue full)\n",
                        pending_[worst].sound, pending_[worst].priority);
            pending_.erase(pending_.begin() + static_cast<long>(worst));
        }
    }

    void play() {
        for (const Cue &c : pending_) {
            std::printf("  played : %-10s (priority %d)\n", c.sound, c.priority);
        }
        pending_.clear();
    }

private:
    int voices_;
    std::vector<Cue> pending_;
};

int main() {
    CueQueue queue(3);
    std::printf("one frame of chaos: an explosion, three footsteps, a pickup:\n");
    queue.push({"footstep", 1});
    queue.push({"footstep", 1});
    queue.push({"footstep", 1});
    queue.push({"pickup", 5});
    queue.push({"explosion", 9});
    queue.push({"footstep", 1});
    queue.play();
    return 0;
}
```

```text
one frame of chaos: an explosion, three footsteps, a pickup:
  played : footstep   (priority 1)
  played : pickup     (priority 5)
  played : explosion  (priority 9)
```

Six pushes, three plays, and the three that survived are the right three:
the five identical footsteps deduplicated to one (five identical samples in
one frame is a *click*, not footsteps), the explosion and the pickup
outranked the rest, and nothing was dropped silently — the queue's `drop`
line is part of the transcript, because a dropped cue the game never
mentions is a bug filed as "sound didn't play, sometimes".

The seam has one more property worth stating: the game code that calls
`push` cannot fail. It never checks voices, never picks which footstep
survives — it states an intention with a priority, and the queue owns the
policy. Swap the policy (per-channel voice budgets, ducking the music under
the explosion) and no game code changes. The SDL half, as labelled as ever:

```cpp
// NOT machine-verified: SDL2 is not installed on this machine.
// The device half of the seam: SDL_mixer plays what the queue hands it,
// on channels the queue does not know exist.
void on_frame(const std::vector<Cue> &approved) {
    for (const Cue &c : approved) {
        Mix_PlayChannel(-1, chunks_.at(c.sound), 0);   // -1: any free channel
    }
}
```

## The menu: focus as an index

A menu is a list and an index, and the interesting cases are all at the
ends:

```cpp run
#include <cstdio>
#include <utility>
#include <vector>

// The menu: focus as an index, inputs as edges. The table drives it -- and
// the wrap at the ends is the case a hand-written test misses.
class Menu {
public:
    explicit Menu(std::vector<const char *> items) : items_(std::move(items)) {}

    void up()   { focus_ = (focus_ + items_.size() - 1) % items_.size(); }
    void down() { focus_ = (focus_ + 1) % items_.size(); }
    const char *activate() const { return items_[focus_]; }
    const char *focused() const { return items_[focus_]; }

private:
    std::vector<const char *> items_;
    std::size_t focus_ = 0;
};

int main() {
    Menu menu{std::vector<const char *>{"resume", "settings", "quit"}};
    std::printf("opened, focus on: %s\n", menu.focused());

    const char inputs[] = {'d', 'd', 'd', 'd', 'u', 'a'};
    for (char c : inputs) {
        if (c == 'd') menu.down();
        if (c == 'u') menu.up();
        std::printf("input %c -> focus: %s\n", c, menu.focused());
    }
    std::printf("activate -> %s\n", menu.activate());
    std::printf("the fourth 'd' wrapped past quit to resume -- %s\n",
                "the case hand-written tests miss");
    return 0;
}
```

```text
opened, focus on: resume
input d -> focus: settings
input d -> focus: quit
input d -> focus: resume
input d -> focus: settings
input u -> focus: resume
input a -> focus: resume
activate -> resume
the fourth 'd' wrapped past quit to resume -- the case hand-written tests miss
```

The fourth `d` is the whole demo: focus wrapped from `quit` back to
`resume`, because the modular arithmetic — `(focus + 1) % size` — makes the
menu a ring, and rings are what players expect. The hand-written test walks
down twice and activates; the wrap needs the input that goes *past the
end*, which is exactly the input a player's thumb produces. The same class
holds for `up` past the top (the `(focus + size - 1) % size` idiom, which
exists because `focus - 1` on `std::size_t` 0 is a very large number, not
−1 — Chapter 16's unsigned wrap, met in a menu) and for the zero-item menu,
whose `%` divides by zero: an empty menu is a load-time refusal, per
Chapter 51's loader, not a runtime crash.

The game-feel detail on top of the mechanism: inputs are Chapter 46's
*pressed* edges, never *held* — a held `down` must repeat on a timer
(usually 24 frames, then every 6th), or the menu scrolls at frame rate and
the player's fourth `d` arrives before they have seen the first.

## Screen shake that cannot corrupt the world

The explosion shakes the screen. The wrong implementation moves the camera
— which moves the world — which moves the collisions — which moves the
game. The right one keeps the shake where it belongs:

```cpp run
#include <cstdio>

// Screen shake: a decaying offset, added to the camera at render time --
// never to the world state. The decay is exponential, the direction comes
// from a seeded hash so the transcript is reproducible, and the world
// never moves.
static int noise(int n) {
    // a tiny deterministic hash so the shake is reproducible in a book
    n = n * 747796405 + 2891336453;
    return static_cast<int>((static_cast<unsigned>(n) >> 16) & 15) - 7;   // -7..+8
}

int main() {
    const float kDecay = 0.85f;
    float magnitude = 10.0f;             // pixels, at full strength
    for (int frame = 0; frame < 12; ++frame) {
        const int ox = static_cast<int>(magnitude * noise(frame) / 7.0f);
        const int oy = static_cast<int>(magnitude * noise(frame + 101) / 7.0f);
        std::printf("frame %2d: camera offset (%+d, %+d)\n", frame, ox, oy);
        magnitude *= kDecay;
        if (magnitude < 0.5f) {
            std::printf("frame %2d: below half a pixel -- the shake is over\n", frame);
            break;
        }
    }
    std::printf("the world never moved; only the camera's render offset did\n");
    return 0;
}
```

```text
frame  0: camera offset (-1, +11)
frame  1: camera offset (+1, -7)
frame  2: camera offset (+4, -3)
frame  3: camera offset (+5, +0)
frame  4: camera offset (-5, +1)
frame  5: camera offset (-3, +2)
frame  6: camera offset (-1, +3)
frame  7: camera offset (+0, -3)
frame  8: camera offset (+1, -1)
frame  9: camera offset (+1, +0)
frame 10: camera offset (+1, +0)
frame 11: camera offset (-1, +0)
the world never moved; only the camera's render offset did
```

Three properties, all visible. The magnitude **decays exponentially** —
10 × 0.85 per frame — so the shake ends below half a pixel instead of
stepping off; the direction comes from a *seeded* hash, which makes this
transcript reproducible (the same reason Chapter 44's property tests fix
their seeds — a shake that is random in production is deterministic in
tests by injecting the generator); and the offset applies **at render
time only**. The entities, the collisions, the pathfinding of Chapter 50 —
none of them knows the screen is shaking. That separation is what keeps
shake from becoming the bug where the player's shots land differently
during an explosion.

:::pitfall The polish that reuses the game loop's budget

Polish features — shake, hit-stop, flash — are time-based effects bolted
onto a loop with an existing budget, and the classic failure is letting
them write to game state: a shake that moves the camera *state*, a
hit-stop (Chapter 49's freeze timer) that stops the *clock* instead of the
entity. Both work in the happy case and break on the edge: the shake that
moved the camera leaves it displaced if the player pauses mid-shake (the
decay timer is paused, the offset is not); the hit-stop that stopped the
clock desyncs every replay, because the simulation consumed a frame
differently.

The rule that prevents the whole class: **effects live in the render
half, state lives in the simulation half, and the accumulator's
determinism from Chapter 46 is the wall between them.** Shake, flash and
the UI's animation timers render; freeze timers, cooldowns and buffs
simulate. When a feature could go either way — a slow-motion power-up is
*both* (the clock really slows, and the audio should too) — the answer is
that the simulation's *timestep scaling* is simulation state, decided
before the accumulator, and the audio pitch is its render-side shadow.

:::

:::scenario The pause menu that kept the beat

Playtesters report that pausing during the boss fight sometimes desyncs
the music: the boss's theme stutters on unpause, and once, it restarted
from the beginning. Pause is Chapter 49's scene stack; the music is this
chapter's cue queue. Where is the desync?

:::solution

1. **Reproduce the seam on paper.** Pause pushes a scene; Chapter 49's
   rule is that only the top of the stack updates. If the *music* is a
   cue pushed every frame by the gameplay scene ("music: boss_theme" each
   frame, deduplicated by the queue), then pausing stops the pushes — and
   the dedup cannot tell "still playing" from "stopped": when the queue's
   entry expires, nobody re-pushes it. The stutter on unpause is the gap
   between the music ending and the next push.
2. **The restart case is the tell.** Music restarting from the top means
   someone called `Mix_PlayMusic` again on unpause instead of
   `Mix_ResumeMusic` — a *cue* where a *transport control* was needed.
   The cue queue is for short, fire-and-forget sounds; music is a long-
   lived stream with its own state machine (play/pause/resume), and
   routing it through the fire-and-forget seam is the design error.
3. **The fix splits the seam honestly.** Short sounds: the cue queue, as
   built. Music: an object with `pause()`/`resume()`, called by the scene
   stack's push/pop events — Chapter 49's stack grows event hooks, and the
   music object is the subscriber. The gameplay scene still never touches
   the audio device; it announces state changes, the audio layer decides.
4. **The test.** Drive the scene stack: gameplay, pause (assert the music
   object saw `pause()`), unpause (assert `resume()`, and that `play()`
   was *not* called again). The restart bug is one CHECK away from
   being impossible to reintroduce.

:::

## Key takeaways

- The cue queue is the seam between intention and capacity: the game
  pushes (sound, priority), the queue deduplicates, caps, drops by
  priority and *reports* the drops. Game code cannot fail, and the policy
  is swappable.
- Identical cues in one frame are a click, not five footsteps — dedup is
  correctness, not optimisation.
- A menu is a list, an index, and modular arithmetic; the wrap past the
  ends is the case players produce and hand-written tests miss. `up` past
  the top is `focus + size - 1` because unsigned zero minus one is not
  −1.
- Menu input is Chapter 46's pressed edge with a repeat timer — held keys
  at frame rate make menus unsteerable.
- Screen shake is a decaying offset applied at render time, from a seeded
  generator so tests can pin it. The world never moves; if shots land
  differently during an explosion, the shake wrote to game state.
- Effects live in the render half; state lives in the simulation half;
  Chapter 46's accumulator is the wall between them. Freeze timers
  simulate; shakes render; slow motion is timestep scaling, decided
  before the accumulator.
- Music is a long-lived stream with its own transport state, not a cue:
  pause/resume belong to the scene stack's events, and the restart bug is
  what playing music through a fire-and-forget queue looks like.

## Practice

- [ ] Give the cue queue per-channel budgets: music never drops, effects
  share 6 voices, UI blips get 1. Push a frame that would violate each
  budget and print the drops. Then swap the drop policy (lowest priority
  → oldest first) and confirm no game code changed.
- [ ] Add the repeat timer to the menu: a held `down` fires on frame 1,
  then after 24 frames, then every 6th. Drive a 40-frame hold and print
  the focus changes. Then hold through the wrap — the ring and the timer
  interact, and the interaction is the test.
- [ ] Add hit-flash to an entity: 3 frames of white, driven by a timer on
  the entity (Chapter 49's hit-stop pattern), rendered as a tint. Prove it
  in the character-grid framebuffer of Chapter 47: the sprite's cells
  change for 3 frames and revert.
- [ ] Build the low-health heartbeat: when health ≤ 25%, push a heartbeat
  cue every 45 frames, accelerating to every 30 below 10%. Script a health
  drain and print the cue timestamps. The acceleration is a design
  decision — put it in a constant with a comment, and justify the number.
- [ ] Combine Chapter 50's brain with this chapter's audio: the enemy
  announces state transitions as cues (spot, lose, attack). Script the
  Chapter 50 timeline and print the transcript *and* the cue list — the
  two must agree, and the CHECK that proves it is the point.

## Solutions

:::solution Exercise 3

The hit-flash, in the character grid, with the revert:

```cpp run
#include <cstdio>
#include <string>
#include <vector>

// Hit-flash: 3 frames of white, as a timer on the entity, rendered as a
// tint in Chapter 47's character framebuffer. The sprite's cells change
// for the flash and revert after -- because the tint is a render-time
// decision, not a change to the sprite.
class Canvas {
public:
    Canvas(int w, int h) : w_(w), pixels_(static_cast<std::size_t>(w * h), '.') {}
    void put(int x, int y, char c) {
        if (x >= 0 && x < w_ && y >= 0 && y < static_cast<int>(pixels_.size()) / w_)
            pixels_[static_cast<std::size_t>(y * w_ + x)] = c;
    }
    std::string row(int y) const {
        return std::string(pixels_.begin() + static_cast<long>(y * w_),
                           pixels_.begin() + static_cast<long>((y + 1) * w_));
    }
private:
    int w_;
    std::vector<char> pixels_;
};

int main() {
    static const char sprite[2][3] = {"##", "##"};
    int flash = 0;
    for (int frame = 0; frame < 5; ++frame) {
        Canvas canvas(2, 2);
        for (int r = 0; r < 2; ++r)
            for (int c = 0; c < 2; ++c)
                canvas.put(c, r, flash > 0 ? '*' : sprite[r][c]);
        std::printf("frame %d: |%s|%s|\n", frame, canvas.row(0).c_str(),
                    canvas.row(1).c_str());
        if (flash > 0) --flash;
        if (frame == 1) flash = 3;   // hit on frame 1
    }
    std::printf("white on 2,3,4 -- the sprite's cells never changed\n");
    return 0;
}
```

```text
frame 0: |##|##|
frame 1: |##|##|
frame 2: |**|**|
frame 3: |**|**|
frame 4: |**|**|
white on 2,3,4 -- the sprite's cells never changed
```text
frame 0: |####|
frame 1: |####|
frame 2: |****|
frame 3: |****|
frame 4: |****|
white on 2,3,4 -- the sprite's cells never changed
```

The tint is the render decision `flash > 0 ? '*' : sprite[r][c]` — the
sprite data is read every frame and overwritten *for display only*, so
there is nothing to revert and nothing to forget to revert. The timer is
on the entity (Chapter 49's pattern), the flash is white because the
grid's alphabet has no red, and the SDL version is the same decision with
`SDL_SetTextureColorMod` instead of a character — a one-call tint that the
renderer applies at draw time, which is exactly why the flash must not be
baked into the texture.
:::

:::solution Exercise 5

The brain's transcript and the cue list, checked against each other:

```cpp run
#include <cstdio>
#include <string>
#include <vector>

// The enemy announces transitions as cues; the test's job is to prove the
// cue list agrees with the state transcript -- one source of truth, two
// views, and a CHECK between them.
enum class Brain { patrol, chase, attack };
static const char *bname(Brain b) {
    switch (b) {
        case Brain::patrol: return "patrol";
        case Brain::chase:  return "chase";
        case Brain::attack: return "attack";
    }
    return "?";
}

int main() {
    const int dist[] = {9, 5, 2, 5, 9};
    std::vector<std::string> cues;
    std::vector<std::string> states;

    Brain brain = Brain::patrol;
    for (int f = 0; f < 5; ++f) {
        Brain before = brain;
        switch (brain) {
            case Brain::patrol: if (dist[f] <= 6) { brain = Brain::chase;
                                        cues.push_back("spot"); } break;
            case Brain::chase:  if (dist[f] <= 2) { brain = Brain::attack;
                                        cues.push_back("swing"); } break;
            case Brain::attack: brain = Brain::chase; cues.push_back("recover"); break;
        }
        states.push_back(bname(brain));
    }

    for (int f = 0; f < 5; ++f)
        std::printf("frame %d: %-6s\n", f, states[f].c_str());
    std::printf("cues:");
    for (const std::string &c : cues) std::printf(" %s", c.c_str());
    std::printf("\n");

    // The CHECK: spot fires with the first chase, swing with the attack,
    // recover after it. Two views, one truth.
    const bool agree = cues.size() == 3 &&
                       cues[0] == "spot" && cues[1] == "swing" && cues[2] == "recover";
    std::printf("the cue list agrees with the transcript: %s\n", agree ? "yes" : "no");
    return agree ? 0 : 1;
}
```

```text
frame 0: patrol
frame 1: chase 
frame 2: attack
frame 3: chase 
frame 4: chase 
cues: spot swing recover
the cue list agrees with the transcript: yes
```

The CHECK is the deliverable. Audio bugs in games are almost never in the
audio — they are the gameplay code forgetting to announce, or announcing
twice, and the symptom is a sound that plays "sometimes". Driving both
views from one state machine and asserting their agreement converts
"sometimes" into a red test the day the announce is dropped. The exit
status is the verdict, Chapter 44's whole definition of a test.
:::
