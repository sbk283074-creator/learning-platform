cat > Ragged.java <<'EOF'
public class Ragged {
    static final String LEGEND = ". = 1\n# = 2\n~ = 3\n+ = 4\n@ = player\ne = enemy";

    public static void main(String[] args) {
        show("one row short", level(
                "##########",
                "#........#",
                "#..~~~~..#",
                "#..~~~~..#",
                "#...@e..#",
                "####+#####"));

        show("one row long", level(
                "##########",
                "#........#",
                "#..~~~~..#",
                "#..~~~~..#",
                "#...@e...#",
                "####+#####x"));

        show("a blank line inside the map", level(
                "##########",
                "#........#",
                "",
                "#..~~~~..#",
                "#...@e...#",
                "####+#####"));

        show("a character the legend never defined", level(
                "##########",
                "#........#",
                "#..~~~~..#",
                "#..~~~~..#",
                "#...@X...#",
                "####+#####"));

        show("no map: line at all",
                LEGEND + "\n##########\n#........#\n");

        show("a legend line that is not one",
                ". = 1\n# = 2\n~ = 2x\nmap:\n###\n###\n");

        show("an id that is not a tile",
                ". = 1\n# = 9\nmap:\n###\n###\n");

        show("a glyph defined twice",
                ". = 1\n. = 2\nmap:\n###\n###\n");
    }

    static String level(String... rows) {
        return LEGEND + "\nmap:\n" + String.join("\n", rows) + "\n";
    }

    static void show(String what, String document) {
        System.out.println("--- " + what + " ---");
        try {
            Level.parse(document);
            System.out.println("  accepted: a level that is not the level you wrote");
        } catch (Level.FormatException e) {
            System.out.println("  refused : " + e.getMessage());
        }
        System.out.println();
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Ragged.java
java -cp out Ragged
