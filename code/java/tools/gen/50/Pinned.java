import java.lang.ref.WeakReference;

/**
 * Two payloads, the same weak reference, and different outcomes. The small one is
 * cleared by the churn at every heap size; the mebibyte one is not cleared by the
 * churn at any heap size, and the reason is a region size rather than a reference.
 * A full collection does clear it, which is what makes the difference a scheduling
 * question and not a correctness one.
 */
public class Pinned {
    static boolean cleared(int payloadBytes, int blocks) {
        byte[] payload = new byte[payloadBytes];
        WeakReference<byte[]> weak = new WeakReference<>(payload);
        payload = null;
        Churn.churn(blocks);
        return weak.get() == null;
    }

    static boolean clearedByFullGc(int payloadBytes, int blocks) {
        byte[] payload = new byte[payloadBytes];
        WeakReference<byte[]> weak = new WeakReference<>(payload);
        payload = null;
        Churn.churn(blocks);
        System.gc();
        return weak.get() == null;
    }

    static void report() {
        System.out.println("    64 KiB after the churn : cleared = " + cleared(64 * 1024, 300_000));
        System.out.println("     1 MiB after the churn : cleared = " + cleared(1024 * 1024, 300_000));
        System.out.println("     1 MiB after a full gc : cleared = " + clearedByFullGc(1024 * 1024, 300_000));
    }
}
