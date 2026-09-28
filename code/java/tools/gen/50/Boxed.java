import java.lang.ref.WeakReference;

public class Boxed {
    static Object churn(int blocks) {
        Object last = null;
        for (int i = 0; i < blocks; i++) {
            last = new int[4096];
        }
        return last;
    }

    public static void main(String[] args) {
        WeakReference<Integer> small = new WeakReference<>(1);
        WeakReference<Integer> large = new WeakReference<>(10_000);
        WeakReference<int[]> array = new WeakReference<>(new int[4]);

        churn(200_000);

        System.out.println("a boxed int inside the cache  : " + (small.get() != null));
        System.out.println("a boxed int outside the cache : " + (large.get() == null));
        System.out.println("an array, which is a reference: " + (array.get() == null));
    }
}
