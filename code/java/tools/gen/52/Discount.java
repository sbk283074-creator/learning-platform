import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;

/** The strategy pattern, as a closed set the compiler can count. */
public sealed interface Discount permits Discount.None, Discount.Percent,
        Discount.TwoForOne, Discount.Threshold {

    record None() implements Discount {}

    record Percent(int percent) implements Discount {}

    record TwoForOne() implements Discount {}

    record Threshold(int minimum, int off) implements Discount {}

    static int apply(Discount d, int cents) {
        return switch (d) {
            case None n -> cents;
            case Percent p -> cents - cents * p.percent() / 100;
            case TwoForOne t -> cents - cents / 2;
            case Threshold th -> cents >= th.minimum() ? cents - th.off() : cents;
        };
    }

    static String label(Discount d) {
        return switch (d) {
            case None n -> "none";
            case Percent p -> p.percent() + "% off";
            case TwoForOne t -> "two for one";
            case Threshold th -> th.off() + " off over " + th.minimum();
        };
    }

    static void run() {
        Runner.section("strategy");
        int cents = 5000;
        for (Discount d : List.of(new None(), new Percent(10), new TwoForOne(),
                new Threshold(4000, 500))) {
            System.out.printf(Locale.ROOT, "%-18s %5d -> %5d%n", label(d), cents, apply(d, cents));
        }

        List<String> names = new ArrayList<>(List.of("delta", "alpha", "charlie", "bravo"));
        names.sort(Comparator.comparing(String::length).thenComparing(Comparator.naturalOrder()));
        System.out.println("Comparator as a strategy   : " + names);
        System.out.println("Comparator is sealed       : " + Comparator.class.isSealed());
        System.out.println("Discount is sealed         : " + Discount.class.isSealed());
        System.out.println("permitted subtypes         : "
                + Discount.class.getPermittedSubclasses().length);
    }

    static void scenario() {
        Runner.section("scenario");
        List<String> rows = List.of("PERCENT", "TWO_FOR_ONE", "THRESHOLD");
        List<String> ignored = rows.stream().filter(k -> Kinds.legacy(k, 5000) == 5000).toList();
        System.out.println("kinds the database can return : " + rows.size());
        System.out.println("kinds the legacy chain prices : " + (rows.size() - ignored.size()));
        System.out.println("kinds it silently ignores     : " + ignored);
        System.out.println("permitted subtypes, sealed    : "
                + Discount.class.getPermittedSubclasses().length);
        System.out.printf(Locale.ROOT, "the row that shipped at full price: legacy %d, sealed %d%n",
                Kinds.legacy("THRESHOLD", 5000), apply(new Threshold(4000, 500), 5000));
    }
}
