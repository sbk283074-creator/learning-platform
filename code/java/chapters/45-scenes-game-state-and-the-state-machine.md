---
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

```java run-files
// ===== Scene.java =====

/**
 * Ironhold's states, as a sealed hierarchy.
 *
 * <p>Sealed, so the set is closed: every {@code switch} over a {@code Scene} is checked for
 * exhaustiveness, and adding a fifth state breaks compilation wherever a state is handled.
 */
public sealed interface Scene permits Scene.Menu, Scene.Playing, Scene.Paused, Scene.Over {

    /** The title screen. {@code selected} is the highlighted row. */
    record Menu(int selected) implements Scene {}

    /** A run in progress. */
    record Playing(int score, int lives) implements Scene {}

    /**
     * A suspended run.
     *
     * <p>It <em>carries</em> the run it suspended, so there is nowhere else for that run to be and
     * no way to resume into a state that was never paused.
     */
    record Paused(Playing run) implements Scene {}

    /** The run ended. */
    record Over(int score) implements Scene {}

    /** A short name, for the transition log and the tables. */
    static String name(Scene scene) {
        return switch (scene) {
            case Menu menu -> "menu";
            case Playing playing -> "playing";
            case Paused paused -> "paused";
            case Over over -> "over";
        };
    }
}

// ===== Machine.java =====

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;

/**
 * A state machine with an explicit transition table.
 *
 * <p>The table is the design. A move that is not in it is a bug in the caller, and the machine
 * refuses it rather than entering a state the rest of the code cannot draw.
 */
public final class Machine {

    /** What to do when a frame asks to move to the state it is already in. */
    public enum Policy {
        /** A same-state move is a bug. Throw. */
        STRICT,
        /** A same-state move is nothing at all. Ignore it. */
        IGNORE,
        /** A same-state move re-enters the state, running the enter hook again. */
        REENTER
    }

    /** Every edge Ironhold may take. Six of the sixteen ordered pairs. */
    private static final Map<String, Set<String>> LEGAL = Map.of(
            "menu", Set.of("playing"),
            "playing", Set.of("paused", "over"),
            "paused", Set.of("playing", "menu"),
            "over", Set.of("menu"));

    private final Policy policy;
    private final List<String> log = new ArrayList<>();
    private Scene current;
    private int enters;
    private int noops;
    private int runFrames;

    public Machine(Policy policy, Scene initial) {
        this.policy = policy;
        this.current = initial;
        enter(initial);
    }

    public Scene current() {
        return current;
    }

    public List<String> log() {
        return List.copyOf(log);
    }

    /** How many times the enter hook has run. */
    public int enters() {
        return enters;
    }

    /** How many frames asked to move to the state they were already in. */
    public int noops() {
        return noops;
    }

    /** Frames elapsed in the current run, reset by the enter hook. */
    public int runFrames() {
        return runFrames;
    }

    /** The edges out of the current state, sorted so the order never depends on a hash. */
    public List<String> allowed() {
        return edgesFrom(current);
    }

    /** The edges out of any state. Static, so a table can be built without a run. */
    public static List<String> edgesFrom(Scene scene) {
        return new ArrayList<>(new TreeSet<>(LEGAL.getOrDefault(Scene.name(scene), Set.of())));
    }

    /** How many ordered pairs drawn from {@code states} are legal edges. */
    public static int legalPairs(List<Scene> states) {
        int n = 0;
        for (Scene from : states) {
            for (Scene to : states) {
                if (edgesFrom(from).contains(Scene.name(to))) {
                    n++;
                }
            }
        }
        return n;
    }

    /** One frame of whatever state we are in. */
    public void tick() {
        runFrames++;
    }

    /**
     * Moves to {@code next}, or returns false when it is already there.
     *
     * <p>A frame loop recomputes the next state from the input on every frame, so on most frames
     * the answer is "the one we are already in". What that should mean is the whole of this
     * chapter: ignoring it is right, re-entering it resets the run sixty times a second, and
     * refusing it crashes the game on the first frame the player does nothing.
     */
    public boolean to(Scene next) {
        String from = Scene.name(current);
        String to = Scene.name(next);
        if (from.equals(to)) {
            if (policy == Policy.STRICT) {
                throw new IllegalStateException("illegal transition " + from + " -> " + to);
            }
            if (policy == Policy.REENTER) {
                enter(current);
            } else {
                noops++;
            }
            return false;
        }
        if (!LEGAL.getOrDefault(from, Set.of()).contains(to)) {
            throw new IllegalStateException("illegal transition " + from + " -> " + to);
        }
        exit(current);
        current = next;
        enter(next);
        log.add(from + " -> " + to);
        return true;
    }

    private void enter(Scene scene) {
        enters++;
        if (scene instanceof Scene.Playing) {
            runFrames = 0;
        }
    }

    private void exit(Scene scene) {
        // Nothing to release yet. The hook exists so that adding one has an obvious home.
    }
}

// ===== Runner.java =====

import java.util.List;

public class Runner {
    static final List<Scene> SCRIPT = List.of(
            new Scene.Playing(0, 3),
            new Scene.Paused(new Scene.Playing(0, 3)),
            new Scene.Playing(120, 3),
            new Scene.Over(120),
            new Scene.Menu(0));

    public static void main(String[] args) {
        Machine machine = new Machine(Machine.Policy.IGNORE, new Scene.Menu(0));

        System.out.println("a scripted session:");
        for (Scene next : SCRIPT) {
            machine.to(next);
        }
        for (String edge : machine.log()) {
            System.out.println("  " + edge);
        }
        System.out.println("  " + machine.log().size() + " transition(s), " + machine.enters()
                + " enter call(s)");

        System.out.println();
        System.out.println("the edges out of each state:");
        for (Scene state : List.of(
                new Scene.Menu(0),
                new Scene.Playing(0, 3),
                new Scene.Paused(new Scene.Playing(0, 3)),
                new Scene.Over(0))) {
            System.out.printf("  %-8s -> %s%n", Scene.name(state),
                    String.join(", ", Machine.edgesFrom(state)));
        }
    }
}
```

