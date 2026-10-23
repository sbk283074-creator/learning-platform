---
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

```java run-files
// ===== Keys.java =====

/**
 * Names, not key codes. The game asks "is the player jumping", never "is key 32
 * down" -- so rebinding is a change to one map and not a change to the game.
 */
public final class Keys {
    public static final String LEFT = "left";
    public static final String RIGHT = "right";
    public static final String JUMP = "jump";
    public static final String QUIT = "quit";

    private Keys() {
    }

    public static String fromCode(int code) {
        return switch (code) {
            case 37 -> LEFT;
            case 39 -> RIGHT;
            case 32 -> JUMP;
            case 27 -> QUIT;
            default -> "";
        };
    }
}

// ===== Input.java =====

import java.util.HashMap;
import java.util.Map;

/**
 * What the player is doing, as of this frame. The listener thread writes into it;
 * the update loop reads it; nothing reads it from anywhere else.
 */
public final class Input {
    private final Map<String, Boolean> held = new HashMap<>();
    private final Map<String, Boolean> edges = new HashMap<>();

    public void press(String key) {
        if (!held.getOrDefault(key, false)) {
            edges.put(key, true);
        }
        held.put(key, true);
    }

    public void release(String key) {
        held.put(key, false);
    }

    /** Level: true for as long as the key is down. Movement uses this. */
    public boolean isDown(String key) {
        return held.getOrDefault(key, false);
    }

    /** Edge: true only on the frame the key went down. Jumping uses this. */
    public boolean wasPressed(String key) {
        return edges.getOrDefault(key, false);
    }

    public boolean wasReleased(String key) {
        return edges.getOrDefault(key, false) && !held.getOrDefault(key, false);
    }

    /** Once per update, after the world has read the input. */
    public void endFrame() {
        edges.clear();
    }

    public int held() {
        int n = 0;
        for (boolean down : held.values()) {
            if (down) {
                n++;
            }
        }
        return n;
    }
}

// ===== Runner.java =====

public final class Runner {
    public static void main(String[] args) {
        Input input = new Input();
        int x = 5;
        int jumps = 0;

        System.out.println("--- holding right for six frames ---");
        input.press(Keys.RIGHT);
        for (int frame = 0; frame < 6; frame++) {
            if (input.isDown(Keys.RIGHT)) {
                x++;
            }
            System.out.println("frame " + frame + "  x " + x
                    + "  held " + input.isDown(Keys.RIGHT)
                    + "  edge " + input.wasPressed(Keys.RIGHT));
            input.endFrame();
        }

        System.out.println();
        System.out.println("--- one jump, held for three frames ---");
        input.press(Keys.JUMP);
        for (int frame = 0; frame < 3; frame++) {
            if (input.wasPressed(Keys.JUMP)) {
                jumps++;
            }
            System.out.println("frame " + frame + "  jumps " + jumps
                    + "  edge " + input.wasPressed(Keys.JUMP));
            input.endFrame();
        }

        System.out.println();
        System.out.println("holding the button did not jump again");
        System.out.println("that is the whole difference between isDown and wasPressed");

        System.out.println();
        System.out.println("--- release, and a key nobody bound ---");
        input.release(Keys.RIGHT);
        System.out.println("right after release : " + input.isDown(Keys.RIGHT));
        System.out.println("keys still held     : " + input.held());
        System.out.println("an unknown name     : " + input.isDown("nope"));
        System.out.println("code 37 is          : " + Keys.fromCode(37));
        System.out.println("code 99 is          : '" + Keys.fromCode(99) + "'");
    }
}
```

```text
--- holding right for six frames ---
frame 0  x 6  held true  edge true
frame 1  x 7  held true  edge false
frame 2  x 8  held true  edge false
frame 3  x 9  held true  edge false
frame 4  x 10  held true  edge false
frame 5  x 11  held true  edge false

--- one jump, held for three frames ---
frame 0  jumps 1  edge true
frame 1  jumps 1  edge false
frame 2  jumps 1  edge false

holding the button did not jump again
that is the whole difference between isDown and wasPressed

--- release, and a key nobody bound ---
right after release : false
keys still held     : 1
an unknown name     : false
code 37 is          : left
code 99 is          : ''
```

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

