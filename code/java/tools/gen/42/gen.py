#!/usr/bin/env python3
"""Generate chapters/42-input-and-the-swing-event-thread.md.

    python3 tools/gen/42/gen.py

Input has two shapes -- level and edge -- and confusing them is the bug behind
"my character jumps again when I hold the button". Then the Swing event dispatch
thread: one thread for every component in the process, which means anything slow
you do on it is time the player cannot press anything. The fix is a handoff: the
listener records the event and returns; the update loop drains the queue.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from javagen import Gen  # noqa: E402

CHAPTERS = HERE.parent.parent.parent / "chapters"
gen = Gen(HERE, CHAPTERS, "42-input-and-the-swing-event-thread.md")

BLOCKS = {
    "core": gen.run_files(["Keys.java", "Input.java", "Runner.java"]),
    "edge": gen.sh("input.sh", "run-project"),
    "edt": gen.sh("edt.sh", "run-project"),
    "handoff": gen.sh("queue.sh", "run-project"),
    "cast": gen.warn("Casts.java", "redundant cast"),
    "uninitialised": gen.bad("Uninitialised.java", "might not have been initialized"),
    "scenario": gen.sh("scenario.sh", "run-project"),
    "sol1": gen.sh("sol1.sh", "run-project"),
    "sol2": gen.sh("sol2.sh", "run-project"),
    "sol3": gen.sh("sol3.sh", "run-project"),
    "sol4": gen.sh("sol4.sh", "run-project"),
}

TEMPLATE = r"""---
chapter: 42
part: 7
title: Input, and the Swing Event Thread
summary: Input has two shapes and confusing them is the bug behind "it jumps again when I hold the button": level, true while a key is down, and edge, true only on the frame it changed. Then the event dispatch thread — one thread for every component in the process, which means work done on it is time the player cannot press anything — and the handoff that fixes it: the listener records the event and returns, the update loop drains the queue.
minutes: 70
tags: [input, keyboard, swing, edt, event-dispatch-thread, threading, queue]
---

Input looks like the easiest part of a game and it is where two of the most persistent bugs live. The
first is a confusion between two different questions — "is this key down" and "did this key just go
down" — and it produces a character who jumps continuously while you hold the button. The second is
architectural: the code that receives a keypress is not running on your thread, and if you do anything
slow there, the game stops responding to the player.

Both have the same shape of fix, which is that **input is a queue of facts, and the update loop is the
only thing that reads it.**

## Two questions, two answers

@@core@@

`isDown` is a **level**: true for as long as the key is held. `wasPressed` is an **edge**: true only on
the frame the key changed from up to down. Movement wants the level — you move for as long as the key is
down. Jumping wants the edge — you jump once, when the press happens, and not again until the key is
released and pressed again.

The transcript's jump section is the whole lesson: the key was held for three frames and `jumps` stayed
at 1. If the game had used `isDown` there, the character would have jumped on every one of those frames,
which is the bug where a player holds jump and flies.

`endFrame()` is what makes the edge work, and it is the part people forget. Edges are cleared at the end
of every update, so an edge is true for exactly one update — which is what "just happened" means when
your world only advances in discrete steps. Forget to call it and the edge is true forever; call it at
the start of the frame instead of the end and the edge is never seen at all, because it is cleared
before anything reads it.

@@edge@@

Note `wasReleased` in that transcript: an edge with no key down. It is a `wasPressed` that has already
been released, and the order of the two calls matters — it is only meaningful before `endFrame()`.

### Names, not key codes

`Keys.fromCode` turns `37` into `"left"`, and the game never sees the number. That indirection is worth
its five lines for one reason: **rebinding is then a change to one map and not a change to the game.**
The moment "jump" is `32` in three places, adding key configuration means finding all three, and the
one you miss is the one that keeps jumping on space.

```java
Map<Integer, String> bindings = new HashMap<>();
bindings.put(37, Keys.LEFT);
bindings.put(39, Keys.RIGHT);
bindings.put(32, Keys.JUMP);
```

The empty string for an unbound code is deliberate: `Input.isDown("")` is `false`, so an unrecognised
key is a no-op rather than a `null` someone has to check.

## The event dispatch thread

