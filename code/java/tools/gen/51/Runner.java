/**
 * One entry point.
 *
 * The sections that are not reproducible are not in the default run. The depth
 * measurement depends on what the JIT decided to do, so it has to be asked for by name,
 * in a mode the caller chooses -- which is why the two depth commands in this chapter
 * pass `-Xint` and `-Xcomp` rather than trusting the default.
 */
public class Runner {
    public static void main(String[] args) throws Exception {
        if (args.length > 0) {
            section(args[0]);
            return;
        }

        System.out.println("--- loading a class is not initializing it ---");
        Loader.load();

        System.out.println("--- the loaders, and who delegates to whom ---");
        Loader.chain();
        Loader.delegation();

        System.out.println("--- what reflection can see ---");
        Reflect.report();

        System.out.println("--- and what the module system will not let it touch ---");
        Reflect.modules();
    }

    static void section(String name) throws Exception {
        switch (name) {
            case "load" -> Loader.load();
            case "chain" -> Loader.chain();
            case "delegate" -> Loader.delegation();
            case "reflect" -> Reflect.report();
            case "modules" -> Reflect.modules();
            case "twice" -> Twice.report();
            case "broken" -> broken();
            case "depth" -> Depth.report();
            case "warm" -> Depth.warm();
            default -> throw new IllegalArgumentException("unknown section: " + name);
        }
    }

    /** A class whose initializer failed is broken for good, and differently. */
    static void broken() {
        for (int attempt = 1; attempt <= 2; attempt++) {
            try {
                System.out.println("  attempt " + attempt + " : " + Broken.hello());
            } catch (Throwable t) {
                System.out.println("  attempt " + attempt + " : " + t.getClass().getName());
                if (t.getMessage() != null) {
                    System.out.println("    message : " + t.getMessage());
                }
                Throwable cause = t.getCause();
                System.out.println("    cause   : "
                        + (cause == null ? "none" : cause.getClass().getName()));
                if (cause != null && cause.getMessage() != null) {
                    System.out.println("    detail  : " + brief(cause.getMessage()));
                }
            }
        }
    }

    /** Keep one diagnostic on one line; the transcripts in this chapter are read. */
    static String brief(String s) {
        return s.length() <= 64 ? s : s.substring(0, 61) + "...";
    }
}
