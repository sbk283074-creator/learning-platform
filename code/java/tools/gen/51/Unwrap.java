import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;

/**
 * Exercise 3. A reflective call has three failure modes and only one of them is wrapped.
 *
 * If the method itself throws, `invoke` wraps it in `InvocationTargetException` and the
 * real failure is one `getCause()` away -- which is why a stack trace full of reflection
 * frames usually hides the actual bug. If the lookup fails, you get a
 * `ReflectiveOperationException`. And if the receiver or the argument type is wrong, you
 * get a plain `IllegalArgumentException`, because the call never reached the method.
 */
public class Unwrap {
    static class Job {
        int run(int n) {
            if (n < 0) {
                throw new IllegalArgumentException("n must not be negative");
            }
            return n * 2;
        }
    }

    static void call(Object target, Object arg) {
        try {
            Method m = Job.class.getDeclaredMethod("run", int.class);
            m.setAccessible(true);
            System.out.println("  ok          : " + m.invoke(target, arg));
        } catch (InvocationTargetException e) {
            System.out.println("  the wrapper : " + e.getClass().getSimpleName());
            System.out.println("  the cause   : " + e.getCause());
        } catch (ReflectiveOperationException e) {
            System.out.println("  lookup      : " + e.getClass().getSimpleName());
        } catch (IllegalArgumentException e) {
            System.out.println("  bad call    : " + e.getClass().getSimpleName()
                    + " (not wrapped)");
        }
    }

    public static void main(String[] args) {
        call(new Job(), 21);
        call(new Job(), -1);
        call("not a Job", 21);
    }
}
