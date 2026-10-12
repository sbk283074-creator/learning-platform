/**
 * The Java a service already exposes, unchanged by the arrival of Kotlin: a
 * sealed hierarchy, records, a static factory, and an `Optional` where Kotlin's
 * type system would use nullability instead.
 *
 * Every type here is `public`, and that matters more than it looks. A nested type
 * with no modifier is package-private in Java -- which Java is relaxed about and
 * Kotlin is not, because Kotlin's own default is `public`. The last block in this
 * chapter compiles against a version of this file where `Shape` is not public,
 * and the error is worth reading before you hit it in a real codebase.
 */
public class Contract {
    public sealed interface Shape permits Circle, Square {}
    public record Circle(double radius) implements Shape {}
    public record Square(double side) implements Shape {}

    public static Shape of(String spec) {
        return switch (spec) {
            case "circle" -> new Circle(1);
            case "square" -> new Square(2);
            default -> throw new IllegalArgumentException("unknown shape: " + spec);
        };
    }

    public static java.util.Optional<Shape> find(String spec) {
        return "nothing".equals(spec) ? java.util.Optional.empty() : java.util.Optional.of(of(spec));
    }

    public static void main(String[] args) {
        System.out.println("java accessor : " + ((Circle) of("circle")).radius());
        System.out.println("java toString : " + of("square"));
        System.out.println("java Optional : " + find("nothing")
                .map(s -> s.getClass().getSimpleName()).orElse("absent"));
    }
}
