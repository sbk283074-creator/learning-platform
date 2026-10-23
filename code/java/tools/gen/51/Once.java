/**
 * Exercise 1. A class is initialized at most once per loader, however many times you ask
 * for it. Ten loads, one initializer.
 *
 * The observable is the *position* of the initializer's output: it does not appear after
 * the first five loads, because `Class.forName(name, false, loader)` loads without
 * initializing, and it appears once after the second five, because the first of those
 * initializes and the other four find it already done.
 */
public class Once {
    static class Counter {
        static {
            System.out.println("    Counter: initializer ran");
        }

        static int value() {
            return 42;
        }
    }

    public static void main(String[] args) throws Exception {
        ClassLoader app = Once.class.getClassLoader();

        System.out.println("  five loads that do not initialize:");
        for (int i = 0; i < 5; i++) {
            Class.forName("Once$Counter", false, app);
        }

        System.out.println("  five loads that do:");
        for (int i = 0; i < 5; i++) {
            Class.forName("Once$Counter", true, app);
        }

        System.out.println("  and a direct use of the class:");
        System.out.println("    value() : " + Counter.value());
    }
}
