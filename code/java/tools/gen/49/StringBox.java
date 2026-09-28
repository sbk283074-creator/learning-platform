/**
 * A subclass that narrows the type parameter. The source declares one `set`
 * method and the class file contains two, because the erased signature of the
 * inherited method still has to exist for anyone holding a `Box<String>` as a
 * raw `Box`.
 */
public class StringBox extends Box<String> {
    @Override
    public void set(String value) {
        super.set(value);
    }

    @Override
    public String get() {
        return super.get();
    }
}