```text
a scripted session:
  menu -> playing
  playing -> paused
  paused -> playing
  playing -> over
  over -> menu
  5 transition(s), 6 enter call(s)

the edges out of each state:
  menu     -> playing
  playing  -> over, paused
  paused   -> menu, playing
  over     -> menu
```

Three things are visible there. The session is **five transitions and six enter calls**, not five and
five — the constructor counts as the first entry, which is the detail the next section turns into a bug.
The edges are **not** symmetric: `playing` can reach `over` but `over` cannot reach `playing`. And the
whole design is fourteen lines of a `Map` plus a `switch`.

## Four flags is not four states

The version everybody writes first is a boolean per screen, and it looks harmless because each flag is
obviously meaningful on its own.

```sh run-project
cat > Soup.java <<'EOF'
public class Soup {
    public static void main(String[] args) {
        int[] combos = new int[5];
        int handlers = 0;
        for (int mask = 0; mask < 16; mask++) {
            combos[Integer.bitCount(mask)]++;
            handlers += Integer.bitCount(mask);
        }

        System.out.println("four flags give 16 combinations:");
        for (int n = 0; n <= 4; n++) {
            System.out.printf("  %d set -> %2d combination(s)%n", n, combos[n]);
        }

        System.out.println();
        System.out.println("  " + combos[1] + " of 16 is a state the game can be in");
        System.out.println("  " + (16 - combos[1]) + " of 16 is not, and no flag can say so");
        System.out.println("  " + (16 - combos[0] - combos[1]) + " of 16 runs two or more screens at once");

        System.out.println();
        System.out.println("across all 16 combinations " + handlers + " handlers run; only " + combos[1]
                + " of those runs is a real state");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Soup.java
java -cp out Soup
```

