#!/usr/bin/env python3
"""Generate chapters/45-scenes-game-state-and-the-state-machine.md.

    python3 tools/gen/45/gen.py

A game is always in exactly one state. The cheapest way to get that wrong is four
booleans, which admit sixteen combinations for four states. This chapter replaces
them with one variable and a transition table, then spends the rest of its length
on the two questions the table does not answer: what a frame loop should do when it
asks to move to the state it is already in, and which state handles the rest of a
frame's input when a transition happens in the middle of it.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from javagen import Gen  # noqa: E402

CHAPTERS = HERE.parent.parent.parent / "chapters"
gen = Gen(HERE, CHAPTERS, "45-scenes-game-state-and-the-state-machine.md")

BLOCKS = {
    "core": gen.run_files(["Scene.java", "Machine.java", "Runner.java"]),
    "soup": gen.sh("soup.sh", "run-project"),
    "guard": gen.sh("guard.sh", "run-project"),
    "reenter": gen.sh("reenter.sh", "run-project"),
    "frame": gen.sh("frame.sh", "run-project"),
    "scenario": gen.sh("scenario.sh", "run-project"),
    "unhandled": gen.bad("Unhandled.java", "does not cover all possible input values"),
    "sol1": gen.sh("sol1.sh", "run-project"),
    "sol2": gen.sh("sol2.sh", "run-project"),
    "sol3": gen.sh("sol3.sh", "run-project"),
    "sol4": gen.sh("sol4.sh", "run-project"),
}

TEMPLATE = r"""---
chapter: 45
part: 7
title: Scenes, Game State and the State Machine
summary: A game is always in exactly one state, and the cheapest way to get that wrong is four booleans. The sixteen combinations they admit and the four that exist, a transition table as the actual design, what a frame loop should do when it asks to move to the state it is already in, and why one frame's input must not be split across two states.
minutes: 70
tags: [state-machine, scenes, game-state, sealed-types, transitions, input, game]
---

A game is always in exactly one state — the title screen, a run, a pause, a game over — and the cheapest
way to get that wrong is to write it as four booleans. Four booleans have sixteen combinations and the
game has four states, so twelve of those combinations are things the game can never be, and nothing in
the code says which. The bug that follows is not a crash; it is a frame where the pause overlay draws on
top of the title screen, and nobody can reproduce it.

This chapter replaces the flags with one variable and a table, and then spends the rest of its length on
the two questions the table does not answer: what a frame loop should do when it asks to move to the
state it is already in, and which state handles the rest of a frame's input when a transition happens in
the middle of it. Both are decisions your code is making whether or not you write them down.

## The whole thing, running first

Before the pieces, here is the finished machine: a scripted session that visits all four states, and the
edges out of each one. Every number below comes from this code.

@@core@@

Three things are visible there. The session is **five transitions and six enter calls**, not five and
five — the constructor counts as the first entry, which is the detail the next section turns into a bug.
The edges are **not** symmetric: `playing` can reach `over` but `over` cannot reach `playing`. And the
whole design is fourteen lines of a `Map` plus a `switch`.

## Four flags is not four states

The version everybody writes first is a boolean per screen, and it looks harmless because each flag is
obviously meaningful on its own.

@@soup@@

Read the histogram. Sixteen combinations, and **four** of them are a state the game can be in. Twelve are
not, and the flags have no way to say so: nothing about `paused = true, over = true` is ill-typed, and no
amount of care at the assignment sites prevents it, because the two flags are set by different parts of
the code at different times.

The last line is the one that explains the bug report. Across the sixteen combinations **thirty-two
handlers run**, and only four of those runs is a real state. Eleven of the sixteen combinations run *two
or more* handlers at once, which is exactly the frame where the pause overlay and the game-over screen
draw together. A flag count is not a state; it is a count, and the code that reads it is free to read it
any way it likes.

The general rule is worth stating because it recurs outside games: **n independent booleans describe 2ⁿ
combinations, and you almost never mean 2ⁿ.** You mean the n-plus-a-few values that actually occur. When
that gap exists, the type should be the n values, not the 2ⁿ combinations — which is what a sealed
interface gives you and what four fields cannot.

## The table is the machine

One variable of a sealed type, and a table of which moves are allowed.

@@guard@@

That matrix is the chapter. Read the rows: `menu` reaches only `playing`, `over` reaches only `menu`, and
`playing` is the only state that can end a run. **Six of the sixteen ordered pairs are legal and ten are
not**, and the ten refusals are the design — they are the answer to "can this happen", written down in
one place where a reader can check it.

The alternative is what most code does, which is to enforce the rules at the call sites: the death
handler checks that it is in `playing` before ending the run, the menu checks that it is in `menu` before
starting one. That is the same rule written four times, in four places, with four chances to forget — and
the fourth copy is always the one added six months later by someone who did not know the rule existed.
Chapter 27's router had the same shape: one table of which path goes where, rather than a condition
inside every handler.

