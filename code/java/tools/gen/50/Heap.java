/**
 * The one number the runtime will tell you about the heap that is worth asserting
 * on. `freeMemory` and `totalMemory` move with every allocation and every
 * collection, so they describe a moment; `maxMemory` describes the ceiling, and the
 * ceiling only changes when you ask for a different one.
 */
public class Heap {
    static void report() {
        Runtime rt = Runtime.getRuntime();
        System.out.println("  maxMemory    : " + rt.maxMemory());
        System.out.println("  in mebibytes : " + (rt.maxMemory() / (1024 * 1024)));
    }
}