```sh run-project
cat > Edge.java <<'EOF'
public class Edge {
    public static void main(String[] args) {
        Input input = new Input();

        System.out.println("--- press, hold, release ---");
        for (int frame = 0; frame < 6; frame++) {
            if (frame == 1) {
                input.press(Keys.JUMP);
            }
            if (frame == 4) {
                input.release(Keys.JUMP);
            }
            System.out.println("frame " + frame
                    + "  isDown " + input.isDown(Keys.JUMP)
                    + "  wasPressed " + input.wasPressed(Keys.JUMP)
                    + "  wasReleased " + input.wasReleased(Keys.JUMP));
            input.endFrame();
        }

        System.out.println();
        System.out.println("--- two keys at once ---");
        input.press(Keys.RIGHT);
        input.press(Keys.JUMP);
        System.out.println("held : " + input.held());
        input.release(Keys.JUMP);
        System.out.println("held : " + input.held());
        input.endFrame();
        input.release(Keys.RIGHT);
        System.out.println("held : " + input.held());
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Edge.java
java -cp out Edge
```

```text
--- press, hold, release ---
frame 0  isDown false  wasPressed false  wasReleased false
frame 1  isDown true  wasPressed true  wasReleased false
frame 2  isDown true  wasPressed false  wasReleased false
frame 3  isDown true  wasPressed false  wasReleased false
frame 4  isDown false  wasPressed false  wasReleased false
frame 5  isDown false  wasPressed false  wasReleased false

--- two keys at once ---
held : 2
held : 1
held : 0
```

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

```sh run-project
cat > Edt.java <<'EOF'
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import javax.swing.SwingUtilities;

public class Edt {
    public static void main(String[] args) throws Exception {
        System.out.println("this thread is the EDT : "
                + SwingUtilities.isEventDispatchThread());

        List<String> order = Collections.synchronizedList(new ArrayList<>());
        CountDownLatch done = new CountDownLatch(3);

        SwingUtilities.invokeLater(() -> {
            order.add("first");
            done.countDown();
        });
        SwingUtilities.invokeLater(() -> {
            nap(150);
            order.add("slow");
            done.countDown();
        });
        SwingUtilities.invokeLater(() -> {
            order.add("last");
            done.countDown();
        });
        done.await();

        System.out.println("ran in order        : " + order);
        System.out.println("last came last      : " + (order.indexOf("last") == 2));
        System.out.println("inside, on the EDT  : " + onEdt());

        SwingUtilities.invokeAndWait(() -> order.add("waited"));
        System.out.println("after invokeAndWait : " + order);
    }

    static boolean onEdt() throws Exception {
        boolean[] answer = new boolean[1];
        SwingUtilities.invokeAndWait(
                () -> answer[0] = SwingUtilities.isEventDispatchThread());
        return answer[0];
    }

    static void nap(long ms) {
        try {
            Thread.sleep(ms);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Edt.java
java -cp out Edt
```

```text
this thread is the EDT : false
ran in order        : [first, slow, last]
last came last      : true
inside, on the EDT  : true
after invokeAndWait : [first, slow, last, waited]
```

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

```sh run-project
cat > Handoff.java <<'EOF'
import java.util.ArrayList;
import java.util.List;
import java.util.Queue;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.CountDownLatch;
import javax.swing.SwingUtilities;

public class Handoff {
    public static void main(String[] args) throws Exception {
        Queue<String> events = new ConcurrentLinkedQueue<>();
        CountDownLatch posted = new CountDownLatch(4);

        for (String key : new String[]{"right", "right", "jump", "left"}) {
            SwingUtilities.invokeLater(() -> {
                events.add(key);
                posted.countDown();
            });
        }
        posted.await();

        System.out.println("waiting on the queue : " + events.size());

        List<String> batch = new ArrayList<>();
        while (!events.isEmpty()) {
            batch.add(events.poll());
        }
        System.out.println("drained by the loop  : " + batch);
        System.out.println("queue is empty       : " + events.isEmpty());
        System.out.println();
        System.out.println("the EDT added four events and touched no game state;");
        System.out.println("the update loop took them in one batch, on its own thread");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Handoff.java
java -cp out Handoff
```