```text
four flags give 16 combinations:
  0 set ->  1 combination(s)
  1 set ->  4 combination(s)
  2 set ->  6 combination(s)
  3 set ->  4 combination(s)
  4 set ->  1 combination(s)

  4 of 16 is a state the game can be in
  12 of 16 is not, and no flag can say so
  11 of 16 runs two or more screens at once

across all 16 combinations 32 handlers run; only 4 of those runs is a real state
```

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

```sh run-project
cat > Guard.java <<'EOF'
import java.util.List;

public class Guard {
    static final List<Scene> STATES = List.of(
            new Scene.Menu(0),
            new Scene.Playing(0, 3),
            new Scene.Paused(new Scene.Playing(0, 3)),
            new Scene.Over(0));

    public static void main(String[] args) {
        System.out.printf("%-10s%s%n", "from \\ to", header());
        for (Scene from : STATES) {
            System.out.printf("%-10s%s%n", Scene.name(from), row(from));
        }

        int legal = Machine.legalPairs(STATES);
        int all = STATES.size() * STATES.size();
        System.out.println();
        System.out.println("  " + legal + " of " + all + " ordered pairs are legal; " + (all - legal)
                + " are not");
        System.out.println("  a state machine is the table, not the enum");
    }

    static String header() {
        StringBuilder out = new StringBuilder();
        for (Scene state : STATES) {
            out.append(String.format("%-8s", Scene.name(state)));
        }
        return out.toString().stripTrailing();
    }

    static String row(Scene from) {
        StringBuilder out = new StringBuilder();
        for (Scene to : STATES) {
            boolean legal = Machine.edgesFrom(from).contains(Scene.name(to));
            out.append(String.format("%-8s", legal ? "yes" : "-"));
        }
        return out.toString().stripTrailing();
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Guard.java
java -cp out Guard
```

```text
from \ to menu    playing paused  over
menu      -       yes     -       -
playing   -       -       yes     yes
paused    yes     yes     -       -
over      yes     -       -       -

  6 of 16 ordered pairs are legal; 10 are not
  a state machine is the table, not the enum
```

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

```sh run-project
cat > Reenter.java <<'EOF'
public class Reenter {
    public static void main(String[] args) {
        System.out.println("sixty frames of a run, each asking to move to the state it is already in:");
        System.out.println();
        System.out.printf("%-9s%s%n", "policy", "outcome");
        for (Machine.Policy policy : Machine.Policy.values()) {
            System.out.printf("%-9s%s%n", policy, run(policy));
        }

        System.out.println();
        System.out.println("STRICT dies on the first frame the player does nothing");
        System.out.println("REENTER stays alive and pins the run to its first frame forever");
        System.out.println("IGNORE is the only one where the run advances");
    }

    static String run(Machine.Policy policy) {
        Machine machine = new Machine(policy, new Scene.Playing(0, 3));
        Scene here = new Scene.Playing(0, 3);
        for (int frame = 1; frame <= 60; frame++) {
            try {
                machine.to(here);
            } catch (IllegalStateException e) {
                return "threw on frame " + frame;
            }
            machine.tick();
        }
        return machine.log().size() + " transition(s), " + machine.noops() + " no-op(s), "
                + machine.enters() + " enter call(s), runFrames " + machine.runFrames();
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Reenter.java
java -cp out Reenter
```

```text
sixty frames of a run, each asking to move to the state it is already in:

policy   outcome
STRICT   threw on frame 1
IGNORE   0 transition(s), 60 no-op(s), 1 enter call(s), runFrames 60
REENTER  0 transition(s), 0 no-op(s), 61 enter call(s), runFrames 1

STRICT dies on the first frame the player does nothing
REENTER stays alive and pins the run to its first frame forever
IGNORE is the only one where the run advances
```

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

