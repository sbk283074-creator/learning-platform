/**
 * A class whose initializer throws. The first attempt to use it fails with
 * `ExceptionInInitializerError`; every attempt after that fails with
 * `NoClassDefFoundError`, and the class is marked erroneous for the life of the loader.
 *
 * The two failures do not report the same thing. The first one's cause is the real
 * `NumberFormatException`, with a stack trace pointing at the line that threw. The
 * second one's message names the *class*, and its cause is an `ExceptionInInitializerError`
 * whose message is only a description of the original failure -- the text survives, the
 * exception does not. So the report you need was printed once, on the first use, and a
 * handler that logs the second one instead has logged a paraphrase.
 *
 * The failure is a real one rather than a contrived `throw`: a static field initialised
 * from a configuration value that was not there.
 */
public class Broken {
    static final int LIMIT = Integer.parseInt(System.getProperty("broken.limit", "none"));

    static String hello() {
        return "hello";
    }
}
