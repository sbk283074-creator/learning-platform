cat > Switches.java <<'EOF'
public class Switches {
    static String dense(int n) {
        return switch (n) {
            case 0 -> "zero";
            case 1 -> "one";
            case 2 -> "two";
            case 3 -> "three";
            default -> "many";
        };
    }

    static String sparse(int n) {
        return switch (n) {
            case 10 -> "ten";
            case 1000 -> "thousand";
            case 100000 -> "lakh";
            default -> "other";
        };
    }

    static String word(String s) {
        return switch (s) {
            case "yes" -> "affirmative";
            case "no" -> "negative";
            default -> "unclear";
        };
    }
}
EOF
javac -Xlint:all -Werror --release 21 -d out Switches.java

echo "--- four consecutive cases: one jump table, and no comparison at all ---"
javap -c -p -cp out Switches | sed -n '/static java.lang.String dense/,/^$/p'

echo "--- three cases far apart: a search over sorted keys ---"
javap -c -p -cp out Switches | sed -n '/static java.lang.String sparse/,/^$/p'

echo "--- a switch on String: a hash, then a second switch on the index ---"
javap -c -p -cp out Switches | sed -n '/static java.lang.String word/,/^$/p'
