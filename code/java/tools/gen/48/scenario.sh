cat > Scenario.java <<'EOF'
import java.util.List;

/**
 * The seam the search cannot see: the plan and the body disagree.
 *
 * A route is a plan over the *graph*, and the graph says a cell is walkable if it
 * is not solid. It says nothing about whether the thing that has to walk it can
 * get there. Here the enemy is given a route that turns upward, and the enemy has
 * no jump, so it walks to the corner and waits.
 */
public class Scenario {
    static final String LEDGE = """
            . = 0
            # = 1
            @ = player
            e = enemy
            map:
            ####################
            #..................#
            #..................#
            #..................#
            #..................#
            #..................#
            #..................#
            #..................#
            #..................#
            #..@...............#
            #..####............#
            #.........e........#
            ####################
            """;

    static final String FLAT = """
            . = 0
            # = 1
            @ = player
            e = enemy
            map:
            ####################
            #..................#
            #..................#
            #..................#
            #..................#
            #..................#
            #..................#
            #..................#
            #..................#
            #..................#
            #@........e........#
            ####################
            """;

    public static void main(String[] args) {
        report("a ledge the enemy cannot climb", LEDGE);
        System.out.println();
        report("the same enemy, on flat ground", FLAT);
    }

    static void report(String label, String level) {
        Ironhold game = Ironhold.load(level);
        World world = game.world();
        World.Cell from = game.enemy().cell();
        World.Cell to = game.player().cell();
        List<World.Cell> route = Nav.route(world, from, to);

        System.out.println("--- " + label + " ---");
        System.out.println("  enemy  : " + from + "   player : " + to);
        System.out.println("  route  : " + route.size() + " cells, " + (route.size() - 1) + " steps");
        System.out.println("  starts : " + route.subList(0, Math.min(6, route.size())));
        for (int block = 0; block < 8; block++) {
            for (int tick = 0; tick < 30; tick++) {
                game.tick(0.0, false);
            }
            System.out.println("  tick " + game.ticks() + " : enemy " + game.enemy().position()
                    + " cell " + game.enemy().cell());
        }
        System.out.println("  end    : " + Scenes.describe(game.scene()));
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Scenario.java
java -cp out Scenario
