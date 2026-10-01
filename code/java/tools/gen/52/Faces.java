import java.lang.reflect.Method;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;

/** The visitor against the sealed switch: the same answer, two places to edit. */
public class Faces {

    sealed interface Face permits Circle, Square, Triangle {
        <T> T accept(Visitor<T> visitor);
    }

    record Circle(double r) implements Face {
        @Override public <T> T accept(Visitor<T> visitor) { return visitor.circle(this); }
    }

    record Square(double s) implements Face {
        @Override public <T> T accept(Visitor<T> visitor) { return visitor.square(this); }
    }

    record Triangle(double b, double h) implements Face {
        @Override public <T> T accept(Visitor<T> visitor) { return visitor.triangle(this); }
    }

    interface Visitor<T> {
        T circle(Circle c);
        T square(Square s);
        T triangle(Triangle t);
    }

    static final class Area implements Visitor<Double> {
        @Override public Double circle(Circle c) { return Math.PI * c.r() * c.r(); }
        @Override public Double square(Square s) { return s.s() * s.s(); }
        @Override public Double triangle(Triangle t) { return 0.5 * t.b() * t.h(); }
    }

    static final class Label implements Visitor<String> {
        @Override public String circle(Circle c) { return "circle r=" + c.r(); }
        @Override public String square(Square s) { return "square s=" + s.s(); }
        @Override public String triangle(Triangle t) { return "triangle " + t.b() + "x" + t.h(); }
    }

    static double area(Face f) {
        return switch (f) {
            case Circle c -> Math.PI * c.r() * c.r();
            case Square s -> s.s() * s.s();
            case Triangle t -> 0.5 * t.b() * t.h();
        };
    }

    static String label(Face f) {
        return switch (f) {
            case Circle c -> "circle r=" + c.r();
            case Square s -> "square s=" + s.s();
            case Triangle t -> "triangle " + t.b() + "x" + t.h();
        };
    }

    static void demo() {
        Runner.section("visitor");
        List<Face> faces = List.of(new Circle(1), new Square(3), new Triangle(4, 5));
        Visitor<Double> area = new Area();
        Visitor<String> label = new Label();
        boolean agree = true;
        for (Face f : faces) {
            double viaVisitor = f.accept(area);
            double viaSwitch = area(f);
            agree &= viaVisitor == viaSwitch;
            System.out.printf(Locale.ROOT, "%-16s visitor %8.4f  switch %8.4f%n",
                    label(f), viaVisitor, viaSwitch);
        }
        System.out.println("the two designs agree      : " + agree);
        System.out.println("a second operation, one class : " + faces.get(2).accept(label));
        System.out.println("permitted subtypes         : "
                + Face.class.getPermittedSubclasses().length);
        System.out.println("methods every visitor owes : "
                + Visitor.class.getDeclaredMethods().length);
        System.out.println("their names                : "
                + Arrays.stream(Visitor.class.getDeclaredMethods())
                        .map(Method::getName).sorted().toList());
    }
}
