/**
 * A small class to reflect on: two private final fields, one public method, one private
 * method that can fail, and a `toString` that calls the private one.
 */
public class Shape {
    private final int sides;
    private final String label;

    public Shape(int sides, String label) {
        this.sides = sides;
        this.label = label;
    }

    public int sides() {
        return sides;
    }

    private String describe() {
        if (sides < 0) {
            throw new IllegalStateException("sides cannot be negative");
        }
        return label + "/" + sides;
    }

    @Override
    public String toString() {
        return describe();
    }
}