```sh run-project
cat > Frame.java <<'EOF'
import java.util.ArrayList;
import java.util.List;

public class Frame {
    static final List<List<String>> SCRIPT = List.of(
            List.of("space", "p"),
            List.of("p"),
            List.of("space", "p"),
            List.of("p"),
            List.of("space"));

    public static void main(String[] args) {
        System.out.println("the scripted input, one list per frame:");
        for (int i = 0; i < SCRIPT.size(); i++) {
            System.out.printf("  frame %d: %s%n", i + 1, SCRIPT.get(i));
        }

        List<String> chained = run(true);
        List<String> onePerFrame = run(false);

        System.out.println();
        System.out.printf("%-7s%-12s%s%n", "frame", "chained", "one per frame");
        for (int i = 0; i < chained.size(); i++) {
            System.out.printf("%-7s%-12s%s%n", i + 1, chained.get(i), onePerFrame.get(i));
        }

        int differ = 0;
        for (int i = 0; i < chained.size(); i++) {
            if (!chained.get(i).equals(onePerFrame.get(i))) {
                differ++;
            }
        }
        System.out.println();
        System.out.println("the two designs disagree on " + differ + " of " + chained.size()
                + " frames");
        System.out.println("both are defensible, and only one of them is what you meant");
    }

    static List<String> run(boolean chain) {
        Machine machine = new Machine(Machine.Policy.IGNORE, new Scene.Menu(0));
        List<String> trace = new ArrayList<>();
        for (List<String> frame : SCRIPT) {
            boolean moved = false;
            for (String key : frame) {
                if (moved && !chain) {
                    continue;
                }
                if (apply(machine, key)) {
                    moved = true;
                }
            }
            trace.add(Scene.name(machine.current()));
        }
        return trace;
    }

    static boolean apply(Machine machine, String key) {
        Scene here = machine.current();
        if (here instanceof Scene.Menu && key.equals("space")) {
            return machine.to(new Scene.Playing(0, 3));
        }
        if (here instanceof Scene.Playing playing && key.equals("p")) {
            return machine.to(new Scene.Paused(playing));
        }
        if (here instanceof Scene.Paused paused && key.equals("p")) {
            return machine.to(paused.run());
        }
        if (here instanceof Scene.Over && key.equals("space")) {
            return machine.to(new Scene.Menu(0));
        }
        return false;
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Frame.java
java -cp out Frame
```

```text
the scripted input, one list per frame:
  frame 1: [space, p]
  frame 2: [p]
  frame 3: [space, p]
  frame 4: [p]
  frame 5: [space]

frame  chained     one per frame
1      paused      playing
2      playing     paused
3      paused      playing
4      playing     paused
5      playing     paused

the two designs disagree on 5 of 5 frames
both are defensible, and only one of them is what you meant
```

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

```sh run-project
cat > Scenario.java <<'EOF'
public class Scenario {
    public static void main(String[] args) {
        System.out.println("the game-over screen offers Retry, and Retry starts a run:");
        Machine machine = new Machine(Machine.Policy.IGNORE, new Scene.Playing(420, 1));
        machine.to(new Scene.Over(420));
        System.out.println("  state: " + Scene.name(machine.current()));
        System.out.println("  log:   " + machine.log());

        System.out.println();
        System.out.println("  Retry calls to(new Playing(0, 3)):");
        try {
            machine.to(new Scene.Playing(0, 3));
            System.out.println("    the run restarted");
        } catch (IllegalStateException e) {
            System.out.println("    " + e.getMessage());
        }

        System.out.println();
        System.out.println("  over -> playing is not an edge, so the table refused it");
        System.out.println("  the screen and the table disagree about the game");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Scenario.java
java -cp out Scenario
```

```text
the game-over screen offers Retry, and Retry starts a run:
  state: over
  log:   [playing -> over]

  Retry calls to(new Playing(0, 3)):
    illegal transition over -> playing

  over -> playing is not an edge, so the table refused it
  the screen and the table disagree about the game
```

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

