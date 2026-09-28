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
