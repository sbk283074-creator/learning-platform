/**
 * A sealed interface with its two implementations nested, so `permits` is
 * implicit. The `switch` over it is exhaustive, which means javac knows the set
 * of cases is closed -- and the bytecode for that switch is not a table at all.
 */
public sealed interface Shapes {
    record Circle(double radius) implements Shapes {
        public double area() {
            return Math.PI * radius * radius;
        }
    }

    record Square(double side) implements Shapes {
        public double area() {
            return side * side;
        }
    }

    static double area(Shapes shape) {
        return switch (shape) {
            case Circle c -> c.area();
            case Square s -> s.area();
        };
    }
}
