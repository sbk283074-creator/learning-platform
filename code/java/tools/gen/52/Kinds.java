import java.util.List;
import java.util.Locale;

/** The same rule as Discount, keyed by a String -- the version that cannot be checked. */
public class Kinds {

    static int legacy(String kind, int cents) {
        switch (kind) {
            case "PERCENT": return cents - cents / 10;
            case "TWO_FOR_ONE": return cents - cents / 2;
            default: return cents;
        }
    }

    static void run() {
        Runner.section("legacy");
        for (String kind : List.of("PERCENT", "TWO_FOR_ONE", "THRESHOLD", "TYPO")) {
            System.out.printf(Locale.ROOT, "%-12s -> %5d%n", kind, legacy(kind, 5000));
        }
        System.out.println("a new kind and a typo are indistinguishable : "
                + (legacy("THRESHOLD", 5000) == legacy("TYPO", 5000)));
    }
}
