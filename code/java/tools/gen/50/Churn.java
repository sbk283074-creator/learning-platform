/**
 * Allocation pressure, and nothing else. Every demo in this chapter needs a
 * collection to have happened, and the honest way to cause one is to ask for more
 * memory than the heap has -- not to call `System.gc()` and hope.
 *
 * The block size matters. Sixteen kibibytes is small enough that the collector
 * treats it like any other young object; a mebibyte is not, and that difference is
 * the surprise in the scenario.
 */
public class Churn {
    /** Allocate `blocks` arrays of 16 KiB, dropping each one as the next is made. */
    static Object churn(int blocks) {
        Object last = null;
        for (int i = 0; i < blocks; i++) {
            last = new int[4096];
        }
        return last;
    }
}
