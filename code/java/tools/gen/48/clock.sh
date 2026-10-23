cat > Clock.java <<'EOF'
import java.util.Locale;

/**
 * The fixed timestep, and what a slow frame does to it.
 *
 * The game advances by exactly `Ironhold.DT` per tick and never by the time the
 * frame happened to take, because a simulation whose physics depend on the frame
 * rate is a simulation that behaves differently on a faster machine. The loop is
 * an accumulator, and the only real question is how many times it is allowed to
 * run in one frame.
 */
public class Clock {
    /** Frame times in seconds, as a real frame timer reports them. */
    static final double[] SMOOTH = {0.016, 0.020, 0.012, 0.033, 0.015, 0.018, 0.011, 0.025};
    static final double[] HITCH = {0.016, 1.000, 0.016};

    public static void main(String[] args) {
        report("eight ordinary frames", SMOOTH, Integer.MAX_VALUE);
        System.out.println();
        report("a one-second hitch", HITCH, Integer.MAX_VALUE);
        System.out.println();
        report("the same hitch, catch-up clamped to four ticks", HITCH, 4);
        System.out.println();
        System.out.println("The loop is `while (accumulator >= DT)`, and the only decision is the");
        System.out.println("cap. Unbounded, one slow frame becomes a minute of simulation and the");
        System.out.println("player is somewhere else afterwards. Clamped, the frame is bounded and");
        System.out.println("the simulation falls behind -- which is why the leftover is printed.");
    }

    static void report(String label, double[] frames, int maxTicksPerFrame) {
        double accumulator = 0;
        double wall = 0;
        int ticks = 0;
        int worst = 0;
        for (double frame : frames) {
            wall += frame;
            accumulator += frame;
            int thisFrame = 0;
            while (accumulator >= Ironhold.DT && thisFrame < maxTicksPerFrame) {
                accumulator -= Ironhold.DT;
                ticks++;
                thisFrame++;
            }
            worst = Math.max(worst, thisFrame);
        }
        System.out.println("--- " + label + " ---");
        System.out.printf(Locale.ROOT, "  wall clock : %.3f s in %d frames%n", wall, frames.length);
        System.out.printf(Locale.ROOT, "  ticks      : %d, worst frame %d%n", ticks, worst);
        System.out.printf(Locale.ROOT, "  simulated  : %.3f s%n", ticks * Ironhold.DT);
        System.out.printf(Locale.ROOT, "  left over  : %.4f s%n", accumulator);
    }
}
EOF

javac -Xlint:all -Werror -cp out -d out Clock.java
java -cp out Clock
