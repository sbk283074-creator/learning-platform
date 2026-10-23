/**
 * A class whose only job is to announce that it has been initialized.
 *
 * Loading a class and initializing it are two different steps, and this is how to tell
 * them apart: nothing in here runs until the class is *initialized*, and a class is
 * initialized once in the life of a class loader.
 */
public class Boot {
    static {
        System.out.println("    Boot: static initializer ran");
    }
}