`Scene` is **sealed**, which is what makes the table checkable rather than aspirational. A sealed
interface has a closed set of implementations, so the compiler can enumerate them, which means every
`switch` over a `Scene` is checked for exhaustiveness. Add a fifth state and every switch that handles
states stops compiling until you have said what the new one does. That property is the whole reason the
type is shaped this way, and the last section of this chapter measures what it catches.

## The frame that asks to move where it already is

A frame loop does not decide "which state are we entering"; it decides "which state should we be in",
and on the overwhelming majority of frames the answer is the one it is already in. What that should mean
is a decision with three plausible answers, and two of them are wrong.

@@reenter@@

Sixty frames, one run, and the same request every frame: stay in `playing`. The three policies give three
different games.

- **`STRICT` throws on frame one.** A same-state move is treated as a bug, and the first frame on which
  the player does nothing is a bug. The game crashes on the title screen of any run where nothing happens.
  This is the tempting policy, because it turns the illegal-transition check into a single rule — and it
  is unusable, because "no change" is the normal case, not the exceptional one.
- **`REENTER` stays alive and pins the run to its first frame.** It records **sixty-one enter calls** —
  one from the constructor and one per frame — and the run's frame counter is **1** after sixty frames of
  ticking, because the enter hook resets it on every frame and the tick immediately puts it back. The
  game looks fine and no run ever progresses. This is the bug the section is named for, and it is worth
  seeing why it is seductive: `enter` is the hook that sets a run up, calling it is how you start a run,
  and "we asked to be in `playing`, so call the `playing` entry" is a sentence that reads as correct.
- **`IGNORE` is the only one where the run advances.** Sixty no-ops, one enter call, and a frame counter
  of **60**. Re-entering the state you are already in is not an entry.

The rule to carry out of here: **a transition is a change of state, and a request that does not change
the state is not a transition.** The distinction sounds pedantic until you notice that the enter and exit
hooks are where the side effects live — starting a timer, spawning a wave, saving a score, playing a
sound. A hook that runs sixty times a second is not a hook; it is a loop.

## Which state handles the rest of the frame

The second question the table does not answer is about time inside a frame. A frame reads a list of
input events, and if the first event causes a transition, the remaining events in that same list are
still there to be applied — to the state you just left, or to the state you just entered?

@@frame@@

The script is five frames and the two designs agree on **none of them**. That is not a coincidence about
this script; it is what a one-frame difference in phase does to a state machine, and it never
re-converges. Both columns are defensible and they are different games:

- **Chained** applies each key to whatever state is current when the key is applied, so a frame holding
  `space` then `p` on the title screen starts the game and pauses it before the frame is over. The player
  who mashed two keys got both.
- **One per frame** applies at most one transition per frame and drops the rest, so the same frame starts
  the game and the pause key is lost. The player who mashed two keys got the first.

Neither is obviously right, which is the point: this is a design decision that most code makes by
accident, in whichever order the loop happens to be written. Write it down. The common choice is one
transition per frame, because it makes the frame the smallest unit of state change and therefore makes
every trace of a session reproducible from the input alone — which is what the deterministic headless
tests in this part depend on.

There is a third option worth knowing, and it is what a real game with a frame-rate-independent input
queue does: **buffer the keys and drain them at the start of the next frame**. The frame boundary becomes
the transition boundary, and no key is ever applied to a state the player has not seen yet.

:::scenario The Retry button that the table refuses

Ironhold's game-over screen has two rows: `Menu` and `Retry`. `Menu` goes back to the title screen.
`Retry` starts a fresh run immediately, because making the player go through the title screen to press
Start again is the kind of friction that shows up in a playtest as "the restart is annoying".

The death handler moves the machine to `Over` correctly. Then the player picks `Retry`.

@@scenario@@

:::solution

The machine throws `illegal transition over -> playing` and the game dies on the screen where it is
supposed to be showing the player their score.

The interesting thing is that nothing is broken. The table is right, the button is right, and the
exception is right: the two of them disagree about the game. `over -> playing` is not an edge because
when the table was written, the only way to start a run was from the title screen — and that was true
until somebody added a button.

So the fix is not to catch the exception. The fix is to answer the question the exception asked, and
there are three honest answers.

1. **Add the edge.** If a run may begin from the game-over screen, then `over -> playing` is legal and
   the table was incomplete. One line, and the design now says what the game does.
2. **Route the button through the menu.** If starting a run really does require the title screen, then
   `Retry` should do `over -> menu -> playing` — two transitions, and the intermediate state is real, so
   anything the menu sets up on entry happens. This is the right answer when the menu does more than
   display a title.
3. **Refuse the button.** If neither is true, the button should not be there.

What you must not do is wrap the call in a `try`/`catch` that ignores the exception, because that leaves
the machine in `over` while the screen is already drawing a run. The exception was the only thing in the
program that knew the two had diverged.

The generalisable lesson: **a transition table is a claim about the game, and the game will tell you when
the claim is wrong.** The value of throwing is not that it prevents the bug — it is that it converts a
visual glitch three screens later into an exception at the line that caused it. That is the same trade
Chapter 13 made for checked exceptions, and the same one Chapter 27 made when its router returned a
`405` rather than guessing.
:::

