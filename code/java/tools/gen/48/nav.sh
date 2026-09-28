cat > Route.java <<'EOF'
import java.util.List;

/**
 * The route the enemy actually gets, on the real level, and what happens to it when
 * the level changes underneath.
 *
 * This is Chapter 47 arriving in a game: the search is the same search, the level
 * is a `World` instead of a `Grid`, and the only new question is when to throw the
 * answer away.
 */
public class Route {
    public static void main(String[] args) {
        Ironhold game = Ironhold.load(Runner.LEVEL);
        World world = game.world();
        World.Cell from = game.enemy().cell();
        World.Cell to = game.player().cell();

        List<World.Cell> route = Nav.route(world, from, to);
        System.out.println("enemy     : " + from + "   player : " + to);
        System.out.println("route     : " + route.size() + " cells, " + (route.size() - 1) + " steps");
        System.out.println("starts    : " + route.subList(0, 6));
        System.out.println("as the crow: " + (Math.abs(from.x() - to.x())
                + Math.abs(from.y() - to.y())) + " steps");
        System.out.println();
        System.out.println("--- the level changes under the enemy's feet ---");
        World.Cell blocked = new World.Cell(10, 10);
        System.out.println("before        : " + Nav.route(world, from, to).size() + " cells");
        world.set(blocked.x(), blocked.y(), World.WALL);
        System.out.println("blocking " + blocked + " : " + Nav.route(world, from, to).size()
                + " cells, and it goes round");
        world.set(blocked.x(), blocked.y(), World.EMPTY);
        System.out.println("unblocked     : " + Nav.route(world, from, to).size() + " cells");
        System.out.println();
        System.out.println("A route computed before that wall went up is a route through a level");
        System.out.println("that no longer exists. `plottedFor` is cleared by whoever edits the");
        System.out.println("map, and that one line is the difference between a cache and a bug.");
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Route.java
java -cp out Route