Swing has one rule and it is not negotiable: **every method on every Swing component must run on the
event dispatch thread.** There is one EDT per process, it is started by Swing, and it runs your
listeners. This is not a stylistic preference — Swing's components are not thread-safe, and a component
touched from two threads can end up in a state no single-threaded sequence of calls can produce.

@@edt@@

Three things in that transcript, and the second one is the important one.

**`invokeLater` posts a job and returns immediately.** The job runs later, on the EDT, in the order it
was posted. `invokeAndWait` posts a job and *blocks the caller* until the EDT has run it — which is why
it must never be called from the EDT, where it would deadlock against itself.

**The EDT runs one job at a time.** `slow` takes 150 ms and `last` was posted after it, so `last` ran
after `slow` finished. That sentence is the entire performance model of a Swing application: **anything
you do on the EDT is time the user cannot click, type, or resize.** A 150 ms task on the EDT is a 150 ms
freeze, and the player experiences it as the game ignoring them.

**`isEventDispatchThread()` is how you find out where you are.** It costs nothing and it is the
assertion worth putting in the two places that must be on a particular thread: inside `paintComponent`
(assert it is true) and inside the update loop (assert it is false).

## The handoff

@@handoff@@

The pattern is small and it is the whole answer to "how do I get input from the EDT into my game":

```java
// on the EDT: record the fact and return
component.addKeyListener(new KeyAdapter() {
    @Override
    public void keyPressed(KeyEvent e) {
        events.add(Keys.fromCode(e.getKeyCode()));
    }
});

// on the loop thread: drain, once per update
while (!events.isEmpty()) {
    input.press(events.poll());
}
```

`ConcurrentLinkedQueue` is the right collection because it is the only thing two threads touch, and
because `poll()` returning `null` means "empty" rather than throwing. Draining into a batch and then
applying it means **every event is applied exactly once, in one place, at one point in the frame** —
which is what makes a replay possible, and what makes the difference between "the input happened before
the update" and "during it".

The rule to take away: **the listener does no work.** It translates a key code into a name and puts the
name on a queue. It does not move the player, it does not load anything, it does not call anything that
could block. A listener that does work is a listener that can freeze the UI.

:::scenario The 200 ms listener that made the game feel broken
A menu item loads a level when it is clicked. The listener reads the file, parses it, builds the tile
map, and then repaints. Locally the level file is in the page cache and this takes 20 ms, so the click
feels instant. On a machine with a spinning disk it takes 400 ms.

Nothing about the click is broken. What is broken is that for those 400 ms the EDT is busy, so the
window does not repaint, the mouse cursor does not change, the hover state of every other button is
stale, and every keypress the player makes during that time is queued behind the work and delivered
400 ms late — as a burst of input the player did not intend. Players describe this as "the game
ignores me", and no amount of profiling the level loader will show you why.

@@scenario@@

The second half of that transcript is the fix in two lines: the listener adds one string to a queue and
returns, and the input that arrived afterwards is recorded immediately instead of waiting.

:::solution
Move the work off the EDT, and keep the EDT's job to "notice things and draw things".

1. **The listener records, it does not act.** One `events.add(...)`, and a `repaint()` if the view needs
   it. Nothing else. If a listener needs more than a handful of lines, it is doing the wrong work.
2. **Long work goes to a worker.** `SwingWorker` for the Swing-native case, or an `ExecutorService` from
   Chapter 30 when you already have one — the game loop's own pool is usually the right home, because
   then the work competes for threads with the rest of the game instead of with the UI.
3. **Results come back through the EDT.** When the worker finishes, `SwingUtilities.invokeLater` the
   part that touches components. Reading a field from a worker thread is a data race; calling
   `label.setText` from one is worse, because it can corrupt Swing's internal state.
4. **Show that something is happening, on the EDT, immediately.** A progress indicator set *before* the
   work is posted is the difference between "loading" and "frozen". This is the one piece of UI work
   that must happen first, and it is why step 1 matters: if the listener itself blocks, there is no
   moment at which the indicator could have been drawn.

The general form: **the EDT is a serial queue with one consumer, and the player is at the back of it.**
Anything you put in front of the player is latency you chose to add.
:::

