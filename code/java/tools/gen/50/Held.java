import java.lang.ref.WeakReference;

/**
 * Exercise 1. A weak reference is cleared when no strong path reaches the referent
 * -- not when the variable you built it from is reassigned, and not one reference at
 * a time. Two weak references to one dropped object are cleared together, and a weak
 * reference to an object that is still held is not cleared at all.
 *
 * The order matters. The dropped object is dropped *before* the churn, while it is
 * still in the young generation; an object that survives one churn has been promoted,
 * and a young collection will not look at it again.
 */
public class Held {
    static Object churn(int blocks) {
        Object last = null;
        for (int i = 0; i < blocks; i++) {
            last = new int[4096];
        }
        return last;
    }

    public static void main(String[] args) {
        Object live = new Object();
        WeakReference<Object> toLive = new WeakReference<>(live);

        Object gone = new Object();
        WeakReference<Object> first = new WeakReference<>(gone);
        WeakReference<Object> second = new WeakReference<>(gone);
        gone = null;

        churn(200_000);

        System.out.println("to a live object, first  : " + (toLive.get() != null));
        System.out.println("to a dropped object, one : " + (first.get() == null));
        System.out.println("to a dropped object, two : " + (second.get() == null));
        System.out.println("and the live variable    : " + (live != null));
    }
}
