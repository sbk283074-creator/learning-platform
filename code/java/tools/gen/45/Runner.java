import java.util.List;

public class Runner {
    static final List<Scene> SCRIPT = List.of(
            new Scene.Playing(0, 3),
            new Scene.Paused(new Scene.Playing(0, 3)),
            new Scene.Playing(120, 3),
            new Scene.Over(120),
            new Scene.Menu(0));

    public static void main(String[] args) {
        Machine machine = new Machine(Machine.Policy.IGNORE, new Scene.Menu(0));

        System.out.println("a scripted session:");
        for (Scene next : SCRIPT) {
            machine.to(next);
        }
        for (String edge : machine.log()) {
            System.out.println("  " + edge);
        }
        System.out.println("  " + machine.log().size() + " transition(s), " + machine.enters()
                + " enter call(s)");

        System.out.println();
        System.out.println("the edges out of each state:");
        for (Scene state : List.of(
                new Scene.Menu(0),
                new Scene.Playing(0, 3),
                new Scene.Paused(new Scene.Playing(0, 3)),
                new Scene.Over(0))) {
            System.out.printf("  %-8s -> %s%n", Scene.name(state),
                    String.join(", ", Machine.edgesFrom(state)));
        }
    }
}
