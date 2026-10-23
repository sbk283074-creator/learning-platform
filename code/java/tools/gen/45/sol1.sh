cat > Sol1.java <<'EOF'
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public class Sol1 {
    static final List<String> KEYS =
            List.of("space", "p", "p", "q", "space", "space");

    public static void main(String[] args) {
        Machine machine = new Machine(Machine.Policy.IGNORE, new Scene.Menu(0));
        Map<String, Integer> framesPerState = new LinkedHashMap<>();

        System.out.println("a six-frame session:");
        for (int i = 0; i < KEYS.size(); i++) {
            String key = KEYS.get(i);
            apply(machine, key);
            String state = Scene.name(machine.current());
            framesPerState.merge(state, 1, Integer::sum);
            System.out.printf("  frame %d  key %-6s -> %s%n", i + 1, key, state);
        }

        System.out.println();
        System.out.println("frames per state:");
        for (Map.Entry<String, Integer> entry : framesPerState.entrySet()) {
            System.out.printf("  %-8s %d%n", entry.getKey(), entry.getValue());
        }
    }

    static void apply(Machine machine, String key) {
        Scene here = machine.current();
        if (here instanceof Scene.Menu && key.equals("space")) {
            machine.to(new Scene.Playing(0, 3));
        } else if (here instanceof Scene.Playing playing && key.equals("p")) {
            machine.to(new Scene.Paused(playing));
        } else if (here instanceof Scene.Playing && key.equals("q")) {
            machine.to(new Scene.Over(0));
        } else if (here instanceof Scene.Paused paused && key.equals("p")) {
            machine.to(paused.run());
        } else if (here instanceof Scene.Over && key.equals("space")) {
            machine.to(new Scene.Menu(0));
        }
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sol1.java
java -cp out Sol1