```java bad
public class Unhandled {
    sealed interface State permits Menu, Playing, Paused, Over {}

    record Menu(int selected) implements State {}

    record Playing(int score) implements State {}

    record Paused(Playing run) implements State {}

    record Over(int score) implements State {}

    /** Handles three of the four states, and forgets the fourth. */
    static String name(State state) {
        return switch (state) {
            case Menu menu -> "menu";
            case Playing playing -> "playing";
            case Paused paused -> "paused";
        };
    }
}
```

```text
error: the switch expression does not cover all possible input values
```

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
```sh run-project
cat > Sol1.java <<'EOF'
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public class Sol1 {
    static final List<String> KEYS =
            List.of("space", "p", "p", "q", "space", "space");

    public static void main(String[] args) {
        Machine machine = new Machine(Machine.Policy.IGNORE, new Scene.Menu(0));
        Map<String, Integer> framesPerState = new LinkedHashMap<>();

        System.out.println("a six-frame session:");
        for (int i = 0; i < KEYS.size(); i++) {
            String key = KEYS.get(i);
            apply(machine, key);
            String state = Scene.name(machine.current());
            framesPerState.merge(state, 1, Integer::sum);
            System.out.printf("  frame %d  key %-6s -> %s%n", i + 1, key, state);
        }

        System.out.println();
        System.out.println("frames per state:");
        for (Map.Entry<String, Integer> entry : framesPerState.entrySet()) {
            System.out.printf("  %-8s %d%n", entry.getKey(), entry.getValue());
        }
    }

    static void apply(Machine machine, String key) {
        Scene here = machine.current();
        if (here instanceof Scene.Menu && key.equals("space")) {
            machine.to(new Scene.Playing(0, 3));
        } else if (here instanceof Scene.Playing playing && key.equals("p")) {
            machine.to(new Scene.Paused(playing));
        } else if (here instanceof Scene.Playing && key.equals("q")) {
            machine.to(new Scene.Over(0));
        } else if (here instanceof Scene.Paused paused && key.equals("p")) {
            machine.to(paused.run());
        } else if (here instanceof Scene.Over && key.equals("space")) {
            machine.to(new Scene.Menu(0));
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sol1.java
java -cp out Sol1
```

```text
a six-frame session:
  frame 1  key space  -> playing
  frame 2  key p      -> paused
  frame 3  key p      -> playing
  frame 4  key q      -> over
  frame 5  key space  -> menu
  frame 6  key space  -> playing

frames per state:
  playing  3
  paused   1
  over     1
  menu     1
```

Six frames, four states, and the tally is the trace read sideways. The `LinkedHashMap` is load-bearing:
a `HashMap` would print the states in an order derived from string hashes, so the table would be correct
and the transcript would differ between runs. Chapter 12 made the same point about iteration order, and
it matters most in exactly this situation — a summary computed from a set of names.
:::

:::solution Exercise 2
```sh run-project
cat > Sol2.java <<'EOF'
import java.util.ArrayList;
import java.util.List;

public class Sol2 {
    static final List<Scene> STATES = List.of(
            new Scene.Menu(0),
            new Scene.Playing(0, 3),
            new Scene.Paused(new Scene.Playing(0, 3)),
            new Scene.Over(0));

    public static void main(String[] args) {
        List<String> refused = new ArrayList<>();
        for (Scene from : STATES) {
            for (Scene to : STATES) {
                if (!Machine.edgesFrom(from).contains(Scene.name(to))) {
                    refused.add(Scene.name(from) + " -> " + Scene.name(to));
                }
            }
        }

        System.out.println("the " + refused.size() + " pairs the table refuses:");
        for (String pair : refused) {
            System.out.println("  " + pair);
        }

        System.out.println();
        System.out.println(Machine.legalPairs(STATES) + " of " + (STATES.size() * STATES.size())
                + " pairs are legal");
        System.out.println("each refused pair is a decision somebody made on purpose");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sol2.java
java -cp out Sol2
```

