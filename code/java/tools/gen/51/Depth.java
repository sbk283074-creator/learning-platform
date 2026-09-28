/**
 * How deep a stack can go, which turns out to be a measurement of the JIT rather than of
 * the stack. An interpreted frame and a compiled frame are different sizes, so the same
 * method in the same thread reaches a different depth depending on what the runtime
 * decided to do with it.
 *
 * `report` is the single measurement, and it is only reproducible under `-Xint` or
 * `-Xcomp` -- the two modes where the compiler's decision is made before the program
 * starts. `warm` measures three times in one process and prints only the *relation*
 * between the measurements: whether the method was compiled at tier 3 or tier 4 changes
 * the frame size, that choice is made while the program runs, and so the numbers
 * themselves are not reproducible and are not printed.
 */
public class Depth {
    static int depth = 0;

    static void descend() {
        depth++;
        descend();
    }

    static int frames() {
        depth = 0;
        try {
            descend();
        } catch (StackOverflowError e) {
            return depth;
        }
        return depth;
    }

    static void report() {
        System.out.println("  frames : " + frames());
    }

    static void warm() {
        int cold = frames();
        int warm = frames();
        int warmer = frames();
        System.out.println("  the second and third descents agree    : " + (warm == warmer));
        System.out.println("  the first descent reached fewer frames : " + (cold < warm));
    }
}
