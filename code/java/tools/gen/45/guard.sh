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