## The compiler keeps the list

The table answers "may this move happen". The sealed type answers a different question: "have you handled
every state there is".

:::danger The switch you forgot to update

@@unhandled@@

`Unhandled` handles three of its four states and the compiler refuses the fourth. That message —
`the switch expression does not cover all possible input values` — is not available for a `switch` over
an ordinary interface or a `String`. It is available here because the interface is **sealed**, so the set
of implementations is closed and the compiler can enumerate it.

This is the property that makes the pattern worth the ceremony. In a game, states are added late and
under time pressure, and the place that gets forgotten is never the switch you were editing. Without
sealing, that mistake compiles, runs, and shows up as a frame where nothing is drawn — the `default` arm
you never wrote, reached at the one moment you did not test. With sealing it is a compile error naming
the file and the line, on the machine of whoever added the state.

The same reasoning applies to `Scene.name` at the top of the chapter: it has no `default`, and it does
not need one, and adding a `default` would delete the protection. A `default` arm in a switch over a
sealed type is a promise that you will remember every future state, written by the person who just
forgot one.
:::

## Key takeaways

- A game is in exactly one state; n booleans describe 2ⁿ combinations and you almost never mean 2ⁿ.
- Four flags admit sixteen combinations for four states — eleven of them run two or more screens at once.
- The transition table is the design, not the enum. Six of sixteen ordered pairs are legal, and the ten refusals are the part a reader needs to see.
- Enforce a transition rule in one table, not at every call site: four copies of a rule are four chances to forget it.
- Seal the state type so every `switch` over it is checked for exhaustiveness, and never add a `default` to such a switch.
- A transition is a *change* of state; a request that does not change the state is not a transition.
- `STRICT` on same-state moves crashes on the first idle frame; `REENTER` resets the run sixty times a second; `IGNORE` is the one that works.
- Enter and exit hooks are where the side effects live, which is exactly why they must run once per transition and not once per frame.
- A transition in the middle of a frame splits that frame's input across two states; decide whether you chain or allow one transition per frame, and write it down.
- The two orderings agree on none of the five frames of the scripted input — a one-frame phase difference never re-converges.
- A `Paused` that *carries* the run it suspended makes resuming impossible to get wrong: there is no side table and no way to resume into a run that never existed.
- A state you cannot write down is a bug you cannot ship; `Paused(Over)` does not typecheck.

## Practice

- [ ] Drive a six-frame session that visits all four states and tally how many frames each state was active for.
- [ ] List every ordered pair the transition table refuses, and say for each one whether you agree with the refusal.
- [ ] Suspend a run, wait thirty frames, and resume it — then explain what `Paused` holding the run buys you over a side table.
- [ ] Count how many of the sixteen flag combinations set both `paused` and `over`, and say what the sealed version does with that number instead.

## Solutions

:::solution Exercise 1
@@sol1@@

Six frames, four states, and the tally is the trace read sideways. The `LinkedHashMap` is load-bearing:
a `HashMap` would print the states in an order derived from string hashes, so the table would be correct
and the transcript would differ between runs. Chapter 12 made the same point about iteration order, and
it matters most in exactly this situation — a summary computed from a set of names.
:::

:::solution Exercise 2
@@sol2@@

Ten refusals out of sixteen pairs. Read them in groups and the design appears: nothing returns to itself
(the six self-pairs are all refused, which is the `IGNORE` policy stated as a table), `menu` may only
start a run, and `over` may only go back to the menu. The one worth arguing with is `playing -> menu` —
a player quitting mid-run has to go through `over` or `paused` first, which is defensible (a quit is a
kind of ending) and also the kind of rule that a "Quit" button will eventually break, in exactly the way
the scenario's Retry button broke the table.
:::

:::solution Exercise 3
@@sol3@@

The run comes back with its score and lives intact because `Paused` holds the `Playing` it suspended. The
alternative — a separate field on the machine, or a field on a `GameState` object — is what most code
does, and it has a failure mode this design cannot have: nothing stops the side table from holding a run
that no `Playing` ever produced, so a bug in the pause path resumes into a run with a score of zero and
no way to tell it apart from a legitimate fresh run. Making the state carry its own data is the same move
Chapter 16 made with records, applied to control flow instead of data.
:::

:::solution Exercise 4
@@sol4@@

Four of the sixteen combinations set both flags, and the sealed version has no value for any of them.
That is the difference between a check and a type: the flag version needs a validation function that
somebody has to remember to call, and the type version cannot express the state at all, so there is
nothing to validate. Note what the number does *not* say — it is not that the flags are wrong, it is
that four independent booleans are the wrong *shape* for four mutually exclusive states. The same
arithmetic applies to `status` fields, `flags` columns and the four booleans that describe whether a
connection is open, closing, closed or failed.
:::
"""

gen.write(TEMPLATE, BLOCKS)
