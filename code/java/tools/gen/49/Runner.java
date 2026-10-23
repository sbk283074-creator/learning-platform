import java.util.List;
import java.util.Locale;

/**
 * The behaviour. Everything this chapter reads in bytecode is run here first, so
 * that the instructions in the next section are instructions for code whose
 * answer you already know.
 */
public class Runner {
    public static void main(String[] args) {
        System.out.println("--- what the code does ---");
        System.out.println("  add(2, 3)         : " + Arithmetic.add(2, 3));
        System.out.println("  sumTo(10)         : " + Arithmetic.sumTo(10));
        System.out.println("  scale(3, 4)       : " + Arithmetic.scale(3, 4L));
        System.out.println("  classify(-1)      : " + Arithmetic.classify(-1));
        System.out.println("  classify(0)       : " + Arithmetic.classify(0));
        System.out.println("  classify(1)       : " + Arithmetic.classify(1));

        Point p = new Point(3, 4);
        System.out.println("  a record          : " + p + ", manhattan " + p.manhattan());
        System.out.println("  equals by value   : " + p.equals(new Point(3, 4)));

        System.out.printf(Locale.ROOT, "  area(Circle 1.0)  : %.4f%n",
                Shapes.area(new Shapes.Circle(1.0)));
        System.out.printf(Locale.ROOT, "  area(Square 2.0)  : %.4f%n",
                Shapes.area(new Shapes.Square(2.0)));

        System.out.println("  doubler(21)       : " + Lambdas.apply(Lambdas.doubler(), 21));
        System.out.println("  addTo(10), then 5 : " + Lambdas.apply(Lambdas.addTo(10), 5));
        System.out.println("  compose both, 5   : "
                + Lambdas.apply(Lambdas.compose(Lambdas.doubler(), Lambdas.addTo(10)), 5));

        System.out.println("  erased, Strings   : " + Erased.firstString(List.of("a", "b")));
        System.out.println("  erased, Integers  : " + Erased.firstInteger(List.of(7, 8)));
        System.out.println("  total length      : " + Erased.totalLength(List.of("one", "two")));

        StringBox box = new StringBox();
        box.set("boxed");
        Box<String> asBox = box;
        System.out.println("  through the raw   : " + asBox.get().length() + " characters");
    }
}
