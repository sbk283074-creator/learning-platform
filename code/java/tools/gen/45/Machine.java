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