```text
the 10 pairs the table refuses:
  menu -> menu
  menu -> paused
  menu -> over
  playing -> menu
  playing -> playing
  paused -> paused
  paused -> over
  over -> playing
  over -> paused
  over -> over

6 of 16 pairs are legal
each refused pair is a decision somebody made on purpose
```

Ten refusals out of sixteen pairs. Read them in groups and the design appears: nothing returns to itself
(the six self-pairs are all refused, which is the `IGNORE` policy stated as a table), `menu` may only
start a run, and `over` may only go back to the menu. The one worth arguing with is `playing -> menu` —
a player quitting mid-run has to go through `over` or `paused` first, which is defensible (a quit is a
kind of ending) and also the kind of rule that a "Quit" button will eventually break, in exactly the way
the scenario's Retry button broke the table.
:::

:::solution Exercise 3
```sh run-project
cat > Sol3.java <<'EOF'
public class Sol3 {
    public static void main(String[] args) {
        Scene.Playing run = new Scene.Playing(420, 3);
        System.out.println("a run:  " + run);

        Machine machine = new Machine(Machine.Policy.IGNORE, run);
        machine.to(new Scene.Paused(run));
        System.out.println("paused: " + machine.current());

        if (machine.current() instanceof Scene.Paused paused) {
            machine.to(paused.run());
            System.out.println("resumed: " + machine.current());
        }

        System.out.println();
        System.out.println("the run survived the pause because Paused holds it");
        System.out.println("no side table, and no way to resume into a run that never existed");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sol3.java
java -cp out Sol3
```

```text
a run:  Playing[score=420, lives=3]
paused: Paused[run=Playing[score=420, lives=3]]
resumed: Playing[score=420, lives=3]

the run survived the pause because Paused holds it
no side table, and no way to resume into a run that never existed
```

The run comes back with its score and lives intact because `Paused` holds the `Playing` it suspended. The
alternative — a separate field on the machine, or a field on a `GameState` object — is what most code
does, and it has a failure mode this design cannot have: nothing stops the side table from holding a run
that no `Playing` ever produced, so a bug in the pause path resumes into a run with a score of zero and
no way to tell it apart from a legitimate fresh run. Making the state carry its own data is the same move
Chapter 16 made with records, applied to control flow instead of data.
:::

:::solution Exercise 4
```sh run-project
cat > Sol4.java <<'EOF'
public class Sol4 {
    public static void main(String[] args) {
        int both = 0;
        int exactlyOne = 0;
        for (int mask = 0; mask < 16; mask++) {
            boolean paused = (mask & 4) != 0;
            boolean over = (mask & 8) != 0;
            if (paused && over) {
                both++;
            }
            if (Integer.bitCount(mask) == 1) {
                exactlyOne++;
            }
        }

        System.out.printf("  both paused and over set : %d of 16%n", both);
        System.out.printf("  exactly one flag set     : %d of 16%n", exactlyOne);

        System.out.println();
        System.out.println("the sealed version has no value for the first row: Paused holds a Playing,");
        System.out.println("and an Over is not a Playing, so Paused(Over) does not typecheck");
        System.out.println("a state you cannot write down is a bug you cannot ship");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sol4.java
java -cp out Sol4
```

```text
  both paused and over set : 4 of 16
  exactly one flag set     : 4 of 16

the sealed version has no value for the first row: Paused holds a Playing,
and an Over is not a Playing, so Paused(Over) does not typecheck
a state you cannot write down is a bug you cannot ship
```

Four of the sixteen combinations set both flags, and the sealed version has no value for any of them.
That is the difference between a check and a type: the flag version needs a validation function that
somebody has to remember to call, and the type version cannot express the state at all, so there is
nothing to validate. Note what the number does *not* say — it is not that the flags are wrong, it is
that four independent booleans are the wrong *shape* for four mutually exclusive states. The same
arithmetic applies to `status` fields, `flags` columns and the four booleans that describe whether a
connection is open, closing, closed or failed.
:::
