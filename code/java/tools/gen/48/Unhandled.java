public class Unhandled {
    sealed interface Scene permits Playing, Won, Lost {
    }

    record Playing() implements Scene {
    }

    record Won() implements Scene {
    }

    record Lost() implements Scene {
    }

    static String label(Scene scene) {
        return switch (scene) {
            case Playing playing -> "playing";
            case Won won -> "won";
        };
    }
}
