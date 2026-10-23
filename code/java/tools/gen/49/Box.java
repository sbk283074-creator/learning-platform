/**
 * A generic class, so that a subclass can demonstrate the bridge method javac has
 * to invent. Nothing here is unusual; the bytecode is.
 */
public class Box<T> {
    private T value;

    public void set(T value) {
        this.value = value;
    }

    public T get() {
        return value;
    }
}
