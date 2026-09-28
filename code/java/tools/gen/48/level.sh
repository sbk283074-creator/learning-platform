cat > Levels.java <<'EOF'
import java.util.List;

/**
 * The loader's refusals. A level is a document, so a level that is not a level is
 * the most common thing you will load.
 */
public class Levels {
    record Case(String label, String document) {
    }

    public static void main(String[] args) {
        List<Case> cases = List.of(
                new Case("no map: line", ". = 0\n# = 1\n####\n"),
                new Case("a ragged row", ". = 0\n# = 1\nmap:\n####\n#..#\n###\n"),
                new Case("an unknown glyph", ". = 0\n# = 1\nmap:\n####\n#x.#\n####\n"),
                new Case("a tile id that does not exist", ". = 0\n# = 9\nmap:\n####\n"),
                new Case("neither id nor spawn", ". = 0\n# = 2x\nmap:\n####\n"),
                new Case("no picture", ". = 0\n# = 1\nmap:\n"),
                new Case("a glyph listed twice",
                        ". = 0\n# = 1\n. = 1\nmap:\n####\n"));

        for (Case item : cases) {
            System.out.println("  " + attempt(item));
        }
        System.out.println();
        System.out.println("--- and the spawn the game needs and the level does not have ---");
        System.out.println("  " + spawnAttempt());
    }

    static String attempt(Case item) {
        try {
            World.load(item.document());
            return "accepted: " + item.label();
        } catch (World.FormatException e) {
            return "refused:  " + e.getMessage() + "   [" + item.label() + "]";
        }
    }

    static String spawnAttempt() {
        try {
            Ironhold.load(". = 0\n# = 1\n@ = player\nmap:\n#@#\n###\n");
            return "accepted: a level with no enemy";
        } catch (World.FormatException e) {
            return "refused:  " + e.getMessage();
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Levels.java
java -cp out Levels
