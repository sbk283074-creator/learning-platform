/**
 * Overriding `finalize` compiles, and javac tells you it is going away. The reason
 * is not that finalizers are slow -- it is that they run at a moment you cannot
 * choose, on a thread you do not own, and a finalizer that throws is swallowed.
 * `Cleaner` and a `ReferenceQueue` are what replaced it.
 */
public class Finalizer {
    @Override
    protected void finalize() {
        System.out.println("finalized");
    }

    public static void main(String[] args) {
        Finalizer one = new Finalizer();
        System.out.println("created: " + (one != null));
    }
}
