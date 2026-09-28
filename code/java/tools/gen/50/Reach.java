import java.lang.ref.WeakReference;

/**
 * The difference between a strong and a weak reference, measured rather than
 * described: one survives an allocation churn that clears the other, and the
 * difference is not the reference -- it is who else is holding the object.
 */
public class Reach {
    static void report() {
        Object held = new Object();
        WeakReference<Object> toHeld = new WeakReference<>(held);

        Object dropped = new Object();
        WeakReference<Object> toDropped = new WeakReference<>(dropped);
        dropped = null;

        Churn.churn(200_000);

        System.out.println("  strongly held is still reachable : " + (toHeld.get() != null));
        System.out.println("  weakly held was cleared          : " + (toDropped.get() == null));
        System.out.println("  and the strong variable still is : " + (held != null));
    }
}
