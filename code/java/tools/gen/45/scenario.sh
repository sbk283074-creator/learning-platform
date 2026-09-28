cat > Scenario.java <<'EOF'
public class Scenario {
    public static void main(String[] args) {
        System.out.println("the game-over screen offers Retry, and Retry starts a run:");
        Machine machine = new Machine(Machine.Policy.IGNORE, new Scene.Playing(420, 1));
        machine.to(new Scene.Over(420));
        System.out.println("  state: " + Scene.name(machine.current()));
        System.out.println("  log:   " + machine.log());

        System.out.println();
        System.out.println("  Retry calls to(new Playing(0, 3)):");
        try {
            machine.to(new Scene.Playing(0, 3));
            System.out.println("    the run restarted");
        } catch (IllegalStateException e) {
            System.out.println("    " + e.getMessage());
        }

        System.out.println();
        System.out.println("  over -> playing is not an edge, so the table refused it");
        System.out.println("  the screen and the table disagree about the game");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Scenario.java
java -cp out Scenario