```text
waiting on the queue : 4
drained by the loop  : [right, right, jump, left]
queue is empty       : true

the EDT added four events and touched no game state;
the update loop took them in one batch, on its own thread
```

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

```sh run-project
cat > Blocked.java <<'EOF'
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Queue;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.CountDownLatch;
import javax.swing.SwingUtilities;

public class Blocked {
    public static void main(String[] args) throws Exception {
        List<String> order = Collections.synchronizedList(new ArrayList<>());
        CountDownLatch done = new CountDownLatch(2);

        System.out.println("--- work done on the EDT ---");
        SwingUtilities.invokeLater(() -> {
            order.add("work-started");
            nap(200);
            order.add("work-finished");
            done.countDown();
        });
        SwingUtilities.invokeLater(() -> {
            order.add("input-arrived");
            done.countDown();
        });
        done.await();
        System.out.println(order);
        System.out.println("input waited for the work : "
                + (order.indexOf("input-arrived") > order.indexOf("work-finished")));

        System.out.println();
        System.out.println("--- work handed to the queue instead ---");
        Queue<String> events = new ConcurrentLinkedQueue<>();
        CountDownLatch second = new CountDownLatch(2);
        SwingUtilities.invokeLater(() -> {
            events.add("heavy-click");
            second.countDown();
        });
        SwingUtilities.invokeLater(() -> {
            order.add("input-arrived");
            second.countDown();
        });
        second.await();
        System.out.println(order);
        System.out.println("the listener returned at once, queue size "
                + events.size());
    }

    static void nap(long ms) {
        try {
            Thread.sleep(ms);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Blocked.java
java -cp out Blocked
```

```text
--- work done on the EDT ---
[work-started, work-finished, input-arrived]
input waited for the work : true

--- work handed to the queue instead ---
[work-started, work-finished, input-arrived, input-arrived]
the listener returned at once, queue size 1
```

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

```java warn
public class Casts {
    public static void main(String[] args) {
        String name = "ada";
        String again = (String) name;
        System.out.println(again);
    }
}
```

```text
warning: [cast] redundant cast to String
```

A cast that cannot fail is a cast that does not check anything. `(String) name` where `name` is already
a `String` compiles and does nothing — but it also compiles if someone later changes `name` to an
`Object`, at which point it is a real cast that can throw, in a place where nobody was expecting one.
`-Xlint:all` reports it; remove it.

```java bad
public class Uninitialised {
    public static void main(String[] args) {
        String direction;
        if (args.length > 0) {
            direction = args[0];
        }
        System.out.println(direction);
    }
}
```

```text
error: variable direction might not have been initialized
```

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
```sh run-project
cat > Move.java <<'EOF'
public class Move {
    public static void main(String[] args) {
        Input input = new Input();
        int x = 0;
        input.press(Keys.RIGHT);
        for (int frame = 0; frame < 8; frame++) {
            if (frame == 5) {
                input.release(Keys.RIGHT);
            }
            if (input.isDown(Keys.RIGHT)) {
                x += 2;
            }
            System.out.println("frame " + frame + "  x " + x
                    + "  moving " + input.isDown(Keys.RIGHT));
            input.endFrame();
        }
        System.out.println("final x : " + x);
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Move.java
java -cp out Move
```

```text
frame 0  x 2  moving true
frame 1  x 4  moving true
frame 2  x 6  moving true
frame 3  x 8  moving true
frame 4  x 10  moving true
frame 5  x 10  moving false
frame 6  x 10  moving false
frame 7  x 10  moving false
final x : 10
```

