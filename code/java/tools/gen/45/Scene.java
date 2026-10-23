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
