cat > Frame.java <<'EOF'
import java.util.ArrayList;
import java.util.List;

public class Frame {
    static final List<List<String>> SCRIPT = List.of(
            List.of("space", "p"),
            List.of("p"),
            List.of("space", "p"),
            List.of("p"),
            List.of("space"));

    public static void main(String[] args) {
        System.out.println("the scripted input, one list per frame:");
        for (int i = 0; i < SCRIPT.size(); i++) {
            System.out.printf("  frame %d: %s%n", i + 1, SCRIPT.get(i));
        }

        List<String> chained = run(true);
        List<String> onePerFrame = run(false);

        System.out.println();
        System.out.printf("%-7s%-12s%s%n", "frame", "chained", "one per frame");
        for (int i = 0; i < chained.size(); i++) {
            System.out.printf("%-7s%-12s%s%n", i + 1, chained.get(i), onePerFrame.get(i));
        }

        int differ = 0;
        for (int i = 0; i < chained.size(); i++) {
            if (!chained.get(i).equals(onePerFrame.get(i))) {
                differ++;
            }
        }
        System.out.println();
        System.out.println("the two designs disagree on " + differ + " of " + chained.size()
                + " frames");
        System.out.println("both are defensible, and only one of them is what you meant");
    }

    static List<String> run(boolean chain) {
        Machine machine = new Machine(Machine.Policy.IGNORE, new Scene.Menu(0));
        List<String> trace = new ArrayList<>();
        for (List<String> frame : SCRIPT) {
            boolean moved = false;
            for (String key : frame) {
                if (moved && !chain) {
                    continue;
                }
                if (apply(machine, key)) {
                    moved = true;
                }
            }
            trace.add(Scene.name(machine.current()));
        }
        return trace;
    }

    static boolean apply(Machine machine, String key) {
        Scene here = machine.current();
        if (here instanceof Scene.Menu && key.equals("space")) {
            return machine.to(new Scene.Playing(0, 3));
        }
        if (here instanceof Scene.Playing playing && key.equals("p")) {
            return machine.to(new Scene.Paused(playing));
        }
        if (here instanceof Scene.Paused paused && key.equals("p")) {
            return machine.to(paused.run());
        }
        if (here instanceof Scene.Over && key.equals("space")) {
            return machine.to(new Scene.Menu(0));
        }
        return false;
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Frame.java
java -cp out Frame
