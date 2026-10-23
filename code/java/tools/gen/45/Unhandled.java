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