:::danger Two diagnostics worth reading
The compiler catches two mistakes in this area, and both of them look harmless.

@@cast@@

A cast that cannot fail is a cast that does not check anything. `(String) name` where `name` is already
a `String` compiles and does nothing — but it also compiles if someone later changes `name` to an
`Object`, at which point it is a real cast that can throw, in a place where nobody was expecting one.
`-Xlint:all` reports it; remove it.

@@uninitialised@@

`direction` is assigned only inside the `if`, so the `println` after it has no value to print. javac
refuses. This is the exact shape of an input bug: the variable is set when a key is down and read
whether or not it was. A field would have compiled — and would have been `null`, which is the version
of this bug that reaches the player as a `NullPointerException` three frames later.
:::

## Where the window finally appears

Everything in this chapter runs without a window, which is the point: the input model and the handoff
are the whole design, and the window is a way to be told about keys.

```java
panel.setFocusable(true);
panel.addKeyListener(new KeyAdapter() {
    @Override
    public void keyPressed(KeyEvent e) {
        events.add(Keys.fromCode(e.getKeyCode()));
    }

    @Override
    public void keyReleased(KeyEvent e) {
        events.add("!" + Keys.fromCode(e.getKeyCode()));
    }
});
panel.requestFocusInWindow();
```

Three things about that are the difference between working input and input that "sometimes" works:

- **`setFocusable(true)`** — a `JPanel` is not focusable by default, and key events go to whatever has
  focus. A listener on a non-focusable panel is a listener that never fires, and it fails silently.
- **`requestFocusInWindow()`** — focus must be *asked for*, and it can be refused. This is why key input
  works until the player clicks another window and then does not come back.
- **The release event is a different event.** A press with no matching release is a key held forever,
  and it happens every time the focus changes while a key is down. Many games clear the whole input
  state on focus loss, which is the defensive version of this.

## Key takeaways

- `isDown` is a level, true while the key is held; `wasPressed` is an edge, true only on the frame it changed.
- Movement uses the level, actions like jumping use the edge; using the level for an action means it repeats while held.
- `endFrame()` clears the edges once per update, which is what makes "just happened" mean exactly one frame.
- Bind key *codes* to *names* in one map, so rebinding is a change to the map and not to the game.
- Every Swing method must run on the event dispatch thread; components are not thread-safe.
- The EDT runs one job at a time, so anything you do on it is time the player cannot press anything.
- `invokeLater` posts and returns; `invokeAndWait` blocks the caller, so it must never be called from the EDT.
- The listener records the event and returns; the update loop drains the queue once per frame, in one batch.
- A `JPanel` is not focusable by default, and focus must be requested — which is why key input "sometimes" stops working.
- Clear the input state when focus is lost, or a key released out of focus stays down forever.

## Practice

- [ ] Move a character while `right` is held, releasing it on frame 5, and report the position each frame.
- [ ] Press `jump`, hold it for five frames, release, press again, and report how many jumps happened.
- [ ] Rebind left from the arrow key to `A` and show that the game still asks for `left`.
- [ ] Post events into a queue across three frames, drain them per frame, and show each was consumed exactly once.

## Solutions

:::solution Exercise 1
@@sol1@@

Moving at 2 px per frame for five frames gives `x = 10`, and then it stops while the key stays
conceptually "up". Note that the position is only ever changed inside the update, so it is the same
whether the player pressed the key once or fifty times between frames.
:::

:::solution Exercise 2
@@sol2@@

Two presses, two jumps, five frames of holding in between. If your version reports more than one jump
for the first hold, the code is using `isDown` where it wants `wasPressed` — and it will get worse when
the frame rate drops, because there are more frames to jump on.
:::

:::solution Exercise 3
@@sol3@@

The game's question never changed, which is the whole argument for names. Note what the rebind did to
`37`: it is now `quit`, and nothing about the movement code had to know.
:::

:::solution Exercise 4
@@sol4@@

Frame 0 consumes two events, frame 1 one, frame 2 none — and the total is three, exactly the number
posted. Draining into a batch is what makes that countable; reading the queue inline in the physics
means an event can be consumed by the first thing that looks and never seen by the second.
:::
"""

gen.write(TEMPLATE, BLOCKS)
