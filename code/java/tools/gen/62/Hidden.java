/**
 * The same contract with one word removed: `Shape` is no longer `public`.
 *
 * Java is relaxed about this. A package-private type can be passed around freely
 * inside its own package, and a `public static` method returning one is a common
 * shape in older codebases. Kotlin is not relaxed about it, and the next block
 * shows what it says -- which is the single most useful error message in this
 * module, because it points at a change you have to make in the *Java*.
 */
public class Hidden {
    sealed interface Shape permits Dot {}
    record Dot(int n) implements Shape {}

    public static Shape of() {
        return new Dot(1);
    }

    public static void main(String[] args) {
        System.out.println("java accepts a package-private surface: " + of());
    }
}
