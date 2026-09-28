import java.lang.ref.WeakReference;

/**
 * A reference type has to refer to a reference type. A weak reference to a
 * primitive is not a weaker reference, it is not a thing: there is no object for
 * the collector to clear.
 */
public class WeakInt {
    public static void main(String[] args) {
        WeakReference<int> ref = new WeakReference<>(1);
        System.out.println(ref);
    }
}
