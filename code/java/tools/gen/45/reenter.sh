cat > Reenter.java <<'EOF'
public class Reenter {
    public static void main(String[] args) {
        System.out.println("sixty frames of a run, each asking to move to the state it is already in:");
        System.out.println();
        System.out.printf("%-9s%s%n", "policy", "outcome");
        for (Machine.Policy policy : Machine.Policy.values()) {
            System.out.printf("%-9s%s%n", policy, run(policy));
        }

        System.out.println();
        System.out.println("STRICT dies on the first frame the player does nothing");
        System.out.println("REENTER stays alive and pins the run to its first frame forever");
        System.out.println("IGNORE is the only one where the run advances");
    }

    static String run(Machine.Policy policy) {
        Machine machine = new Machine(policy, new Scene.Playing(0, 3));
        Scene here = new Scene.Playing(0, 3);
        for (int frame = 1; frame <= 60; frame++) {
            try {
                machine.to(here);
            } catch (IllegalStateException e) {
                return "threw on frame " + frame;
            }
            machine.tick();
        }
        return machine.log().size() + " transition(s), " + machine.noops() + " no-op(s), "
                + machine.enters() + " enter call(s), runFrames " + machine.runFrames();
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Reenter.java
java -cp out Reenter
