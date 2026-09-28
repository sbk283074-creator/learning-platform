import java.util.ArrayList;
import java.util.List;

/**
 * The heap, exhausted on purpose, and recovered from. The `catch` releases the list
 * *before* it builds the message, because concatenating a string allocates and there
 * is nothing left to allocate from -- a handler that formats first will throw a
 * second `OutOfMemoryError` out of the handler itself.
 */
public class Exhaust {
    static void report() {
        List<byte[]> held = new ArrayList<>();
        String caught = "nothing was thrown";
        try {
            while (true) {
                held.add(new byte[1024 * 1024]);
            }
        } catch (OutOfMemoryError e) {
            held.clear();
            caught = e.getClass().getName() + ": " + e.getMessage();
        }
        System.out.println("  caught   : " + caught);
        System.out.println("  reusable : " + (new byte[1024 * 1024] != null));
    }
}
