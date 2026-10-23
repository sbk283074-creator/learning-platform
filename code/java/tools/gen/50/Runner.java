/**
 * One entry point. With no argument it runs every section under a banner; with one
 * it runs that section alone -- which is how the heap-size experiments are driven,
 * because those need a different `-Xmx` on every run.
 */
public class Runner {
    public static void main(String[] args) {
        if (args.length > 0) {
            section(args[0]);
            return;
        }

        System.out.println("--- reachability, and what a churn does to it ---");
        Reach.report();

        System.out.println("--- a queue, which is what makes cleanup possible ---");
        Queued.report();

        System.out.println("--- two caches, same contents, different lifetimes ---");
        Caches.report();
    }

    static void section(String name) {
        switch (name) {
            case "heap" -> Heap.report();
            case "reach" -> Reach.report();
            case "queued" -> Queued.report();
            case "caches" -> Caches.report();
            case "pinned" -> Pinned.report();
            case "exhaust" -> Exhaust.report();
            default -> throw new IllegalArgumentException("unknown section: " + name);
        }
    }
}
