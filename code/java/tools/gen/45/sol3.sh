cat > Sol3.java <<'EOF'
public class Sol3 {
    public static void main(String[] args) {
        Scene.Playing run = new Scene.Playing(420, 3);
        System.out.println("a run:  " + run);

        Machine machine = new Machine(Machine.Policy.IGNORE, run);
        machine.to(new Scene.Paused(run));
        System.out.println("paused: " + machine.current());

        if (machine.current() instanceof Scene.Paused paused) {
            machine.to(paused.run());
            System.out.println("resumed: " + machine.current());
        }

        System.out.println();
        System.out.println("the run survived the pause because Paused holds it");
        System.out.println("no side table, and no way to resume into a run that never existed");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Sol3.java
java -cp out Sol3