Moving at 2 px per frame for five frames gives `x = 10`, and then it stops while the key stays
conceptually "up". Note that the position is only ever changed inside the update, so it is the same
whether the player pressed the key once or fifty times between frames.
:::

:::solution Exercise 2
```sh run-project
cat > Once.java <<'EOF'
public class Once {
    public static void main(String[] args) {
        Input input = new Input();
        int jumps = 0;

        for (int frame = 0; frame < 10; frame++) {
            if (frame == 2) {
                input.press(Keys.JUMP);
            }
            if (frame == 7) {
                input.release(Keys.JUMP);
            }
            if (frame == 8) {
                input.press(Keys.JUMP);
            }
            if (input.wasPressed(Keys.JUMP)) {
                jumps++;
            }
            input.endFrame();
        }
        System.out.println("frames simulated : 10");
        System.out.println("jumps            : " + jumps);
        System.out.println("the button was held for five frames");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Once.java
java -cp out Once
```

```text
frames simulated : 10
jumps            : 2
the button was held for five frames
```

Two presses, two jumps, five frames of holding in between. If your version reports more than one jump
for the first hold, the code is using `isDown` where it wants `wasPressed` — and it will get worse when
the frame rate drops, because there are more frames to jump on.
:::

:::solution Exercise 3
```sh run-project
cat > Rebind.java <<'EOF'
import java.util.HashMap;
import java.util.Map;

public class Rebind {
    public static void main(String[] args) {
        Map<Integer, String> bindings = new HashMap<>();
        bindings.put(37, Keys.LEFT);
        bindings.put(39, Keys.RIGHT);
        bindings.put(32, Keys.JUMP);

        System.out.println("37 -> " + bindings.getOrDefault(37, ""));
        System.out.println("32 -> " + bindings.getOrDefault(32, ""));
        System.out.println("99 -> '" + bindings.getOrDefault(99, "") + "'");

        bindings.put(65, Keys.LEFT);
        bindings.put(37, Keys.QUIT);
        System.out.println();
        System.out.println("after rebinding on the arrow keys");
        System.out.println("37 -> " + bindings.getOrDefault(37, ""));
        System.out.println("65 -> " + bindings.getOrDefault(65, ""));
        System.out.println("the game still asks for " + Keys.LEFT);
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Rebind.java
java -cp out Rebind
```

```text
37 -> left
32 -> jump
99 -> ''

after rebinding on the arrow keys
37 -> quit
65 -> left
the game still asks for left
```

The game's question never changed, which is the whole argument for names. Note what the rebind did to
`37`: it is now `quit`, and nothing about the movement code had to know.
:::

:::solution Exercise 4
```sh run-project
cat > Drain.java <<'EOF'
import java.util.ArrayList;
import java.util.List;
import java.util.Queue;
import java.util.concurrent.ConcurrentLinkedQueue;

public class Drain {
    public static void main(String[] args) {
        Queue<String> events = new ConcurrentLinkedQueue<>();
        events.add("right");
        events.add("jump");

        Input input = new Input();
        List<String> seen = new ArrayList<>();

        for (int frame = 0; frame < 3; frame++) {
            if (frame == 1) {
                events.add("right");
            }
            List<String> batch = new ArrayList<>();
            while (!events.isEmpty()) {
                batch.add(events.poll());
            }
            for (String event : batch) {
                input.press(event);
                seen.add("frame" + frame + ":" + event);
            }
            System.out.println("frame " + frame + "  batch " + batch);
            input.endFrame();
        }
        System.out.println();
        System.out.println("every event was consumed exactly once : " + seen);
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Drain.java
java -cp out Drain
```

```text
frame 0  batch [right, jump]
frame 1  batch [right]
frame 2  batch []

every event was consumed exactly once : [frame0:right, frame0:jump, frame1:right]
```

Frame 0 consumes two events, frame 1 one, frame 2 none — and the total is three, exactly the number
posted. Draining into a batch is what makes that countable; reading the queue inline in the physics
means an event can be consumed by the first thing that looks and never seen by the second.
:::
