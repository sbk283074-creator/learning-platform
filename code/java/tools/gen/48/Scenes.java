/**
 * The whole game is in exactly one of these. Chapter 45 built the shape -- a
 * sealed hierarchy plus a table of legal moves -- and this is what it was for.
 *
 * The records carry the numbers the end screen needs, so the state that is
 * displayed and the state that is decided cannot drift apart.
 */
public sealed interface Scenes {

    record Playing() implements Scenes {
    }

    record Paused() implements Scenes {
    }

    record Won(int coins, int ticks) implements Scenes {
    }

    record Lost(String reason, int ticks) implements Scenes {
    }

    /** A short label for a transcript: no colour, no padding, no locale. */
    static String describe(Scenes scene) {
        return switch (scene) {
            case Playing playing -> "playing";
            case Paused paused -> "paused";
            case Won won -> "won with " + won.coins() + " coins in " + won.ticks() + " ticks";
            case Lost lost -> "lost: " + lost.reason() + " at tick " + lost.ticks();
        };
    }

    /**
     * Only four moves exist, and the game is over in two of the four states. The
     * table is the design: a move that is not here is not possible, and there is no
     * fifth state to forget.
     */
    static boolean allowed(Scenes from, Scenes to) {
        return switch (from) {
            case Playing playing -> to instanceof Paused
                    || to instanceof Won || to instanceof Lost;
            case Paused paused -> to instanceof Playing;
            case Won won -> false;
            case Lost lost -> false;
        };
    }
}
